"""What the landform kit holds. Shared by the sculpt (inside Blender) and the build (host
Python), so node names and catalogue rows cannot drift apart.

Ground is drawn on the dual grid: a ground piece is one tile wide and centred on a corner
of the world's tiles, and its four corners take the covers of the four tiles that meet
there. A piece whose corners all share a cover is a swatch; a piece whose corners hold two
covers is an edge piece of that pair. Every piece is drawn at its tile corner without a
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
#: Edge shapes by the corners that hold the second cover, as a mask over the corners
#: NW = 1, NE = 2, SE = 4, SW = 8 (north is up a row). A piece turned clockwise by k
#: quarter turns moves each corner bit k places up, NW -> NE -> SE -> SW -> NW.
SHAPES = {"c1": 0b0010, "c2": 0b0110, "c2d": 0b1010, "c3": 0b1110}
#: Edge variants: a straight edge repeats most, so it has two.
SHAPE_VARIANTS = {"c1": ("a",), "c2": ("a", "b"), "c2d": ("a",), "c3": ("a",)}

#: Scatter kinds: (kind, landform, variants, what it stands on).
SCATTER = [
    ("broadleaf", "temperate", ("a", "b", "c", "small_a", "small_b"), "grass, meadow, forest"),
    ("conifer", "temperate", ("a", "b", "c", "small_a", "small_b"), "grass, forest"),
    ("boulder", "temperate", ("a", "b", "c"), "grass, earth, forest"),
    ("flowers", "temperate", ("a", "b", "c"), "meadow, grass"),
]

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
        for shape, mask in SHAPES.items():
            for variant in SHAPE_VARIANTS[shape]:
                yield edge_node(first, second, shape, variant), {
                    "group": "edge", "kind": f"{first}-{second}", "landform": landform, "variant": variant,
                    "footprint": [1, 1], "covers": [first, second], "shape": shape, "mask": mask}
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
