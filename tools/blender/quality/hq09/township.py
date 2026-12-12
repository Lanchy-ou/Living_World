"""Four town lots on their existing bays. Original door and extension axes in town.catalogue.json."""

from math import pi, radians

from joinery import planter, steps, wing
from kit import BARK, BONE, BRASS, FLAX, IRON, OAK, PINE, STONES, TEAL

WINE = "8e4339"
FERN = "516945"
INDIGO = "455e65"
LEMON = "e2af60"
APRICOT = "d88143"


def stone_sill(b):
    for side in (-1, 1):
        b.box((side * 0.452, -0.049, 0.675), (0.121, 0.151, 1.35), "ba9876", 0.009, "stone")
        b.box((side * 0.452, -0.067, 1.186), (0.166, 0.184, 0.114), BONE, 0.009, "stone")
        if b.close:
            for i in range(5):
                b.box(
                    (side * 0.459, -0.093, 0.133 + 0.208 * i),
                    (0.138, 0.111, 0.198),
                    b.rng.choice(STONES),
                    0.007,
                    "stone",
                )
    b.plank((0, -0.131, 1.309), (1.165, 0.383, 0.121), BONE, 0.008, "stone")


def roundel(b, pos, radius, shade):
    with b.frame(pos, tilt=pi / 2):
        b.disc((0, 0, 0), radius, 0.057, shade, 20, "wood")
        b.hoop((0, 0, 0.047), radius, 0.021, 0.031, BRASS, 20)
        if b.close:
            for i in range(6):
                with b.frame(turn=i * pi / 3):
                    b.plank((0, radius * 0.41, 0.064), (0.021, radius * 0.718, 0.021), FLAX, 0.003)
        b.disc((0, 0, 0.066), radius * 0.244, 0.023, BRASS, 10)


def cottage(b, row):
    wing(b, row, paint=FERN, plaster="d6b388", single=True)
    with b.frame((0, -1, 0)):
        steps(b, 0.09)
        if b.icon:
            b.box((0, -0.151, 1.304), (1.143, 0.373, 0.114), BONE)
            return
        stone_sill(b)
    with b.frame((-1, -1, 0)):
        planter(b)
    # A low bank of pots on the blind wall keeps the approach to the door clear.
    for j, (x, height) in enumerate(((0.84, 0.402), (1.203, 0.257))):
        with b.frame((x, -1.214, 0)):
            b.lathe(
                (0, 0, 0),
                [
                    (0.104, 0),
                    (0.154, height * 0.4),
                    (0.148, height * 0.76),
                    (0.127, height * 0.86),
                    (0.162, height * 0.9),
                    (0.163, height),
                    (0.131, height),
                    (0.116, height * 0.841),
                ],
                "ad5741",
                "clay",
                14,
            )
            b.disc((0, 0, height * 0.85), 0.119, 0.029, BARK, 12)
            for k in range(5 if b.close else 3):
                with b.frame((0, 0, height * 0.917), turn=2 * pi * k / 5 + j, tilt=-0.53):
                    b.bar((0, 0, 0), (0, -0.018, 0.164 + k * 0.037), 0.041, "738455", 0.057)
                    if b.close and k % 2:
                        b.bead((0, 0, 0.159 + k * 0.036), 0.057, LEMON, 8)
    with b.frame((1.588, 0, 1.923), turn=pi / 2):
        roundel(b, (0, 0, 0), 0.196, FERN)


def townhouse(b, row):
    wing(b, row, paint=INDIGO, plaster="e0bb90", palette=("994c3d", "a6523d", "b86143", "ae604d"))
    if b.icon:
        b.box((0, -1.137, 1.667), (1.122, 0.376, 0.113), INDIGO)
        b.box((0, -1.254, 1.898), (1.105, 0.059, 0.147), OAK)
        return
    # Short projecting gallery at the centre window, leaving both shutters free.
    b.plank((0, -1.21, 1.654), (1.208, 0.411, 0.099), PINE)
    for sign in (-1, 1):
        b.bar((0.499 * sign, -1.109, 1.296), (0.499 * sign, -1.37, 1.638), 0.064, OAK)
        b.plank((0.558 * sign, -1.178, 1.996), (0.054, 0.46, 0.058), INDIGO)
    for i in range(9 if b.close else 5):
        x = (i / (8 if b.close else 4) - 0.5) * 1.114
        b.plank((x, -1.389, 1.831), (0.049, 0.063, 0.332), TEAL)
        if b.close:
            b.button((x, -1.422, 1.923), 0.018)
    b.plank((0, -1.391, 2.001), (1.213, 0.09, 0.066), INDIGO)
    b.plank((0, -1.443, 1.666), (1.152, 0.021, 0.052), BONE, 0.003, "wave")
    with b.frame((1, -1, 0)):
        planter(b)
    if b.close:
        # Two small hanging lamps on the unbroken stone bay.
        for dx in (-0.141, 0.141):
            with b.frame((-1 + dx, -1, 0)):
                b.plank((0, -0.125, 1.14), (0.053, 0.301, 0.064), IRON)
                b.cord([(0, -0.232, 1.15), (0, -0.232, 0.934 + dx * 0.32)], 0.012, BRASS)
                b.lathe(
                    (0, -0.232, 0.751 + dx * 0.32),
                    [(0.072, 0), (0.093, 0.128), (0.071, 0.217)],
                    "e7ad5f",
                    "glass",
                    8,
                )
                for z in (0.759, 0.963):
                    b.disc((0, -0.232, z + dx * 0.32), 0.096, 0.036, IRON, 8)


def lean(b):
    # The original open shed covers a two-by-one extension east of the recorded wall.
    for sign in (-1, 1):
        b.plank((0.924 * sign, -0.921, 0.562), (0.108, 0.106, 1.124), OAK)
    if b.icon:
        b.box((0.028, -0.498, 0.221), (1.59, 0.513, 0.442), PINE)
    with b.frame((0, -1.067, 1.131), tilt=0.1974):
        if b.icon:
            b.plank((0, 0.541, 0.052), (2.061, 1.098, 0.116), "8d643e")
            return
        for i in range(10):
            b.plank(
                ((i - 4.5) * 0.203, 0.539, 0.027),
                (0.199, 1.119, 0.065),
                ("996441", "b07952", "a96e41")[i % 3],
                0.006,
                "boards",
            )
        b.plank((0, -0.017, 0.012), (2.129, 0.077, 0.117), INDIGO)
        for side in (-1, 1):
            b.plank((side * 1.028, 0.54, 0.055), (0.051, 1.166, 0.091), INDIGO)
    b.plank((0, -0.927, 1.082), (2.041, 0.125, 0.107))
    for sign in (-1, 1):
        b.bar((0.916 * sign, -0.922, 0.762), (0.583 * sign, -0.922, 1.051), 0.076, PINE)
    if b.close:
        for i in range(3):
            for j in range(7 - i):
                x = (j - (6 - i) / 2) * 0.219
                with b.frame((x, -0.122, 0.129 + i * 0.193), tilt=pi / 2):
                    b.disc((0, 0, 0), 0.109, 0.559 + (j % 2) * 0.034, "74503e", 10, "wood")
                    b.disc((0, 0, 0.558 + (j % 2) * 0.034), 0.087, 0.012, FLAX, 10, "wood")
                    b.disc((0, 0, 0.567 + (j % 2) * 0.034), 0.026, 0.007, PINE, 8, "wood")
    else:
        for j in range(3):
            b.plank(
                (0, -0.461, 0.108 + j * 0.186), (1.529 - 0.126 * j, 0.55, 0.167), ("bc8754", "d4a369")[j % 2]
            )


def workshop(b, row):
    wing(b, row, paint="477473", plaster="d9bd90", planted=False)
    for name, x, y, z, angle in row["modules"]:
        if name == "lean_to":
            with b.frame((x, y, z), turn=radians(angle)):
                lean(b)
    with b.frame((0.5, -1.5, 0)):
        steps(b, 0.065)
    if not b.icon:
        with b.frame((2.085, 0, 2.179), turn=pi / 2):
            roundel(b, (0, 0, 0), 0.299, INDIGO)
        b.plank((-1, -1.151, 0.312), (1.816, 0.324, 0.083), "b78351")
        for x in (-1.728, -0.277):
            b.plank((x, -1.192, 0.145), (0.126, 0.184, 0.29), OAK)


def shop(b, row):
    """Two open trading bays, with the entrance on the east wall."""
    wing(b, row, paint=WINE, plaster="efd1a0", palette=("b05e48", "be6542", "bf6945", "c07150"), single=True)
    for sign in (-1, 1):
        x = 0.49 * sign
        b.plank((x, -1.133, 0.513), (0.91, 0.379, 0.175), OAK)
        b.plank((x, -1.225, 0.617), (0.962, 0.419, 0.065), PINE)
        if b.icon:
            b.box((x, -1.298, 0.707), (0.771, 0.242, 0.134), "be863e")
        else:
            b.plank((x, -1.341, 0.331), (0.833, 0.027, 0.483), WINE, 0.004, "boards")
            b.plank((x, -1.368, 0.181), (0.637, 0.034, 0.058), BRASS, 0.003, "wave")
            for i in range(4):
                with b.frame((x + (i - 1.5) * 0.191, -1.295, 0.645)):
                    if b.close:
                        b.lathe(
                            (0, 0, 0),
                            [(0.057, 0), (0.084, 0.054), (0.084, 0.119), (0.062, 0.163), (0.07, 0.186)],
                            (TEAL, "d5985b", "b95b43", BONE)[i],
                            "clay",
                            12,
                        )
                        b.disc((0, 0, 0.184), 0.071, 0.027, "9b704f", 10, "wood")
                    else:
                        b.bead((0, 0, 0.079), 0.084, (TEAL, LEMON, "b95b43", BONE)[i], 8)
    with b.frame((1, -0.5, 0), turn=pi / 2):
        steps(b, 0.061)
    with b.frame((0, -1.31, 1.213), tilt=0.233):
        if b.icon:
            b.box((0, 0.152, 0), (2.022, 0.327, 0.069), TEAL)
            return
        for j in range(8):
            x = (j - 3.5) * 0.249
            b.plank((x, 0.156, 0.012), (0.25, 0.349, 0.046), TEAL if j % 2 else BONE, 0.005, "clay")
            with b.frame((x, 0, 0), tilt=-0.233):
                b.panel(
                    [
                        (-0.124, 0.017),
                        (-0.124, -0.064),
                        (-0.061, -0.116),
                        (0.049, -0.118),
                        (0.124, -0.059),
                        (0.124, 0.017),
                    ],
                    -0.008,
                    0.037,
                    TEAL if j % 2 else BONE,
                    0.004,
                )
    for sign in (-1, 1):
        b.bar((sign * 0.94, -1.048, 0.79), (sign * 0.94, -1.288, 1.206), 0.056, PINE)
