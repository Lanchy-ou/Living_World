"""Broken whinstone, tide-worn shelves, twin ochre fins and fluted shells."""

from math import cos, pi, sin, tau

from envelope import planted
from leaf import cloud
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapes11 import loft, mix, stone
from workshop import linear

PEBBLES = (("6b6871", "d5c9b3"), ("6b6159", "c6b9a7"), ("5b6266", "c3c9b7"), ("625a59", "ccc1b0"))


def banded(b, rings, colours, surface="stone", smooth=True):
    # Paint corresponding vertices on both sides of each course.
    start, first, k = len(b.positions), len(b.faces), len(b.corners)
    loft(b, rings, "cdc6b8", surface, smooth)
    for face in b.faces[first:]:
        for v in face:
            n, _, patch, uv = b.corners[k]
            b.corners[k] = (n, colours[v - start], patch, uv)
            k += 1


def block(b, x, y, w, d, h, phase, tones, small=False):
    if b.icon:
        n, sections = 4, ((1, 0), (0.58, 1))
    elif b.mid:
        n, sections = (5 if small else 7), ((0.92, 0), (1, 0.45), (0.64, 0.865), (0.4, 1))
    else:
        n, sections = (
            (9 if small else 13),
            (
                (0.8, 0),
                (0.98, 0.18),
                (1, 0.5),
                (0.97, 0.544),
                (0.924, 0.59),
                (0.88, 0.70),
                (0.57, 0.94),
                (0.38, 1),
            ),
        )
    rings, colours = [], []
    for r, t in sections:
        ring = []
        for i in range(n):
            a = tau * i / n + phase
            f = r * (1 + 0.081 * cos(3 * a + phase) + 0.057 * sin(6 * a - t))
            u, v = cos(a), sin(a)
            dx = f * u * (1 + 0.275 * v**2)
            dy = f * v * (1 + 0.275 * u**2)
            ring.append(
                (x + w * (dx - 0.18 * t), y + d * (dy + 0.065 * t), h * t * (1 + 0.17 * dx - 0.086 * dy))
            )
            shade = 0.147 + 0.743 * t + 0.057 * sin(3 * a + phase) + (0.16 if t == 0.544 else 0)
            colours.append(mix(*tones, shade))
        rings.append(ring)
    banded(b, rings, colours, smooth=not b.icon)


def salt(b, p, size, vertical=False):
    with b.frame(p, tilt=pi / 2 if vertical else 0):
        b.lathe(
            (0, 0, 0),
            [
                (size * 1.26, -size * 0.81),
                (size, 0.52 * size),
                (0.43 * size, 0.75 * size),
                (0.31 * size, 0.076 * size),
            ],
            "f6dbb4",
            "stone",
            7,
        )
        b.disc((0, 0, 0.095 * size), 0.33 * size, 0.062 * size, "735845", 6, "stone")


def mint(b, start, x, y, h, r, marine=False):
    face = BVHTree.FromPolygons(b.positions, b.faces[start:])
    for i in range(5):
        a = 2.4 * i
        p, _, _, _ = face.ray_cast(
            Vector((x + 0.58 * r * cos(a), y + 0.51 * r * sin(a), h + 0.31)), Vector((0, 0, -1))
        )
        s = r * (0.22 + 0.083 * cos(3 * a))
        if marine:
            salt(b, p, s)
        else:
            cloud(b, p, (s * 1.93, s * 1.41, s * 0.81), ("667649", "b6ba6f"), 6, a, False)


@planted
def crag(b, row):
    v = ord(row["variant"]) - 97
    a = (-0.77, -2.51, -1.47)[v]
    block(b, 0.012, 0, 0.318, 0.266, 0.468, a, PEBBLES[v])
    block(b, 0.278 * cos(a), 0.286 * sin(a), 0.21, 0.176, 0.248, 2.7 + a, PEBBLES[v + 1])
    if b.icon:
        return
    if not v:
        block(b, -0.226, -0.117, 0.144, 0.157, 0.204, 0.46, PEBBLES[2], True)
    block(b, 0.348 * cos(a + 1.09), 0.329 * sin(a + 1.09), 0.084, 0.067, 0.095, 0.78, PEBBLES[1], True)
    if b.close:
        mint(b, 0, -0.065, 0.035, 0.49, 0.102)


@planted
def gravel(b, row):
    v = ord(row["variant"]) - 97
    for i in range(3 if b.icon else 5 + v % 2):
        a = (0.19, 2.74, -1.14)[v] + 2.399 * i
        r = (0.019, 0.252, 0.215, 0.276, 0.239, 0.298)[i]
        s = (0.144, 0.126, 0.112, 0.082, 0.07, 0.068)[i]
        block(
            b,
            r * cos(a),
            r * sin(a),
            s,
            s * (0.77 + 0.146 * sin(a * 2)),
            s * (1 + 0.087 * cos(a)),
            a,
            PEBBLES[(i + v) % 4],
            True,
        )


# The strand and coast builders supply the baselines for the three reefs and two stacks.
REEF = (
    (-0.116, 0.066, 0.297, 0.258, 0.422),
    (0.236, -0.023, 0.193, 0.217, 0.274),
    (-0.072, -0.215, 0.214, 0.136, 0.16),
)
STACK = ((-0.145, 0.053, 0.271, 0.323, 1.49), (0.19, -0.064, 0.205, 0.269, 0.91))
BEDS = (
    (0, 0.931, "23505c"),
    (0.09, 1, "347677"),
    (0.15, 0.99, "427c75"),
    (0.173, 0.94, "bcd1ac"),
    (0.196, 0.94, "ffe4a1"),
    (0.245, 0.976, "a45945"),
    (0.378, 0.92, "dc8856"),
    (0.442, 0.91, "e8aa73"),
    (0.46, 0.88, "a85a3e"),
    (0.51, 0.87, "b36146"),
    (0.692, 0.797, "d37d4b"),
    (0.73, 0.795, "db8751"),
    (0.77, 0.76, "e69a63"),
    (0.79, 0.74, "ae593d"),
    (0.841, 0.736, "ce7145"),
    (0.936, 0.702, "e5995d"),
    (0.979, 0.615, "f5ba78"),
    (1, 0.387, "ffc38a"),
)
SHELF = (
    (0, 0.927, "1f4350"),
    (0.15, 1, "307679"),
    (0.22, 0.94, "88b1a5"),
    (0.25, 0.94, "bfd1b1"),
    (0.32, 0.985, "3c535d"),
    (0.57, 0.925, "41526b"),
    (0.64, 0.89, "8ca2ae"),
    (0.68, 0.827, "334c64"),
    (0.72, 0.85, "3c556a"),
    (0.905, 0.824, "576980"),
    (0.984, 0.713, "8c9eab"),
    (1, 0.512, "687989"),
)


@planted
def coast(b, row):
    marine = row["kind"] == "reef"
    layers = SHELF if marine else BEDS
    group = REEF if marine else STACK
    if b.icon:
        layers = (layers[0], layers[-2]) if marine else (layers[0], layers[6], layers[-2])
    elif b.mid:
        layers = tuple(
            layers[i] for i in ((0, 2, 4, 6, 8, 10) if marine else (0, 2, 4, 5, 7, 9, 12, 14, 16, 17))
        )
    n = 4 if b.icon else 7 if b.mid else 13 if marine else 19
    for j, (x, y, w, d, h) in enumerate(group):
        start = len(b.faces)
        rings, colours = [], []
        for t, r, tone in layers:
            ring = []
            for i in range(n):
                a = tau * i / n + 0.39 + j * 1.27
                bend = 0.062 * sin(a * 3 + j) + 0.049 * cos(a * 5 + 0.22 * t)
                dx = w * r * cos(a) * (1 + 0.42 * sin(a) ** 2 + bend)
                dy = d * r * sin(a) * (1 + 0.42 * cos(a) ** 2 + bend)
                tide = t
                if not marine:
                    tide = t / h if t <= 0.196 else 1 - (1 - t) * (1 - 0.196 / h) / 0.804
                ring.append(
                    (
                        x + dx - 0.087 * h * tide,
                        y + dy + 0.105 * dx,
                        tide * h * (1 + 0.18 * dx + 0.105 * dy + 0.037 * bend),
                    )
                )
                colours.append(mix(tone, "523535", 0.042 - 0.041 * cos(a * 4 + j)))
            rings.append(ring)
        banded(b, rings, colours)
        if marine and b.close and j < 2:
            mint(b, start, x - 0.077 * h, y, h, min(w, d) * 0.38, True)
    if not marine and not b.icon:
        # The low shell band sits just above the tide. Seat it on the actual new facets.
        shell = BVHTree.FromPolygons(b.positions, b.faces)
        for x, z, r in (
            (-0.21, 0.24, 0.042),
            (-0.15, 0.22, 0.027),
            (-0.28, 0.217, 0.023),
            (0.238, 0.18, 0.032),
            (0.183, 0.169, 0.019),
        ):
            hit, _, _, _ = shell.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
            salt(b, hit, r, True)
        for x, y, r in (
            (0.32, -0.278, 0.113),
            (0.112, -0.331, 0.065),
            (-0.26, -0.291, 0.076),
            (-0.156, -0.365, 0.051),
        ):
            stone(
                b,
                (x, y, 0),
                r,
                r * 0.79,
                ((0.854, 0), (1, 0.042), (0.67, r * 0.7 + 0.034)),
                "7b9b86",
                8 if b.close else 5,
                0.4,
                0.19,
                True,
            )


SHELLS = (
    (-0.19, -0.11, 0.33, 0.39, "bd6552", "ffdcb5"),
    (0.17, 0.03, 0.244, -1.14, "986f90", "ffe5dc"),
    (0.018, -0.24, 0.194, 2.70, "cb7e4f", "fff1c2"),
)


@planted
def shells(b, row):
    for x, y, length, angle, hinge, lip in SHELLS:
        if b.icon:
            with b.frame((x, y, 0), turn=angle):
                stone(
                    b,
                    (0, length * 0.41, 0),
                    length * 0.47,
                    length * 0.52,
                    ((0.93, 0), (0.57, 0.346 * length)),
                    lip,
                    4,
                )
            continue
        count = 18 if b.close else 8
        steps = 7 if b.close else 4
        rings, colours = [], []
        with b.frame((x, y, 0), turn=angle):
            for k in range(steps):
                t = k / (steps - 1)
                top = []
                for j in range(count + 1):
                    u = 2 * j / count - 1
                    groove = (j % 2) * t
                    across = u * (0.11 + 0.47 * t**0.72)
                    ahead = t * (1 - 0.295 * u * u - 0.029 * groove)
                    arch = 0.06 + (1 - u * u) * (0.066 + 0.22 * sin(2.91 * t)) + 0.058 * t - 0.046 * groove
                    top.append((length * across, length * ahead, length * arch))
                    colours.append(mix(hinge, lip, 0.16 + 0.83 * t**1.6 - 0.41 * groove))
                rim = [(u, v, 0) for u, v, _ in reversed(top)]
                colours.extend([linear(hinge)] * len(rim))
                rings.append(top + rim)
            banded(b, rings, colours, "clay", False)


MINERAL = {
    **{"boulder_" + v: crag for v in "abc"},
    **{"rocks_" + v: gravel for v in "abc"},
    "reef_a": coast,
    "seastack_a": coast,
    "shells_a": shells,
}
