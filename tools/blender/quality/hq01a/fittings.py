"""Small-scale signs of use. Each fitting has a real mounting point."""

from math import cos, sin

from bench import PI, TAU, lathe, loft, solid

RED = "CE4729"
MILK = "F9DF9E"
IRON = "343B3D"
BRASS = "EAA24A"
HONEY = "FFBB49"
DARK = "572C20"


def door(b):
    b.box("Recess", (0, 0.049, 0.727), (0.637, 0.061, 1.165), "5E2117")
    for i in range(7):
        b.box(
            "Tongue",
            ((i - 3) * 0.086, 0.003, 0.716),
            (0.083, 0.047, 1.126),
            RED,
            "paint",
            0.006,
            gain=(0.88, 1.03, 0.94, 1, 1.09, 0.98, 0.95)[i],
        )
    b.box("Kick rail", (0, -0.032, 0.236), (0.602, 0.048, 0.111), "A93C20", "paint")
    b.box("Weatherboard", (0, -0.048, 0.297), (0.61, 0.047, 0.036), "E06132", "paint")
    b.box("Inner tread", (0, -0.071, 0.116), (0.677, 0.256, 0.089), "AE8261", "stone", 0.015)
    b.box("Threshold", (0, -0.037, 0.159), (0.654, 0.202, 0.036), "75432A", bevel=0.009)
    b.box("Flag", (0, -0.183, 0.041), (0.915, 0.278, 0.082), "CFAC85", "stone", 0.015)
    b.disk("Port bed", (0, -0.031, 0.915), 0.177, 0.047, DARK, "pine", 0.005, n=32)
    b.disk("Port", (0, -0.058, 0.915), 0.137, 0.011, HONEY, "glass", 0.002, n=32)
    b.part(
        "Eyebrow",
        (0, -0.049, 0.915),
        lathe(
            [(0.164, 0), (0.164, 0.023), (0.152, 0.037), (0.13, 0.037), (0.12, 0.022), (0.12, 0)],
            36 if b.close else 12,
            hollow=True,
        ),
        MILK,
        "paint",
        0.004,
        (PI / 2, 0, 0),
    )
    b.box("Lock plate", (0.205, -0.032, 0.556), (0.077, 0.029, 0.177), IRON, "paint", 0.012)
    b.disk("Knob", (0.204, -0.068, 0.588), 0.038, 0.057, BRASS, bevel=0.012)
    if not b.close:
        return
    b.disk("Escutcheon", (0.206, -0.051, 0.506), 0.019, 0.014, BRASS, n=12)
    b.box("Slot", (0.206, -0.059, 0.501), (0.009, 0.006, 0.019), DARK, bevel=0.002)
    for s in (-1, 1):
        b.box("Stop", (0.307 * s, -0.058, 0.733), (0.021, 0.054, 1.119), "B47040", bevel=0.005)
        b.box("Foot", (0.36 * s, -0.054, 0.182), (0.135, 0.19, 0.212), "844027", bevel=0.012)
        b.box("Collar", (0.36 * s, -0.054, 0.277), (0.144, 0.199, 0.049), "B76B31")
        b.disk("Trenail", (0.36 * s, -0.11, 0.358), 0.017, 0.017, "CB8C4D", "pine", n=10)
    for z in (0.37, 1.148):
        strap = solid(
            [
                (-0.299, -0.027),
                (-0.154, -0.018),
                (-0.115, -0.029),
                (-0.081, 0),
                (-0.115, 0.029),
                (-0.154, 0.018),
                (-0.299, 0.027),
            ],
            -0.045,
            -0.021,
            1,
        )
        b.part("Strap", (0, 0, z), strap, IRON, "paint", 0.005)
        b.disk("Hinge knuckle", (-0.301, -0.057, z), 0.014, 0.106, IRON, rot=(0, 0, 0))
        for x in (-0.265, -0.19, -0.118):
            b.disk("Bolt", (x, -0.049, z), 0.009, 0.011, BRASS, n=8)
    for j in range(8):
        t = j * PI / 4
        b.disk("Rivet", (0.143 * cos(t), -0.088, 0.915 + 0.143 * sin(t)), 0.009, 0.009, BRASS, n=8)
    for a in (-PI / 4, PI / 4):
        b.box(
            "Port muntin", (0, -0.069, 0.915), (0.256, 0.012, 0.014), "DA9441", "brass", 0.003, rot=(0, a, 0)
        )


def blade(b, colour, length, width):
    """Crease a leaf down the midrib and turn up the point."""
    rings = []
    for t, w, z in [(0, 0.07, 0), (0.43, 0.95, 0.12), (0.72, 1, 0.18), (1, 0.05, 0.11)]:
        rings.append(
            [
                (width * x * w, -t * length, length * z + y * width)
                for x, y in [(-1, 0), (0, 0.33), (1, 0), (0, -0.25)]
            ]
        )
    b.part("Leaf", (0, 0, 0), loft(rings), colour, "slip", rounded=True)


def bloom(b, tint):
    for i in range(6):
        with b.at((0, 0, 0), (-0.24, 0, TAU * i / 6)):
            blade(b, tint, 0.044, 0.019)
    b.disk("Pollen", (0, 0, 0.012), 0.017, 0.021, "FFB027", "slip", 0.005, rot=(0, 0, 0), n=10)


def box_garden(b):
    for x in (-0.212, 0.212):
        b.box("Bracket", (x, -0.162, 0.358), (0.04, 0.273, 0.043), DARK)
        b.box("Strut", (x, -0.23, 0.409), (0.041, 0.042, 0.128), DARK)
    b.box("Compost", (0, -0.221, 0.477), (0.547, 0.13, 0.089), "453121", "stone")
    for s in (-1, 1):
        b.box("Box side", (s * 0.285, -0.219, 0.457), (0.04, 0.186, 0.146), DARK)
        b.box("Box slat", (0, -0.219 + s * 0.083, 0.452), (0.574, 0.029, 0.125), "864128")
        b.box("Lip", (0, -0.219 + s * 0.084, 0.518), (0.611, 0.039, 0.029), "B85830")
        if b.close:
            for x in (-0.26, 0.26):
                b.disk("Tack", (x, -0.319, 0.453 + s * 0.033), 0.009, 0.011, BRASS, n=8)
    rng = b.rng
    for i in range(7):
        with b.at(((i - 3) * 0.08, -0.23 + rng.uniform(-0.036, 0.029), 0.507)):
            for j in range(6 if b.close else 2):
                with b.at((0, 0, 0), (rng.uniform(-1.46, 0.22), 0, j * 2.4 + i)):
                    blade(
                        b,
                        rng.choice(["345E38", "729443", "91AB48", "478159"]),
                        rng.uniform(0.091, 0.168),
                        0.035,
                    )
            if b.close:
                z = rng.uniform(0.072, 0.144)
                b.disk("Stem", (0, 0, z / 2), 0.005, z, "5D772F", "slip", 0, (0, 0, 0), 6)
                with b.at((0, 0, z), (rng.uniform(0.45, 1.4), rng.uniform(-0.65, 0.65), 0)):
                    bloom(b, (RED, MILK, RED, "FF823C", MILK, RED, MILK)[i])


def floats(b):
    b.box("Hook rail", (0, -0.025, 1.056), (0.536, 0.049, 0.093), DARK)
    for i, z in enumerate((0.642, 0.525, 0.701)):
        with b.at(((i - 1) * 0.151, -0.096, z), (0, (i - 1) * -0.103, 0)):
            b.disk("Peg", (0, -0.002, 1.057 - z), 0.021, 0.137, "C08649", "pine")
            b.disk(
                "Hemp",
                (0, 0, (0.12 + 1.057 - z) / 2),
                0.009,
                1.057 - z - 0.12,
                "B98048",
                "pine",
                0,
                (0, 0, 0),
                8,
            )
            tint = [RED, "2A887B", "E88428"][i]
            for colour, profile in [
                (tint, [(0.044, -0.14), (0.069, -0.112), (0.069, -0.048)]),
                (MILK, [(0.068, -0.049), (0.068, 0.037)]),
                (tint, [(0.069, 0.036), (0.069, 0.074), (0.038, 0.135)]),
            ]:
                b.part("Net float", (0, 0, 0), lathe(profile, 16), colour, "paint", 0.006)
            b.disk("Eyelet", (0, 0, 0.139), 0.03, 0.044, "915532", "pine", 0.004, (0, 0, 0))


def dress(b, side):
    if side == 0:
        with b.at((0.94, 0, 0)):
            box_garden(b)
    if side == 1 and b.close:
        with b.at((0.471, 0, 0)):
            floats(b)
    if side == 0 and b.close and b.stage >= 6:
        with b.at((0.94, -0.319, 0.45)):
            inlay(b)


def inlay(b):
    """A tiny shoal in cream slip, one flipped tail and one dot per fish."""
    for j in range(3):
        with b.at(((j - 1) * 0.128, 0, 0.009 if j == 1 else -0.004), (0, -0.095, 0)):
            outline = [
                (-0.049, 0.022),
                (-0.021, 0.006),
                (0.005, 0.021),
                (0.032, 0.014),
                (0.054, 0),
                (0.03, -0.015),
                (0.005, -0.02),
                (-0.021, -0.006),
                (-0.049, -0.022),
            ]
            b.part("Minnow", (0, 0, 0), solid(outline, -0.003, 0.004, 1), "F5D291", "paint", 0.0014)
            b.disk("Eye", (0.028, -0.004, 0.004), 0.004, 0.003, DARK, "paint", 0.0006, n=8)


def latch(b):
    """Little brass turn-button. A scalloped cafe curtain meets the top putty."""
    b.box("Keep", (0, -0.085, 0.82), (0.062, 0.014, 0.032), "A06935", "brass", 0.004)
    b.box("Turn", (0, -0.095, 0.834), (0.015, 0.01, 0.058), BRASS, "brass", 0.003, rot=(0, -0.42, 0))
    b.disk("Pivot", (0, -0.102, 0.82), 0.009, 0.01, MILK, "brass", 0.002, n=10)
    for s in (-1, 1):
        for i in range(5):
            drop = 0.041 + 0.004 * i**2
            outline = [
                (-0.023, 0),
                (0.023, 0),
                (0.023, 0.016 - drop),
                (0.012, 0.004 - drop),
                (0, -drop),
                (-0.012, 0.004 - drop),
                (-0.023, 0.016 - drop),
            ]
            b.part(
                "Valance",
                (s * (0.035 + i * 0.043), -0.023, 1.072),
                solid(outline, -0.005, 0.005, 1),
                "FFE0A0",
                "paint",
                0.002,
                gain=1 - 0.05 * (i % 2),
            )
        b.disk("Fixing", (s * 0.277, -0.138, 1.161), 0.011, 0.012, BRASS, n=10)


def kiln(b):
    """Turned rings below the flue rim, soot inside, folded corners on the flashing."""
    for z, r in ((3.214, 0.143), (3.291, 0.131)):
        b.part(
            "Pot band",
            (0, 0, z),
            lathe(
                [
                    (r - 0.005, -0.011),
                    (r, -0.007),
                    (r, 0.007),
                    (r - 0.004, 0.012),
                    (0.115, 0.012),
                    (0.115, -0.011),
                ],
                32,
                hollow=True,
            ),
            "D87546",
            "slip",
            0.003,
        )
    # The bands are bored right through so the pot stays open.
    for side in (-1, 1):
        b.box("Coping course", (0, 0.101 * side, 3.085), (0.405, 0.199, 0.057), "A47551", "stone", 0.008)
        for x in (-0.165, 0, 0.165):
            b.disk("Rose nail", (x, 0.214 * side, 2.58), 0.009, 0.009, "F6B860", n=10)
    for i in range(4):
        with b.at((0, 0, 0), (0, 0, PI * i / 2)):
            b.box("Coving", (0, -0.201, 3.114), (0.407, 0.018, 0.026), "D2A071", "stone", 0.005)
