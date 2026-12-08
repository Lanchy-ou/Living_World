"""What the pose file holds. Shared by the sculpt (inside Blender) and the build (host
Python), so node names and catalogue rows cannot drift apart.

A posed figure is a resident of residents.glb in the stance of one starter verb
(starter-content-v0.1 §2.2). Verbs are the trigger words of the verb rules (§5.5)."""

FILE = "poses.glb"
SCRIPT = "tools/blender/poses/build.py"
LICENCE = "project original"
LIBRARY = "library.glb"
FIGURES = ("ella", "mia", "ryan", "leo", "hana", "neutral")

#: Each stance: the rules it shows, the anchors its figure carries besides `head`, and the
#: library items the gallery puts in its hands as (anchor, item specimen, the rule that
#: holds it so). A stance is named after its first verb. `strike` also shows `cut`: the
#: raised hand holds the axe in place of the hammer stone, and the other hand holds nothing.
#: `tool-hand` is the figure's right hand and `work-hand` its left hand, or the middle of
#: both hands where the verb holds one thing in both; they turn with the hand.
#: `canteen-hand` stays upright, as on the standing figure, and carries the flask.
#: The `work-hand` of `build` stays upright too: the post it holds stands on the ground.
VERBS = {
    "gather": {"rules": ["gather_deposit"], "anchors": ["canteen-hand"], "holds": []},
    "strike": {"rules": ["knap_flake", "cut_wood_with_axe"], "anchors": ["tool-hand", "work-hand"],
               "holds": [("tool-hand", "stone", "knap_flake"), ("work-hand", "flint_nodule", "knap_flake"),
                         ("tool-hand", "stone_axe", "cut_wood_with_axe")]},
    "combine": {"rules": ["twist_cord", "make_stone_axe", "bind_snaps", "shape_pot"], "anchors": ["work-hand"],
                "holds": [("work-hand", "cord_grass", "twist_cord"), ("work-hand", "stone_axe", "make_stone_axe")]},
    "build": {"rules": ["mark_shelter_site"], "anchors": ["work-hand"],
              "holds": [("work-hand", "branch", "mark_shelter_site"), ("work-hand", "cord_grass", "mark_shelter_site")]},
    "light": {"rules": ["light_fire", "feed_fire"], "anchors": ["tool-hand"],
              "holds": [("tool-hand", "branch", "light_fire")]},
}


def root(figure, verb):
    return f"{figure}-{verb}"


def hold(figure, verb, specimen):
    return f"{figure}-{verb}-hold-{specimen}"


def rows(triangles, only=FIGURES):
    """Catalogue rows. `triangles(root)` gives the exported triangles under a root node."""
    out = []
    for figure in only:
        for verb, spec in VERBS.items():
            node = root(figure, verb)
            out.append({"node": node, "figure": figure, "verb": verb, "rules": spec["rules"],
                        "anchors": [f"{node}-{anchor}" for anchor in ["head", *spec["anchors"]]],
                        "holds": [{"node": hold(figure, verb, specimen), "anchor": f"{node}-{anchor}", "rule": rule,
                                   "file": LIBRARY, "mesh": "item_" + specimen} for anchor, specimen, rule in spec["holds"]],
                        "triangles": triangles(node), "file": FILE, "script": SCRIPT, "licence": LICENCE})
    return out
