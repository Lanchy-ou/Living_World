"""Scatter of the landform kit: trees, bushes, rocks and plants in seeded variants, for
temperate land and for land under snow.

Every sculpt is a clay Sculpture of the props kit (pellets, coils, baked occlusion) with its
origin at ground contact. A variant is drawn from a random generator seeded by its node
name, so a rebuild gives the same shapes."""

import importlib.util
import math
import random
from pathlib import Path

from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

from clay import TAU, UP, Sculpture, knead, mix, shade, smooth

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


#: Bush clays per variant: (base, deep, light); the third bears berries.
BUSH = {"a": ("5C8A4A", "35582F", "9CBB6C"), "b": ("4B7A50", "2C4E3A", "86AE74"), "c": ("6A8E42", "405C2C", "AEC06A")}


def bush(node, variant):
    """A low crown with no trunk: lobes rolled on the ground with puffs pressed in."""
    rng = random.Random(node)
    base, deep, light = BUSH[variant]
    b = Sculpture()
    heart = Vector((0, 0, 0.15))
    lobes = [(rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0.2, 0.19, 0.18, 0.17)]
    count, start = rng.choice((3, 4)), rng.uniform(0, TAU)
    for i in range(count):
        a = start + TAU * i / count + rng.uniform(-0.3, 0.3)
        reach, r = rng.uniform(0.13, 0.17), rng.uniform(0.14, 0.17)
        lobes.append((reach * math.cos(a), reach * math.sin(a), r * 0.8, r, r * 0.94, r * 0.86))
    puffs = []
    for i in range(5):
        a = start + TAU * (i + 0.5) / 5
        puffs.append((Vector((math.cos(a), math.sin(a), rng.uniform(0.1, 0.9))).normalized(), rng.uniform(0.07, 0.095)))
    crown(b, heart, lobes, puffs, leaves(base, deep, light, heart, 0.02, 0.36, 0.3, rng.randrange(100)), rng,
          segments=12, bands=7, lump=0.01)
    if variant == "c":
        for i in range(9):
            x, y, z, w, _, h = lobes[i % len(lobes)]
            out = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.1, 1))).normalized()
            b.pellet(Vector((x, y, z)) + Vector((out.x * w, out.y * w, out.z * h)), (0.024, 0.024, 0.022),
                     rng.choice(("B5403A", "C9584A")), segments=6, bands=4, core=0)
    return b


#: Tall grass clays per variant: (foot, tip).
TALLGRASS = {"a": ("4F7A46", "A2BE6A"), "b": ("5E8448", "C3C778"), "c": ("476F4A", "8FB070")}


def tallgrass(node, variant):
    """A clump of broad blades, tallest in the middle and bent outward; one variant has
    gone to seed."""
    rng = random.Random(node)
    foot, tip = TALLGRASS[variant]
    b = Sculpture()
    for i in range(rng.choice((13, 14, 15))):
        a, r = rng.uniform(0, TAU), 0.2 * math.sqrt(rng.random())
        height = rng.uniform(0.32, 0.54) * (1 - 0.45 * r / 0.2)
        props.blade(b, r * math.cos(a), r * math.sin(a), height, a + rng.uniform(-0.7, 0.7), rng.uniform(0.07, 0.2),
                    foot, tip, width=0.046)
    if variant == "b":
        for i in range(4):
            a, r = rng.uniform(0, TAU), rng.uniform(0.02, 0.1)
            x, y, height = r * math.cos(a), r * math.sin(a), rng.uniform(0.5, 0.6)
            top = Vector((x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), height))
            b.coil([((x, y, -0.01), 0.012), ((x + 0.02 * math.cos(a), y + 0.02 * math.sin(a), height * 0.6), 0.01),
                    (tuple(top), 0.009)], "9AAE62", segments=5)
            b.pellet(top, (0.028, 0.028, 0.07), "D8C58A", aim=(0.3 * math.cos(a), 0.3 * math.sin(a), 1),
                     segments=6, bands=4, lobes=3, pinch=0.15, core=0)
    return b


def log(node, variant):
    """A fallen trunk: scored bark, pale cut ends, moss where rain sits. One variant bears
    mushrooms, one lies broken in two."""
    rng = random.Random(node)
    b = Sculpture()
    bark, wood, seed = ("6E5444", "8C6E59"), ("DCC29A", "B4905F"), rng.randrange(1000)
    segments = 12

    def piece(centre, turn, length, radius):
        along = Vector((math.cos(turn), math.sin(turn), 0))
        across = UP.cross(along)

        def ring(place, r):
            return [centre + along * place + (across * math.cos(TAU * k / segments) + UP * math.sin(TAU * k / segments))
                    * r * (1 + 0.06 * math.sin(3 * TAU * k / segments + seed)) for k in range(segments)]

        def skin(row, place):
            out = []
            for k, q in enumerate(row):
                angle = TAU * k / segments
                clay = mix(*bark, 0.5 + 0.5 * knead(q, 5, seed))
                score = max(0.0, math.sin(5 * angle + 9 * place + 1.4 * math.sin(14 * place))) ** 5
                clay = mix(clay, shade(bark[0], 0.62), 0.75 * score)
                moss = smooth(0.35, 0.9, math.sin(angle)) * smooth(-0.25, 0.35, knead(q, 3.4, seed + 4))
                out.append(mix(clay, "7F9A58", 0.8 * moss))
            return out
        rows = [ring(-0.5 * length, radius * 0.2), ring(-0.5 * length, radius * 0.84)]
        colors = [[wood[1]] * segments, [wood[0]] * segments]
        for i in range(6):
            place = (i / 5 - 0.5) * length
            rows.append(ring(place, radius * (1 - 0.1 * i / 5)))
            colors.append(skin(rows[-1], place))
        rows += [ring(0.5 * length, radius * 0.9 * 0.84), ring(0.5 * length, radius * 0.9 * 0.2)]
        colors += [[wood[0]] * segments, [wood[1]] * segments]
        b.rings(rows, colors)
        return along, across

    radius, turn = rng.uniform(0.105, 0.125), rng.uniform(0, TAU)
    if variant == "c":
        along, across = piece(Vector((0, 0, radius * 0.9)) - Vector((math.cos(turn), math.sin(turn), 0)) * 0.14,
                              turn, 0.4, radius)
        piece(Vector((0, 0, radius * 0.8)) + along * 0.27 + across * 0.07, turn + 0.5, 0.26, radius * 0.9)
    else:
        along, across = piece(Vector((0, 0, radius * 0.9)), turn, rng.uniform(0.62, 0.76), radius)
    # The stub of a branch.
    foot = Vector((0, 0, radius * 1.6)) + along * rng.uniform(-0.12, 0.05)
    side = rng.choice((-1, 1))
    b.coil([(tuple(foot - UP * 0.03), 0.03), (tuple(foot + across * side * 0.05 + UP * 0.07), 0.022)], bark[1], segments=6)
    if variant == "b":
        for i in range(3):
            place = along * rng.uniform(-0.2, 0.22) - across * side * radius * rng.uniform(0.5, 0.9)
            at = Vector((place.x, place.y, radius * rng.uniform(1.3, 1.6)))
            size = rng.uniform(0.03, 0.042)
            b.coil([(tuple(at - UP * 0.02), 0.012), (tuple(at + UP * 0.03), 0.01)], "EADFC8", segments=5)
            b.pellet(at + UP * 0.04, (size, size, size * 0.55), rng.choice(("C8704A", "D9B36A")), segments=8, bands=4, core=0)
    return b


def rocks(node, variant):
    """A handful of small stones, the size a foot would kick."""
    rng = random.Random(node)
    b = Sculpture()
    seed = rng.randrange(1000)
    placed = []
    for i in range(rng.choice((4, 5, 6))):
        size = rng.uniform(0.08, 0.15)
        for _ in range(20):
            a, r = rng.uniform(0, TAU), rng.uniform(0.0, 0.32)
            x, y = r * math.cos(a), r * math.sin(a)
            if all(math.hypot(x - px, y - py) > 0.75 * (size + other) for px, py, other in placed):
                break
        placed.append((x, y, size))
        props.stone(b, (x, y, size * 0.42), (size, size * rng.uniform(0.75, 0.9), size * rng.uniform(0.6, 0.75)), seed + i,
                    *props.GREYS[rng.randrange(4)], turn=rng.uniform(0, 360), flats=3, segments=10, bands=6, grow=0.5)
    return b


def reeds(node, variant):
    """Reeds by the water: thin stalks with brown heads among long leaves."""
    rng = random.Random(node)
    b = Sculpture()
    tall = 0.8 if variant == "c" else 1.0
    for i in range(rng.choice((7, 8, 9))):
        a, r = rng.uniform(0, TAU), 0.19 * math.sqrt(rng.random())
        x, y = r * math.cos(a), r * math.sin(a)
        height = rng.uniform(0.4, 0.62) * tall
        lean = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0)) + Vector((x, y, 0)) * 0.25
        top = Vector((x, y, height)) + lean
        b.coil([((x, y, -0.01), 0.013), (tuple(Vector((x, y, height * 0.55)) + lean * 0.4), 0.011), (tuple(top), 0.009)],
               ["6F8F52", "8FA862", "A9B870"], segments=5)
        if i % 3 != 2:
            b.pellet(top - (top - Vector((x, y, 0))).normalized() * 0.03, (0.024, 0.024, 0.07),
                     rng.choice(("6B4A35", "7A553B")), aim=top - Vector((x, y, height * 0.3)), segments=6, bands=5, core=0)
    for i in range(5):
        a, r = rng.uniform(0, TAU), rng.uniform(0.04, 0.2)
        props.blade(b, r * math.cos(a), r * math.sin(a), rng.uniform(0.26, 0.42) * tall, a + rng.uniform(-0.5, 0.5),
                    rng.uniform(0.05, 0.14), "5F8650", "A5BC72", width=0.028)
    return b


SNOW = ("D3DEEA", "F5F7F8")


def snow_clay(seed=0):
    """Snow: lit tops near white, sides and folds a cold blue grey."""
    def paint(p, n):
        return shade(mix(*SNOW, smooth(-0.25, 0.65, n.z)), 1 + 0.03 * knead(p, 5, seed))
    return paint


def mound(b, rng, radius, height, x=0.0, y=0.0):
    """A low heap of snow at a foot."""
    b.pellet((x, y, 0.0), (radius, radius * rng.uniform(0.8, 0.95), height), snow_clay(rng.randrange(100)),
             rot=(0, 0, rng.uniform(0, 360)), segments=12, bands=6, lobes=5, pinch=0.07, lump=0.006, lump_scale=6,
             floor=0.0, core=0.6)


SNOWCONIFER = {
    "a": ("244C44", "3D7464", "86AE92", "1F4039"), "b": ("2A4A3A", "416D52", "8CAA7E", "213A30"),
    "c": ("223F44", "36636A", "7FA2A0", "1C353A"), "small_a": ("2C5546", "46806A", "93B898", "244539"),
}


def snowconifer(node, variant):
    """A conifer under snow: every tier carries a white load that slumps over its hem in
    scallops, and the needles show dark beneath."""
    rng = random.Random(node)
    small = variant.startswith("small")
    size = 0.62 if small else rng.uniform(0.95, 1.1)
    b = Sculpture()
    props.trunk(b, 0.5 * size, 0.07 * size, 0.046 * size, 0.0, rng.randrange(1000),
                segments=10, grooves=5, bark=("5F473C", "7A5E4E"))
    green = needles(*SNOWCONIFER[variant], rng.randrange(100))
    seed = rng.randrange(100)
    tiers = 4 if small else rng.choice((5, 5, 6))
    for i in range(tiers):
        t = i / (tiers - 1)
        z = (0.38 + 1.22 * t ** 0.95) * size
        radius = (0.5 - 0.34 * t) * size * rng.uniform(0.94, 1.06)
        height = (0.52 - 0.1 * t) * size

        def laden(radius, lobes, phase, offset, z=z, height=height):
            under = green(radius, lobes, phase, offset)

            def paint(p, n):
                reach = math.hypot(p.x - offset[0], p.y - offset[1]) / radius
                # The load lies on the upper side and reaches the hem on the scallops' backs.
                back = math.cos(lobes * math.atan2(p.y - offset[1], p.x - offset[0]) + phase)
                load = smooth(0.08, 0.3, (p.z - z) / height + 0.1 * back + 0.06 * knead(p, 4, seed))
                white = mix(SNOW[0], SNOW[1], smooth(1.0, 0.3, reach))
                return mix(under(p, n), white, 0.96 * load)
            return paint
        skirt(b, z, radius, height, max(5, 9 - i), rng.uniform(0, TAU),
              (rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015)), laden)
    b.pellet((0, 0, 1.99 * size), (0.045 * size, 0.045 * size, 0.06 * size), snow_clay(seed), segments=8, bands=5,
             core=0)
    mound(b, rng, 0.2 * size, 0.05 * size)
    return b


def wintertree(node, variant):
    """A bare broadleaf in winter: forking boughs with snow lying along their tops."""
    rng = random.Random(node)
    size = rng.uniform(0.9, 1.05)
    bark, seed = ("54433B", "74605A"), rng.randrange(1000)
    b = Sculpture()
    lean = rng.uniform(-0.05, 0.05)
    height = 0.6 * size
    props.trunk(b, height, 0.085 * size, 0.052 * size, lean, seed, segments=10, grooves=5, bark=bark)

    def paint(p, n):
        clay = mix(*bark, 0.5 + 0.5 * knead(p, 6, seed))
        return mix(clay, SNOW[1], 0.95 * smooth(0.3, 0.7, n.z))

    def bough(start, direction, length, radius, forks):
        bend = Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.25))
        middle = start + direction * length * 0.5
        end = middle + (direction + bend).normalized() * length * 0.5
        b.coil([(tuple(start), radius), (tuple(middle), radius * 0.8), (tuple(end), radius * 0.55)], paint, segments=6)
        if not forks:
            return
        tilt = direction.orthogonal().normalized()
        for sign in (-1, 1):
            turned = direction.copy()
            turned.rotate(Quaternion(tilt, sign * math.radians(rng.uniform(24, 40))))
            turned.rotate(Quaternion(direction, rng.uniform(0, TAU)))
            bough(end, (turned + UP * 0.25).normalized(), length * rng.uniform(0.62, 0.78), radius * 0.6, forks - 1)

    top = Vector((lean * height * height + 0.02 * math.sin(7 * height), 0, height - 0.03))
    count, start = (3 if variant == "a" else 4), rng.uniform(0, TAU)
    for i in range(count):
        a = start + TAU * i / count + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), rng.uniform(0.9, 1.4))).normalized()
        bough(top, out, rng.uniform(0.34, 0.42) * size, 0.04 * size, 2)
    bough(top, Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 1)).normalized(), 0.36 * size, 0.042 * size, 1)
    mound(b, rng, 0.2 * size, 0.045 * size)
    return b


def snowboulder(node, variant):
    """A boulder with a cap of snow, snow in its hollows and a drift at its foot."""
    rng = random.Random(node)
    b = Sculpture()
    seed = rng.randrange(1000)
    width = rng.uniform(0.3, 0.36)
    tall = width * rng.uniform(0.75, 0.95)
    props.stone(b, (0, 0, width * 0.62), (width, width * rng.uniform(0.8, 0.92), tall), seed,
                *props.GREYS[rng.randrange(4)], turn=rng.uniform(0, 360), flats=4, segments=20, bands=11, moss=SNOW[1])
    a = rng.uniform(0, TAU)
    s = width * rng.uniform(0.55, 0.72)
    props.stone(b, (math.cos(a) * width * 0.85, math.sin(a) * width * 0.85, s * 0.5), (s, s * 0.86, s * 0.8), seed + 1,
                *props.GREYS[rng.randrange(4)], turn=rng.uniform(0, 360), flats=3, segments=16, bands=9, moss=SNOW[1])
    b.pellet((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), width * 0.62 + tall * 0.78),
             (width * 0.78, width * 0.68, tall * 0.34), snow_clay(seed), rot=(rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(0, 360)),
             segments=14, bands=7, lobes=5, pinch=0.1, taper=-0.25, lump=0.008, lump_scale=5, core=0.5)
    b.pellet((math.cos(a) * width * 0.85, math.sin(a) * width * 0.85, s * 0.5 + s * 0.66), (s * 0.7, s * 0.62, s * 0.3),
             snow_clay(seed + 1), rot=(0, 0, rng.uniform(0, 360)), segments=10, bands=5, lobes=4, pinch=0.1, core=0.5)
    mound(b, rng, width * 0.9, 0.05, -math.cos(a) * width * 0.7, -math.sin(a) * width * 0.7)
    return b


def icerocks(node, variant):
    """Shards of ice pushed up on end: pale, glazed, with frosted tips."""
    rng = random.Random(node)
    b = Sculpture()
    seed = rng.randrange(100)

    def ice(p, n):
        color = mix("8CC3DA", "C4E4EE", smooth(0.02, 0.3, p.z) * (0.6 + 0.4 * knead(p, 5, seed)))
        return mix(color, "F2F8FA", 0.7 * smooth(0.5, 0.9, n.z))
    placed = []
    for i in range(rng.choice((3, 4, 5))):
        width = rng.uniform(0.09, 0.14) * (1.3 if i == 0 else 1)
        for _ in range(20):
            a, r = rng.uniform(0, TAU), rng.uniform(0.0, 0.28)
            x, y = r * math.cos(a), r * math.sin(a)
            if all(math.hypot(x - px, y - py) > 0.8 * (width + other) for px, py, other in placed):
                break
        placed.append((x, y, width))
        height = width * rng.uniform(1.5, 2.4)
        press = [((math.cos(TAU * k / 3 + i), math.sin(TAU * k / 3 + i), rng.uniform(-0.2, 0.3)), rng.uniform(0.45, 0.6))
                 for k in range(3)]
        b.pellet((x, y, height * 0.55), (width, width * rng.uniform(0.6, 0.8), height), ice,
                 rot=(rng.uniform(-16, 16), rng.uniform(-16, 16), rng.uniform(0, 360)), segments=8, bands=6, taper=0.45,
                 press=press, floor=0.0, glaze=0.8, core=0.5)
    return b


#: Dry grass clays per variant: (foot, tip).
DRYGRASS = {"a": ("9A7F4C", "DCCB8E"), "b": ("A58A55", "E6D7A0"), "c": ("8C7448", "CDBB80")}


def drygrass(node, variant):
    """Last year's grass standing through a heap of snow."""
    rng = random.Random(node)
    foot, tip = DRYGRASS[variant]
    b = Sculpture()
    mound(b, rng, 0.25, 0.06)
    for i in range(rng.choice((11, 12, 13))):
        a, r = rng.uniform(0, TAU), 0.15 * math.sqrt(rng.random())
        props.blade(b, r * math.cos(a), r * math.sin(a), rng.uniform(0.24, 0.46), a + rng.uniform(-0.8, 0.8),
                    rng.uniform(0.06, 0.2), foot, tip, width=0.04)
    if variant == "b":
        for i in range(3):
            a, r = rng.uniform(0, TAU), rng.uniform(0.02, 0.08)
            x, y, height = r * math.cos(a), r * math.sin(a), rng.uniform(0.42, 0.5)
            top = Vector((x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), height))
            b.coil([((x, y, 0.0), 0.011), (tuple(top), 0.009)], "B49A62", segments=5)
            b.pellet(top, (0.026, 0.026, 0.065), "D9C48C", aim=(0.3 * math.cos(a), 0.3 * math.sin(a), 1),
                     segments=6, bands=4, lobes=3, pinch=0.15, core=0)
    return b


SCULPTS = {"broadleaf": broadleaf, "conifer": conifer, "boulder": boulder, "flowers": flowers, "bush": bush,
           "tallgrass": tallgrass, "log": log, "rocks": rocks, "reeds": reeds, "snowconifer": snowconifer,
           "wintertree": wintertree, "snowboulder": snowboulder, "icerocks": icerocks, "drygrass": drygrass}
