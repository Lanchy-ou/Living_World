"""Pitched section, tile bond and pot. Dimensions in tiles, Blender Z up."""

from math import atan, cos, pi, sin
from random import Random

from mathutils import Vector
from workshop import linear

CROWN = 2.52
PITCH = atan(0.94)
RUN = 1.125 / cos(PITCH)
WIDTH = 3.19
SLATES = ("417285", "447887", "427281", "3b6c7c", "457a85", "4c7c89")
DECK = "2d4f5a"
COPPER = "558782"
OAK = "714831"
SALT = "f0d7ac"
CLAY = "dd7b54"


def pitch(b):
    for front in (True, False):
        with b.frame((0, 0, CROWN), turn=0 if front else pi, tilt=PITCH):
            if b.icon:
                for j in range(7):
                    with b.frame((0, -RUN + j * RUN / 7, 0.019), tilt=-0.124):
                        b.box((0, 0.112, 0), (3.32, 0.235, 0.077), "406c79")
                continue
            # Deck and underside of the boxed eave. Leave room for the hood.
            cut = 0.417 if front else 0
            for side in (-1, 1):
                w = WIDTH / 2 - cut
                x = side * (cut + w / 2)
                b.box((x, -RUN / 2, -0.03), (w, RUN, 0.08), DECK, 0, "edge")
                b.box((x, -RUN + 0.042, -0.052), (w, 0.085, 0.125), OAK, 0.009, "wood")
                b.box((x, -RUN + 0.006, -0.054), (w, 0.032, 0.032), SALT, 0.005, "wood")
                rake = side * 1.62
                b.box((rake, -RUN / 2, -0.033), (0.108, RUN + 0.047, 0.144), OAK, 0.009, "wood")
                b.box((rake, -RUN / 2, 0.05), (0.113, RUN + 0.06, 0.062), COPPER, 0.009, "wood")
                b.box((side * 1.675, -RUN / 2, -0.022), (0.014, RUN + 0.039, 0.036), SALT, 0.004, "wood")
            if front:
                b.box((0, -0.47, -0.031), (0.84, 0.94, 0.08), DECK)
            courses(b, front)
    if b.icon:
        b.box((0, 0, 2.58), (3.38, 0.216, 0.17), CLAY)
        return
    with b.frame((0, 0, CROWN), turn=pi / 2):
        ridge(b)


def courses(b, front):
    gauge = RUN / 7
    width = WIDTH / 14
    lip = 0.031
    cutter = Random(b.rng.getrandbits(32))
    for row in range(7):
        heel = row * gauge - RUN - 0.028
        for column in range(14 + row % 2):
            start = -WIDTH / 2 + (column - (row % 2) / 2) * width
            left = max(-WIDTH / 2, start)
            right = min(WIDTH / 2, start + width)
            if front and row < 3:
                if left < 0:
                    right = min(right, -0.415)
                else:
                    left = max(left, 0.415)
            if right - left < 0.036:
                continue
            x = (left + right) / 2
            a = (right - left - (0.007 if b.close else 0.011)) / 2
            length = gauge + (0.061 if row < 6 else 0.005)
            tone = b.rng.choice(SLATES)
            stamp = b.rng.random() < 0.14 and a > 0.095 and row < 6
            pattern = "tile3" if stamp else "tile" + str(b.rng.randrange(3))
            jitter = b.rng.uniform(-0.005, 0.005)
            with b.frame((x, heel + jitter, 0.051), tilt=-atan(lip / gauge)):
                if b.close or row == 0:
                    # A shallow scallop leaves a wide shoulder for a dark side joint.
                    rise = cutter.uniform(0.028, 0.041)
                    toe = cutter.uniform(-0.24, 0.24)
                    outline = [
                        (-a, length),
                        (-a, rise),
                        (-0.88 * a, rise * 0.51),
                        (-0.59 * a, 0.006),
                        (toe * a, 0),
                        (0.59 * a, 0.006),
                        (0.88 * a, rise * 0.51),
                        (a, rise),
                        (a, length),
                    ]
                    b.plate(outline, 0, lip, tone, min(0.006, a * 0.21), pattern)
                else:
                    mid_slate(b, a, length, lip, tone, pattern)


def mid_slate(b, a, length, lip, tone, pattern):
    """A clipped face and three downward returns. The deck closes the gaps."""
    outline = [(-a, length), (-a, 0.026), (-a * 0.66, 0), (a * 0.66, 0), (a, 0.026), (a, length)]
    start = len(b.positions)
    for x, y in outline:
        b.positions.append(b.transform @ Vector((x, y, lip)))
    for x, y in outline[1:5]:
        b.positions.append(b.transform @ Vector((x, y, 0)))
    rot = b.transform.to_3x3()
    pigment = linear(tone)
    b.faces.append(tuple(start + i for i in range(6)))
    b.panes.append(False)
    for x, y in outline:
        b.corners.append((rot @ Vector((0, 0, 1)), pigment, pattern, (0.5 + x / (2 * a), y / length)))
    for i in range(1, 4):
        x, y = outline[i]
        u, v = outline[i + 1]
        normal = rot @ Vector((v - y, x - u, 0)).normalized()
        b.faces.append(tuple(start + i + k for k in (5, 6, 1, 0)))
        b.panes.append(False)
        for uv in ((0, 0), (1, 0), (1, 1), (0, 1)):
            b.corners.append((normal, pigment, "edge", uv))


def ridge(b):
    n = 14 if b.close else 7
    for i in range(10):
        y = (i - 4.5) * 0.34
        if 0.68 < y < 1:
            continue
        r = 0.143
        arc = [(r * cos(pi * j / n), r * sin(pi * j / n) + 0.015) for j in range(n + 1)]
        arc.extend([(-r, -0.042), (r, -0.042)])
        b.panel(arc, y, 0.336, (CLAY, "da7652", "e08459")[i % 3], 0.005)
        b.panel([(x * 1.062, z * 1.066) for x, z in arc], y - 0.152, 0.041, "eb9669", 0.006)
        if b.close:
            b.panel([(x * 1.023, z * 1.022) for x, z in arc], y - 0.116, 0.012, "bf643f", 0.003)
    for turn in (0, pi):
        with b.frame(turn=turn), b.frame((0, -1.701, 0.044), tilt=pi / 2):
            b.lathe((0, 0, 0), [(0.082, -0.012), (0.079, 0.016), (0.064, 0.02)], "b5583a", sides=20)
            if b.close:
                for i in range(5):
                    with b.frame(turn=(i - 2) * 0.48):
                        b.lathe(
                            (0, 0.03, 0.022),
                            [(0.01, -0.008), (0.012, 0.005), (0.008, 0.014)],
                            "efae73",
                            sides=9,
                        )


def stack(b):
    with b.frame((-0.85, 0, 2.25)):
        b.box((0, 0, 0.396), (0.376, 0.38, 0.792), "d2b391", 0, "stone")
        b.box((0, 0, 0.79), (0.466, 0.46, 0.084), SALT, 0.014, "stone")
        if b.icon:
            b.box((0, 0, 0.898), (0.27, 0.27, 0.14), CLAY)
            return
        b.box((0, 0, 0.235), (0.429, 0.433, 0.345), "426b69", 0.007, "metal")
        b.box((0, 0, 0.397), (0.448, 0.456, 0.038), "b98052", 0.005, "metal")
        for side in (0, pi):
            with b.frame((0, 0, 0.27), turn=side, tilt=PITCH):
                b.box((0, -0.277, 0.085), (0.475, 0.266, 0.023), COPPER, 0.005, "metal")
                b.box((0, -0.402, 0.089), (0.486, 0.034, 0.032), "72938a", 0.005, "metal")
        if b.close:
            for j in range(4):
                for corner in range(4):
                    with b.frame(turn=corner * pi / 2):
                        bond = ((-0.1, 0.18), (0.085, 0.18)) if j % 2 else ((-0.05, 0.286), (0.139, 0.084))
                        for x, width in bond:
                            b.box(
                                (x, -0.184, 0.45 + j * 0.086),
                                (width, 0.043, 0.083),
                                b.rng.choice(("eac9a4", "d7b697", "f2d6b9")),
                                0.007,
                                "stone",
                            )
            for z in (0.863, 0.954):
                b.lathe(
                    (0, 0, z),
                    [(0.105, -0.01), (0.12, -0.006), (0.121, 0.004), (0.105, 0.009)],
                    "df8050",
                    sides=32,
                    closed=True,
                )
        pot = [
            (0.13, 0),
            (0.132, 0.026),
            (0.11, 0.05),
            (0.109, 0.137),
            (0.132, 0.151),
            (0.129, 0.185),
            (0.116, 0.193),
            (0.086, 0.193),
            (0.077, 0.178),
            (0.079, 0),
        ]
        b.lathe(
            (0, 0, 0.819),
            pot if b.close else [(0.12, 0), (0.12, 0.19), (0.08, 0.19), (0.08, 0)],
            "c46c4b",
            sides=28,
            closed=True,
        )
        b.lathe((0, 0, 0.837), [(0.084, 0), (0.084, 0.01)], "2f2220", sides=18)
