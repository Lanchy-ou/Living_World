"""Two silhouettes of orchard trees, wind-pruned pines and glazed berry thickets."""

from math import cos, hypot, sin, tau

from envelope import planted
from leaf import almond, cloud, sprays
from mathutils import Vector
from shapes11 import grade, loft, mix

LEAF = {
    "a": ("315745", "83ac63"),
    "c": ("2b5148", "72aa75"),
    "small_a": ("426239", "b6ca70"),
    "small_b": ("355c40", "8bb76a"),
    "fruit": ("51682f", "c2cc61"),
}
HEDGE = {"a": ("3f6239", "aec966"), "b": ("30513f", "8ebc78"), "c": ("415d30", "bacb6c")}
NEEDLES = {
    "a": ("244c49", "82b08c"),
    "b": ("2b4c3d", "8fb478"),
    "c": ("1f4145", "78a29c"),
    "small_a": ("305445", "9aba87"),
    "small_b": ("2b483d", "8ab08b"),
}
BARK = "886448"
SHOOTS = ("bace70", "a4c263", "8baa56")


def trunk(b, w, h, lean):
    n = 4 if b.icon else 7 if b.mid else 13
    profile = (
        ((-0.03, 1.29), (1, 0.63))
        if b.icon
        else ((-0.03, 1.35), (0.36, 0.88), (0.91, 0.64), (1, 0.76))
        if b.mid
        else ((-0.03, 1.43), (0.095, 1.13), (0.27, 0.93), (0.59, 0.82), (0.88, 0.61), (1, 0.72))
    )
    rings = []
    for t, s in profile:
        ring = []
        for i in range(n):
            a = tau * i / n + t * 0.32
            r = w * s * (1 + 0.12 * sin(5 * a + 0.2 * t))
            ring.append(
                (r * cos(a) + lean * t * t, r * sin(a) + 0.14 * w * sin(5 * t), t * h if t > 0 else -0.03)
            )
        rings.append(ring)
    first, corner = len(b.faces), len(b.corners)
    loft(b, rings, BARK, "wood", True)
    grade(b, first, corner, lambda p: mix("543b30", "ae7b52", 0.56 + 0.27 * cos(4.1 * p.y / w + 1.7 * p.z)))
    if not b.close:
        return
    for i in range(5):
        a = 1.2566 * i + 0.28
        with b.frame(turn=a):
            b.solid(
                [
                    (x * w, y * w, z * w)
                    for x, y, z in (
                        (0.58, -0.51, -0.09),
                        (0.39, 0.48, -0.09),
                        (2.24, 0.32, -0.09),
                        (2.37, -0.25, -0.09),
                        (0.64, -0.21, 2.7),
                        (0.74, 0.4, 2.62),
                        (2.01, 0.18, 0.32),
                        (2.08, -0.22, 0.26),
                    )
                ],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
                BARK,
                0,
                "wood",
                True,
            )
            if i % 2:
                almond(b, (1.24 * w, 0, 0.43 * w), (2.48 * w, 0.3 * w, w * 1.62), w * 0.34, "92ab58")


def cheeks(b, v):
    if v == "fruit":
        # Broader and lower on the picking side. Leave all eight live sockets clear.
        return [
            (-0.04, 0.016, 1.31, 0.37, 0.357, 0.319),
            (-0.41, 0.056, 1.006, 0.34, 0.334, 0.30),
            (0.394, 0.043, 1.014, 0.36, 0.32, 0.315),
            (0.037, -0.276, 0.977, 0.298, 0.313, 0.288),
            (-0.048, 0.317, 1.061, 0.367, 0.318, 0.296),
        ]
    start = {"a": -0.37, "c": 0.364, "small_a": -0.344, "small_b": 0.274}[v]
    lobes = [(0.017, 0.014, 1.27, 0.349, 0.34, 0.349)]
    for i in range(4):
        a = start + tau * i / 4 + b.rng.uniform(-0.22, 0.22)
        r = b.rng.uniform(0.245, 0.321)
        w = b.rng.uniform(0.297, 0.348)
        lobes.append((r * cos(a), r * sin(a), b.rng.uniform(0.935, 1.11), w, w * 0.963, w * 0.88))
    return lobes


@planted
def broadleaf(b, row):
    v = row["variant"]
    fruit = v == "fruit"
    tones = LEAF[v]
    lean = b.rng.uniform(-0.057, 0.057)
    trunk(b, 0.118 if fruit else 0.087, 0.833, lean)
    lobes = cheeks(b, v)
    if b.icon:
        # A single ball would hide six of the original fruit slots.
        if fruit:
            for i, (x, y, z, w, d, h) in enumerate(lobes):
                cloud(b, (x, y, z), (w, d, h), tones, 7 if not i else 6, i * 1.462, False)
        else:
            cloud(b, (0.01, 0, 1.14), (0.56, 0.563, 0.476), tones, 7, 1.2, False)
        return
    for x, y, z, *_ in lobes[1:]:
        b.cord(
            [(0.27 * lean, 0, 0.434), (0.6 * lean + 0.52 * x, 0.46 * y, 0.638), (x, y, z - 0.102)],
            0.041 if fruit else 0.036,
            BARK,
            6,
            "wood",
        )
    start = len(b.faces)
    for i, (x, y, z, w, d, h) in enumerate(lobes):
        cloud(b, (x, y, z), (w, d, h), tones, 13 if b.close else (7 if not i else 6), i * 1.462, b.close)
        if b.close and (not fruit or i not in (1, 3)):
            for j in (-1, 1) if i == 0 else (1,):
                a = i * 1.571 + 0.47 + j * 0.7
                r = w * 0.46
                cloud(
                    b,
                    (x + 0.75 * w * cos(a), y + 0.75 * d * sin(a), z + 0.372 * h),
                    (r, r * 0.97, r * 0.85),
                    tones,
                    6,
                    a,
                    False,
                )
    if b.close:
        sprays(b, (0, 0, 1.12), 0.139, SHOOTS, 10, start, fruit)


@planted
def bush(b, row):
    v = row["variant"]
    tones = HEDGE[v]
    if b.icon:
        cloud(b, (0, 0, 0.18), (0.295, 0.283, 0.2), tones, 6, 1.04, False)
        return
    lobes = [(0.02, 0.008, 0.187, 0.184, 0.19)]
    phase = b.rng.uniform(0.2, 2.6)
    for i in range(4):
        a = phase + tau * i / 4
        s = b.rng.uniform(0.129, 0.164)
        lobes.append((0.148 * cos(a), 0.152 * sin(a), s * 0.77, s, s * 0.88))
    for i, (x, y, z, r, h) in enumerate(lobes):
        cloud(b, (x, y, z), (r, r * 0.947, h), tones, 10 if b.close else 5, phase + i, b.close)
    if b.close:
        sprays(b, (0, 0, 0.17), 0.093, SHOOTS, 6)
    if v == "c":
        for i in range(8 if b.close else 4):
            x, y, z, r, h = lobes[i % 4 + 1]
            a = phase + 1.571 * (i % 4) + (-0.32 if i < 4 else 0.39)
            centre = (x + 0.69 * r * cos(a), y + 0.69 * r * sin(a), z + 0.69 * h)
            cloud(b, centre, (0.024, 0.024, 0.025), ("983b31", "ed8152"), 5 if b.close else 4, a, False)


def tier(b, z, w, h, index, v, centre):
    lobes = max(5, 9 - index)
    phase = 0.39 * index + b.rng.random() * 0.25
    rings = []
    cx, cy = centre
    if b.icon:
        n = 4
        profile = ((0.48, 0.064), (1, 0.02), (0.11, 1))
    elif b.mid:
        n = 10
        profile = ((0.56, 0.087), (1, 0.02), (0.62, 0.49), (0.09, 1))
    else:
        n = 3 * lobes
        profile = ((0.49, 0.098), (0.84, 0.033), (1, 0.071), (0.77, 0.288), (0.44, 0.625), (0.065, 1))
    for s, t in profile:
        ring = []
        for i in range(n):
            a = tau * i / n + phase
            blade = cos((a - phase) * (lobes if b.close else 5))
            curl = sin(a * 3 + index)
            r = w * s * (1 + (0.10 * blade + 0.048 * curl) * (1 - t))
            ring.append(
                (
                    cx + r * cos(a) + 0.06 * w * t,
                    cy + r * sin(a),
                    z + h * (t - (0.113 * blade + 0.061 * curl) * s * (1 - t)),
                )
            )
        rings.append(ring)
    first, corner = len(b.faces), len(b.corners)
    low, high = NEEDLES[v]
    loft(b, rings, low, "stone", True)
    grade(
        b,
        first,
        corner,
        lambda p: mix(
            low,
            high,
            0.89 * (hypot(p.x - cx, p.y - cy) / w) ** 2
            - 0.198
            + 0.063 * index
            + (0.41 if index >= 3 else 0.05) * (p.z - z) / h,
        ),
    )


@planted
def pine(b, row):
    v = row["variant"]
    trunk(b, 0.071, 0.564, 0.015)
    levels = 2 if b.icon else 4 if b.mid else 5
    for i in range(levels):
        t = i / (levels - 1)
        w = (0.515 - 0.341 * t) * (1 + 0.064 * sin(t * 10))
        height = (0.77 - 0.38 * t) if not b.icon else 1.05
        base = 0.386 + t * (2.04 - height - 0.386)
        tier(b, base, w * (1.43 if b.icon and i else 1), height, i, v, (0.05 * t**2, 0.027 * sin(t * 4)))
    if b.close:
        for i in range(7):
            a = tau * i / 7
            b.cord(
                [
                    (0, 0, 0.279),
                    (0.115 * cos(a), 0.115 * sin(a), 0.434),
                    (0.21 * cos(a), 0.21 * sin(a), 0.51),
                ],
                0.016,
                BARK,
                4,
                "wood",
            )
        for i in range(4):
            a = 1.571 * i + 0.3
            p = Vector((0.04, 0, 1.91))
            almond(b, p, p + Vector((0.054 * cos(a), 0.054 * sin(a), 0.089)), 0.023, NEEDLES[v][1])


TREES = {
    **{"broadleaf_" + v: broadleaf for v in LEAF if v != "fruit"},
    **{"bush_" + v: bush for v in HEDGE},
    **{"conifer_" + v: pine for v in NEEDLES},
    "tree_fruit": broadleaf,
}
