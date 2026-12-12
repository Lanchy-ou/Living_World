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

import beacon  # noqa: E402
import cottage  # noqa: E402
import hull  # noqa: E402
import crossings  # noqa: E402
import market  # noqa: E402
import quay  # noqa: E402
import trades  # noqa: E402
import works  # noqa: E402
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
        "wall_timber_bay": (works.timber_bay, works.far_timber_bay),
        "sawhorse": (works.sawhorse, works.far_sawhorse),
        "timber_stack": (works.timber_stack, works.far_timber_stack),
        "mill_wheel": (works.mill_wheel, works.far_mill_wheel),
        "wall_board": (works.board_wall, works.far_board),
        "wall_board_upper": (lambda: works.board_wall("upper"), works.far_board),
        "wall_board_door": (lambda: works.board_wall("door"), lambda: works.far_board("door")),
        "wall_board_cart": (lambda: works.board_wall("cart"), lambda: works.far_board("cart")),
        "wall_board_corner": (works.board_corner, works.far_board_corner),
        "wall_board_gable_s3": (lambda: works.board_gable(3), lambda: works.far_board_gable(3)),
        "inn_sign": (market.inn_sign, market.far_inn_sign),
        "hall_post": (market.hall_post, market.far_hall_post),
        "hall_plate": (market.hall_plate, market.far_hall_plate),
        "floor_flags": (market.floor_flags, market.far_floor_flags),
        "stall_produce": (market.stall_produce, market.far_stall_produce),
        "trough": (market.trough, market.far_trough),
        "notice_board": (market.notice_board, market.far_notice_board),
        "market_cross": (market.market_cross, market.far_market_cross),
        "quay_pier": (quay.quay_pier, quay.far_quay_pier),
        "net_rack": (quay.net_rack, quay.far_net_rack),
        "beached_hull": (hull.hull, hull.far_hull),
        "wall_board_window": (cottage.window, lambda: cottage.window(far=True)),
        "wall_board_gable_s2": (lambda: works.board_gable(2), lambda: works.far_board_gable(2)),
        "roof_slate_slope_s2": (cottage.slate, lambda: cottage.slate(far=True)),
        "roof_slate_gable_s2_l": (lambda: cottage.slate("l"), lambda: cottage.slate("l", far=True)),
        "roof_slate_gable_s2_r": (lambda: cottage.slate("r"), lambda: cottage.slate("r", far=True)),
        "beacon_foot": (beacon.foot, lambda: beacon.foot(far=True)),
        "beacon_entry": (beacon.entry, lambda: beacon.entry(far=True)),
        "beacon_shaft": (beacon.shaft, lambda: beacon.shaft(far=True)),
        "beacon_gallery": (beacon.gallery, lambda: beacon.gallery(far=True)),
        "beacon_lantern": (beacon.lantern, lambda: beacon.lantern(far=True)),
        "beacon_cap": (beacon.cap, lambda: beacon.cap(far=True)),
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

    def seat(ob):
        """Put the lowest remaining point on the mat after edge collapse."""
        low = min(vertex.co.z for vertex in ob.data.vertices)
        for vertex in ob.data.vertices:
            vertex.co.z -= low

    def single(node, group, grounded=True):
        sculpt, far = get(node)
        ob = sculpt.finish(node, mat, ground=grounded)
        if node.startswith("beacon_"):
            # Preserve the pigment edges that the general decimator would collapse.
            own[node][0](mid=True).finish(node + "_mid", mat)
        elif node == "quay_pier":
            quay.mid_quay_pier().finish(node + "_mid", mat)
        else:
            mid = town.level(ob, "_mid", min(0.6, 0.95 * kit.BUDGET[group][1] / town.triangles(ob)))
            if node == "net_rack":
                # Restore the four feet to the ground after collapsing the angled legs.
                for vertex in mid.data.vertices:
                    if vertex.co.z < 0.04:
                        vertex.co.z = 0.0
            if node.startswith("roof_slate_") or node == "beached_hull":
                seat(mid)
        far.finish(node + "_map", mat, ground=grounded)

    def assembled(node, placements, doors=()):
        close, far = Sculpture(), Sculpture()
        for module, x, y, z, turn in placements:
            merge(close, get(module)[0], placed(x, y, z, turn))
            merge(far, get(module)[1], placed(x, y, z, turn))
        ob = close.finish(node, mat)
        town.weld(ob)
        if node == "harbour_beacon":
            middle = Sculpture()
            for module, x, y, z, turn in placements:
                merge(middle, own[module][0](mid=True), placed(x, y, z, turn))
            middle.finish(node + "_mid", mat)
        else:
            mid = town.level(ob, "_mid", min(0.3, 0.95 * kit.BUDGET["house"][1] / town.triangles(ob)))
            if node == "shore_cottage":
                seat(mid)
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
    for node, *_ in kit.STREET:
        single(node, "street")
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_attributes=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
