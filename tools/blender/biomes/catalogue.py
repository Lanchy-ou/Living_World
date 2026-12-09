"""What the landform kit holds. Shared by the sculpt (inside Blender) and the build (host
Python), so node names and catalogue rows cannot drift apart.

Ground is drawn on the dual grid: a ground piece is one tile wide and centred on a corner
of the world's tiles, and its four corners take the covers of the four tiles that meet
there. A piece whose corners all share a cover is a swatch; a piece whose corners hold two
covers is an edge piece of that pair, in the shape its corners and its neighbours ask for. Every piece is drawn at its tile corner without a
turn (swatch) or with whole quarter turns (edge), and identical pieces share one mesh and
one material, so a viewer draws each node as instances."""

FILE = "biomes.glb"
SCRIPT = "tools/blender/biomes/build.py"
LICENCE = "project original"

#: Budgets of asset-expansion-plan-v0.1 §3 (triangles per piece and stop).
BUDGET = {
    "scatter": {"close": 3000, "mid": 800, "map": 150},
    "ground": {"close": 400, "mid": 120, "map": 24},
}

#: Ground covers: (cover, landform). Their look is in `ground.COVERS`.
COVERS = [
    ("grass", "temperate"), ("meadow", "temperate"), ("forest", "temperate"), ("earth", "temperate"),
    ("water", "temperate"), ("bank", "temperate"), ("shallows", "temperate"), ("sand", "temperate"),
    ("snow", "snow"), ("packed", "snow"), ("ice", "snow"), ("frozen", "snow"),
]
#: Swatch variants of every cover.
COVER_VARIANTS = ("a", "b", "c")

#: Cover pairs with edge pieces: (first, second, landform). Either order may meet in a map.
PAIRS = [
    ("grass", "meadow", "temperate"), ("grass", "forest", "temperate"), ("grass", "earth", "temperate"),
    ("grass", "bank", "temperate"), ("bank", "water", "temperate"), ("grass", "sand", "temperate"),
    ("sand", "shallows", "temperate"),
    ("snow", "packed", "snow"), ("snow", "ice", "snow"), ("snow", "frozen", "snow"),
    ("grass", "snow", "snow"), ("snow", "water", "snow"),
]
#: Edge shapes: (mask, slant). The mask names the corners that hold the second cover, over
#: the corners NW = 1, NE = 2, SE = 4, SW = 8 (north is up a row). The slant names the
#: borders the seam crosses at 45 degrees, over the borders N = 1, E = 2, S = 4, W = 8
#: (border k runs clockwise from corner k to the next); elsewhere the seam crosses a border
#: squarely. A piece turned clockwise by k quarter turns moves each corner bit and each
#: border bit k places up, NW -> NE -> SE -> SW -> NW.
#:
#: A seam cuts one odd corner off (c1: one corner of the second cover; c3: one of the
#: first), runs straight across (c2) or cuts two opposite corners off (c2d). The plain c1
#: and c3 cut a quarter circle, which rounds the corner of a patch. Where the next piece
#: along the seam cuts off the corner at the other end of the shared border, the seam is on
#: a diagonal run: the `s` shapes cut the corner straight, so a staircase of tiles is drawn
#: as one straight diagonal, and the `p` and `q` shapes (slant on the border before or
#: after the odd corner, clockwise) bend from a square crossing into the diagonal.
SHAPES = {
    "c1": (0b0010, 0b0000), "c1p": (0b0010, 0b0001), "c1q": (0b0010, 0b0010), "c1s": (0b0010, 0b0011),
    "c2": (0b0110, 0b0000), "c2d": (0b1010, 0b0000),
    "c3": (0b1110, 0b0000), "c3p": (0b1110, 0b1000), "c3q": (0b1110, 0b0001), "c3s": (0b1110, 0b1001),
}
#: Edge variants: the pieces of a long straight run repeat most, so they have two.
SHAPE_VARIANTS = {"c2": ("a", "b"), "c1s": ("a", "b"), "c3s": ("a", "b")}

#: Scatter kinds: (kind, landform, variants, what it stands on).
SCATTER = [
    ("broadleaf", "temperate", ("a", "b", "c", "small_a", "small_b"), "grass, meadow, forest"),
    ("conifer", "temperate", ("a", "b", "c", "small_a", "small_b"), "grass, forest"),
    ("bush", "temperate", ("a", "b", "c"), "grass, meadow, forest"),
    ("tallgrass", "temperate", ("a", "b", "c"), "grass, meadow"),
    ("flowers", "temperate", ("a", "b", "c"), "meadow, grass"),
    ("log", "temperate", ("a", "b", "c"), "forest, grass, earth"),
    ("boulder", "temperate", ("a", "b", "c"), "grass, earth, forest"),
    ("rocks", "temperate", ("a", "b", "c"), "earth, grass, bank, sand"),
    ("reeds", "temperate", ("a", "b", "c"), "bank"),
    ("snowconifer", "snow", ("a", "b", "c", "small_a"), "snow"),
    ("wintertree", "snow", ("a", "b", "c"), "snow, frozen"),
    ("snowboulder", "snow", ("a", "b", "c"), "snow, frozen"),
    ("icerocks", "snow", ("a", "b", "c"), "ice, snow"),
    ("drygrass", "snow", ("a", "b", "c"), "frozen, snow, grass"),
]

#: Triangles the Map copy of a scatter kind aims at, under its budget of 150. The stress
#: field (kit page, `view=stress`) showed that scatter, not ground, fills the Map stop: a
#: tree keeps its outline with these, and a plant a few pixels wide needs no more.
MAP_AIM = {
    "broadleaf": 84, "conifer": 84, "snowconifer": 84, "wintertree": 84,
    "bush": 48, "boulder": 48, "snowboulder": 48, "log": 40,
    "tallgrass": 32, "flowers": 32, "rocks": 32, "reeds": 32, "icerocks": 32, "drygrass": 32,
}

STOPS = {"close": "", "mid": "_mid", "map": "_map"}


def cover_node(cover, variant):
    return f"cover_{cover}_{variant}"


def edge_node(first, second, shape, variant):
    return f"edge_{first}_{second}_{shape}_{variant}"


def scatter_node(kind, variant):
    return f"{kind}_{variant}"


def pieces():
    """Every piece: (node, row fields without triangles)."""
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


def rows(triangles_of):
    """Catalogue rows; `triangles_of(node)` gives the exported triangles of a node or None."""
    out = []
    for node, row in pieces():
        stops = {stop: triangles_of(node + suffix) for stop, suffix in STOPS.items()}
        out.append({"node": node, **row, "triangles": stops, "instancable": True,
                    "anchor": "tile corner" if row["group"] != "scatter" else "ground contact"})
    return out
