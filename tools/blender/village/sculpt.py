"""Sculpt the village kit, bake local occlusion and export it as one GLB: every module of this
kit, every building and bridge assembled from this kit's and the town kit's modules, the
ford, the street pieces, and their Mid and Map copies. The town kit's modules are sculpted
here by the town kit's own code, read-only, and appear only inside the assembled pieces."""

import importlib.util
import math
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import buildings  # noqa: E402  (puts the town kit on the path)
import village_catalogue as kit  # noqa: E402

_spec = importlib.util.spec_from_file_location("town_sculpt", HERE.parent / "town" / "sculpt.py")
town = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(town)

import crossings  # noqa: E402
import trades  # noqa: E402
from shapes import Sculpture, merge, placed  # noqa: E402
from clay import clay_material  # noqa: E402


def sculpts():
    """Node -> (the sculpt, its Map form), both as functions, for this kit's pieces."""
    return {
        "bridge_timber_end": (crossings.timber_end, crossings.far_timber_end),
        "bridge_timber_deck": (crossings.timber_deck, crossings.far_timber_deck),
        "bridge_timber_trestle": (crossings.timber_trestle, crossings.far_timber_trestle),
        "bridge_stone_end": (crossings.stone_end, crossings.far_stone_end),
        "bridge_stone_arch": (crossings.stone_arch, crossings.far_stone_arch),
        "bridge_stone_pier": (crossings.stone_pier, crossings.far_stone_pier),
        "ford": (crossings.ford, crossings.far_ford),
        "wall_stone_bay": (trades.stone_bay, trades.far_stone_bay),
        "forge": (trades.forge, trades.far_forge),
        "anvil": (trades.anvil, trades.far_anvil),
        "quench_trough": (trades.quench_trough, trades.far_quench_trough),
    }


def build(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    own, theirs = sculpts(), town.sculpts()
    made = {}

    def get(node):
        """The sculpt and Map form of a module of either kit, made once."""
        if node not in made:
            sculpt, far = own[node] if node in own else theirs[node]
            made[node] = (sculpt(), far())
        return made[node]

    def single(node, group, grounded=True):
        sculpt, far = get(node)
        ob = sculpt.finish(node, mat, ground=grounded)
        town.level(ob, "_mid", min(0.6, 0.95 * kit.BUDGET[group][1] / town.triangles(ob)))
        far.finish(node + "_map", mat, ground=grounded)

    def assembled(node, placements, doors=()):
        close, far = Sculpture(), Sculpture()
        for module, x, y, z, turn in placements:
            merge(close, get(module)[0], placed(x, y, z, turn))
            merge(far, get(module)[1], placed(x, y, z, turn))
        ob = close.finish(node, mat)
        town.weld(ob)
        town.level(ob, "_mid", min(0.3, 0.95 * kit.BUDGET["house"][1] / town.triangles(ob)))
        far.finish(node + "_map", mat)
        for i, (x, y, z, turn) in enumerate(doors):
            door = bpy.data.objects.new(f"{node}_door_{i}", None)
            bpy.context.collection.objects.link(door)
            door.location = (x, y, z)
            door.rotation_euler = (0, 0, math.radians(turn))

    for node, _, _, stands, _ in kit.MODULES:
        # A piece that stands on the ground is darkened where it meets it; a pier or a
        # trestle stands in the river bed under the water.
        single(node, "module", grounded=stands != "boundary")
    for name, spec in kit.HOUSES.items():
        placements, doors = buildings.plan(spec)
        assembled(kit.house_node(name), placements, doors)
    for name, (material, span) in kit.CROSSINGS.items():
        assembled(name, buildings.crossing(material, span)[0])
    single("ford", "street")
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
