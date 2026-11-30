"""Collect Watch frames and public rows from committed v2 settlements."""

from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass, field
from typing import Literal

from living_island.contract.display_v2 import (
    PUBLIC_PAYLOADS,
    DisplayReplay,
    NeedThresholds,
    SelfReport,
)
from living_island.contract.replay import DisplayFrame
from living_island.sim.equivalence.v2_extract import snapshot
from living_island.sim.v2.harness.loop import DecisionRecord
from living_island.world.content import EffectiveConfig
from living_island.world.protocol import TERRAIN_BY_SYMBOL
from living_island.world.v2 import protocol as wap
from living_island.world.v2.engine import World
from living_island.world.v2.engine.validate import WorldSetup

PUBLIC_FIELDS = {
    kind: tuple(field.alias or name for name, field in model.model_fields.items())
    for kind, model in PUBLIC_PAYLOADS.items()
}


def display_frame(
    world: World, config: EffectiveConfig, first_index: int, count: int
) -> DisplayFrame:
    view = snapshot(world, config.canteen.unique_item_id)
    trees = {tree.id: tree.position for tree in config.world.fruit_trees}
    residents = []
    for resident in view.residents:
        active = world.state.active_actions.get(resident.id)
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
        residents.append({**resident.model_dump(exclude={"canteen_id"}), "active_action": action})
    ground = view.canteen.ground_position
    return DisplayFrame.model_validate(
        {
            "tick": view.tick,
            "residents": residents,
            "fruit_trees": [
                {
                    "id": tree.id,
                    "stock": tree.stock,
                    "position": dict(zip("xy", trees[tree.id], strict=True)),
                }
                for tree in view.trees
            ],
            "ground_fruit": [pile.model_dump() for pile in view.ground_fruit],
            "ground_canteen": {"position": ground.model_dump(), "servings": view.canteen.servings}
            if ground is not None
            else None,
            "corpses": [corpse.model_dump(exclude={"death_tick"}) for corpse in view.corpses],
            "event_range": {"first_index": first_index, "count": count},
        }
    )


@dataclass
class Display:
    config: EffectiveConfig
    model_residents: Collection[str]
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
        origins: dict[str, Literal["model", "fallback", "rule"]] = {}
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
                    origins[speaker] if speaker in self.model_residents else "rule"
                )
            self.events.append(row)

    def bundle(
        self, setup: WorldSetup, map_rows: Sequence[str], residents: Iterable[str]
    ) -> DisplayReplay:
        config = self.config
        controls = {r: "model" if r in self.model_residents else "rule" for r in residents}
        return DisplayReplay.model_validate(
            {
                "replay_schema_version": "display/0.2",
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
