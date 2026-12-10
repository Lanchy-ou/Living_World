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

STOPS = {"close": "", "mid": "_mid", "map": "_map"}


def pieces():
    """Every piece: (node, kind)."""
    for kind, variants in KINDS:
        for variant in variants:
            yield f"{kind}_{variant}", kind
