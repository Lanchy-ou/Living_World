"""Sculpt the town kit, bake local occlusion and export it as one GLB: every module, every
house assembled from the modules, and their Mid and Map copies."""

import math
import sys
from pathlib import Path

import bmesh
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalogue  # noqa: E402
import houses  # noqa: E402
import roofs  # noqa: E402
import walls  # noqa: E402
from shapes import Sculpture, grid, merge, mix, placed, wrap  # noqa: E402
from clay import clay_material  # noqa: E402


def floor(cells=2):
    """One tile of trodden earth inside a house."""
    b = Sculpture()
    lines = [-0.5 + k / cells for k in range(cells + 1)]
    grid(b, lines, lines, lambda u, v: (u, v, 0.012),
         lambda p, u, v: mix("6F604D", "5C4F40", 0.5 + 0.5 * wrap(p, 5, 7.0)))
    return b


def sculpts():
    """Node -> (the sculpt, its Map form), both as functions."""
    out = {"floor_earth": (floor, lambda: floor(1))}
    for material, wall, corner, gable in (("stone", walls.stone_wall, walls.stone_corner, walls.stone_gable),
                                          ("timber", walls.timber_wall, walls.timber_corner, walls.timber_gable)):
        for kind, holes in (("plain", ()), ("door", (walls.DOOR,)), ("window", (walls.WINDOW,))):
            node = f"wall_{material}" + ("" if kind == "plain" else "_" + kind)
            out[node] = (lambda wall=wall, kind=kind: wall(kind),
                         lambda material=material, holes=holes: walls.far_wall(material, holes))
        out[f"wall_{material}_corner"] = (corner, lambda material=material: walls.far_corner(material))
        for span in catalogue.SPANS:
            out[f"wall_{material}_gable_s{span}"] = (
                lambda gable=gable, span=span: gable(span),
                lambda material=material, span=span: walls.far_wall(material, (), -span / 2, span / 2, span / 2 + 0.06, True))
    for span in catalogue.SPANS:
        for suffix, end in (("slope_s%d" % span, None), ("gable_s%d_l" % span, "l"), ("gable_s%d_r" % span, "r")):
            out["roof_thatch_" + suffix] = (lambda span=span, end=end: roofs.thatch_slope(span, end),
                                            lambda span=span, end=end: roofs.far_slope(span, end))
    out["roof_thatch_ridge"] = (roofs.thatch_ridge, roofs.far_ridge)
    out["roof_thatch_ridge_end"] = (lambda: roofs.thatch_ridge(True), lambda: roofs.far_ridge(True))
    return out


def triangles(ob):
    return sum(len(poly.vertices) - 2 for poly in ob.data.polygons)


def level(source, suffix, ratio):
    """A distance copy: collapsed after the pigment bake, so it keeps the baked shading."""
    ob = source.copy()
    ob.data = source.data.copy()
    ob.name = source.name + suffix
    bpy.context.collection.objects.link(ob)
    modifier = ob.modifiers.new("Distance level", "DECIMATE")
    modifier.ratio = ratio
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    ob.data.validate()
    return ob


def weld(ob):
    """Join the points that modules share along their edges, so a house is shaded across
    its joints as one piece of clay."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(ob.data)
    bm.free()


def build(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    made = {node: (sculpt(), far()) for node, (sculpt, far) in sculpts().items()}
    for node, _, _, stands, _ in catalogue.MODULES:
        sculpt, far = made[node]
        # A piece that stands on the ground is darkened where it meets it.
        grounded = stands in ("edge", "corner", "tile")
        ob = sculpt.finish(node, mat, ground=grounded)
        level(ob, "_mid", min(0.6, 0.95 * catalogue.BUDGET["module"][1] / triangles(ob)))
        far.finish(node + "_map", mat, ground=grounded)
    for name, spec in catalogue.HOUSES.items():
        node = catalogue.house_node(name)
        placements, doors = houses.plan(spec)
        close, far = Sculpture(), Sculpture()
        for module, x, y, z, turn in placements:
            merge(close, made[module][0], placed(x, y, z, turn))
            merge(far, made[module][1], placed(x, y, z, turn))
        ob = close.finish(node, mat)
        weld(ob)
        level(ob, "_mid", min(0.3, 0.95 * catalogue.BUDGET["house"][1] / triangles(ob)))
        far.finish(node + "_map", mat)
        for i, (x, y, turn) in enumerate(doors):
            door = bpy.data.objects.new(f"{node}_door_{i}", None)
            bpy.context.collection.objects.link(door)
            door.location = (x, y, 0)
            door.rotation_euler = (0, 0, math.radians(turn))
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
