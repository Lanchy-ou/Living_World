"""What the second landform kit holds: desert, wetland, coast and valley. Shared by the sculpt (inside
Blender) and the build (host Python), so node names and catalogue rows cannot drift apart.

The kit follows the first landform kit (`../biomes/`) in everything a viewer or a map
generator reads: the dual grid, the edge shapes and their masks, the budgets, the node
names and the row shape of the catalogue. It reads that kit's catalogue (never changes it)
for the shapes, the budgets and the plain clay of the round-1 covers its edges link to.
"""

import importlib.util
from itertools import combinations
from pathlib import Path


def _biomes_catalogue():
    """The first kit's catalogue, loaded under its own name so it never shadows this one."""
    spec = importlib.util.spec_from_file_location(
        "biomes_catalogue", Path(__file__).resolve().parents[1] / "biomes" / "catalogue.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BIOMES = _biomes_catalogue()

FILE = "lands.glb"
SCRIPT = "tools/blender/lands/build.py"
LICENCE = "project original"

#: Budgets of asset-expansion-plan-v0.1 §3 (triangles per piece and stop), as the first kit
#: states them: scatter at Map 45, a tree with a crown 70 (owner, 2026-12-09).
BUDGET = BIOMES.BUDGET
#: The scatter kinds on the tree line. Every one has a crown; the kit has no bare tree.
BUDGET_OF = {"palm": "tree", "willow": "tree", "alder": "tree", "firspire": "tree"}

#: Ground covers: (cover, landform). Their look is in `ground.LOOKS`.
COVERS = [
    ("dune", "desert"), ("hardpan", "desert"), ("gravel", "desert"), ("salt", "desert"), ("oasis", "desert"),
    ("marsh", "wetland"), ("mud", "wetland"), ("bog", "wetland"), ("peat", "wetland"), ("reedbed", "wetland"),
]
#: The plain clay of each cover: (pigment, level in tiles, glaze). A swatch shows exactly this
#: along its border; these are also the values a viewer would hand the field renderer to draw
#: a cover as a pigment instead of a mesh.
CLAY = {
    # Desert. Dune sand is a deep warm ochre, apart from the pale cream of the beach (E2C99F).
    "dune": ("D49A5B", 0.006, 0.0), "hardpan": ("A86B4A", -0.002, 0.0), "gravel": ("857A6E", 0.002, 0.0),
    "salt": ("EEE8DC", -0.006, 0.15), "oasis": ("2C9A86", -0.06, 1.0),
    # Wetland.
    "marsh": ("5F7D44", -0.008, 0.0), "mud": ("54422F", -0.022, 0.3), "bog": ("2D3329", -0.065, 1.0),
    "peat": ("4E3527", -0.006, 0.0), "reedbed": ("A99560", -0.014, 0.0),
}
#: The round-1 covers this kit's edges reach, with their clay from the first kit.
LINKED = ("sand", "grass", "earth", "water", "bank", "forest")
#: Swatch variants of every cover.
COVER_VARIANTS = BIOMES.COVER_VARIANTS

#: Pairs inside a landform: every two of its covers.
INNER = [(first, second, landform) for landform in ("desert", "wetland")
         for first, second in combinations([cover for cover, own in COVERS if own == landform], 2)]
#: Pairs that link a cover of this kit to one of the first kit, so the two kits meet.
CROSS = [
    ("dune", "sand", "desert"), ("dune", "grass", "desert"), ("hardpan", "earth", "desert"),
    ("oasis", "water", "desert"), ("oasis", "bank", "desert"),
    ("marsh", "grass", "wetland"), ("marsh", "forest", "wetland"), ("mud", "bank", "wetland"),
    ("bog", "water", "wetland"), ("bog", "bank", "wetland"),
]
#: Cover pairs with edge pieces: (first, second, landform). Either order may meet in a map.
PAIRS = INNER + CROSS
#: Edge shapes and their variants: the first kit's, so one rule picks pieces from both kits.
SHAPES = BIOMES.SHAPES
SHAPE_VARIANTS = BIOMES.SHAPE_VARIANTS

#: Scatter kinds: (kind, landform, variants, what it stands on).
TREE_VARIANTS = ("a", "b", "c", "small_a", "small_b")
SCATTER = [
    ("palm", "desert", TREE_VARIANTS, "dune, hardpan"),
    ("dryshrub", "desert", ("a", "b", "c"), "hardpan, gravel, dune"),
    ("succulent", "desert", ("a", "b", "c"), "gravel, hardpan"),
    ("desertboulder", "desert", ("a", "b", "c"), "gravel, hardpan, dune"),
    ("stones", "desert", ("a", "b", "c"), "gravel, hardpan, salt"),
    ("deadbush", "desert", ("a", "b", "c"), "hardpan, salt, dune"),
    ("dunegrass", "desert", ("a", "b", "c"), "dune"),
    ("willow", "wetland", TREE_VARIANTS, "marsh, peat"),
    ("alder", "wetland", TREE_VARIANTS, "marsh, peat, mud"),
    ("cattail", "wetland", ("a", "b", "c"), "reedbed, mud"),
    ("tussock", "wetland", ("a", "b", "c"), "marsh, peat"),
    ("lilypads", "wetland", ("a", "b", "c"), "bog"),
    ("stump", "wetland", ("a", "b", "c"), "peat, marsh, mud"),
    ("branch", "wetland", ("a", "b", "c"), "marsh, peat, mud"),
    ("sedge", "wetland", ("a", "b", "c"), "marsh, reedbed, mud"),
]

#: Triangles the decimation is asked for at Map. A copy comes out a little below what is
#: asked, and the build checks it against its budget. A plant a few pixels wide needs less.
MAP_AIM = {
    "palm": 68, "willow": 68, "alder": 68,
    "dryshrub": 44, "desertboulder": 44, "succulent": 40, "deadbush": 44, "stump": 44,
    "stones": 32, "dunegrass": 32, "cattail": 34, "tussock": 36, "lilypads": 32, "branch": 32, "sedge": 44,
}

STOPS = BIOMES.STOPS
cover_node, edge_node, scatter_node = BIOMES.cover_node, BIOMES.edge_node, BIOMES.scatter_node


def clay(cover):
    """The plain clay of a cover of either kit."""
    return CLAY[cover] if cover in CLAY else BIOMES.CLAY[cover]


def pieces():
    """Every piece: (node, row fields without triangles), in the first kit's row shape."""
    for cover, landform in COVERS:
        for variant in COVER_VARIANTS:
            yield cover_node(cover, variant), {"group": "cover", "kind": cover, "landform": landform,
                                               "variant": variant, "footprint": [1, 1]}
    for first, second, landform in PAIRS:
        for shape, (mask, slant) in SHAPES.items():
            for variant in SHAPE_VARIANTS.get(shape, ("a",)):
                yield edge_node(first, second, shape, variant), {
                    "group": "edge", "kind": f"{first}-{second}", "landform": landform, "variant": variant,
                    "footprint": [1, 1], "covers": [first, second], "shape": shape, "mask": mask, "slant": slant}
    for kind, landform, variants, stands in SCATTER:
        for variant in variants:
            yield scatter_node(kind, variant), {"group": "scatter", "kind": kind, "landform": landform,
                                                "variant": variant, "footprint": [1, 1], "stands_on": stands}

    # A pool substitutes for an interior sand swatch in the coast composition alone.
    # It has no ground class or edges of its own. Keep the old swatch sets intact.
    yield cover_node("tidepool", "a"), {"group": "cover", "kind": "tidepool", "landform": "coast",
                                       "variant": "a", "footprint": [1, 1]}
    for kind in ("seastack", "kelp", "reef", "marram", "shells"):
        yield scatter_node(kind, "a"), {"group": "scatter", "kind": kind, "landform": "coast",
                                       "variant": "a", "footprint": [1, 1], "stands_on": "sand"}

    # Fern Falls uses the first kit's terrain and the same budgets as the coast.
    for kind, stands in {
        "firspire": "forest, grass",
        "bracken": "forest, grass",
        "toadstools": "forest, grass",
        "crag": "grass",
        "ledge": "grass, bank",
        "scree": "grass, bank",
        "cascade": "water",
        "riffle": "water",
        "iris": "bank, grass",
    }.items():
        yield scatter_node(kind, "a"), {"group": "scatter", "kind": kind, "landform": "valley",
                                       "variant": "a", "footprint": [1, 1], "stands_on": stands}


def cover_rows():
    """The plain clay of every cover of this kit, for the catalogue."""
    return [{"cover": cover, "landform": landform, "pigment": "#" + CLAY[cover][0], "level": CLAY[cover][1],
             "glaze": CLAY[cover][2]} for cover, landform in COVERS]


def budget(row):
    """The name of a piece's line in `BUDGET`."""
    return BUDGET_OF.get(row["kind"], "scatter") if row["group"] == "scatter" else "ground"


def rows(triangles_of):
    """Catalogue rows; `triangles_of(node)` gives the exported triangles of a node or None."""
    out = []
    for node, row in pieces():
        stops = {stop: triangles_of(node + suffix) for stop, suffix in STOPS.items()}
        out.append({"node": node, **row, "budget": budget(row), "triangles": stops, "instancable": True,
                    "anchor": "tile corner" if row["group"] != "scatter" else "ground contact"})
    return out
