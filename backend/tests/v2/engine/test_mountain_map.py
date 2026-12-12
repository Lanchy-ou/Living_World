"""Opt-in elevation data at the world setup and snapshot boundaries."""

import json

import pytest
from pydantic import ValidationError

from living_island.world.v2.engine import MapConfig, Relief, WorldSetup, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot, restore_snapshot
from living_island.world.v2.protocol import Coord
from living_island.world.v2.rules import Pack
from living_island.world.v2.rules.schema import canonical_json_bytes


@pytest.mark.parametrize(
    "invalid",
    [
        {"elevations": ((True,),)},
        {"elevations": ((1.0,),)},
        {"elevations": (("1",),)},
        {"elevations": [[1]]},
        {"stamina_per_level": True},
        {"stamina_per_level": "2"},
        {"stamina_per_level": 0},
        {"stamina_per_level": -1},
        {"extra": 1},
    ],
)
def test_relief_rejects_invalid_input(invalid: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        Relief.model_validate({"elevations": ((0,),), "stamina_per_level": 1, **invalid})


@pytest.mark.parametrize(
    "elevations",
    [
        (),
        ((0, 1),),
        ((0, 1), (2, 3), (4, 5)),
        ((0,), (1,)),
        ((0, 1), (2,)),
        ((0, 1), (2, 3, 4)),
    ],
)
def test_elevations_must_fit_map(elevations: tuple[tuple[int, ...], ...]) -> None:
    with pytest.raises(ValidationError, match="elevation dimensions"):
        MapConfig(
            rows=(("grass", "sea"), ("grass", "grass")),
            step_costs={"grass": 1},
            walk_budget=1,
            opaque_terrains=frozenset(),
            relief=Relief(elevations=elevations, stamina_per_level=1),
        )


def test_relief_preserves_movement_costs_and_round_trips(setup: WorldSetup, pack: Pack) -> None:
    origin = Coord(x=1, y=1)
    summit = Coord(x=2, y=1)
    ridge = Coord(x=2, y=2)
    relief = Relief(
        elevations=tuple(
            tuple(2 if x == summit.x else -1 for x in range(len(row))) for row in setup.terrain.rows
        ),
        stamina_per_level=4,
    )
    data = setup.model_dump()
    data["terrain"]["relief"] = relief
    mountain = WorldSetup.model_validate(data)
    encoded = encode_snapshot(initialize(pack, mountain))
    assert json.loads(encoded)["static_map"]["relief"] == relief.model_dump(mode="json")
    restored = restore_snapshot(encoded, pack)
    assert encode_snapshot(restored) == encoded
    smap = restored.state.static_map
    assert smap == mountain.static_map()
    assert smap.climb_cost(origin, summit) == 12
    assert smap.climb_cost(summit, origin) == 0
    assert smap.climb_cost(summit, ridge) == 0
    assert smap.cost(summit) == 1
    assert smap.cost(Coord(x=0, y=0)) is None


def test_flat_map_omits_relief_and_round_trips(setup: WorldSetup, pack: Pack) -> None:
    assert "relief" not in setup.model_dump()["terrain"]
    assert "relief" not in json.loads(setup.model_dump_json())["terrain"]
    encoded = encode_snapshot(initialize(pack, setup))
    assert json.loads(encoded)["static_map"] == setup.terrain.model_dump(mode="json")
    restored = restore_snapshot(encoded, pack)
    assert encode_snapshot(restored) == encoded
    assert restored.state.static_map.climb_cost(Coord(x=1, y=1), Coord(x=2, y=1)) == 0


def test_restore_rejects_mismatched_elevation_grid(setup: WorldSetup, pack: Pack) -> None:
    data = json.loads(encode_snapshot(initialize(pack, setup)))
    data["static_map"]["relief"] = {"elevations": [[0]], "stamina_per_level": 1}
    with pytest.raises(ValueError, match="elevation dimensions"):
        restore_snapshot(canonical_json_bytes(data), pack)
