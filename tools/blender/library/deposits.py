"""The six deposit kinds of starter-v1 (starter-content-v0.1 §5.8), each in three states of
its store: full, partly gathered and empty. A deposit shows the very items it gives, so a
resident and an observer read the same thing. Blender axes as in items.py."""

import math
import random

from mathutils import Vector

import items
from kit import TAU, Sculpture, arc, blade, knead, merge, mix, placed, shade, sheet, smooth

STATES = ("full", "partial", "empty")


def oval(radius, depth, wobble=0.06, phase=0.0):
    """A hand-cut outline: an ellipse `radius` wide and `depth` deep with a slow wobble."""
    def outline(a):
        base = 1 / math.sqrt((math.cos(a) / radius) ** 2 + (math.sin(a) / depth) ** 2)
        return base * (1 + wobble * math.sin(3 * a + phase) + 0.6 * wobble * math.sin(5 * a + 2 * phase))
    return outline


def clay_bank(state):
    """A mound of wet red-brown clay. A cut face shows where it was dug, and dug lumps
    lie in front of it. Emptied, it is a dry, cracked pan with a low rim of spoil."""
    b = Sculpture()
    left = {"full": 1.0, "partial": 0.5, "empty": 0.0}[state]
    high = 0.25 * left
    # The bite taken by digging: its centre, its reach and how deep it goes into the mound.
    bite = {"full": ((0.06, -0.3), 0.2, 0.75), "partial": ((0.02, -0.16), 0.36, 0.96), "empty": ((0, 0), 0, 0)}[state]

    def dug(x, y):
        (cx, cy), reach, depth = bite
        return depth * smooth(reach, reach * 0.35, math.hypot(x - cx, (y - cy) * 1.15)) if reach else 0.0

    def height(x, y, t):
        if not left:
            # The pan: a flat floor inside a low rolled rim.
            rim = math.exp(-((t - 0.8) / 0.13) ** 2)
            return 0.006 + 0.04 * rim * (0.8 + 0.3 * knead(Vector((x, y, 0)), 5, 3))
        dome = high * (1 - t ** 2.4) ** 0.75 * (1 + 0.12 * knead(Vector((x, y, 0)), 4, 101))
        return 0.012 + dome * (1 - dug(x, y))

    def paint(p, n):
        clay = shade(mix(items.RAW_CLAY[0], items.RAW_CLAY[1], 0.5 + 0.6 * knead(p, 5, 102)), 1 + 0.05 * knead(p, 16, 103))
        if not left:
            t = math.hypot(p.x / 0.44, p.y / 0.37)
            dry = mix("C9A688", "B58E70", 0.5 + 0.5 * knead(p, 7, 104))
            crack = smooth(0.07, 0.02, abs(knead(p, 9, 105))) * smooth(0.75, 0.55, t)
            return mix(mix(dry, "8B6A54", 0.8 * crack), shade(clay, 0.92), smooth(0.55, 0.75, t))
        fresh = dug(p.x, p.y)
        # The cut face is wetter and darker, scored by the fingers that pulled the clay out.
        score = smooth(0.55, 0.9, math.sin(62 * p.x + 5 * p.z)) * smooth(0.25, 0.6, fresh)
        return mix(clay, shade(items.RAW_CLAY[1], 0.9 - 0.2 * score), 0.75 * smooth(0.15, 0.6, fresh))

    sheet(b, oval(0.44, 0.37, 0.05, 1.0), height, paint, rings=11, segments=40,
          glaze=lambda p: 0.0 if not left else 0.12 + 0.3 * smooth(0.2, 0.6, dug(p.x, p.y)))
    lumps = {"full": [(-0.2, -0.33, 0, 1.0, 30), (0.24, -0.3, 0, 0.9, 110), (-0.02, -0.4, 0, 0.8, 200)],
             "partial": [(0.26, -0.33, 0, 0.9, 110)], "empty": []}[state]
    for i, (x, y, z, scale, turn) in enumerate(lumps):
        items.clay_lump_into(b, (x, y, z), scale, 110 + i, turn)
    return b


def grass_patch(state):
    """Tall dry grass in three sheaves on a patch of pale earth. Gathering cuts a sheaf to
    stubble; when all are cut, green shoots show that it grows back (§5.6 `regrow_grass`)."""
    rng = random.Random(121)
    b = Sculpture()

    def earth(p, n):
        color = mix("9C8A60", "83724E", 0.5 + 0.5 * knead(p, 6, 122))
        return mix(color, "D8C487", 0.5 * smooth(0.1, 0.4, knead(p, 17, 123)))

    sheet(b, oval(0.43, 0.38, 0.07, 2.0), lambda x, y, t: 0.014 * (1 - t ** 3), earth, rings=5, segments=28)
    sheaves = [(-0.17, 0.09, 24), (0.15, 0.1, 22), (0.0, -0.14, 22)]
    standing = {"full": (1.0, 1.0, 1.0), "partial": (1.0, 0.45, 0.0), "empty": (0.0, 0.0, 0.0)}[state]
    for (cx, cy, count), share in zip(sheaves, standing):
        for i in range(count):
            a = TAU * i / count * 2.618 + rng.uniform(-0.3, 0.3)
            r = 0.115 * math.sqrt((i + 0.5) / count)
            x, y = cx + r * math.cos(a), cy + 0.9 * r * math.sin(a)
            tall = rng.uniform(0.27, 0.42) * (1.1 - 0.5 * r / 0.115)
            bend, golden = rng.uniform(0.05, 0.15), rng.random() < 0.35
            if i < share * count:
                blade(b, x, y, tall, a, bend, items.STRAW[0], items.STRAW[2] if golden else items.STRAW[1], width=0.021)
                if i % 4 == 0:
                    tip = Vector((x + math.cos(a) * bend, y + math.sin(a) * bend, tall - 0.012))
                    b.pellet(tip, (0.013, 0.013, 0.034), "B48E4A", aim=Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1)),
                             segments=6, bands=4, core=0)
            elif i % 2 == 0:
                # Stubble: a short cut stalk with a pale end.
                blade(b, x, y, rng.uniform(0.045, 0.075), a, 0.006, "8F8650", "F0E2B0", width=0.022)
    if state == "empty":
        for i in range(11):
            a = 2.4 * i
            r = 0.08 + 0.26 * ((i * 0.37) % 1)
            blade(b, r * math.cos(a), 0.88 * r * math.sin(a), rng.uniform(0.08, 0.13), a + 1, 0.035,
                  "5F9442", "A9D06C", width=0.019)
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
    """Dark flint nodules weathering out of a patch of white chalk. Each nodule taken
    leaves a grey socket; an emptied patch is chalk, sockets and crumbs."""
    b = Sculpture()
    spots = [(-0.22, -0.12, 1.0, 20), (0.02, -0.22, 1.1, 80), (0.24, -0.1, 0.9, 150), (-0.1, 0.06, 1.05, 200),
             (0.13, 0.08, 1.0, 260), (-0.27, 0.14, 0.85, 320), (0.0, 0.23, 0.9, 30), (0.28, 0.17, 0.8, 100)]
    kept = {"full": range(8), "partial": (1, 3, 4), "empty": ()}[state]
    gone = [spots[i] for i in range(8) if i not in kept]

    def socket(x, y):
        return max([smooth(0.085 * s, 0.03 * s, math.hypot(x - sx, y - sy)) for sx, sy, s, _ in gone], default=0.0)

    def height(x, y, t):
        return (0.03 * (1 - t ** 2.6) * (1 + 0.25 * knead(Vector((x, y, 0)), 6, 151))) * (1 - 0.6 * socket(x, y)) + 0.004

    def chalk(p, n):
        color = mix("F1ECDD", "D6D0BF", 0.5 + 0.5 * knead(p, 8, 152))
        color = mix(color, "8E8F94", 0.55 * smooth(0.3, 0.42, knead(p, 30, 153)))
        return mix(color, "A29D92", 0.8 * socket(p.x, p.y))

    sheet(b, oval(0.44, 0.38, 0.08, 0.4), height, chalk, rings=10, segments=36)
    for i in kept:
        x, y, scale, turn = spots[i]
        items.nodule(b, (x, y, 0.018), scale, 160 + i, turn)
    if state != "full":
        for i, (x, y) in enumerate(((-0.3, -0.02), (0.16, -0.2), (-0.05, -0.08), (0.2, 0.26), (-0.16, 0.24))):
            b.pellet((x, y, 0.03), (0.026, 0.02, 0.014), "F4F0E4", rot=(0, 0, 70 * i), segments=6, bands=4, core=0)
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
    """Vines looping out of an old root crown, thick with leaves. Pulled out, they leave
    the crown and a few cut stubs; vine does not grow back in this pack."""
    rng = random.Random(201)
    b = Sculpture()

    def crown(p, n):
        return mix(mix("5B4838", "76604A", 0.5 + 0.5 * knead(p, 8, 202)), "3F342B", 0.5 * smooth(0.05, 0.0, p.z))

    b.pellet((0, 0.02, 0.05), (0.17, 0.15, 0.085), crown, segments=16, bands=7, lobes=5, pinch=0.12, lump=0.012,
             lump_scale=7, floor=0.0)
    total = 14
    count = {"full": total, "partial": 6, "empty": 0}[state]
    paint = items.vine_paint(203)
    for i in range(total):
        a = TAU * i / total * 2.618 + rng.uniform(-0.25, 0.25)
        swing = rng.uniform(-0.9, 0.9)
        reach, rise = rng.uniform(0.3, 0.42), rng.uniform(0.16, 0.32)
        out = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((math.cos(a + swing), math.sin(a + swing), 0))
        landing = side * reach
        landing.y *= 0.9
        points = [out * 0.07 + Vector((0, 0.02, 0.06)), out * 0.13 + side * 0.06 + Vector((0, 0.02, rise)),
                  landing * 0.72 + Vector((0, 0, rise * 0.55)), landing + Vector((0, 0, 0.014))]
        if i >= count:
            if i % 3 == 0:
                # A cut stub with a pale end.
                stub = arc(points[:2], 3)[:3]
                b.coil([(p, 0.014) for p in stub], ["7C8B3F", "8E9A4A", "DAD3A0"], segments=6)
            continue
        loop = arc(points, 4)
        b.coil([(p, 0.0155 - 0.005 * k / (len(loop) - 1)) for k, p in enumerate(loop)], paint, segments=6)
        for k in (4, 7, 10):
            if rng.random() < 0.8:
                p = loop[k]
                items.leaf(b, p + Vector((0, 0, 0.012)), (side + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0))),
                           rng.uniform(0.036, 0.048), 210 + 5 * i + k)
    return b


#: Deposit kind to its sculpt.
SCULPTS = {"clay_bank": clay_bank, "grass_patch": grass_patch, "stone_outcrop": stone_outcrop,
           "flint_scatter": flint_scatter, "deadwood": deadwood, "vine_tangle": vine_tangle}
