"""Landmarks retain the original water source, cave axis and live renderer offsets."""

from math import cos, sin, tau

from envelope import planted
from leaf import almond, cloud
from mathutils.bvhtree import BVHTree
from meadow import SEDGE, blade
from mineral import PEBBLES, banded, block
from shapes11 import mix, stone

MOSS = ("56703e", "a6b765")
POOL = (
    (1.33, -0.014, "73734d"),
    (1.31, 0.022, "83945c"),
    (1.15, 0.069, "a1aa6b"),
    (0.995, 0.068, "787650"),
    (0.95, 0.049, "b8ddae"),
    (0.899, 0.054, "94e9df"),
    (0.652, 0.063, "4dcfda"),
    (0.413, 0.065, "289eb7"),
    (0.12, 0.066, "1686a8"),
)


@planted
def spring(b, row):
    n = 9 if b.icon else 16 if b.mid else 32
    levels = (0, 2, 5, 7) if b.icon else (0, 2, 4, 5, 7, 8) if b.mid else range(9)
    rings, colours = [], []
    for j in levels:
        r, z, tone = POOL[j]
        ring = []
        for i in range(n):
            a = tau * i / n
            edge = r * (1 + (0.021 if r < 1 else 0.047) * sin(5 * a + 0.22))
            offset = 0.1 * max(0, 1 - r)
            ring.append((offset + edge * 0.66 * cos(a), offset + edge * 0.52 * sin(a), z))
            colours.append(mix(tone, "e0ffd8", 0.117 + 0.102 * sin(2 * a)))
        rings.append(ring)
    banded(b, rings, colours, "metal", False)
    # Pale shoulder stones and one low break on the downhill side.
    count = 7 if b.icon else 13 if b.mid else 15
    for i in range(count):
        a = tau * i / count + 0.046 * sin(i * 4.12)
        size = 0.17 + 0.036 * sin(i * 5)
        x, y = 0.675 * cos(a), 0.545 * sin(a)
        h = 0.12 + 0.067 * cos(3 * a) + 0.059 * (1 + sin(a))
        s = 4 if b.icon else 6 if b.mid else 9
        shape = (
            ((1, 0), (0.68, h))
            if b.icon
            else ((0.884, 0), (1, h * 0.52), (0.59, h))
            if b.mid
            else ((0.78, 0), (1, h * 0.36), (0.913, h * 0.77), (0.663, h))
        )
        with b.frame((x, y, 0), turn=a):
            stone(
                b,
                (0, 0, 0),
                size * 0.87,
                size * (1.54 if b.icon else 1.042),
                shape,
                ("f0e5d3", "d9cdb8", "e4d6c7", "f7e8ca")[i % 4],
                s,
                a,
                0.238,
                True,
            )
        if b.close and i % 3 == 1:
            cloud(b, (x * 0.88, y * 0.92, h * 0.79), (0.066, 0.062, 0.041), MOSS, 6, a, False)
    if not b.icon:
        stone(
            b,
            (0.1, 0.1, 0.062),
            0.031,
            0.026,
            ((0.9, 0), (1, 0.009), (0.36, 0.02)),
            "dafbfa",
            8 if b.close else 4,
        )
        for radius, lo, hi in ((0.089, 0, tau), (0.188, -2.8, 1.71), (0.29, -2.1, -0.32)):
            steps = 17 if b.close else 9
            loop = lo == 0
            path = [
                (0.1 + radius * cos(a), 0.1 + 0.78 * radius * sin(a), 0.068)
                for a in (lo + (hi - lo) * j / steps for j in range(steps + int(not loop)))
            ]
            b.cord(path, 0.0072, "def8eb", 5, "metal", loop)
        for x, y, r, turn in ((-0.258, -0.14, 0.092, 0.18), (-0.15, -0.24, 0.067, 2.1)):
            edge = [
                (
                    x + (r if i else 0.24 * r) * cos(turn + i * tau / 12),
                    y + 0.85 * (r if i else 0.24 * r) * sin(turn + i * tau / 12),
                )
                for i in range(12)
            ]
            b.plate(edge, 0.063, 0.073, "8eb163", 0, "clay")
        if b.close:
            for j in range(7):
                a = j * tau / 7
                almond(
                    b,
                    (-0.25, -0.14, 0.073),
                    (-0.25 + 0.057 * cos(a), -0.14 + 0.049 * sin(a), 0.104 + 0.021 * (j % 2)),
                    0.019,
                    "ffe6cb",
                )
            cloud(b, (-0.25, -0.14, 0.11), (0.023, 0.023, 0.02), ("dd8731", "ffcc64"), 6, 0, False)
    for i in range(2 if b.icon else 4):
        x, y, h = ((-0.44, 0.30, 0.46), (-0.36, 0.36, 0.53), (-0.49, 0.21, 0.36), (-0.30, 0.42, 0.382))[i]
        if b.icon or i > 1:
            blade(b, x, y, 0.021, 0.046, h, i * 0.92, 0.084, 0, SEDGE)
        else:
            top = (x - 0.054 + i * 0.103, y, 0.91 * h)
            b.cord([(x, y, 0.029), top], 0.014, "adbb6e", 5)
            cloud(b, top, (0.029, 0.029, 0.078), ("734b36", "a96540"), 6, float(i), False)
            if b.close:
                for j in range(3):
                    blade(b, x, y, 0.025, 0.028, 0.29 + j * 0.05, tau * j / 3, 0.107, 0.025, SEDGE)


# Outer crown, brow and shaded return. A tucked underside seals the shell.
CAVE = (
    (0.18, 1.066, 0.17, 0.14, "8a8375"),
    (0.74, 0.797, 0.683, 0.36, "bfb7a7"),
    (1.12, 0.452, 0.972, 0.46, "d7c9ac"),
    (1.196, 0.192, 1.084, 0.517, "e0d4b5"),
    (1.17, -0.081, 1.071, 0.491, "e6d8bf"),
    (1.118, -0.339, 1.022, 0.427, "c8b79c"),
    (0.976, -0.557, 0.91, 0.364, "e0c8a5"),
    (0.811, -0.713, 0.804, 0.272, "f2dabb"),
    (0.683, -0.752, 0.729, 0.182, "c3a581"),
    (0.633, -0.674, 0.661, 0.144, "8f7965"),
    (0.615, -0.544, 0.605, 0.126, "654c40"),
    (0.583, -0.371, 0.515, 0.108, "433732"),
    (0.509, -0.161, 0.446, 0.097, "332c29"),
    (0.449, 0.077, 0.351, 0.075, "211c1b"),
    (0.17, 0.28, 0.172, 0.052, "181415"),
)


@planted
def cave(b, row):
    n = 9 if b.icon else 17 if b.mid else 32
    levels = (0, 3, 7, 10, 14) if b.icon else (0, 1, 3, 5, 7, 8, 10, 12, 14) if b.mid else range(len(CAVE))
    rings, colours = [], []
    for j in levels:
        w, y, h, d, tone = CAVE[j]
        ring = []
        for i in range(n):
            a = tau * i / n
            f = sin(a)
            bump = 0.062 * sin(a * 5 + 0.19 * j) + 0.029 * sin(a * 8 - 0.269 * j)
            rough = 1 + bump * (0.285 if j > 7 else 1)
            x = cos(a) * w * rough + 0.046 * f
            v = y + (0.209 if j >= 7 else -0.06 + j * 0.034) * max(0, f)
            z = h * f * rough if f > 0 else d * f
            ring.append((x, v, z))
            lichen = 0 if j >= 7 else max(0, min(1, (f - 0.52) * 1.89 + 0.38 * sin(8 * a + j * 1.19)))
            colours.append(
                mix(tone, "8fa458", lichen * 0.9) if f > 0.19 else mix(tone, "695e51", 0.26 * (j < 9))
            )
        rings.append(ring)
    banded(b, rings, colours, "stone", True)
    # Stop the studio floor showing through the recess at the map pitch.
    cloud(
        b,
        (0.015, -0.044, 0.047),
        (0.59, 0.475, 0.55),
        ("1a1415", "302522"),
        6 if b.icon else 10 if b.mid else 15,
        0.04,
        b.close,
    )
    # An earthen return under the lip and stepped rocks against the flanks.
    stone(
        b,
        (0, -0.388, -0.054),
        0.717,
        0.512,
        ((0.95, 0), (1, 0.066), (0.896, 0.095)),
        "453730",
        8 if b.icon else 22,
        0.17,
        0.05,
    )
    for i, (x, y, w, d, h) in enumerate(
        (
            (-1.054, 0.001, 0.362, 0.347, 0.546),
            (1.069, -0.045, 0.371, 0.302, 0.46),
            (-0.807, 0.532, 0.33, 0.32, 0.56),
            (0.681, 0.622, 0.363, 0.314, 0.602),
            (-1, -0.531, 0.27, 0.247, 0.324),
            (1.043, -0.522, 0.206, 0.193, 0.263),
            (-0.799, -0.787, 0.119, 0.101, 0.138),
        )
    ):
        if b.icon and i >= 2:
            break
        block(b, x, y, w, d, h, 0.52 * i, PEBBLES[i % 4], True)
    if b.icon:
        return
    skin = BVHTree.FromPolygons(b.positions, b.faces)
    for i, (x, y) in enumerate(
        ((-0.41, -0.03), (-0.482, -0.17), (0.734, 0.08), (0.688, 0.163), (-1.05, -0.118), (0.982, -0.09))
    ):
        p, _, _, _ = skin.ray_cast((x, y, 2), (0, 0, -1))
        cloud(b, p, (0.111, 0.12, 0.047), MOSS, 7 if b.close else 4, 0.31 * i, False)
        if b.close:
            for j in range(2):
                u = p.x + 0.082 * cos(j * 3.14)
                v = p.y + 0.07 * sin(i * 2.17)
                q, _, _, _ = skin.ray_cast((u, v, 2), (0, 0, -1))
                cloud(b, q, (0.064, 0.043, 0.037), MOSS, 6, 0.78 * j, False)
    for i in range(9 if b.close else 4):
        side = 1 if i % 2 else -1
        blade(
            b,
            side * (1.13 + 0.124 * cos(i * 1.3)),
            -0.349 + 0.086 * sin(i),
            -0.009,
            0.034,
            0.34 + 0.083 * sin(2.4 * i),
            i * 2.4,
            0.107,
            0.029,
            SEDGE,
        )


LANDMARKS = {"spring": spring, "cave": cave}
