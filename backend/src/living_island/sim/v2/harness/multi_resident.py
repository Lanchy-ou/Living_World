"""Several model residents on one runner boundary: session, checkpoint, replay and capture.

The one-resident harness (`session.py`, `checkpoint.py`, `replay.py`, `live_resident.py`)
stays as the M14, LR-02 and LR-03 captures pinned it. This module mirrors it for a case in
which every resident is a model resident (LR-04). Each resident keeps its own loop, store,
period and fallback host. Their calls run one at a time, in the runner's delivery and turn
order, through one journal, so one budget sees every dispatch of the capture.
"""

import argparse
import json
import os
import sqlite3
import subprocess
from collections.abc import Callable, Iterator, Mapping
from contextlib import ExitStack, nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from time import sleep
from typing import Protocol, cast

from living_island.agents.llm import provider as p3
from living_island.agents.types import OwnProfile, PolicyConfig
from living_island.agents.v2.calls.contracts import (
    Wording,
    digest,
    json_bytes,
    read_json,
)
from living_island.agents.v2.calls.fake import FakeClock
from living_island.agents.v2.calls.journal import Fact, Journal
from living_island.agents.v2.calls.provider import BudgetStop, SystemClock, dispatch_admission
from living_island.agents.v2.context.dialogue import DialogueState
from living_island.agents.v2.context.prefix import ResidentIdentity, VerbDescription
from living_island.agents.v2.decision.caller import Caller
from living_island.analysis import v2_spend as spend
from living_island.contract.display_v3 import DisplayReplay
from living_island.memory.v2.kinds import KindRegistry
from living_island.memory.v2.mechanical import AgreementFact
from living_island.memory.v2.store import MemoryStore
from living_island.persistence._files import atomic_create
from living_island.persistence.v2.audit import AuditReader, AuditWriter
from living_island.persistence.v2.checkpoint import load_checkpoint, save_checkpoint
from living_island.persistence.v2.journal import PacketJournal, store_once
from living_island.persistence.v2.manifest import RunManifest
from living_island.persistence.v2.replay import RecordedBoundary, RuleStore, replay
from living_island.sim.v2.compat.policy_host import (
    PolicyCheckpoint,
    PolicySession,
    UseFallback,
    restore_policies,
)
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness.agreement_facts import project_agreement_facts
from living_island.sim.v2.harness.checkpoint import Bookmark, Edit, RecordingStore, Revision
from living_island.sim.v2.harness.consolidation.checkpoint import AttemptState
from living_island.sim.v2.harness.consolidation.coordinator import K, PeriodCoordinator
from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.harness.loop import DecisionRecord, ResidentLoop
from living_island.sim.v2.harness.provider_check import ProtectedTransport
from living_island.sim.v2.harness.replay import (
    History,
    RecordedCaller,
    ReplayPackets,
    apply_revision,
)
from living_island.sim.v2.harness.session import (
    Incomplete,
    ResidentContinuation,
    ResidentPolicyHost,
    clock_words,
    filtered_delivery,
)
from living_island.sim.v2.manifest import FallbackTurn, StopRecord, TerminalStop
from living_island.sim.v2.turns import TurnRequest
from living_island.temp_root import heavy_lock_path
from living_island.world.v2 import protocol as wap
from living_island.world.v2.engine import TickResult, World, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot, restore_snapshot
from living_island.world.v2.engine.validate import WorldSetup
from living_island.world.v2.rules import Pack

# --- Session -------------------------------------------------------------------------


@dataclass
class Seat:
    """One model resident: its loop, fallback host and the per-boundary bindings."""

    loop: ResidentLoop
    host: ResidentPolicyHost
    intents: dict[str, wap.Intent] = field(default_factory=dict)
    spoken: wap.Utterance | None = None
    agreements: tuple[AgreementFact, ...] = ()
    finished: tuple[str, ...] = ()
    request: TurnRequest | None = None
    records: list[DecisionRecord] = field(default_factory=list)

    def continuation(self) -> ResidentContinuation:
        loop = self.loop
        return ResidentContinuation(
            period=loop.period.checkpoint(),
            dialogue=loop.dialogue.sessions,
            muted=loop.muted,
            awake_ticks=loop.awake_ticks,
            intents=self.intents,
            spoken=self.spoken,
            agreements=self.agreements,
            incomplete=None,
        )


class PartyContinuation(Fact):
    """Every resident's state at a completed boundary; a stop ends the whole run."""

    residents: dict[str, ResidentContinuation]
    incomplete: Incomplete | None


class _PeriodStop(Exception):
    """A resident that cannot open its context stops the run, as in the one-resident case."""


class PartySession(PolicySession):
    def __init__(
        self, world: World, seats: Mapping[str, Seat], packets: PacketJournal, journal: Journal
    ) -> None:
        self.seats = dict(seats)
        self.journal = journal
        super().__init__(world, {actor: seat.host for actor, seat in self.seats.items()}, packets)
        self.stop_requested = False
        self.incomplete: Incomplete | None = None

    def continuation(self) -> PartyContinuation:
        return PartyContinuation(
            residents={actor: seat.continuation() for actor, seat in self.seats.items()},
            incomplete=self.incomplete,
        )

    def _deliver(self, packet: wap.BoundaryDelivery) -> bool:
        seat = self.seats[packet.actor_id]
        seat.host.ingest(packet)
        delivery = filtered_delivery(
            packet, seat.host.model_packet(packet), seat.intents, seat.spoken
        )
        period = seat.loop.period
        number = period.number
        notified = seat.loop.deliver(delivery, seat.intents, seat.agreements)
        seat.finished = tuple(feedback.intent_id for feedback in packet.perception.action_feedback)
        if period.number != number:
            seat.host.reset_period(period.memory_on)
        if seat.loop.stopped:
            raise _PeriodStop
        return notified

    def _choose(self, request: TurnRequest) -> wap.TurnSubmission | FallbackTurn | TerminalStop:
        actor = request.delivery.actor_id
        seat = self.seats[actor]
        seat.request = request
        loop = seat.loop
        choice = loop.decide(
            request.turn_id,
            request.reasons,
            clock_words(self.world),
            frozenset(
                key for key in loop.delivery.feedback_sources if seat.intents[key].action == "act"
            ),
        )
        if isinstance(choice, TerminalStop):
            return choice
        if isinstance(choice, UseFallback):
            proposal = seat.host.propose(request, self.world.run_id, fallback=True)
            self._staged[actor] = proposal
            return FallbackTurn(proposal.submission, choice.reason, seat.host.config.policy_id)
        proposal = seat.host.resume_model(request, self.world.run_id, choice)
        self._staged[actor] = proposal
        return proposal.submission

    def _stop(self, reason: str) -> None:
        self.incomplete = Incomplete(reason=reason, tick=self.world.tick)
        self.journal.fact(self.world.run_id, "incomplete", self.incomplete)

    def advance(self) -> TickResult | None:
        if self.incomplete:
            return None
        for seat in self.seats.values():
            seat.request = None
        try:
            result = super().advance()
        except _PeriodStop:
            self._stop("stopped_unfit")
            return None
        if result is None:
            for seat in self.seats.values():
                if seat.request is not None:
                    request = seat.request
                    seat.records.append(
                        seat.loop.publish(request.turn_id, request.reasons, None, None)
                    )
            stop = cast(StopRecord, self.runner.manifest.stop)
            self._stop(stop.stop.reason)
            return None
        boundary = self.runner.manifest.boundaries[-1]
        fallbacks = {turn.submission.actor_id: turn for turn in boundary.fallback_turns}
        for actor, seat in self.seats.items():
            seat.agreements = project_agreement_facts(result.events, actor)
            for intent_id in seat.finished:
                del seat.intents[intent_id]
            seat.finished = ()
            seat.spoken = None
            if seat.request is not None:
                request = seat.request
                submission = self._staged[actor].submission
                seat.records.append(
                    seat.loop.publish(
                        request.turn_id, request.reasons, submission, fallbacks.get(actor)
                    )
                )
                if submission.action.kind == "intent":
                    intent = submission.action.intent
                    seat.intents[intent.intent_id] = intent
                seat.spoken = submission.utterance
            if not self.world.state.residents[actor].alive:
                seat.loop.period.death(self.world.tick)
        if self.stop_requested:
            self._stop("operator_stop")
        return result


def compose_party(
    world: World,
    *,
    identities: Mapping[str, ResidentIdentity],
    profiles: Mapping[str, OwnProfile],
    config: PolicyConfig,
    sleep_ticks: int,
    caller: Caller,
    packets: PacketJournal,
    journal: Journal,
    memory_on: bool,
    wording: Wording,
    restored: tuple[Mapping[str, PolicyCheckpoint], PartyContinuation] | None = None,
) -> PartySession:
    """Seat every world resident as a model resident in the same memory arm."""
    pack = world.pack
    fatigue = pack.physiology.mental_fatigue
    if fatigue is not None and fatigue.faint_ticks < K:
        raise ValueError(f"faint_ticks {fatigue.faint_ticks} is shorter than K {K}")
    vocabulary = pack.source.vocabulary
    verbs = tuple(
        VerbDescription(spec.shape, vocabulary.verbs[key]["description"])
        for key, spec in pack.verbs.items()
    )
    phenomena = {key: row["text"] for key, row in vocabulary.phenomena.items()}
    gap = world.state.dialogue_limits.gap_ticks
    seats = {}
    for actor, identity in identities.items():
        host = ResidentPolicyHost(
            config,
            profiles[actor],
            sleep_ticks,
            restored=restored[0][actor] if restored else None,
        )
        if restored is None:
            loop = ResidentLoop.start(
                resident_id=actor,
                identity=identity,
                verbs=verbs,
                journal=journal,
                memory_on=memory_on,
                gap_ticks=gap,
                phenomena=phenomena,
                caller=caller,
                wording=wording,
            )
            seats[actor] = Seat(loop, host)
            continue
        state = restored[1].residents[actor]
        period = PeriodCoordinator.restore(
            state.period, journal, phenomena=phenomena, wording=wording
        )
        loop = ResidentLoop(
            identity,
            verbs,
            period,
            DialogueState.restore(actor, gap, state.dialogue),
            caller,
            muted=state.muted,
            awake_ticks=state.awake_ticks,
            wording=wording,
        )
        seats[actor] = Seat(loop, host, dict(state.intents), state.spoken, state.agreements)
    session = PartySession(world, seats, packets, journal)
    if restored is not None:
        session.incomplete = restored[1].incomplete
    return session


# --- Checkpoint ----------------------------------------------------------------------


class StorePin(Fact):
    version: int
    store_hash: str


class PartyBoundary(Fact):
    tick: int
    through: int
    committed: bool
    submissions: tuple[wap.TurnSubmission, ...]
    fallbacks: tuple[FallbackTurn, ...]
    events: str
    world_hash: str
    stores: dict[str, StorePin]
    decisions: dict[str, str]
    stop: StopRecord | None
    incomplete: Incomplete | None


class PartyRuntime(Fact):
    policies: dict[str, PolicyCheckpoint]
    residents: PartyContinuation
    cursor: int
    stop: StopRecord | None

    @property
    def continuation(self) -> tuple[dict[str, PolicyCheckpoint], PartyContinuation]:
        return self.policies, self.residents


def observe_revisions(session: PartySession) -> None:
    for seat in session.seats.values():
        period = seat.loop.period
        store = RecordingStore.from_snapshot(period.store.snapshot, period.store.registry)
        store.journal = period.journal
        period.store = period.writer.store = store


def store_pins(session: PartySession) -> dict[str, StorePin]:
    return {
        actor: StorePin(
            version=seat.loop.period.store.snapshot.version,
            store_hash=seat.loop.period.store.snapshot.store_hash,
        )
        for actor, seat in session.seats.items()
    }


@dataclass
class PartyRecording:
    session: PartySession
    packets: PacketJournal
    audit: AuditReader
    _completed: bool = True

    def __post_init__(self) -> None:
        observe_revisions(self.session)

    @classmethod
    def opening(
        cls, session: PartySession, packets: PacketJournal, audit: AuditReader
    ) -> "PartyRecording":
        """Retain each founding profile write made by compose before the first delivery."""
        recording = cls(session, packets, audit)
        for seat in session.seats.values():
            journal = seat.loop.period.journal
            seed = seat.loop.period.store.snapshot
            records = tuple(
                Edit(id=r.id, body=journal.blob(json_bytes(r.model_dump(mode="json"))))
                for r in seed.records()
            )
            journal.fact(
                seed.owner_id,
                "v1.revision",
                Revision(
                    kind="mechanical",
                    before=0,
                    after=seed.version,
                    store_hash=seed.store_hash,
                    edits=records,
                    dispatch=None,
                ),
            )
        return recording

    def save(self, path: Path) -> None:
        if not self._completed:
            raise RuntimeError("cannot save an incomplete resident boundary")
        session = self.session
        runtime = PartyRuntime(
            policies=restore_policies(session.checkpoint()),
            residents=session.continuation(),
            cursor=self.audit.cursor(),
            stop=session.runner.manifest.stop,
        )
        ref = session.journal.blob(json_bytes(runtime.model_dump(mode="json")))
        save_checkpoint(path, session.world, self.packets, {"runtime": ref})

    def advance(self) -> TickResult | None:
        session = self.session
        if not self._completed:
            raise RuntimeError("restore the last completed resident boundary")
        if session.incomplete:
            return None
        self._completed = False
        tick = session.world.tick
        result = session.advance()
        commit = session.runner.manifest.boundaries[-1] if result is not None else None
        journal = session.journal
        # Write the events blob first, so the boundary's audit prefix holds it.
        events = journal.blob(commit.event_lines if commit else b"")
        boundary = PartyBoundary(
            tick=tick,
            through=self.audit.cursor(),
            committed=commit is not None,
            submissions=commit.submissions if commit else (),
            fallbacks=commit.fallback_turns if commit else (),
            events=events,
            world_hash=digest(encode_snapshot(session.world)),
            stores=store_pins(session),
            decisions={
                actor: journal.cursor(seat.records[-1].turn_id, "decision")
                for actor, seat in session.seats.items()
                if seat.request is not None
            },
            stop=session.runner.manifest.stop,
            incomplete=session.incomplete,
        )
        journal.fact(session.world.run_id, f"{tick}.boundary", boundary)
        self._completed = True
        return result


def load_party(
    path: Path, pack: Pack, packets: PacketJournal, audit: AuditReader
) -> tuple[World, PartyRuntime]:
    saved = load_checkpoint(path, pack, packets)
    bookmark = Bookmark.model_validate(saved.sim_checkpoint)
    return saved.world, PartyRuntime.model_validate_json(audit.read(bookmark.runtime))


# --- Replay --------------------------------------------------------------------------


def owner_revisions(history: History, after: int, stores: Mapping[str, MemoryStore]) -> None:
    """Apply each recorded revision to its owner's store (revision keys hash the owner ID)."""
    owners = {digest(actor.encode()): store for actor, store in stores.items()}
    for key in history.audit.keys(after, history.through):
        if key.endswith(".revision.json"):
            apply_revision(history, key, owners[key.split(".", 1)[0]])


def restored_stores(runtime: PartyRuntime, registry: KindRegistry) -> dict[str, MemoryStore]:
    return {
        actor: MemoryStore.from_snapshot(state.period.store.restore(registry), registry)
        for actor, state in runtime.residents.residents.items()
    }


def hashes(stores: Mapping[str, MemoryStore]) -> dict[str, StorePin]:
    return {
        actor: StorePin(version=store.snapshot.version, store_hash=store.snapshot.store_hash)
        for actor, store in stores.items()
    }


type Build = Callable[[World, PartyRuntime, PacketJournal, Journal, Caller], PartySession]


def continue_offline(
    world: World,
    runtime: PartyRuntime,
    packets: PacketJournal,
    audit: AuditReader,
    build: Build,
    *,
    boundaries: int,
) -> PartySession:
    """Re-run every resident from the saved boundary, checking the facts it emits."""
    history = History(audit, audit.cursor())
    session = build(
        world,
        runtime,
        ReplayPackets(packets.directory, packets.run_id),
        history.journal(),
        RecordedCaller.offline(history),
    )
    session.runner.manifest.stop = runtime.stop
    observe_revisions(session)
    for _ in range(boundaries):
        if session.incomplete:
            break
        key = Journal.cursor(world.run_id, f"{world.tick}.boundary")
        row = PartyBoundary.model_validate_json(history.read(key))
        prefix = History(audit, row.through)
        for seat in session.seats.values():
            seat.loop.caller = RecordedCaller.offline(prefix)
            if flow := seat.loop.period.workflow:
                attempt = cast(AttemptState, seat.loop.period.checkpoint().attempt)
                prefix.recover_flow(flow, pending=world.tick < attempt.s_tick + K)
        session.stop_requested = (
            row.incomplete is not None and row.incomplete.reason == "operator_stop"
        )
        result = session.advance()
        if ((result is not None), session.runner.manifest.stop, session.incomplete) != (
            row.committed,
            row.stop,
            row.incomplete,
        ):
            raise ValueError(f"{key}: terminal disposition differs")
        if result is not None:
            commit = session.runner.manifest.boundaries[-1]
            if (commit.submissions, commit.fallback_turns, commit.event_lines) != (
                row.submissions,
                row.fallbacks,
                prefix.read(row.events),
            ):
                raise ValueError(f"{key}: replayed settlement differs")
        if (digest(encode_snapshot(world)), store_pins(session)) != (row.world_hash, row.stores):
            raise ValueError(f"{key}: restored continuation differs")
    return session


@dataclass(frozen=True)
class Replayed:
    boundary: PartyBoundary
    decisions: tuple[DecisionRecord, ...]


def replay_party(
    world: World,
    runtime: PartyRuntime,
    manifest: RunManifest,
    packets: PacketJournal,
    rules: RuleStore,
    audit: AuditReader,
    *,
    registry: KindRegistry,
    boundaries: int,
) -> Iterator[Replayed]:
    """Replay a finite recording: world commits, every store revision and every decision."""
    manifest.check_content(world.pack.source)
    snapshot = encode_snapshot(world)
    tick, cursor = world.tick, runtime.cursor
    stores = restored_stores(runtime, registry)
    verbs = tuple(spec.shape for spec in world.pack.verbs.values())
    phenomena = tuple(world.pack.source.vocabulary.phenomena)
    for _ in range(boundaries):
        key = Journal.cursor(world.run_id, f"{tick}.boundary")
        boundary = PartyBoundary.model_validate_json(audit.read(key))
        history = History(audit, boundary.through)
        history.verify_calls(cursor, verbs, phenomena)
        owner_revisions(history, cursor, stores)
        decisions = tuple(
            DecisionRecord.model_validate_json(history.read(ref))
            for ref in boundary.decisions.values()
        )
        submitted = {s.actor_id: s for s in boundary.submissions}
        for decision in decisions:
            if decision.submission != submitted.get(decision.resident_id):
                raise ValueError(f"{key}: decision submission differs")
        events = history.read(boundary.events)
        if boundary.committed:
            row = RecordedBoundary(
                boundary.submissions, events, tuple(f.fact() for f in boundary.fallbacks)
            )
            snapshot = next(
                replay(snapshot, manifest, world.pack.source, packets, rules, (row,))
            ).snapshot
        else:
            packets.verify(restore_snapshot(snapshot, world.pack.source))
        if (digest(snapshot), hashes(stores)) != (boundary.world_hash, boundary.stores):
            raise ValueError(f"{key}: boundary world or memory hash differs")
        yield Replayed(boundary, decisions)
        cursor = history.through
        if not boundary.committed:
            return
        tick += 1


# --- Capture -------------------------------------------------------------------------


class PartyCase(Protocol):
    """Several model residents in one world, with their pins, release rules and display."""

    @property
    def run_id(self) -> str: ...
    @property
    def horizon(self) -> int: ...
    @property
    def live_directory(self) -> Path: ...
    @property
    def task(self) -> str: ...
    @property
    def pack(self) -> Pack: ...
    @property
    def setup(self) -> WorldSetup: ...
    @property
    def manifest(self) -> RunManifest: ...

    def session(
        self,
        world: World,
        runtime: PartyRuntime | None,
        packets: PacketJournal,
        journal: Journal,
        caller: Caller,
    ) -> PartySession: ...
    def preflight(self, implementation: str) -> bytes: ...
    def display(self) -> Display: ...
    def bundle(self, display: Display) -> DisplayReplay: ...
    def offline_transport(self) -> p3.ByteTransport: ...
    def authority(self, authorization: bytes, ledger: bytes, preflight: bytes) -> m14.Authority: ...
    def budget(
        self, authority: m14.Authority, audit: AuditReader, journal: Journal
    ) -> m14.Budget: ...


@dataclass(frozen=True)
class PartyCapture:
    directory: Path
    case: PartyCase
    audit: AuditReader
    journal: Journal
    packets: m14.CheckpointPackets

    @classmethod
    def open(cls, directory: Path, case: PartyCase, *, write: bool = True) -> "PartyCapture":
        path = directory / "resident.sqlite"
        if write:
            writer = AuditWriter(path)
            journal = Journal(writer.keep, writer.create)
        else:

            def readonly(_key: str, _data: bytes) -> None:
                raise RuntimeError("offline verification attempted to change the raw journal")

            journal = Journal(readonly, readonly)
        return cls(
            directory,
            case,
            AuditReader(path),
            journal,
            m14.CheckpointPackets(directory / "packets", case.run_id, [0]),
        )

    def boundaries(self) -> list[PartyBoundary]:
        return [
            PartyBoundary.model_validate_json(self.audit.read(key))
            for key in self.audit.keys(0, self.audit.cursor())
            if key.endswith(".boundary.json")
        ]

    def start(self, caller: Caller) -> PartyRecording:
        world = initialize(self.case.pack, self.case.setup)
        session = self.case.session(world, None, self.packets, self.journal, caller)
        record = PartyRecording.opening(session, self.packets, self.audit)
        record.save(self.directory / "checkpoints/0.json")
        return record

    def checkpoint(self, *, opening: bool = False) -> tuple[World, PartyRuntime]:
        directory = self.directory / "checkpoints"
        path = (
            directory / "0.json"
            if opening
            else max(directory.glob("*.json"), key=lambda p: int(p.stem))
        )
        return load_party(path, self.case.pack, self.packets, self.audit)

    def resume(self, caller: Caller) -> PartyRecording:
        terminal = self.directory / "terminal.json"
        if terminal.exists():
            world, runtime = load_party(terminal, self.case.pack, self.packets, self.audit)
            session = self.case.session(world, runtime, self.packets, self.journal, caller)
            session.runner.manifest.stop = runtime.stop
            return PartyRecording(session, self.packets, self.audit)
        world, runtime = self.checkpoint()
        # The boundary audit commits before the checkpoint. If interrupted in
        # that interval, rebuild the committed continuation without a provider.
        pending = self.boundaries()[world.tick :]
        if pending:
            restored = continue_offline(
                world, runtime, self.packets, self.audit, self.case.session, boundaries=len(pending)
            )
            runtime = PartyRuntime(
                policies=restore_policies(restored.checkpoint()),
                residents=restored.continuation(),
                cursor=self.audit.cursor(),
                stop=restored.runner.manifest.stop,
            )
            session = self.case.session(world, runtime, self.packets, self.journal, caller)
            session.runner.manifest.stop = runtime.stop
            record = PartyRecording(session, self.packets, self.audit)
            record.save(
                self.directory
                / ("terminal.json" if restored.incomplete else f"checkpoints/{world.tick}.json")
            )
            return record
        session = self.case.session(world, runtime, self.packets, self.journal, caller)
        return PartyRecording(session, self.packets, self.audit)

    def tail(self, through: int) -> tuple[str, ...]:
        return tuple(
            key
            for key in self.audit.keys(through, self.audit.cursor())
            if "." in key and not key.endswith((".boundary.json", ".spend.json"))
        )

    def save_result(self, result: m14.Result) -> m14.Result:
        store_once(self.directory / "result.json", json_bytes(result.model_dump(mode="json")))
        return result

    def died(self, world: World) -> bool:
        return not all(resident.alive for resident in world.state.residents.values())

    def run(
        self, caller: Caller, *, through: int, resume: bool, authority: m14.Authority | None
    ) -> m14.Result | None:
        if (self.directory / "result.json").exists():
            raise ValueError("resident case is already sealed")
        record = self.resume(caller) if resume else self.start(caller)
        session = record.session
        case = self.case
        budget = case.budget(authority, self.audit, self.journal) if authority is not None else None
        active_guard = dispatch_admission(budget.admit) if budget else nullcontext()
        if budget:
            budget.refresh()
        tick = session.world.tick
        if session.incomplete:
            return self.save_result(
                m14.Result(status="incomplete", tick=tick, reason=session.incomplete.reason)
            )
        if resume:
            rows = self.boundaries()
            _, opening = self.checkpoint(opening=True)
            if self.tail(rows[-1].through if rows else opening.cursor):
                return self.save_result(
                    m14.Result(status="incomplete", tick=tick, reason="interrupted_boundary")
                )
            if self.died(session.world):
                return self.save_result(
                    m14.Result(status="incomplete", tick=tick, reason="resident_died")
                )
        if through <= tick and tick != case.horizon:
            raise ValueError("resume target must be after the committed tick")
        with active_guard:
            while session.world.tick < through:
                try:
                    result = record.advance()
                except BudgetStop as stop:
                    return self.save_result(
                        m14.Result(
                            status="incomplete",
                            tick=session.world.tick,
                            reason="budget_stop",
                            refusal=m14.Refusal(dispatch=stop.dispatch, reason=stop.reason),
                        )
                    )
                finally:
                    if budget:
                        budget.refresh()
                tick = session.world.tick
                if session.incomplete:
                    record.save(self.directory / "terminal.json")
                    return self.save_result(
                        m14.Result(status="incomplete", tick=tick, reason=session.incomplete.reason)
                    )
                if result is None:
                    raise RuntimeError("resident runner stopped without a disposition")
                record.save(self.directory / f"checkpoints/{tick}.json")
                # LR-04 stops at the first death, as the one-resident case does.
                if self.died(session.world):
                    return self.save_result(
                        m14.Result(status="incomplete", tick=tick, reason="resident_died")
                    )
        if through == case.horizon:
            return self.save_result(m14.Result(status="completed", tick=through))
        return None


@dataclass(frozen=True)
class PartyVerified:
    capture: PartyCapture
    result: m14.Result | None
    row_count: int
    through: int
    world_hash: str
    stores: dict[str, StorePin]
    tail_attempts: int
    replay: DisplayReplay


def verify(capture: PartyCapture) -> PartyVerified:
    directory = capture.directory
    end_path = directory / "terminal.json"
    if end_path.exists():
        final, ending = load_party(end_path, capture.case.pack, capture.packets, capture.audit)
    else:
        final, ending = capture.checkpoint()
    result_path = directory / "result.json"
    result = (
        m14.Result.model_validate_json(result_path.read_bytes()) if result_path.exists() else None
    )
    if result is not None and result.tick != final.tick:
        raise ValueError("result and final checkpoint ticks differ")
    opening, runtime = capture.checkpoint(opening=True)
    display = capture.case.display()
    packets = m14.DisplayPackets(capture.packets.directory, capture.case.run_id, display)
    count = final.tick + int(end_path.exists())
    if len(capture.boundaries()) != count:
        raise ValueError("capture has a committed boundary beyond its checkpoint; resume it first")
    registry = KindRegistry()
    through = runtime.cursor
    world_hash = digest(encode_snapshot(opening))
    stores = hashes(restored_stores(runtime, registry))
    seeds = {actor: MemoryStore(actor) for actor in stores}
    owner_revisions(History(capture.audit, runtime.cursor), 0, seeds)
    if hashes(seeds) != stores:
        raise ValueError("opening stores do not match the recorded founding revisions")
    for replayed in replay_party(
        opening,
        runtime,
        capture.case.manifest,
        packets,
        RuleStore(directory),
        capture.audit,
        registry=registry,
        boundaries=count,
    ):
        boundary = replayed.boundary
        if boundary.committed:
            display.settlement(
                capture.audit.read(boundary.events, boundary.through),
                boundary.submissions,
                replayed.decisions,
            )
        through, world_hash, stores = boundary.through, boundary.world_hash, boundary.stores
    ended = restored_stores(ending, registry)
    if (world_hash, stores) != (digest(encode_snapshot(final)), hashes(ended)):
        raise ValueError("replay and final checkpoint hashes differ")
    if len(display.frames) == final.tick:
        display.frame(final)
    # An aborted boundary never mutates the committed world. Its immutable
    # prepared/attempt records still need verification and spend reconciliation.
    tail = History(capture.audit, capture.audit.cursor())
    verbs = tuple(spec.shape for spec in opening.pack.verbs.values())
    tail.verify_calls(through, verbs, tuple(opening.pack.source.vocabulary.phenomena))
    owner_revisions(tail, through, ended)
    if result and result.refusal:
        dispatch = result.refusal.dispatch
        prepared = tail.request(dispatch.prepared_cursor, verbs)
        attempts = tuple(tail.attempts(prepared))
        if (
            prepared.admitted is None
            or prepared.record.call != dispatch.call
            or prepared.admitted.candidate != dispatch.sent
            or prepared.record.settings != dispatch.settings
            or dispatch.request_sha256 != prepared.admitted.candidate.wire_sha256
            or len(attempts) != dispatch.n
        ):
            raise ValueError("budget refusal differs from the unsent prepared attempt")
    return PartyVerified(
        capture,
        result,
        count,
        through,
        world_hash,
        stores,
        sum(key.endswith(".dispatch.json") for key in capture.tail(through)),
        capture.case.bundle(display),
    )


def publish_ledger(verified: PartyVerified) -> spend.Ledger:
    """M14's ledger reconciliation (`live_resident.publish_ledger`) for a party capture."""
    capture = verified.capture
    end = capture.audit.cursor()
    run_id = capture.case.run_id
    data = m14.ledger_bundle(
        capture.audit, m14.base_ledger(capture.directory), end, capture.directory, run_id
    )
    ledger = spend.project(spend.read_evidence(data))
    run = next(row for row in ledger.runs if row.run_id == run_id)
    if run.mode == "paid":
        keys = set(capture.audit.keys(0, end))
        for call in run.calls:
            for attempt_row in call.attempts:
                key = Journal.cursor(call.call_id, f"{attempt_row.n}.spend")
                if key not in keys:
                    # A crash can leave a claimed attempt without a published
                    # terminal or accounting row. EV-04 carries its reserve.
                    continue
                measured = m14.Account.model_validate_json(capture.audit.read(key))
                if (measured.settled_pico_cny, measured.held_pico_cny) != (
                    attempt_row.settled_pico,
                    attempt_row.reserve_pico,
                ):
                    raise ValueError("recorded attempt cost differs from EV-04 reconciliation")
    if verified.result is not None:
        store_once(capture.directory / "sanitized-evidence.json", data)
        store_once(capture.directory / "ledger.md", spend.render_markdown(ledger).encode())
    return ledger


def checked_capture(directory: Path, case: PartyCase, *, write: bool = False) -> PartyCapture:
    raw = (directory / "preflight.json").read_bytes()
    revision = m14.implementation(
        read_json(raw)["implementation_commit"],
        check_sources=m14.base_ledger(directory) is not None,
    )
    if raw != case.preflight(revision) or not (directory / "resident.sqlite").is_file():
        raise ValueError("resident capture differs from the pinned preflight")
    return PartyCapture.open(directory, case, write=write)


def run_command(args: argparse.Namespace, case: PartyCase) -> int:
    """`live_resident.run_command` for a party case; the same release and key rules."""
    directory: Path = args.out.resolve()
    if args.live and directory != case.live_directory.resolve():
        raise ValueError(
            f"live output must use the preflight's one-time directory {case.live_directory}"
        )
    if args.resume:
        if args.release is not None or args.ledger is not None or args.implementation is not None:
            raise ValueError(
                "resume uses the original capture's release, ledger and implementation"
            )
    elif args.live != (args.release is not None and args.ledger is not None):
        raise ValueError("live capture requires both --release and --ledger")
    elif not args.live and (args.release is not None or args.ledger is not None):
        raise ValueError("release and ledger are only used for live capture")
    if not 0 < args.through <= case.horizon:
        raise ValueError(f"--through must be between 1 and {case.horizon}")

    if args.resume:
        preflight = (directory / "preflight.json").read_bytes()
        base = m14.base_ledger(directory)
        if args.live != (base is not None):
            raise ValueError("resume must use the capture's original dispatch mode")
        revision = read_json(preflight)["implementation_commit"]
        authorization = (directory / "release.json").read_bytes() if args.live else None
    else:
        revision = args.implementation or "HEAD"
        authorization = args.release.read_bytes() if args.live else None
        base = args.ledger.read_bytes() if args.live else None
    revision = m14.implementation(revision, check_sources=args.live)
    preflight = case.preflight(revision)
    authority = None
    if authorization is not None and base is not None:
        authority = case.authority(authorization, base, preflight)
        clock = SystemClock()
        if not authority.release.covers(clock.now()):
            raise ValueError("outside the owner's released UTC dispatch window")
        key = os.environ.get("DEEPSEEK_API_KEY")
        if not key:
            raise ValueError("DEEPSEEK_API_KEY must be set in the live process environment")
        caller = Caller(
            ProtectedTransport(p3.HTTPSByteTransport(key), key.encode(), lambda: None),
            clock,
            sleep,
        )
    else:
        caller = Caller(case.offline_transport(), FakeClock(), lambda _: None)

    with ExitStack() as locks:
        if authority is not None:
            locks.enter_context(m14.lock(heavy_lock_path(args.lock, directory), case.task))
        if args.resume:
            locks.enter_context(m14.lock(directory / ".writer.lock", case.task))
            capture = checked_capture(directory, case, write=True)
            if (directory / "preflight.json").read_bytes() != preflight:
                raise ValueError("resume preflight differs from the capture")
        else:
            directory.mkdir()
            locks.enter_context(m14.lock(directory / ".writer.lock", case.task))
            atomic_create(directory / "preflight.json", preflight)
            if authorization is not None and base is not None:
                atomic_create(directory / "release.json", authorization)
                atomic_create(directory / "ledger-base.json", base)
            (directory / "checkpoints").mkdir()
            capture = PartyCapture.open(directory, case)
        result = capture.run(caller, through=args.through, resume=args.resume, authority=authority)
        if result:
            publish_ledger(verify(capture))
            print(json_bytes(result.model_dump(mode="json", exclude={"refusal"})).decode())
            return int(result.status == "incomplete")
        print(json_bytes({"status": "paused", "tick": args.through}).decode())
        return 0


def main[A: str](load: Callable[[A], PartyCase], arms: tuple[A, ...], description: str) -> int:
    parser = argparse.ArgumentParser(description=description)
    commands = parser.add_subparsers(dest="command", required=True)
    pre = commands.add_parser("preflight", help="print the immutable owner release inputs")
    pre.add_argument("--implementation", default="HEAD")
    run = commands.add_parser("run", help="start or resume one arm")
    run.add_argument("--live", action="store_true", help="use the released live transport")
    run.add_argument("--release", type=Path)
    run.add_argument("--ledger", type=Path)
    run.add_argument("--implementation")
    run.add_argument("--resume", action="store_true")
    run.add_argument("--through", type=int, help="pause after a committed tick")
    run.add_argument(
        "--lock", type=Path, help="host-wide heavy lock (default: <temp root>/li-heavy.lock)"
    )
    offline = commands.add_parser("replay", help="verify the capture without a provider")
    watch = commands.add_parser("display", help="verify and write the Watch display file")
    watch.add_argument("--destination", type=Path, required=True)
    for command in (run, offline, watch):
        command.add_argument("--arm", choices=arms, required=True)
        command.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "preflight":
            case = load(arms[0])
            raw = case.preflight(m14.implementation(args.implementation, check_sources=True))
            summary = {"preflight_sha256": digest(raw), "preflight": json.loads(raw)}
            print(json_bytes(summary).decode())
            return 0
        case = load(cast(A, args.arm))
        if args.command == "run":
            if args.through is None:
                args.through = case.horizon
            return run_command(args, case)
        with m14.lock(args.out / ".writer.lock", case.task):
            verified = verify(checked_capture(args.out, case))
            publish_ledger(verified)
            if args.command == "display":
                body = verified.replay.model_dump_json(by_alias=True).encode()
                atomic_create(args.destination, body)
                summary = {
                    "display": str(args.destination),
                    "sha256": digest(body),
                    "frames": len(verified.replay.frames),
                }
            else:
                summary = {
                    "tick": verified.replay.frames[-1].tick,
                    "world_sha256": verified.world_hash,
                    "store_sha256": {a: pin.store_hash for a, pin in verified.stores.items()},
                    "uncommitted_attempts": verified.tail_attempts,
                    "provider_calls": 0,
                }
            print(json_bytes(summary).decode())
    except (OSError, ValueError, RuntimeError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Resident run stopped: {exc}\n")
    return 0
