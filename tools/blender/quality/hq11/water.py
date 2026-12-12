"""Two abutting quay lengths and a seven-stone ford. Locations follow village/quay.py and FORD."""

from math import cos, sin, tau

from kit import BARK, BONE, BRASS, FLAX, OAK, TEAL
from shapes11 import stone
from village_catalogue import FORD

SLATS = ("be8658", "c49160", "d7a372", "ae7451", "bf8b5b")
SHALE = ("918678", "958d7f", "aca392", "b7a992", "9a9284", "a49a85", "ac9a7f")


def rope(x):
    return x, 0.372, 0.492 + 0.32 * x * x + 0.024 * x


def buoy(b):
    b.lathe(
        (0, 0, 0), [(0.047, -0.077), (0.071, -0.045), (0.076, 0.042), (0.052, 0.078)], "c85e46", "clay", 12
    )
    b.disc((0, 0, -0.021), 0.078, 0.044, BONE, 12, "clay")
    if b.close:
        b.disc((0, 0, 0.076), 0.031, 0.016, TEAL, 12)
        b.disc((0, 0, 0.091), 0.015, 0.009, BRASS, 10)


def pier(b, row):
    if b.icon:
        b.box((0, 0, 0.199), (2, 0.92, 0.102), "bc875b", 0, "wood")
    else:
        for side in (-1, 1):
            b.plank((0, 0.31 * side, 0.115), (1.98, 0.115, 0.14), OAK)
            b.plank((0, 0.388 * side, 0.086), (1.78, 0.049, 0.071), BARK)
        for i in range(9):
            x = (i - 4) * 2 / 9
            end = i in (0, 8)
            wobble = 0 if end else sin(i)
            w = 2 / 9 if end else 0.215
            # Flat paired ends at exactly ±1, including the two outer corners.
            b.plank((x, 0, 0.211), (w, 0.92 + 0.018 * wobble, 0.078), SLATS[i % 5], 0 if end else 0.006)
            if b.close:
                for sign in (-1, 1):
                    for dx in (-0.057, 0.057):
                        b.disc((x + dx, sign * 0.307, 0.248), 0.011, 0.005, "695649", 9)
                    b.plank(
                        (x - 0.016, sign * 0.214, 0.216), (0.008, 0.18 + 0.073 * wobble, 0.07), OAK, 0.001
                    )
        for x in (-0.65, 0.65):
            b.plank((x, 0, 0.119), (0.109, 0.89, 0.075), BARK)
    for x in (-0.867, 0.867):
        for y in (-0.388, 0.388):
            h = (0.855 if y > 0 else 0.491) + 0.024 * x
            if b.icon:
                b.plank((x, y, h * 0.5), (0.168, 0.168, h), OAK)
                continue
            b.lathe(
                (x, y, 0), [(0.098, 0), (0.094, 0.2), (0.089, h - 0.024), (0.071, h)], "95593c", "wood", 12
            )
            b.disc((x, y, h - 0.003), 0.065, 0.004, "dba873", 12, "wood")
            b.disc((x, y, 0), 0.101, 0.102, "486358", 12, "wood")
            if b.close:
                for z in (h - 0.136, h - 0.107, h - 0.079):
                    b.hoop((x, y, z), 0.104, 0.022, 0.026, FLAX, 16, "wood")
                b.hoop((x, y, h + 0.0008), 0.044, 0.004, 0.002, OAK, 13, "wood")
                b.disc((x, y, h), 0.016, 0.004, BRASS, 10)
            else:
                b.disc((x, y, h - 0.127), 0.102, 0.07, FLAX, 12, "wood")
    n = 16 if b.close else 8 if b.mid else 4
    b.cord([rope((i / n - 0.5) * 1.73) for i in range(n + 1)], 0.021 if b.close else 0.026, FLAX, 8, "wood")
    for i in range(5):
        x = (i - 2) * 0.285
        with b.frame(rope(x), roll=-0.36 * x):
            if b.icon:
                b.box((0, 0, 0), (0.117, 0.123, 0.144), "d7624b" if not i % 2 else BONE)
            elif not i % 2:
                b.link("float_coral", buoy)
            else:
                b.lathe(
                    (0, 0, 0),
                    [(0.04, -0.079), (0.069, -0.05), (0.076, 0), (0.069, 0.047), (0.04, 0.079)],
                    BONE,
                    "wood",
                    12,
                )
                if b.close:
                    b.disc((0, 0, -0.019), 0.078, 0.038, TEAL, 12, "wood")
    if b.icon:
        return
    count = 42 if b.close else 18
    path = []
    for j in range(count + 1):
        t = j / count
        a = -2 * tau * t
        r = 0.054 + 0.107 * t
        path.append((-0.486 + r * cos(a), -0.03 + r * sin(a), 0.273))
    b.cord([*path, (-0.334, -0.174, 0.276), (-0.49, -0.248, 0.271)], 0.022, FLAX, 8, "wood")
    if b.close:
        for x in (-0.867, 0.867):
            b.cord(
                [
                    (x, 0.283, rope(x)[2]),
                    (x + 0.048, 0.257, rope(x)[2] - 0.058),
                    (x + 0.011, 0.231, rope(x)[2] - 0.194),
                ],
                0.014,
                BONE,
                8,
                "wood",
            )


def ford(b, row):
    for i, (x, y, top, (w, d, h)) in enumerate(FORD):
        bottom = -min(0.16, 2 * h)
        if b.icon:
            # A submerged point beneath the level pentagonal tread.
            points = [
                (x + 0.948 * w * cos(j * tau / 5), y + 0.948 * d * sin(j * tau / 5), top) for j in range(5)
            ]
            b.solid(
                [*points, (x, y, top + bottom)],
                [(0, 1, 2, 3, 4), *((j, (j + 1) % 5, 5) for j in range(5))],
                SHALE[i],
                0,
                "stone",
            )
            continue
        # Keep the step horizontal. Colour the exposed cap separately from the damp foot.
        stone(
            b,
            (x, y, top),
            w,
            d,
            [(0.84, bottom), (1, -0.044), (0.96, -0.018)],
            "696c62",
            12 if b.close else 5,
            i,
            0.05,
        )
        stone(
            b,
            (x, y, top),
            w,
            d,
            [(0.97, -0.029), (1, -0.014), (0.878, 0)],
            SHALE[i],
            12 if b.close else 5,
            i,
            0.05,
        )
        if b.close:
            for j in range(3):
                a = i * 3.71 + j * 0.23
                off = (0.89 * w * cos(a), 0.89 * d * sin(a))
                stone(
                    b,
                    (x + off[0], y + off[1], top - 0.012),
                    0.023,
                    0.019,
                    [(1, -0.006), (0.85, 0.006)],
                    "748058" if j != 1 else "adb16e",
                    6,
                    j + i,
                )


WATER = {"quay_pier": pier, "ford": ford}
