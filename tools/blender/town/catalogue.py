"""What the town kit holds. Shared by the sculpt (inside Blender) and the build (host
Python), so node names and catalogue rows cannot drift apart. No Blender imports here.

A piece is a `module` (walls, roofs and house parts on the tile grid, assembled into houses),
a `house` (assembled from modules by `houses.py`) or a `street` piece. Every piece has a
sculpt at its bare name, a Mid copy ending in `_mid` and a Map copy ending in `_map`."""

FILE = "town.glb"
SCRIPT = "tools/blender/town/build.py"
LICENCE = "project original"

#: Height of one storey, ground to wall plate, in tiles. A resident is 1.0 tall, so a
#: storey is one and a half residents: room for a doorway with a lintel and a plate over it.
STOREY = 1.5
#: Wall thickness. The outer face lies on the footprint's edge; the wall stands inside it.
WALL = 0.14
#: A doorway's clear width and height. A resident is 0.5 wide, 0.32 deep and 1.0 tall, so
#: one passes with 0.06 to spare at each shoulder and 0.31 over the head. The height is
#: seven of a storey's eight stone courses.
DOOR = (0.62, 1.3125)
#: The open shop front: its clear width and height over the counter.
SHOP = (0.84, 0.66)

#: Roof measures per material. Every roof has a 45-degree pitch. `eave` and `verge` are how
#: far the roof hangs over the wall under its foot and over a gable; `thick` is its
#: thickness measured straight up; `ridge` is how far a ridge piece reaches below the top of
#: the joint of the two slopes it sits on.
ROOF = {
    "thatch": {"eave": 0.25, "verge": 0.15, "thick": 0.28, "ridge": -0.295},
    "tile": {"eave": 0.18, "verge": 0.08, "thick": 0.09, "ridge": -0.12},
}
#: A chimney's foot lies this far below the line where the two slopes' undersides meet.
CHIMNEY_SINK = 0.25
#: The height of the landing of the steps before a door.
STEPS = 0.06

#: Triangle budgets per camera stop (asset-expansion-plan-v0.1 §3): Close, Mid, Map.
BUDGET = {"module": (1500, 400, 60), "house": (12000, 3000, 400), "street": (1500, 400, 60)}

#: Spans (the building's depth in tiles) a roof is made for: footprints from 2 x 2 to 4 x 3.
SPANS = (2, 3)
#: Every footprint the kit's roofs close over: `w` along the ridge by `d` across it.
FOOTPRINTS = ((2, 2), (3, 2), (4, 2), (3, 3), (4, 3))
WALLS = ("stone", "timber")
ROOFS = ("thatch", "tile")

#: Modules: (node, part, material, where it stands, footprint in tiles).
#: A wall stands on a tile `edge` (inside the footprint), a corner piece on a `corner`, a
#: gable on the wall `plate`, a roof piece on the `roof`, steps before a `door` and a floor
#: on a `tile`. A wall end stands at a wall's cut `end`, on the middle of its thickness, so
#: the same piece closes a wall's left end when turned half round.
MODULES = []
for _material in WALLS:
    MODULES += [
        (f"wall_{_material}", "wall", _material, "edge", (1, 0)),
        (f"wall_{_material}_door", "wall with door", _material, "edge", (1, 0)),
        (f"wall_{_material}_window", "wall with window", _material, "edge", (1, 0)),
        (f"wall_{_material}_shutters", "wall with shutters", _material, "edge", (1, 0)),
        (f"wall_{_material}_upper", "wall, upper storey", _material, "edge", (1, 0)),
        (f"wall_{_material}_upper_window", "wall with window, upper storey", _material, "edge", (1, 0)),
        (f"wall_{_material}_corner", "corner", _material, "corner", (0, 0)),
        (f"wall_{_material}_end", "wall end", _material, "end", (0, 0)),
    ]
    MODULES += [(f"wall_{_material}_gable_s{_span}", "gable", _material, "plate", (_span, 0)) for _span in SPANS]
MODULES.append(("wall_timber_open", "wall with open shop front", "timber", "edge", (1, 0)))
for _roof in ROOFS:
    for _span in SPANS:
        MODULES += [
            (f"roof_{_roof}_slope_s{_span}", "roof slope", _roof, "roof", (1, _span / 2)),
            (f"roof_{_roof}_gable_s{_span}_l", "roof gable end, left", _roof, "roof", (1, _span / 2)),
            (f"roof_{_roof}_gable_s{_span}_r", "roof gable end, right", _roof, "roof", (1, _span / 2)),
            (f"roof_{_roof}_corner_s{_span}", "roof corner (hip)", _roof, "roof", (_span / 2, _span / 2)),
        ]
    MODULES += [
        (f"roof_{_roof}_ridge", "roof ridge", _roof, "roof", (1, 0)),
        (f"roof_{_roof}_ridge_end", "roof ridge end", _roof, "roof", (1, 0)),
        (f"roof_{_roof}_ridge_single", "roof ridge, single tile", _roof, "roof", (1, 0)),
    ]
MODULES += [
    ("floor_earth", "floor", "earth", "tile", (1, 1)),
    ("chimney_stone", "chimney", "stone", "roof", (0, 0)),
    ("steps_stone", "steps", "stone", "door", (1, 0)),
    ("lean_to", "lean-to", "timber", "edge", (2, 1)),
]

#: Street pieces: (node, part, material, where it stands, footprint in tiles). A fence or a
#: low wall runs along a tile `edge`; its post or pier closes a run at a `corner`; a road
#: edge lies along the `edge` of a road tile, outside it.
STREET = [
    ("well", "well", "stone", "tile", (1, 1)),
    ("stall", "market stall", "timber", "tile", (2, 1)),
    ("handcart", "handcart", "timber", "tile", (2, 1)),
    ("barrels", "barrels", "timber", "tile", (1, 1)),
    ("crates", "crates", "timber", "tile", (1, 1)),
    ("bench", "bench", "timber", "tile", (1, 1)),
    ("lamp_post", "lamp post, unlit", "timber", "tile", (1, 1)),
    ("signpost", "signpost", "timber", "tile", (1, 1)),
    ("fence", "fence", "timber", "edge", (1, 0)),
    ("fence_gate", "fence gate", "timber", "edge", (1, 0)),
    ("fence_post", "fence post", "timber", "corner", (0, 0)),
    ("wall_low", "low wall", "stone", "edge", (1, 0)),
    ("wall_low_pier", "low wall pier", "stone", "corner", (0, 0)),
    ("road_paved", "paved road", "stone", "tile", (1, 1)),
    ("road_paved_edge", "paved road edge", "stone", "edge", (1, 0)),
    ("road_paved_corner", "paved road corner", "stone", "corner", (0, 0)),
    ("road_dirt", "dirt road", "earth", "tile", (1, 1)),
    ("road_dirt_edge", "dirt road edge", "earth", "edge", (1, 0)),
    ("road_dirt_corner", "dirt road corner", "earth", "corner", (0, 0)),
]

#: Houses: name -> what `houses.plan` builds it from. `walls` lists the wall material of
#: each storey from the ground up; the seed decides where the door and the windows go.
#: `hip` closes the roof with corner pieces instead of gables; `front` names a module for
#: every front tile but the door's; `chimney` and `lean_to` name the end they stand at
#: (-1 left, 1 right); `shutters` is the share of ground-floor windows that have them.
HOUSES = {
    "cottage": {"footprint": (3, 2), "walls": ("stone",), "roof": "thatch", "seed": 61, "chimney": -1},
    "townhouse": {"footprint": (3, 2), "walls": ("stone", "timber"), "roof": "tile", "seed": 23, "chimney": 1,
                  "steps": True, "shutters": 0.7},
    "workshop": {"footprint": (4, 3), "walls": ("timber",), "roof": "thatch", "seed": 12, "lean_to": 1,
                 "shutters": 0.3},
    "shop": {"footprint": (2, 2), "walls": ("timber",), "roof": "tile", "seed": 5, "hip": True,
             "front": "wall_timber_open", "side_door": True, "shutters": 1.0},
}


def house_node(name):
    return "house_" + name


def rows(triangles, plans):
    """Catalogue rows. `triangles(node)` reads a node's count from the exported file;
    `plans[name]` is `houses.plan` of a house: its module placements (node, x, y, z, turn)
    and its doorways (x, y, z, turn), in tiles and degrees, on Blender's axes (x right, y
    away from the front, z up)."""
    def stops(node):
        return {"close": triangles(node), "mid": triangles(node + "_mid"), "map": triangles(node + "_map")}

    def piece(group, node, part, material, stands, footprint):
        return {"node": node, "group": group, "part": part, "material": material, "stands": stands,
                "footprint": list(footprint), "triangles": stops(node), "instancable": True}

    out = [piece("module", *module) for module in MODULES]
    for row in out:
        if row["part"].startswith("wall"):
            row["height"] = STOREY
        if row["part"] == "wall with door":
            row["opening"] = list(DOOR)
        if row["part"] == "wall with open shop front":
            row["opening"] = list(SHOP)
        # Where a roof piece is mounted: a slope or a corner against the wall plate, a ridge
        # or a chimney against the line where the slopes' undersides meet (plate + span / 2).
        if row["node"].startswith("roof_"):
            dims = ROOF[row["material"]]
            row["mount"] = round(dims["thick"] + dims["ridge"] if "ridge" in row["node"] else -dims["eave"], 6)
        if row["node"] == "chimney_stone":
            row["mount"] = -CHIMNEY_SINK
    for name, spec in HOUSES.items():
        row = piece("house", house_node(name), name, "+".join((*spec["walls"], spec["roof"])), "tile", spec["footprint"])
        row.update(storeys=len(spec["walls"]), seed=spec["seed"], roof="hip" if spec.get("hip") else "gable",
                   modules=[[node, *(round(v, 6) for v in place)] for node, *place in plans[name][0]],
                   doors=[[round(v, 6) for v in door] for door in plans[name][1]])
        out.append(row)
    out += [piece("street", *street) for street in STREET]
    return out
