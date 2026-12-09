"""What the town kit holds. Shared by the sculpt (inside Blender) and the build (host
Python), so node names and catalogue rows cannot drift apart. No Blender imports here.

A piece is a `module` (walls, roofs: one tile long, assembled into houses), a `house`
(assembled from modules by `houses.py`) or a `street` piece. Every piece has a sculpt at its
bare name, a Mid copy ending in `_mid` and a Map copy ending in `_map`."""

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

#: Triangle budgets per camera stop (asset-expansion-plan-v0.1 §3): Close, Mid, Map.
BUDGET = {"module": (1500, 400, 60), "house": (12000, 3000, 400), "street": (1500, 400, 60)}

#: Spans (the building's depth in tiles) a roof is made for: footprints from 2 x 2 to 4 x 3.
SPANS = (2,)

#: Modules: (node, part, material, where it stands, footprint in tiles).
#: A wall stands on a tile `edge` (inside the footprint), a corner piece on a `corner`,
#: a gable on the wall `plate` and a roof piece on the `roof`.
MODULES = []
for _material in ("stone", "timber"):
    MODULES += [
        (f"wall_{_material}", "wall", _material, "edge", (1, 0)),
        (f"wall_{_material}_door", "wall with door", _material, "edge", (1, 0)),
        (f"wall_{_material}_window", "wall with window", _material, "edge", (1, 0)),
        (f"wall_{_material}_corner", "corner", _material, "corner", (0, 0)),
    ]
    MODULES += [(f"wall_{_material}_gable_s{_span}", "gable", _material, "plate", (_span, 0)) for _span in SPANS]
for _span in SPANS:
    MODULES += [
        (f"roof_thatch_slope_s{_span}", "roof slope", "thatch", "roof", (1, _span / 2)),
        (f"roof_thatch_gable_s{_span}_l", "roof gable end, left", "thatch", "roof", (1, _span / 2)),
        (f"roof_thatch_gable_s{_span}_r", "roof gable end, right", "thatch", "roof", (1, _span / 2)),
    ]
MODULES += [
    ("roof_thatch_ridge", "roof ridge", "thatch", "roof", (1, 0)),
    ("roof_thatch_ridge_end", "roof ridge end", "thatch", "roof", (1, 0)),
    ("floor_earth", "floor", "earth", "tile", (1, 1)),
]

#: Houses: name -> what `houses.assemble` builds it from. `walls` lists the wall material of
#: each storey from the ground up; the seed decides where the door and the windows go.
HOUSES = {
    "cottage": {"footprint": (3, 2), "walls": ("stone",), "roof": "thatch", "seed": 61},
}


def house_node(name):
    return "house_" + name


def rows(triangles):
    """Catalogue rows; `triangles(node)` reads a node's count from the exported file."""
    def stops(node):
        return {"close": triangles(node), "mid": triangles(node + "_mid"), "map": triangles(node + "_map")}

    out = [{"node": node, "group": "module", "part": part, "material": material, "stands": stands,
            "footprint": list(footprint), "triangles": stops(node), "instancable": True}
           for node, part, material, stands, footprint in MODULES]
    for row in out:
        if row["part"].startswith("wall"):
            row["height"] = STOREY
        if row["part"] == "wall with door":
            row["opening"] = list(DOOR)
    out += [{"node": house_node(name), "group": "house", "part": name, "material": "+".join((*spec["walls"], spec["roof"])),
             "stands": "tile", "footprint": list(spec["footprint"]), "storeys": len(spec["walls"]), "seed": spec["seed"],
             "triangles": stops(house_node(name)), "instancable": True}
            for name, spec in HOUSES.items()]
    return out
