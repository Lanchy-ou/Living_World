"""Sculpt the clay slice, bake local occlusion and export the specimens as one GLB."""

import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
TAU = math.tau
HEAD_Z = 0.805
HEAD_TILT = Euler((math.radians(-14), 0, 0)).to_matrix()
HEAD = Vector((0, -0.004, HEAD_Z))


def linear(hex_color):
    rgb = [int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(
        v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb
    )


class Sculpture:
    """Disconnected pellets share a single drawable with per-vertex pigments."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.colors = []

    def rings(self, rows, pigment, closed=True):
        offset = len(self.points)
        n = len(rows[0])
        for j, row in enumerate(rows):
            self.points.extend(row)
            color = pigment if isinstance(pigment, str) else pigment[j]
            self.colors.extend([linear(color)] * n)
            if j:
                for k in range(n):
                    a = offset + (j - 1) * n
                    l = (k + 1) % n
                    self.faces.append((a + k, a + l, a + n + l, a + n + k))
        if closed:
            self.faces.append(tuple(reversed(range(offset, offset + n))))
            last = offset + (len(rows) - 1) * n
            self.faces.append(tuple(range(last, last + n)))

    def pellet(
        self,
        center,
        radii,
        pigment,
        *,
        rot=(0, 0, 0),
        segments=12,
        bands=7,
        lobes=0,
        pinch=0,
        taper=0,
    ):
        spin = Euler(tuple(math.radians(v) for v in rot)).to_matrix()
        rows = []
        for j in range(bands + 1):
            lat = -1.52 + 3.04 * j / bands
            row = []
            for k in range(segments):
                a = TAU * k / segments
                f = math.cos(lat) * (1 - taper * math.sin(lat))
                f *= (
                    1
                    + pinch
                    * math.cos(lobes * a + 0.7 * math.sin(lat))
                    * math.cos(lat) ** 2
                )
                p = Vector(
                    (
                        radii[0] * f * math.cos(a),
                        radii[1] * f * math.sin(a),
                        radii[2] * math.sin(lat),
                    )
                )
                row.append(Vector(center) + spin @ p)
            rows.append(row)
        self.rings(rows, pigment)

    def finish(self, name, mat, subdiv=0):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.update()
        attr = mesh.color_attributes.new(
            name="Pigment", type="FLOAT_COLOR", domain="POINT"
        )
        for item, color in zip(attr.data, self.colors):
            item.color = (*color, 1)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        if subdiv:
            mod = ob.modifiers.new("Soften hand-formed seams", "SUBSURF")
            mod.levels = subdiv
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
        for poly in ob.data.polygons:
            poly.use_smooth = True
        bake_occlusion(ob.data)
        return ob


def bake_occlusion(mesh):
    """Short hemisphere rays darken the actual seams between overlapping pellets."""
    points = [v.co for v in mesh.vertices]
    bvh = BVHTree.FromPolygons(points, [p.vertices[:] for p in mesh.polygons])
    colors = mesh.color_attributes["Pigment"].data
    reach = max(max(p.z for p in points) - min(p.z for p in points), 0.15) * 0.24
    for v, item in zip(mesh.vertices, colors):
        n = v.normal
        x = n.orthogonal().normalized()
        y = n.cross(x)
        occlusion = 0
        for i in range(10):
            z = (i + 0.5) / 10
            a = i * 2.399963
            ray = n * z + (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - z * z)
            hit = bvh.ray_cast(v.co + n * 0.001, ray, reach)[3]
            if hit is not None:
                occlusion += (1 - hit / reach) / 10
        r, g, b, _ = item.color
        item.color = (
            r * (1 - 0.45 * occlusion),
            g * (1 - 0.53 * occlusion),
            b * (1 - 0.58 * occlusion),
            1,
        )


def clay_material():
    mat = bpy.data.materials.new("Matte clay")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.89
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Pigment"
    mat.node_tree.links.new(color.outputs["Color"], shader.inputs["Base Color"])
    return mat


def apple(name, mat):
    b = Sculpture()
    b.pellet((0, 0, 0.065), (0.083, 0.08, 0.072), "CB5141", lobes=5, pinch=0.045)
    b.pellet(
        (0.008, 0, 0.141), (0.009, 0.009, 0.026), "71513D", rot=(0, 14, 0), segments=8
    )
    b.pellet((0.034, 0, 0.145), (0.037, 0.016, 0.009), "627C4E", rot=(0, -18, 0))
    return b.finish(name, mat)


def tree(name, mat, seed, kind):
    rng = random.Random(seed)
    b = Sculpture()
    profile = [
        (-0.045, 0.134),
        (0.012, 0.135),
        (0.12, 0.111),
        (0.36, 0.098),
        (0.57, 0.087),
        (0.77, 0.061),
    ]
    b.rings(
        [
            [
                (
                    r * math.cos(TAU * k / 12) + 0.043 * z * z,
                    r * math.sin(TAU * k / 12),
                    z,
                )
                for k in range(12)
            ]
            for z, r in profile
        ],
        "946A52",
    )
    for sign in (-1, 1):
        b.pellet(
            (sign * 0.115, 0, 0.58),
            (0.068, 0.066, 0.235),
            "956347",
            rot=(0, sign * 34, 0),
        )
    # Broad orchard crowns, columnar junipers and low, two-lobed woodland trees.
    shapes = {
        "orchard": [
            (-0.28, 0.02, 0.92, 0.39, 0.38, 0.37),
            (0.27, 0.03, 1.03, 0.42, 0.4, 0.46),
            (-0.1, 0.07, 1.24, 0.41, 0.42, 0.38),
            (0.02, -0.21, 1.0, 0.4, 0.31, 0.38),
        ],
        "juniper": [
            (0, 0, 0.96, 0.405, 0.37, 0.68),
            (0.025, 0.02, 1.49, 0.31, 0.29, 0.5),
        ],
        "pear": [
            (-0.14, 0.02, 1.04, 0.34, 0.36, 0.56),
            (0.20, 0.02, 0.92, 0.31, 0.32, 0.42),
        ],
        "round": [(0, 0, 1.04, 0.54, 0.48, 0.54)],
    }
    pigments = {
        "orchard": ("8D9C48", "73863E"),
        "juniper": ("35574E", "436451"),
        "pear": ("4D6452", "576E54"),
        "round": ("446753", "446753"),
    }
    for i, (x, y, z, w, d, h) in enumerate(shapes[kind]):
        b.pellet(
            (x, y, z),
            (w, d, h),
            pigments[kind][i % 2],
            rot=(0, rng.uniform(-13, 13), 0),
            segments=18,
            bands=8,
            lobes=5,
            pinch=0.093,
            taper=0.1,
        )
    # Pinched almond leaves are pressed into the outer clay on opposing sides.
    # Use the actual surface so the leaves sit flush with different crown profiles.
    canopy = BVHTree.FromPolygons(b.points, b.faces)
    for i in range(5 if kind == "orchard" else 3):
        a = -1.15 + i * 2.31
        z = shapes[kind][0][2] + (0.11 if i % 2 else 0.20)
        direction = Vector((math.cos(a), math.sin(a), 0.32)).normalized()
        hit, _, _, _ = canopy.ray_cast(Vector((0, 0, z)) + direction * 2, -direction)
        if hit is not None:
            b.pellet(
                hit + direction * 0.006,
                (0.100, 0.035, 0.053),
                {
                    "orchard": "ABC077",
                    "juniper": "537869",
                    "pear": "657E60",
                    "round": "68836A",
                }[kind],
                rot=(0, -28 if i % 2 else 26, math.degrees(a) + 90),
                segments=10,
                taper=0.20,
            )
    tree_ob = b.finish(name, mat, 1)
    if kind == "orchard":
        for i in range(8):
            a = math.radians(-132 + i * 19)
            el = math.radians((12, 43, 2, 38, 7, 50, 18, 35)[i])
            d = Vector(
                (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
            )
            origin = Vector((0, 0, 1.04)) + d * 2
            hit, pos, _, _ = tree_ob.ray_cast(origin, -d)
            assert hit
            fruit = apple(f"apple_{i}", mat)
            fruit.parent = tree_ob
            fruit.location = pos + d * 0.042 - Vector((0, 0, 0.065))
    return tree_ob


def cave(mat):
    # Sweep a half-dome from the closed back over the lip and into the throat.
    # Negative space continues behind the lip, visible even at the map pitch.
    b = Sculpture()
    profiles = [
        (0.05, 1.03, 0.05),
        (0.76, 0.77, 0.66),
        (1.17, 0.23, 1.05),
        (1.18, -0.20, 1.08),
        (0.97, -0.53, 0.93),
        (0.76, -0.67, 0.77),
        (0.61, -0.65, 0.64),
        (0.55, -0.37, 0.52),
        (0.48, -0.08, 0.37),
        (0.33, 0.14, 0.27),
        (0.035, 0.28, 0.20),
    ]
    n = 28
    rows = []
    for w, y, h in profiles:
        row = []
        for i in range(n):
            a = TAU * i / n
            z = math.sin(a)
            row.append(
                (
                    w * math.cos(a) + 0.045 * z,
                    y - 0.08 * z,
                    h * z if z > 0 else 0.12 * z - 0.012,
                )
            )
        rows.append(row)
    b.rings(
        rows,
        [
            "B2A297",
            "B2A297",
            "B9ABA1",
            "B9ABA1",
            "C3A997",
            "C7AB94",
            "AD8E7B",
            "866C60",
            "544A45",
            "3D3634",
            "302C2A",
        ],
    )
    # A raised, dark earthen floor remains visible through the lip from 45 degrees.
    # The thin front apron follows the mouth contour and darkens inside the mound.
    b.pellet((0, -0.42, 0.036), (0.58, 0.35, 0.068), "55483F", segments=24)
    for x, y, z, w in [
        (-0.38, 0.08, 0.98, 0.28),
        (-0.13, 0.14, 1.02, 0.22),
        (-0.62, 0.18, 0.90, 0.19),
    ]:
        b.pellet(
            (x, y, z),
            (w, w * 0.77, 0.076),
            "91A177",
            rot=(2, -18, 0),
            lobes=4,
            pinch=0.09,
        )
    for x, y, s in [(-0.98, -0.22, 0.31), (0.96, -0.19, 0.25), (-0.88, 0.14, 0.38)]:
        b.pellet((x, y, 0.12), (s, s * 0.95, s * 0.75), "A99D90", lobes=3, pinch=0.05)
    return b.finish("cave", mat, 1)


def stones(name, dims, seed, mat):
    rng = random.Random(seed)
    b = Sculpture()
    w, d, h = dims
    b.pellet(
        (0, 0, h * 0.52),
        (w, d, h),
        rng.choice(["A1958E", "8F8692", "B3A299", "909897"]),
        rot=(7, rng.uniform(-20, 20), 15),
        lobes=3,
        pinch=0.11,
        taper=0.15,
        segments=12,
        bands=6,
    )
    return b.finish(name, mat, 1)


def spring(mat):
    b = Sculpture()
    # A dark glazed well with a broken porcelain rim and two nested ripple arcs.
    # Leave a shallow meniscus and a blue-green centre visible within the pale rim.
    basin = [(1.0, 0.021, "73ABA1"), (0.92, 0.047, "68B5AB"),
             (0.73, 0.056, "419D98"), (0.48, 0.058, "2D858A"),
             (0.23, 0.059, "26767F"), (0.025, 0.060, "26767F")]
    b.rings([[(0.65 * r * math.cos(k * TAU / 40), 0.50 * r * math.sin(k * TAU / 40), z)
              for k in range(40)] for r, z, _ in basin], [color for _, _, color in basin])
    for i in range(12):
        a = TAU * i / 12
        b.pellet(
            (0.64 * math.cos(a), 0.49 * math.sin(a), 0.055),
            (0.18, 0.109, 0.09),
            ["DFD3B4", "C3C4AB", "ECE1CE"][i % 3],
            rot=(0, 0, math.degrees(a) + 90),
        )
    for radius, start, end in [(0.17, -2.8, 1.2), (0.35, -1.9, 0.4)]:
        rows = []
        for i in range(18):
            a = start + (end - start) * i / 17
            rows.append([
                ((radius + 0.017 * math.cos(k * TAU / 6)) * math.cos(a),
                 (radius + 0.017 * math.cos(k * TAU / 6)) * math.sin(a) * 0.76,
                 0.066 + 0.008 * math.sin(k * TAU / 6))
                for k in range(6)
            ])
        b.rings(rows, "B5E0D3")
    return b.finish("spring", mat)


def plants(name, flower, mat):
    b = Sculpture()
    if name == "moss_clump":
        for x, y, w, color in [(-0.14, 0, 0.20, "5C805D"),
                               (0.08, 0.04, 0.24, "719164"),
                               (0.16, -0.10, 0.14, "668764")]:
            b.pellet(
                (x, y, 0.008), (w, 0.70 * w, 0.037), color,
                lobes=5, pinch=0.14, segments=14,
                bands=4,
            )
    else:
        for x, y, h, lean in [
            (-0.033, 0.008, 0.08, -28),
            (0.035, 0.012, 0.064, 33),
            (0, -0.013, 0.10, 9),
        ]:
            b.pellet(
                (x, y, h * 0.76),
                (0.030, 0.019, h * 0.82),
                "819B68",
                rot=(19, lean, 0),
                segments=10,
                bands=6,
                taper=0.16,
            )
        if flower:
            b.pellet(
                (0.014, -0.019, 0.105),
                (0.012, 0.012, 0.087),
                "879B64",
                segments=8,
                bands=5,
            )
            for i in range(5):
                a = i * TAU / 5
                b.pellet(
                    (0.016 + 0.032 * math.cos(a), -0.02 + 0.032 * math.sin(a), 0.185),
                    (0.041, 0.025, 0.020),
                    flower,
                    rot=(0, -15, i * 72),
                    segments=7,
                    bands=4,
                )
            b.pellet(
                (0.016, -0.02, 0.195),
                (0.021, 0.021, 0.017),
                "B67C41",
                segments=8,
                bands=4,
            )
    return b.finish(name, mat)


def resident(rid, mat, seed):
    b = Sculpture()
    skin, hair, shirt = {
        "ella": ("E9B496", "51382E", "B65D43"),
        "mia": ("D8A680", "3B302E", "41817B"),
        "ryan": ("E9BD9E", "73523E", "70879B"),
    }[rid]
    # Head and decal use the same ellipsoid, modelled looking up toward the shared rig.
    ellipsoid = (0.181, 0.158, 0.178)
    b.pellet((0, 0, 0), ellipsoid, skin, segments=40, bands=26)
    for side in (-1, 1):
        b.pellet((side * 0.173, 0, 0.005), (0.031, 0.04, 0.044), skin)
    b.pellet((0, -0.155, -0.025), (0.027, 0.022, 0.024), skin)
    # A continuous rolled hairline with a side part and a low nape.
    rows = []
    for j in range(12):
        row = []
        for k in range(40):
            a = TAU * k / 40
            front = 0.5 - 0.5 * math.sin(a)
            hairline = -0.70 + 1.22 * front**2 + 0.13 * math.cos(a) * front
            lat = hairline + (1.55 - hairline) * j / 11
            f = 1 + 0.033 * math.sin(6 * a + 1.9 * lat)
            row.append(
                (
                    0.192 * math.cos(lat) * math.cos(a) * f,
                    0.174 * math.cos(lat) * math.sin(a) * f,
                    0.191 * math.sin(lat) + 0.006,
                )
            )
        rows.append(row)
    b.rings(rows, hair)
    if rid == "ryan":
        rng = random.Random(seed)
        for i in range(17):
            a = TAU * i / 11
            lat = (0.48 + 0.18 * rng.random()) if i < 11 else 1.02
            b.pellet(
                (
                    0.162 * math.cos(a) * math.cos(lat),
                    0.157 * math.sin(a) * math.cos(lat),
                    0.17 * math.sin(lat),
                ),
                (0.061, 0.057, 0.051),
                hair,
                segments=12,
            )
    else:
        for x, y, z, lean in [
            (-0.072, -0.125, 0.101, -52),
            (0.028, -0.119, 0.131, -64),
            (0.141, -0.061, 0.061, 25),
        ]:
            b.pellet((x, y, z), (0.056, 0.031, 0.084), hair, rot=(-17, lean, 0))
    swivel = {"ella": -9, "mia": 22, "ryan": -32}[rid]
    head_rotation = Euler((0, 0, math.radians(swivel))).to_matrix() @ HEAD_TILT
    b.points = [HEAD + head_rotation @ Vector(p) for p in b.points]
    for sign in (-1, 1):
        b.pellet(
            (sign * 0.072, -0.028, 0.044), (0.074, 0.108, 0.052), "665247", taper=0.04
        )
        b.pellet(
            (sign * 0.071, 0.003, 0.192),
            (0.063, 0.067, 0.155),
            "535960",
            rot=(0, sign * 3, 0),
        )
    b.pellet(
        (0, 0, 0.445),
        (0.154, 0.107, 0.203 if rid != "mia" else 0.225),
        shirt,
        taper=0.10,
    )
    for side in (-1, 1):
        b.pellet(
            (side * 0.151, -0.003, 0.507),
            (0.060, 0.061, 0.103),
            shirt,
            rot=(4, -side * 18, 0),
        )
        b.pellet(
            (side * 0.174, -0.016, 0.396),
            (0.046, 0.046, 0.085),
            skin,
            rot=(8, side * 3, 0),
        )
    b.pellet((0, 0, 0.633), (0.062, 0.062, 0.069), skin)
    if rid == "ella":
        # A ribbon follows the shirt surface from shoulder to hip.
        rows = []
        for i in range(17):
            f = i / 16
            z = 0.615 - 0.296 * f
            x = -0.077 + 0.221 * f
            section = max(0.03, 1 - ((z - 0.445) / 0.203) ** 2 - (x / 0.161) ** 2)
            y = -0.107 * math.sqrt(section) - 0.006
            rows.append(
                [
                    (
                        x + 0.020 * math.cos(TAU * k / 8),
                        y + 0.008 * math.sin(TAU * k / 8),
                        z,
                    )
                    for k in range(8)
                ]
            )
        b.rings(list(reversed(rows)), "71503A")
        b.pellet(
            (0.151, -0.057, 0.328), (0.060, 0.035, 0.072), "709494", rot=(0, 12, 0)
        )
        b.pellet((0.147, -0.057, 0.396), (0.024, 0.022, 0.018), "B38857")
    elif rid == "mia":
        for i in range(5):
            b.pellet(
                (
                    0.146 + 0.014 * math.sin(i * 2),
                    -0.060 - 0.015 * i,
                    0.787 - 0.053 * i,
                ),
                (0.047 - i * 0.003, 0.038, 0.056),
                hair,
                rot=(0, (-1) ** i * 21, 0),
            )
        b.pellet((0.146, -0.128, 0.549), (0.039, 0.033, 0.022), "E7B652")
        b.pellet((0, 0, 0.418), (0.158, 0.111, 0.036), "75563E")
    else:
        b.pellet((0, 0, 0.609), (0.085, 0.075, 0.043), "596F80")
    ob = b.finish(f"char_{rid}", mat, 1)
    # Tessellated decal follows the spherical head with a submillimetre clearance.
    pts, faces, uvs = [], [], []
    for j in range(21):
        lat = -0.89 + j * 0.075
        for k in range(33):
            a = -1.22 + k * 2.44 / 32
            x = 0.181 * math.sin(a) * math.cos(lat)
            z = 0.178 * math.sin(lat)
            pts.append(
                HEAD
                + head_rotation
                @ (Vector((x, -0.158 * math.cos(a) * math.cos(lat), z)) * 1.005)
            )
            uvs.append((0.5 + x / 0.32, 0.5 + z / 0.32))
            i = len(pts) - 1
            if j and k:
                faces.append((i - 34, i - 33, i, i - 1))
    mesh = bpy.data.meshes.new("Paint surface")
    mesh.from_pydata(pts, [], faces)
    uv = mesh.uv_layers.new()
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
    for poly in mesh.polygons:
        poly.use_smooth = True
    face = bpy.data.objects.new(f"face_{rid}", mesh)
    bpy.context.collection.objects.link(face)
    face.parent = ob
    return ob


def render(roots):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new("Warm paper studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (
        0.66,
        0.59,
        0.51,
        1,
    )
    bpy.ops.mesh.primitive_plane_add(size=200)
    floor = bpy.context.object
    floor.location.z = -0.012
    floor.data.materials.append(bpy.data.materials.new("Paper"))
    floor.data.materials[0].diffuse_color = (0.46, 0.38, 0.30, 1)
    bpy.ops.object.light_add(type="AREA", location=(-2, -4, 7))
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
    light.data.energy, light.data.shape, light.data.size = 580, "DISK", 5
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    scene.camera = cam
    folder = ROOT / "renders"
    folder.mkdir(exist_ok=True)
    # Painted expressions are supplied by the page.
    for ob in bpy.context.scene.objects:
        if ob.name.startswith("face_"):
            ob.hide_render = True
    for name, specimens, width in [
        ("botanicals", roots[:5], 7.7),
        ("residents", roots[-3:], 2.4),
    ]:
        for ob in roots:
            ob.location.x = 30 + roots.index(ob) * 3
        for i, ob in enumerate(specimens):
            ob.location = (
                (i - (len(specimens) - 1) / 2) * (width / (len(specimens) + 0.1)),
                0,
                0,
            )
        target = Vector((0, 0, 0.68 if name == "botanicals" else 0.50))
        cam.location = target + Vector((0.8, -8, 2.7))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = width * 1.16 if name == "botanicals" else width
        scene.render.resolution_x, scene.render.resolution_y = 1200, 580
        scene.render.filepath = str(folder / f"blender-{name}.png")
        bpy.ops.render.render(write_still=True)


def coast_props(mat):
    # A fluted bivalve and a tide-worn fork, both small enough to sit inside one tile.
    shell = Sculpture()
    rows = []
    for i in range(9):
        t = i / 8
        row = []
        for j in range(25):
            a = -1.02 + 2.04 * j / 24
            rib = (1 + math.cos(6 * TAU * j / 24)) * 0.5
            radius = 0.025 + t * (0.25 + 0.013 * rib)
            row.append((radius * math.sin(a), radius * math.cos(a) - 0.15,
                        0.012 + 0.052 * math.sin(t * math.pi) + 0.018 * rib * t))
        rows.append(row)
    # The underside closes the fan across its two outer edges.
    shell.rings([row + [(x, y, 0.003) for x, y, _ in reversed(row)] for row in rows],
                ["BB8C71", "CFA28A"] + ["EDCCAE"] * 7)
    wood = Sculpture()
    # Rounded broken ends and a crooked fork distinguish the stick from a seed pod.
    wood.rings([
        [(x, y + r * math.cos(TAU * k / 12),
          z + 0.79 * r * math.sin(TAU * k / 12)) for k in range(12)]
        for x, y, z, r in [(-0.32, -0.025, 0.046, 0.034), (-0.30, -0.025, 0.046, 0.052),
                           (-0.13, 0.003, 0.050, 0.060), (0.02, 0.033, 0.044, 0.052),
                           (0.18, 0.013, 0.042, 0.046), (0.32, -0.024, 0.032, 0.031),
                           (0.33, -0.024, 0.032, 0.017)]
    ], ["CCB297", "B2977C", "A98D73", "AD9076", "B29679", "BA9E85", "D4BA97"])
    wood.pellet((0.08, 0.105, 0.045), (0.155, 0.036, 0.037),
                "A58970", rot=(2, -4, 51), taper=0.14)
    return [shell.finish("coast_shell", mat), wood.finish("coast_wood", mat)]


def map_mesh(source, ratio):
    # Collapse after the pigment bake so the map silhouette keeps the studio gradients.
    ob = source.copy()
    ob.data = source.data.copy()
    ob.name = source.name + "_map"
    bpy.context.collection.objects.link(ob)
    modifier = ob.modifiers.new("Island distance", "DECIMATE")
    modifier.ratio = ratio
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    return ob


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    roots = [
        tree("tree_fruit", mat, 11, "orchard"),
        tree("tree_round_a", mat, 12, "round"),
        tree("tree_pine_a", mat, 13, "juniper"),
        tree("tree_pine_b", mat, 14, "pear"),
        cave(mat),
    ]
    for i, (name, size) in enumerate(
        [
            ("rock_a", (0.46, 0.34, 0.30)),
            ("rock_b", (0.34, 0.28, 0.39)),
            ("rock_c", (0.43, 0.28, 0.18)),
            ("pebble", (0.12, 0.085, 0.06)),
        ]
    ):
        roots.append(stones(name, size, 21 + i, mat))
    roots.extend([apple("apple", mat), spring(mat)])
    for name, flower in [
        ("tuft", None),
        ("tuft_flower_w", "FAE4C4"),
        ("tuft_flower_y", "E8B452"),
        ("moss_clump", None),
    ]:
        roots.append(plants(name, flower, mat))
    roots.extend(coast_props(mat))
    ratios = {"tree_": 0.055, "tuft": 0.075, "rock_": 0.13, "pebble": 0.1}
    roots.extend([map_mesh(ob, ratio) for ob in roots if ob.name != "tree_fruit"
                  for prefix, ratio in ratios.items() if ob.name.startswith(prefix)])
    roots.extend(
        resident(rid, mat, 41 + i) for i, rid in enumerate(("ella", "mia", "ryan"))
    )
    for i, ob in enumerate(roots):
        ob.location.x = i * 2.6
    path = ROOT / "assets" / "slice-clay.glb"
    path.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True)
    if "--render" in sys.argv:
        render(roots)


if __name__ == "__main__":
    build()
