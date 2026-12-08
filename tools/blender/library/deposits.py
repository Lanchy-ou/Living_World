"""The six deposit kinds of starter-v1 (starter-content-v0.1 §5.8), each in three states of
its store: full, partly gathered and empty. A deposit shows the very items it gives, so a
resident and an observer read the same thing. Blender axes as in items.py."""

import math
import random

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import items
from kit import GRASS, TAU, Sculpture, arc, blade, knead, merge, mix, placed, shade, smooth, soft

STATES = ("full", "partial", "empty")


def oval(radius, depth, wobble=0.06, phase=0.0):
    """A hand-cut outline: an ellipse `radius` wide and `depth` deep with a slow wobble."""
    def outline(a):
        base = 1 / math.sqrt((math.cos(a) / radius) ** 2 + (math.sin(a) / depth) ** 2)
        return base * (1 + wobble * math.sin(3 * a + phase) + 0.6 * wobble * math.sin(5 * a + 2 * phase))
    return outline


def clay_bank(state):
    """A low bank of turf with one face cut into it. The cut shows the red-brown clay under
    the grass, and dug lumps lie at its foot. Gathering eats the bank away; emptied, it is a
    dry, cracked hollow inside what is left of the turf."""
    b = Sculpture()
    # How high the bank stands, and the cut: its centre, its reach and how deep it goes.
    high, (cx, cy), reach, depth = {"full": (0.2, (0.03, -0.3), 0.25, 0.88), "partial": (0.17, (0.02, -0.2), 0.31, 0.93),
                                    "empty": (0.07, (0.0, -0.05), 0.31, 0.97)}[state]
    wet = state != "empty"

    def dug(x, y):
        return smooth(reach, reach * 0.62, math.hypot(x - cx, (y - cy) * 1.15) + 0.02 * knead(Vector((x, y, 0)), 9, 106))

    def height(x, y, t):
        dome = high * (1 - t ** 2.2) ** 0.8 * (1 + 0.12 * knead(Vector((x, y, 0)), 4, 101))
        return dome * (1 - depth * dug(x, y))

    def paint(p, n):
        cut = dug(p.x, p.y)
        turf = mix(GRASS, "7F9868", 0.5 + 0.5 * knead(p, 6, 107))
        # A band of dark soil under the turf, then the clay.
        ground = mix(turf, "6F5B43", 0.9 * smooth(0.02, 0.2, cut))
        clay = shade(mix(items.RAW_CLAY[0], items.RAW_CLAY[1], 0.5 + 0.6 * knead(p, 5, 102)), 1 + 0.05 * knead(p, 16, 103))
        if wet:
            # The face is scored by the fingers that pulled the clay out.
            score = smooth(0.55, 0.9, math.sin(62 * p.x + 5 * p.z)) * smooth(0.3, 0.8, cut) * smooth(0.95, 0.6, cut)
            clay = shade(clay, 1 - 0.2 * score)
        else:
            dry = mix("C9A688", "B58E70", 0.5 + 0.5 * knead(p, 7, 104))
            crack = smooth(0.07, 0.02, abs(knead(p, 9, 105)))
            clay = mix(clay, mix(dry, "8B6A54", 0.8 * crack), smooth(0.7, 0.95, cut))
        return mix(ground, clay, smooth(0.2, 0.5, cut))

    soft(b, oval(0.47, 0.41, 0.06, 1.0), height, paint, seed=108, rings=18, segments=56, broken=0.12,
         glaze=(lambda p: 0.1 + 0.25 * smooth(0.3, 0.8, dug(p.x, p.y))) if wet else None)
    # Dug lumps set down at the foot of the cut.
    lumps = {"full": [(-0.13, -0.38, 0.006, 1.0, 30), (0.19, -0.37, 0.006, 0.9, 110), (0.11, -0.4, 0.006, 0.85, 200)],
             "partial": [(0.17, -0.38, 0.006, 0.95, 110)], "empty": []}[state]
    for i, (x, y, z, scale, turn) in enumerate(lumps):
        items.clay_lump_into(b, (x, y, z), scale, 110 + i, turn)
    return b


def grass_patch(state):
    """Tall dry grass in three sheaves, each rooted in a little bare earth. Gathering cuts a
    sheaf to stubble; when all are cut, green shoots show that it grows back (§5.6
    `regrow_grass`)."""
    rng = random.Random(121)
    b = Sculpture()

    def earth(p, n):
        color = mix("8E8058", "7A6C4A", 0.5 + 0.5 * knead(p, 6, 122))
        return mix(color, "B9A873", 0.4 * smooth(0.1, 0.4, knead(p, 17, 123)))

    sheaves = [(-0.17, 0.09, 24), (0.15, 0.1, 22), (0.0, -0.14, 22)]
    standing = {"full": (1.0, 1.0, 1.0), "partial": (1.0, 0.45, 0.0), "empty": (0.0, 0.0, 0.0)}[state]
    for k, ((cx, cy, count), share) in enumerate(zip(sheaves, standing)):
        soft(b, oval(0.2, 0.17, 0.12, 2.0 + k), lambda x, y, t: 0.012 * (1 - t ** 2), earth, centre=(cx, cy),
             seed=124 + k, rings=6, segments=20, broken=0.3)
        for i in range(count):
            a = TAU * i / count * 2.618 + rng.uniform(-0.3, 0.3)
            r = 0.115 * math.sqrt((i + 0.5) / count)
            x, y = cx + r * math.cos(a), cy + 0.9 * r * math.sin(a)
            tall = rng.uniform(0.27, 0.42) * (1.1 - 0.5 * r / 0.115)
            bend, golden = rng.uniform(0.05, 0.15), rng.random() < 0.35
            if i < share * count:
                blade(b, x, y, tall, a, bend, items.STRAW[0], items.STRAW[2] if golden else items.STRAW[1], width=0.021)
            elif i % 3:
                # Stubble: a short cut stalk with a pale end.
                blade(b, x, y, rng.uniform(0.07, 0.11), a, 0.008, "8F8650", "F0E2B0", width=0.034)
    if state == "empty":
        for i in range(11):
            a = 2.4 * i
            r = 0.08 + 0.26 * ((i * 0.37) % 1)
            blade(b, r * math.cos(a), 0.88 * r * math.sin(a), rng.uniform(0.11, 0.17), a + 1, 0.045,
                  "5F9442", "A9D06C", width=0.026)
    return b


def stone_outcrop(state):
    """A low shelf of pale bedrock with loose hand stones heaped on it. The stones are the
    ones a resident carries; taken away, they leave the bare shelf and a little grit."""
    b = Sculpture()
    shelf = [((-0.08, 0.1, 0.05), (0.36, 0.26, 0.1), 131, 12), ((0.17, -0.02, 0.04), (0.25, 0.2, 0.075), 132, -30)]
    for centre, size, seed, turn in shelf:
        items.cobble(b, centre, size, seed, ("C4BAAA", "9A9082"), turn=turn, flats=5, segments=22, bands=10)
    heap = [(-0.2, -0.2, 0.0, 0.95), (0.0, -0.27, 0.0, 1.0), (0.2, -0.24, 0.0, 0.9), (-0.3, 0.0, 0.03, 0.85),
            (-0.1, -0.07, 0.07, 1.0), (0.09, -0.1, 0.07, 1.05), (0.27, -0.05, 0.05, 0.85), (-0.16, 0.1, 0.12, 0.9),
            (0.04, 0.07, 0.13, 1.0), (0.2, 0.1, 0.1, 0.9), (-0.04, -0.01, 0.17, 0.95), (0.08, 0.0, 0.21, 0.8)]
    kept = {"full": range(12), "partial": (0, 2, 4, 8), "empty": ()}[state]
    for i in kept:
        x, y, z, scale = heap[i]
        size = (0.088 * scale, 0.072 * scale, 0.06 * scale)
        items.cobble(b, (x, y, z + size[2] * 0.85), size, 140 + i, items.STONE[i % 3], turn=47 * i, floor=z if z == 0 else None)
    if state != "full":
        for i, (x, y) in enumerate(((-0.24, -0.26), (0.05, -0.33), (0.28, -0.2), (-0.02, -0.18), (0.16, -0.3))):
            b.pellet((x, y, 0.008), (0.022, 0.018, 0.012), items.STONE[i % 3][0], rot=(0, 0, 50 * i), segments=6, bands=4,
                     floor=0.0, core=0)
    return b


def flint_scatter(state):
    """Dark flint nodules half buried in three small patches of chalky ground that show
    through the grass. Each nodule taken leaves a grey socket; emptied, the patches hold
    only sockets and chalk crumbs."""
    b = Sculpture()
    # The chalk patches (centre, reach) and the nodules that lie in them.
    patches = [((-0.21, -0.1), 0.23), ((0.2, -0.16), 0.18), ((0.1, 0.17), 0.21), ((-0.27, 0.2), 0.13)]
    spots = [(-0.3, -0.13, 0.95, 20), (-0.15, -0.19, 1.05, 80), (-0.2, -0.02, 0.85, 150), (0.14, -0.22, 1.0, 200),
             (0.27, -0.12, 0.85, 260), (0.04, 0.14, 0.9, 320), (0.17, 0.21, 0.95, 30), (-0.27, 0.2, 0.8, 100)]
    kept = {"full": range(8), "partial": (1, 3, 6), "empty": ()}[state]
    gone = [spots[i] for i in range(8) if i not in kept]

    def socket(x, y):
        return max([smooth(0.075 * s, 0.03 * s, math.hypot(x - sx, y - sy)) for sx, sy, s, _ in gone], default=0.0)

    def chalk(p, n):
        color = mix("E2DDCC", "C8C2B0", 0.5 + 0.5 * knead(p, 8, 152))
        color = mix(color, "8E8F94", 0.5 * smooth(0.3, 0.42, knead(p, 30, 153)))
        return mix(color, "8F8A80", 0.85 * socket(p.x, p.y))

    for k, (centre, reach) in enumerate(patches):
        soft(b, oval(reach, reach * 0.8, 0.2, 0.4 + 2 * k),
             lambda x, y, t: 0.02 * (1 - t ** 2) * (1 + 0.3 * knead(Vector((x, y, 0)), 7, 151)) * (1 - 0.7 * socket(x, y)),
             chalk, centre=centre, seed=154 + k, rings=7, segments=24, broken=0.32)
    for i in kept:
        x, y, scale, turn = spots[i]
        items.nodule(b, (x, y, -0.02 * scale), scale, 160 + i, turn, floor=0.0)
    if state != "full":
        for i, (x, y) in enumerate(((-0.32, -0.03), (0.2, -0.2), (-0.1, -0.1), (0.08, 0.24), (-0.24, 0.24))):
            b.pellet((x, y, 0.012), (0.024, 0.019, 0.013), "EDE8DA", rot=(0, 0, 70 * i), segments=6, bands=4, floor=0.0,
                     core=0)
    return b


def deadwood(state):
    """A fallen trunk with dead branches lying against it. The trunk stays when the
    branches are gone: more will drop from it (§5.6 `regrow_deadwood`)."""
    b = Sculpture()
    path = arc([(-0.42, 0.14, 0.085), (-0.15, 0.1, 0.078), (0.12, 0.09, 0.072), (0.4, 0.04, 0.066)], 3)
    first, last = path[0], path[-1]

    def bark(p, n):
        streak = knead(Vector((p.x * 2, p.y * 16, p.z * 16)), 1.0, 171)
        color = mix("6E5B4B", "8E7A66", 0.5 + 0.5 * streak)
        split = smooth(0.82, 0.97, math.sin(24 * math.atan2(p.z - 0.075, p.y - 0.09) + 5 * p.x))
        color = mix(color, "4E4037", 0.6 * split)
        moss = smooth(0.35, 0.8, n.z) * smooth(-0.2, 0.3, knead(p, 5, 172))
        color = mix(color, mix("5E7B46", "8AA058", 0.5 + 0.5 * knead(p, 11, 173)), 0.85 * moss)
        end = min((p - first).length, (p - last).length)
        return mix(color, "D9C097", 0.9 * smooth(0.05, 0.02, end))

    count = len(path)
    b.coil([(p, 0.088 - 0.02 * i / (count - 1)) for i, p in enumerate(path)], bark, segments=14, squash=0.94)
    # The snapped stump of a limb, and the pale heartwood at each broken end.
    items.stick(b, [(0.1, 0.1, 0.1), (0.14, 0.16, 0.2), (0.15, 0.2, 0.27)], (0.034, 0.022), 174, bark=("6E5B4B", "8E7A66"))
    for end, out, r in ((first, -1, 0.06), (last, 1, 0.045)):
        b.pellet(end + Vector((out * 0.012, 0, 0)), (0.02, r, r), "C9AE84", segments=10, bands=5, core=0)
    lying = [(-0.05, -0.12, 0.0, 8, (0, 0)), (0.08, -0.26, 0.0, -14, (0, 0)), (-0.12, -0.36, 0.0, 22, (0, 0)),
             (0.0, -0.2, 0.04, 70, (0, -9)), (0.16, -0.08, 0.045, -48, (0, 14)), (-0.2, -0.22, 0.05, 118, (0, 10))]
    kept = {"full": range(6), "partial": (0, 1), "empty": ()}[state]
    for i in kept:
        x, y, z, turn, tilt = lying[i]
        piece = Sculpture()
        items.branch_into(piece, 180 + 3 * i)
        merge(b, piece, placed(x, y, z, turn, 0.92 + 0.04 * (i % 3), tilt))
    if state == "empty":
        for i, (x, y, turn) in enumerate(((-0.1, -0.14, 20), (0.14, -0.2, -50), (-0.24, -0.25, 80))):
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            items.stick(b, [(x - 0.05 * c, y - 0.05 * s, 0.008), (x, y, 0.009), (x + 0.05 * c, y + 0.05 * s, 0.008)],
                        (0.008, 0.005), 190 + i, segments=5, ends=False)
    return b


def vine_tangle(state):
    """A low leafy mound with thick vines winding over it and trailing off across the
    ground. The vines are what a resident takes: pulled out, they leave the thinned mound,
    then the bare root crown with cut stubs. Vine does not grow back in this pack."""
    rng = random.Random(201)
    b = Sculpture()
    left = {"full": 1.0, "partial": 0.5, "empty": 0.0}[state]
    wide, high = 0.19 + 0.1 * left, 0.05 + 0.1 * left

    def crown(p, n):
        return mix(mix("5B4838", "76604A", 0.5 + 0.5 * knead(p, 8, 202)), "3F342B", 0.5 * smooth(0.05, 0.0, p.z))

    def foliage(p, n):
        color = mix("2F5530", "4A7A3C", 0.5 + 0.5 * knead(p, 9, 204))
        return mix(color, "6E9A4C", 0.45 * smooth(0.2, 0.9, n.z))

    if not left:
        b.pellet((0, 0.02, 0.04), (0.15, 0.13, 0.075), crown, segments=16, bands=7, lobes=5, pinch=0.14, lump=0.012,
                 lump_scale=7, floor=0.0)
    else:
        # The leaf mass: a few rolled cushions, as the island's woods are rolled lobes.
        for x, y, r in ((0.0, 0.02, 1.0), (-0.6, 0.15, 0.62), (0.58, 0.1, 0.66), (0.1, -0.55, 0.6), (-0.3, -0.42, 0.5)):
            cx, cy, size = x * wide, y * wide, r * wide
            b.pellet((cx, cy, 0.3 * high * r), (size, size * 0.9, high * (0.55 + 0.45 * r)), foliage,
                     rot=(0, 0, rng.uniform(0, 180)), segments=14, bands=7, lobes=5, pinch=0.07, lump=0.012,
                     lump_scale=6, floor=0.0, core=0.75)
    surface = BVHTree.FromPolygons(b.points, b.faces)

    def top(x, y):
        """Height of the mound's surface over the ground."""
        hit = surface.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]
        return hit.z if hit else 0.0

    paint = items.vine_paint(203)
    total = 6
    count = round(total * left)
    for i in range(total):
        # A vine starts near the crown, winds half way round the mound and runs out over
        # the ground, where it ends in a curl.
        a0 = TAU * i / total + rng.uniform(-0.3, 0.3)
        sweep = rng.uniform(2.4, 3.6) * (1 if i % 2 else -1)
        reach = rng.uniform(0.4, 0.47)
        if i >= count:
            if state == "empty" or i % 2:
                foot = Vector((0.11 * math.cos(a0), 0.1 * math.sin(a0), 0.03))
                b.coil([(foot, 0.017), (foot * 1.4 + Vector((0, 0, 0.045)), 0.016), (foot * 1.75 + Vector((0, 0, 0.07)), 0.015)],
                       ["7C8B3F", "8E9A4A", "DDD6A4"], segments=6)
            continue
        path = []
        steps = 22
        for k in range(steps + 1):
            t = k / steps
            a = a0 + sweep * t
            r = 0.05 + (reach - 0.05) * t ** 0.8 + 0.02 * math.sin(7 * t + i)
            x, y = r * math.cos(a), 0.9 * r * math.sin(a)
            path.append((Vector((x, y, top(x, y) + 0.012)), 0.021 - 0.008 * t))
        # The curl at the end.
        end, heading = path[-1][0], a0 + sweep + (1.57 if sweep > 0 else -1.57)
        for k in range(1, 7):
            turn = heading + (1 if sweep > 0 else -1) * 0.85 * k
            end = end + Vector((math.cos(turn), math.sin(turn), 0)) * (0.034 - 0.004 * k)
            path.append((Vector((end.x, end.y, 0.012)), 0.011 - 0.001 * k))
        b.coil(path, paint, segments=6)
        for k in (3, 7, 11, 15, 19):
            if rng.random() < 0.9:
                p = path[k][0]
                out = Vector((p.x, p.y, 0)).normalized().cross(Vector((0, 0, 1))) * (1 if k % 2 else -1)
                items.leaf(b, p + Vector((0, 0, 0.014)), out + Vector((p.x, p.y, 0)), rng.uniform(0.042, 0.058), 210 + 7 * i + k)
    if state == "empty":
        for i, (x, y) in enumerate(((0.2, -0.16), (-0.24, 0.05), (0.05, 0.24))):
            b.pellet((x, y, 0.008), (0.04, 0.03, 0.006), "8A7A4A", rot=(0, 0, 60 * i), segments=8, bands=4, lobes=2,
                     pinch=0.16, core=0)
    return b


#: Deposit kind to its sculpt.
SCULPTS = {"clay_bank": clay_bank, "grass_patch": grass_patch, "stone_outcrop": stone_outcrop,
           "flint_scatter": flint_scatter, "deadwood": deadwood, "vine_tangle": vine_tangle}
