"""An empty held canteen, carried fruit and a real death settlement across two frames."""

from dataclasses import replace

from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.harness.live_resident import Case
from living_island.world.v2 import protocol as wap
from living_island.world.v2.engine import initialize
from living_island.world.v2.engine.state import Held


def test_bundle_copies_thresholds_from_the_effective_config():
    case = Case.load()
    thresholds = {
        "urgent_satiety_below": case.config.needs.min_value,
        "urgent_hydration_below": case.config.needs.max_value,
        "urgent_stamina_below": 137,
    }
    agents = case.config.agents.model_copy(update=thresholds)
    display = Display(case.config.model_copy(update={"agents": agents}), set())
    display.frame(initialize(case.bound.pack, case.setup))
    replay = display.bundle(case.setup, case.bound.map_rows, case.profiles)
    assert replay.need_thresholds.model_dump() == thresholds


def test_empty_canteen_and_fruit_reach_the_ground_on_death():
    case = Case.load()
    world = initialize(case.bound.pack, case.setup)
    state = world.state
    water = state.entities.pop("canteen_01_water")
    fruit = replace(water, archetype_id="fruit", entity_id="fruit_stack", place=Held("ryan"))
    state.entities[fruit.entity_id] = fruit
    state.needs["ryan"].update(health=1, satiety=0, hydration=0)
    display = Display(case.config, set())
    display.frame(world)
    result = world.step(
        acknowledged={a: p.delivery_id for a, p in state.pending_deliveries.items()}
    )
    display.settlement(b"".join(map(wap.encode_event_line, result.events)), (), ())
    display.frame(world)
    replay = display.bundle(case.setup, case.bound.map_rows, case.profiles)
    first, last = replay.frames
    ryan = first.residents[-1]
    assert (ryan.id, ryan.alive, ryan.canteen_servings, ryan.fruit_count) == ("ryan", True, 0, 2)
    assert first.residents[0].canteen_servings is None
    assert first.ground_canteen is None and not first.corpses and not first.ground_fruit
    dead = last.residents[-1]
    assert not dead.alive and dead.health == 0 and dead.fruit_count == 0
    assert dead.canteen_servings is None and last.ground_canteen.servings == 0
    assert last.ground_fruit[0].quantity == fruit.quantity
    assert dead.position == last.ground_canteen.position == last.ground_fruit[0].position
    assert [(c.id, c.resident_id, c.position) for c in last.corpses] == [
        ("corpse@ryan", "ryan", dead.position)
    ]
    assert last.event_range.count == len(replay.events)
    drops = [e for e in replay.events if e.type == "item_transferred"]
    assert len(drops) == 2 and all(e.payload.to.kind == "tile" for e in drops)
    for tree in last.fruit_trees:
        entity = state.entities[tree.id]
        assert tree.position.model_dump() == entity.place.position.model_dump()
        assert tree.stock == entity.components["store"]["count"]
