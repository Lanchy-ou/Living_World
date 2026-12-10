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
import parts  # noqa: E402
import roofs  # noqa: E402
import street  # noqa: E402
import walls  # noqa: E402
from shapes import Sculpture, merge, placed  # noqa: E402
from clay import clay_material  # noqa: E402


def sculpts():
    """Node -> (the sculpt, its Map form), both as functions."""
    out = {"floor_earth": (parts.floor, lambda: parts.floor(1)), "chimney_stone": (parts.chimney, parts.far_chimney),
           "steps_stone": (parts.steps, parts.far_steps), "lean_to": (parts.lean_to, parts.far_lean_to),
           "wall_timber_open": (walls.timber_open, walls.far_open)}
    for material, wall, corner, end, gable in (
            ("stone", walls.stone_wall, walls.stone_corner, walls.stone_end, walls.stone_gable),
            ("timber", walls.timber_wall, walls.timber_corner, walls.timber_end, walls.timber_gable)):
        for kind, holes in (("plain", ()), ("door", (walls.DOOR,)), ("window", (walls.WINDOW,)), ("shutters", (walls.WINDOW,)),
                            ("upper", ()), ("upper_window", (walls.WINDOW,))):
            node = f"wall_{material}" + ("" if kind == "plain" else "_" + kind)
            out[node] = (lambda wall=wall, kind=kind: wall(kind),
                         lambda material=material, holes=holes, kind=kind: walls.far_wall(material, holes, shuttered=kind == "shutters"))
        out[f"wall_{material}_corner"] = (corner, lambda material=material: walls.far_corner(material))
        out[f"wall_{material}_end"] = (end, lambda material=material: walls.far_end(material))
        for span in catalogue.SPANS:
            out[f"wall_{material}_gable_s{span}"] = (
                lambda gable=gable, span=span: gable(span),
                lambda material=material, span=span: walls.far_wall(material, (), -span / 2, span / 2, span / 2 + 0.06, True))
    for material in catalogue.ROOFS:
        for span in catalogue.SPANS:
            for suffix, end in ((f"slope_s{span}", None), (f"gable_s{span}_l", "l"), (f"gable_s{span}_r", "r")):
                out[f"roof_{material}_{suffix}"] = (lambda material=material, span=span, end=end: roofs.slope(material, span, end),
                                                    lambda material=material, span=span, end=end: roofs.far_slope(material, span, end))
            out[f"roof_{material}_corner_s{span}"] = (lambda material=material, span=span: roofs.corner(material, span),
                                                      lambda material=material, span=span: roofs.far_corner(material, span))
        out[f"roof_{material}_ridge"] = (lambda material=material: roofs.ridge(material),
                                         lambda material=material: roofs.far_ridge(material))
        out[f"roof_{material}_ridge_end"] = (lambda material=material: roofs.ridge(material, 1),
                                             lambda material=material: roofs.far_ridge(material, 1))
        out[f"roof_{material}_ridge_single"] = (lambda material=material: roofs.ridge(material, 2),
                                                lambda material=material: roofs.far_ridge(material, 2))
    out.update({
        "well": (street.well, street.far_well), "stall": (street.stall, street.far_stall),
        "handcart": (street.handcart, street.far_handcart), "barrels": (street.barrels, street.far_barrels),
        "crates": (street.crates, street.far_crates), "bench": (street.bench, street.far_bench),
        "lamp_post": (street.lamp_post, street.far_lamp_post), "signpost": (street.signpost, street.far_signpost),
        "fence": (street.fence, lambda: street.far_fence("fence")), "fence_gate": (street.fence_gate, lambda: street.far_fence("gate")),
        "fence_post": (street.fence_post, lambda: street.far_fence("post")),
        "wall_low": (street.wall_low, street.far_wall_low), "wall_low_pier": (street.wall_low_pier, lambda: street.far_wall_low(True)),
        "road_paved": (street.road_paved, lambda: street.far_road("paved", "tile")),
        "road_paved_edge": (street.road_paved_edge, lambda: street.far_road("paved", "edge")),
        "road_paved_corner": (street.road_paved_corner, lambda: street.far_road("paved", "corner")),
        "road_dirt": (street.road_dirt, lambda: street.far_road("dirt", "tile")),
        "road_dirt_edge": (street.road_dirt_edge, lambda: street.far_road("dirt", "edge")),
        "road_dirt_corner": (street.road_dirt_corner, lambda: street.far_road("dirt", "corner")),
    })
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
    for group, pieces in (("module", catalogue.MODULES), ("street", catalogue.STREET)):
        for node, _, _, stands, _ in pieces:
            sculpt, far = made[node]
            # A piece that stands on the ground is darkened where it meets it. An upper storey
            # stands on a wall, and a road lies in the ground.
            grounded = stands in ("edge", "corner", "end", "tile", "door") and "_upper" not in node and not node.startswith("road_")
            ob = sculpt.finish(node, mat, ground=grounded)
            level(ob, "_mid", min(0.6, 0.95 * catalogue.BUDGET[group][1] / triangles(ob)))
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
        for i, (x, y, z, turn) in enumerate(doors):
            door = bpy.data.objects.new(f"{node}_door_{i}", None)
            bpy.context.collection.objects.link(door)
            door.location = (x, y, z)
            door.rotation_euler = (0, 0, math.radians(turn))
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
