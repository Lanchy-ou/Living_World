"""Sculpt the clay specimens, bake local occlusion and export them as one GLB."""

import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import HI, restore_normals, store_normals, TAU, Sculpture, clay_material, knead, mix, shade, smooth  # noqa: E402


def fibonacci(count, low=-1.0, high=1.0):
    """Evenly spread unit directions with heights between `low` and `high`."""
    for i in range(count):
        z = low + (high - low) * (i + 0.5) / count
        a = i * 2.399963
        r = math.sqrt(1 - z * z)
        yield Vector((r * math.cos(a), r * math.sin(a), z))


def apple(name, mat):
    b = Sculpture()

    def skin(p, n):
        # A yellow blush on one cheek and a darker foot, under a thin glaze.
        blush = smooth(0.25, 0.95, n.dot(Vector((0.62, -0.5, 0.6))))
        return mix(mix("9E2A26", "C6382C", smooth(-0.6, 0.5, n.z)), "DB9A3C", 0.42 * blush)

    b.pellet((0, 0, 0.068), (0.086, 0.083, 0.074), skin, lobes=5, pinch=0.05,
             taper=-0.07, segments=14, bands=8, glaze=0.35)
    b.pellet((0, 0, 0.136), (0.028, 0.028, 0.012), "7E2622", segments=8, bands=4, glaze=0.3)
    b.coil([((0, 0, 0.132), 0.008), ((0.006, 0, 0.158), 0.007), ((0.02, 0.002, 0.178), 0.008)],
           "6B4A38", segments=6)
    b.pellet((0.046, 0.004, 0.158), (0.042, 0.019, 0.008), "7C9A4E", rot=(0, -24, 8),
             taper=0.3, segments=8, bands=4)
    return b.finish(name, mat)


def trunk(b, height, base, top, lean, seed, *, segments=30, grooves=10, bark=("8E6549", "A9805F")):
    """A stout rolled trunk: root toes pressed out at the foot, bark scored with a tool."""
    rng = random.Random(seed)
    if HI:
        segments = max(segments, 20)
    phase = rng.uniform(0, TAU)
    toes = [0.75 + 0.5 * rng.random() for _ in range(5)]
    rows, colors = [], []
    levels = (-0.03, 0.0, 0.025, 0.06, 0.11, 0.18, 0.27, 0.38, 0.5, 0.62)
    for z in [z for z in levels if z < height - 0.06] + [height]:
        t = max(z, 0) / height
        radius = base + (top - base) * smooth(0, 1, t) ** 0.8
        flare = math.exp(-max(z, 0) / 0.075)
        row, paint = [], []
        for k in range(segments):
            a = TAU * k / segments
            toe = max(0.0, math.cos(5 * a + phase)) ** 1.6 * toes[int((5 * a + phase) / TAU + 0.5) % 5]
            score = max(0.0, math.sin(grooves * a + 4.2 * z + 1.3 * math.sin(5 * z + 2 * a))) ** 5
            r = radius * (1 + flare * (0.25 + 0.85 * toe)) * (1 - 0.085 * score * (1 - 0.6 * flare))
            p = Vector((lean * z * z + 0.02 * math.sin(7 * z) + r * math.cos(a), r * math.sin(a), z))
            row.append(p)
            clay = mix(*bark, 0.5 + 0.5 * knead(p, 5, seed))
            paint.append(mix(mix(clay, shade(bark[0], 0.62), 0.75 * score), "7B6A4E", 0.5 * flare * (1 - toe)))
        rows.append(row)
        colors.append(paint)
    b.rings(rows, colors)


def crown(b, heart, lobes, puffs, paint, seed):
    """A few large rolled lobes carry the form. Small puffs are pressed deep into them
    at `puffs` (direction from the heart, size), mostly along the outline."""
    rng = random.Random(seed)
    core = Sculpture()
    for x, y, z, w, d, h in lobes:
        rot = (rng.uniform(-8, 8), rng.uniform(-10, 10), rng.uniform(0, 360))
        for target in (b, core):
            target.pellet((x, y, z), (w, d, h), paint, rot=rot, segments=20, bands=11, lobes=5,
                          pinch=0.04, taper=0.1, lump=0.016, lump_scale=3.0)
    surface = BVHTree.FromPolygons(core.points, core.faces)
    for direction, size in puffs:
        hit, normal, _, _ = surface.ray_cast(heart + direction * 2, -direction)
        out = (normal + direction).normalized()
        b.pellet(hit - out * size * 0.5, (size, size, size * 0.8), paint, aim=out,
                 segments=12, bands=7, lobes=3, pinch=0.04, lump=0.006, lump_scale=9)
    return surface


def fruit_tree(name, mat, fruit):
    b = Sculpture()
    trunk(b, 0.74, 0.132, 0.09, 0.05, 11)
    # Three limbs fork under the crown; the camera sees them between trunk and leaves.
    for dx, dy, r in ((-0.26, -0.05, 0.06), (0.27, -0.02, 0.064), (0.02, 0.2, 0.05)):
        b.coil([((0.02, 0, 0.56), r * 1.25), ((0.02 + dx * 0.45, dy * 0.45, 0.74), r),
                ((0.02 + dx, dy, 0.92), r * 0.8)], "8E6549", segments=10)
    heart = Vector((0, 0.02, 1.08))

    def leaf(p, n):
        # Sunlit tops are yellower; clay deep in the crown stays a cool olive.
        height = smooth(0.8, 1.5, p.z)
        out = smooth(0.2, 0.52, (p - heart).length)
        color = mix("5B7A3A", "8FA247", (0.3 + 0.7 * out) * (0.45 + 0.55 * height))
        color = mix(color, "C3CC68", 0.6 * height * smooth(-0.1, 0.8, n.z))
        return shade(color, 1 + 0.06 * knead(p, 3.2, 3.1))

    # A broad orchard dome of five rolled lobes: the cap, two cheeks, a front and a back.
    lobes = [
        (-0.01, 0.08, 1.27, 0.43, 0.41, 0.35),
        (-0.37, 0.02, 1.0, 0.37, 0.35, 0.31),
        (0.38, 0.05, 1.04, 0.39, 0.36, 0.33),
        (0.04, -0.29, 0.99, 0.37, 0.31, 0.3),
        (0.0, 0.33, 1.03, 0.37, 0.31, 0.31),
    ]
    # The landmark faces the map camera, which looks along +Y and down. Puffs scallop
    # the circle of directions that camera sees edge-on; three more fill the front creases.
    puffs = []
    for degrees, lean, size in ((-22, 0.06, 0.16), (24, -0.05, 0.14), (58, 0.05, 0.175), (97, -0.04, 0.15),
                                (131, 0.05, 0.17), (166, -0.06, 0.145), (203, 0.05, 0.165)):
        t = math.radians(degrees)
        direction = Vector((math.cos(t), 0.707 * math.sin(t) - 0.707 * lean, 0.707 * math.sin(t) + 0.707 * lean))
        puffs.append((direction.normalized(), size))
    for azimuth, elevation, size in ((-142, 34, 0.125), (-40, 36, 0.115), (-124, -4, 0.13)):
        a, e = math.radians(azimuth), math.radians(elevation)
        puffs.append((Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))), size))
    surface = crown(b, heart, lobes, puffs, leaf, 11)
    # Leaf pairs of a lighter clay are pressed flat onto the crown, not left standing.
    for azimuth, elevation, roll in ((-118, 30, 20), (-66, 62, 100), (-30, 24, -40)):
        a, e = math.radians(azimuth), math.radians(elevation)
        direction = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        hit, normal, _, _ = surface.ray_cast(heart + direction * 2, -direction)
        flat = normal.to_track_quat("Z", "Y").to_matrix()
        for side in (-1, 1):
            turn = flat @ Matrix.Rotation(math.radians(roll + 32 * side), 3, "Z")
            along = turn @ Vector((0, 1, 0))
            b.pellet(hit + along * 0.058 + normal * 0.004, (0.031, 0.066, 0.014),
                     mix("A9BC62", "BECB74", 0.5 + 0.5 * side),
                     rot=tuple(math.degrees(v) for v in turn.to_euler()), segments=8, bands=5, core=0)
    tree_ob = b.finish(name, mat, depth=0.8)
    for i in range(8):
        a = math.radians(-132 + i * 19)
        el = math.radians((12, 43, 2, 38, 7, 50, 18, 35)[i])
        d = Vector(
            (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
        )
        origin = heart + d * 2
        hit, pos, _, _ = tree_ob.ray_cast(origin, -d)
        assert hit
        # Every apple on the tree is the same pressed ball as the one in a pile.
        slot = bpy.data.objects.new(f"apple_{i}", fruit.data)
        bpy.context.collection.objects.link(slot)
        slot.parent = tree_ob
        slot.location = pos + d * 0.05 - Vector((0, 0, 0.068))
    return tree_ob


def stone_paint(seed, light, dark, moss="8E9B63", lichen="BDA862"):
    """Two greys folded in tilted layers, a damp foot, moss and lichen where rain sits."""
    rng = random.Random(seed)
    axis = Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1)).normalized()

    def paint(p, n):
        layer = p.dot(axis) * 6.0 + 1.3 * knead(p, 2.2, seed)
        fold = smooth(0.3, 0.7, abs((layer % 2) - 1))
        color = mix(dark, light, fold)
        color = shade(color, 1 + 0.1 * knead(p, 6, seed + 9))
        cover = smooth(0.45, 0.8, n.z) * smooth(-0.15, 0.35, knead(p, 3.4, seed + 4))
        color = mix(color, moss, 0.8 * cover)
        spot = smooth(0.42, 0.6, knead(p, 7.5, seed + 13)) * smooth(0.1, 0.5, n.z)
        color = mix(color, lichen, 0.7 * spot * (1 - cover))
        return mix(color, "6A625C", 0.55 * smooth(0.07, 0.0, p.z))
    return paint


def stone(b, center, size, seed, light, dark, *, turn=0.0, flats=6, segments=24, bands=13, moss="8E9B63", grow=0.0):
    rng = random.Random(seed)
    press = []
    for i in range(flats):
        a = TAU * (i + rng.uniform(-0.3, 0.3)) / flats * 1.618
        z = rng.uniform(-0.1, 0.9)
        r = math.sqrt(1 - z * z)
        press.append(((r * math.cos(a), r * math.sin(a), z), rng.uniform(0.56, 0.82)))
    b.pellet(center, size, stone_paint(seed, light, dark, moss), rot=(rng.uniform(-8, 8), rng.uniform(-10, 10), turn),
             segments=segments, bands=bands, press=press, lump=0.03 * min(size), lump_scale=1.6 / max(size),
             floor=0.0, core=0.55, moss=grow)


# Cool slate greys: darker than the rocky ground, so a rock field holds at Island.
GREYS = [("B5B1B6", "89858F"), ("A9A9B0", "7B7C88"), ("BEB5B4", "938A8E"), ("A4A7AC", "767C86")]


def rock(name, mat):
    b = Sculpture()
    if name == "rock_a":
        # A boulder of two lumps pressed together, with a smaller stone leaning on it.
        stone(b, (-0.1, 0.06, 0.2), (0.34, 0.3, 0.3), 21, *GREYS[0], turn=15, flats=4, grow=0.8)
        stone(b, (0.2, -0.04, 0.16), (0.27, 0.26, 0.24), 24, *GREYS[2], turn=-30, flats=4, segments=16, bands=9, grow=0.8)
        stone(b, (-0.38, -0.24, 0.09), (0.18, 0.15, 0.13), 22, *GREYS[1], turn=70, segments=14, bands=8, flats=3, grow=0.8)
        stone(b, (0.36, -0.3, 0.045), (0.085, 0.07, 0.06), 23, *GREYS[3], segments=10, bands=6, flats=2)
    elif name == "rock_b":
        # A standing stone, taller than wide, with a cap lump and a low shoulder.
        stone(b, (0, 0, 0.26), (0.27, 0.24, 0.36), 31, *GREYS[1], turn=-20, flats=5, grow=0.8)
        stone(b, (0.03, 0.02, 0.5), (0.2, 0.18, 0.16), 33, *GREYS[3], turn=25, flats=3, segments=16, bands=8, grow=0.8)
        stone(b, (0.28, -0.14, 0.1), (0.19, 0.16, 0.15), 32, *GREYS[0], turn=40, segments=14, bands=8, flats=3, grow=0.8)
    elif name == "rock_c":
        # Two low overlapping ledges and a loose stone.
        stone(b, (-0.05, 0.04, 0.085), (0.43, 0.3, 0.14), 41, *GREYS[2], turn=10, bands=8, flats=4, grow=0.8)
        stone(b, (0.14, -0.1, 0.16), (0.27, 0.21, 0.12), 42, *GREYS[0], turn=-35, segments=16, bands=8, flats=3, grow=0.8)
        stone(b, (-0.38, -0.22, 0.04), (0.08, 0.07, 0.055), 43, *GREYS[3], segments=10, bands=6, flats=2)
    else:
        # A handful of river pebbles in three clays.
        for i, (x, y, w, d, h) in enumerate([(-0.1, 0.02, 0.12, 0.09, 0.062), (0.09, 0.07, 0.085, 0.07, 0.05),
                                              (0.05, -0.1, 0.07, 0.055, 0.04)]):
            stone(b, (x, y, h * 0.6), (w, d, h), 51 + i, *GREYS[(i + 1) % 4], turn=40 * i,
                  segments=12, bands=7, flats=2, moss="A9AEA0")
    ob = b.finish(name, mat)
    # Sculpted at hand size, then enlarged so a rock field holds its place at Island.
    ob.data.transform(Matrix.Scale(1.24, 4))
    return ob


def spring(mat):
    b = Sculpture()
    rng = random.Random(7)
    wide, deep = 0.66, 0.52
    # Damp earth is pressed up around the pool so the stones sit in it, not on the grass.
    rows, colors = [], []
    for scale, z in ((1.3, 0.0), (1.23, 0.02), (1.1, 0.038), (0.9, 0.046)):
        row, paint = [], []
        for k in range(40):
            a = TAU * k / 40
            edge = scale * (1 + (0.05 * math.sin(3 * a + 1) + 0.04 * math.sin(7 * a)) * (scale > 1))
            p = Vector((wide * edge * math.cos(a), deep * edge * math.sin(a), z))
            row.append(p)
            paint.append(mix(mix("7F8A5C", "6C7550", 0.5 + 0.5 * knead(p, 5)), "9CAE74", smooth(1.08, 1.3, scale)))
        rows.append(row)
        colors.append(paint)
    b.rings(rows, colors, separate_base=HI)
    # The water is a glazed sheet, clear at the rim and deep blue-green over the source.
    source = Vector((0.1, 0.1, 0))
    basin = [(1.0, 0.05, "95E0D2"), (0.9, 0.054, "6FD3C8"), (0.72, 0.056, "3FB8B6"),
             (0.5, 0.057, "289AA3"), (0.26, 0.058, "1D8090"), (0.03, 0.058, "187284")]
    b.rings([[(source.x * (1 - r) + 0.94 * wide * r * math.cos(k * TAU / 40),
               source.y * (1 - r) + 0.94 * deep * r * math.sin(k * TAU / 40), z)
              for k in range(40)] for r, z, _ in basin],
            # The far side of the sheet picks up the sky; the near side shows the bed.
            [[mix(color, "D8F2EA", 0.2 * r * smooth(-0.2, 1.0, math.sin(k * TAU / 40))) for k in range(40)]
             for r, _, color in basin], glaze=1.0, separate_base=HI)
    # Ripples: thin rolled rings around the source and one broken arc further out.
    for radius, start, end, width in ((0.085, 0, TAU, 0.011), (0.19, -2.9, 1.5, 0.012), (0.32, -2.2, 0.2, 0.011)):
        steps = 30
        path = []
        for i in range(steps + 1):
            a = start + (end - start) * i / steps
            fade = 1 if end - start >= TAU else math.sin(math.pi * i / steps) ** 0.5
            path.append(((source.x + radius * math.cos(a), source.y + radius * 0.78 * math.sin(a), 0.058),
                         max(0.003, width * fade)))
        b.coil(path, "CDEDE2", segments=6, glaze=1.0, squash=0.45)
    b.pellet((source.x, source.y, 0.057), (0.035, 0.03, 0.012), "DFF3EA", segments=8, bands=4, glaze=1.0)
    # Pale rim stones of uneven size, a few stacked, keep the spring findable from afar.
    pale = [("F6EEDC", "DDD2BD"), ("EDE6D6", "CFC7B6"), ("FBF3E3", "E2D6C0"), ("E6DFCE", "C6BEAD")]
    a = -0.2
    index = 0
    while a < TAU - 0.42:
        size = rng.choice((0.11, 0.13, 0.15, 0.175))
        a += size * 1.45
        light, dark = pale[index % 4]
        centre = Vector((wide * 1.05 * math.cos(a), deep * 1.06 * math.sin(a), 0))
        height = size * rng.uniform(0.55, 0.8)
        stone(b, (centre.x, centre.y, 0.035 + height * 0.5), (size * 0.95, size * 0.74, height), 70 + index,
              light, dark, turn=math.degrees(a) + 90 + rng.uniform(-18, 18), segments=12, bands=7,
              flats=3, moss="D3D6B4")
        if index % 5 == 2:
            stone(b, (centre.x * 1.04, centre.y * 1.04, 0.035 + height + 0.035), (0.075, 0.06, 0.045),
                  90 + index, *pale[(index + 1) % 4], turn=rng.uniform(0, 180), segments=10, bands=6,
                  flats=2, moss="D3D6B4")
        a += size * 1.45 + rng.uniform(0.0, 0.03)
        index += 1
    # Moss cushions between stones, two lily pads and a clump of reeds at the back.
    for i in range(7):
        a = 0.5 + i * 0.93
        r = 1.22 + 0.05 * math.sin(5 * i)
        size = 0.05 + 0.02 * (i % 3)
        b.pellet((wide * r * math.cos(a), deep * r * math.sin(a), 0.04), (size, size * 0.85, size * 0.6),
                 mix("7F9A58", "94A964", (i % 3) / 2), lobes=4, pinch=0.12, segments=10, bands=5)
    for x, y, size, turn in ((-0.27, -0.14, 0.085, 30), (-0.16, -0.24, 0.06, 140)):
        notch = math.radians(turn)
        rim = [Vector((x + size * (0.25 if abs(((k * TAU / 14 - notch + math.pi) % TAU) - math.pi) < 0.3 else 1)
                       * math.cos(k * TAU / 14), y + size * 0.82 * math.sin(k * TAU / 14), 0.0615))
               for k in range(14)]
        b.rings([[Vector((x, y, 0.0585)) + (p - Vector((x, y, 0.0615))) * 1.0 for p in rim], rim,
                 [Vector((x, y, 0.064)) + (p - Vector((x, y, 0.0615))) * 0.4 for p in rim]],
                ["6F9150", "86A55C", "97B368"], glaze=0.25)
    for i, (x, y, height, lean) in enumerate(((-0.44, 0.3, 0.46, -0.05), (-0.36, 0.36, 0.56, 0.02),
                                               (-0.5, 0.2, 0.36, -0.09), (-0.3, 0.42, 0.4, 0.07))):
        b.coil([((x, y, 0.02), 0.015), ((x + lean * 0.5, y, height * 0.55), 0.013),
                ((x + lean, y + 0.01, height), 0.008)], mix("7C9652", "92A85E", i / 3), segments=6)
        if i < 2:
            b.pellet((x + lean * 0.93, y + 0.01, height * 0.9), (0.024, 0.024, 0.07), "7A5A41",
                     segments=8, bands=5, core=0)
    return b.finish("spring", mat)


def foliage(base, deep, light, heart, low, high, reach, seed):
    """Leaf clay: sunlit tops are lighter, pieces deep in the crown stay dark."""
    def paint(p, n):
        height = smooth(low, high, p.z)
        out = smooth(0.4 * reach, reach, (p - heart).length)
        color = mix(deep, base, (0.3 + 0.7 * out) * (0.45 + 0.55 * height))
        color = mix(color, light, 0.6 * height * smooth(-0.1, 0.8, n.z))
        return shade(color, 1 + 0.08 * knead(p, 4.5, seed))
    return paint


def broadleaf(name, mat):
    """An upright woodland crown: a cap over three rolled lobes, with puffs in the creases."""
    b = Sculpture()
    trunk(b, 0.8, 0.105, 0.07, 0.03, 12, segments=14, grooves=6, bark=("7A5A48", "94735C"))
    heart = Vector((0.02, 0, 1.1))
    lobes = [(0.02, 0.01, 1.3, 0.37, 0.36, 0.34), (-0.27, 0.13, 0.99, 0.34, 0.32, 0.3),
             (0.3, 0.1, 1.02, 0.35, 0.32, 0.31), (0.02, -0.3, 0.97, 0.33, 0.31, 0.29)]
    # The tree is turned at random where it stands, so the puffs sit in the creases:
    # three between the lower lobes and three, off centre, where each meets the cap.
    puffs = [(Vector((math.cos(a), math.sin(a), z)).normalized(), size)
             for a, z, size in ((1.5, 0.05, 0.17), (3.7, 0.1, 0.155), (5.65, 0.0, 0.165),
                                (0.77, 0.7, 0.17), (2.29, 0.75, 0.19), (5.11, 0.65, 0.16))]
    crown(b, heart, lobes, puffs, foliage("44714E", "2B4F3F", "7FA662", heart, 0.75, 1.55, 0.5, 12), 12)
    return b.finish(name, mat, depth=0.9)


def skirt(b, z, radius, height, lobes, phase, offset, seed):
    """One tier of a conifer: a cone pressed out to a scalloped, drooping hem."""
    def paint(p, n):
        reach = math.hypot(p.x - offset[0], p.y - offset[1]) / radius
        valley = max(0.0, -math.cos(lobes * math.atan2(p.y - offset[1], p.x - offset[0]) + phase)) ** 2
        color = mix("244C44", "3D7464", smooth(0.15, 0.8, reach))
        color = mix(color, "86AE92", 0.75 * smooth(0.78, 1.08, reach) * (1 - valley))
        color = mix(color, "1F4039", 0.45 * valley * smooth(0.3, 0.9, reach))
        return shade(color, 1 + 0.07 * knead(p, 5, seed))

    segments = (8 if HI else 4) * lobes
    rows = []
    # From the tucked underside out to the hem, then up the cone.
    for r, up, wave in ((0.5, 0.1, 0.05), (1.0, 0.0, 0.17), (0.76, 0.3, 0.1), (0.44, 0.64, 0.04), (0.08, 1.0, 0.0)):
        row = []
        for k in range(segments):
            a = TAU * k / segments
            ripple = math.cos(lobes * a + phase)
            f = radius * r * (1 + wave * ripple)
            row.append((offset[0] + f * math.cos(a), offset[1] + f * math.sin(a),
                        z + height * up - 0.45 * wave * height * ripple))
        rows.append(row)
    b.rings(rows, paint)


def conifer(name, mat):
    """Five stacked skirts on a slim trunk."""
    rng = random.Random(13)
    b = Sculpture()
    trunk(b, 0.52, 0.075, 0.05, 0.0, 13, segments=12, grooves=6, bark=("6F5244", "8A6A57"))
    tiers = [(0.4, 0.5, 0.52, 9), (0.74, 0.42, 0.5, 8), (1.06, 0.335, 0.46, 7), (1.35, 0.25, 0.43, 6), (1.6, 0.165, 0.42, 5)]
    for i, (z, radius, height, lobes) in enumerate(tiers):
        skirt(b, z, radius, height, lobes, rng.uniform(0, TAU),
              (rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015)), 13 + i)
    return b.finish(name, mat)


def cypress(name, mat):
    """A slender flame of upswept scales around a rolled core."""
    rng = random.Random(14)
    b = Sculpture()
    trunk(b, 0.46, 0.085, 0.06, 0.02, 14, segments=12, grooves=6, bark=("80604A", "9A7A5E"))
    heart = Vector((0.01, 0, 1.05))
    leaf = foliage("6F8F4E", "3C5A3A", "B3C474", heart, 0.5, 1.8, 0.4, 14)
    b.pellet((0.01, 0, 1.06), (0.25, 0.24, 0.66), leaf, taper=0.34, segments=14, bands=9)
    count = 17
    for i in range(count):
        t = i / (count - 1)
        a = i * 2.399963 + rng.uniform(-0.2, 0.2)
        out = Vector((math.cos(a), math.sin(a), 0))
        reach = 0.31 * math.sin(math.pi * (0.2 + 0.74 * t)) ** 0.8
        size = 0.2 * (1 - 0.5 * t) * rng.uniform(0.9, 1.1)
        b.pellet(heart + out * reach * 0.6 + Vector((0, 0, -0.5 + 1.08 * t ** 0.9)),
                 (size * 0.8, size * 0.62, size * 1.3), leaf, aim=(out * 0.6 + Vector((0, 0, 1))).normalized(),
                 taper=0.38, segments=10, bands=6, lump=0.005, lump_scale=10)
    b.pellet(heart + Vector((0, 0, 0.74)), (0.06, 0.055, 0.13), "B3C474", taper=0.4, segments=8, bands=5)
    return b.finish(name, mat)


def blade(b, x, y, height, turn, bend, low, high, width=0.02):
    """A grass blade pinched to a point and bent outward."""
    path, colors = [], []
    for i in range(5):
        t = i / 4
        path.append(((x + math.cos(turn) * bend * t * t, y + math.sin(turn) * bend * t * t, height * t - 0.012),
                     width * (1 - 0.85 * t)))
        colors.append(mix(low, high, t))
    b.coil(path, colors, segments=5, squash=0.55)


def cave(mat):
    """A soft mound of pale clay around a deep round mouth, with a few boulders heaped
    against its shoulders. Nothing on it is laid or fitted."""
    rng = random.Random(61)
    b = Sculpture()
    # One skin sweeps from the closed back over the top, round the lip and down the
    # throat, so negative space continues behind the lip at the map pitch.
    profile = [
        (0.05, 1.03, 0.05), (0.76, 0.77, 0.66), (1.17, 0.23, 1.05), (1.18, -0.20, 1.08),
        (0.97, -0.53, 0.93), (0.76, -0.67, 0.77), (0.61, -0.65, 0.64), (0.55, -0.37, 0.52),
        (0.48, -0.08, 0.37), (0.33, 0.14, 0.27), (0.035, 0.28, 0.20),
    ]
    steps, n = (4, 64) if HI else (3, 40)
    throat = [(4.4, None), (5.5, "92806E"), (6.5, "5C4A41"), (8.0, "3A3230"), (9.0, "282322"), (10.0, "1C1919")]

    def clay(p, up):
        # Kneaded pale clay with a damp foot; moss in ragged patches where rain sits.
        color = shade(mix("DDD1C0", "BFB2A1", 0.5 + 0.7 * knead(p, 1.7, 61)), 1 + 0.05 * knead(p, 5, 7))
        color = mix(color, "8F8474", 0.6 * smooth(0.3, 0.0, p.z))
        top = smooth(0.5, 0.92, up) * smooth(-0.15, 0.25, knead(p, 2.2, 17))
        return mix(color, mix("6A8650", "93AA5C", 0.5 + 0.9 * knead(p, 5, 3)),
                   0.85 * smooth(0.3, 0.62, top + 0.4 * knead(p, 6.5, 31)))

    rows, colors = [], []
    for j in range(steps * (len(profile) - 1) + 1):
        i, t = min(j // steps, len(profile) - 2), j / steps
        f = t - i
        ends = [profile[max(i - 1, 0)], profile[i], profile[i + 1], profile[min(i + 2, len(profile) - 1)]]
        # Catmull-Rom through the hand-placed sections.
        w, y, h = (0.5 * (2 * q1 + (q2 - q0) * f + (2 * q0 - 5 * q1 + 4 * q2 - q3) * f * f
                          + (3 * q1 - q0 - 3 * q2 + q3) * f ** 3) for q0, q1, q2, q3 in zip(*ends))
        # The lip leans back, so the mouth opens towards the map camera.
        lean = -0.08 + 0.3 * smooth(3.4, 5.4, t)
        row, paint = [], []
        for k in range(n):
            a = TAU * k / n
            z = math.sin(a)
            point = Vector((w * math.cos(a) + 0.045 * z, y + lean * z, h * z if z > 0 else 0.12 * z - 0.012))
            # The outside is lumpy, as pushed up by hand; the mouth stays round.
            lumps = smooth(5.0, 3.6, t) * max(z, 0) * (0.07 * knead(point, 1.4, 61) + 0.025 * knead(point, 3.6, 9))
            point += Vector((math.cos(a), 0, z)) * lumps
            row.append(point)
            stop = next((index for index, (at, _) in enumerate(throat) if t < at), len(throat))
            if stop == 0:
                paint.append(clay(point, z))
            elif stop == len(throat):
                paint.append(throat[-1][1])
            else:
                (at0, c0), (at1, c1) = throat[stop - 1], throat[stop]
                paint.append(mix(c0 or clay(point, z), c1, (t - at0) / (at1 - at0)))
        rows.append(row)
        colors.append(paint)
    b.rings(rows, colors)
    b.pellet((0, -0.42, 0.036), (0.58, 0.35, 0.068), "463B35", segments=24, core=0)
    shell = BVHTree.FromPolygons(b.points, b.faces)
    # The skin is drawn from one side. A dark ball inside the mound closes the view where
    # the camera would look through the throat's ceiling.
    b.pellet((0, -0.05, 0.08), (0.6, 0.45, 0.6), "171414", segments=20, bands=10, core=0)
    centre = Vector((0, 0.05, 0.25))
    # Boulders rolled against the shoulders and the back, half sunk into the mound; the
    # front and the crown stay bare clay.
    for i, (azimuth, elevation, size) in enumerate((
            (-172, 8, 0.4), (-160, 30, 0.24), (178, 22, 0.19), (-8, 8, 0.33), (-26, 20, 0.2),
            (115, 30, 0.36), (62, 22, 0.24))):
        a, e = math.radians(azimuth), math.radians(elevation)
        direction = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        hit, normal, _, _ = shell.ray_cast(centre + direction * 3, -direction)
        press = [((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1), rng.uniform(0.7, 0.86))]
        for k in range(2):
            turn = TAU * (k + rng.random()) / 2
            press.append(((math.cos(turn), math.sin(turn), rng.uniform(-0.2, 0.3)), rng.uniform(0.72, 0.88)))
        b.pellet(hit + normal * size * 0.22, (size, size * rng.uniform(0.78, 0.95), size * rng.uniform(0.62, 0.78)),
                 stone_paint(60 + i, *GREYS[i % 4]), aim=normal, segments=16, bands=9, press=press,
                 lump=0.014, lump_scale=4, floor=0.0, core=0.5, moss=0.8)
    stone(b, (-1.06, -0.46, 0.13), (0.27, 0.23, 0.21), 91, *GREYS[1], turn=20, segments=16, bands=9, flats=4, grow=0.8)
    stone(b, (1.04, -0.5, 0.1), (0.21, 0.19, 0.16), 92, *GREYS[3], turn=-40, segments=14, bands=8, flats=3, grow=0.8)
    stone(b, (-0.8, -0.8, 0.055), (0.12, 0.1, 0.09), 93, *GREYS[0], segments=10, bands=6, flats=2)
    for x, y, turn in ((-1.22, -0.22, 2.6), (-1.15, -0.3, 1.2), (1.2, -0.3, 0.3), (1.14, -0.22, 5.4)):
        blade(b, x, y, 0.3, turn, 0.13, "6F9455", "A6C06D", width=0.035)
    return b.finish("cave", mat)


def plants(name, flower, mat):
    rng = random.Random(len(name) * 7 + (3 if flower else 0))
    b = Sculpture()
    if name == "moss_clump":
        # Cushions rolled from three greens and pressed down in a patch.
        for x, y, w in [(-0.15, 0.02, 0.15), (0.06, 0.06, 0.18), (0.17, -0.1, 0.12), (-0.04, -0.12, 0.11),
                        (-0.24, -0.1, 0.08), (0.24, 0.09, 0.075)]:
            color = mix("54784F", "7E9C62", rng.random())

            def paint(p, n, color=color):
                return mix(shade(color, 0.86), mix(color, "A9BD72", 0.5), smooth(0.2, 0.95, n.z) * (0.6 + 0.4 * knead(p, 16, 2)))

            b.pellet((x, y, w * 0.1), (w, w * 0.84, w * 0.5), paint, rot=(0, 0, rng.uniform(0, 180)),
                     segments=12, bands=6, lump=0.01, lump_scale=16, floor=0.0, core=0.6)
        for x, y, z in [(0.05, 0.07, 0.092), (0.1, 0.02, 0.085), (-0.14, 0.04, 0.078), (-0.18, -0.01, 0.07), (0.16, -0.09, 0.062)]:
            b.pellet((x, y, z), (0.017, 0.017, 0.014), "C9D08A", segments=6, bands=4, core=0)
        return b.finish(name, mat)
    count = 5 if flower else 8
    for i in range(count):
        turn = TAU * (i + rng.uniform(-0.3, 0.3)) / count
        r = rng.uniform(0.0, 0.03)
        yellow = rng.random() < 0.25
        blade(b, r * math.cos(turn), r * math.sin(turn), rng.uniform(0.1, 0.2) * (0.75 if flower else 1), turn,
              rng.uniform(0.04, 0.1), "587F4A", "B9C56E" if yellow else "98B866")
    if flower:
        heart = "D9A441" if flower == "FAE4C4" else "A8642F"
        for x, y, height, size in ((0.02, -0.02, 0.24, 1.0), (-0.045, 0.03, 0.17, 0.78)):
            b.coil([((x * 0.3, y * 0.3, 0.0), 0.011), ((x * 0.8, y * 0.8, height * 0.6), 0.009), ((x, y, height), 0.009)],
                   "6F9455", segments=5)
            for k in range(5):
                a = k * TAU / 5 + size
                out = Vector((math.cos(a), math.sin(a), 0))
                b.pellet(Vector((x, y, height + 0.008)) + out * 0.034 * size, (0.03 * size, 0.022 * size, 0.009 * size),
                         lambda p, n, c=Vector((x, y, 0)): mix(mix(flower, heart, 0.35), flower, smooth(0.012, 0.04, (Vector((p.x, p.y, 0)) - c).length)),
                         aim=(out * 0.5 + Vector((0, 0, 1))).normalized(), rot=(0, 0, 0), segments=8, bands=4, core=0)
            b.pellet((x, y, height + 0.016), (0.017 * size, 0.017 * size, 0.013 * size), heart, segments=8, bands=4, core=0)
        b.coil([((0.0, 0.0, 0.0), 0.009), ((0.03, 0.035, 0.1), 0.008)], "6F9455", segments=5)
        b.pellet((0.032, 0.038, 0.112), (0.014, 0.014, 0.02), mix(flower, "6F9455", 0.35), segments=6, bands=4, core=0)
    return b.finish(name, mat)


def fan_shell(b, centre, size, turn, light, dark):
    """A fluted bivalve: ribs fan out from the hinge and growth bands cross them."""
    c, s = math.cos(turn), math.sin(turn)
    rows, colors = [], []
    for i in range(9):
        t = i / 8
        row, paint = [], []
        for j in range(25):
            a = -1.02 + 2.04 * j / 24
            rib = (1 + math.cos(6 * TAU * j / 24)) * 0.5
            radius = size * (0.1 + t * (1 + 0.052 * rib))
            x, y = radius * math.sin(a), radius * math.cos(a) - 0.6 * size
            row.append((centre[0] + c * x - s * y, centre[1] + s * x + c * y,
                        size * (0.048 + 0.21 * math.sin(t * math.pi) + 0.072 * rib * t)))
            band = 0.5 + 0.5 * math.cos(TAU * 2.6 * t * t)
            paint.append(mix(mix(dark, light, 0.25 + 0.75 * rib * (0.4 + 0.6 * t)), dark, 0.3 * band * t))
        rows.append(row)
        colors.append(paint)
    # The underside closes the fan across its two outer edges.
    b.rings([row + [(x, y, 0.003) for x, y, _ in reversed(row)] for row in rows],
            [paint + [dark] * len(paint) for paint in colors])
    hinge = (centre[0] + s * 0.56 * size, centre[1] - c * 0.56 * size, 0.045 * size + 0.01)
    b.pellet(hinge, (0.13 * size, 0.09 * size, 0.07 * size), dark, rot=(0, 0, math.degrees(turn)), segments=8, bands=4, core=0)


def coast_props(mat):
    # Two shells and a tide-worn fork, each small enough to sit inside one tile.
    shell = Sculpture()
    fan_shell(shell, (0, 0, 0), 0.25, 0.0, "F3D9BD", "C58E73")
    fan_shell(shell, (0.2, -0.16, 0), 0.12, 2.2, "EBC9B6", "A9788A")
    shell.pellet((-0.2, -0.2, 0.02), (0.045, 0.04, 0.028), "B9B0A2", segments=8, bands=5, floor=0.0, core=0)

    wood = Sculpture()

    def grain(p, n):
        # Bleached wood: long streaks, pale broken ends.
        streak = knead(Vector((p.x * 1.5, p.y * 34, p.z * 34)), 1.0, 5.0)
        color = mix("9E8369", "CDB89A", 0.5 + 0.5 * streak)
        color = mix(color, "DDCDB0", smooth(0.27, 0.34, abs(p.x)))
        return mix(color, "8A735E", 0.5 * smooth(0.03, 0.0, p.z))

    wood.coil([((-0.33, -0.03, 0.045), 0.03), ((-0.3, -0.028, 0.047), 0.05), ((-0.13, 0.003, 0.052), 0.058),
               ((0.02, 0.03, 0.046), 0.051), ((0.18, 0.013, 0.044), 0.045), ((0.31, -0.024, 0.036), 0.032),
               ((0.335, -0.027, 0.035), 0.018)], grain, segments=12, squash=0.82)
    wood.coil([((0.0, 0.03, 0.046), 0.036), ((0.08, 0.1, 0.05), 0.032), ((0.17, 0.165, 0.05), 0.026),
               ((0.2, 0.185, 0.05), 0.014)], grain, segments=8, squash=0.85)
    wood.coil([((-0.16, 0.0, 0.06), 0.026), ((-0.19, -0.06, 0.07), 0.02), ((-0.2, -0.085, 0.072), 0.012)],
              grain, segments=6)
    wood.pellet((0.1, 0.02, 0.085), (0.024, 0.02, 0.012), "86705C", segments=8, bands=4, core=0)
    return [shell.finish("coast_shell", mat), wood.finish("coast_wood", mat)]


def level(source, suffix, ratio):
    # Collapse after the pigment bake so the far silhouette keeps the studio gradients.
    ob = source.copy()
    ob.data = source.data.copy()
    ob.name = source.name + suffix
    bpy.context.collection.objects.link(ob)
    if HI:
        store_normals(ob.data)
    modifier = ob.modifiers.new("Distance level", "DECIMATE")
    modifier.ratio = ratio
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    ob.data.validate()
    if HI:
        restore_normals(ob.data)
    return ob


def embolden(ob):
    """At island distance the pool is one saturated turquoise, as plain as a map symbol.
    A full glaze would mirror the sky there and wash the colour out."""
    colors = ob.data.color_attributes["Pigment"].data
    for item, wet in zip(colors, ob.data.attributes["_glaze"].data):
        if wet.value > 0.5:
            item.color = (*mix(tuple(item.color)[:3], "17A3B4", 0.8), 1)
            wet.value = 0.35


# Share of the sculpted triangles kept at Mid (`_mid`) and at Island (`_map`). The first
# matching prefix applies; a landmark without a Mid share is drawn in full there.
LEVELS = {"tree_fruit": (0.35, 0.22), "apple": (None, 0.2), "cave": (None, 0.16), "spring": (None, 0.2),
          "tree_": (0.3, 0.06), "tuft": (0.5, 0.1), "rock_": (0.4, 0.13), "pebble": (0.5, 0.12),
          "moss_": (0.45, 0.12), "coast_": (0.45, 0.12)}


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = clay_material()
    fruit = apple("apple", mat)
    roots = [
        fruit,
        fruit_tree("tree_fruit", mat, fruit),
        broadleaf("tree_round_a", mat),
        conifer("tree_pine_a", mat),
        cypress("tree_pine_b", mat),
        cave(mat),
    ]
    for name in ("rock_a", "rock_b", "rock_c", "pebble"):
        roots.append(rock(name, mat))
    roots.append(spring(mat))
    for name, flower in [
        ("tuft", None),
        ("tuft_flower_w", "FAE4C4"),
        ("tuft_flower_y", "E8B452"),
        ("moss_clump", None),
    ]:
        roots.append(plants(name, flower, mat))
    roots.extend(coast_props(mat))
    for ob in roots:
        mid, far = next(shares for prefix, shares in LEVELS.items() if ob.name.startswith(prefix))
        if HI and ob.name == "tree_fruit":
            mid, far = 0.46, 0.19
        if mid:
            level(ob, "_mid", mid)
        far = level(ob, "_map", far)
        if ob.name == "spring":
            embolden(far)

    flask = Sculpture()
    flask.pellet((0, 0, 0.12), (0.12, 0.075, 0.13), "648C92")
    flask.pellet((0, 0, 0.246), (0.043, 0.041, 0.031), "AC855C")
    flask.finish("canteen", mat)
    pile = bpy.data.objects.new("ground_pile", None)
    bpy.context.collection.objects.link(pile)
    for i, (x, y) in enumerate([(-0.09, -0.05), (0.075, -0.04), (0, 0.085)]):
        slot = bpy.data.objects.new(f"pile_slot_{i}", None)
        bpy.context.collection.objects.link(slot)
        slot.parent = pile
        slot.location = (x, y, 0)

    path = Path(sys.argv[sys.argv.index("--") + 1])
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True,
                              export_attributes=True)


if __name__ == "__main__":
    build()
