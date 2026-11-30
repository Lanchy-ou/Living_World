"""Build the style-slice assets in Blender and export one GLB.

Art direction under test: "gradient atlas + chiselled low poly" (after Alba's environment
art). Every part maps to one column of a gradient atlas (palette.json); the v coordinate
follows the part's height and how much a face looks up, so shading detail comes from the
gradient rather than from painted textures. Rocks are cut with random planes and chamfered.
Residents share one body build; faces are a separate decal surface so expressions can be
swapped without touching the head.

Run (from the repository root):
  E:/Tools/blender-5.2.5-windows-x64/blender.exe -b --factory-startup \
      --python demos/visual-demos/style-slice/blender/build_assets.py -- [--render]
"""

import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = os.path.dirname(HERE)
PALETTE = json.load(open(os.path.join(SLICE, "palette.json"), encoding="utf-8"))
COLS = [c["name"] for c in PALETTE["columns"]]
NCOL = len(COLS)
OUT_GLB = os.path.join(SLICE, "assets", "slice.glb")
OUT_RENDER = os.path.join(SLICE, "renders")
ARGS = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []

FRONT = Vector((0.0, -1.0, 0.0))  # Blender -Y becomes glTF/three +Z (towards the camera)
# Horizontal direction towards the demo camera (yaw 28 deg) in Blender coordinates.
CAM_AZ = math.atan2(-math.cos(math.radians(28)), math.sin(math.radians(28)))


# ---------------------------------------------------------------------------------------
# Scene and material
# ---------------------------------------------------------------------------------------

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]


def gradient(stops, t):
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            k = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
            a, b = hex_rgb(c0), hex_rgb(c1)
            return [a[i] + (b[i] - a[i]) * k for i in range(3)]
    return hex_rgb(stops[-1][1])


def make_atlas_material():
    w, h = NCOL * 8, 64
    img = bpy.data.images.new("atlas", w, h)
    px = [0.0] * (w * h * 4)
    for ci, col in enumerate(PALETTE["columns"]):
        for y in range(h):
            rgb = gradient(col["stops"], y / (h - 1))
            for x in range(ci * 8, ci * 8 + 8):
                i = (y * w + x) * 4
                px[i : i + 4] = [rgb[0], rgb[1], rgb[2], 1.0]
    img.pixels = px
    img.pack()
    mat = bpy.data.materials.new("atlas")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.92
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    face = bpy.data.materials.new("face")
    face.use_nodes = True
    face.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (1, 1, 1, 1)
    return mat, face


# ---------------------------------------------------------------------------------------
# Part primitives (each in its own bmesh, appended into a Builder)
# ---------------------------------------------------------------------------------------

def bm_ico(r, sub=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    return bm


def bm_uv(r, u=12, v=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    return bm


def bm_cone(segs, r1, r2, depth, cap=True):
    """Cone or tapered cylinder standing on z=0."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bmesh.ops.translate(bm, vec=(0, 0, depth / 2), verts=bm.verts)
    return bm


def bm_box(sx, sy, sz):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return bm


def xf(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def S(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def R(axis, deg):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def jitter(bm, amt, rng):
    for v in bm.verts:
        v.co += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * amt
    return bm


def chisel(sx, sy, sz, rng, cuts=8, depth=0.36, bevel=0.018, sink=0.12):
    """A box cut by random planes, then chamfered: a carved stone with flat facets."""
    bm = bm_box(sx, sy, sz)
    bmesh.ops.translate(bm, vec=(0, 0, sz / 2 - sink * sz), verts=bm.verts)
    centre = Vector((0, 0, sz / 2 - sink * sz))
    ext = Vector((sx, sy, sz))
    for _ in range(cuts):
        n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 1.0))).normalized()
        reach = abs(n.x) * ext.x + abs(n.y) * ext.y + abs(n.z) * ext.z
        co = centre + n * reach * rng.uniform(depth * 0.8, depth * 1.15)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=co, plane_no=n, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if bevel:
        bmesh.ops.bevel(
            bm, geom=bm.edges[:], offset=bevel, offset_type="OFFSET", segments=1,
            profile=0.5, affect="EDGES", clamp_overlap=True,
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def clump(r, scale, rng, flat_bottom=0.45, jit=0.12):
    bm = bm_ico(r, 1)
    xf(bm, S(*scale))
    jitter(bm, r * jit, rng)
    floor = -flat_bottom * r * scale[2]
    for v in bm.verts:
        if v.co.z < floor:
            v.co.z = floor + (v.co.z - floor) * 0.25
    return bm


# ---------------------------------------------------------------------------------------
# Builder: one object, many parts, gradient-atlas UVs assigned at the end
# ---------------------------------------------------------------------------------------

class Builder:
    def __init__(self, seed):
        self.bm = bmesh.new()
        self.lc = self.bm.faces.layers.int.new("col")
        self.lg = self.bm.faces.layers.int.new("grp")
        self.groups = {}  # name -> (id, lo, hi)
        self.rng = random.Random(seed)

    def add(self, src, col, grp="main", smooth=False, vr=(0.0, 1.0)):
        if grp not in self.groups:
            self.groups[grp] = (len(self.groups), vr[0], vr[1])
        gid = self.groups[grp][0]
        cid = COLS.index(col)
        vmap = {}
        for v in src.verts:
            vmap[v] = self.bm.verts.new(v.co)
        for f in src.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf[self.lc] = cid
            nf[self.lg] = gid
            nf.smooth = smooth
        src.free()

    def finish(self, name, mat, jit=0.05):
        bm = self.bm
        bm.normal_update()
        uv = bm.loops.layers.uv.verify()
        bounds = {}
        for f in bm.faces:
            g = f[self.lg]
            lo, hi = bounds.get(g, (1e9, -1e9))
            for v in f.verts:
                lo, hi = min(lo, v.co.z), max(hi, v.co.z)
            bounds[g] = (lo, hi)
        vr = {gid: (lo, hi) for (gid, lo, hi) in self.groups.values()}
        for f in bm.faces:
            g, c = f[self.lg], f[self.lc]
            zlo, zhi = bounds[g]
            vlo, vhi = vr[g]
            j = self.rng.uniform(-jit, jit)
            up = max(0.0, f.normal.z)
            for loop in f.loops:
                hn = (loop.vert.co.z - zlo) / max(1e-6, zhi - zlo)
                t = min(0.99, max(0.01, 0.7 * hn + 0.3 * up + j))
                loop[uv].uv = ((c + 0.5) / NCOL, vlo + (vhi - vlo) * t)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


# ---------------------------------------------------------------------------------------
# Assets
# ---------------------------------------------------------------------------------------

def tree_fruit(mat):
    rng = random.Random(11)
    b = Builder(11)
    trunk = bm_cone(6, 0.085, 0.055, 0.78)
    for v in trunk.verts:
        v.co.x += 0.05 * (v.co.z / 0.78) ** 2
    b.add(trunk, "bark", "trunk", vr=(0.0, 0.9))
    for az, tilt in ((35, 42), (200, 48), (120, 38)):
        br = bm_cone(5, 0.04, 0.018, 0.34)
        xf(br, T(0.03, 0, 0.5) @ R("Z", az) @ R("Y", tilt))
        b.add(br, "bark", "trunk", vr=(0.0, 0.9))
    crown = [
        ((0.04, 0.0, 1.0), 0.42, (1.2, 1.1, 0.85)),
        ((-0.34, 0.12, 0.9), 0.3, (1.0, 1.0, 0.9)),
        ((0.38, -0.06, 0.92), 0.3, (1.0, 1.0, 0.9)),
        ((0.0, 0.3, 1.16), 0.28, (1.0, 1.0, 0.9)),
        ((0.12, -0.26, 1.2), 0.27, (1.0, 1.0, 0.9)),
        ((-0.16, -0.2, 0.86), 0.24, (1.0, 1.0, 0.85)),
    ]
    for c, r, s in crown:
        bm = clump(r, s, rng)
        xf(bm, T(*c))
        b.add(bm, "leaf_fruit", "crown")
    crown_bm = b.bm.copy()
    tree = b.finish("tree_fruit", mat)
    # Apples sit on the crown surface (found by ray casts), biased towards the camera, so a
    # full and a picked tree read as the same specimen with and without fruit.
    from mathutils.bvhtree import BVHTree

    bvh = BVHTree.FromBMesh(crown_bm)
    crown_bm.free()
    centre = Vector((0.03, 0.0, 1.0))
    arng = random.Random(5)
    for i in range(8):
        az = CAM_AZ + math.radians(-80 + 160 * (i + arng.uniform(0.15, 0.85)) / 8)
        el = math.radians(arng.uniform(-5, 40))
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        hit, _n, _i, _dist = bvh.ray_cast(centre + d * 2.0, -d)
        p = (hit if hit is not None else centre + d * 0.5) + d * 0.035
        ab = Builder(100 + i)
        ap = bm_ico(0.068, 1)
        xf(ap, S(1, 1, 0.9))
        ab.add(ap, "apple", "a", smooth=True, vr=(0.15, 1.0))
        st = bm_cone(4, 0.008, 0.005, 0.05)
        xf(st, T(0, 0, 0.05) @ R("X", 15))
        ab.add(st, "stem", "s")
        apple = ab.finish(f"apple_{i}", mat, jit=0.0)
        apple.location = p
        apple.parent = tree
    return tree


def apple_single(mat):
    ab = Builder(7)
    ap = bm_ico(0.068, 1)
    xf(ap, S(1, 1, 0.9))
    xf(ap, T(0, 0, 0.06))
    ab.add(ap, "apple", "a", smooth=True, vr=(0.15, 1.0))
    st = bm_cone(4, 0.008, 0.005, 0.05)
    xf(st, T(0, 0, 0.11))
    ab.add(st, "stem", "s")
    return ab.finish("apple", mat, jit=0.0)


def tree_pine(mat, name, seed, height=1.0):
    rng = random.Random(seed)
    b = Builder(seed)
    b.add(bm_cone(6, 0.075, 0.05, 0.5 * height), "bark", "trunk", vr=(0.0, 0.8))
    tiers = 3
    for i in range(tiers):
        r1 = (0.5 - 0.12 * i) * rng.uniform(0.92, 1.08)
        tier = bm_cone(7, r1, 0.04, 0.72 * height, cap=True)
        jitter(tier, 0.03, rng)
        xf(tier, T(rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), (0.32 + 0.42 * i) * height) @ R("Z", rng.uniform(0, 60)))
        b.add(tier, "leaf_pine", "crown")
    return b.finish(name, mat)


def tree_round(mat, name, seed):
    rng = random.Random(seed)
    b = Builder(seed)
    trunk = bm_cone(6, 0.08, 0.05, 0.95)
    b.add(trunk, "bark", "trunk", vr=(0.0, 0.85))
    for c, r, s in (((0, 0, 1.25), 0.36, (1.0, 1.0, 1.15)), ((-0.18, 0.1, 1.0), 0.28, (1, 1, 1)), ((0.2, -0.08, 1.05), 0.27, (1, 1, 1)), ((0.02, 0.05, 1.55), 0.22, (1, 1, 1))):
        bm = clump(r, s, rng)
        xf(bm, T(*c))
        b.add(bm, "leaf_round", "crown")
    return b.finish(name, mat)


def rock(mat, name, seed, size):
    rng = random.Random(seed)
    b = Builder(seed)
    b.add(chisel(*size, rng=rng), "rock", "r")
    return b.finish(name, mat, jit=0.08)


def cave(mat):
    """A horseshoe of carved stones around a recessed dark mouth that faces the camera (-Y).

    The recess is built, not cut: two jambs stand forward, a lintel bridges them, a large
    back stone closes the top, and the dark arch sits behind the jamb fronts.
    """
    rng = random.Random(21)
    b = Builder(21)
    stones = (
        ((0.0, 0.35, 0.0), (1.55, 1.0, 1.05), 10),   # back mass
        ((-0.55, -0.1, 0.0), (0.62, 0.85, 0.78), 8),  # left jamb
        ((0.56, -0.08, 0.0), (0.58, 0.8, 0.66), 8),   # right jamb
        ((-0.95, 0.35, 0.0), (0.6, 0.7, 0.45), 6),    # left shoulder
        ((0.95, 0.4, 0.0), (0.55, 0.6, 0.38), 6),     # right shoulder
    )
    for off, size, cuts in stones:
        part = chisel(*size, rng=rng, cuts=cuts)
        xf(part, T(*off))
        b.add(part, "rock", "r")
    lintel = chisel(0.95, 0.55, 0.32, rng, cuts=6)
    xf(lintel, T(0.0, -0.12, 0.52))
    b.add(lintel, "rock", "r")
    mound = b.finish("cave", mat, jit=0.08)
    db = Builder(22)
    arch = bmesh.new()
    pts = [(0.27 * math.cos(math.pi * k / 10), 0.0, 0.5 * math.sin(math.pi * k / 10)) for k in range(11)]
    face = arch.faces.new([arch.verts.new(p) for p in pts])
    ext = bmesh.ops.extrude_face_region(arch, geom=[face])
    bmesh.ops.translate(arch, vec=(0, 0.55, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(arch, faces=arch.faces)
    xf(arch, T(0.0, -0.36, 0.005))
    db.add(arch, "rock_dark", "c", vr=(0.0, 0.7))
    mouth = db.finish("cave_mouth", mat, jit=0.0)
    mouth.parent = mound
    return mound


def spring(mat):
    rng = random.Random(31)
    b = Builder(31)
    n = 9
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.15, 0.15)
        st = chisel(rng.uniform(0.14, 0.2), rng.uniform(0.11, 0.15), rng.uniform(0.07, 0.11), rng, cuts=5, bevel=0.008)
        xf(st, T(math.cos(a) * 0.38, math.sin(a) * 0.38, 0) @ R("Z", math.degrees(a)))
        b.add(st, "stone_light", "s")
    ring = b.finish("spring", mat, jit=0.08)
    wb = Builder(32)
    disc = bmesh.new()
    bmesh.ops.create_circle(disc, cap_ends=True, segments=18, radius=0.36)
    for v in disc.verts:
        v.co.z = 0.014
    wb.add(disc, "spring_water", "w", smooth=True, vr=(0.55, 0.85))
    water = wb.finish("spring_water", mat, jit=0.0)
    water.parent = ring
    return ring


def tuft(mat, name, seed, flower=None):
    rng = random.Random(seed)
    b = Builder(seed)
    for i in range(6):
        h = rng.uniform(0.1, 0.17)
        blade = bm_cone(3, 0.016, 0.0, h, cap=False)
        a = 360 * i / 6 + rng.uniform(-20, 20)
        xf(blade, T(rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0) @ R("Z", a) @ R("X", rng.uniform(12, 30)))
        b.add(blade, "tuft", "t", vr=(0.0, 1.0))
    if flower:
        for k in range(2):
            bl = bm_ico(0.026, 1)
            xf(bl, T(rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0.15 + 0.03 * k) @ S(1, 1, 0.6))
            b.add(bl, flower, "f", vr=(0.3, 1.0))
    return b.finish(name, mat, jit=0.0)


def moss_clump(mat):
    rng = random.Random(41)
    b = Builder(41)
    for i in range(5):
        c = clump(rng.uniform(0.07, 0.12), (1.0, 1.0, 0.45), rng, flat_bottom=0.1, jit=0.2)
        xf(c, T(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.0))
        b.add(c, "moss", "m")
    return b.finish("moss_clump", mat)


# ---------------------------------------------------------------------------------------
# Residents
# ---------------------------------------------------------------------------------------

HEAD_Z = 0.80
HEAD_R = 0.175


def hair_cap(rng, back_low, front_high, r=0.195, jit=0.006, side=0.0):
    bm = bm_ico(r, 2)
    xf(bm, S(1.04, 1.02, 1.0))
    kill = []
    for v in bm.verts:
        front = max(0.0, min(1.0, -v.co.y / r))  # 1 at the face, 0 at the back
        cut = back_low + (front_high - back_low) * front ** 1.3 - side * v.co.x
        if v.co.z < cut:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    jitter(bm, jit, rng)
    return bm


def face_patch(name, face_mat, scale):
    """The decal surface: the front of the head sphere, pushed out a hair, with a planar UV."""
    bm = bm_uv(HEAD_R * 1.012, 24, 16)
    xf(bm, S(*scale))
    kill = [f for f in bm.faces if f.calc_center_median().normalized().dot(FRONT) < 0.25 or abs(f.calc_center_median().z) > 0.15 or abs(f.calc_center_median().x) > 0.16]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        f.smooth = True
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = (0.5 + co.x / 0.32, 0.5 + co.z / 0.32)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(face_mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (0, 0, HEAD_Z)
    return ob


def resident(mat, face_mat, rid, seed):
    rng = random.Random(seed)
    b = Builder(seed)
    skin, hair, shirt = f"skin_{rid}", f"hair_{rid}", f"shirt_{rid}"
    trousers = "trousers_ryan" if rid == "ryan" else "trousers"
    shoulder = 0.145 if rid == "ryan" else 0.132
    hem = 0.24 if rid == "mia" else 0.32
    body = dict(grp="body", vr=(0.35, 1.0))
    for sx in (-1, 1):
        shoe = bm_box(0.075, 0.12, 0.05)
        xf(shoe, T(sx * 0.056, -0.018, 0.025))
        b.add(shoe, "shoes", **body)
        leg = bm_cone(6, 0.05, 0.046, 0.3)
        xf(leg, T(sx * 0.056, 0, 0.04))
        b.add(leg, trousers, **body)
    hips = bm_cone(8, 0.112, 0.118, 0.1)
    xf(hips, T(0, 0, 0.28) @ S(1, 0.8, 1))
    b.add(hips, trousers, **body)
    torso = bm_cone(8, 0.135 if rid == "mia" else 0.12, shoulder, 0.58 - hem)
    xf(torso, T(0, 0, hem) @ S(1, 0.78, 1))
    b.add(torso, shirt, **body)
    yoke = bm_cone(8, shoulder, 0.06, 0.06)
    xf(yoke, T(0, 0, 0.58) @ S(1, 0.78, 1))
    b.add(yoke, shirt, **body)
    for sx in (-1, 1):
        arm = bmesh.new()
        sleeve = bm_cone(6, 0.04, 0.046, 0.16)
        xf(sleeve, T(0, 0, -0.16))
        fore = bm_cone(6, 0.032, 0.036, 0.13)
        xf(fore, T(0, 0, -0.29))
        hand = bm_uv(0.038, 8, 6)
        xf(hand, T(0, 0, -0.31))
        for part, col in ((sleeve, shirt), (fore, skin), (hand, skin)):
            xf(part, T(sx * (shoulder + 0.02), 0, 0.585) @ R("Y", sx * 9) @ R("X", rng.uniform(-6, 6)))
            b.add(part, col, **body)
        arm.free()
    neck = bm_cone(6, 0.042, 0.04, 0.07)
    xf(neck, T(0, 0, 0.6))
    b.add(neck, skin, **body)
    head = bm_uv(HEAD_R, 16, 10)
    xf(head, T(0, 0, HEAD_Z) @ S(1, 0.95, 1.02))
    b.add(head, skin, grp="head", smooth=True, vr=(0.72, 1.0))
    for sx in (-1, 1):
        ear = bm_uv(0.036, 8, 6)
        xf(ear, T(sx * 0.168, 0.01, HEAD_Z - 0.01) @ S(0.55, 0.8, 1))
        b.add(ear, skin, grp="head", smooth=True, vr=(0.72, 1.0))
    hv = dict(grp="hair", smooth=True, vr=(0.2, 1.0))
    if rid == "ella":
        cap = hair_cap(rng, back_low=-0.11, front_high=0.075, side=0.08)
        xf(cap, T(0, 0, HEAD_Z))
        b.add(cap, hair, **hv)
        fringe = clump(0.09, (1.5, 0.6, 0.55), rng, flat_bottom=0.2, jit=0.1)
        xf(fringe, T(-0.05, -0.14, HEAD_Z + 0.1) @ R("Y", -14))
        b.add(fringe, hair, **hv)
        strap = bm_box(0.034, 0.02, 0.44)
        xf(strap, T(0.0, -0.098, 0.46) @ R("Y", -38))
        b.add(strap, "strap", **body)
        can = bm_cone(10, 0.058, 0.058, 0.034)
        xf(can, T(-0.15, -0.02, 0.33) @ R("Y", 90) @ T(0, 0, -0.017))
        b.add(can, "canteen", **body)
        capc = bm_cone(6, 0.016, 0.014, 0.03)
        xf(capc, T(-0.15, -0.02, 0.39))
        b.add(capc, "strap", **body)
    elif rid == "mia":
        cap = hair_cap(rng, back_low=-0.08, front_high=0.085)
        xf(cap, T(0, 0, HEAD_Z))
        b.add(cap, hair, **hv)
        for k, (x, y, z, r) in enumerate(((0.12, -0.02, -0.06, 0.055), (0.15, -0.05, -0.13, 0.05), (0.16, -0.07, -0.2, 0.046), (0.165, -0.085, -0.27, 0.042), (0.165, -0.09, -0.33, 0.036))):
            lobe = bm_ico(r, 1)
            xf(lobe, T(x, y, HEAD_Z + z) @ S(1, 1, 1.25))
            b.add(lobe, hair, **hv)
        tie = bm_cone(8, 0.03, 0.03, 0.025)
        xf(tie, T(0.165, -0.09, HEAD_Z - 0.375))
        b.add(tie, "flower_y", **hv)
        belt = bm_cone(10, 0.128, 0.128, 0.035)
        xf(belt, T(0, 0, 0.39) @ S(1, 0.8, 1))
        b.add(belt, "strap", **body)
    else:
        cap = hair_cap(rng, back_low=-0.05, front_high=0.095, r=0.185)
        xf(cap, T(0, 0, HEAD_Z))
        b.add(cap, hair, **hv)
        for k in range(16):
            az = rng.uniform(0, 2 * math.pi)
            el = rng.uniform(0.1, 1.35)
            d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            if d.dot(FRONT) > 0.45 and d.z < 0.55:
                continue
            curl = bm_ico(rng.uniform(0.055, 0.07), 1)
            jitter(curl, 0.008, rng)
            xf(curl, T(*(Vector((0, 0, HEAD_Z)) + d * 0.18)))
            b.add(curl, hair, **hv)
        collar = bm_cone(8, 0.075, 0.068, 0.045)
        xf(collar, T(0, 0, 0.585) @ S(1, 0.85, 1))
        b.add(collar, shirt, **body)
    ob = b.finish(f"char_{rid}", mat, jit=0.03)
    face = face_patch(f"face_{rid}", face_mat, (1, 0.95, 1.02))
    face.parent = ob
    return ob


# ---------------------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------------------

def build():
    reset_scene()
    mat, face_mat = make_atlas_material()
    roots = []
    roots.append(tree_fruit(mat))
    roots.append(apple_single(mat))
    roots.append(tree_pine(mat, "tree_pine_a", 51, 1.0))
    roots.append(tree_pine(mat, "tree_pine_b", 52, 0.85))
    roots.append(tree_round(mat, "tree_round_a", 53))
    roots.append(rock(mat, "rock_a", 61, (0.9, 0.75, 0.55)))
    roots.append(rock(mat, "rock_b", 62, (0.55, 0.5, 0.7)))
    roots.append(rock(mat, "rock_c", 63, (0.75, 0.62, 0.3)))
    roots.append(rock(mat, "pebble", 64, (0.2, 0.16, 0.1)))
    roots.append(cave(mat))
    roots.append(spring(mat))
    roots.append(tuft(mat, "tuft", 71))
    roots.append(tuft(mat, "tuft_flower_w", 72, "flower_w"))
    roots.append(tuft(mat, "tuft_flower_y", 73, "flower_y"))
    roots.append(moss_clump(mat))
    for i, rid in enumerate(("ella", "mia", "ryan")):
        roots.append(resident(mat, face_mat, rid, 80 + i))
    # Lay the specimens out in a row for the Blender check render; the page resets positions.
    x = 0.0
    for ob in roots:
        ob.location = (x, 0, 0)
        x += 2.0 if ob.name in ("cave",) else 1.3
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB, export_format="GLB", export_cameras=False, export_lights=False,
        export_yup=True, export_apply=False,
    )
    print("EXPORTED", OUT_GLB)
    return roots


def render(roots):
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.render.resolution_x, scene.render.resolution_y = 2000, 900
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.82, 0.9, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    scene.world = world
    ground = bpy.data.meshes.new("ground")
    gbm = bmesh.new()
    bmesh.ops.create_grid(gbm, x_segments=1, y_segments=1, size=40)
    gbm.to_mesh(ground)
    gob = bpy.data.objects.new("ground", ground)
    gm = bpy.data.materials.new("g")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.45, 0.16, 1)
    ground.materials.append(gm)
    scene.collection.objects.link(gob)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 4.0
    sun.angle = math.radians(6)
    sob = bpy.data.objects.new("sun", sun)
    sob.rotation_euler = (math.radians(50), 0, math.radians(-150))
    scene.collection.objects.link(sob)
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    span = roots[-1].location.x
    cam.ortho_scale = span + 2.0
    cob = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(cob)
    scene.camera = cob
    target = Vector((span / 2, 0, 0.5))
    d = Vector((math.cos(CAM_AZ) * math.cos(math.radians(30)), math.sin(CAM_AZ) * math.cos(math.radians(30)), math.sin(math.radians(30))))
    cob.location = target + d * 30
    cob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    os.makedirs(OUT_RENDER, exist_ok=True)
    scene.render.filepath = os.path.join(OUT_RENDER, "blender-specimens.png")
    bpy.ops.render.render(write_still=True)
    # Close look at the residents.
    chars = [o for o in roots if o.name.startswith("char_")]
    cam.ortho_scale = 4.2
    target = (chars[0].location + chars[-1].location) / 2 + Vector((0, 0, 0.55))
    d = Vector((math.cos(CAM_AZ) * math.cos(math.radians(12)), math.sin(CAM_AZ) * math.cos(math.radians(12)), math.sin(math.radians(12))))
    cob.location = target + d * 30
    cob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 1400, 900
    scene.render.filepath = os.path.join(OUT_RENDER, "blender-residents.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", OUT_RENDER)


if __name__ == "__main__":
    roots = build()
    if "--render" in ARGS:
        render(roots)
