"""Collect Watch frames and public rows from committed v2 settlements."""

from collections import Counter
from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

from living_island.contract.display_v2 import PUBLIC_PAYLOADS, NeedThresholds, SelfReport
from living_island.contract.display_v3 import FOLDED, Control, DisplayFrame, DisplayReplay
from living_island.sim.v2.harness.loop import DecisionRecord
from living_island.world.content import EffectiveConfig
from living_island.world.protocol import TERRAIN_BY_SYMBOL
from living_island.world.v2 import protocol as wap
from living_island.world.v2.engine import World
from living_island.world.v2.engine.items import inspect_view, tile_of, transfer_endpoint
from living_island.world.v2.engine.observe import sight_place
from living_island.world.v2.engine.state import Entity, Held, Inside, OnTile, WorldState
from living_island.world.v2.engine.validate import EnginePack, WorldSetup

PUBLIC_FIELDS = {
    kind: tuple(field.alias or name for name, field in model.model_fields.items())
    for kind, model in PUBLIC_PAYLOADS.items()
}

type Origin = Literal["model", "fallback", "rule", "script"]


def _xy(point: wap.Coord) -> dict[str, int]:
    return {"x": point.x, "y": point.y}


def entity_row(state: WorldState, pack: EnginePack, entity: Entity) -> dict[str, Any] | None:
    """One `entities` row (spec §1-§3), or None for an entity no resident could perceive."""
    archetype = entity.archetype_id
    if archetype is None or archetype == "fruit_tree" or sight_place(state, entity.place) is None:
        return None
    if archetype in FOLDED and isinstance(entity.place, Held | OnTile):
        return None
    kind = pack.archetypes[archetype].kind
    view = inspect_view(state, pack, entity, inspect=False)
    return {
        "id": entity.entity_id,
        "kind": kind,
        "archetype_id": archetype,
        "material_id": view.material_id,
        "quantity": entity.quantity if kind == "item" else None,
        "where": transfer_endpoint(entity.place),
        "position": _xy(tile_of(state, entity.place)),
        "descriptors": sorted(
            (d.model_dump() for d in view.descriptors), key=lambda d: d["property_id"]
        ),
    }


def display_frame(
    world: World, config: EffectiveConfig, first_index: int, count: int
) -> DisplayFrame:
    """Read physical state before the decisions at this boundary settle."""
    state = world.state
    canteen_id = config.canteen.unique_item_id
    canteen = state.entities[canteen_id].place
    held: Counter[str] = Counter()
    ground: Counter[tuple[int, int]] = Counter()
    stocks: dict[str, int] = {}
    corpses = []
    rows = []
    servings = 0
    for entity in state.entities.values():
        match entity.archetype_id, entity.place:
            case "fruit_tree", _:
                stocks[entity.entity_id] = entity.components["store"]["count"]
            case "fruit", Held(holder_id):
                held[holder_id] += entity.quantity
            case "fruit", OnTile(position):
                ground[position.y, position.x] += entity.quantity
            case "water", Inside(container_id) if container_id == canteen_id:
                servings += entity.quantity
        if entity.corpse_resident_id is not None:
            corpses.append(
                {
                    "id": entity.entity_id,
                    "resident_id": entity.corpse_resident_id,
                    "position": _xy(tile_of(state, entity.place)),
                }
            )
        row = entity_row(state, world.pack, entity)
        if row is not None:
            rows.append(row)
    holder = canteen.holder_id if isinstance(canteen, Held) else None
    residents = []
    for actor, resident in sorted(state.residents.items()):
        needs = state.needs[actor]
        active = state.active_actions.get(actor)
        action = None
        if active is not None:
            action = {
                "intent_id": active.intent.intent_id,
                "action_type": active.intent.verb or active.intent.action,
                "tick_started": active.tick_started,
                "remaining_ticks": active.due_tick - world.tick
                if active.due_tick is not None
                else None,
            }
        residents.append(
            {
                "id": actor,
                "position": _xy(resident.position),
                "alive": resident.alive,
                **{name: needs[name] for name in ("satiety", "hydration", "stamina", "health")},
                "fruit_count": held[actor],
                "canteen_servings": servings if actor == holder else None,
                "active_action": action,
            }
        )
    trees = sorted(config.world.fruit_trees, key=lambda tree: tree.id)
    return DisplayFrame.model_validate(
        {
            "tick": state.tick,
            "residents": residents,
            "fruit_trees": [
                {
                    "id": tree.id,
                    "stock": stocks[tree.id],
                    "position": dict(zip("xy", tree.position, strict=True)),
                }
                for tree in trees
            ],
            "ground_fruit": [
                {"position": {"x": x, "y": y}, "quantity": quantity}
                for (y, x), quantity in sorted(ground.items())
            ],
            "ground_canteen": {"position": _xy(canteen.position), "servings": servings}
            if isinstance(canteen, OnTile)
            else None,
            "corpses": sorted(corpses, key=lambda corpse: corpse["id"]),
            "event_range": {"first_index": first_index, "count": count},
            "entities": sorted(rows, key=lambda row: row["id"]),
        }
    )


@dataclass
class Display:
    config: EffectiveConfig
    model_residents: Collection[str]
    # Residents driven by a deterministic program through the model-turn path (spec §4).
    script_residents: Collection[str] = ()
    frames: list[DisplayFrame] = field(default_factory=list)
    events: list[dict[str, object]] = field(default_factory=list)
    reports: list[SelfReport] = field(default_factory=list)

    def frame(self, world: World) -> None:
        first = (
            0
            if not self.frames
            else self.frames[-1].event_range.first_index + self.frames[-1].event_range.count
        )
        self.frames.append(display_frame(world, self.config, first, len(self.events) - first))

    def settlement(
        self,
        event_lines: bytes,
        submissions: Sequence[wap.TurnSubmission],
        decisions: Iterable[DecisionRecord],
    ) -> None:
        origins: dict[str, Origin] = {}
        by_actor = {s.actor_id: s for s in submissions}
        for decision in sorted(decisions, key=lambda d: (d.tick, d.resident_id, d.turn_id)):
            if decision.submission is None:
                continue
            if (
                decision.submission != by_actor.get(decision.resident_id)
                or decision.turn_id != decision.submission.turn_id
            ):
                raise ValueError("display decision does not match the committed turn")
            if decision.origin is not None:
                origins[decision.resident_id] = decision.origin
            act = decision.output
            if decision.origin == "model" and act is not None:
                reason = act.action.intent.reason if act.action.kind == "intent" else None
                if act.intention is not None or reason is not None:
                    self.reports.append(
                        SelfReport(
                            tick=decision.tick,
                            resident_id=decision.resident_id,
                            turn_id=decision.turn_id,
                            call_id=decision.call_ids[-1],
                            intention=act.intention,
                            reason=reason,
                        )
                    )
        for line in event_lines.splitlines():
            event = wap.WorldEvent.model_validate_json(line)
            fields = PUBLIC_FIELDS.get(event.type)
            if fields is None:
                continue
            row = event.model_dump(exclude={"schema_version", "run_id", "payload"})
            row["payload"] = {key: event.payload[key] for key in fields}
            if event.type == "utterance_spoken":
                speaker = event.actor_id
                if speaker is None or by_actor[speaker].utterance is None:
                    raise ValueError("spoken event has no submitted utterance")
                row["speech_origin"] = (
                    origins[speaker] if speaker in self.model_residents else self.control(speaker)
                )
            self.events.append(row)

    def control(self, resident: str) -> Control:
        if resident in self.model_residents:
            return "model"
        return "script" if resident in self.script_residents else "rule"

    def bundle(
        self, setup: WorldSetup | WorldState, map_rows: Sequence[str], residents: Iterable[str]
    ) -> DisplayReplay:
        config = self.config
        controls = {r: self.control(r) for r in residents}
        return DisplayReplay.model_validate(
            {
                "replay_schema_version": "display/0.3",
                "run_id": setup.run_id,
                "world_id": setup.world_id,
                "config_hash": setup.config_hash,
                "map_hash": setup.map_hash,
                "clock": config.time.model_dump(),
                "condition_bounds": {
                    "min_value": config.needs.min_value,
                    "max_value": config.needs.max_value,
                },
                "need_thresholds": config.agents.model_dump(
                    include=set(NeedThresholds.model_fields)
                ),
                "map": {
                    "width": config.map.width,
                    "height": config.map.height,
                    "rows": list(map_rows),
                    "terrain_legend": [
                        {"symbol": sym, "terrain": value}
                        for sym, value in TERRAIN_BY_SYMBOL.items()
                    ],
                },
                "residents": [
                    {"id": actor, "display_name": actor.title(), "control": controls[actor]}
                    for actor in sorted(controls)
                ],
                "frames": self.frames,
                "events": self.events,
                "self_reports": self.reports,
            }
        )
