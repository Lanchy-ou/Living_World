"""Float line. A two-tile section of pier and a drying rack on splayed legs."""
import math

from shapes import Sculpture, beam, boards, box, grid, mix, shade
from street import timber
from walls import OAK

FLAX = "EDCE89"
KELP = "256663"
CORAL = "EF5941"
SHELL = "FFF1C8"
CORKS = (CORAL, SHELL, CORAL, SHELL, CORAL)
SLATS = ("CC9359", "D8A971", "B97E52", "CB935F", "E0B676")


def beads(b, point, segments=6, bands=4):
    for i, colour in enumerate(CORKS):
        b.pellet(point((i - 2) * 0.285), (0.069, 0.077, 0.085), colour, rot=(0, 11 * (2 - i), 0),
                 segments=segments, bands=bands, lump=0.005, glaze=0.5)


def binding(b, x, y, z, r, dz=0.0):
    rings = []
    for h, w in ((-0.022, r), (0.004, r + 0.012), (0.026, r)):
        rings.append([(x + w * math.cos(a), y + w * math.sin(a), z + h + dz * math.sin(a))
                      for a in (i * math.tau / 8 for i in range(8))])
    b.rings(rings, ["C28551", FLAX, SHELL], closed=False)


def line(x):
    """The high rail dips between the two knots."""
    return (x, 0.372, 0.492 + 0.32 * x * x + 0.024 * x)


def quay_pier():
    b = Sculpture()
    for y in (-0.31, 0.31):
        beam(b, [(-0.99, y, 0.115), (0.99, y, 0.115)], 0.115, 0.14, timber(OAK), caps=True)
    for i in range(9):
        # Both end boards reach the tile edge with identical profiles. The
        # intervening boards can bow out of line without opening the join.
        x = (i - 4) * 2 / 9
        end = i in (0, 8)
        wobble = 0 if end else math.sin(i)
        c = SLATS[i % len(SLATS)]
        grain = timber((shade(c, 0.69), c), 0.3 * i)
        beam(b, [(x, -0.46 + 0.016 * wobble, 0.20),
                 (x + 0.005 * wobble, 0.0, 0.211),
                 (x, 0.46 - 0.009 * wobble, 0.203)],
             2 / 9 if end else 0.215, 0.078, grain, r=0.023, caps=True)
    for x in (-0.867, 0.867):
        for y in (-0.388, 0.388):
            h = (0.855 if y > 0 else 0.491) + 0.024 * x
            rings = [[(x + r * math.cos(a), y + r * math.sin(a), z) for a in
                      (i * math.tau / 8 for i in range(8))]
                     for z, r in ((0, 0.10), (0.253, 0.092), (h - 0.026, 0.088), (h, 0.071))]
            b.rings(rings, [KELP, "74432A", "8E553E", "D6A771"])
            binding(b, x, y, h - 0.129, 0.094, -0.009)
            binding(b, x, y, h - 0.082, 0.094, 0.008)

    b.coil([(line(i * 0.171), 0.026) for i in range(-5, 6)], FLAX, segments=5)
    beads(b, line)
    # The loose end doubles back across a small coil laid flat on the boards.
    coil = []
    for i in range(19):
        a = -math.tau * i / 9
        r = 0.061 + i * 0.0057
        coil.append(((-0.486 + r * math.cos(a), -0.03 + r * math.sin(a), 0.273), 0.026))
    b.coil(coil + [((-0.49, -0.248, 0.271), 0.024)], FLAX, segments=4)
    return b


def mid_quay_pier():
    """Keep both ends square. Collapsing the nine loose boards opens a gap."""
    b = Sculpture()
    boards(b, (-1, -0.46, 0.15), (1, 0, 0), (0, 1, 0), 2, 0.92, 9,
           lambda i, p, v: SLATS[i % len(SLATS)], thick=0.097, groove=0.017)
    for x in (-0.867, 0.867):
        for y in (-0.388, 0.388):
            h = (0.855 if y > 0 else 0.491) + 0.024 * x
            rings = [[(x + r * math.cos(a), y + r * math.sin(a), z) for a in
                      (i * math.tau / 6 for i in range(6))]
                     for z, r in ((0, 0.10), (h - 0.15, 0.091), (h - 0.11, 0.104), (h, 0.078))]
            b.rings(rings, [KELP, "794433", FLAX, "D6A771"])
    b.coil([(line(i * 0.285), 0.033) for i in range(-3, 4)], FLAX, segments=4)
    beads(b, line, segments=4, bands=2)
    return b


def far_quay_pier():
    b = Sculpture()
    box(b, (-1, -0.46, 0.099), (2, 0, 0), (0, 0.92, 0), (0, 0, 0.148),
        lambda p: mix("764530", "D3A267", (p.z - 0.099) / 0.148), skip="z")
    for x in (-0.87, 0.87):
        for y in (-0.39, 0.39):
            h = 0.86 if y > 0 else 0.49
            box(b, (x - 0.092, y - 0.092, 0), (0.184, 0, 0), (0, 0.184, 0), (0, 0, h),
                lambda p: "BA7A44" if p.z else "4D3124", skip="z")
    for side in (-1, 1):
        grid(b, (-side, 0, side), (0, 1), lambda u, v: (0.87 * u, 0.38, 0.46 + 0.26 * abs(u) + 0.08 * v),
             lambda p, u, v: FLAX if u else CORAL)
    return b


def net_rack():
    b = Sculpture()
    for x in (-0.826, 0.826):
        for side in (-1, 1):
            foot = len(b.points)
            beam(b, [(x, side * 0.347, 0), (x, 0, 1.23), (x, -side * 0.034, 1.37)],
                 0.10, 0.113, timber(OAK, side), caps=True, r=0.024)
            # Cut the eight corners of the splayed leg flush with the floor.
            for p in b.points[foot:foot + 8]:
                p.z = 0.0
        beam(b, [(x, -0.28, 0.23), (x, 0.28, 0.23)], 0.062, 0.071, timber(), caps=True)
        binding(b, x, 0, 1.16, 0.088, 0.018)
        binding(b, x, 0, 1.114, 0.089, 0.016)
    beam(b, [(-0.995, 0.0, 1.236), (0.0, -0.014, 1.202), (0.99, 0.0, 1.26)],
         0.121, 0.135, timber(("9C6137", "DBA76B")), caps=True, r=0.036)

    def knot(i, j):
        v = j / 6
        x = (i - 5) / 5
        sag = (1 - x * x) * (0.145 + 0.14 * v)
        return (x * (0.786 - 0.134 * v), -0.061 - 0.159 * v + 0.052 * math.sin(x * 6) * v,
                1.209 - 0.818 * v - sag + x * (0.012 + 0.045 * v))

    # Continuous diagonal strings share knots and bow out of the drying frame.
    for direction, dye in ((1, KELP), (-1, "459889")):
        for start in range(-4, 10, 2):
            if direction == -1:
                start = 10 - start
            strand = [(knot(start + direction * j, j), 0.015) for j in range(7)
                      if 0 <= start + direction * j <= 10]
            b.coil(strand, dye, segments=3)
    for i in (0, 10):
        b.coil([(knot(i, j), 0.02) for j in range(0, 7, 2)], FLAX, segments=4)
    for j in (0, 6):
        b.coil([(knot(i, j), 0.023) for i in range(0, 11, 2)], FLAX if j == 0 else KELP, segments=5)
    beads(b, lambda x: knot(5 + x / 0.1572, 0))
    for i in range(0, 11, 2):
        b.pellet(knot(i, 6), (0.044, 0.043, 0.056), "2A4849", segments=5, bands=3, glaze=0.4)
    return b


def far_net_rack():
    b = Sculpture()
    for x in (-0.826, 0.826):
        box(b, (x - 0.067, -0.072, 0), (0.134, 0, 0), (0, 0.144, 0), (0, 0, 1.36),
            lambda p: "925634", skip="z")
    box(b, (-0.99, -0.073, 1.144), (1.98, 0, 0), (0, 0.146, 0), (0, 0, 0.14),
        lambda p: "D49756", skip="z")
    for side in (-1, 1):
        grid(b, (-side, 0, side), (0, 1), lambda u, v: (u * (0.656 + 0.14 * v), -0.18 + 0.12 * v,
             0.119 + 0.25 * abs(u) + v * (0.948 - 0.118 * abs(u))),
             lambda p, u, v: "489889" if v else "25545A")
    for x in (-0.49, 0.49):
        b.coil([((x - 0.105, -0.111, 1.138), 0.111), ((x + 0.105, -0.111, 1.138), 0.103)],
               CORAL, segments=3)
    return b
