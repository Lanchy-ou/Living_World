"""Pose the residents for the starter verbs and export them as one GLB.

Each posed figure is the standing sculpt of tools/blender/residents with its points moved
by the skeleton in rig.py, then finished as the standing figure is (the same clay, the same
contact shading, baked in the pose).

A head does not bend, and it is most of a figure's triangles. So each figure has one head
mesh (and one face decal, and Ryan one mass of curls), cut from its standing figure; every
pose of that figure shows the same meshes, moved to where the pose puts the head."""

import importlib.util
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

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
    # The axe stands up from the raised hand, leaning away from the head, its edge to the
    # front. It is larger than the other held things, so its head shows over the figure's
    # own head from the far side too.
    ("strike", "stone_axe"): ((-0.17, 0.0, 0.02), (0.0, 0.0, 0.0), (7, 117, -2), 0.85),
    ("combine", "cord_grass"): ((0.0, 0.0, 0.02), (0.0, 0.0, 0.0), (70, 0, 0), 0.62),
    ("combine", "stone_axe"): ((0.0, 0.0, 0.02), (0.0, 0.0, 0.0), (0, -50, 0), 0.62),
    ("build", "branch"): ((0.0, 0.0, 0.024), (0.0, 0.0, 0.0), (0, -90, 0), 1.0),
    ("build", "cord_grass"): ((0.0, 0.0, 0.016), (0.0, 0.0, -0.05), (0, 0, 10), 0.55),
    ("light", "branch"): ((-0.17, 0.0, 0.024), (0.0, 0.01, -0.01), (0, 90, 0), 0.62),
}

#: A held thing that stands on the ground: where its foot and its top are along its own
#: length, and how far its top stands over the hands. Its size and its grip follow from the
#: height of the hands, so its foot is on the ground under every figure.
STANDS = {("build", "branch"): (-0.26, 0.26, 0.07)}


def empty(name, parent, location, rotation=None, scale=1.0):
    ob = residents.empty(name, parent, location)
    if rotation is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rotation
    ob.scale = (scale, scale, scale)
    return ob


def cut(ob, parts, head):
    """Keep the head of a finished figure, or everything but its head. The contact shading
    was baked on the whole figure, so each piece keeps the shade the other cast on it."""
    mesh = bmesh.new()
    mesh.from_mesh(ob.data)
    bmesh.ops.delete(mesh, geom=[v for v, part in zip(mesh.verts, parts) if (part == "head") != head],
                     context="VERTS")
    mesh.to_mesh(ob.data)
    mesh.free()
    return ob


def worn(ob, name, root, matrix):
    """Another pose shows the same mesh, placed by its own transform."""
    copy = ob.copy()
    bpy.context.collection.objects.link(copy)
    copy.name = name
    copy.parent = root
    copy.matrix_local = matrix
    return copy


def build(output, only):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    clay = residents.material()
    shirt_clay = clay.copy()
    flask = residents.flask_sculpt().finish("canteen", clay, None)
    people = residents.people()
    for name in only:
        p = people[name]
        standing = residents.figure(name, p)
        # What every pose of this figure shares: its head, its face and Ryan's curls, the
        # curls pressed into one mass as on the standing figure.
        shared = {"head-clay": cut(standing["clay"].finish(f"{name}-head-clay", clay, None),
                                   standing["clay"].parts, True)}
        if name != "neutral":
            shared["face"] = residents.face_decal(standing["clay"], name, standing["sections"], None)
        if standing["curls"]:
            shared["curls"] = residents.fuse_curls(standing["curls"], None, clay)
            shared["curls"].data.name = f"{name}-curls"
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
                    worn(flask, f"{node}-canteen", empty(f"{node}-{anchor}", root, palms[LEFT]), Matrix())
                elif anchor == "tool-hand":
                    anchors[anchor] = empty(f"{node}-{anchor}", root, palms[RIGHT], rig.rotation(("hand", RIGHT)))
                elif len(spec["anchors"]) == 1:
                    # One thing held in both hands: the anchor is between them. It turns with
                    # the chest, or stays upright where the thing stands on the ground.
                    anchors[anchor] = empty(f"{node}-{anchor}", root, (palms[RIGHT] + palms[LEFT]) / 2,
                                            None if verb == "build" else rig.rotation("chest"))
                else:
                    anchors[anchor] = empty(f"{node}-{anchor}", root, palms[LEFT], rig.rotation(("hand", LEFT)))
            for anchor, specimen, _ in spec["holds"]:
                grip, offset, rotation, scale = HOLDS[verb, specimen]
                if (verb, specimen) in STANDS:
                    foot, top, over = STANDS[verb, specimen]
                    height = anchors[anchor].location.z
                    scale = (height + over) / (top - foot)
                    grip = (foot + height / scale, *grip[1:])
                spin = Euler(tuple(math.radians(v) for v in rotation)).to_matrix()
                ob = empty(catalogue.hold(name, verb, specimen), anchors[anchor],
                           Vector(offset) - spin @ (Vector(grip) * scale), scale=scale)
                ob.rotation_euler = tuple(math.radians(v) for v in rotation)
            residents.empty(f"{node}-head", root, rig.place(made["anchors"]["head"], "head"))
            for part, ob in shared.items():
                worn(ob, f"{node}-{part}", root, rig.matrix("head"))
            cut(made["clay"].finish(f"{node}-clay", clay, root), made["clay"].parts, False)
        for ob in shared.values():
            bpy.data.objects.remove(ob)
    bpy.data.objects.remove(flask)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", export_yup=True, export_animations=False,
                              export_attributes=residents.HI)


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:]
    build(Path(arguments[0]), arguments[1:])
