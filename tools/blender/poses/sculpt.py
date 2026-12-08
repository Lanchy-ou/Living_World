"""Pose the residents for the starter verbs and export them as one GLB.

Each posed figure is the standing sculpt of tools/blender/residents with its points moved
by the skeleton in rig.py, then finished as the standing figure is (the same clay, the same
contact shading, baked in the pose)."""

import importlib.util
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalogue  # noqa: E402
from rig import LEFT, POSES, RIGHT, Rig  # noqa: E402

# The residents family's sculpt, under a name of its own: this file is a `sculpt.py` too.
_spec = importlib.util.spec_from_file_location("residents_sculpt", HERE.parent / "residents/sculpt.py")
residents = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(residents)

#: How each held item sits in its anchor's frame: the point of the item (in its own frame,
#: lying on the ground) that goes to the anchor, moved by an offset in the anchor's frame,
#: its rotation (degrees, XYZ) and its scale. The anchor of a hand is a little in front of
#: the palm, as the standing figure's hand anchors are.
HOLDS = {
    ("strike", "stone"): ((0.0, 0.0, 0.052), (0.0, 0.03, -0.045), (0, 0, 0), 0.6),
    ("strike", "flint_nodule"): ((0.0, 0.0, 0.045), (0.0, 0.0, -0.03), (0, 0, 0), 0.6),
    ("combine", "cord_grass"): ((0.0, 0.0, 0.02), (0.0, 0.0, 0.0), (70, 0, 0), 0.62),
    ("combine", "stone_axe"): ((0.0, 0.0, 0.02), (0.0, 0.0, 0.0), (0, -50, 0), 0.62),
    ("build", "branch"): ((0.1, 0.0, 0.024), (0.0, 0.0, 0.0), (0, -90, 0), 0.9),
    ("light", "branch"): ((-0.17, 0.0, 0.024), (0.0, 0.01, -0.01), (0, 90, 0), 0.62),
}


def empty(name, parent, location, rotation=None, scale=1.0):
    ob = residents.empty(name, parent, location)
    if rotation is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rotation
    ob.scale = (scale, scale, scale)
    return ob


def build(output, only):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    clay = residents.material()
    shirt_clay = clay.copy()
    flask = residents.flask_sculpt().finish("canteen", clay, None)
    people = residents.people()
    for name in only:
        p = people[name]
        standing = residents.figure(name, p)
        paint = None if name == "neutral" else residents.face_paint(name)
        curls = None
        if standing["curls"]:
            # The curls are pressed into one mass once, as on the standing figure, and
            # every pose carries that mesh on its head.
            curls = residents.fuse_curls(standing["curls"], None, clay)
            curls.name = curls.data.name = f"{name}-curls"
        for verb, spec in catalogue.VERBS.items():
            rig = Rig(name, standing["clay"], POSES[verb])
            made = residents.figure(name, p, rig.refiner())
            pieces = [piece for piece in (made["clay"], made["shirt"]) if piece]
            for piece in pieces:
                piece.points = [rig.place(point, part) for point, part in zip(piece.points, piece.parts)]
            shift = rig.ground([piece.points for piece in pieces])
            for piece in pieces:
                piece.points = [point + shift for point in piece.points]

            node = catalogue.root(name, verb)
            root = residents.empty(node)
            if made["shirt"]:
                made["shirt"].finish(f"{node}-shirt", shirt_clay, root)
            palms = {sign: rig.place(made["anchors"]["apples-hand" if sign == RIGHT else "canteen-hand"], ("arm", sign))
                     for sign in (RIGHT, LEFT)}
            anchors = {}
            for anchor in spec["anchors"]:
                if anchor == "canteen-hand":
                    holder = empty(f"{node}-{anchor}", root, palms[LEFT])
                    ob = flask.copy()
                    bpy.context.collection.objects.link(ob)
                    ob.name = f"{node}-canteen"
                    ob.parent = holder
                elif anchor == "tool-hand":
                    anchors[anchor] = empty(f"{node}-{anchor}", root, palms[RIGHT], rig.rotation(("hand", RIGHT)))
                elif len(spec["anchors"]) == 1:
                    # One thing held in both hands: the anchor is between them and turns with the chest.
                    anchors[anchor] = empty(f"{node}-{anchor}", root, (palms[RIGHT] + palms[LEFT]) / 2, rig.rotation("chest"))
                else:
                    anchors[anchor] = empty(f"{node}-{anchor}", root, palms[LEFT], rig.rotation(("hand", LEFT)))
            for anchor, specimen in spec["holds"]:
                grip, offset, rotation, scale = HOLDS[verb, specimen]
                spin = Euler(tuple(math.radians(v) for v in rotation)).to_matrix()
                ob = empty(catalogue.hold(name, verb, specimen), anchors[anchor],
                           Vector(offset) - spin @ (Vector(grip) * scale), scale=scale)
                ob.rotation_euler = tuple(math.radians(v) for v in rotation)
            residents.empty(f"{node}-head", root, rig.place(made["anchors"]["head"], "head"))
            if curls:
                ob = curls.copy()
                bpy.context.collection.objects.link(ob)
                ob.name = f"{node}-curls"
                ob.parent = root
                ob.matrix_local = rig.matrix("head")
            made["clay"].finish(f"{node}-clay", clay, root)
            if paint:
                residents.face_decal(made["clay"], name, made["sections"], root, node, paint,
                                     lambda at: rig.place(at, "head"))
        if curls:
            bpy.data.objects.remove(curls)
    bpy.data.objects.remove(flask)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", export_yup=True, export_animations=False)


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:]
    build(Path(arguments[0]), arguments[1:])
