"""The market's three casks, three crates, six-spoke handcart and its two sacks."""

from math import cos, pi, radians, sin, tau

from kit import BARK, BONE, BRASS, FLAX, IRON, OAK, PINE, TEAL
from shapes11 import loft

CASKS = ((-0.2, 0.06, 0, 10, 1), (0.19, -0.02, 0, 75, 1), (0, 0.02, 0.42, 40, 0.8))
CRATES = (
    (-0.2, 0.06, 0, 8, (0.36, 0.32, 0.3)),
    (0.2, -0.03, 0, -12, (0.34, 0.34, 0.26)),
    (-0.1, 0.03, 0.305, 24, (0.3, 0.28, 0.24)),
)
GRAIN = ("c3905a", "b57e50", "b98a5c", "a67549", "b98554")


def cask(b, k):
    def at(h):
        return (0, 0, h * k)

    if b.icon:
        b.lathe(
            at(0),
            [(k * r, k * h) for r, h in ((0.151, 0), (0.189, 0.21), (0.15, 0.42))],
            "98643d",
            "wood",
            12,
        )
        return
    # A dark core shows between alternating staves and under the inset lid.
    body = ((0.15, 0), (0.174, 0.091), (0.188, 0.21), (0.174, 0.329), (0.15, 0.418))
    b.lathe(
        at(0),
        [(k * (r - 0.006), k * (0.381 if b.close and h == 0.418 else h)) for r, h in body],
        BARK if b.close else PINE,
        "wood",
        16,
    )
    if b.close:
        for i in range(14):
            a, d = (i + 0.014) * tau / 14, (i + 0.986) * tau / 14
            rings = []
            for r, h in body:
                rings.append(
                    [
                        (k * r * s * cos(t), k * r * s * sin(t), k * h)
                        for s, t in ((0.88, a), (1, a), (1, d), (0.88, d))
                    ]
                )
            loft(b, rings, GRAIN[i % 5], "wood")
        for i in range(-2, 3):
            x = i * 0.048
            length = 2 * (0.121**2 - (abs(x) + 0.019) ** 2) ** 0.5
            b.plank((k * x, 0, k * 0.41), (0.046 * k, length * k, 0.015 * k), GRAIN[i], 0.002)
        b.disc((0.04 * k, 0.027 * k, 0.414 * k), 0.029 * k, 0.006 * k, TEAL, 12, "wood")
        b.disc((0.04 * k, 0.027 * k, 0.419 * k), 0.016 * k, 0.002 * k, FLAX, 10, "wood")
    for h in (0.084, 0.332):
        b.hoop(at(h - 0.016), 0.179 * k, 0.022 * k, 0.032 * k, IRON, 20 if b.close else 16)
        if b.close:
            for j in range(6):
                a = tau * j / 6
                b.bead((0.178 * k * cos(a), 0.178 * k * sin(a), k * h), 0.006 * k, BRASS, 7)
    if b.close:
        b.hoop(at(0.001), 0.157 * k, 0.021 * k, 0.015 * k, OAK, 20, "wood")
        b.hoop(at(0.405), 0.157 * k, 0.034 * k, 0.015 * k, OAK, 20, "wood")


def barrels(b, row):
    for x, y, z, turn, k in CASKS:
        with b.frame((x, y, z), turn=radians(turn)):
            cask(b, k)


def crate(b, w, d, h, i):
    if i == 2:
        # Two bearers take up the small packing gap above the lower crate.
        for x in (-0.083, 0.019):
            b.plank((x, 0, 0.006), (0.046, d - 0.023, 0.024), BARK, 0.002)
    if b.icon:
        b.plank((0, 0, h / 2), (w, d, h), GRAIN[i + 1])
        return
    b.plank((0, 0, h / 2), (w - 0.031, d - 0.031, h - 0.034), BARK if b.close else GRAIN[i + 1])
    for side in (-1, 1):
        for x in (-1, 1):
            b.plank((x * (w / 2 - 0.016), side * (d / 2 - 0.016), h / 2), (0.032, 0.032, h), PINE, 0.003)
        if b.close:
            for j in range(3):
                b.plank(
                    (0, side * (d / 2 - 0.016), h * (j + 0.5) / 3),
                    (w - 0.048, 0.021, h / 3 - 0.004),
                    GRAIN[i + j - 2],
                    0.002,
                )
                b.plank(
                    (side * (w / 2 - 0.016), 0, h * (j + 0.5) / 3),
                    (0.021, d - 0.048, h / 3 - 0.004),
                    GRAIN[2 - j],
                    0.002,
                )
        for z in (0.02, h - 0.02):
            b.plank((0, side * (d / 2 - 0.007), z), (w - 0.028, 0.014, 0.037), "d29b63", 0.003)
            b.plank((side * (w / 2 - 0.007), 0, z), (0.014, d - 0.028, 0.036), "cc9154", 0.003)
        b.bar(
            (-0.5 * w + 0.039, side * (d / 2 - 0.006), 0.044),
            (0.5 * w - 0.039, side * (d / 2 - 0.006), h - 0.045),
            0.033,
            "d0965d",
            0.016,
            0.003,
        )
        if b.close:
            for x in (-1, 1):
                for z in (0.021, h - 0.021):
                    with b.frame(
                        (x * (w / 2 - 0.031), side * (d / 2 - 0.002), z), turn=pi if side > 0 else 0
                    ):
                        b.button((0, 0, 0), 0.006, IRON)
    if b.close:
        for j in range(4):
            b.plank(
                ((w - 0.041) * ((j + 0.5) / 4 - 0.5), 0, h - 0.014),
                ((w - 0.041) / 4 - 0.004, d - 0.043, 0.022),
                GRAIN[j],
                0.003,
            )
        for side in (-1, 1):
            b.plank((side * (w / 2 - 0.021), 0, h - 0.009), (0.033, d - 0.027, 0.018), PINE, 0.002)
        with b.frame((0.073, -d / 2 - 0.003, 0.068), turn=0.03):
            b.box((0, 0, 0), (0.082, 0.005, 0.055), BONE, 0, "clay")
            for y in (-0.01, 0.01):
                b.box((0, -0.004, y), (0.047, 0.004, 0.008), TEAL)


def crates(b, row):
    for j, (x, y, z, turn, size) in enumerate(CRATES):
        with b.frame((x, y, z), turn=radians(turn)):
            crate(b, *size, j)


def wheel(b):
    # Local Z points out from the cart.
    if b.icon:
        b.disc((0, 0, -0.028), 0.27, 0.056, BARK, 16, "wood")
        return
    b.hoop((0, 0, -0.021), 0.26, 0.041, 0.042, PINE, 28 if b.close else 24, "wood")
    b.hoop((0, 0, -0.025), 0.27, 0.018, 0.05, IRON, 28 if b.close else 24)
    for k in range(6):
        with b.frame(turn=k * pi / 3):
            b.plank((0.132, 0, 0), (0.196, 0.028, 0.029), OAK, 0.003)
            if b.close:
                b.disc((0.239, 0, 0.019), 0.008, 0.009, BRASS, 9)
    b.lathe((0, 0, -0.038), [(0.053, 0), (0.059, 0.067), (0.048, 0.091)], TEAL, "wood", 14)
    if b.close:
        b.disc((0, 0, 0.051), 0.028, 0.013, BRASS, 14)


def sack(b, k):
    if b.icon:
        b.box((0, 0, 0.099 * k), (0.32 * k, 0.24 * k, 0.19 * k), "c0ac8c")
        return
    n = 12 if b.close else 7
    profile = [(0.68, 0.0), (1, 0.091), (0.86, 0.181), (0.56, 0.217), (0.21, 0.223)]
    loft(
        b,
        [
            [(0.202 * k * r * cos(tau * j / n), 0.147 * k * r * sin(tau * j / n), z * k) for j in range(n)]
            for r, z in profile
        ],
        "d5b987",
        "clay",
        True,
    )
    if b.close:
        b.cord(
            [(0.16 * k * cos(j * pi / 14), 0, k * (0.113 + 0.104 * sin(j * pi / 14))) for j in range(15)],
            0.006,
            BONE,
        )
        b.lathe((0, 0, 0.211 * k), [(0.026, 0), (0.022, 0.012), (0.037, 0.028)], "d4ba87", "clay", 9)
        b.hoop((0, 0, 0.22 * k), 0.027, 0.009, 0.01, TEAL, 10, "wood")


def handcart(b, row):
    b.plank((-0.195, 0, 0.338), (0.95, 0.508, 0.044), OAK)
    for side in (-1, 1):
        with b.frame((-0.22, 0.305 * side, 0.27), tilt=-side * pi / 2):
            b.link("cartwheel", wheel)
        b.plank((-0.195, 0.262 * side, 0.427), (0.95, 0.026, 0.166), "b68756")
        b.plank((-0.195, 0.218 * side, 0.31), (0.95, 0.043, 0.04), OAK)
        b.bar((0.28, 0.218 * side, 0.31), (0.9, 0.2 * side, 0.43), 0.04, OAK)
        if b.close:
            b.plank((-0.195, 0.271 * side, 0.425), (0.95, 0.021, 0.012), BARK, 0.002)
            b.plank((-0.195, 0.268 * side, 0.503), (0.95, 0.037, 0.017), TEAL, 0.003)
            for x in (-0.612, 0.238):
                b.plank((x, 0.279 * side, 0.429), (0.042, 0.018, 0.172), "916045", 0.003)
                for z in (0.382, 0.474):
                    with b.frame((x, 0.288 * side, z), turn=0 if side < 0 else pi):
                        b.button((0, 0, 0), 0.008)
    b.plank((0.268, 0, 0.425), (0.023, 0.5, 0.17), PINE)
    b.plank((0.86, 0, 0.422), (0.035, 0.48, 0.035), PINE)
    b.plank((0.4, 0, 0.15), (0.046, 0.044, 0.3), OAK)
    if not b.icon:
        b.plank((0.4, 0, 0.289), (0.043, 0.488, 0.043), BARK)
        b.plank((-0.22, 0, 0.27), (0.049, 0.65, 0.049), BARK)
    for x, y, turn, size in ((-0.35, -0.05, 15, 1), (-0.02, 0.04, -30, 0.85)):
        with b.frame((x, y, 0.357), turn=radians(turn)):
            sack(b, size)


CARGO = {"handcart": handcart, "barrels": barrels, "crates": crates}
