"""Run, verify and export LR-02: one model resident in starter-v1 with two craft companions.

Ella is the model resident, with memory on. Mia and Ryan follow their craft itineraries
(`sim/v2/scenarios/craft/route.py`) through the policy-host port. A blocked or finished
itinerary waits. The capture, replay and export code is M14's (`live_resident.py`). The
paid pilot is capped at CNY 5 by the owner's release; offline runs use `PilotFake`.

    uv run --directory backend python -m living_island.sim.v2.harness.starter_resident \\
        run --out ../runs/lr02-fake
"""

import argparse
import json
import re
import sys
from collections import Counter, deque
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from functools import cache
from pathlib import Path
from typing import Self

from living_island.agents.llm import provider as p3
from living_island.agents.types import OwnProfile, PolicyConfig
from living_island.agents.v2.calls.contracts import (
    INSTRUCTIONS,
    P35_WORDING,
    CallKind,
    Contract,
    digest,
    json_bytes,
)
from living_island.agents.v2.calls.guard import PreparedRecord, Settings
from living_island.agents.v2.calls.journal import Journal
from living_island.agents.v2.calls.provider import Dispatch, Terminal
from living_island.agents.v2.calls.wire import RESERVE
from living_island.agents.v2.context.prefix import ResidentIdentity
from living_island.agents.v2.decision.caller import Caller
from living_island.analysis import v2_spend as spend
from living_island.contract.display_v3 import DisplayReplay
from living_island.memory.v2.profiles import SelectedProfile
from living_island.persistence.v2.audit import AuditReader
from living_island.persistence.v2.journal import PacketJournal
from living_island.persistence.v2.manifest import RunManifest
from living_island.sim.v2.cli import PACK, ROOT, VOCABULARY, build_world_setup
from living_island.sim.v2.compat.config import BoundCompatPack, load_compat_pack
from living_island.sim.v2.compat.policy_config import script_policy_config
from living_island.sim.v2.compat.policy_host import PolicyCheckpoint, PolicyHost, _Proposal
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness.checkpoint import Runtime
from living_island.sim.v2.harness.composition import compose
from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.harness.provider_check import PIN, Sample, check_wire, fake_check
from living_island.sim.v2.harness.replay import History
from living_island.sim.v2.harness.session import ResidentSession
from living_island.sim.v2.scenarios.craft import SEED
from living_island.sim.v2.scenarios.craft.route import DRINK, ROUTES, START, Step
from living_island.sim.v2.scenarios.craft.script import CraftScript, turn
from living_island.sim.v2.turns import TurnRequest
from living_island.world.content import EffectiveConfig
from living_island.world.v2 import protocol as wap
from living_island.world.v2.engine import ResidentSetup, World, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot
from living_island.world.v2.engine.validate import EnginePack, WorldSetup
from living_island.world.v2.rules import Pack, load_pack, load_vocabulary
from living_island.world.v2.rules.schema import content_hash

ACTOR = "ella"
COMPANIONS = ("mia", "ryan")
RUN_ID = "lr02-starter-ella"
LIVE_DIRECTORY = ROOT / "runs" / RUN_ID
DAY = m14.DAY
HORIZON = 3 * DAY
# Owner decision, 2026-12-10: the paid pilot spends at most CNY 5 in all.
CAP_PICO = 5 * spend.PICO_PER_CNY
LOW = ("critical", "low")
REST = Step("rest while waiting", "act", "rest")
type Point = tuple[int, int]
# The approved peak rates in pico-CNY per token (M14, CNY 2 and 8 per million).
PEAK_INPUT, PEAK_OUTPUT = m14.PEAK_RATES[1:]


class ScriptedCompanion(PolicyHost):
    """A craft itinerary behind the policy-host port.

    The itinerary position is this host's decision ordinal, so the M14 checkpoint,
    restore and replay code carry it unchanged. The companion sees only its own packet.
    While its itinerary is blocked or finished it rests (six ticks, so the model
    resident does not see a new wait every tick), and drinks when thirsty (LR-02 design
    note). Both itineraries end beside the spring, so the drink succeeds there.
    """

    _next: int

    def ingest(self, packet: wap.BoundaryDelivery) -> None:
        pass

    def interruption(self, packet: wap.BoundaryDelivery) -> None:
        return None

    def propose(self, request: TurnRequest, run_id: str, *, fallback: bool = False) -> _Proposal:
        actor = request.delivery.actor_id
        script = CraftScript({"positions": {actor: self._state.ordinal}})
        choice = script.choose(request)
        self._next = script.positions[actor]
        if self._next == self._state.ordinal:
            view = request.delivery.perception
            bands = {need.need_id: need.band for need in view.needs}
            reflex = DRINK if bands["hydration"] in LOW else REST
            choice = turn(reflex, view) or choice
        return _Proposal(request.bind(choice), None, None, ())

    def commit(self, proposal: _Proposal) -> None:
        self._state = self._state.model_copy(update={"ordinal": self._next})


@dataclass(frozen=True)
class StarterCase:
    run_id = RUN_ID
    actor = ACTOR
    horizon = HORIZON
    live_directory = LIVE_DIRECTORY
    task = "LR-02"
    # LR-02 keeps the P3.5 prompt and template versions (LR-03 pins new ones per case).
    wording = P35_WORDING

    base: BoundCompatPack
    pack: Pack
    config: EffectiveConfig
    setup: WorldSetup
    profiles: dict[str, OwnProfile]
    selected: SelectedProfile
    manifest: RunManifest

    @classmethod
    def load(cls) -> Self:
        vocabulary = load_vocabulary(VOCABULARY)
        base = load_compat_pack(
            ROOT / "content/worlds/default.toml",
            PACK,
            vocabulary,
            map_path=ROOT / "content/worlds/default-island.map",
            seed=SEED,
        )
        pack = load_pack(PACK.with_name("starter-v1"), vocabulary, bindings=base.bindings)
        config = EffectiveConfig.model_validate(base.config)
        setup = build_world_setup(base, config, pack_ids=pack.pack_ids)
        residents = tuple(
            ResidentSetup(id=actor, position=wap.Coord(x=x, y=y)) for actor, (x, y) in START.items()
        )
        setup = setup.model_copy(update={"residents": residents, "run_id": cls.run_id})
        profiles = {
            row.id: OwnProfile(profile_id=row.profile_id, initial_goal=row.initial_goal)
            for row in config.residents
        }
        selected = SelectedProfile.load(
            ROOT / f"content/characters/v2/{profiles[ACTOR].profile_id}.json"
        )
        return cls(
            base, pack, config, setup, profiles, selected, RunManifest.capture(cls.run_id, pack)
        )

    def companion_host(
        self,
        config: PolicyConfig,
        profile: OwnProfile,
        sleep_ticks: int,
        state: PolicyCheckpoint | None,
    ) -> PolicyHost:
        return ScriptedCompanion(config, profile, sleep_ticks, restored=state)

    def session(
        self,
        world: World,
        runtime: Runtime | None,
        packets: PacketJournal,
        journal: Journal,
        caller: Caller,
    ) -> ResidentSession:
        policy = script_policy_config(self.config)
        sleep_ticks = self.config.actions.sleep_ticks

        def companion(_key: str, profile: OwnProfile, state: PolicyCheckpoint | None) -> PolicyHost:
            return self.companion_host(policy, profile, sleep_ticks, state)

        return compose(
            world,
            actor=ACTOR,
            identity=ResidentIdentity("Ella", self.selected),
            profiles=self.profiles,
            config=policy,
            sleep_ticks=sleep_ticks,
            caller=caller,
            packets=packets,
            journal=journal,
            memory_on=True,
            restored=runtime.continuation if runtime else None,
            companion=companion,
            wording=self.wording,
        )

    def preflight(self, implementation: str) -> bytes:
        world = initialize(self.pack, self.setup)
        verbs = tuple(spec.shape for spec in world.pack.verbs.values())
        setup = self.setup.model_dump(mode="json")
        setup["terrain"]["opaque_terrains"] = sorted(self.setup.terrain.opaque_terrains)
        phenomena = tuple(world.pack.source.vocabulary.phenomena)
        wires = {}
        for kind in INSTRUCTIONS:
            contract = Contract(kind, verbs, self.wording, phenomena)
            wires[kind] = Settings(
                prompt_version=contract.prompt_version,
                prompt_sha256=digest(contract.instructions.encode()),
                schema_sha256=digest(contract.schema),
            ).model_dump(mode="json")
        return json_bytes(
            {
                "task": self.task,
                "implementation_commit": implementation,
                "live_directory": self.live_directory.resolve().as_posix(),
                "manifest": self.manifest.model_dump(mode="json"),
                "through": self.horizon,
                "seed": SEED,
                "compat": asdict(self.base.manifest),
                "setup_sha256": digest(json_bytes(setup)),
                "opening_sha256": digest(encode_snapshot(world)),
                "residents": {
                    ACTOR: {
                        "control": "model",
                        "memory_on": True,
                        "profile_id": self.profiles[ACTOR].profile_id,
                        "sha256": self.selected.sha256,
                    },
                    **{
                        actor: {
                            "control": "script",
                            "memory_on": False,
                            "itinerary_sha256": content_hash(
                                [repr(step) for step in ROUTES[actor]]
                            ),
                        }
                        for actor in COMPANIONS
                    },
                },
                "wires": wires,
                "cap_pico_cny": CAP_PICO,
            }
        )

    def display(self) -> Display:
        return Display(self.config, {ACTOR}, COMPANIONS)

    def bundle(self, display: Display) -> DisplayReplay:
        return display.bundle(self.setup, self.base.map_rows, START)

    def offline_transport(self) -> p3.ByteTransport:
        spring = self.config.world.spring
        tree = min(
            self.config.world.fruit_trees,
            key=lambda row: abs(row.position[0] - spring[0]) + abs(row.position[1] - spring[1]),
        )
        tx, ty = tree.position
        sx, sy = spring
        return PilotFake(tuple(self.base.map_rows), tree.id, (tx, ty), (sx, sy))

    def authority(self, authorization: bytes, ledger: bytes, preflight: bytes) -> m14.Authority:
        return PilotAuthority.load(authorization, ledger, preflight)

    def budget(self, authority: m14.Authority, audit: AuditReader, journal: Journal) -> m14.Budget:
        return PilotBudget(authority, audit, journal)


class PilotAuthority(m14.Authority):
    @classmethod
    def load(cls, authorization: bytes, raw_ledger: bytes, preflight: bytes) -> "PilotAuthority":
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
            or (
                tariff.peak_cache_miss_per_million,
                tariff.peak_output_per_million,
            )
            != m14.PEAK_RATES[1:]
        ):
            raise ValueError("released date requires the approved peak tariff and dated evidence")
        release.check_tariff(tariff)
        if (
            prior.remaining_pico is None
            or prior.settled_pico + prior.reserve_pico + release.max_cny > CAP_PICO
            or any(row.run_id == RUN_ID for row in prior.runs)
        ):
            raise ValueError("release does not fit the LR-02 CNY 5 cap")
        return cls(release, prior, tariff)


class PilotBudget(m14.Budget):
    """Admit an attempt only if settled, held and its own worst case stay inside the cap."""

    def admit(self, dispatch: Dispatch) -> str | None:
        self.refresh()
        authority = self.authority
        if not authority.release.covers(dispatch.started_at):
            return "outside_released_dispatch_window"
        if any(row.held_pico_cny is None for row in self.accounts.values()):
            return "unbounded_attempt_liability"
        spent = sum(
            (row.settled_pico_cny or 0) + (row.held_pico_cny or 0) for row in self.accounts.values()
        )
        candidate = authority.tariff.reserve(
            dispatch.sent.manifest.tokens_total, dispatch.settings.max_output_tokens
        )
        prior = authority.prior.settled_pico + authority.prior.reserve_pico
        if prior + spent + candidate > authority.release.max_cny:
            return "pilot_cap"
        return None


@cache
def route(rows: tuple[str, ...], start: Point, goal: Point) -> list[Point]:
    """Walkable waypoints on the registered map, for the offline fake only."""
    queue = deque([start])
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    while queue:
        point = queue.popleft()
        if point == goal:
            path = []
            while point != start:
                path.append(point)
                point = parent[point]  # type: ignore[assignment]
            return path[::-1]
        x, y = point
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= ny < len(rows)
                and 0 <= nx < len(rows[ny])
                and rows[ny][nx] not in "~^S"
                and (nx, ny) not in parent
            ):
                parent[nx, ny] = point
                queue.append((nx, ny))
    raise ValueError(f"no route between {start} and {goal}")


def intent(
    action: str = "act",
    *,
    verb: str | None = None,
    target: dict[str, object] | None = None,
    inputs: Sequence[dict[str, object]] = (),
    params: dict[str, object] | None = None,
    reason: str | None = None,
    **fields: object,
) -> dict[str, object]:
    choice: dict[str, object] = (
        {"kind": "continue"}
        if action == "continue"
        else {
            "kind": "intent",
            "intent": {
                "action": action,
                "verb": verb,
                "target": target,
                "reason": reason,
                "inputs": list(inputs),
                "instruments": [],
                "params": params or {},
            },
        }
    )
    turn: dict[str, object] = {
        "step": "act",
        "action": choice,
        "utterance": None,
        "intention": None,
        "mute": [],
        "cite": [],
    }
    return {**turn, **fields}


class PilotFake:
    """Offline Responses stand-in for the pilot. Only the bytes sent drive the reply.

    Ella walks between the spring and the nearest fruit tree, drinks, gathers, eats and
    sleeps. She states an intention and greets the others once, and asks for a recall on
    a fixed cadence, so every call kind and a model self-report occur offline.
    """

    def __init__(
        self,
        rows: tuple[str, ...],
        tree_id: str,
        tree: tuple[int, int],
        spring: tuple[int, int],
    ) -> None:
        self.rows = rows
        self.tree_id = tree_id
        self.orchard = (tree[0] - 1, tree[1])
        self.water = (spring[0], spring[1] + 1)
        self.forage = False
        self.counts: Counter[str] = Counter()
        self.turns = 0

    def waypoint(self, current: Point, goal: Point, state: str) -> dict[str, object]:
        """Walk the route as far as the explored map shows it, else one step into the unknown."""
        origin = re.search(r"Explored map from \((\d+),(\d+)\):\n(.*?)\n@ you", state, re.S)
        if origin is None:
            raise ValueError("fake decision text has no explored map")
        left, top = int(origin[1]), int(origin[2])
        explored = origin[3].splitlines()
        path = route(self.rows, current, goal)
        destination = current
        for x, y in path:
            row, column = y - top, x - left
            if not (0 <= row < len(explored) and 0 <= column < len(explored[row])):
                break
            if explored[row][column] == "?":
                break
            destination = (x, y)
        if destination == current:
            destination = path[0]
        position = dict(zip("xy", destination, strict=True))
        return intent("move_to", target={"kind": "tile", "position": position})

    def choose(self, words: str) -> dict[str, object]:
        self.turns += 1
        state = words.rsplit("Turn reasons: ", 1)[1]
        if self.turns == 1:
            return intent(
                "wait",
                intention={"set": "Find water, then food."},
                utterance={
                    "speech_act": "statement",
                    "text": "Good morning. I am going to the spring.",
                    "addressee_id": None,
                    "terms": None,
                    "in_reply_to": None,
                },
            )
        if "Continue or replace this action" in state:
            return intent("continue")
        found = re.search(r"You are at \((\d+),(\d+)\)", state)
        if found is None:
            raise ValueError("fake decision text has no position")
        x, y = map(int, found.groups())
        position = (x, y)
        body = re.search(r"You feel ([^\n]+)", state)
        feeling = body[1] if body else ""
        hungry = any(word + " satiety" in feeling for word in ("critical", "low", "moderate"))
        thirsty = any(word + " hydration" in feeling for word in ("critical", "low"))
        if re.search(r"(?m)^(?:Carrying: )?[\w:.-]+ \(fruit(?:,|\))", state):
            return intent(
                verb="eat",
                inputs=[{"item": {"kind": "held", "archetype_id": "fruit"}, "quantity": 1}],
                reason="I am hungry and have fruit.",
            )
        if position == self.water and "strong hydration" not in feeling:
            return intent(verb="drink", reason="I am by the spring.")
        if position == self.water and hungry and not thirsty:
            self.forage = True
        if self.forage and position == self.orchard:
            self.forage = False
            return intent(
                verb="gather", target={"kind": "entity", "id": self.tree_id}, reason="Fruit."
            )
        goal = self.orchard if self.forage and not thirsty else self.water
        if position != goal:
            return self.waypoint(position, goal, state)
        return intent(verb="sleep", params={"duration_ticks": 48})

    def exchange(self, body: bytes, timeout_ms: int) -> p3.TransportResponse:
        request = json.loads(body)
        kind = request["text"]["format"]["name"]
        self.counts[kind] += 1
        words = request["input"][1]["content"]
        answer: dict[str, object]
        if kind == "decision" and self.counts[kind] % 15 == 0:
            answer = {"step": "recall", "query": "What do I remember about this place?"}
        elif kind in ("decision", "decision_after_recall"):
            answer = self.choose(words)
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


def provider_check(
    directory: Path, load: Callable[[], StarterCase] = StarterCase.load
) -> dict[str, object]:
    """M14's DL-06 offline check on starter-v1 wires, sampled from a fake pilot capture.

    One prepared request of each call kind is rebuilt from the capture, checked for the
    single-copy stateless wire form, and sent again on the fake transport with a reasoning
    item. Nothing is dispatched to a provider.
    """
    case = load()
    capture = m14.checked_capture(directory, case)
    audit = capture.audit
    history = History(audit, audit.cursor())
    verbs = tuple(spec.shape for spec in EnginePack.from_pack(case.pack).verbs.values())
    phenomena = tuple(case.pack.vocabulary.phenomena)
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
        if not isinstance(terminal, Terminal) or terminal.raw_output_ref is None:
            continue
        check_wire(admitted.wire.body, prepared.contract)
        running = any(
            entry.source.id.endswith("/running")
            and history.read(entry.sha256).startswith(b"Running ")
            for entry in admitted.candidate.manifest.entries
        )
        samples[kind] = Sample(
            prepared,
            admitted.wire.body,
            admitted.wire.counted,
            running,
            terminal,
            history.read(terminal.raw_output_ref),
        )
    if samples.keys() != INSTRUCTIONS.keys():
        raise ValueError(f"capture lacks a sample of {sorted(INSTRUCTIONS.keys() - samples)}")
    ordered = tuple(samples[kind] for kind in INSTRUCTIONS)
    fake_check(ordered, history)
    return {
        "capture_preflight_sha256": digest((directory / "preflight.json").read_bytes()),
        "audit_sha256": digest(audit.path.read_bytes()),
        "requests": {
            sample.kind: {
                "prepared": sample.prepared.cursor,
                "wire_sha256": digest(sample.body),
                "sent_bytes": len(sample.body),
                "input_bound": sample.input_bound,
                "attempts": sample.attempts,
                "first_attempt_hold_pico_cny": PEAK_INPUT * sample.input_bound
                + PEAK_OUTPUT * RESERVE,
                "settings": sample.prepared.record.settings.model_dump(mode="json"),
            }
            for sample in ordered
        },
    }


def main() -> int:
    if sys.argv[1:2] == ["provider-check"]:
        parser = argparse.ArgumentParser(description=provider_check.__doc__)
        parser.add_argument("command")
        parser.add_argument("--out", type=Path, required=True, help="fake pilot capture")
        args = parser.parse_args()
        try:
            print(json_bytes(provider_check(args.out)).decode())
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Provider check stopped: {exc}\n")
        return 0
    return m14.main(StarterCase.load, __doc__)


if __name__ == "__main__":
    raise SystemExit(main())
