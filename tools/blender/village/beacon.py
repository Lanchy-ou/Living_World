"""A daymark in six pieces. The only light is pigment in the lantern panes."""

import math

from shapes import TAU, Sculpture, beam, block, boards, box, grid, mix, shade, wrap
from street import timber
from walls import STONE

CHALK = "FFF1CF"
SALT = "DBC6A6"
RED = "DB4631"
TEAL = "318681"
INK = "173F49"
BRASS = "EAAB4D"
AMBER = "FFB138"


def polar(a, radius, height):
    return (radius * math.sin(a), -radius * math.cos(a), height)


def turned(b, n, profile, glaze=0.0, closed=True):
    """Wheel-thrown profile in (height, radius, clay) order."""
    rings = [[polar(TAU * i / n, r, z) for i in range(n)] for z, r, _ in profile]
    b.rings(rings, [c for _, _, c in profile], closed=closed, glaze=glaze)


def foot(far=False, mid=False):
    """Leave the front open between the jambs, including through the stone courses."""
    b = Sculpture()
    # Omit the front sector of the same circle used by the shaft.
    gap = TAU / 10 if far or mid else TAU * 3 / 32
    n = 8 if far else 16 if mid else 26
    around = [gap + i * (TAU - 2 * gap) / n for i in range(n + 1)]
    for z0, r0, z1, r1, tone in [(0, 0.865, 0.44, 0.794, "A78F73"),
                                  (0.44, 0.794, 0.97, 0.745, RED), (0.97, 0.745, 1.40, 0.696, CHALK)]:
        grid(b, around, (0, 1) if far or mid else (0, 0.05, 0.5, 0.95, 1),
             lambda a, t: polar(a, r0 + (r1 - r0) * t, z0 + t * (z1 - z0)),
             lambda p, a, t: shade(tone, 0.96 + 0.08 * wrap(p, 5, z0)))
    if not far:
        for course in range(1 if mid else 2):
            count = 9 + course
            for i in range(count):
                step = (TAU - 2 * gap) / count
                a = gap + (i + 0.5) * step
                z = 0.011 + 0.213 * course
                # Squared stone voussoirs run around the foot, ending short of the doorway.
                height = 0.41 if mid else 0.201
                path = [polar(a + k * step * 0.476, 0.86 - course * 0.032, z + height / 2)
                        for k in ((-1, 1) if mid else (-1, 0, 1))]
                beam(b, path, 0.132, height, timber(STONE[(i + 2 * course) % 4], i), r=0.026)
    return b


def entry(far=False, mid=False):
    """A recessed teal inner leaf visible behind an opening through the outer wall."""
    b = Sculpture()
    if far:
        for x in (-0.515, 0.334):
            box(b, (x, -0.908, 0), (0.181, 0, 0), (0, 0.51, 0), (0, 0, 1.27), lambda p: SALT, skip="zZ")
        box(b, (-0.516, -0.908, 1.26), (1.032, 0, 0), (0, 0.61, 0), (0, 0, 0.22), lambda p: CHALK, skip="Y")
        grid(b, (-0.38, 0.38), (0, 1.30), lambda x, z: (x, -0.36, z), lambda p, u, v: INK)
        return b
    for side in (-1, 1):
        x = side * 0.433
        block(b, x - 0.101, x + 0.101, -0.890, -0.318, 0, 1.15, timber((SALT, CHALK)), r=0.042)
        for z in (() if mid else (0, 1.055)):
            block(b, x - 0.116, x + 0.116, -0.923, -0.63, z, z + 0.105,
                  timber(("A16D47", "EDB777")), r=0.034, bottom=True)
    boards(b, (-0.366, -0.33, 0), (1, 0, 0), (0, 0, 1), 0.732, 1.43, 6,
           lambda i, p, v: mix(INK, TEAL, v * 0.55 + (i % 2) * 0.17))
    # The crown slopes into the tower. Seven separately glazed blocks mark the arch.
    def arch(a, r, y):
        return (r * math.sin(a), y, 1.11 + 0.73 * r * math.cos(a))
    blocks = 5 if mid else 7
    for i in range(blocks):
        arc = [arch(math.pi * ((i + t) / blocks - 0.5), 0.44, -0.862) for t in (0.01, 0.5, 0.99)]
        beam(b, arc, 0.209, 0.214, BRASS if i == blocks // 2 else CHALK, r=0.032, caps=True)
    grid(b, [i / 8 for i in range(-8, 9)], (0, 1),
         lambda x, t: (0.49 * x, -0.84 + 0.41 * t, 1.145 + 0.256 * math.sqrt(1 - x * x) + 0.13 * t),
         lambda p, x, t: RED)
    for x in (() if mid else (-0.285, 0.285)):
        b.pellet((x, -0.361, 0.63), (0.048, 0.046, 0.049), BRASS, segments=6, bands=4, glaze=0.42)
    return b


def shaft(far=False, mid=False):
    b = Sculpture()
    n = 10 if far else 20 if mid else 32
    rings = [(0, 0.696, CHALK), (0.363, 0.654, RED), (0.828, 0.596, CHALK), (1.177, 0.544, CHALK)]
    for (z0, r0, colour), (z1, r1, _) in zip(rings, rings[1:]):
        grid(b, [TAU * i / n for i in range(n + 1)], (0, 1) if far or mid else (0, 0.034, 0.52, 0.963, 1),
             lambda a, t: polar(a, r0 + (r1 - r0) * t + 0.004 * math.sin(math.pi * t), z0 + (z1 - z0) * t),
             lambda p, a, t: shade(colour, 0.948 + 0.09 * wrap(p, 8, 1.2)))
    if not far:
        # Eyelids rolled around three little inset amber windows.
        for a, z in ((0, 0.594), (TAU / 4, 0.522), (-TAU / 4, 0.62)):
            radius = 0.71 - 0.13 * z
            normal = polar(a, 1, 0)
            b.coil([(polar(a, radius - 0.065, z), 0.15), (polar(a, radius + 0.042, z), 0.141)],
                   INK, segments=7 if mid else 12)
            b.pellet(polar(a, radius + 0.041, z), (0.105, 0.105, 0.029), AMBER, aim=normal,
                     segments=5 if mid else 8, bands=3 if mid else 4, glaze=0.62)
            if mid:
                continue
            hoop = [((radius * math.sin(a) + 0.122 * math.cos(t) * math.cos(a),
                      -radius * math.cos(a) + 0.122 * math.cos(t) * math.sin(a), z + 0.122 * math.sin(t)), 0.018)
                    for t in (TAU * i / 12 for i in range(13))]
            b.coil([((x + 0.052 * normal[0], y + 0.052 * normal[1], h), r) for (x, y, h), r in hoop],
                   BRASS, segments=4)
    return b


def gallery(far=False, mid=False):
    b = Sculpture()
    if far:
        turned(b, 10, [(0, 0.535, INK), (0.15, 0.86, TEAL), (0.224, 0.875, INK)])
        return b
    if mid:
        turned(b, 16, [(0, 0.537, INK), (0.137, 0.861, TEAL), (0.217, 0.869, "A96E42")])
        for i in range(16):
            a = TAU * i / 16
            b.coil([(polar(a, 0.778, 0.198), 0.034), (polar(a, 0.804, 0.535), 0.024)], CHALK, segments=3)
        b.coil([(polar(TAU * i / 24, 0.804, 0.538), 0.043) for i in range(25)], TEAL, segments=3)
        return b
    turned(b, 24, [(0, 0.537, INK), (0.020, 0.638, TEAL), (0.105, 0.71, INK),
                   (0.135, 0.869, INK), (0.177, 0.888, TEAL), (0.217, 0.846, "A96E42")])
    for i in range(20):
        a = TAU * i / 20
        b.coil([(polar(a, 0.778, 0.192), 0.028), (polar(a, 0.804, 0.535), 0.022)],
               CHALK, segments=6)
    for r, z, d, clay in ((0.791, 0.372, 0.015, INK), (0.804, 0.538, 0.035, TEAL)):
        b.coil([(polar(TAU * i / 32, r, z), d) for i in range(33)], clay, segments=5)
    return b


def lantern(far=False, mid=False):
    b = Sculpture()
    if far:
        turned(b, 8, [(0, 0.462, INK), (0.135, 0.438, BRASS), (0.72, 0.438, "FFE295"),
                      (0.788, 0.46, TEAL)], closed=False, glaze=0.5)
        return b
    if mid:
        turned(b, 12, [(0, 0.481, INK), (0.134, 0.49, BRASS)])
        turned(b, 16, [(0.128, 0.451, "FFBA39"), (0.43, 0.465, "FFF198"), (0.75, 0.453, "FFC249")],
               glaze=0.46, closed=False)
        for i in range(8):
            a = (i + 0.5) * TAU / 8
            b.coil([(polar(a, 0.469, 0.124), 0.039), (polar(a, 0.469, 0.756), 0.039)], INK, segments=5)
        turned(b, 12, [(0.719, 0.489, BRASS), (0.759, 0.524, INK)])
        return b
    turned(b, 16, [(0, 0.484, INK), (0.055, 0.511, TEAL), (0.132, 0.489, INK),
                   (0.157, 0.454, BRASS)])
    for i in range(8):
        a = (i + 0.5) * TAU / 8
        grid(b, (0, 0.12, 0.43, 0.85, 1), (0, 0.12, 0.55, 0.96, 1),
             lambda u, v: polar(a + u * TAU / 8, 0.452, 0.15 + 0.59 * v),
             lambda p, u, v: mix("F28A30", "FFF2A3", (1 - 2.3 * (v - 0.58) ** 2) * (1 - abs(u - 0.41))),
             glaze=0.61)
        b.coil([(polar(a, 0.46, 0.14), 0.041), (polar(a, 0.46, 0.74), 0.037)], INK, segments=8)
    turned(b, 24, [(0.697, 0.45, INK), (0.719, 0.497, BRASS), (0.76, 0.518, INK)])
    return b


def cap(far=False, mid=False):
    b = Sculpture()
    if far:
        turned(b, 8, [(0, 0.639, INK), (0.083, 0.64, TEAL), (0.416, 0.109, TEAL),
                      (0.632, 0.033, BRASS)])
        return b
    if mid:
        turned(b, 16, [(0, 0.535, INK), (0.032, 0.632, INK), (0.106, 0.647, "499C8F"),
                       (0.378, 0.189, TEAL), (0.449, 0.114, INK), (0.548, 0.064, BRASS)], glaze=0.18)
        b.pellet((0, 0, 0.56), (0.095, 0.095, 0.096), BRASS, segments=8, bands=4, glaze=0.38)
        return b
    turned(b, 24, [(0, 0.535, INK), (0.032, 0.632, INK), (0.077, 0.647, TEAL),
                   (0.11, 0.615, "44988A"), (0.219, 0.425, "308681"), (0.378, 0.189, TEAL),
                   (0.449, 0.114, INK), (0.548, 0.064, BRASS)], glaze=0.18)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        b.coil([(polar(a, r, h), width) for r, h, width in
                [(0.627, 0.104, 0.022), (0.417, 0.236, 0.021), (0.166, 0.412, 0.013),
                 (0.096, 0.436, 0.012)]], "62A799", segments=6)
    b.pellet((0, 0, 0.56), (0.095, 0.095, 0.096), BRASS, segments=10, bands=5, glaze=0.38)
    return b
