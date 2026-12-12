"""The scatter Watch draws on the island: the temperate scatter of the landform kit
(`../biomes/`), built again by the kit's own sculpts into a production file.

Shared by the sculpt (inside Blender) and the build (host Python). Node names are the
kit's, so a piece here is the kit's piece of the same name."""

FILE = "island.glb"
SCRIPT = "tools/blender/island/build.py"
LICENCE = "project original"

#: (kind, variants). Two broadleaf variants of the kit stay out: `broadleaf_b` and
#: `broadleaf_small_a` have a light yellow-green crown close to the fruit tree's, and Watch
#: must never show a decorative tree that could be taken for a fruit tree. `bush_c` is out
#: for the same reason. Fallen logs are out too: on the island they could be read as
#: deadwood, which is a resource (owner, 2026-12-10). The rest of the kit's temperate
#: scatter is here.
KINDS = [
    ("broadleaf", ("a", "c", "small_b")),
    ("conifer", ("a", "b", "c", "small_a", "small_b")),
    ("bush", ("a", "b")),
    ("tallgrass", ("a", "b", "c")),
    ("flowers", ("a", "b", "c")),
    ("boulder", ("a", "b", "c")),
    ("rocks", ("a", "b", "c")),
    ("reeds", ("a", "b", "c")),
]

#: Triangles a tree's Mid copy may keep on the island, below the kit's 800. Watch's woods
#: fill the Mid frame with about two hundred trees, and its Mid stop must stay within the
#: island budget of 400,000 triangles (owner, 2026-12-10); the old Watch trees kept 476 to
#: 654. The Close and Map copies are the kit's.
MID_CAP = {"broadleaf": 500, "conifer": 500}

# The study keeps a separate ceiling per stop. Foliage is repeated hundreds of
# times. Spend most of the extra geometry on the silhouettes above the understory.
HI = {
    "broadleaf": dict(close=3900, mid=1500, map=390),
    "conifer": dict(close=3800, mid=1450, map=360),
    "bush": dict(close=2200, mid=850, map=210),
    "boulder": dict(close=2800, mid=1100, map=230),
    "rocks": dict(close=1800, mid=680, map=130),
    "flowers": dict(close=2200, mid=1450, map=120),
    "tallgrass": dict(close=1550, mid=650, map=90),
    "reeds": dict(close=1550, mid=900, map=90),
}

STOPS = {"close": "", "mid": "_mid", "map": "_map"}


def pieces():
    """Every piece: (node, kind)."""
    for kind, variants in KINDS:
        for variant in variants:
            yield f"{kind}_{variant}", kind
