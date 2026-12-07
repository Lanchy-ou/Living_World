"""Sculpt the clay specimens, bake local occlusion and export them as one GLB."""

import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import TAU, Sculpture, clay_material, knead, mix, shade, smooth  # noqa: E402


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


def trunk(b, height, base, top, lean, seed):
    """A stout rolled trunk: root toes pressed out at the foot, bark scored with a tool."""
    rng = random.Random(seed)
    phase = rng.uniform(0, TAU)
    toes = [0.75 + 0.5 * rng.random() for _ in range(5)]
    segments = 30
    rows, colors = [], []
    for z in (-0.03, 0.0, 0.025, 0.06, 0.11, 0.18, 0.27, 0.38, 0.5, 0.62, height):
        t = max(z, 0) / height
        radius = base + (top - base) * smooth(0, 1, t) ** 0.8
        flare = math.exp(-max(z, 0) / 0.075)
        row, paint = [], []
        for k in range(segments):
            a = TAU * k / segments
            toe = max(0.0, math.cos(5 * a + phase)) ** 1.6 * toes[int((5 * a + phase) / TAU + 0.5) % 5]
            score = max(0.0, math.sin(10 * a + 4.2 * z + 1.3 * math.sin(5 * z + 2 * a))) ** 5
            r = radius * (1 + flare * (0.25 + 0.85 * toe)) * (1 - 0.085 * score * (1 - 0.6 * flare))
            p = Vector((lean * z * z + 0.02 * math.sin(7 * z) + r * math.cos(a), r * math.sin(a), z))
            row.append(p)
            bark = mix("8E6549", "A9805F", 0.5 + 0.5 * knead(p, 5, seed))
            paint.append(mix(mix(bark, "5E4233", 0.75 * score), "7B6A4E", 0.5 * flare * (1 - toe)))
        rows.append(row)
        colors.append(paint)
    b.rings(rows, colors)


def fruit_tree(name, mat):
    rng = random.Random(11)
    b = Sculpture()
    trunk(b, 0.74, 0.132, 0.09, 0.05, 11)
    # Three limbs fork under the crown; the camera sees them between trunk and leaves.
    for dx, dy, r in ((-0.26, -0.05, 0.06), (0.27, -0.02, 0.064), (0.02, 0.2, 0.05)):
        b.coil([((0.02, 0, 0.56), r * 1.25), ((0.02 + dx * 0.45, dy * 0.45, 0.74), r),
                ((0.02 + dx, dy, 0.92), r * 0.8)], "8E6549", segments=10)
    # A broad orchard dome: five main lobes, then smaller puffs pressed over them.
    lobes = [
        (-0.31, 0.03, 0.99, 0.35, 0.33, 0.29),
        (0.32, 0.05, 1.04, 0.37, 0.35, 0.32),
        (-0.02, 0.10, 1.25, 0.40, 0.38, 0.33),
        (0.05, -0.25, 0.99, 0.36, 0.30, 0.29),
        (0.00, 0.30, 1.02, 0.36, 0.30, 0.30),
    ]
    heart = Vector((0, 0.02, 1.08))

    def leaf(base_color):
        def paint(p, n):
            # Sunlit tops are yellower; pieces deep in the crown stay a cool olive.
            height = smooth(0.8, 1.5, p.z)
            out = smooth(0.2, 0.52, (p - heart).length)
            color = mix("4F6E36", base_color, (0.3 + 0.7 * out) * (0.45 + 0.55 * height))
            color = mix(color, "C3CC68", 0.6 * height * smooth(-0.1, 0.8, n.z))
            return shade(color, 1 + 0.08 * knead(p, 4.5, 3.1))
        return paint

    core = Sculpture()
    for x, y, z, w, d, h in lobes:
        for target in (b, core):
            target.pellet((x, y, z), (w, d, h), leaf("8FA247"), rot=(0, rng.uniform(-10, 10), 0),
                          segments=16, bands=9, lobes=5, pinch=0.05, taper=0.12)
    surface = BVHTree.FromPolygons(core.points, core.faces)
    sizes = (0.2, 0.125, 0.165, 0.105, 0.235, 0.14, 0.18, 0.115)
    greens = ("93A548", "879C45", "9DAB4E", "7F9643", "A3B055")
    for i, direction in enumerate(fibonacci(30, -0.38, 0.98)):
        direction = (direction + 0.12 * Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0))).normalized()
        hit, normal, _, _ = surface.ray_cast(heart + direction * 2, -direction)
        size = sizes[i % len(sizes)] * rng.uniform(0.9, 1.1)
        out = (normal + direction).normalized()
        b.pellet(hit - out * size * 0.34, (size, size, size * 0.82), leaf(greens[i % len(greens)]),
                 aim=out, segments=12, bands=7, lobes=3, pinch=0.04, lump=0.006, lump_scale=9)
    # Leaf sprigs pinched from a lighter clay break the outline in a few places.
    for azimuth, elevation in ((-150, 22), (-70, 58), (-12, 16), (60, 50)):
        a, e = math.radians(azimuth), math.radians(elevation)
        direction = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        hit, normal, _, _ = surface.ray_cast(heart + direction * 2, -direction)
        side = direction.cross(Vector((0, 0, 1))).normalized()
        for turn in (-0.8, 0.75):
            tip = (direction * 0.55 + side * turn + Vector((0, 0, 0.3))).normalized()
            b.pellet(hit + direction * 0.085 + tip * 0.05, (0.026, 0.046, 0.085),
                     mix("AEC066", "C2CD78", 0.5 + 0.6 * turn), aim=tip, taper=0.3,
                     segments=8, bands=6, core=0)
    tree_ob = b.finish(name, mat)
    for i in range(8):
        a = math.radians(-132 + i * 19)
        el = math.radians((12, 43, 2, 38, 7, 50, 18, 35)[i])
        d = Vector(
            (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
        )
        origin = heart + d * 2
        hit, pos, _, _ = tree_ob.ray_cast(origin, -d)
        assert hit
        fruit = apple(f"apple_{i}", mat)
        fruit.parent = tree_ob
        fruit.location = pos + d * 0.05 - Vector((0, 0, 0.068))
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


def stone(b, center, size, seed, light, dark, *, turn=0.0, flats=6, segments=24, bands=13, moss="8E9B63"):
    rng = random.Random(seed)
    press = []
    for i in range(flats):
        a = TAU * (i + rng.uniform(-0.3, 0.3)) / flats * 1.618
        z = rng.uniform(-0.1, 0.9)
        r = math.sqrt(1 - z * z)
        press.append(((r * math.cos(a), r * math.sin(a), z), rng.uniform(0.56, 0.82)))
    b.pellet(center, size, stone_paint(seed, light, dark, moss), rot=(rng.uniform(-8, 8), rng.uniform(-10, 10), turn),
             segments=segments, bands=bands, press=press, lump=0.03 * min(size), lump_scale=1.6 / max(size),
             floor=0.0, core=0.55)


GREYS = [("C2B8AC", "958D86"), ("B3ADA6", "858487"), ("CDBFAE", "A39686"), ("ADADA8", "7F8384")]


def cushions(b, seed, count, around, reach, size=0.05):
    """Moss cushions rolled from a brighter green and pressed onto a rock."""
    rng = random.Random(seed)
    surface = BVHTree.FromPolygons(b.points, b.faces)
    for _ in range(count):
        a, z = rng.uniform(0, TAU), rng.uniform(0.2, 0.95)
        r = math.sqrt(1 - z * z)
        direction = Vector((r * math.cos(a), r * math.sin(a), z))
        hit, normal, _, _ = surface.ray_cast(Vector(around) + direction * reach, -direction)
        w = size * rng.uniform(0.75, 1.35)
        b.pellet(hit - normal * w * 0.12, (w, w * 0.85, w * 0.5), mix("7C9753", "9BAF66", rng.random()),
                 aim=normal, segments=10, bands=5, lump=0.006, lump_scale=14, core=0)


def rock(name, mat):
    b = Sculpture()
    if name == "rock_a":
        # A boulder of two lumps pressed together, with a smaller stone leaning on it.
        stone(b, (-0.1, 0.06, 0.2), (0.34, 0.3, 0.3), 21, *GREYS[0], turn=15, flats=4)
        stone(b, (0.2, -0.04, 0.16), (0.27, 0.26, 0.24), 24, *GREYS[2], turn=-30, flats=4, segments=16, bands=9)
        stone(b, (-0.38, -0.24, 0.09), (0.18, 0.15, 0.13), 22, *GREYS[1], turn=70, segments=14, bands=8, flats=3)
        stone(b, (0.36, -0.3, 0.045), (0.085, 0.07, 0.06), 23, *GREYS[3], segments=10, bands=6, flats=2)
        cushions(b, 25, 4, (0, 0, 0.2), 1.2)
    elif name == "rock_b":
        # A standing stone, taller than wide, with a cap lump and a low shoulder.
        stone(b, (0, 0, 0.26), (0.27, 0.24, 0.36), 31, *GREYS[1], turn=-20, flats=5)
        stone(b, (0.03, 0.02, 0.5), (0.2, 0.18, 0.16), 33, *GREYS[3], turn=25, flats=3, segments=16, bands=8)
        stone(b, (0.28, -0.14, 0.1), (0.19, 0.16, 0.15), 32, *GREYS[0], turn=40, segments=14, bands=8, flats=3)
        cushions(b, 35, 4, (0, 0, 0.3), 1.2)
    elif name == "rock_c":
        # Two low overlapping ledges and a loose stone.
        stone(b, (-0.05, 0.04, 0.085), (0.43, 0.3, 0.14), 41, *GREYS[2], turn=10, bands=8, flats=4)
        stone(b, (0.14, -0.1, 0.16), (0.27, 0.21, 0.12), 42, *GREYS[0], turn=-35, segments=16, bands=8, flats=3)
        stone(b, (-0.38, -0.22, 0.04), (0.08, 0.07, 0.055), 43, *GREYS[3], segments=10, bands=6, flats=2)
        cushions(b, 45, 4, (0, 0, 0.1), 1.2)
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
    b.rings(rows, colors)
    # The water is a glazed sheet, clear at the rim and deep blue-green over the source.
    source = Vector((0.1, 0.1, 0))
    basin = [(1.0, 0.05, "95E0D2"), (0.9, 0.054, "6FD3C8"), (0.72, 0.056, "3FB8B6"),
             (0.5, 0.057, "289AA3"), (0.26, 0.058, "1D8090"), (0.03, 0.058, "187284")]
    b.rings([[(source.x * (1 - r) + 0.94 * wide * r * math.cos(k * TAU / 40),
               source.y * (1 - r) + 0.94 * deep * r * math.sin(k * TAU / 40), z)
              for k in range(40)] for r, z, _ in basin],
            # The far side of the sheet picks up the sky; the near side shows the bed.
            [[mix(color, "D8F2EA", 0.2 * r * smooth(-0.2, 1.0, math.sin(k * TAU / 40))) for k in range(40)]
             for r, _, color in basin], glaze=1.0)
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
    return b.finish(name, mat, 1)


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
        fruit_tree("tree_fruit", mat),
        tree("tree_round_a", mat, 12, "round"),
        tree("tree_pine_a", mat, 13, "juniper"),
        tree("tree_pine_b", mat, 14, "pear"),
        cave(mat),
    ]
    for name in ("rock_a", "rock_b", "rock_c", "pebble"):
        roots.append(rock(name, mat))
    roots.extend([apple("apple", mat), spring(mat)])
    for name, flower in [
        ("tuft", None),
        ("tuft_flower_w", "FAE4C4"),
        ("tuft_flower_y", "E8B452"),
        ("moss_clump", None),
    ]:
        roots.append(plants(name, flower, mat))
    roots.extend(coast_props(mat))
    ratios = {"tree_": 0.055, "tuft": 0.075, "rock_": 0.13, "pebble": 0.1,
              "moss_": 0.16, "coast_": 0.18}
    for ob in roots:
        if ob.name != "tree_fruit":
            for prefix, ratio in ratios.items():
                if ob.name.startswith(prefix):
                    map_mesh(ob, ratio)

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
