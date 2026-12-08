"""The twelve portable things of starter-v1 (starter-content-v0.1 §5.4), each sculpted
lying on the ground at its own origin. Blender axes: Z up, the map camera looks along +Y,
so -Y is the side an observer sees."""

import math
import random

from mathutils import Vector

from kit import TAU, Sculpture, arc, cord, glaze_since, knead, mix, shade, smooth, turned

# Pigments shared with the deposits, so a thing looks the same in the hand, on the
# ground and in the place it was taken from.
STONE = [("D6CDBD", "A89E8F"), ("C9C1B4", "9B9388"), ("DDD3C1", "B3A896")]
RAW_CLAY = ("AD6C49", "8C5337")
FIRED_CLAY = ("E6AB7A", "D29262")
STRAW = ("93894E", "E6CF86", "D9BA6A")
BARK = ("8F6E50", "AB8763")
VINE = ("8E9A45", "B0B95C")
LEAF = ("4F7F3C", "78A44E")


def cobble(b, centre, size, seed, pair, *, turn=0.0, flats=3, segments=12, bands=7, floor=0.0):
    """A hand stone: a rolled ovoid with a few thumb flats, in two folded warm greys.
    It carries no moss, which keeps it apart from the slate boulders of the island."""
    rng = random.Random(seed)
    light, dark = pair
    axis = Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1)).normalized()
    press = []
    for i in range(flats):
        a = TAU * (i + rng.uniform(-0.3, 0.3)) / flats * 1.618
        z = rng.uniform(-0.1, 0.9)
        r = math.sqrt(1 - z * z)
        press.append(((r * math.cos(a), r * math.sin(a), z), rng.uniform(0.6, 0.84)))

    def paint(p, n):
        layer = p.dot(axis) * 9.0 + 1.3 * knead(p, 3.0, seed)
        color = mix(dark, light, smooth(0.3, 0.7, abs((layer % 2) - 1)))
        color = shade(color, 1 + 0.08 * knead(p, 9, seed + 9))
        return mix(color, "857B70", 0.5 * smooth(0.035, 0.0, p.z - centre[2] + size[2]))

    b.pellet(centre, size, paint, rot=(rng.uniform(-8, 8), rng.uniform(-10, 10), turn), segments=segments,
             bands=bands, press=press, lump=0.03 * min(size), lump_scale=1.6 / max(size), floor=floor, core=0.55)


def stone():
    b = Sculpture()
    cobble(b, (0, 0, 0.052), (0.088, 0.072, 0.06), 301, STONE[0], turn=20, segments=14, bands=8)
    return b


def flint_paint(seed):
    """Flint: a blue-black glassy body under patches of chalky white rind."""
    def rind(p):
        return smooth(0.0, 0.22, knead(p, 11, seed) + 0.25 * knead(p, 27, seed + 5))

    def paint(p, n):
        body = mix("20232B", "3A4050", 0.5 + 0.5 * knead(p, 16, seed + 3))
        return mix(body, "E8E3D4", 0.92 * rind(p))
    return paint, lambda p: 0.6 * (1 - rind(p))


def nodule(b, centre, scale, seed, turn=0.0):
    """A knobbly flint nodule: one lobed lump with two knobs pressed on."""
    rng = random.Random(seed)
    paint, wet = flint_paint(seed)
    start = len(b.points)
    c = Vector(centre)
    s = scale
    b.pellet(c + Vector((0, 0, 0.046 * s)), (0.078 * s, 0.06 * s, 0.05 * s), paint, rot=(rng.uniform(-10, 10), 0, turn),
             segments=14, bands=8, lobes=3, pinch=0.16, lump=0.007 * s, lump_scale=9 / s, floor=c.z, core=0.6)
    for k in range(2):
        a = math.radians(turn) + 2.4 * k + rng.uniform(-0.4, 0.4)
        out = Vector((math.cos(a), math.sin(a), 0))
        size = (0.036 - 0.008 * k) * s
        b.pellet(c + out * 0.06 * s + Vector((0, 0, (0.04 + 0.02 * k) * s)), (size, size * 0.85, size * 0.8), paint,
                 rot=(0, 0, math.degrees(a)), segments=10, bands=6, lobes=3, pinch=0.1, floor=c.z, core=0.6)
    glaze_since(b, start, wet)


def flint_nodule():
    b = Sculpture()
    nodule(b, (0, 0, 0), 1.0, 311, turn=15)
    return b


def flake(b, centre, length, aim, seed, *, thick=0.011):
    """A struck flake: a thin glassy leaf, pointed at one end, with ripples spreading
    from the butt and a strip of rind left on it."""
    c, aim = Vector(centre), Vector(aim).normalized()

    def paint(p, n):
        along = (p - c).dot(aim) / length
        ripple = 0.5 + 0.5 * math.cos(46 * (p - c + aim * length).length / max(length, 1e-6) * 0.5)
        color = mix("262932", "5C6377", 0.55 * ripple * smooth(-0.9, 0.4, along))
        return mix(color, "E8E3D4", 0.9 * smooth(-0.62, -0.86, along))

    start = len(b.points)
    b.pellet(c, (length * 0.52, thick, length), paint, aim=aim, segments=12, bands=8, taper=0.55, core=0)
    glaze_since(b, start, lambda p: 0.7 * smooth(-0.86, -0.6, (p - c).dot(aim) / length))


def sharp_flake():
    b = Sculpture()
    flake(b, (0, 0, 0.012), 0.066, (1, 0.25, 0.04), 321)
    return b


def stick(b, points, radius, seed, *, bark=BARK, segments=8, ends=True):
    """A dry branch through hand-placed points: streaked bark and pale snapped ends."""
    path = arc(points, 3)
    first, last = path[0], path[-1]
    reach = (last - first).length

    def paint(p, n):
        streak = knead(Vector((p.x * 3, p.y * 3, p.z * 30)), 1.0, seed) + 0.6 * knead(p, 22, seed + 2)
        color = mix(bark[0], bark[1], 0.5 + 0.5 * streak)
        end = min((p - first).length, (p - last).length)
        return mix(color, "E2CDA4", 0.9 * smooth(0.035, 0.012, end)) if ends else color

    count = len(path)
    b.coil([(p, radius[0] + (radius[1] - radius[0]) * i / (count - 1)) for i, p in enumerate(path)],
           paint, segments=segments)
    return reach


def branch_into(b, seed=331):
    stick(b, [(-0.26, -0.01, 0.026), (-0.1, 0.012, 0.025), (0.08, -0.008, 0.022), (0.26, 0.02, 0.019)],
          (0.026, 0.016), seed)
    stick(b, [(0.02, 0.0, 0.023), (0.1, 0.06, 0.022), (0.19, 0.1, 0.02)], (0.015, 0.009), seed + 1, segments=6)
    stick(b, [(-0.14, 0.004, 0.026), (-0.17, -0.05, 0.026), (-0.19, -0.075, 0.024)], (0.013, 0.008), seed + 2,
          segments=6)
    b.pellet((-0.05, 0.004, 0.044), (0.02, 0.016, 0.01), "7A5C42", segments=8, bands=4, core=0)


def branch():
    b = Sculpture()
    branch_into(b)
    return b


def leaf(b, at, out, size, seed):
    """A vine leaf: a flat heart of green clay, lighter along its midrib."""
    at, out = Vector(at), Vector(out).normalized()

    def paint(p, n):
        return mix(LEAF[0], LEAF[1], 0.5 + 0.5 * knead(p, 18, seed))

    b.pellet(at + out * size * 0.8, (size * 0.72, size, size * 0.17), paint,
             aim=(Vector((0, 0, 1)) + out * 0.35).normalized(), rot=(0, 0, 0), segments=8, bands=3,
             lobes=2, pinch=0.16, core=0)


def vine_paint(seed):
    def paint(p, n):
        color = mix(VINE[0], VINE[1], 0.5 + 0.5 * knead(p, 9, seed))
        return mix(color, "7A6A3C", 0.5 * smooth(0.15, 0.5, knead(p, 4, seed + 7)))
    return paint


def vine():
    """One length of vine, loosely looped as it was pulled down, with its leaves on."""
    b = Sculpture()
    points = []
    for i in range(25):
        t = i / 24
        a = -0.6 + 1.7 * TAU * t
        r = 0.075 + 0.05 * t
        points.append((r * math.cos(a) - 0.01, 0.84 * r * math.sin(a), 0.014 + 0.018 * (0.5 + 0.5 * math.sin(a * 0.5 + 1))))
    points += [(0.2, -0.08, 0.012), (0.27, -0.12, 0.011), (0.3, -0.105, 0.011)]
    path = arc(points, 2)
    b.coil([(p, 0.0135 - 0.005 * i / (len(path) - 1)) for i, p in enumerate(path)], vine_paint(341), segments=6)
    for k, i in enumerate((5, 15, 26, 37, 50)):
        p = path[i]
        out = Vector((p.x, p.y, 0)).normalized() * (1 if k % 2 else -0.6) + Vector((0.3, -0.4, 0))
        leaf(b, p + Vector((0, 0, 0.012)), out, 0.036, 341 + k)
    return b


def straw(b, root, tip, lift, seed, *, width=0.0085):
    """One dry stalk from root to tip, bowed up by `lift`."""
    root, tip = Vector(root), Vector(tip)
    path, colors = [], []
    for i in range(5):
        t = i / 4
        p = root.lerp(tip, t) + Vector((0, 0, lift * math.sin(math.pi * t)))
        path.append((p, width * (1 - 0.6 * t)))
        colors.append(mix(STRAW[0], STRAW[2] if seed % 3 == 0 else STRAW[1], smooth(0.0, 0.7, t)))
    b.coil(path, colors, segments=5, squash=0.6)


def grass_tuft():
    """A handful of dry grass: stalks gathered at the root end, fanning at the ears."""
    rng = random.Random(351)
    b = Sculpture()
    for i in range(13):
        row, layer = i % 5, i // 5
        spread = (i - 6) / 6
        root = (-0.13 + rng.uniform(-0.012, 0.012), 0.012 * spread + rng.uniform(-0.004, 0.004), 0.01 + 0.011 * layer)
        tip = (0.13 + rng.uniform(-0.025, 0.02), 0.075 * spread + rng.uniform(-0.008, 0.008),
               0.008 + 0.008 * layer + 0.004 * (row % 2))
        straw(b, root, tip, 0.004 + 0.006 * layer, 351 + i)
    return b


def hank(light, dark, strand, turns, seed, *, fray=None, pitch=0.03):
    """Cord wound into a hank and laid down, with one end crossing it."""
    rng = random.Random(seed)
    b = Sculpture()
    steps = int(turns * 16)
    path = []
    for i in range(steps + 1):
        t = i / steps
        a = TAU * turns * t
        r = 0.074 + 0.006 * math.sin(a * 0.37 + 1) + 0.005 * (i % 16) / 16
        path.append(((r * math.cos(a), 0.86 * r * math.sin(a), strand * 0.95 + strand * 0.55 * turns * t), strand))
    cord(b, path, light, dark, pitch=pitch)
    # The free end crosses the hank and lies on the ground beside it.
    last = Vector(path[-1][0])
    tail = arc([last, (0.05, -0.02, last.z + strand * 0.9), (-0.03, -0.085, strand * 1.6), (-0.07, -0.13, strand * 0.9)], 4)
    cord(b, [(p, strand * (1 - 0.15 * i / (len(tail) - 1))) for i, p in enumerate(tail)], light, dark, pitch=pitch)
    if fray:
        end = tail[-1]
        for k in range(4):
            a = -2.2 + 0.35 * k + rng.uniform(-0.1, 0.1)
            tip = end + Vector((math.cos(a), math.sin(a), 0)) * 0.035
            b.coil([(end, 0.005), (tip, 0.002)], fray, segments=5, squash=0.6)
    return b


def cord_grass():
    return hank("E9D58F", "B79C55", 0.0105, 3.2, 361, fray="F0E0A8", pitch=0.026)


def cord_vine():
    return hank("6C6C3A", "3C4025", 0.015, 2.3, 362, pitch=0.042)


def clay_lump_into(b, centre, scale, seed, turn=0.0):
    rng = random.Random(seed)
    c, s = Vector(centre), scale

    def paint(p, n):
        return shade(mix(RAW_CLAY[0], RAW_CLAY[1], 0.5 + 0.6 * knead(p, 7, seed)), 1 + 0.06 * knead(p, 20, seed + 1))

    press = [((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 1), 0.72),
             ((math.cos(1.0 + seed), math.sin(1.0 + seed), 0.3), 0.74)]
    b.pellet(c + Vector((0, 0, 0.046 * s)), (0.082 * s, 0.07 * s, 0.054 * s), paint, rot=(0, 0, turn), segments=14,
             bands=8, press=press, lump=0.006 * s, lump_scale=6 / s, floor=c.z, glaze=0.22, core=0.6)


def clay_lump():
    b = Sculpture()
    clay_lump_into(b, (0, 0, 0), 1.0, 371, turn=25)
    return b


# One small pot, from the foot up the outside, over the lip and down to the inner floor.
# It is plain and small: the world gives it a single serving (§5.4, capacity 1).
POT = [(0.044, 0.0), (0.06, 0.008), (0.08, 0.04), (0.088, 0.075), (0.08, 0.108), (0.062, 0.132), (0.058, 0.148),
       (0.068, 0.162), (0.066, 0.17), (0.056, 0.166), (0.05, 0.146), (0.068, 0.1), (0.07, 0.06), (0.05, 0.03),
       (0.02, 0.022), (0.004, 0.021)]


def pot(fired):
    """The same pot before and after the fire. Unfired it is dark, damp clay that still
    shows the coils it was built from; fired it is pale, even terracotta with a smoke
    cloud on one side."""
    b = Sculpture()
    segments, inside = 20, 9  # profile rows from `inside` on face the hollow

    def raw(p, n):
        coil = 0.5 + 0.5 * math.cos(TAU * p.z / 0.021)
        color = mix(RAW_CLAY[1], RAW_CLAY[0], 0.25 + 0.3 * knead(p, 8, 381))
        return shade(color, 0.86 - 0.16 * smooth(0.55, 1.0, coil))

    def baked(p, n):
        color = mix(FIRED_CLAY[0], FIRED_CLAY[1], 0.5 + 0.5 * knead(p, 5, 382))
        cloud = smooth(0.2, 0.75, n.dot(Vector((0.75, -0.55, 0.1)))) * smooth(-0.3, 0.3, knead(p, 6, 383))
        color = mix(color, "6B5A52", 0.55 * cloud)
        return mix(color, "C4875C", 0.5 * smooth(0.155, 0.168, p.z))

    start = len(b.points)
    turned(b, POT, baked if fired else raw, segments=segments)
    for i in range(start, len(b.points)):
        p, ring = b.points[i], (i - start) // segments
        if ring >= inside:
            # The hollow is in its own shadow, darker towards the floor.
            b.colors[i] = mix(b.colors[i], "5E4034" if fired else "3F281C", 0.55 + 0.35 * smooth(0.15, 0.03, p.z))
        elif not fired:
            # Hand-built: the wall wanders a little and the coils stand out as ridges.
            out = Vector((p.x, p.y, 0)).normalized()
            b.points[i] = p + out * (0.0022 * math.cos(TAU * p.z / 0.021) + 0.003 * knead(p, 9, 384))
    return b


def unfired_pot():
    return pot(False)


def clay_pot():
    return pot(True)


def stone_axe():
    """A flint flake set across the end of a branch and lashed on with grass cord."""
    b = Sculpture()
    stick(b, [(-0.21, 0.0, 0.02), (-0.06, 0.008, 0.02), (0.08, -0.004, 0.021), (0.2, 0.0, 0.022)], (0.019, 0.017), 391)
    flake(b, (0.155, -0.012, 0.022), 0.074, (0.06, -1, 0.0), 392, thick=0.014)
    # The lashing crosses the head on both sides of the handle.
    path = []
    for i in range(41):
        t = i / 40
        a = TAU * 5 * t
        path.append(((0.118 + 0.074 * t, -0.004 + 0.023 * math.cos(a), 0.022 + 0.023 * math.sin(a)), 0.0058))
    cord(b, path, "E9D58F", "B79C55", pitch=0.02, segments=6)
    return b


def rotten_fruit():
    """Fruit after the rot (§5.6 `fruit_rots`): the island's apple, shrunk and sagging,
    brown and dull, with soft patches of pale mould. The fresh apple of props.glb is
    untouched."""
    b = Sculpture()
    centre, radii = Vector((0, 0, 0.056)), (0.088, 0.085, 0.062)

    def skin(p, n):
        color = mix("6A4429", "86592F", 0.5 + 0.5 * knead(p, 7, 401))
        return mix(color, "35241D", 0.8 * smooth(-0.1, 0.3, knead(p, 4.5, 402)))

    # The apple's own ball, let down on its foot and leaning.
    b.pellet(centre, radii, skin, rot=(8, 6, 0), lobes=5, pinch=0.05, taper=-0.1, segments=18, bands=10, floor=0.0)
    b.pellet((0.007, -0.005, 0.112), (0.026, 0.026, 0.01), "35241D", segments=8, bands=4)
    b.coil([((0.007, -0.005, 0.108), 0.007), ((0.013, -0.005, 0.124), 0.006), ((0.03, 0.0, 0.13), 0.005)], "3A2A20",
           segments=6)
    for azimuth, elevation, size in ((-70, 36, 0.021), (-100, 58, 0.014), (-38, 20, 0.013), (160, 48, 0.019),
                                     (15, 22, 0.017), (-150, 14, 0.015)):
        a, e = math.radians(azimuth), math.radians(elevation)
        out = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        at = centre + Vector((out.x * radii[0], out.y * radii[1], out.z * radii[2])) * 0.9
        b.pellet(at, (size, size * 0.85, size * 0.4), lambda p, n, at=at, size=size: mix(
            "D3DAC2", "8C9A76", smooth(0.3 * size, 1.1 * size, (p - at).length)), aim=out, segments=8, bands=4, core=0)
    return b


#: Item name to its sculpt.
SCULPTS = {
    "stone": stone, "flint_nodule": flint_nodule, "sharp_flake": sharp_flake, "branch": branch, "vine": vine,
    "grass_tuft": grass_tuft, "cord_grass": cord_grass, "cord_vine": cord_vine, "clay_lump": clay_lump,
    "unfired_pot": unfired_pot, "clay_pot": clay_pot, "stone_axe": stone_axe, "rotten_fruit": rotten_fruit,
}

#: Where up to three of an item lie in a pile: (x, y, z, turn in degrees, tilt about X and Y).
COMPACT = [(-0.09, -0.05, 0, 0, (0, 0)), (0.08, -0.035, 0, 130, (0, 0)), (0.0, 0.09, 0, 250, (0, 0))]
PILES = {
    "branch": [(0.0, -0.05, 0, 6, (0, 0)), (0.02, 0.06, 0, -13, (0, 0)), (-0.01, 0.0, 0.036, 34, (0, 3))],
    "vine": [(-0.07, -0.03, 0, 0, (0, 0)), (0.09, 0.02, 0.012, 150, (0, 0)), (0.0, 0.08, 0.024, 260, (0, 0))],
    "grass_tuft": [(0.0, -0.06, 0, 4, (0, 0)), (0.01, 0.05, 0, -9, (0, 0)), (-0.01, 0.0, 0.03, 28, (0, 0))],
    "stone_axe": [(0.0, -0.07, 0, 5, (0, 0)), (0.0, 0.06, 0, -12, (0, 0)), (-0.01, 0.0, 0.034, 40, (0, 0))],
    "unfired_pot": [(-0.1, -0.05, 0, 0, (0, 0)), (0.1, -0.03, 0, 120, (0, 0)), (0.0, 0.12, 0, 240, (0, 0))],
    "clay_pot": [(-0.1, -0.05, 0, 0, (0, 0)), (0.1, -0.03, 0, 120, (0, 0)), (0.0, 0.12, 0, 240, (0, 0))],
    "cord_grass": [(-0.08, -0.05, 0, 0, (0, 0)), (0.085, -0.02, 0, 140, (0, 0)), (0.0, 0.04, 0.03, 255, (4, 0))],
    "cord_vine": [(-0.08, -0.05, 0, 0, (0, 0)), (0.085, -0.02, 0, 140, (0, 0)), (0.0, 0.04, 0.04, 255, (4, 0))],
}

#: How an item is held at a resident's hand anchor: the point of the item (in its own
#: frame) that the hand closes on, its rotation (degrees, XYZ) in the resident's frame
#: (-Y its front, Z up; the anchor is on its -X side) and its scale. Small things are held
#: like the apple of the present scene, at the same scale; long things point forward and
#: down from the fist; loops and pots hang from it.
PALM = (0.0, -0.03, -0.03)
HELD = ((0.0, 0.07, 0.05), (0, 0, 0), 0.6)
CARRY = {
    "branch": ((-0.13, 0.0, 0.024), (0, 24, -90), 0.62),
    "grass_tuft": ((-0.1, 0.0, 0.015), (0, 30, -90), 0.62),
    "vine": ((-0.01, 0.1, 0.02), (90, 0, 90), 0.62),
    "cord_grass": ((0.0, 0.068, 0.02), (90, 0, 90), 0.62),
    "cord_vine": ((0.0, 0.068, 0.025), (90, 0, 90), 0.62),
    "unfired_pot": ((0.058, 0.0, 0.166), (0, 0, 0), 0.62),
    "clay_pot": ((0.058, 0.0, 0.166), (0, 0, 0), 0.62),
    "stone_axe": ((-0.1, 0.0, 0.02), (90, 20, -90), 0.62),
}
