"""Town and village market furniture, in catalogue tile frames."""

from math import cos, pi, sin, tau

from kit import BARK, BONE, BRASS, FLAX, IRON, OAK, PEWTER, PINE, STONES, TEAL
from township import APRICOT, INDIGO, WINE

AQUA = "557e81"
MORTAR = "8e7a6e"


def bucket(b):
    b.lathe(
        (0, 0, 0),
        [(0.082, 0), (0.109, 0.148), (0.108, 0.176), (0.091, 0.176), (0.077, 0.026)],
        PINE,
        "wood",
        14,
    )
    for h in (0.038, 0.139):
        b.hoop((0, 0, h), 0.096 + h * 0.138, 0.021, 0.015, PEWTER, 14)
    if b.close:
        b.cord(
            [(0.104 * cos(i * pi / 8), 0, 0.147 + 0.115 * sin(i * pi / 8)) for i in range(9)],
            0.009,
            PEWTER,
            5,
        )


def well(b, row):
    """A stone shaft with an oak windlass, a short rope and a plank canopy."""
    if b.icon:
        b.hoop((0, 0, 0), 0.466, 0.126, 0.449, "bd9e80", 20, "stone")
        b.disc((0, 0, 0.221), 0.353, 0.041, "315764", 20)
    else:
        b.hoop((0, 0, 0.003), 0.412, 0.083, 0.364, MORTAR, 32, "stone")
        b.disc((0, 0, 0.177), 0.337, 0.024, AQUA, 32, "metal")
        for j in range(3 if b.close else 2):
            if b.mid:
                b.hoop((0, 0, 0.182 * j), 0.438, 0.117, 0.172, STONES[2 * j], 24, "stone")
                continue
            for i in range(11):
                a = tau * (i + j * 0.5) / 11
                with b.frame((0.395 * cos(a), 0.395 * sin(a), 0.062 + j * 0.119), turn=a):
                    b.plank((0, 0, 0), (0.088, 0.219, 0.112), b.rng.choice(STONES), 0.009, "stone")
        if b.mid:
            b.hoop((0, 0, 0.354), 0.467, 0.152, 0.094, BONE, 24, "stone")
        else:
            for i in range(12):
                a = i * tau / 12
                points = [
                    (r * cos(a + d), r * sin(a + d))
                    for r, d in ((0.312, 0.006), (0.471, 0.006), (0.471, 0.515), (0.312, 0.515))
                ]
                b.plate(points, 0.339, 0.452, b.rng.choice(STONES), 0.009, "stone")
    for sign in (-1, 1):
        b.plank((sign * 0.376, 0, 0.762), (0.08, 0.124, 0.834), OAK)
        if not b.icon:
            b.plank((sign * 0.376, 0, 1.14), (0.071, 0.512, 0.082), PINE)
            b.bar((0.371 * sign, 0, 0.963), (0.158 * sign, 0, 1.185), 0.051, OAK)
            b.plank((sign * 0.373, 0, 0.474), (0.109, 0.142, 0.092), IRON)
        with b.frame((0, -sign * 0.35, 1.114), turn=0 if sign == 1 else pi, tilt=0.617):
            if b.icon:
                b.box((0, 0.212, 0), (0.955, 0.458, 0.092), INDIGO)
            else:
                for i in range(6):
                    b.plank(
                        ((i - 2.5) * 0.152, 0.214, 0),
                        (0.148, 0.457, 0.055),
                        TEAL if i % 2 else INDIGO,
                        0.005,
                        "boards",
                    )
                for x in (-0.461, 0.461):
                    b.plank((x, 0.214, 0.024), (0.04, 0.482, 0.083), OAK)
    if b.icon:
        return
    b.plank((0, 0, 1.394), (0.994, 0.099, 0.091), "c76b4c")
    with b.frame((-0.444, 0, 0.84), roll=pi / 2):
        b.disc((0, 0, 0), 0.063, 0.925, PINE, 16, "wood")
        b.disc((0, 0, 0.335), 0.085, 0.199, FLAX, 16)
        if b.close:
            for i in range(7):
                b.hoop((0, 0, 0.341 + i * 0.026), 0.097, 0.021, 0.021, "d5aa6b", 18)
        b.plank((0.064, 0, 0.942), (0.19, 0.033, 0.034), IRON)
        b.disc((0.142, 0, 0.94), 0.022, 0.101, PINE, 10, "wood")
    b.cord([(0, 0.071, 0.819), (0, 0.042, 0.285)], 0.013, FLAX)
    with b.frame((-0.195, -0.294, 0.447)):
        bucket(b)


def produce_box(b, index):
    b.plank((0, 0, 0.035), (0.367, 0.341, 0.066), OAK)
    for sign in (-1, 1):
        b.plank((0, sign * 0.161, 0.076), (0.378, 0.026, 0.083), PINE)
        b.plank((sign * 0.177, 0, 0.076), (0.028, 0.317, 0.088), PINE)
    colour = ("b75640", "95a25f", "d89247", "9b667c", "d6b26e")[index]
    if b.close:
        for j in range(3):
            for k in range(3):
                x, y = (j - 1) * 0.1, (k - 1) * 0.094
                b.bead((x, y, 0.128), 0.054, colour, 8)
                if (j + k) % 2:
                    b.plank((x + 0.016, y, 0.186), (0.049, 0.024, 0.014), "678059", 0)
        for x in (-0.054, 0.048):
            b.bead((x, 0.022, 0.206), 0.052, colour, 8)
    else:
        b.plank((0, 0, 0.126), (0.293, 0.235, 0.094), colour, 0.026, "clay")


def fabric(b, x, width, front, back, high, low, tint):
    def point(j):
        t = j / 5
        return front + (back - front) * t, low + (high - low) * t - 0.058 * sin(pi * t)

    outline = [point(i) for i in range(6)] + [(y, z - 0.029) for y, z in (point(i) for i in range(5, -1, -1))]
    with b.frame((x, 0, 0), turn=pi / 2):
        b.panel(outline, 0, width, tint, 0.003)
    a = width / 2
    with b.frame((x, 0, 0)):
        b.panel(
            [(-a, 0), (-a, -0.053), (-0.52 * a, -0.103), (0, -0.12), (0.52 * a, -0.103), (a, -0.053), (a, 0)],
            front,
            0.026,
            tint,
            0.003,
        )


def booth(b, row):
    produce = row["node"] == "stall_produce"
    half, depth, top = (0.8, 0.3, 0.58) if produce else (0.85, 0.4, 0.60)
    back, front = depth + 0.023, -0.09 if produce else -0.446
    low, high = (1.244, 1.404) if produce else (1.26, 1.62)
    b.plank((0, 0, top - 0.063), (2 * half, 2 * depth, 0.126), OAK)
    for side in (-1, 1):
        for k in (-1, 1):
            h = high - 0.117 if k == 1 else top if produce else low - 0.091
            b.plank((side * (half - 0.041), k * (depth - 0.036), h / 2), (0.068, 0.065, h), OAK)
    if b.icon:
        with b.frame((0, (front + back) / 2, (high + low) / 2), tilt=0.36):
            b.box((0, 0, 0), (2 * half + 0.07, back - front + 0.108, 0.071), BONE if produce else TEAL)
        b.box((0, -0.07, top + 0.081), (1.53, 0.374, 0.163), APRICOT)
        return
    b.plank(
        (0, -depth - 0.006, top - 0.204),
        (2 * half - 0.061, 0.043, 0.234),
        "854941" if produce else "3e5f65",
        0.006,
        "boards",
    )
    b.plank((0, -depth - 0.036, top - 0.102), (2 * half - 0.063, 0.018, 0.026), BONE, 0.003, "wave")
    for j in range(4):
        with b.frame(((j - 1.5) * 0.389, -0.092, top + 0.003)):
            produce_box(b, j if produce else 4 - j)
    w = (half * 2 + 0.134) / 8
    for j in range(8):
        tint = ("dabc91", "b99162")[j % 2] if produce else ("ac5441", "dbc098")[j % 2]
        with b.frame((0, 0, low)):
            fabric(b, (j - 3.5) * w, w - 0.001, front, back, high - low, 0, tint)
    for sign in (-1, 1):
        x = (half - 0.041) * sign
        b.bar((x, front + 0.021, low - 0.111), (x, back - 0.031, high - 0.117), 0.057, OAK)
        if b.close:
            for h in (0.308, top - 0.07):
                b.button((x, -depth - 0.022, h), 0.017)


def trough(b, row):
    b.box((0, 0, 0.102), (0.75, 0.348, 0.204), MORTAR, 0.016, "stone")
    b.box((0, 0, 0.27), (0.691, 0.293, 0.03), AQUA, 0, "metal")
    for sign in (-1, 1):
        b.plank((sign * 0.37, 0, 0.265), (0.06, 0.38, 0.19), "bca189", 0.008, "stone")
        b.plank((0, sign * 0.16, 0.265), (0.677, 0.06, 0.19), "bc9b80", 0.008, "stone")
        if b.close:
            b.plank((sign * 0.256, -0.183, 0.186), (0.061, 0.028, 0.237), "98644d", 0.004, "metal")
            b.button((sign * 0.256, -0.213, 0.268), 0.024)
    if b.close:
        b.plank((-0.116, 0.076, 0.286), (0.26, 0.017, 0.004), "88a19c", 0, "metal")
        b.plank((-0.151, 0.038, 0.286), (0.081, 0.012, 0.004), "a3b4a2", 0, "metal")


def notices(b, row):
    for side in (-1, 1):
        b.plank((side * 0.364, 0, 0.684), (0.074, 0.094, 1.369), OAK)
        if not b.icon:
            b.box((side * 0.364, 0, 0.079), (0.135, 0.142, 0.158), MORTAR, 0.009, "stone")
    b.plank((0, 0, 0.872), (0.801, 0.074, 0.643), BARK)
    b.plank((0, -0.055, 0.881), (0.676, 0.044, 0.581), PINE, 0.004, "boards")
    for sign in (-1, 1):
        with b.frame((0, sign * 0.098, 1.273), tilt=-sign * 0.581):
            b.plank((0, 0, 0), (0.911, 0.261, 0.059), TEAL)
    if b.icon:
        b.box((0, -0.085, 0.863), (0.421, 0.011, 0.331), FLAX)
        return
    b.plank((0, 0, 1.348), (0.936, 0.096, 0.068), INDIGO)
    b.plank((0, -0.06, 0.562), (0.881, 0.103, 0.078), OAK)
    for x, z, angle, tint in (
        (-0.164, 0.888, 0.061, BONE),
        (0.107, 0.925, -0.17, FLAX),
        (0.194, 0.765, 0.078, "ddac74"),
    ):
        with b.frame((x, -0.091 if z > 0.8 else -0.105, z), roll=angle):
            b.plank((0, 0, 0), (0.228, 0.02, 0.293), tint, 0.002, "clay")
            b.button((0.014, -0.012, 0.114), 0.014, WINE)
            if b.close:
                for j in range(4):
                    b.plank(
                        (-0.031, -0.012, 0.064 - 0.038 * j),
                        (0.109 if j != 3 else 0.067, 0.003, 0.006),
                        OAK,
                        0,
                    )
                b.button((0.059, -0.015, -0.071), 0.028, WINE)


def cross(b, row):
    for j, r in enumerate((0.46, 0.34, 0.22)):
        b.disc((0, 0, 0.12 * j), r, 0.12, STONES[j], 16 if b.icon else 8, "stone")
        if b.close:
            b.hoop((0, 0, 0.12 * j + 0.087), r + 0.018, 0.056, 0.032, STONES[j + 1], 8, "stone")
    b.lathe(
        (0, 0, 0.34),
        [(0.143, 0), (0.143, 0.155), (0.105, 0.211), (0.072, 1.414), (0.104, 1.445), (0.119, 1.531)],
        "c9b194",
        "stone",
        16 if b.icon else 8,
    )
    b.plank((0, 0, 2.059), (0.141, 0.133, 0.562), "d5bfa7", 0.009, "stone")
    b.plank((0, 0, 2.115), (0.542, 0.149, 0.137), "d5bfa7", 0.008, "stone")
    if b.icon:
        return
    for h in (0.61, 1.74):
        b.disc((0, 0, h), 0.134, 0.051, TEAL, 12, "metal")
    for side in (0, pi):
        with b.frame((0, 0, 2.118), turn=side, tilt=pi / 2):
            b.disc((0, 0, 0.062), 0.123, 0.031, "ac8565", 16)
            b.disc((0, 0, 0.091), 0.073, 0.021, BRASS, 16)


MARKET = {
    "stall": booth,
    "stall_produce": booth,
    "well": well,
    "trough": trough,
    "notice_board": notices,
    "market_cross": cross,
}
