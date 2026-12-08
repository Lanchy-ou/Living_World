"""Sculpt the library specimens, bake local occlusion and export them as one GLB."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "props")]
import catalogue  # noqa: E402
import deposits  # noqa: E402
import items  # noqa: E402
import structures  # noqa: E402
from clay import clay_material  # noqa: E402
from sculpt import level  # noqa: E402  (the props family's distance copies)

# Share of the sculpted triangles kept at Mid (`_mid`) and at Island (`_map`), as for the
# props scatter: a deposit or a structure has both copies; an item, like the apple, is drawn
# in full at Mid.
DEPOSIT_LEVELS = (0.45, 0.14)
ITEM_LEVEL = 0.3


def empty(name, parent=None, location=(0, 0, 0), rotation=(0, 0, 0), scale=1.0):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    ob.location = location
    ob.rotation_euler = tuple(math.radians(v) for v in rotation)
    ob.scale = (scale, scale, scale)
    return ob


def build(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    for kind, *_ in catalogue.DEPOSITS:
        for state in catalogue.DEPOSIT_STATES:
            ob = deposits.SCULPTS[kind](state).finish(catalogue.deposit_node(kind, state), mat)
            level(ob, "_mid", DEPOSIT_LEVELS[0])
            level(ob, "_map", DEPOSIT_LEVELS[1])
    for specimen, *_ in catalogue.ITEMS:
        node = catalogue.item_node(specimen)
        ob = items.SCULPTS[specimen]().finish(node, mat)
        level(ob, "_map", ITEM_LEVEL)
        pile = empty(node + "_pile")
        for i, (x, y, z, turn, tilt) in enumerate(items.PILES.get(specimen, items.COMPACT)):
            empty(f"{node}_pile_slot_{i}", pile, (x, y, z), (tilt[0], tilt[1], turn))
        grip, rotation, scale = items.CARRY.get(specimen, items.HELD)
        turn = Euler(tuple(math.radians(v) for v in rotation)).to_matrix()
        empty(node + "_carry", None, Vector(items.PALM) - turn @ (Vector(grip) * scale), rotation, scale)
    for archetype, state, holds, _ in catalogue.STRUCTURES:
        if archetype == "campfire":
            sculpture = structures.campfire(state.removesuffix("_pot"), bool(holds))
        elif archetype == "shelter_site":
            sculpture = structures.shelter_site(state)
        else:
            sculpture = structures.shelter()
        ob = sculpture.finish(catalogue.structure_node(archetype, state), mat)
        level(ob, "_mid", DEPOSIT_LEVELS[0])
        level(ob, "_map", DEPOSIT_LEVELS[1])
    sleepers = empty(catalogue.structure_node("shelter", "built") + "_sleepers")
    for count, slots in structures.SLEEPERS.items():
        for i, (x, y, turn) in enumerate(slots):
            empty(f"{sleepers.name}_{count}_slot_{i}", sleepers, (x, y, 0), (0, 0, turn))
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
