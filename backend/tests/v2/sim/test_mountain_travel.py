"""Exercise production content, the ordinary resident policy and world-only replay."""

from hashlib import sha256
from pathlib import Path

from living_island.sim.v2 import cli
from living_island.sim.v2.scenarios.mountain import RIDGE, walk
from living_island.sim.v2.scenarios.starter import load_starter_pack
from living_island.world.v2.engine import Relief, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot
from living_island.world.v2.protocol import Coord
from living_island.world.v2.rules import load_vocabulary


def test_relief_is_opt_in_and_identifies_the_effective_map(tmp_path: Path) -> None:
    def start(path: Path | None):
        return load_starter_pack(
            cli.ROOT / "content/worlds/default.toml",
            cli.PACK.with_name("starter-v1"),
            load_vocabulary(cli.VOCABULARY),
            relief_path=path,
        )

    flat = start(None)
    # Captured from the unmodified starter at 69a9ea8.
    raw = encode_snapshot(initialize(flat.pack, flat.setup))
    assert sha256(raw).hexdigest() == (
        "1a3edf88ae1dd71a4c0dc8cede22872f790f7c43031c94c5c7f0c4dfa6133c50"
    )
    ridge = start(RIDGE)
    assert ridge.manifest == flat.manifest
    assert ridge.setup.map_hash != flat.setup.map_hash
    assert ridge.setup.run_id != flat.setup.run_id
    assert ridge.setup.terrain.rows == flat.setup.terrain.rows
    relief = ridge.setup.terrain.relief
    assert relief is not None
    world = initialize(ridge.pack, ridge.setup)
    assert world.initial_events[0].payload["map_hash"] == world.state.map_hash
    assert world.state.static_map.climb_cost(Coord(x=33, y=31), Coord(x=34, y=31)) == 80

    layer = tmp_path / "another.json"
    layer.write_text(relief.model_dump_json(), encoding="utf-8")
    assert start(layer).setup == ridge.setup
    layer.write_text(
        relief.model_copy(update={"stamina_per_level": 20}).model_dump_json(), encoding="utf-8"
    )
    changed_rate = start(layer)
    assert changed_rate.setup.map_hash != ridge.setup.map_hash
    layer.write_text(
        relief.model_copy(update={"elevations": relief.elevations[::-1]}).model_dump_json(),
        encoding="utf-8",
    )
    assert start(layer).setup.map_hash != ridge.setup.map_hash


def test_same_thirst_and_goal_yield_a_climb_or_a_cheaper_detour(tmp_path: Path) -> None:
    relief = Relief.model_validate_json(RIDGE.read_bytes())
    direct = walk(tmp_path / "strong", relief, 8500)
    around = walk(tmp_path / "low", relief, 3500)
    assert direct.map_hash == around.map_hash
    assert direct.trail[0] == around.trail[0] == Coord(x=33, y=32)
    assert direct.target == around.target == Coord(x=38, y=31)
    assert direct.trail[-1] == around.trail[-1] == direct.target
    assert (len(direct.trail) - 1, direct.ticks, max(direct.elevations)) == (6, 1, 4)
    assert (len(around.trail) - 1, around.ticks, max(around.elevations)) == (10, 2, 0)
    assert direct.stamina_before - direct.stamina_after == 100 + 4 * 40
    assert around.stamina_before - around.stamina_after == 2 * 100
    assert walk(tmp_path / "repeat", relief, 3500) == around


def test_tired_resident_can_take_a_lower_pass(tmp_path: Path) -> None:
    relief = Relief.model_validate_json(RIDGE.read_bytes())
    cheaper = relief.model_copy(update={"stamina_per_level": 20})
    pass_walk = walk(tmp_path, cheaper, 3500)
    assert pass_walk.trail[-1] == pass_walk.target
    assert (len(pass_walk.trail) - 1, pass_walk.ticks, max(pass_walk.elevations)) == (8, 1, 3)
    assert pass_walk.stamina_before - pass_walk.stamina_after == 100 + 3 * 20
