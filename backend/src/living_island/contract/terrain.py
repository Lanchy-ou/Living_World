"""Opt-in mountain replay. The embedded Watch projection keeps its original row hash."""

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from living_island.contract.display_v3 import DisplayReplay
from living_island.world.protocol import Sha256Hex
from living_island.world.v2.protocol import ProtocolModel
from living_island.world.v2.rules.schema import content_hash

MAX_SAFE_INTEGER = 2**53 - 1
Elevation = Annotated[int, Field(ge=-MAX_SAFE_INTEGER, le=MAX_SAFE_INTEGER)]


class TerrainRelief(ProtocolModel):
    elevations: list[list[Elevation]]
    stamina_per_level: Annotated[int, Field(ge=1, le=MAX_SAFE_INTEGER)]


class TerrainReplay(ProtocolModel):
    terrain_schema_version: Literal["terrain/0.1"]
    map_hash: Sha256Hex
    relief: TerrainRelief
    display: DisplayReplay

    @model_validator(mode="after")
    def check_relief(self) -> Self:
        grid = self.relief.elevations
        island = self.display.map
        if len(grid) != island.height or any(len(row) != island.width for row in grid):
            raise ValueError("relief: elevation dimensions must match the display map")
        identity = {"base": self.display.map_hash, "relief": self.relief.model_dump(mode="json")}
        if self.map_hash != content_hash(identity):
            raise ValueError("map_hash: differs from the base map and relief")
        return self
