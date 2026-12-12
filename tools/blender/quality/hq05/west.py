"""Three neighbours on the west bank of the seed-89 village. Origin and extras from ART-09."""

from math import pi, radians, sin, tau

from joinery import wing
from kit import BARK, BONE, BRASS, FLAX, IRON, OAK, PEWTER, PINE, STONES, TEAL
from pitches import canopy


def bench(b):
    b.plank((0, 0, 0.318), (0.862, 0.316, 0.068), "b98051")
    for x in (-0.297, 0.297):
        b.plank((x, 0, 0.153), (0.093, 0.253, 0.306))
    if b.close:
        b.plank((0, 0, 0.143), (0.683, 0.048, 0.06), BARK)
        for i in (-1, 1):
            b.plank((0, i * 0.091, 0.356), (0.84, 0.121, 0.018), PINE)


def inn_sign(b):
    b.plank((0, -0.293, 1.346), (0.074, 0.692, 0.081), BARK)
    if b.icon:
        b.box((0, -0.497, 1.043), (0.076, 0.402, 0.357), TEAL)
        return
    b.bar((0, -0.065, 1.101), (0, -0.338, 1.336), 0.036, IRON)
    for y in (-0.377, -0.588):
        b.plank((0, y, 1.236), (0.026, 0.026, 0.201), BRASS)
    with b.frame((0, -0.485, 1.018), turn=pi / 2, tilt=pi / 2):
        b.disc((0, 0, -0.039), 0.219, 0.078, TEAL, 24, "wood")
        b.hoop((0, 0, 0.016), 0.224, 0.027, 0.046, BRASS, 24)
        b.disc((-0.022, 0.03, 0.04), 0.115, 0.019, FLAX)
        b.disc((0.026, 0.076, 0.058), 0.091, 0.012, TEAL)
        if b.close:
            for i in (-1, 1):
                b.cord(
                    [
                        (-0.122 + 0.031 * j, -0.093 + i * 0.019 + sin(j * 1.6) * 0.007, 0.049)
                        for j in range(9)
                    ],
                    0.008,
                    BONE,
                    5,
                )


def inn(b, row):
    wing(b, row, paint=TEAL, plaster="ebc896", palette=("ab5c47", "c36d4d", "b56649", "bd7050"))
    for name, x, y, z, turn in row["modules"]:
        with b.frame((x, y, z), turn=radians(turn)):
            if name == "inn_sign":
                inn_sign(b)
            elif name == "bench":
                bench(b)
    if not b.icon:
        # The upper storey is belted with a narrow green-and-biscuit frieze.
        b.plank((0, -1.085, 1.537), (4.052, 0.094, 0.117), TEAL)
        b.plank((0, -1.138, 1.532), (4.017, 0.019, 0.049), BONE, 0.004, "wave")
        if b.close:
            for i in range(9):
                b.button(((i - 4) * 0.48, -1.147, 1.534), 0.015)


def mill_wheel(b):
    with b.frame((0, -0.29, 0.50), tilt=pi / 2):
        if b.icon:
            b.disc((0, 0, -0.17), 0.606, 0.317, "785341", 20, "wood")
            b.disc((0, 0, 0.141), 0.433, 0.025, BARK, 16, "wood")
            for j in range(3):
                with b.frame(turn=pi * j / 3):
                    b.plank((0, 0, 0.17), (0.104, 1.07, 0.045), PINE, 0)
            return
        b.disc((0, 0, -0.35), 0.079, 0.735, PEWTER, 20)
        for z in (-0.149, 0.119):
            b.hoop((0, 0, z), 0.622, 0.09, 0.057, "814e2f", 36, "wood")
            b.hoop((0, 0, z + 0.047), 0.605, 0.021, 0.017, PEWTER, 36)
            for j in range(6):
                with b.frame(turn=tau * (j + 0.25) / 6):
                    b.plank((0, 0.305, z + 0.011), (0.063, 0.536, 0.059), PINE)
                    if b.close:
                        b.disc((0, 0.563, z + 0.06), 0.018, 0.022, BRASS, 8)
            b.disc((0, 0, z - 0.012), 0.122, 0.114, "965f3b")
            b.hoop((0, 0, z + 0.087), 0.142, 0.03, 0.021, IRON, 20)
        for j in range(12):
            with b.frame(turn=tau * j / 12):
                b.plank((0, 0.601, 0), (0.038, 0.158, 0.339), PINE if j % 2 else "956641")
                if b.close:
                    b.plank((0.003, 0.666, 0), (0.042, 0.026, 0.353), PEWTER, 0.005, "metal")
        b.disc((0, 0, 0.319), 0.066, 0.079, BRASS, 12)


def mill(b, row):
    wing(b, row, paint="516d66", plaster="e1bb84", palette=("b97352", "b87551", "c9825a", "bb7651"))
    with b.frame((1, 0, 0), turn=pi / 2):
        mill_wheel(b)
        b.box((0, -0.578, 0.16), (0.314, 0.196, 0.68), "9a8b76", 0.011, "stone")
        if not b.icon:
            b.plank((0, -0.574, 0.482), (0.358, 0.208, 0.078), BARK)
            b.bar((-0.416, -0.06, 0.12), (-0.019, -0.412, 0.512), 0.086, OAK)
    if not b.icon:
        # A millstone relief on the blind upper bay echoes the wheel at the water.
        with b.frame((-0.5, -1.092, 2.304), tilt=pi / 2):
            b.disc((0, 0, 0), 0.301, 0.048, TEAL, 28)
            b.hoop((0, 0, 0.041), 0.261, 0.053, 0.03, "dfbf89", 28, "stone")
            for i in range(4):
                with b.frame(turn=pi * i / 4):
                    b.plank((0, 0, 0.059), (0.047, 0.447, 0.036), "dfbf89")
            b.disc((0, 0, 0.066), 0.085, 0.041, BARK, 14)
            b.disc((0, 0, 0.091), 0.044, 0.034, BRASS, 12)
        # Rounded sacks of flour stacked in the dry bay beside the front door.
        for j, x in enumerate((0.196, 0.511, 0.826)):
            with b.frame((x, -1.123 - 0.094 * (j % 2), 0)):
                b.lathe(
                    (0, 0, 0),
                    [(0.125, 0), (0.169, 0.087), (0.156, 0.244), (0.062, 0.323), (0.091, 0.381)],
                    ("c1996d", "d6b781", "baa278")[j],
                    "clay",
                    14,
                )
                b.hoop((0, 0, 0.305), 0.095, 0.024, 0.036, BARK, 12, "wood")


def post(b):
    if b.icon:
        b.box((0, 0, 0.718), (0.158, 0.158, 1.436), OAK)
        return
    b.box((0, 0, 0.127), (0.237, 0.237, 0.254), "bfa88a", 0.012, "stone")
    b.plank((0, 0, 0.814), (0.14, 0.14, 1.237))
    if not b.icon:
        for z, width, tone in (
            (0.251, 0.198, BARK),
            (0.30, 0.17, TEAL),
            (1.276, 0.175, TEAL),
            (1.353, 0.196, PINE),
        ):
            b.plank((0, 0, z), (width, width, 0.071), tone)
        if b.close:
            b.button((0, -0.077, 1.177), 0.019)


def barrel(b):
    b.lathe(
        (0, 0, 0),
        [(0.138, 0), (0.157, 0.05), (0.176, 0.231), (0.157, 0.414), (0.141, 0.452)],
        PINE,
        "boards",
        16,
    )
    if not b.icon:
        for h, r in ((0.058, 0.163), (0.204, 0.18), (0.383, 0.168)):
            b.hoop((0, 0, h), r, 0.024, 0.033, IRON, 16)
        b.disc((0, 0, 0.443), 0.136, 0.02, "c6a272", 14, "wood")
        if b.close:
            b.disc((0.046, 0, 0.461), 0.022, 0.014, BARK, 8)


def crate(b):
    b.plank((0, 0, 0.175), (0.41, 0.357, 0.35), "b38659", 0.007, "boards")
    if not b.icon:
        for i in range(4):
            with b.frame(turn=i * pi / 2):
                reach = 0.184 if i % 2 == 0 else 0.211
                for h in (0.036, 0.314):
                    b.plank((0, -reach, h), (2 * (0.395 - reach), 0.024, 0.056), "d3ad76")
                if b.close:
                    b.bar((-0.135, -reach, 0.06), (0.135, -reach, 0.29), 0.044, OAK, 0.021)
        for k in range(4):
            b.plank(((k - 1.5) * 0.098, 0, 0.354), (0.093, 0.326, 0.022), "cf9e68")


def hall(b, row):
    canopy(b, 3, 2, 1.5, hip=True, palette=("bb7452", "ca855d", "c77f57", "b97252"))
    b.box((0, 0, 0.023), (3.05, 2.05, 0.046), "b59177", 0.005, "stone")
    if b.icon:
        b.box((0, 0, 1.423), (3.158, 2.158, 0.171), OAK)
    if b.close:
        for i in range(6):
            for j in range(4):
                b.box(
                    ((i - 2.5) * 0.5, (j - 1.5) * 0.5, 0.033),
                    (0.49, 0.49, 0.046),
                    b.rng.choice(STONES),
                    0.007,
                    "stone",
                )
    for name, x, y, z, turn in row["modules"]:
        with b.frame((x, y, z), turn=radians(turn)):
            if name == "hall_post":
                b.link("hall_column", post)
            elif name == "hall_plate" and not b.icon:
                b.plank((0, 0, 1.404), (1, 0.158, 0.162), OAK)
                if not b.icon:
                    for s in (-1, 1):
                        b.bar((s * 0.466, 0, 1.053), (s * 0.177, 0, 1.351), 0.09, PINE, 0.088)
                    b.plank((0, -0.085, 1.426), (0.976, 0.047, 0.056), TEAL, 0.004, "wave")
            elif name == "barrels" and not b.icon:
                for dx in (-0.164, 0.163):
                    with b.frame((dx, 0.29 * dx, 0)):
                        barrel(b)
            elif name == "crates":
                crate(b)
                if not b.icon:
                    with b.frame((0.075, 0, 0.366), turn=-0.276):
                        crate(b)
