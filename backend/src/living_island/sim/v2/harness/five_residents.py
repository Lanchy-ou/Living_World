"""Run, verify and export LR-04: five model residents in starter-v1, memory on and off.

The island is the registered `content/worlds/default.toml` with the five-resident roster
of `content/worlds/five-residents.toml`. Every resident is a model resident with the LR-03
prompt and template versions (`LR03_WORDING`). The two arms share one seed and differ only
in memory (memory formation §6, decision loop §11). One release and one ledger cover both
arms and the live provider check that runs before them: a dispatch is admitted only while
the spend of all three captures, open holds and its own worst case stay inside the
release's `max_cny`. Offline runs use `PartyFake`.

    uv run --directory backend python -m living_island.sim.v2.harness.five_residents \\
        run --arm on --out ../runs/lr04-fake-on
"""

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import tomllib
from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from time import sleep
from typing import Literal, Self

from pydantic import TypeAdapter

from living_island.agents.llm import provider as p3
from living_island.agents.types import OwnProfile
from living_island.agents.v2.calls.contracts import (
    INSTRUCTIONS,
    LR03_WORDING,
    CallKind,
    Contract,
    digest,
    json_bytes,
    read_json,
)
from living_island.agents.v2.calls.fake import FakeClock
from living_island.agents.v2.calls.guard import PreparedRecord, Settings
from living_island.agents.v2.calls.journal import Journal
from living_island.agents.v2.calls.provider import (
    BudgetStop,
    Dispatch,
    SystemClock,
    Terminal,
    dispatch_admission,
)
from living_island.agents.v2.context.prefix import ResidentIdentity
from living_island.agents.v2.decision.caller import Caller
from living_island.analysis import v2_spend as spend
from living_island.contract.display_v3 import DisplayReplay
from living_island.memory.v2.profiles import SelectedProfile
from living_island.persistence._files import atomic_create
from living_island.persistence.v2.audit import AuditReader, AuditWriter
from living_island.persistence.v2.journal import PacketJournal, store_once
from living_island.persistence.v2.manifest import RunManifest
from living_island.sim.v2.cli import PACK, ROOT, VOCABULARY, build_world_setup
from living_island.sim.v2.compat.config import BoundCompatPack, load_compat_pack
from living_island.sim.v2.compat.policy_config import script_policy_config
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.harness.multi_resident import (
    PartyCapture,
    PartyRuntime,
    PartySession,
    checked_capture,
    compose_party,
    main,
)
from living_island.sim.v2.harness.provider_check import (
    PIN,
    ProtectedTransport,
    Sample,
    check_wire,
    execute,
)
from living_island.sim.v2.harness.replay import History
from living_island.sim.v2.harness.starter_resident import PilotFake
from living_island.sim.v2.scenarios.craft import SEED
from living_island.temp_root import heavy_lock_path
from living_island.world.content import EffectiveConfig, ResidentConfig
from living_island.world.v2.engine import World, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot
from living_island.world.v2.engine.validate import EnginePack, WorldSetup
from living_island.world.v2.rules import Pack, load_pack, load_vocabulary

type Arm = Literal["on", "off"]
ARMS: tuple[Arm, Arm] = ("on", "off")
RUN_IDS: dict[Arm, str] = {"on": "lr04-five-on", "off": "lr04-five-off"}
ROSTER = ROOT / "content/worlds/five-residents.toml"
CHECK_ID = "lr04-provider-check"
# Owner decision at the LR-04 checkpoint, 2026-12-10: two game days per arm (option B).
HORIZON = 2 * m14.DAY
# Owner decision at the LR-04 checkpoint, 2026-12-10: at most CNY 20 for both arms and the
# live provider check together.
CAP_PICO = 20 * spend.PICO_PER_CNY


def load_roster(path: Path) -> tuple[ResidentConfig, ...]:
    rows = tomllib.loads(path.read_text(encoding="utf-8"))["residents"]
    return tuple(TypeAdapter(list[ResidentConfig]).validate_python(rows))


@dataclass(frozen=True)
class PilotArm:
    """One memory arm of the LR-04 pilot. Both arms have the same preflight."""

    task = "LR-04"
    horizon = HORIZON
    wording = LR03_WORDING

    arm: Arm
    base: BoundCompatPack
    pack: Pack
    config: EffectiveConfig
    setups: dict[Arm, WorldSetup]
    profiles: dict[str, OwnProfile]
    selected: dict[str, SelectedProfile]
    roster_sha256: str
    runs: Path = ROOT / "runs"

    @classmethod
    def load(cls, arm: Arm) -> Self:
        vocabulary = load_vocabulary(VOCABULARY)
        base = load_compat_pack(
            ROOT / "content/worlds/default.toml",
            PACK,
            vocabulary,
            map_path=ROOT / "content/worlds/default-island.map",
            seed=SEED,
        )
        pack = load_pack(PACK.with_name("starter-v1"), vocabulary, bindings=base.bindings)
        roster = load_roster(ROSTER)
        config = EffectiveConfig.model_validate(
            {**base.config, "residents": [row.model_dump() for row in roster]}
        )
        setup = build_world_setup(base, config, pack_ids=pack.pack_ids)
        profiles = {
            row.id: OwnProfile(profile_id=row.profile_id, initial_goal=row.initial_goal)
            for row in roster
        }
        selected = {
            actor: SelectedProfile.load(ROOT / f"content/characters/v2/{profile.profile_id}.json")
            for actor, profile in profiles.items()
        }
        return cls(
            arm,
            base,
            pack,
            config,
            {key: setup.model_copy(update={"run_id": RUN_IDS[key]}) for key in ARMS},
            profiles,
            selected,
            digest(ROSTER.read_bytes()),
        )

    def other(self) -> Self:
        return replace(self, arm="off" if self.arm == "on" else "on")

    @property
    def check_directory(self) -> Path:
        return self.runs / CHECK_ID

    def audits(self, exclude: Path) -> tuple[Path, ...]:
        """The other existing LR-04 captures, whose spend counts against the shared cap."""
        captures = (*(self.runs / run_id for run_id in RUN_IDS.values()), self.check_directory)
        return tuple(
            path / "resident.sqlite"
            for path in captures
            if path != exclude and (path / "resident.sqlite").is_file()
        )

    @property
    def run_id(self) -> str:
        return RUN_IDS[self.arm]

    @property
    def live_directory(self) -> Path:
        return self.runs / self.run_id

    @property
    def memory_on(self) -> bool:
        return self.arm == "on"

    @property
    def setup(self) -> WorldSetup:
        return self.setups[self.arm]

    @property
    def manifest(self) -> RunManifest:
        return RunManifest.capture(self.run_id, self.pack)

    def session(
        self,
        world: World,
        runtime: PartyRuntime | None,
        packets: PacketJournal,
        journal: Journal,
        caller: Caller,
    ) -> PartySession:
        return compose_party(
            world,
            identities={
                actor: ResidentIdentity(actor.title(), profile)
                for actor, profile in self.selected.items()
            },
            profiles=self.profiles,
            config=script_policy_config(self.config),
            sleep_ticks=self.config.actions.sleep_ticks,
            caller=caller,
            packets=packets,
            journal=journal,
            memory_on=self.memory_on,
            wording=self.wording,
            restored=runtime.continuation if runtime else None,
        )

    def preflight(self, implementation: str) -> bytes:
        """Pins of both arms, so one release covers the pair."""
        verbs = tuple(spec.shape for spec in initialize(self.pack, self.setup).pack.verbs.values())
        phenomena = tuple(self.pack.vocabulary.phenomena)
        wires = {}
        for kind in INSTRUCTIONS:
            contract = Contract(kind, verbs, self.wording, phenomena)
            wires[kind] = Settings(
                prompt_version=contract.prompt_version,
                prompt_sha256=digest(contract.instructions.encode()),
                schema_sha256=digest(contract.schema),
            ).model_dump(mode="json")
        arms = {}
        for key in ARMS:
            case = replace(self, arm=key)
            setup = case.setup.model_dump(mode="json")
            setup["terrain"]["opaque_terrains"] = sorted(case.setup.terrain.opaque_terrains)
            arms[key] = {
                "run_id": case.run_id,
                "live_directory": case.live_directory.resolve().as_posix(),
                "memory_on": case.memory_on,
                "manifest": case.manifest.model_dump(mode="json"),
                "setup_sha256": digest(json_bytes(setup)),
                "opening_sha256": digest(encode_snapshot(initialize(self.pack, case.setup))),
            }
        return json_bytes(
            {
                "task": self.task,
                "implementation_commit": implementation,
                "through": self.horizon,
                "seed": SEED,
                "compat": asdict(self.base.manifest),
                "roster_sha256": self.roster_sha256,
                "arms": arms,
                "provider_check": {
                    "run_id": CHECK_ID,
                    "live_directory": self.check_directory.resolve().as_posix(),
                },
                "residents": {
                    actor: {
                        "control": "model",
                        "profile_id": self.profiles[actor].profile_id,
                        "sha256": profile.sha256,
                    }
                    for actor, profile in self.selected.items()
                },
                "wires": wires,
                "cap_pico_cny": CAP_PICO,
            }
        )

    def display(self) -> Display:
        return Display(self.config, set(self.profiles))

    def bundle(self, display: Display) -> DisplayReplay:
        return display.bundle(self.setup, self.base.map_rows, self.profiles)

    def offline_transport(self) -> p3.ByteTransport:
        sx, sy = self.config.world.spring
        members = {}
        for row in self.config.residents:
            x, y = row.position
            tree = min(
                self.config.world.fruit_trees,
                key=lambda t: abs(t.position[0] - x) + abs(t.position[1] - y),
            )
            tx, ty = tree.position
            members[row.id.title()] = PilotFake(
                tuple(self.base.map_rows), tree.id, (tx, ty), (sx, sy)
            )
        return PartyFake(members)

    def authority(self, authorization: bytes, ledger: bytes, preflight: bytes) -> m14.Authority:
        return PartyAuthority.load(authorization, ledger, preflight)

    def budget(self, authority: m14.Authority, audit: AuditReader, journal: Journal) -> m14.Budget:
        return PartyBudget(authority, audit, journal, self.audits(self.live_directory))


class PartyAuthority(m14.Authority):
    @classmethod
    def load(cls, authorization: bytes, raw_ledger: bytes, preflight: bytes) -> "PartyAuthority":
        release = m14.ResidentRelease.model_validate_json(authorization)
        if (
            digest(preflight) != release.preflight_sha256
            or digest(raw_ledger) != release.ledger_sha256
        ):
            raise ValueError("release does not match the preflight and ledger pins")
        evidence = spend.read_evidence(raw_ledger)
        prior = spend.project(evidence)
        pin = PIN["provider"], PIN["model"], PIN["model_version"]
        tariff = next(
            (
                price
                for price in evidence.tariffs.get(pin, ())
                if price.effective_on <= release.dispatch_on <= price.through
            ),
            None,
        )
        if (
            tariff is None
            or (tariff.peak_cache_miss_per_million, tariff.peak_output_per_million)
            != m14.PEAK_RATES[1:]
        ):
            raise ValueError("released date requires the approved peak tariff and dated evidence")
        release.check_tariff(tariff)
        if (
            prior.remaining_pico is None
            or prior.settled_pico + prior.reserve_pico + release.max_cny > CAP_PICO
            or any(row.run_id in (*RUN_IDS.values(), CHECK_ID) for row in prior.runs)
        ):
            raise ValueError("release does not fit the LR-04 cap for both arms and the check")
        return cls(release, prior, tariff)


class PartyBudget(m14.Budget):
    """Admit an attempt only while all LR-04 spend, holds and its worst case fit the cap.

    The other captures (the provider check and the other arm) are read once, at the start:
    the live lock keeps them from running at the same time.
    """

    def __init__(
        self,
        authority: m14.Authority,
        audit: AuditReader,
        journal: Journal,
        siblings: tuple[Path, ...],
    ) -> None:
        super().__init__(authority, audit, journal)

        def ignore(_key: str, _data: bytes) -> None:
            pass

        self.sibling: tuple[m14.Account, ...] = ()
        for path in siblings:
            other = m14.Budget(authority, AuditReader(path), Journal(ignore, ignore))
            other.refresh()
            self.sibling += tuple(other.accounts.values())

    def admit(self, dispatch: Dispatch) -> str | None:
        self.refresh()
        authority = self.authority
        if not authority.release.covers(dispatch.started_at):
            return "outside_released_dispatch_window"
        accounts = (*self.sibling, *self.accounts.values())
        if any(row.held_pico_cny is None for row in accounts):
            return "unbounded_attempt_liability"
        spent = sum((row.settled_pico_cny or 0) + (row.held_pico_cny or 0) for row in accounts)
        candidate = authority.tariff.reserve(
            dispatch.sent.manifest.tokens_total, dispatch.settings.max_output_tokens
        )
        prior = authority.prior.settled_pico + authority.prior.reserve_pico
        if prior + spent + candidate > authority.release.max_cny:
            return "pilot_cap"
        return None


class PartyFake:
    """Offline Responses stand-in for five residents. Only the bytes sent drive the reply.

    Each resident is LR-02's `PilotFake` with its own state and its nearest fruit tree,
    picked by the name in the request's prefix.
    """

    def __init__(self, members: dict[str, PilotFake]) -> None:
        self.members = members
        self.counts: Counter[str] = Counter()

    def exchange(self, body: bytes, timeout_ms: int) -> p3.TransportResponse:
        request = json.loads(body)
        kind = request["text"]["format"]["name"]
        self.counts[kind] += 1
        words = request["input"][1]["content"]
        answer: dict[str, object]
        if kind == "decision" and self.counts[kind] % 15 == 0:
            answer = {"step": "recall", "query": "What do I remember about this place?"}
        elif kind in ("decision", "decision_after_recall"):
            name = re.search(r"Your name is (\w+)\.", words)
            if name is None:
                raise ValueError("fake decision text has no resident name")
            answer = self.members[name[1]].choose(words)
        elif kind in ("recall", "morning"):
            answer = {"ids": []}
        elif kind == "consolidation_selection":
            answer = {"read": []}
        else:
            answer = {"ops": []}
        message = {
            "type": "message",
            "role": "assistant",
            "status": "completed",
            "content": [{"type": "output_text", "text": json.dumps(answer)}],
        }
        return p3.TransportResponse(
            200,
            json_bytes({"model": p3.MODEL_ID, "status": "completed", "output": [message]}),
            True,
        )


def check_samples(capture: PartyCapture, case: PilotArm) -> tuple[Sample, ...]:
    """The first single-attempt, parsed request of each call kind in a fake capture.

    Each request is rebuilt from its parts, so its prompt and schema pins are the current
    code's. They must also equal the wires the release's preflight pins.
    """
    audit = capture.audit
    history = History(audit, audit.cursor())
    verbs = tuple(spec.shape for spec in EnginePack.from_pack(case.pack).verbs.values())
    phenomena = tuple(case.pack.vocabulary.phenomena)
    wires = read_json((capture.directory / "preflight.json").read_bytes())["wires"]
    samples: dict[CallKind, Sample] = {}
    for key in audit.keys(0, audit.cursor()):
        if not key.endswith(".prepared.json"):
            continue
        kind = PreparedRecord.model_validate_json(audit.read(key)).candidates[0].manifest.call_kind
        if kind in samples:
            continue
        prepared = history.request(key, verbs, phenomena)
        admitted = prepared.admitted
        attempts = list(history.attempts(prepared))
        if admitted is None or len(attempts) != 1:
            continue
        ((_, terminal),) = attempts
        if not isinstance(terminal, Terminal) or terminal.parsed_ref is None:
            continue
        if prepared.record.settings.model_dump(mode="json") != wires[kind]:
            raise ValueError(f"{kind}: sampled wire differs from the preflight's pin")
        check_wire(admitted.wire.body, prepared.contract)
        running = any(
            entry.source.id.endswith("/running")
            and history.read(entry.sha256).startswith(b"Running ")
            for entry in admitted.candidate.manifest.entries
        )
        raw = history.read(terminal.raw_output_ref) if terminal.raw_output_ref else b""
        samples[kind] = Sample(
            prepared, admitted.wire.body, admitted.wire.counted, running, terminal, raw
        )
    if samples.keys() != INSTRUCTIONS.keys():
        raise ValueError(f"capture lacks a sample of {sorted(INSTRUCTIONS.keys() - samples)}")
    return tuple(samples[kind] for kind in INSTRUCTIONS)


def provider_check(
    case: PilotArm,
    samples: Path,
    output: Path,
    caller: Caller,
    signed: tuple[m14.Authority, bytes, bytes] | None,
) -> dict[str, object]:
    """Send one request of each LR-03-version call kind; report whether every kind parsed.

    The requests come from a fake LR-04 capture made at the same implementation, so the
    capture's preflight is the release's preflight. With an authority, every attempt
    passes the shared LR-04 budget and its spend counts against the cap. The check writes
    its own capture (prepared, dispatch, terminal and spend facts) and a ledger bundle.
    """
    source = checked_capture(samples, case)
    picked = check_samples(source, case)
    output.mkdir()  # Exclusive: a check cannot be restarted into the same directory.
    atomic_create(output / "preflight.json", (samples / "preflight.json").read_bytes())
    writer = AuditWriter(output / "resident.sqlite")
    journal = Journal(writer.keep, writer.create)
    audit = AuditReader(writer.path)
    budget = None
    base = None
    if signed is not None:
        authority, authorization, base = signed
        atomic_create(output / "release.json", authorization)
        atomic_create(output / "ledger-base.json", base)
        budget = PartyBudget(authority, audit, journal, case.audits(output))
    history = History(source.audit, source.audit.cursor())
    stopped = None
    with dispatch_admission(budget.admit) if budget else nullcontext():
        try:
            # `live=True` sends each request without comparing with the fake's replies.
            execute(picked, history, journal, caller, live=True)
        except BudgetStop as stop:
            stopped = stop.reason
        finally:
            if budget:
                budget.refresh()
    terminals = {}
    dispatches: dict[str, int] = {}
    for key in audit.keys(0, audit.cursor()):
        if key.endswith(".dispatch.json"):
            claim = Dispatch.model_validate_json(audit.read(key))
            kind = claim.sent.manifest.call_kind
            dispatches[kind] = dispatches.get(kind, 0) + 1
        elif key.endswith(".terminal.json"):
            terminal = Terminal.model_validate_json(audit.read(key))
            terminals[terminal.call_id, terminal.n] = terminal
    by_kind: dict[str, dict[str, object]] = {}
    for sample in picked:
        call_id = sample.prepared.record.call.call_id
        rows = [t for (cid, _), t in sorted(terminals.items()) if cid == call_id]
        by_kind[sample.kind] = {
            "prompt_version": sample.prepared.record.settings.prompt_version,
            "attempts": dispatches.get(sample.kind, 0),
            "outcomes": [row.error or row.error_class or "parsed" for row in rows],
            "statuses": [row.status for row in rows],
            "parsed": any(row.parsed_ref is not None for row in rows),
        }
    passed = stopped is None and all(row["parsed"] for row in by_kind.values())
    bundle = m14.ledger_bundle(audit, base, audit.cursor(), output, CHECK_ID)
    ledger = spend.project(spend.read_evidence(bundle))
    run = next(row for row in ledger.runs if row.run_id == CHECK_ID)
    report: dict[str, object] = {
        "run_id": CHECK_ID,
        "mode": run.mode,
        "samples_audit_sha256": digest(source.audit.path.read_bytes()),
        "preflight_sha256": digest((output / "preflight.json").read_bytes()),
        "budget_stop": stopped,
        "by_kind": by_kind,
        "settled_pico_cny": sum(a.settled_pico or 0 for c in run.calls for a in c.attempts),
        "reserve_pico_cny": sum(a.reserve_pico or 0 for c in run.calls for a in c.attempts),
        "passed": passed,
    }
    store_once(output / "sanitized-evidence.json", bundle)
    store_once(output / "result.json", json_bytes(report))
    return report


def check_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=provider_check.__doc__)
    parser.add_argument("command")
    parser.add_argument("--samples", type=Path, required=True, help="fake LR-04 capture")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--live", action="store_true", help="use the released live transport")
    parser.add_argument("--release", type=Path)
    parser.add_argument("--ledger", type=Path)
    parser.add_argument(
        "--lock", type=Path, help="host-wide heavy lock (default: <temp root>/li-heavy.lock)"
    )
    args = parser.parse_args(argv)
    try:
        case = PilotArm.load("on")
        output: Path = args.out.resolve()
        if args.live != (args.release is not None and args.ledger is not None):
            raise ValueError("a live check requires both --release and --ledger, and only it")
        if not args.live:
            caller = Caller(case.offline_transport(), FakeClock(), lambda _: None)
            report = provider_check(case, args.samples, output, caller, None)
        else:
            if output != case.check_directory.resolve():
                raise ValueError(f"live check must write to {case.check_directory}")
            preflight = (args.samples / "preflight.json").read_bytes()
            m14.implementation(read_json(preflight)["implementation_commit"], check_sources=True)
            authorization, base = args.release.read_bytes(), args.ledger.read_bytes()
            authority = case.authority(authorization, base, preflight)
            clock = SystemClock()
            if not authority.release.covers(clock.now()):
                raise ValueError("outside the owner's released UTC dispatch window")
            key = os.environ.get("DEEPSEEK_API_KEY")
            if not key:
                raise ValueError("DEEPSEEK_API_KEY must be set in the live process environment")
            transport = ProtectedTransport(p3.HTTPSByteTransport(key), key.encode(), lambda: None)
            with m14.lock(heavy_lock_path(args.lock, output), case.task):
                report = provider_check(
                    case,
                    args.samples,
                    output,
                    Caller(transport, clock, sleep),
                    (authority, authorization, base),
                )
        print(json_bytes(report).decode())
        return 0 if report["passed"] else 1
    except (OSError, ValueError, RuntimeError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Provider check stopped: {exc}\n")
    return 1


def entry() -> int:
    if sys.argv[1:2] == ["provider-check"]:
        return check_command(sys.argv[1:])
    return main(PilotArm.load, ARMS, __doc__ or "")


if __name__ == "__main__":
    raise SystemExit(entry())
