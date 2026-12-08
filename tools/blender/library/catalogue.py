"""What the library holds, in world terms. Shared by the sculpt (inside Blender) and the
build (host Python), so node names and catalogue rows cannot drift apart.

World ids are those of the frozen pack `starter-v1` (starter-content-v0.1 §5.4, §5.8)."""

PACK = "starter-v1"
FILE = "library.glb"
SCRIPT = "tools/blender/library/build.py"
LICENCE = "project original"
#: The hand anchor of each resident in residents.glb, as a pattern over its root name.
HAND_ANCHOR = "<asset>-apples-hand"

#: Deposit kinds: (kind, archetype it holds, material, instances of §5.8, terrain, regrows).
DEPOSITS = [
    ("clay_bank", "clay_lump", "clay", ["clay_bank_01"], "grass", False),
    ("grass_patch", "grass_tuft", "grass", ["grass_patch_01", "grass_patch_02"], "grass", True),
    ("stone_outcrop", "stone", "stone", ["stone_outcrop_01"], "grass", False),
    ("flint_scatter", "flint_nodule", "flint", ["flint_scatter_01", "flint_scatter_02"], "grass", False),
    ("deadwood", "branch", "wood", ["deadwood_01", "deadwood_02"], "woods", True),
    ("vine_tangle", "vine", "vine", ["vine_tangle_01", "vine_tangle_02"], "woods", False),
]
#: A deposit's look follows its store: full, some taken, none left.
DEPOSIT_STATES = {
    "full": "store.count == capacity",
    "partial": "0 < store.count < capacity",
    "empty": "store.count == 0",
}

#: Items: (specimen, archetype, material). Cord takes its material from its fibre (§5.5),
#: so it has one specimen per fibre; a flake is flint and an axe takes its head's material.
ITEMS = [
    ("stone", "stone", "stone"),
    ("flint_nodule", "flint_nodule", "flint"),
    ("sharp_flake", "sharp_flake", "flint"),
    ("branch", "branch", "wood"),
    ("vine", "vine", "vine"),
    ("grass_tuft", "grass_tuft", "grass"),
    ("cord_grass", "cord", "grass"),
    ("cord_vine", "cord", "vine"),
    ("clay_lump", "clay_lump", "clay"),
    ("unfired_pot", "unfired_pot", "clay"),
    ("clay_pot", "clay_pot", "fired_clay"),
    ("stone_axe", "stone_axe", "flint"),
    ("rotten_fruit", "rotten_fruit", "rotten_fruit"),
]
PILE_SLOTS = 3


def deposit_node(kind, state):
    return f"deposit_{kind}_{state}"


def item_node(specimen):
    return f"item_{specimen}"


def rows(triangles):
    """Catalogue rows. `triangles(node)` gives the exported count of a mesh node, or None
    when the library has no such copy (the renderer then draws the sculpt)."""
    def levels(node, times=1):
        close = triangles(node)
        return {name: (triangles(node + suffix) or close) * times
                for name, suffix in (("close", ""), ("mid", "_mid"), ("map", "_map"))}

    common = {"pack": PACK, "file": FILE, "script": SCRIPT, "licence": LICENCE}
    out = []
    for kind, holds, material, instances, terrain, regrows in DEPOSITS:
        for state, when in DEPOSIT_STATES.items():
            node = deposit_node(kind, state)
            out.append({"node": node, "archetype": "deposit", "kind": kind, "holds": holds,
                        "material": material, "instances": instances, "terrain": terrain,
                        "regrows": regrows, "state": state, "when": when,
                        "triangles": levels(node), **common})
    for specimen, archetype, material in ITEMS:
        node = item_node(specimen)
        world = {"archetype": archetype, "material": material}
        out.append({"node": node, **world, "state": "ground", "triangles": levels(node), **common})
        out.append({"node": node + "_pile", **world, "state": "pile", "mesh": node,
                    "slots": PILE_SLOTS, "triangles": levels(node, PILE_SLOTS), **common})
        out.append({"node": node + "_carry", **world, "state": "carried", "mesh": node,
                    "anchor": HAND_ANCHOR, "triangles": levels(node), **common})
    return out
