"""Timber shell, entrance and shuttered windows."""

from math import cos, pi, sin

import fittings
from roof import COPPER, DECK, OAK, SALT

PINE = "ae805b"
DEEP = "4d332b"
SHUTTER = "387263"
HONEY = "f6c77d"
BRASS = "e7ae5c"


def frame(b):
    b.box((0, 0, 0.106), (3, 2, 0.212), "a98870", 0.017, "stone")
    # The backing sits far enough inside to clear a partly open leaf.
    b.box((0, 0.223, 0.845), (2.944, 1.515, 1.345), PINE, 0.008, "boards")
    for sign in (-1, 1):
        b.box((sign * 0.914, -0.736, 0.835), (1.12, 0.478, 1.35), PINE, 0.008, "boards")
    b.box((0, -0.548, 0.78), (0.723, 0.05, 1.16), "35231f")
    with b.frame(turn=pi / 2):
        b.panel([(-0.97, 1.44), (0.97, 1.44), (0, 2.51)], 0, 2.94, PINE, 0.006, "boards")
    if b.icon:
        return
    for turn in range(4):
        w, d = (1.47, 0.975) if turn % 2 == 0 else (0.975, 1.47)
        with b.frame(turn=turn * pi / 2):
            if b.close:
                count = (7, 5)[turn % 2]
                span = (w * 2 + 0.05) / count
                for j in range(count):
                    b.box(
                        ((j - count / 2 + 0.5) * span, -d - 0.004, 0.102),
                        (span - 0.006, 0.074, 0.19),
                        ("c39878", "be9178", "b98872")[j % 3],
                        0.009,
                        "stone",
                    )
            b.box((-w + 0.021, -d + 0.019, 0.835), (0.117, 0.117, 1.325), OAK, 0.009, "wood")
            b.box((0, -d, 1.446), (2 * w, 0.118, 0.134), OAK, 0.008, "wood")
            b.box((0, -d, 0.225), (2 * w, 0.084, 0.085), "82563d", 0.006, "wood")
            if turn % 2:
                with b.frame((0, -d, 1.821), tilt=pi / 2):
                    b.lathe((0, 0, 0), [(0.234, 0), (0.236, 0.062)], DEEP, sides=28)
                    b.lathe((0, 0, 0), [(0.19, 0.06), (0.19, 0.08)], HONEY, "glass", 28)
                    b.lathe(
                        (0, 0, 0),
                        [(0.169, 0.071), (0.168, 0.098), (0.198, 0.11), (0.219, 0.093), (0.22, 0.055)],
                        SALT,
                        sides=28,
                        closed=True,
                    )
                    for angle in (0, pi / 2):
                        with b.frame(turn=angle):
                            b.box((0, 0, 0.092), (0.351, 0.027, 0.021), OAK, 0.004, "wood")


def arc(r, n, rise=1):
    return [(r * cos(pi * i / n), r * rise * sin(pi * i / n)) for i in range(n + 1)]


def saddle(b, n):
    """Fold a strip over the cut where the barrel intersects the pitched roof."""
    section = ((0.477, -0.10), (0.52, -0.10), (0.535, -0.065), (0.535, 0.052), (0.477, 0.052))
    vertices, faces = [], []
    m = len(section)
    for i in range(n + 1):
        a = pi * i / n
        for j, (radius, offset) in enumerate(section):
            x, z = radius * cos(a), radius * sin(a)
            y = 1.201 + (z + 1.562 - 2.636) / 0.94 + offset
            vertices.append((x, y, z))
            if i:
                k, p = i * m + j, i * m + (j + 1) % m
                faces.append((k, p, p - m, k - m))
    faces.extend([tuple(range(m)), tuple(range(n * m, (n + 1) * m))])
    b.solid(vertices, faces, "57887f", 0, "metal")


def hood(b):
    n = 24 if b.close else 10 if not b.icon else 6
    with b.frame((0, -1.201, 1.562)):
        cheek = arc(0.425, n) + [(-0.425, -0.246), (0.425, -0.246)]
        b.panel(cheek, 0.301, 0.609, OAK, 0.005, "wood")
        b.panel(arc(0.489, n) + arc(0.417, n)[::-1], 0.368, 0.944, COPPER, 0.008, "metal")
        b.panel(arc(0.351, n, 0.965), -0.021, 0.041, HONEY, 0, "glass")
        if b.icon:
            return
        saddle(b, n)
        b.panel(arc(0.394, n) + arc(0.325, n)[::-1], -0.042, 0.067, SALT, 0.006, "wood")
        b.panel(arc(0.493, n) + arc(0.445, n)[::-1], -0.102, 0.038, "73a096", 0.005, "metal")
        b.box((0, -0.034, -0.016), (0.812, 0.075, 0.06), SALT, 0.008, "wood")
        for i in range(-2, 3):
            with b.frame(roll=i * pi / 6):
                b.box((0, -0.058, 0.161), (0.024, 0.028, 0.333), SALT, 0.004, "wood")
        b.panel(arc(0.089, n), -0.081, 0.039, BRASS, 0.005, "metal")
        for i in range(-3, 4, 1 if b.close else 2):
            with b.frame(roll=i * pi / 8):
                b.box((0, 0.36, 0.49), (0.019, 0.902, 0.029), "65938a", 0.005, "metal")
        if b.close:
            for i in range(-4, 5):
                with b.frame(roll=i * pi / 8), b.frame((0, -0.12, 0.468), tilt=pi / 2):
                    b.lathe((0, 0, 0), [(0.012, -0.005), (0.012, 0.004), (0.008, 0.01)], BRASS, "metal", 10)


def porch(b):
    hood(b)
    b.box((0, -1.174, 0.062), (0.93, 0.481, 0.124), "bb9676", 0.021, "stone")
    b.box((0, -1.096, 0.158), (0.818, 0.353, 0.107), "dcbb91", 0.014, "stone")
    if b.close:
        b.box((0, -1.411, 0.063), (0.833, 0.015, 0.074), "c4a281", 0.005, "wave")
    with b.frame((0.318, -1.021, 0.786), turn=-0.69):
        b.box((-0.316, 0, 0), (0.637, 0.054, 1.154), "84472e", 0.008, "wood")
        if b.close:
            fittings.handle(b)
            for i in range(5):
                b.box(
                    (-0.062 - i * 0.126, -0.029, 0),
                    (0.123, 0.036, 1.137),
                    ("ac6842", "ab6746", "ae6946")[i % 3],
                    0.004,
                    "wood",
                )
        if not b.icon:
            for z in (-0.392, 0.39):
                b.box((-0.157, -0.052, z), (0.34, 0.023, 0.045), DECK, 0.004, "metal")
            with b.frame((-0.527, -0.062, -0.059), tilt=pi / 2):
                b.lathe(
                    (0, 0, 0), [(0.025, 0), (0.042, 0.023), (0.039, 0.052), (0.025, 0.057)], BRASS, "metal"
                )
    for sign in (-1, 1):
        b.box((sign * 0.367, -1.021, 0.827), (0.105, 0.169, 1.269), OAK, 0.009, "wood")
        if not b.icon:
            b.box((sign * 0.367, -1.043, 0.273), (0.137, 0.176, 0.142), "a26747", 0.006, "wood")
            b.box((sign * 0.367, -1.109, 0.82), (0.044, 0.027, 0.982), "996346", 0.005, "wood")
        if b.close:
            b.box((sign * 0.367, -1.077, 1.314), (0.133, 0.159, 0.088), "ae704e", 0.006, "wood")
            for z in (0.282, 1.309):
                fittings.tack(b, sign * 0.367, -1.132 if z < 1 else -1.157, z, 0.017)
    b.box((0, -1.109, 1.405), (0.889, 0.264, 0.112), "895035", 0.008, "wood")
    if b.close:
        b.box((0, -1.241, 1.401), (0.828, 0.016, 0.072), "ad6946", 0.004, "wave")


def window(b, planted):
    if b.icon:
        b.box((0, -0.04, 0), (0.865, 0.104, 0.726), SHUTTER)
        b.box((0, -0.101, 0), (0.49, 0.046, 0.62), HONEY, 0, "glass")
        return
    b.box((0, -0.053, 0), (0.627, 0.12, 0.761), DEEP, 0.008, "wood")
    b.box((0, -0.108, 0), (0.503, 0.062, 0.621), HONEY, 0.009, "glass")
    for s in (-1, 1):
        b.box((0, -0.123, s * 0.323), (0.569, 0.105, 0.058), SALT, 0.006, "wood")
        b.box((s * 0.258, -0.121, 0), (0.054, 0.104, 0.607), SALT, 0.006, "wood")
        x = s * 0.386
        b.box((x, -0.071, 0), (0.142, 0.093, 0.693), SHUTTER, 0.006, "wood")
        for z in (-0.245, 0.245):
            b.box((x, -0.125, z), (0.157, 0.03, 0.047), "589282", 0.005, "wood")
    b.box((0, -0.154, 0), (0.03, 0.044, 0.606), SALT, 0.005, "wood")
    b.box((0, -0.155, 0), (0.485, 0.038, 0.03), SALT, 0.004, "wood")
    b.box((0, -0.091, 0.402), (0.703, 0.209, 0.076), OAK, 0.009, "wood")
    b.box((0, -0.165, -0.389), (0.721, 0.337 if planted else 0.277, 0.082), "b56a4c", 0.009, "wood")
    if b.close:
        fittings.hardware(b)
        fittings.curtains(b)
    if planted:
        fittings.garden(b)


def casements(b):
    for i, (reach, centres) in enumerate(
        ((0.975, (-0.929, 0.929)), (1.473, (-0.3,)), (0.98, (0,)), (1.473, (0,)))
    ):
        with b.frame(turn=i * pi / 2):
            for x in centres:
                with b.frame((x, -reach, 0.823)):
                    window(b, i == 0 and x > 0)
            if i == 1 and not b.icon:
                with b.frame((0.506, -reach, 0)):
                    fittings.floats(b)
