"""Crossings. X follows travel. Each plank or stone starts from the recorded deck profile."""

from itertools import pairwise
from math import cos, pi, sin

from kit import BARK, BRASS, FLAX, OAK, PINE, STONES, TEAL

WATER = -0.075
BASE = WATER - 0.02
ROAD = 0.44


def surface(b, left, right, y, depth, thick, tint, face, bevel=0):
    x, z = left
    end, high = right
    b.panel([(x, z - thick), (end, high - thick), (end, high), (x, z)], y, depth, tint, bevel, face)


def upright(b):
    b.plank((0, 0, 0.274), (0.061, 0.061, 0.756), OAK)
    if b.icon:
        return
    b.plank((0, 0, 0.634), (0.098, 0.092, 0.067), TEAL)
    if b.close:
        for z in (0.114, 0.459, 0.521):
            b.hoop((0, 0, z), 0.051, 0.026, 0.022, FLAX, 12, "wood")
        b.disc((0, 0, 0.662), 0.033, 0.026, BRASS, 12)


def timber(b, row):
    deck = row["deck"]
    span = row["span"]
    # A shallow dark bed is continuous across seams. Sloped ends follow the catalogue knots.
    for a, c in pairwise(deck):
        x, z = a
        end, high = c
        dx = end - x
        recess = 0 if b.icon or dx < 0.1 else 0.015
        surface(
            b,
            (x, z - recess),
            (end, high - recess),
            0,
            0.858,
            0.047 if b.icon else 0.073,
            OAK if b.icon else BARK,
            "wood",
        )
        if b.icon or dx < 0.1:
            continue
        # Preserve the deck height at the lip of each plank run, even within a seam.
        for u, v in ((0, 0.007 / dx), (1 - 0.007 / dx, 1)):
            surface(
                b,
                (x + u * dx, z + u * (high - z)),
                (x + v * dx, z + v * (high - z)),
                0,
                0.85,
                0.022,
                PINE,
                "wood",
            )
        n = round(dx * (8 if b.close else 5))
        for i in range(n):

            def point(u, x=x, z=z, dx=dx, dz=high - z):
                return x + u * dx, z + u * dz

            left, right = (
                point(0.009 / dx if i == 0 else (i + 0.021) / n),
                point(1 - 0.009 / dx if i == n - 1 else (i + 0.979) / n),
            )
            surface(
                b,
                left,
                right,
                0,
                0.857,
                0.037,
                b.rng.choice(("a07150", "b18057", "b48457", "996446")),
                "wood",
                0.003,
            )
            if b.close:
                px, pz = point((i + 0.5) / n)
                for y in (-0.263, 0.263):
                    b.disc((px, y, pz - 0.004), 0.009, 0.007, "635842", 8)
        for y in (-0.266, 0.266):
            b.bar((x, y, z - 0.096), (end, y, high - 0.096), 0.109, "81553b", 0.086)
    # The original clear width of 0.74 lies between the inside faces of the lashings.
    for i in range(span + 1):
        x = i - span / 2
        for sign in (-1, 1):
            with b.frame((x, sign * 0.422, 0)):
                b.link("bridge_picket", upright)
            if b.close and i < span:
                b.button((x, sign * 0.456, 0.216), 0.016)
        if not b.icon:
            b.plank((x, 0, 0.055), (0.133, 0.949, 0.096), BARK)
            for sign in (-1, 1):
                b.bar((x, sign * 0.048, -0.049), (x, sign * 0.408, 0.157), 0.058, PINE)
    for side in (-1, 1):
        y = side * 0.422
        path = [
            (deck[0][0] + 0.077, 0.37),
            (deck[2][0], 0.619),
            (deck[3][0], 0.619),
            (deck[-1][0] - 0.077, 0.37),
        ]
        for (x, h), (end, high) in pairwise(path):
            b.bar((x, y, h), (end, y, high), 0.054, "977052", 0.06)
            if not b.icon:
                b.bar((x, y, h - 0.152), (end, y, high - 0.152), 0.037, PINE)
        for x, h in path:
            b.plank((x, y, (h + 0.013) / 2), (0.062, 0.066, h + 0.04), OAK)
            if b.close:
                b.plank((x, y, h + 0.037), (0.089, 0.091, 0.057), TEAL)
    if b.close:
        for end in (-1, 1):
            for x in (-0.13, 0.13):
                b.plank((end * span / 2 + x, -0.438, 0.139), (0.183, 0.027, 0.039), FLAX, 0.003, "wave")


def arch(b):
    n = 12 if b.close else 7 if b.mid else 4
    arc = [(-0.39 * cos(pi * j / n), WATER + 0.36 * sin(pi * j / n)) for j in range(n + 1)]
    b.panel(
        [
            (-0.5, BASE),
            (-0.39, BASE),
            *arc,
            (0.39, BASE),
            (0.5, BASE),
            (0.5, ROAD - 0.032),
            (-0.5, ROAD - 0.032),
        ],
        0,
        0.95,
        "a28974",
        0,
        "stone",
    )
    if b.icon:
        return
    for i in range(n):
        a = pi * (i + 0.032) / n
        d = pi * (i + 0.968) / n
        r = 0.097 if i != n // 2 else 0.113
        points = [
            (-(0.39 + w) * cos(t), WATER + (0.36 + w) * sin(t)) for t, w in ((a, 0), (d, 0), (d, r), (a, r))
        ]
        for sign in (-1, 1):
            b.panel(points, 0.475 * sign, 0.036, STONES[i % 5], 0.005, "stone")
    if b.close:
        for sign in (-1, 1):
            for j in range(5):
                b.box(
                    ((j - 2) * 0.199, sign * 0.484, 0.398),
                    (0.192, 0.025, 0.042),
                    STONES[(j + 1) % 5],
                    0.004,
                    "stone",
                )


def stone(b, row):
    deck = row["deck"]
    span = row["span"]
    for i in range(span):
        with b.frame((i + 0.5 - span / 2, 0, 0)):
            b.link("masonry_arch", arch)
    for i in range(span + 1):
        x = i - span / 2
        if not b.icon:
            b.box((x, 0, 0.047), (0.181, 0.99, 0.274), "9b8979", 0.008, "stone")
            b.box((x, 0, 0.143), (0.192, 1, 0.071), STONES[3], 0.006, "stone")
    for a, c in pairwise(deck):
        x, z = a
        end, high = c
        if z != high:
            # Bank wedge. Its top remains below the paving and its underside in the bank.
            b.panel(
                [(x, BASE), (end, BASE), (end, high - 0.046), (x, z - 0.046)], 0, 0.946, "997f69", 0, "stone"
            )
        recess = 0.012 if b.close else 0
        surface(b, (x, z - recess), (end, high - recess), 0, 0.992, 0.061, "b59d7f", "stone")
        if b.close:
            # Flush nosing where the paving changes pitch. Flush at both banks too.
            for u, v in ((0, 0.008 / (end - x)), (1 - 0.008 / (end - x), 1)):
                surface(
                    b,
                    (x + u * (end - x), z + u * (high - z)),
                    (x + v * (end - x), z + v * (high - z)),
                    0,
                    0.78,
                    0.023,
                    STONES[3],
                    "stone",
                )
            # Flags meet at the walking surface, while the grout below catches the shade.
            for j in range(3):
                sections = 4 * round(end - x) + 1 if j == 1 else round((end - x) * 3)
                for i in range(sections):
                    start = 0.01 / (end - x) if i == 0 else (i + 0.017) / sections
                    finish = 1 - 0.01 / (end - x) if i == sections - 1 else (i + 0.983) / sections
                    surface(
                        b,
                        (x + start * (end - x), z + (high - z) * start),
                        (x + finish * (end - x), z + (high - z) * finish),
                        (j - 1) * 0.255,
                        0.247,
                        0.039,
                        b.rng.choice(STONES),
                        "stone",
                        0.003,
                    )
        for side in (-1, 1):
            y = 0.445 * side
            surface(b, (x, z + 0.26), (end, high + 0.26), y, 0.106, 0.291, "b49b84", "stone", 0.003)
            if b.icon:
                continue
            n = round((end - x) * (5 if b.close else 3))
            for j in range(n):
                start, finish = (j + 0.016) / n, (j + 0.984) / n
                surface(
                    b,
                    (x + start * (end - x), z + (high - z) * start + 0.299),
                    (x + finish * (end - x), z + (high - z) * finish + 0.299),
                    y,
                    0.11,
                    0.083,
                    b.rng.choice(STONES),
                    "stone",
                    0.006,
                )
                if b.close:
                    surface(
                        b,
                        (x + start * (end - x), z + (high - z) * start + 0.187),
                        (x + finish * (end - x), z + (high - z) * finish + 0.187),
                        y,
                        0.109,
                        0.119,
                        b.rng.choice(STONES),
                        "stone",
                        0.004,
                    )
    for end in (-1, 1):
        for y in (-0.445, 0.445):
            x = end * (span / 2 + 0.922)
            b.box((x, y, 0.18), (0.149, 0.11, 0.397), STONES[2], 0.007, "stone")
            if not b.icon:
                b.box((x, y, 0.377), (0.151, 0.11, 0.061), STONES[4], 0.006, "stone")


CROSSINGS = {
    f"crossing_{material}_s{span}": shape
    for material, shape in (("timber", timber), ("stone", stone))
    for span in (1, 2, 3)
}
