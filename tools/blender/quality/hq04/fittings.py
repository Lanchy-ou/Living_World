"""Hardware, a pair of net floats, and the planted sill."""

from math import cos, pi, sin, tau

from roof import CLAY, COPPER, DECK, OAK, SALT

BRASS = "e7ae5c"
LEAVES = ("719144", "8aa952", "557549", "71995e", "436746")


def tack(b, x, y, z, radius=0.011):
    with b.frame((x, y, z), tilt=pi / 2):
        b.lathe((0, 0, 0), [(radius, -0.006), (radius, 0.003), (radius * 0.66, 0.009)], BRASS, "metal", 9)


def hardware(b):
    for s in (-1, 1):
        x = s * 0.386
        b.box((x, -0.116, 0), (0.105, 0.022, 0.388), "2e5a51", 0.004, "wood")
        for i in range(6):
            with b.frame((x, -0.132, (i - 2.5) * 0.06), tilt=0.47):
                b.box((0, 0, 0), (0.096, 0.025, 0.053), "538770", 0.004, "wood")
        for z in (-0.245, 0.245):
            b.lathe((s * 0.308, -0.139, z), [(0.015, -0.032), (0.014, 0.031)], DECK, "metal", 10)
            for dx in (-0.045, 0.045):
                tack(b, x + dx, -0.14, z, 0.009)
        # Return the sill weight to the wall with two curved knees.
        with b.frame((s * 0.248, 0, -0.42), turn=pi / 2):
            b.panel(
                [(-0.204, 0), (-0.204, -0.034), (-0.132, -0.053), (-0.075, -0.14), (0, -0.14), (0, 0)],
                0,
                0.077,
                OAK,
                0.006,
                "wood",
            )
        b.box((s * 0.229, -0.14, 0), (0.015, 0.03, 0.591), "d69b5e", 0.002, "wood")
    b.box((0, -0.182, 0), (0.068, 0.016, 0.036), "87552e", 0.004, "metal")
    tack(b, 0, -0.192, 0, 0.014)
    b.box((0, -0.192, 0.4), (0.657, 0.016, 0.052), "d29566", 0.004, "wave")


def curtains(b):
    # A pair of short linen curtains just behind the putty. Leave the centre clear.
    for sign in (-1, 1):
        path = [
            (0.045, 0.302),
            (0.066, 0.246),
            (0.119, 0.173),
            (0.18, 0.121),
            (0.16, 0.071),
            (0.177, 0.052),
            (0.23, 0.047),
            (0.23, 0.302),
        ]
        b.panel([(sign * x, z) for x, z in path], -0.142, 0.012, "ffe8b6", 0.002, "wood")
        for offset in (0, 0.053):
            fold = [
                (0.069 + offset, 0.302),
                (0.129 + offset * 0.67, 0.188),
                (0.187, 0.12),
                (0.201, 0.12),
                (0.161 + offset * 0.61, 0.196),
                (0.096 + offset, 0.302),
            ]
            b.panel([(sign * x, z) for x, z in fold], -0.149 - offset * 0.05, 0.009, "efc58d", 0.002, "wood")
        b.box((sign * 0.202, -0.154, 0.117), (0.055, 0.016, 0.022), COPPER, 0.004, "wood")


def handle(b):
    """Ring knocker set in a small rosette and the bolt heads on the two straps."""
    for height in (-0.392, 0.39):
        for x in (-0.28, -0.159, -0.044):
            tack(b, x, -0.066, height)
    with b.frame((-0.311, -0.05, 0.176), tilt=pi / 2):
        b.lathe((0, 0, 0), [(0.081, -0.012), (0.087, 0.004), (0.079, 0.017)], DECK, "metal", 24)
        b.lathe((0, 0, 0), [(0.071, 0.013), (0.066, 0.023), (0.036, 0.039)], "c1894e", "metal", 24)
        ring = [(0.065 + 0.012 * cos(i * tau / 8), 0.047 + 0.012 * sin(i * tau / 8)) for i in range(8)]
        b.lathe((0, -0.065, 0), ring, BRASS, "metal", 24, closed=True)
        b.box((0, 0.002, 0.042), (0.039, 0.045, 0.053), BRASS, 0.008, "metal")
    b.box((-0.527, -0.051, -0.081), (0.071, 0.017, 0.166), DECK, 0.007, "metal")
    tack(b, -0.527, -0.065, -0.139, 0.008)


def petal(b, radius, depth, tone):
    """Pinched at the stem, broad and lifted at the tip."""
    shape = [
        (0, 0, 0),
        (-0.31, 0.43, 0.018),
        (-0.284, 0.8, 0.116),
        (-0.16, 0.96, 0.16),
        (0.05, 1, 0.17),
        (0.265, 0.87, 0.128),
        (0.32, 0.49, 0.02),
    ]
    vs = [(x * radius, y * radius, z * radius) for x, y, z in shape]
    vs.extend([(0, 0.62 * radius, depth), (0, 0.56 * radius, -depth * 0.45)])
    fs = [(i, (i + 1) % 7, k) for i in range(7) for k in (7, 8)]
    b.solid(vs, fs, tone, 0, "clay", True)


def flower(b, centre, tone, tilt):
    x, y, z = centre
    b.lathe((x, y, 0.095), [(0.006, 0), (0.005, z - 0.095)], "527337", sides=7)
    with b.frame(centre, tilt=tilt, roll=0.24):
        if b.close:
            for i in range(7):
                with b.frame(turn=i * tau / 7):
                    petal(b, 0.048, 0.009, tone)
            b.lathe((0, 0, 0), [(0.016, 0), (0.017, 0.009), (0.011, 0.018)], "ffbc42", sides=12)
        else:
            b.lathe((0, 0, 0), [(0.019, -0.011), (0.046, 0.008), (0.027, 0.017)], tone, sides=12)


def garden(b):
    for i, x in enumerate((-0.204, 0.013, 0.209)):
        with b.frame((x, (-0.229, -0.212, -0.233)[i], -0.348)):
            high = (0.13, 0.142, 0.103)[i]
            if b.close:
                profile = [
                    (0.061, 0),
                    (0.067, 0.016),
                    (0.082, high - 0.038),
                    (0.092, high - 0.034),
                    (0.093, high - 0.009),
                    (0.089, high),
                    (0.075, high),
                    (0.072, high - 0.022),
                ]
            else:
                profile = [(0.058, 0), (0.093, high), (0.074, high)]
            b.lathe((0, 0, 0), profile, (CLAY, COPPER, "be6842")[i], sides=20)
            if b.close:
                b.lathe((0, 0, high - 0.018), [(0.076, -0.014), (0.076, 0.006)], "4f3b2c", sides=16)
                for j in range(8):
                    with b.frame(turn=j * tau / 8):
                        tack(b, 0, -0.092, high - 0.019, 0.007)
            for j in range(13 if b.close else 7):
                with b.frame((0, 0, high - 0.015), turn=j * 2.4, tilt=0.262 + 0.072 * j):
                    petal(b, b.rng.uniform(0.075, 0.133), 0.013, b.rng.choice(LEAVES))
            flower(
                b,
                ((-0.028, 0.025, 0.014)[i], 0, high + (0.151, 0.143, 0.118)[i]),
                ("ffe4ac", "eb6440", "fff0cf")[i],
                0.93,
            )
            if b.close:
                flower(
                    b,
                    ((0.035, -0.037, -0.054)[i], -0.029, high + 0.087),
                    ("ff9545", "ffa742", "ff865a")[i],
                    1.18,
                )


def floats(b):
    b.box((0, -0.032, 1.146), (0.589, 0.105, 0.094), OAK, 0.008, "wood")
    for i, sign in enumerate((-1, 1)):
        z = 0.704 - 0.154 * i
        x = sign * 0.133
        b.box((x, -0.117, 1.149), (0.051, 0.197, 0.052), "be8859", 0.005, "wood")
        b.lathe((x, -0.133, z), [(0.015, 0.104), (0.014, 1.16 - z)], "d6b689", sides=10)
        if b.close:
            for h in (1.091, z + 0.206):
                b.lathe(
                    (x, -0.133, h),
                    [(0.016, -0.021), (0.025, -0.012), (0.023, 0.012), (0.015, 0.021)],
                    "b78e59",
                    sides=12,
                )
        profile = [
            (0.07, -0.134),
            (0.099, -0.102),
            (0.099, 0.057),
            (0.067, 0.13),
            (0.041, 0.149),
            (0.031, 0.19),
        ]
        b.lathe((x, -0.133, z), profile, ("bf5340", COPPER)[i], sides=20)
        b.lathe((x, -0.133, z), [(0.101, -0.061), (0.101, 0.013)], SALT, sides=20)
