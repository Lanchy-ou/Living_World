"""Sculpt the island scatter inside Blender and export it as one GLB.

Each piece is made as the landform kit makes it: the kit's sculpt for its kind, finished
with the props clay material, and its Mid and Map copies decimated by the kit's own rule,
except that a tree's Mid copy keeps at most `pieces.MID_CAP`. The kit's files are imported
read-only."""

import importlib.util
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "biomes"
sys.path[:0] = [str(HERE), str(KIT), str(HERE.parent / "props")]
import pieces  # noqa: E402
import catalogue as kit  # noqa: E402  (the landform kit's catalogue)
import scatter  # noqa: E402
from clay import HI, clay_material, restore_normals, store_normals  # noqa: E402

# The kit's own sculpt module, loaded by path: its name is this file's name.
_spec = importlib.util.spec_from_file_location("kit_sculpt", KIT / "sculpt.py")
kit_sculpt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kit_sculpt)
MAP, MID, triangles, within = kit_sculpt.MAP, kit_sculpt.MID, kit_sculpt.triangles, kit_sculpt.within


def build(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    for node, kind in pieces.pieces():
        variant = node[len(kind) + 1:]
        sculpt = scatter.SCULPTS[kind](node, variant)
        ob = sculpt.finish(node, mat, subdiv=int(HI and kind == "conifer"), depth=0.9)
        if HI:
            # Decimate all stops directly from the same surface. Keep the source
            # until the last copy so Mid and Map never inherit Close's collapses.
            store_normals(ob.data)
            for stop in ("mid", "map", "close"):
                copy = within(ob, pieces.STOPS[stop], pieces.HI[kind][stop])
                restore_normals(copy.data)
            continue
        budget = kit.BUDGET[kit.BUDGET_OF.get(kind, "scatter")]
        close = triangles(within(ob, "", budget["close"]))
        within(ob, "_mid", min(budget["mid"], int(MID * close), pieces.MID_CAP.get(kind, budget["mid"])))
        within(ob, "_map", min(kit.MAP_AIM[kind], int(MAP * close)))
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
