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
    b.box("Recess", (0, .049, .727), (.637, .061, 1.165), "5E2117")
    for i in range(7):
        b.box("Tongue", ((i - 3) * .086, .003, .716), (.083, .047, 1.126),
              RED, "paint", .006, gain=(.88, 1.03, .94, 1, 1.09, .98, .95)[i])
    b.box("Kick rail", (0, -.032, .236), (.602, .048, .111), "A93C20", "paint")
    b.box("Weatherboard", (0, -.048, .297), (.61, .047, .036), "E06132", "paint")
    b.box("Inner tread", (0, -.071, .116), (.677, .256, .089), "AE8261", "stone", .015)
    b.box("Threshold", (0, -.037, .159), (.654, .202, .036), "75432A", bevel=.009)
    b.box("Flag", (0, -.183, .041), (.915, .278, .082), "CFAC85", "stone", .015)
    b.disk("Port bed", (0, -.031, .915), .177, .047, DARK, "pine", .005, n=32)
    b.disk("Port", (0, -.058, .915), .137, .011, HONEY, "glass", .002, n=32)
    b.part("Eyebrow", (0, -.049, .915), lathe([(.164, 0), (.164, .023), (.152, .037),
           (.13, .037), (.12, .022), (.12, 0)], 36 if b.close else 12),
           MILK, "paint", .004, (PI / 2, 0, 0))
    b.box("Lock plate", (.205, -.032, .556), (.077, .029, .177), IRON, "paint", .012)
    b.disk("Knob", (.204, -.068, .588), .038, .057, BRASS, bevel=.012)
    if not b.close:
        return
    b.disk("Escutcheon", (.206, -.051, .506), .019, .014, BRASS, n=12)
    b.box("Slot", (.206, -.059, .501), (.009, .006, .019), DARK, bevel=.002)
    for s in (-1, 1):
        b.box("Stop", (.307 * s, -.058, .733), (.021, .054, 1.119), "B47040", bevel=.005)
        b.box("Foot", (.36 * s, -.054, .182), (.135, .19, .212), "844027", bevel=.012)
        b.box("Collar", (.36 * s, -.054, .277), (.144, .199, .049), "B76B31")
        b.disk("Trenail", (.36 * s, -.11, .358), .017, .017, "CB8C4D", "pine", n=10)
    for z in (.37, 1.148):
        strap = solid([(-.299, -.027), (-.154, -.018), (-.115, -.029), (-.081, 0),
                       (-.115, .029), (-.154, .018), (-.299, .027)], -.045, -.021, 1)
        b.part("Strap", (0, 0, z), strap, IRON, "paint", .005)
        b.disk("Hinge knuckle", (-.301, -.057, z), .014, .106, IRON, rot=(0, 0, 0))
        for x in (-.265, -.19, -.118):
            b.disk("Bolt", (x, -.049, z), .009, .011, BRASS, n=8)
    for j in range(8):
        t = j * PI / 4
        b.disk("Rivet", (.143 * cos(t), -.088, .915 + .143 * sin(t)),
               .009, .009, BRASS, n=8)
    for a in (-PI / 4, PI / 4):
        b.box("Port muntin", (0, -.069, .915), (.256, .012, .014), "DA9441",
              "brass", .003, rot=(0, a, 0))


def blade(b, colour, length, width):
    """Crease a leaf down the midrib and turn up the point."""
    rings = []
    for t, w, z in [(0, .07, 0), (.43, .95, .12), (.72, 1, .18), (1, .05, .11)]:
        rings.append([(width * x * w, -t * length, length * z + y * width)
                      for x, y in [(-1, 0), (0, .33), (1, 0), (0, -.25)]])
    b.part("Leaf", (0, 0, 0), loft(rings), colour, "slip", rounded=True)


def bloom(b, tint):
    for i in range(6):
        with b.at((0, 0, 0), (-.24, 0, TAU * i / 6)):
            blade(b, tint, .044, .019)
    b.disk("Pollen", (0, 0, .012), .017, .021, "FFB027", "slip", .005, rot=(0, 0, 0), n=10)


def box_garden(b):
    for x in (-.212, .212):
        b.box("Bracket", (x, -.162, .358), (.04, .273, .043), DARK)
        b.box("Strut", (x, -.23, .409), (.041, .042, .128), DARK)
    b.box("Compost", (0, -.221, .477), (.547, .13, .089), "453121", "stone")
    for s in (-1, 1):
        b.box("Box side", (s * .285, -.219, .457), (.04, .186, .146), DARK)
        b.box("Box slat", (0, -.219 + s * .083, .452), (.574, .029, .125), "864128")
        b.box("Lip", (0, -.219 + s * .084, .518), (.611, .039, .029), "B85830")
        if b.close:
            for x in (-.26, .26):
                b.disk("Tack", (x, -.319, .453 + s * .033), .009, .011, BRASS, n=8)
    rng = b.rng
    for i in range(7):
        with b.at(((i - 3) * .08, -.23 + rng.uniform(-.036, .029), .507)):
            for j in range(6 if b.close else 2):
                with b.at((0, 0, 0), (rng.uniform(-1.46, .22), 0, j * 2.4 + i)):
                    blade(b, rng.choice(["345E38", "729443", "91AB48", "478159"]),
                          rng.uniform(.091, .168), .035)
            if b.close:
                z = rng.uniform(.072, .144)
                b.disk("Stem", (0, 0, z / 2), .005, z, "5D772F", "slip", 0, (0, 0, 0), 6)
                with b.at((0, 0, z), (rng.uniform(.45, 1.4), rng.uniform(-.65, .65), 0)):
                    bloom(b, (RED, MILK, RED, "FF823C", MILK, RED, MILK)[i])


def floats(b):
    b.box("Hook rail", (0, -.025, 1.056), (.536, .049, .093), DARK)
    for i, z in enumerate((.642, .525, .701)):
        with b.at(((i - 1) * .151, -.096, z), (0, (i - 1) * -.103, 0)):
            b.disk("Peg", (0, -.002, 1.057 - z), .021, .137, "C08649", "pine")
            b.disk("Hemp", (0, 0, (.12 + 1.057 - z) / 2), .009, 1.057 - z - .12,
                   "B98048", "pine", 0, (0, 0, 0), 8)
            tint = [RED, "2A887B", "E88428"][i]
            for colour, profile in [(tint, [(.044, -.14), (.069, -.112), (.069, -.048)]),
                                    (MILK, [(.068, -.049), (.068, .037)]),
                                    (tint, [(.069, .036), (.069, .074), (.038, .135)])]:
                b.part("Net float", (0, 0, 0), lathe(profile, 16), colour, "paint", .006)
            b.disk("Eyelet", (0, 0, .139), .03, .044, "915532", "pine", .004, (0, 0, 0))


def dress(b, side):
    if side == 0:
        with b.at((.94, 0, 0)):
            box_garden(b)
    if side == 1 and b.close:
        with b.at((.471, 0, 0)):
            floats(b)

