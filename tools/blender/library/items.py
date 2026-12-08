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
FIRED_CLAY = ("EE9658", "E08446")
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


def nodule(b, centre, scale, seed, turn=0.0, floor=None):
    """A knobbly flint nodule: one lobed lump with two knobs pressed on. It rests on
    `floor`, by default the height of `centre`; a lower centre buries it."""
    rng = random.Random(seed)
    paint, wet = flint_paint(seed)
    start = len(b.points)
    c = Vector(centre)
    s = scale
    floor = c.z if floor is None else floor
    b.pellet(c + Vector((0, 0, 0.046 * s)), (0.078 * s, 0.06 * s, 0.05 * s), paint, rot=(rng.uniform(-10, 10), 0, turn),
             segments=14, bands=8, lobes=3, pinch=0.16, lump=0.007 * s, lump_scale=9 / s, floor=floor, core=0.6)
    for k in range(2):
        a = math.radians(turn) + 2.4 * k + rng.uniform(-0.4, 0.4)
        out = Vector((math.cos(a), math.sin(a), 0))
        size = (0.036 - 0.008 * k) * s
        b.pellet(c + out * 0.06 * s + Vector((0, 0, (0.04 + 0.02 * k) * s)), (size, size * 0.85, size * 0.8), paint,
                 rot=(0, 0, math.degrees(a)), segments=10, bands=6, lobes=3, pinch=0.1, floor=floor, core=0.6)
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


def grass_tuft(stalks=13):
    """A handful of dry grass: stalks gathered at the root end, fanning at the ears. A heap
    of tufts inside a structure is sculpted with fewer stalks to each."""
    rng = random.Random(351)
    b = Sculpture()
    middle = (stalks - 1) / 2
    for i in range(stalks):
        row, layer = i % 5, i // 5
        spread = (i - middle) / middle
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
    """The same pot before and after the fire. Unfired it is the clay of the lump it was
    made from: matte, with a wall that wanders. Fired it is warm terracotta orange, even
    and smooth, with a darker rim and two scorch marks from the fire."""
    b = Sculpture()
    segments, inside = 20, 9  # profile rows from `inside` on face the hollow

    def raw(p, n):
        return shade(mix(RAW_CLAY[0], RAW_CLAY[1], 0.5 + 0.6 * knead(p, 7, 381)), 1 + 0.06 * knead(p, 20, 382))

    def baked(p, n):
        color = mix(FIRED_CLAY[0], FIRED_CLAY[1], 0.5 + 0.5 * knead(p, 5, 382))
        # Where the flames licked it: low on the belly in front, and a smaller mark on a shoulder.
        def mark(azimuth, z, wide, tall):
            turn = abs((math.degrees(math.atan2(p.y, p.x)) - azimuth + 180) % 360 - 180)
            return smooth(wide, 0.3 * wide, turn) * smooth(tall, 0.3 * tall, abs(p.z - z))

        scorch = max(mark(-118, 0.085, 48, 0.05), 0.8 * mark(-35, 0.105, 30, 0.035))
        color = mix(color, "3B302C", scorch * (0.8 + 0.15 * knead(p, 9, 383)))
        return mix(color, "9A4B28", 0.8 * smooth(0.144, 0.16, p.z))

    start = len(b.points)
    turned(b, POT, baked if fired else raw, segments=segments, glaze=0.14 if fired else 0.0)
    for i in range(start, len(b.points)):
        p, ring = b.points[i], (i - start) // segments
        if ring >= inside:
            # The hollow is in its own shadow, darker towards the floor.
            b.colors[i] = mix(b.colors[i], "6B3A26" if fired else "4A2C1E", 0.5 + 0.35 * smooth(0.15, 0.03, p.z))
        if not fired:
            # Hand-built: the wall wanders, the coils still show and the lip is not level.
            out = Vector((p.x, p.y, 0)).normalized()
            wander = 0.0016 * math.cos(TAU * p.z / 0.021) + 0.0045 * knead(p, 8, 384)
            lip = 0.005 * knead(Vector((p.x, p.y, 0)), 6, 385) * smooth(0.11, 0.16, p.z)
            b.points[i] = p + out * wander * (1 if ring < inside else 0.5) + Vector((0, 0, lip))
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
    """Fruit after the rot (§5.6 `fruit_rots`): the island's apple, with its round body, the
    dimple at its top and its stem, gone dark and dull, a little slumped, with a few spots
    of pale mould. The fresh apple of props.glb is untouched."""
    b = Sculpture()
    centre, radii = Vector((0, 0, 0.064)), (0.088, 0.085, 0.07)

    def skin(p, n):
        # What is left of the red on one cheek, under brown; bruises go almost black.
        color = mix("5A3526", "774A2E", 0.5 + 0.5 * knead(p, 7, 401))
        color = mix(color, "7E3328", 0.5 * smooth(0.2, 0.9, n.dot(Vector((0.62, -0.5, 0.6)))))
        return mix(color, "33221C", 0.75 * smooth(0.0, 0.35, knead(p, 4.5, 402)))

    # The apple's own ball (props `apple`), let down on its foot and leaning.
    b.pellet(centre, radii, skin, rot=(7, 5, 0), lobes=5, pinch=0.05, taper=-0.07, segments=14, bands=8,
             press=[((0.5, -0.6, 0.45), 0.9)], floor=0.0)
    b.pellet((0.006, -0.008, 0.128), (0.028, 0.028, 0.012), "2E201A", segments=8, bands=4)
    b.coil([((0.006, -0.008, 0.124), 0.008), ((0.012, -0.008, 0.148), 0.007), ((0.03, -0.004, 0.162), 0.007)], "3A2A20",
           segments=6)
    # The leaf, withered and curled against the stem.
    b.pellet((0.044, -0.004, 0.142), (0.034, 0.015, 0.008), "6B5A33", rot=(0, -8, 8), taper=0.3, segments=8, bands=4)
    for azimuth, elevation, size in ((-72, 30, 0.021), (-112, 54, 0.012), (-28, 14, 0.013), (165, 44, 0.018)):
        a, e = math.radians(azimuth), math.radians(elevation)
        out = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        at = centre + Vector((out.x * radii[0], out.y * radii[1], out.z * radii[2])) * 0.96
        b.pellet(at, (size, size * 0.8, size * 0.35), lambda p, n, at=at, size=size: mix(
            "CDD5BB", "7F8C6A", smooth(0.2 * size, 1.0 * size, (p - at).length)), aim=out, segments=8, bands=4, core=0)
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
