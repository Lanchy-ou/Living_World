"""Small part library. Coordinates are tiles, Z up, street down the Y axis."""

import math
import random
from contextlib import contextmanager
from functools import lru_cache

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

PI = math.pi
TAU = math.tau
# Roughness, metallic fraction, physical depth of the fine tooth.
FINISH = {
    "slip": (0.69, 0, 0.0014),
    "stone": (0.89, 0, 0.0021),
    "pine": (0.78, 0, 0.0012),
    "paint": (0.57, 0, 0.0007),
    "brass": (0.38, 0.58, 0.0002),
    "glass": (0.29, 0, 0.0003),
}


def linear(hex_colour, gain=1):
    def decode(v):
        return v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    return tuple(min(1, gain * decode(v / 255)) for v in bytes.fromhex(hex_colour)) + (1,)


@lru_cache(None)
def finish(name, weathered):
    roughness, metal, depth = FINISH[name]
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = roughness

    def node(kind, x, y):
        new = tree.nodes.new("ShaderNode" + kind)
        new.location = (x, y)
        return new

    link = tree.links.new
    colour = node("ObjectInfo", -720, 480).outputs["Color"]
    if weathered and name != "glass":
        # Real-world texture scale. Linked tiles pick up different portions of the dust.
        point = node("NewGeometry", -1550, 70).outputs["Position"]
        if name == "pine":
            point = node("TexCoord", -1550, 40).outputs["Object"]
            grain = node("VectorMath", -1320, 100)
            grain.operation = "MULTIPLY"
            grain.inputs[1].default_value = (2.7, 2.7, 0.42)
            link(point, grain.inputs[0])
            point = grain.outputs[0]

        def fleck(scale, y):
            noise = node("TexNoise", -1090, y)
            noise.inputs["Scale"].default_value = scale
            noise.inputs["Detail"].default_value = 2.5
            noise.inputs["Roughness"].default_value = 0.68
            link(point, noise.inputs["Vector"])
            return noise.outputs["Fac"]

        def wash(base, signal, strength, y):
            blend = node("MixRGB", -455, y)
            blend.blend_type = "OVERLAY"
            blend.inputs[0].default_value = strength
            link(base, blend.inputs[1])
            link(signal, blend.inputs[2])
            return blend.outputs[0]

        broad = fleck(12, 290)
        fine = fleck(172, -60)
        wash_strength = {"slip": 0.59, "stone": 0.54, "paint": 0.30, "brass": 0.23, "pine": 0.65}
        colour = wash(colour, broad, wash_strength[name], 390)
        colour = wash(colour, fine, 0.42, 90)
        bump = node("Bump", -221, -187)
        bump.inputs["Distance"].default_value = depth
        bump.inputs["Strength"].default_value = 0.46
        link(fine, bump.inputs["Height"])
        link(bump.outputs[0], bsdf.inputs["Normal"])
    link(colour, bsdf.inputs["Base Color"])
    if name == "glass":
        link(colour, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.43
    return material


def solid(outline, lo, hi, axis=2):
    """Extrude XY, XZ or YZ outlines on Z, Y or X. Winding is set at the bench."""
    n = len(outline)
    verts = []
    for height in (lo, hi):
        for pair in outline:
            p = list(pair)
            p.insert(axis, height)
            verts.append(p)
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    return verts, faces


def loft(rings, hollow=False):
    n = len(rings[0])
    faces = []
    for row in range(len(rings) - 1):
        k = row * n
        for i in range(n):
            a, b = k + i, k + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    if hollow:
        for i in range(n):
            j = (i + 1) % n
            faces.append((k + n + i, k + n + j, j, i))
    else:
        faces.extend((tuple(reversed(range(n))), tuple(range(k + n, k + 2 * n))))
    return [point for ring in rings for point in ring], faces


def lathe(profile, steps=20, hollow=False):
    return loft(
        [
            [(r * math.cos(i * TAU / steps), r * math.sin(i * TAU / steps), z) for i in range(steps)]
            for r, z in profile
        ],
        hollow,
    )


def stock(name, verts, faces, bevel, segments, rounded, profile):
    """Cut a master once, rolling edges and weighting normals toward broad faces."""
    bm = bmesh.new()
    points = [bm.verts.new(v) for v in verts]
    for face in faces:
        bm.faces.new([points[i] for i in face])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel:
        edges = [e for e in bm.edges if e.calc_face_angle() > 0.55]
        bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel,
            segments=segments,
            profile=profile,
            clamp_overlap=True,
            affect="EDGES",
        )
    bm.normal_update()
    for face in bm.faces:
        face.smooth = bool(bevel or rounded)
    normals = []
    if bevel or rounded:
        for v in bm.verts:
            normal = Vector()
            for face in v.link_faces:
                normal += face.normal * face.calc_area() ** (0.34 if rounded else 0.85)
            normals.append(normal.normalized())
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if normals:
        mesh.normals_split_custom_set_from_vertices(normals)
    return mesh


class Bench:
    def __init__(self, stop, seed, stage):
        self.stop = stop
        self.close = stop == "close"
        self.far = stop == "map"
        self.stage = stage
        self.rng = random.Random(seed)
        self.frame = Matrix.Identity(4)
        self.library = {}
        self.house = bpy.data.collections.new("Tidekeeper")
        bpy.context.scene.collection.children.link(self.house)

    @contextmanager
    def at(self, xyz, rot=(0, 0, 0)):
        parent = self.frame
        self.frame = parent @ Matrix.Translation(xyz) @ Euler(rot).to_matrix().to_4x4()
        yield
        self.frame = parent

    def part(
        self,
        name,
        xyz,
        shape,
        colour,
        material="pine",
        bevel=0,
        rot=(0, 0, 0),
        gain=1,
        rounded=False,
        segments=2,
    ):
        verts, faces = shape
        if not self.close:
            bevel = 0
        key = (tuple(map(tuple, verts)), tuple(faces), bevel, segments, rounded, material)
        if key not in self.library:
            mesh = stock(name, verts, faces, bevel, segments, rounded, 0.5 if self.stage >= 4 else 0)
            mesh.materials.append(finish(material, self.stage >= 5))
            self.library[key] = mesh
        obj = bpy.data.objects.new(name, self.library[key])
        self.house.objects.link(obj)
        obj.matrix_world = self.frame @ Matrix.Translation(xyz) @ Euler(rot).to_matrix().to_4x4()
        obj.color = linear(colour, gain)
        return obj

    def box(self, name, xyz, size, colour, material="pine", bevel=0.008, **kw):
        w, d, h = (x / 2 for x in size)
        shape = solid([(-w, -d), (w, -d), (w, d), (-w, d)], -h, h)
        return self.part(name, xyz, shape, colour, material, bevel, **kw)

    def bar(self, name, start, end, width, depth, colour, material="pine", bevel=0.007):
        delta = Vector(end) - Vector(start)
        angle = math.atan2(delta.x, delta.z)
        return self.box(
            name,
            Vector(start) + delta / 2,
            (width, depth, delta.length),
            colour,
            material,
            bevel,
            rot=(0, angle, 0),
        )

    def disk(self, name, xyz, r, h, colour, material="brass", bevel=0.002, rot=(PI / 2, 0, 0), n=16):
        if not self.close and self.stage >= 6:
            n = min(n, 12 if r >= 0.10 else 8)
        return self.part(name, xyz, lathe([(r, -h / 2), (r, h / 2)], n), colour, material, bevel, rot)
