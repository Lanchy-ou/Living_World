"""What the village kit holds: the second round of the town kit. Shared by the sculpt (inside
Blender) and the build (host Python), so node names and catalogue rows cannot drift apart. No
Blender imports here.

The village kit adds to the town kit (round 1, `tools/blender/town/`) and leaves it as it is:
its buildings are assembled from round 1's modules (walls, roofs, chimneys, floors) and this
kit's own, and its rows name modules of both kits. It is not called `catalogue.py` because the
town kit's modules import theirs by that name.

A piece is a `module` (on the tile grid, assembled into buildings and crossings), a `house`
(a whole building), a `crossing` (a bridge or a ford over river water) or a `street` piece.
Every piece has a sculpt at its bare name, a Mid copy ending in `_mid` and a Map copy ending
in `_map`."""

import importlib.util
from pathlib import Path

FILE = "village.glb"
SCRIPT = "tools/blender/village/build.py"
LICENCE = "project original"

HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


#: The landform kit's covers (ART-05): a crossing sits on its river water and bank covers.
LAND = _load("landform_catalogue", HERE.parent / "biomes" / "catalogue.py").CLAY
#: The levels of river water and of its bank, in tiles below the grass (0).
WATER = LAND["water"][1]
BANK = LAND["bank"][1]

#: Triangle budgets per camera stop (asset-expansion-plan-v0.1 §3): Close, Mid, Map. A row
#: names the line it is held to (`budget`). The plan has no line for a crossing: a bridge
#: assembled from modules is held to the assembled-building line, as a house is, and the
#: ford, one piece, to the street-piece line (open question in the Handoff).
BUDGET = {"module": (1500, 400, 60), "house": (12000, 3000, 400), "street": (1500, 400, 60)}

#: Timber footbridge: the top of its deck above the grass, its clear width between the
#: handrails and the height of the top rail above the deck.
TIMBER_DECK = 0.24
TIMBER_RAIL = 0.62
#: Where its handrail posts stand off the middle of the deck, and their width: a resident
#: (0.5 wide) walks between the rails with 0.12 to spare at each shoulder.
TIMBER_RAIL_AT = 0.4
TIMBER_POST = 0.06
#: Where its plank ramp starts and ends on a bank tile (x, with the water towards +x).
TIMBER_RAMP = (-0.45, 0.0)
#: Stone bridge: the top of its road over the water, the parapet's thickness and its height
#: above the road. Its road ramps up across each bank tile from `STONE_FOOT` at the tile's
#: outer edge: a resident walks up 0.36 over a tile, a slope of 1 in 2.8.
STONE_DECK = 0.44
STONE_FOOT = 0.0
PARAPET = (0.11, 0.3)
#: The stone bridge's faces are coursed from a little below the water to the parapet's top.
STONE_COURSES = 5
STONE_BASE = WATER - 0.02

#: The open bay of a workshop's wall: its clear width (its height is a doorway's). Two bays
#: side by side keep a pier of 0.24 between them.
BAY_WIDTH = 0.76

#: The ford's stepping stones: (x, y, top, radii). Over the water a stone's top stands 0.075
#: clear of it; on a bank tile a stone is set into the mud. A stride is about a third of a tile.
FORD = [(-1.04, 0.05, BANK + 0.04, (0.17, 0.14, 0.07)), (-0.71, -0.06, BANK + 0.05, (0.16, 0.13, 0.08)),
        (-0.36, 0.06, 0.0, (0.15, 0.13, 0.1)), (0.0, -0.05, 0.006, (0.16, 0.14, 0.1)), (0.35, 0.06, 0.0, (0.15, 0.13, 0.1)),
        (0.7, -0.05, BANK + 0.05, (0.16, 0.13, 0.08)), (1.03, 0.05, BANK + 0.04, (0.17, 0.14, 0.07))]

#: Modules: (node, part, material, where it stands, footprint in tiles). Where a piece stands
#: is named as in the town kit; `boundary` is the line between two water tiles across a
#: crossing, `outside` the ground outside a wall (the piece's origin on the wall's face).
MODULES = [
    ("bridge_timber_end", "footbridge end on a bank", "timber", "tile", (1, 1)),
    ("bridge_timber_deck", "footbridge deck over water", "timber", "tile", (1, 1)),
    ("bridge_timber_trestle", "footbridge trestle", "timber", "boundary", (0, 1)),
    ("bridge_stone_end", "stone bridge abutment on a bank", "stone", "tile", (1, 1)),
    ("bridge_stone_arch", "stone bridge arch over water", "stone", "tile", (1, 1)),
    ("bridge_stone_pier", "stone bridge cutwaters", "stone", "boundary", (0, 1)),
    ("wall_stone_bay", "stone wall with open bay", "stone", "edge", (1, 0)),
    ("forge", "open forge with chimney stack", "stone", "outside", (1, 1)),
    ("anvil", "anvil on a block", "iron", "outside", (1, 1)),
    ("quench_trough", "quench trough", "stone", "outside", (1, 1)),
    ("wall_timber_bay", "timber wall with open bay", "timber", "edge", (1, 0)),
    ("sawhorse", "sawhorse with a log", "timber", "tile", (1, 1)),
    ("timber_stack", "stack of seasoning planks", "timber", "tile", (1, 1)),
    ("mill_wheel", "undershot mill wheel", "timber", "outside", (1, 1)),
    ("wall_board", "wall of boards", "board", "edge", (1, 0)),
    ("wall_board_upper", "wall of boards, upper storey", "board", "edge", (1, 0)),
    ("wall_board_door", "wall of boards with door", "board", "edge", (1, 0)),
    ("wall_board_cart", "wall of boards with cart door", "board", "edge", (1, 0)),
    ("wall_board_corner", "corner post of boarded walls", "board", "corner", (0, 0)),
    ("wall_board_gable_s3", "gable of boards", "board", "plate", (3, 0)),
    ("inn_sign", "hanging sign", "timber", "outside", (1, 0)),
    ("hall_post", "market hall post", "timber", "corner", (0, 0)),
    ("hall_plate", "market hall wall plate", "timber", "edge", (1, 0)),
    ("floor_flags", "flagstone floor", "stone", "tile", (1, 1)),
    ("wall_board_window", "wall with shuttered pane", "board", "edge", (1, 0)),
    ("wall_board_gable_s2", "wall of boards, short gable", "board", "plate", (2, 0)),
    ("roof_slate_slope_s2", "blue tile slope", "tile", "roof", (1, 1)),
    ("roof_slate_gable_s2_l", "blue tile slope, left verge", "tile", "roof", (1, 1)),
    ("roof_slate_gable_s2_r", "blue tile slope, right verge", "tile", "roof", (1, 1)),
    ("beacon_foot", "tower foot", "stone", "tile", (2, 2)),
    ("beacon_entry", "arched entrance", "stone", "tile", (2, 2)),
    ("beacon_shaft", "banded shaft", "stone", "plate", (2, 2)),
    ("beacon_gallery", "lantern gallery", "timber", "plate", (2, 2)),
    ("beacon_lantern", "amber lantern", "glass", "plate", (1, 1)),
    ("beacon_cap", "copper canopy", "copper", "roof", (2, 2)),
]

#: Street pieces: (node, part, material, where it stands, footprint), held to the street line.
STREET = [
    ("stall_produce", "produce stall", "timber", "tile", (2, 1)),
    ("trough", "water trough", "stone", "tile", (1, 1)),
    ("notice_board", "notice board", "timber", "tile", (1, 1)),
    ("market_cross", "market cross", "stone", "tile", (1, 1)),
    ("quay_pier", "rope-lashed pier", "timber", "tile", (2, 1)),
    ("net_rack", "net drying rack", "timber", "tile", (2, 1)),
    ("beached_hull", "beached hull", "timber", "tile", (2, 1)),
]

#: The clear openings (x0, x1, z0, z1) of this kit's wall modules that open, in the wall's frame.
OPENINGS = {"wall_stone_bay": (-BAY_WIDTH / 2, BAY_WIDTH / 2, 0.0, 1.3125),
            "wall_timber_bay": (-BAY_WIDTH / 2, BAY_WIDTH / 2, 0.0, 1.3125),
            "wall_board_door": (-0.31, 0.31, 0.0, 1.3125), "wall_board_cart": (-0.43, 0.43, 0.0, 1.38)}

#: Crossings: name -> (bridge material, span in water tiles). A bridge is assembled from its
#: material's modules: an end on each bank, an arch or a deck over each water tile, and a
#: pier or a trestle on each line between two water tiles.
CROSSINGS = {f"crossing_{material}_s{span}": (material, span) for material in ("timber", "stone") for span in (1, 2, 3)}

#: Buildings: name -> what `buildings.plan` builds it from. `walls` lists the wall material of
#: each storey from the ground up; `sides` lists, per storey, the kind of every wall tile of
#: each side (front, right gable, back, left gable), each side in the order it runs: the front
#: from left to right, the right side from front to back, the back from right to left and the
#: left side from back to front. A kind is "" (a plain wall), "door", "window", "shutters",
#: "bay" or "upper", "upper_window". `chimneys` are the x of chimneys on the ridge; `extras`
#: are other modules placed as they stand: (node, x, y, z, turn), in the frame of the walls.
#: A door or a bay in a stone wall stands off the end tiles, as in round 1: a corner's quoins
#: reach 0.31 along the wall and would close part of the opening.
#: `yard` is the number of the footprint's tiles at +X that are open ground beside the walls,
#: not under them; the walls stand on the rest; with `river` the yard is river water (the
#: mill's wheel turns in it). A `hall` has no walls: posts on every point
#: of its footprint's edge carry plates under its roof, over a flagstone floor, and each
#: tile of its front is a doorway.
HOUSES = {
    "smithy": {"footprint": (4, 2), "yard": 1, "walls": ("stone",), "roof": "tile",
               "sides": [(("window", "door", "window"), ("", ""), ("", "bay", ""), ("", ""))],
               "extras": [("forge", 1.5, 0.0, 0.0, 90), ("anvil", 2.1, -0.66, 0.0, 0),
                          ("quench_trough", 2.1, 0.78, 0.0, 0)]},
    "carpenter": {"footprint": (4, 2), "yard": 1, "walls": ("timber",), "roof": "thatch",
                  "sides": [(("window", "bay", "door"), ("", ""), ("", "window", ""), ("", ""))],
                  "extras": [("sawhorse", 2.05, -0.48, 0.0, 90), ("timber_stack", 2.0, 0.55, 0.0, 90)]},
    "mill": {"footprint": (4, 2), "yard": 1, "walls": ("stone", "timber"), "roof": "tile",
             "sides": [(("window", "door", ""), ("", ""), ("", "window", ""), ("", "")),
                       (("upper_window", "upper", "upper_window"), ("upper", "upper"), ("upper", "upper_window", "upper"),
                        ("upper", "upper"))],
             "river": True, "extras": [("mill_wheel", 1.5, 0.0, 0.0, 90)]},
    "barn": {"footprint": (4, 3), "walls": ("board", "board"), "roof": "thatch",
             "sides": [(("", "cart", "", "door"), ("", "", ""), ("", "", "", ""), ("", "", "")),
                       (("upper",) * 4, ("upper",) * 3, ("upper",) * 4, ("upper",) * 3)]},
    "inn": {"footprint": (4, 2), "walls": ("timber", "timber"), "roof": "tile", "steps": True, "chimneys": (1.05,),
            "sides": [(("window", "door", "window", "shutters"), ("window", ""), ("", "window", "door", ""), ("", "")),
                      (("upper_window", "upper_window", "upper_window", "upper_window"), ("upper", "upper_window"),
                       ("upper", "upper_window", "upper", "upper_window"), ("upper_window", "upper"))],
            "extras": [("inn_sign", 0.0, -1.0, 0.0, 0), ("bench", -1.5, -1.2, 0.0, 0), ("bench", 1.5, -1.2, 0.0, 0)]},
    "market_hall": {"footprint": (3, 2), "hall": True, "walls": ("timber",), "roof": "tile", "hip": True,
                    "extras": [("crates", -0.8, 0.35, 0.05, 10), ("barrels", 0.85, 0.4, 0.05, 0)]},
    "lighthouse": {"node": "harbour_beacon", "footprint": (2, 2), "walls": ("stone", "stone"),
                   "roof": "copper", "shape": "cone",
                   "stack": [("beacon_foot", 0.0), ("beacon_entry", 0.0), ("beacon_shaft", 1.4),
                             ("beacon_gallery", 2.55), ("beacon_lantern", 2.765), ("beacon_cap", 3.52)],
                   "doors": [(0.0, -0.90, 0.0, 0)]},
    "fisher cottage": {"node": "shore_cottage", "footprint": (3, 2), "walls": ("board",), "roof": "tile",
                       "sides": [(("window", "door", "window"), ("window", ""), ("", "window", ""), ("", ""))],
                       "chimneys": (-0.88,), "blue_tiles": True},
}


def house_node(name):
    return HOUSES[name].get("node", "house_" + name)


def rows(triangles, plans, crossings, measures):
    """Catalogue rows. `triangles(node)` reads a node's count from the exported file;
    `plans[name]` is `buildings.plan` of a building: its module placements (node, x, y, z,
    turn) and its doorways (x, y, z, turn); `crossings[name]` is `buildings.crossing` of a
    crossing: its placements and its walking line [(x, z)] along the middle of its deck;
    `measures` holds the town kit's measures a scene needs. Tiles and degrees, on Blender's
    axes (x right, y away from the front, z up)."""
    def stops(node):
        return {"close": triangles(node), "mid": triangles(node + "_mid"), "map": triangles(node + "_map")}

    def piece(group, budget, node, part, material, stands, footprint):
        return {"node": node, "group": group, "part": part, "material": material, "stands": stands,
                "footprint": list(footprint), "triangles": stops(node), "budget": budget, "instancable": True}

    def placements(plan):
        return [[node, *(round(v, 6) for v in place)] for node, *place in plan]

    out = [piece("module", "module", *module) for module in MODULES]
    for row in out:
        if row["part"].startswith("wall"):
            row["height"] = measures["storey"]
        if row["node"] in OPENINGS:
            row["opening"] = [round(v, 6) for v in OPENINGS[row["node"]]]
    for name, spec in HOUSES.items():
        row = piece("house", "house", house_node(name), name, "+".join((*spec["walls"], spec["roof"])), "tile",
                    spec["footprint"])
        row.update(storeys=len(spec["walls"]), roof=spec.get("shape", "hip" if spec.get("hip") else "gable"),
                   modules=placements(plans[name][0]), doors=[[round(v, 6) for v in door] for door in plans[name][1]])
        if spec.get("yard"):
            row.update(yard=spec["yard"], river=spec.get("river", False))
        out.append(row)
    for name, (material, span) in CROSSINGS.items():
        row = piece("crossing", "house", name, f"{'footbridge' if material == 'timber' else 'stone bridge'}, span {span}",
                    material, "river", (span + 2, 1))
        row.update(span=span, modules=placements(crossings[name][0]),
                   deck=[[round(x, 6), round(z, 6)] for x, z in crossings[name][1]],
                   width=round(crossings[name][2], 6))
        out.append(row)
    out += [piece("street", "street", *street) for street in STREET]
    row = piece("crossing", "street", "ford", "ford, stepping stones", "stone", "river", (3, 1))
    row.update(span=1, modules=[], deck=[[-1.5, 0.0], *([round(x, 6), round(top, 6)] for x, _, top, _ in FORD), [1.5, 0.0]],
               width=round(2 * min(radii[1] for *_, radii in FORD), 6))
    out.append(row)
    return out
