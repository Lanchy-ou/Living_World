"""display/0.3 rows, membership, scripted control and the bundled craft run (DE-04b)."""

import json
import tempfile
from collections import Counter
from dataclasses import replace
from functools import cache
from pathlib import Path

import pytest
from pydantic import ValidationError

from living_island.contract import display_v3 as v3
from living_island.persistence.v2.journal import PacketJournal
from living_island.sim.v2.harness import display as harness
from living_island.sim.v2.scenarios.craft import display as craft
from living_island.sim.v2.scenarios.craft import opening
from living_island.sim.v2.scenarios.craft.script import CraftScript
from living_island.sim.v2.scenarios.runtime import scripted
from living_island.world.content import EffectiveConfig
from living_island.world.v2.engine.items import inspect_view
from living_island.world.v2.engine.observe import sight_place
from living_island.world.v2.engine.state import Held, Inside, OnTile
from v2.display import test_display_dialogue as dialogue
from v2.display.test_export import EXAMPLE

ROOT = Path(__file__).resolve().parents[4]
CRAFT = ROOT / "frontend/public/examples/craft-scripted.json"
COMPAT = ROOT / "frontend/tests/fixtures/display-v3/compat.json"
ROW_KEYS = ["id", "kind", "archetype_id", "material_id", "quantity", "where", "position"]


@cache
def craft_bytes() -> bytes:
    return craft.export_bytes()


@cache
def craft_replay() -> v3.DisplayReplay:
    return v3.DisplayReplay.model_validate_json(craft_bytes())


def craft_world(through: int):
    """The craft world after `through` settlements, and its effective config."""
    world, _, _ = opening()
    scratch = tempfile.mkdtemp()
    session = scripted(CraftScript)(
        world, PacketJournal(Path(scratch) / "packets", world.run_id), None
    )
    for _ in range(through):
        assert session.advance() is not None
    return world


def test_two_exports_are_byte_identical_and_match_the_committed_file():
    first = craft_bytes()
    assert craft.export_bytes() == first
    assert CRAFT.read_bytes() == first


def test_craft_run_rows_and_scripted_residents():
    replay = craft_replay()
    assert replay.replay_schema_version == "display/0.3"
    assert len(replay.frames) == 127 and replay.frames[-1].tick == 126
    assert [(r.id, r.control) for r in replay.residents] == [
        ("ella", "script"),
        ("mia", "script"),
        ("ryan", "script"),
    ]
    assert replay.self_reports == []
    assert all(e.llm_call_id is None for e in replay.events)
    assert not any(e.type == "utterance_spoken" for e in replay.events)
    rows = [(f.tick, row) for f in replay.frames for row in f.entities]
    by_archetype: dict[str, list[tuple[int, v3.EntityRow]]] = {}
    for tick, row in rows:
        by_archetype.setdefault(row.archetype_id, []).append((tick, row))
    assert len({row.id for _, row in by_archetype["deposit"]}) == 10
    for archetype in (
        "stone",
        "flint_nodule",
        "sharp_flake",
        "branch",
        "vine",
        "grass_tuft",
        "cord",
        "clay_lump",
        "unfired_pot",
        "clay_pot",
        "stone_axe",
    ):
        assert archetype in by_archetype, archetype

    def words(archetype: str, property_id: str) -> list[str]:
        return [
            d.value
            for _, row in by_archetype[archetype]
            for d in row.descriptors
            if d.property_id == property_id
        ]

    fire = words("campfire", "fire_state")
    assert len(fire) == 17 and set(fire) == {"burning", "embers"} and fire[-1] == "embers"
    progress = words("shelter_site", "progress")
    assert len(progress) == 27
    assert list(dict.fromkeys(progress)) == ["started", "halfway", "nearly_done"]
    assert [t for t, _ in by_archetype["shelter"]] == list(range(120, 127))
    sites = {row.id for _, row in by_archetype["shelter_site"]}
    contents = [row for _, row in rows if row.where.kind == "in"]
    assert contents and {row.where.id for row in contents} == sites
    shelter = by_archetype["shelter"][0][1]
    assert (
        shelter.where.kind == "tile"
        and shelter.position == by_archetype["shelter_site"][-1][1].position
    )


@pytest.mark.parametrize("through", [0, 40, 85, 100, 118, 126])
def test_rows_are_exactly_what_a_resident_could_perceive(through):
    world = craft_world(through)
    state, pack = world.state, world.pack
    frame = harness.display_frame(world, craft_config(), 0, 0)
    rows = {row.id: row for row in frame.entities}
    folded = 0
    for entity in state.entities.values():
        perceivable = sight_place(state, entity.place) is not None
        if entity.archetype_id in (None, "fruit_tree") or (
            entity.archetype_id in ("fruit", "canteen") and isinstance(entity.place, Held | OnTile)
        ):
            assert entity.entity_id not in rows
            folded += 1
            continue
        if not perceivable:
            assert entity.entity_id not in rows
            continue
        row = rows.pop(entity.entity_id)
        view = inspect_view(state, pack, entity, inspect=False)
        assert row.descriptors == sorted(view.descriptors, key=lambda d: d.property_id)
        assert row.material_id == entity.material_id
    assert rows == {}
    assert folded


@cache
def craft_config() -> EffectiveConfig:
    return EffectiveConfig.model_validate(craft.base_pack().config)


def test_rows_carry_public_words_only_and_a_deceptive_vine_looks_strong():
    data = json.loads(craft_bytes())
    vocabulary_words = set()
    for row in (r for f in data["frames"] for r in f["entities"]):
        assert list(row) == [*ROW_KEYS, "descriptors"]
        for descriptor in row["descriptors"]:
            assert isinstance(descriptor["value"], str)
            vocabulary_words.add((descriptor["property_id"], descriptor["value"]))
    rows = json.dumps([f["entities"] for f in data["frames"]])
    for forbidden in ("owner", "lineage", "tick", "components", "store", "count", "fuel", "wear"):
        assert f'"{forbidden}"' not in rows
    vines = [r for f in data["frames"] for r in f["entities"] if r["material_id"] == "vine"]
    assert vines
    for row in vines:
        strength = {d["property_id"]: d["value"] for d in row["descriptors"]}["strength"]
        # True strength 1 ("weak"); the vine material looks like 4 ("strong").
        assert strength == "strong"
    assert ("strength", "weak") in vocabulary_words  # grass looks weak and is sturdy


def test_fruit_and_the_canteen_inside_a_process_become_rows():
    world = craft_world(100)
    state = world.state
    config = craft_config()
    site = next(e for e in state.entities.values() if e.archetype_id == "shelter_site")
    canteen_id = config.canteen.unique_item_id
    state.entities[canteen_id] = replace(state.entities[canteen_id], place=Inside(site.entity_id))
    water = next(e for e in state.entities.values() if e.archetype_id == "water")
    fruit = replace(
        water,
        entity_id="fruit_in_site",
        archetype_id="fruit",
        material_id=None,
        place=Inside(site.entity_id),
        components={},
        properties={},
        apparent={},
    )
    held = replace(fruit, entity_id="fruit_held", place=Held("ella"), quantity=2)
    state.entities.update({fruit.entity_id: fruit, held.entity_id: held})
    frame = harness.display_frame(world, config, 0, 0)
    rows = {row.id: row for row in frame.entities}
    for item in (canteen_id, "fruit_in_site"):
        assert rows[item].where.model_dump() == {"kind": "in", "id": site.entity_id}
        assert rows[item].position == rows[site.entity_id].position
    assert "fruit_held" not in rows
    assert frame.ground_canteen is None
    assert all(r.canteen_servings is None for r in frame.residents)
    ella = next(r for r in frame.residents if r.id == "ella")
    assert ella.fruit_count >= 2
    # The water inside the canteen is not perceivable and has no row.
    assert water.entity_id not in rows


def compat_v3() -> dict:
    return json.loads(COMPAT.read_bytes())


def test_compat_fixture_is_the_02_example_plus_version_and_empty_rows():
    data = compat_v3()
    for frame in data["frames"]:
        assert frame.pop("entities") == []
    data["replay_schema_version"] = "display/0.2"
    assert data == json.loads(EXAMPLE.read_bytes())


def test_script_residents_speak_with_a_script_origin(tmp_path, monkeypatch):
    original = dialogue.Display
    monkeypatch.setattr(
        dialogue, "Display", lambda config, models: original(config, models, ("ella", "mia"))
    )
    replay = dialogue.conversation(tmp_path)
    assert {r.id: r.control for r in replay.residents} == {
        "ella": "script",
        "mia": "script",
        "ryan": "model",
    }
    origins = Counter(
        (e.actor_id, e.speech_origin) for e in replay.events if e.type == "utterance_spoken"
    )
    assert origins and all(
        origin == ("script" if actor != "ryan" else origin) for (actor, origin) in origins
    )
    assert ("ella", "script") in origins
    assert all(report.resident_id == "ryan" for report in replay.self_reports)


def craft_data() -> dict:
    return json.loads(craft_bytes())


def first_row(data, archetype, kind=None):
    for frame in data["frames"]:
        for row in frame["entities"]:
            if row["archetype_id"] == archetype and (kind is None or row["where"]["kind"] == kind):
                return frame, row
    raise AssertionError(archetype)


def break_identity(data):
    first_row(data, "vine")[1]["material_id"] = "grass"


def break_collision(data):
    frame, row = first_row(data, "deposit")
    row["id"] = "ella"
    frame["entities"].sort(key=lambda r: r["id"])


def break_tree(data):
    first_row(data, "deposit")[1]["archetype_id"] = "fruit_tree"


def break_tile(data):
    first_row(data, "deposit")[1]["where"]["id"] = "0,0"


def break_holder(data):
    row = first_row(data, "sharp_flake", "held")[1]
    row["position"]["x"] += 1


def break_container(data):
    frame, row = first_row(data, "branch", "in")
    row["where"]["id"] = next(r["id"] for r in frame["entities"] if r["archetype_id"] == "deposit")


def break_canteen(data):
    frame, site = first_row(data, "shelter_site")
    frame["entities"].append(
        {
            "id": "e:00000000000000ff",
            "kind": "item",
            "archetype_id": "canteen",
            "material_id": None,
            "quantity": 1,
            "where": {"kind": "in", "id": site["id"]},
            "position": site["position"],
            "descriptors": [],
        }
    )
    frame["entities"].sort(key=lambda r: r["id"])
    frame["ground_canteen"] = {"position": site["position"], "servings": 0}


def break_order(data):
    first_row(data, "deposit")[0]["entities"].reverse()


def break_quantity(data):
    first_row(data, "deposit")[1]["quantity"] = 1


@pytest.mark.parametrize(
    "mutate,message",
    [
        (break_collision, "collides"),
        (break_identity, "identity changed"),
        (break_tree, "duplicates a 0.2 member"),
        (break_tile, "tile place differs"),
        (break_holder, "held row is not at its holder"),
        (break_container, "contents must lie in a process row"),
        (break_canteen, "canteen members null"),
        (break_order, "unique and sorted"),
        (break_quantity, "quantity is set exactly for items"),
    ],
)
def test_cross_field_rules_refuse(mutate, message):
    data = craft_data()
    mutate(data)
    with pytest.raises(ValidationError, match=message):
        v3.DisplayReplay.model_validate(data)


def test_versions_keep_their_own_shapes():
    from living_island.contract import display_v2 as v2

    data = compat_v3()
    v3.DisplayReplay.model_validate(data)
    with pytest.raises(ValidationError):
        v2.DisplayReplay.model_validate(data)
    script = json.loads(EXAMPLE.read_bytes())
    script["residents"][0]["control"] = "script"
    with pytest.raises(ValidationError, match="control"):
        v2.DisplayReplay.model_validate(script)
