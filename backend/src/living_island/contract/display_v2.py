"""Portable public projection of verified v2 runs. See display-envelope-v0.2."""

import re
from collections.abc import Sequence
from typing import Annotated, Literal, Protocol, Self

from pydantic import Field, model_validator

from living_island.agents.v2.calls.contracts import ClearIntention, SetIntention
from living_island.contract.replay import (
    ConditionBounds,
    DisplayFrame,
    ReplayClock,
    ReplayMap,
    ReplayResident,
    map_hash_of,
)
from living_island.world.protocol import Coord, NonNegInt, Sha256Hex
from living_island.world.v2 import protocol as wap


class Resident(ReplayResident):
    control: Literal["model", "rule"]


class SelfReport(wap.ProtocolModel):
    tick: wap.Tick
    resident_id: str
    turn_id: wap.TurnId
    call_id: str
    intention: SetIntention | ClearIntention | None
    reason: str | None


class SpokenPayload(wap.Utterance):
    utterance_id: str


class HeardPayload(wap.ProtocolModel):
    utterance_id: str
    listener_id: str


class AgreementPayload(wap.ProtocolModel):
    agreement_id: str
    proposal_id: str
    acceptance_id: str
    terms: wap.Terms


class Endpoint(wap.ProtocolModel):
    kind: Literal["held", "tile", "in", "store"]
    id: str


class TransferPayload(wap.ProtocolModel):
    item_id: str
    archetype_id: str
    quantity: wap.Quantity
    from_: Endpoint = Field(alias="from")
    to: Endpoint
    via: str
    owner_before: str | None
    owner_after: str | None


class MovePayload(wap.ProtocolModel):
    from_: Coord = Field(alias="from")
    to: Coord
    step_cost_units: wap.Quantity


class ActionPayload(wap.ProtocolModel):
    action: wap.Action


class StartedPayload(ActionPayload):
    verb: str | None
    turn_id: wap.TurnId
    duration_ticks: wap.Tick | None


class FailedPayload(ActionPayload):
    verb: str | None
    failure_code: wap.FailureCode


class StoppedPayload(ActionPayload):
    verb: str | None
    by: Literal["actor", "world"]
    reason: wap.HardStop | None


class SettlementPayload(wap.Settlement):
    verb: str
    phenomena: list[str]


class DeathPayload(wap.ProtocolModel):
    resident_id: str
    position: Coord
    cause: str


class CorpsePayload(wap.ProtocolModel):
    corpse_id: str
    resident_id: str
    position: Coord


class Event(wap.ProtocolModel):
    event_id: str
    tick: wap.Tick
    seq_in_tick: wap.Tick
    actor_id: str | None
    target_id: str | None
    intent_id: wap.IntentId | None
    llm_call_id: str | None
    caused_by_event_ids: list[str]


class SpokenLine(Event):
    """A spoken row of either display version. Each version narrows its speech origins."""

    type: Literal["utterance_spoken"]
    payload: SpokenPayload
    speech_origin: str


class Spoken(SpokenLine):
    speech_origin: Literal["model", "fallback", "rule"]


class Heard(Event):
    type: Literal["utterance_heard"]
    payload: HeardPayload


class Agreement(Event):
    type: Literal["agreement_accepted"]
    payload: AgreementPayload


class Transfer(Event):
    type: Literal["item_transferred"]
    payload: TransferPayload


class Move(Event):
    type: Literal["resident_moved"]
    payload: MovePayload


class Started(Event):
    type: Literal["action_started"]
    payload: StartedPayload


class Succeeded(Event):
    type: Literal["action_succeeded"]
    payload: ActionPayload


class Failed(Event):
    type: Literal["action_failed"]
    payload: FailedPayload


class Stopped(Event):
    type: Literal["action_stopped"]
    payload: StoppedPayload


class Settled(Event):
    type: Literal["act_settled"]
    payload: SettlementPayload


class Death(Event):
    type: Literal["resident_died"]
    payload: DeathPayload


class Corpse(Event):
    type: Literal["corpse_created"]
    payload: CorpsePayload


DisplayEvent = Annotated[
    Spoken
    | Heard
    | Agreement
    | Transfer
    | Move
    | Started
    | Succeeded
    | Failed
    | Stopped
    | Settled
    | Death
    | Corpse,
    Field(discriminator="type"),
]


# Select exactly the public fields, including WAP aliases such as "from".
PUBLIC_PAYLOADS: dict[str, type[wap.ProtocolModel]] = {
    "utterance_spoken": SpokenPayload,
    "utterance_heard": HeardPayload,
    "agreement_accepted": AgreementPayload,
    "item_transferred": TransferPayload,
    "resident_moved": MovePayload,
    "action_started": StartedPayload,
    "action_succeeded": ActionPayload,
    "action_failed": FailedPayload,
    "action_stopped": StoppedPayload,
    "act_settled": SettlementPayload,
    "resident_died": DeathPayload,
    "corpse_created": CorpsePayload,
}


class NeedThresholds(wap.ProtocolModel):
    urgent_satiety_below: NonNegInt
    urgent_hydration_below: NonNegInt
    urgent_stamina_below: NonNegInt


class DisplayReplay(wap.ProtocolModel):
    replay_schema_version: Literal["display/0.2"]
    run_id: str
    world_id: str
    config_hash: Sha256Hex
    map_hash: Sha256Hex
    clock: ReplayClock
    condition_bounds: ConditionBounds
    need_thresholds: NeedThresholds
    map: ReplayMap
    residents: list[Resident]
    frames: Annotated[list[DisplayFrame], Field(min_length=1)]
    events: list[DisplayEvent]
    self_reports: list[SelfReport]

    @model_validator(mode="after")
    def check_projection(self) -> Self:
        check_projection(self)
        return self


class Controlled(Protocol):
    @property
    def id(self) -> str: ...
    @property
    def control(self) -> str: ...


class Projection(Protocol):
    """The members that both display versions share and check alike."""

    @property
    def run_id(self) -> str: ...
    @property
    def map_hash(self) -> str: ...
    @property
    def condition_bounds(self) -> ConditionBounds: ...
    @property
    def need_thresholds(self) -> NeedThresholds: ...
    @property
    def map(self) -> ReplayMap: ...
    @property
    def residents(self) -> Sequence[Controlled]: ...
    @property
    def frames(self) -> Sequence[DisplayFrame]: ...
    @property
    def events(self) -> Sequence[Event]: ...
    @property
    def self_reports(self) -> Sequence[SelfReport]: ...


def check_tile(replay: Projection, x: int, y: int) -> None:
    if not (0 <= x < replay.map.width and 0 <= y < replay.map.height):
        raise ValueError("coords: position outside the map")


def check_projection(replay: Projection) -> None:
    for name, value in replay.need_thresholds:
        if value > replay.condition_bounds.max_value:
            raise ValueError(f"need_thresholds.{name} exceeds condition_bounds.max_value")
    if replay.map_hash != map_hash_of(replay.map.rows):
        raise ValueError("map_hash: differs from recorded rows")
    roster = [r.id for r in replay.residents]
    if roster != sorted(set(roster)):
        raise ValueError("residents: roster must be unique and sorted")
    tree_tiles = {
        (x, y)
        for y, row in enumerate(replay.map.rows)
        for x, symbol in enumerate(row)
        if symbol == "F"
    }
    trees = [(t.id, t.position) for t in replay.frames[0].fruit_trees]
    if len(trees) != len(tree_tiles) or {(p.x, p.y) for _, p in trees} != tree_tiles:
        raise ValueError("trees: expected one tree per F tile")
    cursor = 0
    for tick, frame in enumerate(replay.frames):
        if frame.tick != tick:
            raise ValueError("frame_ticks: expected consecutive frames from zero")
        if [r.id for r in frame.residents] != roster:
            raise ValueError("frame_residents: frame differs from roster")
        if [(t.id, t.position) for t in frame.fruit_trees] != trees:
            raise ValueError("trees: tree identities or locations changed")
        for r in frame.residents:
            if max(r.satiety, r.hydration, r.stamina, r.health) > replay.condition_bounds.max_value:
                raise ValueError("conditions: resident need exceeds bounds")
        for c in frame.corpses:
            if c.resident_id not in roster:
                raise ValueError("entity_refs: unknown corpse resident")
        positions = [r.position for r in frame.residents]
        positions.extend(pile.position for pile in frame.ground_fruit)
        positions.extend(c.position for c in frame.corpses)
        if frame.ground_canteen:
            positions.append(frame.ground_canteen.position)
        for point in positions:
            check_tile(replay, point.x, point.y)
        span = frame.event_range
        end = cursor + span.count
        if (
            span.first_index != cursor
            or end > len(replay.events)
            or any(e.tick != tick for e in replay.events[cursor:end])
        ):
            raise ValueError("event_range: slice differs from frame")
        cursor = end
    if cursor != len(replay.events):
        raise ValueError("event_range: frames do not cover all events")
    tree_ids = {t for t, _ in trees}
    corpse_ids = {c.id for f in replay.frames for c in f.corpses}
    corpse_ids.update(e.payload.corpse_id for e in replay.events if isinstance(e, Corpse))
    if set(roster) & (tree_ids | corpse_ids) or tree_ids & corpse_ids:
        raise ValueError("namespaces: resident, tree or corpse identities collide")
    check_events(replay)
    controls = {r.id: r.control for r in replay.residents}
    prior = None
    turns = set()
    calls = set()
    for report in replay.self_reports:
        order = (report.tick, report.resident_id, report.turn_id)
        if (
            prior is not None
            and order <= prior
            or report.tick >= len(replay.frames) - 1
            or controls.get(report.resident_id) != "model"
            or report.turn_id in turns
            or report.call_id in calls
            or report.intention is None
            and report.reason is None
        ):
            raise ValueError("self_reports: invalid report identity, order or contents")
        prior = order
        turns.add(report.turn_id)
        calls.add(report.call_id)


def check_events(replay: Projection) -> None:
    spoken: dict[str, SpokenLine] = {}
    controls = {r.id: r.control for r in replay.residents}
    causal_id = re.compile(re.escape(replay.run_id) + r":([0-9]{10,}):([0-9]{6,})")
    prior = (-1, -1)
    for event in replay.events:
        order = (event.tick, event.seq_in_tick)
        if order <= prior:
            raise ValueError("event_order: duplicate or unordered event")
        prior = order
        for ref in event.caused_by_event_ids:
            match = causal_id.fullmatch(ref)
            if match is None or (int(match[1]), int(match[2])) >= order:
                raise ValueError("causal_refs: expected an earlier WAP event in this run")
        if event.event_id != f"{replay.run_id}:{event.tick:010d}:{event.seq_in_tick:06d}":
            raise ValueError("event_id: event identity differs from run and cursor")
        if event.actor_id is not None and event.actor_id not in controls:
            raise ValueError("entity_refs: unknown actor")
        if isinstance(event, SpokenLine):
            line = event.payload
            if (
                event.event_id != line.utterance_id
                or event.actor_id not in controls
                or line.addressee_id != event.target_id
                or line.addressee_id is not None
                and line.addressee_id not in controls
                or (event.speech_origin == "rule") != (controls[event.actor_id] == "rule")
            ):
                raise ValueError("utterance_refs: speech identity or controller differs")
            if line.in_reply_to is not None:
                asked = spoken.get(line.in_reply_to)
                if (
                    asked is None
                    or asked.payload.speech_act != "propose"
                    or asked.actor_id != line.addressee_id
                    or asked.payload.addressee_id != event.actor_id
                ):
                    raise ValueError("utterance_refs: reply must address its earlier proposal")
            if line.terms:
                terms = line.terms
                if {terms.promisor_id, terms.promisee_id} != {
                    event.actor_id,
                    line.addressee_id,
                }:
                    raise ValueError("utterance_refs: terms differ from participants")
                if terms.what.kind == "be_at":
                    check_tile(replay, terms.what.position.x, terms.what.position.y)
            spoken[event.event_id] = event
        elif isinstance(event, Heard):
            heard = spoken.get(event.payload.utterance_id)
            if (
                heard is None
                or heard.tick != event.tick
                or event.target_id != heard.actor_id
                or event.actor_id != event.payload.listener_id
            ):
                raise ValueError("utterance_refs: hearing must reference the emitted line")
        elif isinstance(event, Agreement):
            agreement = event.payload
            proposal = spoken.get(agreement.proposal_id)
            accept = spoken.get(agreement.acceptance_id)
            if (
                proposal is None
                or accept is None
                or accept.payload.speech_act != "accept"
                or accept.tick != event.tick
                or accept.actor_id != event.actor_id
                or accept.target_id != event.target_id
                or accept.payload.in_reply_to != agreement.proposal_id
                or agreement.terms != proposal.payload.terms
                or agreement.agreement_id != event.event_id
            ):
                raise ValueError("agreement_refs: expected the proposal and its acceptance")
        elif isinstance(event, Move):
            for point in (event.payload.from_, event.payload.to):
                check_tile(replay, point.x, point.y)
        elif isinstance(event, (Death, Corpse)):
            check_tile(replay, event.payload.position.x, event.payload.position.y)
            if event.payload.resident_id not in controls:
                raise ValueError("entity_refs: unknown resident")
        elif isinstance(event, Transfer):
            for endpoint in (event.payload.from_, event.payload.to):
                if endpoint.kind == "held" and endpoint.id not in controls:
                    raise ValueError("entity_refs: unknown holder")
