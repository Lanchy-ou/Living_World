"""Display envelope 0.3: 0.2 plus pack entity rows and scripted residents.

See display-envelope-v0.3. Every 0.2 rule holds unless this module replaces it.
"""

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from living_island.contract import display_v2 as v2
from living_island.contract.replay import (
    ConditionBounds,
    ReplayClock,
    ReplayMap,
    ReplayResident,
)
from living_island.contract.replay import (
    DisplayFrame as PhysicalFrame,
)
from living_island.world.protocol import Coord, Sha256Hex
from living_island.world.v2 import protocol as wap

Control = Literal["model", "rule", "script"]


class Resident(ReplayResident):
    control: Control


class Spoken(v2.SpokenLine):
    speech_origin: Literal["model", "fallback", "rule", "script"]


DisplayEvent = Annotated[
    Spoken
    | v2.Heard
    | v2.Agreement
    | v2.Transfer
    | v2.Move
    | v2.Started
    | v2.Succeeded
    | v2.Failed
    | v2.Stopped
    | v2.Settled
    | v2.Death
    | v2.Corpse,
    Field(discriminator="type"),
]


class EntityPlace(wap.ProtocolModel):
    """The 0.2 transfer endpoint encoding. A row is never in a store."""

    kind: Literal["tile", "held", "in"]
    id: str


class EntityRow(wap.ProtocolModel):
    id: str
    kind: Literal["item", "structure", "process", "feature"]
    archetype_id: str
    material_id: str | None
    quantity: wap.Quantity | None
    where: EntityPlace
    position: Coord
    descriptors: list[wap.Descriptor]

    @model_validator(mode="after")
    def check_row(self) -> Self:
        if (self.quantity is None) == (self.kind == "item"):
            raise ValueError("entities: quantity is set exactly for items")
        names = [d.property_id for d in self.descriptors]
        if names != sorted(set(names)):
            raise ValueError("entities: descriptors must be unique and sorted")
        return self


class DisplayFrame(PhysicalFrame):
    entities: list[EntityRow]

    @model_validator(mode="after")
    def check_entity_order(self) -> Self:
        ids = [row.id for row in self.entities]
        if ids != sorted(set(ids)):
            raise ValueError("entities: row ids must be unique and sorted")
        return self


FOLDED = frozenset({"fruit", "canteen"})


class DisplayReplay(wap.ProtocolModel):
    replay_schema_version: Literal["display/0.3"]
    run_id: str
    world_id: str
    config_hash: Sha256Hex
    map_hash: Sha256Hex
    clock: ReplayClock
    condition_bounds: ConditionBounds
    need_thresholds: v2.NeedThresholds
    map: ReplayMap
    residents: list[Resident]
    frames: Annotated[list[DisplayFrame], Field(min_length=1)]
    events: list[DisplayEvent]
    self_reports: list[v2.SelfReport]

    @model_validator(mode="after")
    def check_projection(self) -> Self:
        v2.check_projection(self)
        self.check_entities()
        return self

    def check_entities(self) -> None:
        """Spec §2 cross-field rules 1 to 5."""
        taken = {r.id for r in self.residents}
        taken.update(t.id for t in self.frames[0].fruit_trees)
        taken.update(c.id for f in self.frames for c in f.corpses)
        taken.update(e.payload.corpse_id for e in self.events if isinstance(e, v2.Corpse))
        identity: dict[str, tuple[str, str, str | None]] = {}
        for frame in self.frames:
            residents = {r.id: r.position for r in frame.residents}
            rows = {row.id: row for row in frame.entities}
            for row in frame.entities:
                if row.id in taken:
                    raise ValueError("entities: row id collides with a resident, tree or corpse")
                key = (row.kind, row.archetype_id, row.material_id)
                if identity.setdefault(row.id, key) != key:
                    raise ValueError("entities: row identity changed between frames")
                if row.archetype_id == "fruit_tree" or (
                    row.archetype_id in FOLDED and row.where.kind != "in"
                ):
                    raise ValueError("entities: row duplicates a 0.2 member")
                v2.check_tile(self, row.position.x, row.position.y)
                match row.where.kind:
                    case "tile":
                        expected = f"{row.position.x},{row.position.y}"
                        if row.where.id != expected:
                            raise ValueError("entities: tile place differs from position")
                    case "held":
                        if residents.get(row.where.id) != row.position:
                            raise ValueError("entities: held row is not at its holder")
                    case "in":
                        container = rows.get(row.where.id)
                        if (
                            container is None
                            or container.kind != "process"
                            or container.position != row.position
                        ):
                            raise ValueError("entities: contents must lie in a process row")
            if any(row.archetype_id == "canteen" for row in frame.entities) and (
                frame.ground_canteen is not None
                or any(r.canteen_servings is not None for r in frame.residents)
            ):
                raise ValueError("entities: a canteen row leaves the 0.2 canteen members null")
