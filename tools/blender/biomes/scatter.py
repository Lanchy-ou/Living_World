"""Scatter of the landform kit: trees, bushes, rocks and plants in seeded variants.

Every sculpt is a clay Sculpture of the props kit (pellets, coils, baked occlusion) with its
origin at ground contact. A variant is drawn from a random generator seeded by its node
name, so a rebuild gives the same shapes."""

import importlib.util
import math
import random
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from clay import TAU, Sculpture, knead, mix, shade, smooth

_spec = importlib.util.spec_from_file_location(
    "props_sculpt", Path(__file__).resolve().parents[1] / "props" / "sculpt.py")
props = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(props)


def leaves(base, deep, light, heart, low, high, reach, seed):
    """Leaf clay: sunlit tops are lighter, clay deep in the crown stays dark."""
    def paint(p, n):
        height = smooth(low, high, p.z)
        out = smooth(0.4 * reach, reach, (p - heart).length)
        color = mix(deep, base, (0.3 + 0.7 * out) * (0.45 + 0.55 * height))
        color = mix(color, light, 0.6 * height * smooth(-0.1, 0.8, n.z))
        return shade(color, 1 + 0.08 * knead(p, 4.5, seed))
    return paint


def crown(b, heart, lobes, puffs, paint, rng, *, segments=14, bands=8, lump=0.016):
    """Rolled lobes carry the form; small puffs are pressed into them along the outline."""
    core = Sculpture()
    for x, y, z, w, d, h in lobes:
        rot = (rng.uniform(-8, 8), rng.uniform(-10, 10), rng.uniform(0, 360))
        for target in (b, core):
            target.pellet((x, y, z), (w, d, h), paint, rot=rot, segments=segments, bands=bands, lobes=5,
                          pinch=0.04, taper=0.1, lump=lump, lump_scale=3.0)
    surface = BVHTree.FromPolygons(core.points, core.faces)
    for direction, size in puffs:
        hit, normal, _, _ = surface.ray_cast(heart + direction * 3, -direction)
        if hit is None:
            continue
        out = (normal + direction).normalized()
        b.pellet(hit - out * size * 0.5, (size, size, size * 0.8), paint, aim=out,
                 segments=10, bands=6, lobes=3, pinch=0.04, lump=0.005, lump_scale=9)


#: Broadleaf clays per variant: (base, deep, light) leaf and bark.
BROADLEAF = {
    "a": (("44714E", "2B4F3F", "7FA662"), ("7A5A48", "94735C")),
    "b": (("5E8444", "37552F", "9DB46A"), ("806150", "9C7B62")),
    "c": (("3F6B52", "274A3E", "78A36F"), ("6F5446", "8B6C58")),
    "small_a": (("6B9149", "3E5E34", "A9C071"), ("846654", "A08066")),
    "small_b": (("557E4C", "33533A", "8EB06A"), ("7A5C4A", "96765E")),
}


def broadleaf(node, variant):
    rng = random.Random(node)
    size = 0.66 if variant.startswith("small") else rng.uniform(0.92, 1.06)
    (base, deep, light), bark = BROADLEAF[variant]
    b = Sculpture()
    lean = rng.uniform(-0.04, 0.04)
    props.trunk(b, 0.78 * size, 0.1 * size, 0.065 * size, lean, rng.randrange(1000),
                segments=12, grooves=6, bark=bark)
    heart = Vector((lean * 0.6, 0, 1.08 * size))
    # A cap over three or four lower lobes set round the heart at seeded angles.
    lobes = [(heart.x + rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), heart.z + 0.2 * size,
              0.36 * size, 0.35 * size, 0.33 * size)]
    count = 3 if variant in ("a", "small_a") else 4
    start = rng.uniform(0, TAU)
    for i in range(count):
        a = start + TAU * i / count + rng.uniform(-0.3, 0.3)
        reach = rng.uniform(0.26, 0.32) * size
        r = rng.uniform(0.29, 0.34) * size
        lobes.append((heart.x + reach * math.cos(a), reach * math.sin(a), heart.z - rng.uniform(0.04, 0.12) * size,
                      r, r * 0.94, r * 0.9))
    puffs = []
    for i in range(5):
        a = start + TAU * (i + 0.5) / 5
        z = rng.uniform(-0.05, 0.75)
        puffs.append((Vector((math.cos(a), math.sin(a), z)).normalized(), rng.uniform(0.13, 0.17) * size))
    paint = leaves(base, deep, light, heart, 0.7 * size, 1.5 * size, 0.5 * size, rng.randrange(100))
    crown(b, heart, lobes, puffs, paint, rng, lump=0.016 * size)
    return b


def skirt(b, z, radius, height, lobes, phase, offset, paint):
    """One tier of a conifer: a cone pressed out to a scalloped, drooping hem."""
    segments = 4 * lobes
    rows = []
    for r, up, wave in ((0.5, 0.1, 0.05), (1.0, 0.0, 0.17), (0.76, 0.3, 0.1), (0.44, 0.64, 0.04), (0.08, 1.0, 0.0)):
        row = []
        for k in range(segments):
            a = TAU * k / segments
            ripple = math.cos(lobes * a + phase)
            f = radius * r * (1 + wave * ripple)
            row.append((offset[0] + f * math.cos(a), offset[1] + f * math.sin(a),
                        z + height * up - 0.45 * wave * height * ripple))
        rows.append(row)
    b.rings(rows, paint(radius, lobes, phase, offset))


def needles(dark, mid, tip, valley, seed):
    """Needle clay of a tier: dark inside, lighter towards the hem, darker in the folds."""
    def tier(radius, lobes, phase, offset):
        def paint(p, n):
            reach = math.hypot(p.x - offset[0], p.y - offset[1]) / radius
            fold = max(0.0, -math.cos(lobes * math.atan2(p.y - offset[1], p.x - offset[0]) + phase)) ** 2
            color = mix(dark, mid, smooth(0.15, 0.8, reach))
            color = mix(color, tip, 0.75 * smooth(0.78, 1.08, reach) * (1 - fold))
            color = mix(color, valley, 0.45 * fold * smooth(0.3, 0.9, reach))
            return shade(color, 1 + 0.07 * knead(p, 5, seed))
        return paint
    return tier


CONIFER = {
    "a": ("244C44", "3D7464", "86AE92", "1F4039"),
    "b": ("2A4A3A", "416D52", "8CAA7E", "213A30"),
    "c": ("223F44", "36636A", "7FA2A0", "1C353A"),
    "small_a": ("2C5546", "46806A", "93B898", "244539"),
    "small_b": ("27483E", "3F6C59", "8AAB8C", "203B33"),
}


def conifer(node, variant):
    rng = random.Random(node)
    small = variant.startswith("small")
    size = 0.62 if small else rng.uniform(0.95, 1.12)
    b = Sculpture()
    props.trunk(b, 0.5 * size, 0.07 * size, 0.046 * size, 0.0, rng.randrange(1000),
                segments=10, grooves=5, bark=("6F5244", "8A6A57"))
    paint = needles(*CONIFER[variant], rng.randrange(100))
    tiers = 4 if small else rng.choice((5, 5, 6))
    for i in range(tiers):
        t = i / (tiers - 1)
        z = (0.38 + 1.22 * t ** 0.95) * size
        radius = (0.5 - 0.34 * t) * size * rng.uniform(0.94, 1.06)
        skirt(b, z, radius, (0.52 - 0.1 * t) * size, max(5, 9 - i), rng.uniform(0, TAU),
              (rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015)), paint)
    return b


def boulder(node, variant):
    """Two or three stones pressed together, with a loose one at the foot."""
    rng = random.Random(node)
    b = Sculpture()
    greys = props.GREYS
    seed = rng.randrange(1000)
    width = rng.uniform(0.3, 0.36)
    props.stone(b, (0, 0, width * 0.62), (width, width * rng.uniform(0.8, 0.92), width * rng.uniform(0.75, 0.95)),
                seed, *greys[rng.randrange(4)], turn=rng.uniform(0, 360), flats=4, segments=20, bands=11, grow=0.8)
    for i in range(rng.choice((1, 2))):
        a = rng.uniform(0, TAU)
        s = width * rng.uniform(0.55, 0.75)
        props.stone(b, (math.cos(a) * width * 0.85, math.sin(a) * width * 0.85, s * 0.5),
                    (s, s * 0.86, s * 0.8), seed + 1 + i, *greys[rng.randrange(4)], turn=rng.uniform(0, 360),
                    flats=3, segments=16, bands=9, grow=0.8)
    a = rng.uniform(0, TAU)
    props.stone(b, (math.cos(a) * width * 1.25, math.sin(a) * width * 1.25, 0.04), (0.08, 0.065, 0.055),
                seed + 9, *greys[rng.randrange(4)], segments=10, bands=6, flats=2)
    return b


#: Petal clays of a flower patch per variant; every bloom has a warm heart.
PETALS = {"a": ("F6EBD2", "F6EBD2", "EBC95E"), "b": ("EBC95E", "F0D680", "F6EBD2"), "c": ("DDA3B0", "E8BCC4", "F6EBD2")}


def flowers(node, variant):
    """A loose patch of blooms on short stems among a few blades, about half a tile wide.
    The blooms are large for their stems, as a child would model them, so the patch still
    reads as flowers at the Mid stop."""
    rng = random.Random(node)
    b = Sculpture()
    for i in range(rng.choice((6, 7, 8))):
        a, r = rng.uniform(0, TAU), 0.3 * math.sqrt(rng.random())
        x, y = r * math.cos(a), r * math.sin(a)
        height = rng.uniform(0.09, 0.17)
        lean = (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02))
        top = Vector((x + lean[0], y + lean[1], height))
        b.coil([((x, y, -0.01), 0.011), ((x + lean[0] * 0.6, y + lean[1] * 0.6, height * 0.6), 0.009), (tuple(top), 0.009)],
               "6F9455", segments=5)
        petal = rng.choice(PETALS[variant])
        size = rng.uniform(0.04, 0.052)
        b.pellet(top + Vector((0, 0, 0.006)), (size, size, size * 0.3), petal, rot=(rng.uniform(-14, 14), rng.uniform(-14, 14), 0),
                 lobes=5, pinch=0.22, segments=10, bands=4, core=0)
        b.pellet(top + Vector((0, 0, 0.016)), (size * 0.38, size * 0.38, size * 0.3),
                 "D9A441" if petal != "EBC95E" else "B4743A", segments=6, bands=3, core=0)
    for i in range(5):
        a, r = rng.uniform(0, TAU), rng.uniform(0.05, 0.3)
        props.blade(b, r * math.cos(a), r * math.sin(a), rng.uniform(0.07, 0.13), rng.uniform(0, TAU),
                    rng.uniform(0.03, 0.07), "587F4A", "98B866")
    return b


SCULPTS = {"broadleaf": broadleaf, "conifer": conifer, "boulder": boulder, "flowers": flowers}
