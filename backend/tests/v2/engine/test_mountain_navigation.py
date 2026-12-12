"""Stamina-optimal navigation over explored tiles and one possible frontier."""

import pytest

from living_island.world.v2.engine import Relief
from living_island.world.v2.engine.kernel import path
from living_island.world.v2.engine.navigation import economical_path
from living_island.world.v2.engine.state import Route, StaticMap
from living_island.world.v2.protocol import Coord, Terrain


def point(x: int, y: int) -> Coord:
    return Coord(x=x, y=y)


@pytest.mark.parametrize(
    ("rise", "tick_cost", "detour"),
    [(9, 10, False), (10, 10, False), (11, 10, True), (1, 0, True), (2**60 + 1, 2**60, True)],
)
def test_only_detour_for_strict_savings(rise: int, tick_cost: int, detour: bool) -> None:
    smap = StaticMap(
        rows=(("grass",) * 3,) * 3,
        step_costs={"grass": 1},
        walk_budget=2,
        opaque_terrains=frozenset(),
        relief=Relief(elevations=((0, 0, 0), (0, rise, 0), (0, 0, 0)), stamina_per_level=1),
    )
    start, target = point(0, 1), point(2, 1)
    explored = set(range(9))
    direct = Route((point(1, 1), target))
    assert path(smap, explored, start, target) == direct
    # Both four-step detours are equally cheap. The upper one wins the y/x tie.
    upper = Route((point(0, 0), point(1, 0), point(2, 0), target))
    expected = upper if detour else direct
    for _ in range(2):
        assert economical_path(smap, explored, start, target, tick_cost) == expected


def test_equal_stamina_and_terrain_units_keep_the_ordinary_route() -> None:
    smap = StaticMap(
        rows=(("grass",) * 2,) * 2,
        step_costs={"grass": 1},
        walk_budget=2,
        opaque_terrains=frozenset(),
        relief=Relief(elevations=((0, 1), (0, 1)), stamina_per_level=1),
    )
    start, target = point(0, 0), point(1, 1)
    explored = set(range(4))
    # Going via (0, 1) delays the climb, but both routes cost 10 + 1 stamina.
    ordinary = Route((point(1, 0), target))
    assert path(smap, explored, start, target) == ordinary
    assert economical_path(smap, explored, start, target, tick_cost=10) == ordinary


def test_a_costlier_prefix_with_more_budget_left_can_win_at_the_last_step() -> None:
    smap = StaticMap(
        rows=(
            ("woods", "beach", "grass", "sea"),
            ("grass", "rock", "grass", "grass"),
            ("woods", "woods", "woods", "sea"),
        ),
        step_costs={"grass": 1, "woods": 3, "beach": 4},
        walk_budget=6,
        opaque_terrains=frozenset(),
        relief=Relief(elevations=((0,) * 4, (0,) * 4, (0, 1, 0, 0)), stamina_per_level=1),
    )
    start, join, target = point(0, 1), point(2, 1), point(3, 1)
    explored = set(range(12))
    # Upper: [3] [4,1,1] [1] costs 30. Rounding 10/6 up gives only two ticks.
    # Lower: [3,3] [3,1,1] costs 21. At the join it trails 21 to 20, but has
    # two budget units left and can finish without opening a third tick.
    upper = Route((point(0, 0), point(1, 0), point(2, 0), join, target))
    lower = Route((point(0, 2), point(1, 2), point(2, 2), join, target))
    assert path(smap, explored, start, target) == upper
    assert economical_path(smap, explored, start, target, tick_cost=10) == lower


@pytest.mark.parametrize("hidden", ["sea", "woods"])
def test_frontier_is_grass_without_hidden_climb_or_terrain_reads(hidden: Terrain) -> None:
    explored = {0, 1, 2, 4, 5, 6}

    class ExploredMap(StaticMap):
        def terrain(self, point: Coord) -> Terrain:
            assert self.index(point) in explored
            return super().terrain(point)

        def climb_cost(self, origin: Coord, destination: Coord) -> int:
            assert self.index(origin) in explored and self.index(destination) in explored
            return super().climb_cost(origin, destination)

    smap = ExploredMap(
        rows=(("grass",) * 4, ("grass", "grass", "grass", hidden)),
        step_costs={"grass": 1, "woods": 2},
        walk_budget=5,
        opaque_terrains=frozenset(),
        relief=Relief(elevations=((0, 0, 0, 0), (0, 1, 0, 99)), stamina_per_level=1),
    )
    start, target = point(0, 1), point(3, 1)
    # Grass fits the detour's fifth step. Reading woods would favor the direct
    # route, and reading sea would reject an otherwise valid frontier attempt.
    expected = Route((point(0, 0), point(1, 0), point(2, 0), point(2, 1), target))
    assert economical_path(smap, explored, start, target, tick_cost=10) == expected
    # The kernel also allows a start outside the supplied exploration set.
    # Walking back from such a tile must not read its elevation either.
    known = point(2, 0)
    assert economical_path(smap, explored, point(3, 0), known, tick_cost=10) == Route((known,))
    assert explored == {0, 1, 2, 4, 5, 6}


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        (point(0, 0), Route(())),
        (point(0, 1), "PATH_BLOCKED"),
        (point(3, 0), "NO_PATH"),
        (point(2, 1), "INVALID_TARGET"),
        (point(4, 0), "INVALID_TARGET"),
    ],
)
def test_kernel_reachability_and_failures(target: Coord, expected: Route | str) -> None:
    smap = StaticMap(
        rows=(("grass",) * 4, ("rock", "rock", "grass", "sea")),
        step_costs={"grass": 1},
        walk_budget=2,
        opaque_terrains=frozenset(),
    )
    # The gap between the two explored islands cannot serve as a shortcut.
    explored = {0, 3, 4, 5, 7}
    start = point(0, 0)
    assert path(smap, explored, start, target) == expected
    assert economical_path(smap, explored, start, target, tick_cost=10) == expected
