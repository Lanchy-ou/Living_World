"""Settle only traversed climbs, using ordinary terrain units and tick phases."""

from dataclasses import replace

import pytest

from living_island.world.v2.engine import Relief
from living_island.world.v2.engine.validate import StaminaMetabolism
from living_island.world.v2.protocol import Coord

A = "res_a"


@pytest.fixture
def mountain(world):
    stamina = StaminaMetabolism(awake_decay=2, movement_cost=4)
    world.pack = replace(world.pack, physiology=replace(world.pack.physiology, stamina=stamina))

    def build(heights):
        terrain = world.state.static_map
        relief = Relief(
            elevations=tuple(
                tuple(heights.get((x, y), 0) for x in range(terrain.width))
                for y in range(len(terrain.rows))
            ),
            stamina_per_level=5,
        )
        world.state.static_map = replace(terrain, relief=relief)
        return world

    return build


def _start(world, x=None, y=1):
    target = None if x is None else {"kind": "tile", "position": {"x": x, "y": y}}
    turn_id = f"{A}:t000000"
    intent = {
        "actor_id": A,
        "turn_id": turn_id,
        "intent_id": f"{turn_id}:a",
        "action": "wait" if target is None else "move_to",
        "target": target,
        "verb": None,
        "instruments": [],
        "inputs": [],
        "params": {},
        "reason": None,
    }
    turn = {
        "schema_version": "wap/0.1",
        "actor_id": A,
        "turn_id": turn_id,
        "observed_tick": 0,
        "action": {"kind": "intent", "intent": intent},
        "utterance": None,
    }
    return world.step([turn])


@pytest.mark.parametrize(
    ("levels", "climb"),
    [((0, 0, 0), 0), ((3, 1, 0), 0), ((0, 2, 3), 15), ((0, 2, 0), 10)],
)
def test_two_steps_cost_one_moving_tick_plus_each_ascent(mountain, levels, climb):
    world = mountain({(x, 1): level for x, level in enumerate(levels, 1)})
    result = _start(world, 3)
    assert result.actions[0].outcome == "success"
    assert [e.payload for e in result.events if e.type == "resident_moved"] == [
        {"from": {"x": x, "y": 1}, "to": {"x": x + 1, "y": 1}, "step_cost_units": 1} for x in (1, 2)
    ]
    assert world.state.needs[A]["stamina"] == 6000 - 6 - climb
    assert world.state.needs["res_b"]["stamina"] == 6000 - 2
    changes = [e for e in result.events if e.type == "needs_changed" and e.actor_id == A]
    assert [e.payload for e in changes] == [
        {
            "resident_id": A,
            "causes": ["physiology"],
            "changes": [{"need_id": "stamina", "before": 6000, "after": 6000 - 6 - climb}],
        }
    ]


@pytest.mark.parametrize("x", [None, 1, 0], ids=["wait", "same-tile", "blocked"])
def test_stationary_tick_costs_only_awake_decay(mountain, x):
    world = mountain({(0, 1): 4})
    result = _start(world, x)
    assert result.actions[0].failure_code == ("PATH_BLOCKED" if x == 0 else None)
    assert not any(e.type == "resident_moved" for e in result.events)
    assert world.state.needs[A]["stamina"] == 6000 - 2


@pytest.mark.parametrize("stamina", [6000, 8])
def test_blocked_frontier_charges_only_the_step_already_taken(mountain, stamina):
    world = mountain({(2, 1): 1, (2, 0): 4})
    world.state.needs[A]["stamina"] = stamina
    frontier = world.state.static_map.index(Coord(x=2, y=0))
    world.state.explored_tiles_by_resident[A].remove(frontier)
    result = _start(world, 2, 0)
    assert result.actions[0].visible_feedback.stop_reason == "PATH_BLOCKED"
    assert world.state.residents[A].position == Coord(x=2, y=1)
    assert world.state.needs[A]["stamina"] == max(0, stamina - 6 - 5)


def test_unknown_frontier_climb_is_paid_on_entry(mountain):
    world = mountain({(2, 1): 3})
    world.state.needs[A]["stamina"] = 100
    frontier = world.state.static_map.index(Coord(x=2, y=1))
    world.state.explored_tiles_by_resident[A].remove(frontier)
    result = _start(world, 2)
    assert result.actions[0].outcome == "success"
    assert world.state.needs[A]["stamina"] == 100 - 6 - 15


def test_out_of_budget_step_is_charged_on_the_next_tick(mountain):
    world = mountain({(2, 1): 1, (4, 1): 3})
    assert not _start(world, 4).actions
    assert world.state.residents[A].position == Coord(x=3, y=1)
    assert world.state.needs[A]["stamina"] == 6000 - 6 - 5
    assert world.step().actions[0].outcome == "success"
    assert world.state.needs[A]["stamina"] == 6000 - 6 - 5 - 6 - 15


@pytest.mark.parametrize("target", [3, 5])
def test_climb_exhaustion_stops_only_unfinished_routes_after_physiology(mountain, target):
    world = mountain({(x, y): 2 for x in range(2, 6) for y in range(1, 4)})
    world.state.needs[A]["stamina"] = 8
    result = _start(world, target)
    assert world.state.needs[A]["stamina"] == 0
    assert world.state.residents[A].position == Coord(x=3, y=1)
    assert A not in world.state.active_actions
    events = [e.type for e in result.events if e.actor_id == A]
    if target == 3:
        assert result.actions[0].outcome == "success"
        assert events.index("action_succeeded") < events.index("needs_changed")
    else:
        assert result.actions[0].visible_feedback.stop_reason == "EXHAUSTED"
        assert events.index("needs_changed") < events.index("action_stopped")


@pytest.mark.parametrize(
    ("stamina", "peak", "detour"),
    [(1999, 2, True), (3999, 2, True), (4000, 2, False), (3999, 1, False)],
)
def test_detour_requires_low_or_critical_band_and_savings_after_awake_decay(
    mountain, stamina, peak, detour
):
    # The detour adds one moving tick (2 awake + 4 movement) to avoid a 5 or 10 climb.
    world = mountain({(2, 1): peak})
    world.state.needs[A]["stamina"] = stamina
    result = _start(world, 3)
    assert world.state.residents[A].position == (Coord(x=2, y=2) if detour else Coord(x=3, y=1))
    if detour:
        assert not result.actions
        result = world.step()
    assert result.actions[0].outcome == "success"
    assert world.state.needs[A]["stamina"] == stamina - (12 if detour else 6 + 5 * peak)


def test_pack_without_stamina_keeps_the_ordinary_route(mountain):
    world = mountain({(2, 1): 2})
    world.pack = replace(
        world.pack, needs={}, physiology=replace(world.pack.physiology, stamina=None)
    )
    world.state.needs = {actor: {} for actor in world.state.residents}
    result = _start(world, 3)
    assert result.actions[0].outcome == "success"
    assert world.state.residents[A].position == Coord(x=3, y=1)
    assert not any(e.type == "needs_changed" for e in result.events)
