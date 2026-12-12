"""Cut slates, the half-round ridge, framing and fittings."""

from math import atan, cos, pi, sin, sqrt

import fisher
from house import BISQUE, CREAM, FIR, GILT, HOOD, INK, LAMP, LEAD, MINT, OIL, STACK

SEA = ("25577e", "20688e", "287e9d", "3199a2", "338b9a")
STONE = ("c58467", "dea27b", "ac6857", "be7862", "de9172")


def slope(b, size, side):
    span, half, _, pitch = size
    run = span * sqrt(1 + pitch ** 2)
    small = size == HOOD
    rows, columns = (4, 5) if small else (7, 12)
    height = run / rows
    width = 2 * half / columns
    lip = 0.026 if small else 0.036
    front = not small and not side

    # Cut back the main fascia where the little gable projects from the front.
    for sign in (-1, 1):
        cut = 0.43 if front else 0
        x = sign * (half + cut) / 2
        b.box((x, -run * 0.5, -0.034), (half - cut, run, 0.093), LEAD, 0.005, "edge")
        b.box((x, -run + 0.027, -0.051), (half - cut, 0.09, 0.114), FIR, 0.012, "wood")
        b.box((x, -run - 0.012, -0.03), (half - cut, 0.038, 0.053), CREAM, 0.006, "wood")
        if not small or (sign < 0) == (side == 0):
            b.box((sign * half, -run / 2, -0.02), (0.113, run + 0.088, 0.161),
                  FIR, 0.016, "wood")
            b.box((sign * half, -run / 2 - 0.015, 0.06), (0.128, run + 0.073, 0.059),
                  "81c4b2", 0.012, "wood")
            b.box((sign * (half + 0.048), -run / 2, -0.045), (0.036, run + 0.064, 0.057),
                  CREAM, 0.009, "wood")
    if front:
        b.box((0, -0.52, -0.04), (0.866, 1.04, 0.08), LEAD, 0.004, "edge")
    for row in range(rows):
        foot = -run + height * row
        for i in range(columns + row % 2):
            lo = max(-half + 0.048, -half + (i - (row % 2) / 2) * width)
            hi = min(half - 0.048, -half + (i + 1 - (row % 2) / 2) * width)
            if front and foot < -1.12 and max(abs(lo), abs(hi)) <= 0.42:
                continue
            if front and foot < -1.28:
                if lo < 0:
                    hi = min(-0.42, hi)
                else:
                    lo = max(0.42, lo)
            if hi - lo < 0.04:
                continue
            x = (lo + hi) / 2
            color = b.rng.choice(SEA)
            offset = b.rng.uniform(-0.009, 0.009)
            variant = b.rng.randrange(4)
            with b.frame((x, foot + offset - 0.034, 0.048), tilt=-atan(lip / height)):
                a = (hi - lo - 0.007) / 2
                length = height + 0.048
                bevel = min(0.046, a * 0.44)
                if b.close or row == 0:
                    outline = [(-a, length), (-a, bevel * 0.7), (-a + bevel, 0),
                               (a - bevel, 0), (a, bevel * 0.7), (a, length)]
                    # The half-slates beside the verge have a shorter diagonal.
                    # Leave a straight segment between its two corner fillets.
                    radius = min(0.007, 0.43 * bevel) if b.close else 0
                    b.plate(outline, 0, lip, color, radius, f"tile{variant}")
                else:
                    b.lap(a, length, lip, color, f"tile{variant}")


def ridge(b, size):
    small = size == HOOD
    half = size[1] + (0.015 if small else 0.078)
    r = 0.092 if small else 0.146
    count = 4 if small else 10
    step = 2 * half / count
    n = 12 if b.close else 5
    arc = [(cos(pi * i / n) * r, sin(pi * i / n) * r - 0.024) for i in range(n + 1)]
    arc += [(-r, -0.08), (r, -0.08)]
    with b.frame(turn=pi / 2):
        for i in range(count):
            y = -half + step * (i + 0.5)
            if not small and abs(-y - STACK) < 0.15:
                continue
            b.panel(arc, y, step - 0.005, ("df5436", "ef7742", "e56940")[i % 3], 0.008)
            if b.close:
                band = [(x * 1.05, z + 0.01) for x, z in arc]
                b.panel(band, y - step * 0.41, 0.036, "ffa466", 0.005)


def stack(b):
    b.box((0, 0, 0.412), (0.407, 0.407, 0.79), "a9694d", 0.012, "stone")
    b.box((0, 0, 0.235), (0.51, 0.52, 0.17), LEAD, 0.012, "metal")
    for i in range(4):
        with b.frame(turn=i * pi / 2):
            for j in range(5):
                z = 0.275 + j * 0.118
                length = 0.4 if (i + j) % 2 else 0.472
                if (i + j) % 2 and b.close:
                    for sign in (-1, 1):
                        b.box((sign * length / 4, -0.211, z), (length / 2 - 0.006, 0.048, 0.115),
                              b.rng.choice(STONE), 0.009, "stone")
                else:
                    b.box((0, -0.211, z), (length, 0.048, 0.115), b.rng.choice(STONE), 0.011, "stone")
    b.box((0, 0, 0.82), (0.528, 0.528, 0.076), FIR, 0.013, "stone")
    b.box((0, 0, 0.87), (0.56, 0.56, 0.103), "ffd098", 0.018, "stone")
    b.lathe((0, 0, 0.91), [(0.174, 0), (0.156, 0.09), (0.172, 0.104), (0.173, 0.153),
                            (0.155, 0.166), (0.117, 0.166), (0.107, 0.13), (0.115, 0)],
            BISQUE, sides=24, closed=True)
    b.lathe((0, 0, 0.926), [(0.116, 0), (0.115, 0.036)], "281e29")


def timbers(b, side):
    half = 0.975 if side % 2 else 1.47
    b.box((0, 0.014, 0.82), (2 * half - 0.07, 0.044, 1.175), "edaa64", 0.011, "boards")
    b.box((0, -0.03, 0.287), (2 * half, 0.079, 0.074), FIR, 0.01, "wood")
    b.box((0, -0.015, 1.409), (2 * half, 0.115, 0.138), FIR, 0.012, "wood")
    if side % 2:
        b.box((0, -0.007, 1.507), (1.95, 0.084, 0.075), CREAM, 0.008, "wood")
    if side == 1:
        fisher.ring(b)
    b.box((-half, -0.006, 0.815), (0.131, 0.14, 1.21), FIR, 0.014, "wood")
    count = 5 if side % 2 else 8
    for j in range(count):
        width = half * 2 / count
        b.box((-half + (j + 0.5) * width, -0.014, 0.122), (width - 0.006, 0.106, 0.244),
              b.rng.choice(("b79277", "cc9671", "c08466", "a67662")), 0.026, "stone")


def window(b, side, x):
    b.box((0, -0.044, 0), (0.634, 0.115, 0.776), INK, 0.021, "wood")
    b.box((0, -0.102, 0), (0.497, 0.037, 0.615), LAMP, 0.012, "glass")
    for sign in (-1, 1):
        b.box((sign * 0.267, -0.12, 0), (0.071, 0.13, 0.656), CREAM, 0.012, "wood")
        b.box((0, -0.109, sign * 0.332), (0.63, 0.157, 0.074), CREAM, 0.009, "wood")
        with b.frame((sign * 0.385, -0.082, 0), turn=sign * 0.14):
            b.box((0, 0, 0), (0.163, 0.076, 0.706), OIL, 0.014, "wood")
            for z in (-0.246, 0.246):
                b.box((0, -0.043, z), (0.177, 0.044, 0.056), MINT, 0.007, "wood")
                if b.close:
                    for u in (-0.056, 0.056):
                        tack(b, u, -0.062, z)
            if b.close:
                for u in (-0.038, 0.038):
                    b.box((u, -0.035, 0), (0.072, 0.021, 0.679), "328478", 0.005, "wood")
                b.panel([(-0.043, 0), (0, 0.074), (0.043, 0), (0, -0.074)],
                        -0.049, 0.012, MINT, 0.004)
    b.box((0, -0.14, 0), (0.033, 0.045, 0.604), CREAM, 0.006, "wood")
    b.box((0, -0.14, 0.024), (0.48, 0.049, 0.036), CREAM, 0.006, "wood")
    b.box((0, -0.116, -0.37), (0.736, 0.237, 0.093), FIR, 0.013, "wood")
    if b.close:
        b.box((0, -0.113, 0.377), (0.677, 0.215, 0.041), FIR, 0.007, "wood")
        for sign in (-1, 1):
            b.box((sign * 0.22, -0.112, -0.452), (0.068, 0.149, 0.09), FIR, 0.012, "wood")
    if side == 0:
        if x > 0:
            fisher.blossoms(b)
        else:
            fisher.buoys(b)


def tack(b, x, y, z):
    with b.frame((x, y, z), tilt=pi / 2):
        b.lathe((0, 0, 0), [(0.012, 0), (0.012, 0.008), (0.008, 0.013)], GILT, "metal", 8)


def door(b):
    # Local frame is the street wall. The fish sits at the very front of the gable.
    with b.frame((0, 0.975, 0)):
        fisher.catch(b)
    b.box((0, -0.075, 0.705), (0.804, 0.17, 1.227), INK, 0.014, "wood")
    for sign in (-1, 1):
        b.box((sign * 0.353, -0.137, 0.702), (0.106, 0.19, 1.182), FIR, 0.012, "wood")
        b.box((sign * 0.291, -0.173, 0.702), (0.034, 0.088, 1.17), CREAM, 0.006, "wood")
    b.box((0, -0.17, 1.277), (0.9, 0.205, 0.116), FIR, 0.014, "wood")
    for i in range(5):
        b.box(((i - 2) * 0.109, -0.16, 0.651), (0.107, 0.059, 1.071),
              ("bd382a", "d84129", "e54c30")[i % 3], 0.006, "wood")
    for z in (0.32, 0.984):
        b.box((-0.157, -0.201, z), (0.241, 0.04, 0.054), LEAD, 0.006, "metal")
        if b.close:
            b.box((-0.28, -0.217, z), (0.045, 0.059, 0.096), LEAD, 0.016, "metal")
            for x in (-0.219, -0.082):
                tack(b, x, -0.219, z)
    b.box((0.169, -0.197, 0.621), (0.094, 0.03, 0.193), LEAD, 0.014, "metal")
    if b.close:
        tack(b, 0.169, -0.21, 0.555)
    with b.frame((0.169, -0.206, 0.657), tilt=pi / 2):
        b.lathe((0, 0, 0), [(0.053, 0), (0.047, 0.018), (0.031, 0.033),
                            (0.044, 0.063), (0.021, 0.085)], GILT, "metal")
    for i in range(2):
        b.box((0, -0.198 + 0.076 * i, 0.042 + i * 0.079),
              (0.993 - 0.107 * i, 0.578 - 0.189 * i, 0.084), ("ae7f63", "d5a57d")[i], 0.023, "stone")
