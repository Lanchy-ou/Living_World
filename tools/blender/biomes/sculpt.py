"""Sculpt the landform kit inside Blender and export it as one GLB."""

import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "props")]
import catalogue  # noqa: E402
import ground  # noqa: E402
import scatter  # noqa: E402
from clay import clay_material  # noqa: E402

#: Share of the scatter budget a distance copy aims at; the decimation then steps down
#: until the copy is within budget.
AIM = 0.9
#: The most a distance copy keeps of the Close triangles, whatever its budget.
MID, MAP = 0.6, 0.3


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def decimate(ob, ratio):
    modifier = ob.modifiers.new("Distance level", "DECIMATE")
    modifier.ratio = ratio
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    ob.data.validate()


def within(source, suffix, budget):
    """A copy of `source` collapsed to at most `budget` triangles (the source itself for
    the Close stop). The pigment bake is done first, so far copies keep its gradients."""
    if not suffix:
        ob = source
    else:
        ob = source.copy()
        ob.data = source.data.copy()
        ob.name = source.name + suffix
        bpy.context.collection.objects.link(ob)
    ratio = AIM * budget / max(triangles(ob), 1)
    data = ob.data.copy()
    while triangles(ob) > budget:
        ob.data = data.copy()
        decimate(ob, ratio)
        ratio *= 0.9
    return ob


def build(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    for node, row in catalogue.pieces():
        if row["group"] == "cover":
            ground.build_piece(node, lambda cells: ground.swatch(row["kind"], row["variant"], cells), mat)
        elif row["group"] == "edge":
            first, second = row["covers"]
            ground.build_piece(node, lambda cells: ground.edge(first, second, row["mask"], row["slant"], row["variant"], cells), mat)
        else:
            ob = scatter.SCULPTS[row["kind"]](node, row["variant"]).finish(node, mat, depth=0.9)
            # A piece well under its budget still thins with distance. The build checks the
            # Map copy against its budget.
            budget = catalogue.BUDGET[catalogue.budget(row)]
            close = triangles(within(ob, "", budget["close"]))
            within(ob, "_mid", min(budget["mid"], int(MID * close)))
            within(ob, "_map", min(catalogue.MAP_AIM[row["kind"]], int(MAP * close)))
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
