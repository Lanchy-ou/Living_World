"""A sawn frame with infill boards cut around the openings."""

import itertools
import random

from bench import PI, lathe, solid
from fittings import door, dress, kiln, latch
from roof import OAK, roof

PINE = ("CC884C", "D89A5E", "D89557", "D5915A", "DAA368")
ASH = ("CFAF8E", "BF9D82", "DFBF9A", "B99075", "CAB393")
WASH = "257672"
MILK = "FFE5AE"
PANE = "FFBC52"
SEAM = "422B25"
RED = "C34A30"
METAL = "D99542"


def frame(b, half, holes):
    b.box("Lining", (0, 0.119, 0.836), (2 * half - 0.1, 0.073, 1.321), SEAM)
    b.box("Sole", (0, 0.015, 0.229), (2 * half - 0.118, 0.11, 0.081), OAK)
    b.box("Plate", (0, 0.022, 1.425), (2 * half - 0.105, 0.139, 0.129), OAK)
    edges = [-half + 0.056] + [x + j * w for x, w, _ in holes for j in (-1, 1)] + [half - 0.056]
    for i, (left, right) in enumerate(itertools.pairwise(edges)):
        top = 1.385 if i % 2 == 0 else holes[i // 2][2]
        if top <= 0.26:
            continue
        count = max(1, round((right - left) / 0.132))
        pitch = (right - left) / count
        for j in range(count):
            x = left + (j + 0.5) * pitch
            b.box(
                "Board",
                (x, 0.032 + b.rng.uniform(-0.003, 0.003), (top + 0.26) / 2),
                (pitch - 0.004, 0.073, top - 0.26),
                b.rng.choice(PINE),
                bevel=0.006,
            )
        if i % 2:
            b.box("Header", ((left + right) / 2, 0.032, 1.268), (right - left, 0.073, 0.208), "B06A3B")
    b.box("Grout", (0, 0.091, 0.094), (2 * half - 0.032, 0.18, 0.188), "796554", "stone")
    n = round(half * 5)
    edge = half + 0.03 if half == 1.5 else half - 0.15
    cuts = [-edge] + [-edge + 2 * edge * j / n + b.rng.uniform(-0.07, 0.07) for j in range(1, n)] + [edge]
    for a, d in itertools.pairwise(cuts):
        h = b.rng.uniform(0.183, 0.199)
        b.box(
            "Beach stone",
            ((a + d) / 2, 0.051, h / 2),
            (d - a - 0.008, b.rng.uniform(0.158, 0.191), h),
            b.rng.choice(ASH),
            "stone",
            0.021,
            segments=3,
        )


def gable(b):
    b.part("Loft", (0, 0, 0), solid([(-1, 1.474), (1, 1.474), (0, 2.49)], 0.049, 0.14, 1), SEAM)
    for i in range(-6, 7):
        l, r = (i - 0.48) * 0.148, (i + 0.48) * 0.148
        b.part(
            "Gable board",
            (0, 0, 0),
            solid([(l, 1.479), (r, 1.479), (r, 2.488 - abs(r)), (l, 2.488 - abs(l))], -0.003, 0.062, 1),
            b.rng.choice(PINE),
            bevel=0.005,
        )
    for side in (-1, 1):
        b.bar("Brace", (0.594 * side, -0.04, 1.449), (0.08 * side, -0.04, 1.951), 0.094, 0.068, OAK)
    b.disk("Oculus", (0, -0.068, 1.828), 0.218, 0.14, OAK, "pine", 0.012, n=32)
    b.disk("Inner rim", (0, -0.14, 1.828), 0.181, 0.025, MILK, "paint", 0.005, n=32)
    b.disk("Round light", (0, -0.155, 1.828), 0.145, 0.021, PANE, "glass", n=32)
    for a in (0, PI / 2):
        b.box("Cross", (0, -0.17, 1.828), (0.315, 0.025, 0.025), MILK, "paint", 0.004, rot=(0, a, 0))


def window(b):
    b.box("Rebate", (0, 0.043, 0.794), (0.577, 0.075, 0.74), OAK)
    b.box("Pane", (0, -0.002, 0.79), (0.497, 0.022, 0.60), PANE, "glass")
    for side in (-1, 1):
        x = side * 0.268
        b.box("Casing", (x, -0.03, 0.793), (0.058, 0.122, 0.692), MILK, "paint")
        b.box("Rail", (0, -0.03, 0.79 + side * 0.316), (0.495, 0.117, 0.057), MILK, "paint")
        if b.stage >= 3 and b.close:
            with b.at((side * 0.393, -0.038, 0.79), (0, side * 0.011, side * -0.118)):
                shutter(b, side)
        else:
            b.box("Shutter", (side * 0.389, -0.034, 0.8), (0.163, 0.064, 0.681), WASH, "paint")
            for z in (0.554, 1.046):
                b.box("Batten", (side * 0.389, -0.079, z), (0.166, 0.033, 0.053), "58A897", "paint")
    b.box("Mullion", (0, -0.045, 0.79), (0.029, 0.056, 0.602), MILK, "paint", 0.004)
    b.box("Transom", (0, -0.046, 0.812), (0.489, 0.06, 0.031), MILK, "paint", 0.004)
    b.box("Drip", (0, -0.053, 1.161), (0.667, 0.163, 0.065), OAK)
    b.box("Sill", (0, -0.071, 0.426), (0.703, 0.222, 0.077), "8B462A", bevel=0.012)
    if b.stage >= 3 and b.close:
        for s in (-1, 1):
            b.box("Putty", (0.226 * s, -0.044, 0.79), (0.023, 0.061, 0.57), "D19552", bevel=0.004)
            b.box("Putty", (0, -0.041, 0.79 + s * 0.273), (0.441, 0.055, 0.022), "E9BA74", bevel=0.004)
            b.box("Knee", (s * 0.239, -0.067, 0.351), (0.066, 0.125, 0.089), OAK)
            b.disk("Plug", (s * 0.239, -0.134, 0.357), 0.013, 0.009, "C18B56", "pine", n=8)
        b.box("Apron", (0, -0.111, 0.393), (0.612, 0.088, 0.047), "AB5A2C", bevel=0.009)
        b.box("Crown", (0, -0.062, 1.191), (0.692, 0.183, 0.027), "BD6B35", bevel=0.006)
        if b.stage >= 6:
            latch(b)


def shutter(b, side):
    b.box("Back", (0, 0.013, 0), (0.156, 0.039, 0.67), "14484A", "paint")
    for s in (-1, 1):
        b.box("Stile", (s * 0.069, -0.014, 0), (0.029, 0.052, 0.678), "34877C", "paint", 0.005)
        b.box("Top rail", (0, -0.015, s * 0.304), (0.125, 0.056, 0.061), WASH, "paint")
        b.box("Hinge", (-side * 0.014, -0.05, s * 0.246), (0.15, 0.017, 0.033), "274049", "paint", 0.004)
        b.disk("Pin", (side * 0.037, -0.063, s * 0.246), 0.009, 0.011, METAL, n=8)
        b.disk("Pintle", (-side * 0.09, -0.052, s * 0.246), 0.014, 0.068, METAL, rot=(0, 0, 0), n=10)
    for j in range(-4, 5):
        b.box(
            "Louvre",
            (0, -0.019, j * 0.058),
            (0.113, 0.022, 0.061),
            "509C87",
            "paint",
            0.004,
            rot=(0.47, 0, 0),
        )


def entrance(b):
    for s in (-1, 1):
        b.box("Jamb", (s * 0.353, -0.02, 0.704), (0.09, 0.168, 1.349), OAK)
    b.box("Lintel", (0, -0.024, 1.351), (0.845, 0.183, 0.122), OAK)
    if b.stage < 3:
        b.box("Leaf", (0, 0.038, 0.683), (0.60, 0.065, 1.185), RED, "paint")
        b.disk("Port trim", (0, -0.012, 0.919), 0.152, 0.065, MILK, "paint", 0.007, n=32)
        b.disk("Port", (0, -0.046, 0.919), 0.118, 0.021, PANE, "glass", n=32)
        b.disk("Handle", (0.206, -0.041, 0.584), 0.04, 0.085, METAL, bevel=0.01)
        b.box("Step", (0, -0.11, 0.047), (0.85, 0.317, 0.094), "CEAF92", "stone", 0.023)
    else:
        door(b)


def stack(b):
    b.box("Mortar", (0, 0, 2.735), (0.331, 0.331, 0.76), "9D8167", "stone")
    for j in range(7):
        with b.at((0, 0, 2.403 + 0.111 * j), (0, 0, j % 2 * PI / 2)):
            for s in (-1, 1):
                b.box("Brick", (0, s * 0.092, 0), (0.365, 0.179, 0.105), b.rng.choice(ASH), "stone", 0.012)
    b.box("Coping", (0, 0, 3.15), (0.438, 0.438, 0.087), "E3C69F", "stone", 0.016)
    profile = [
        (0.135, 0),
        (0.13, 0.047),
        (0.123, 0.11),
        (0.15, 0.119),
        (0.15, 0.157),
        (0.096, 0.157),
        (0.095, 0.033),
    ]
    b.part(
        "Chimney pot",
        (0, 0, 3.188),
        lathe(profile, 32 if b.close else 12, hollow=True),
        "BD5133",
        "slip",
        0.005,
    )
    b.disk("Throat", (0, 0, 3.225), 0.095, 0.012, "3C2A29", "stone", rot=(0, 0, 0))


def build_house(b):
    seed = b.rng.getrandbits(32)
    roof(b)
    b.rng = random.Random(seed)
    for x in (-1.451, 1.451):
        for y in (-0.95, 0.95):
            b.box("Post", (x, y, 0.837), (0.143, 0.144, 1.29), OAK, bevel=0.011)
    for i, (origin, locations) in enumerate(
        [((0, -1, 0), [-0.94, 0.94]), ((1.5, 0, 0), [-0.38]), ((0, 1, 0), [0]), ((-1.5, 0, 0), [])]
    ):
        with b.at(origin, (0, 0, i * PI / 2)):
            holes = [(x, 0.278, 0.45) for x in locations]
            if i == 0:
                holes.insert(1, (0, 0.34, 0))
            frame(b, 1 if i % 2 else 1.5, holes)
            if i % 2:
                gable(b)
            for x in locations:
                with b.at((x, 0, 0)):
                    window(b)
            if i == 0:
                entrance(b)
            if b.stage >= 3:
                dress(b, i)
    with b.at((-0.88, 0, 0)):
        stack(b)
        if b.stage >= 6 and b.close:
            kiln(b)
