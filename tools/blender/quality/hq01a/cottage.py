"""A sawn frame with infill boards cut around the openings."""

import random

from bench import PI, lathe, solid
from roof import BONE, OAK, roof

PINE = ("CC884C", "D89A5E", "D89557", "D5915A", "DAA368")
ASH = ("CFAF8E", "BF9D82", "DFBF9A", "B99075", "CAB393")
WASH = "257672"
MILK = "FFE5AE"
PANE = "FFBC52"
SEAM = "422B25"
RED = "C34A30"
METAL = "D99542"


def frame(b, half, holes):
    b.box("Lining", (0, .119, .836), (2 * half - .1, .073, 1.321), SEAM)
    b.box("Sole", (0, .015, .229), (2 * half - .118, .11, .081), OAK)
    b.box("Plate", (0, .022, 1.425), (2 * half - .105, .139, .129), OAK)
    edges = [-half + .056] + [x + j * w for x, w, _ in holes for j in (-1, 1)] + [half - .056]
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        top = 1.385 if i % 2 == 0 else holes[i // 2][2]
        if top <= .26:
            continue
        count = max(1, round((right - left) / .132))
        pitch = (right - left) / count
        for j in range(count):
            x = left + (j + .5) * pitch
            b.box("Board", (x, .032 + b.rng.uniform(-.003, .003), (top + .26) / 2),
                  (pitch - .004, .073, top - .26), b.rng.choice(PINE), bevel=.006)
        if i % 2:
            b.box("Header", ((left + right) / 2, .032, 1.268), (right - left, .073, .208),
                  "B06A3B")
    b.box("Grout", (0, .091, .094), (2 * half - .032, .18, .188), "796554", "stone")
    n = round(half * 5)
    cuts = [-half] + [-half + 2 * half * j / n + b.rng.uniform(-.07, .07)
                      for j in range(1, n)] + [half]
    for a, d in zip(cuts, cuts[1:]):
        h = b.rng.uniform(.183, .199)
        b.box("Beach stone", ((a + d) / 2, .051, h / 2),
              (d - a - .008, b.rng.uniform(.158, .191), h),
              b.rng.choice(ASH), "stone", .021, segments=3)


def gable(b):
    b.part("Loft", (0, 0, 0), solid([(-1, 1.474), (1, 1.474), (0, 2.49)],
           .049, .14, 1), SEAM)
    for i in range(-6, 7):
        l, r = (i - .48) * .148, (i + .48) * .148
        b.part("Gable board", (0, 0, 0), solid([(l, 1.479), (r, 1.479),
               (r, 2.488 - abs(r)), (l, 2.488 - abs(l))], -.003, .062, 1),
               b.rng.choice(PINE), bevel=.005)
    for side in (-1, 1):
        b.bar("Brace", (.594 * side, -.04, 1.449), (.08 * side, -.04, 1.951),
              .094, .068, OAK)
    b.disk("Oculus", (0, -.068, 1.828), .218, .14, OAK, "pine", .012, n=32)
    b.disk("Inner rim", (0, -.14, 1.828), .181, .025, MILK, "paint", .005, n=32)
    b.disk("Round light", (0, -.155, 1.828), .145, .021, PANE, "glass", n=32)
    for a in (0, PI / 2):
        b.box("Cross", (0, -.17, 1.828), (.315, .025, .025), MILK, "paint", .004,
              rot=(0, a, 0))


def window(b):
    b.box("Rebate", (0, .043, .794), (.577, .075, .74), OAK)
    b.box("Pane", (0, -.002, .79), (.497, .022, .60), PANE, "glass")
    for side in (-1, 1):
        x = side * .268
        b.box("Casing", (x, -.03, .793), (.058, .122, .692), MILK, "paint")
        b.box("Rail", (0, -.03, .79 + side * .316), (.495, .117, .057), MILK, "paint")
        b.box("Shutter", (side * .389, -.034, .8), (.163, .064, .681), WASH, "paint")
        for z in (.554, 1.046):
            b.box("Batten", (side * .389, -.079, z), (.166, .033, .053), "58A897", "paint")
    b.box("Mullion", (0, -.045, .79), (.029, .056, .602), MILK, "paint", .004)
    b.box("Transom", (0, -.046, .812), (.489, .06, .031), MILK, "paint", .004)
    b.box("Drip", (0, -.053, 1.161), (.667, .163, .065), OAK)
    b.box("Sill", (0, -.071, .426), (.703, .222, .077), "8B462A", bevel=.012)


def entrance(b):
    for s in (-1, 1):
        b.box("Jamb", (s * .353, -.02, .704), (.09, .168, 1.349), OAK)
    b.box("Lintel", (0, -.024, 1.351), (.845, .183, .122), OAK)
    b.box("Leaf", (0, .038, .683), (.60, .065, 1.185), RED, "paint")
    b.disk("Port trim", (0, -.012, .919), .152, .065, MILK, "paint", .007, n=32)
    b.disk("Port", (0, -.046, .919), .118, .021, PANE, "glass", n=32)
    b.disk("Handle", (.206, -.041, .584), .04, .085, METAL, bevel=.01)
    b.box("Step", (0, -.11, .047), (.85, .317, .094), "CEAF92", "stone", .023)


def stack(b):
    b.box("Mortar", (0, 0, 2.735), (.331, .331, .76), "9D8167", "stone")
    for j in range(7):
        with b.at((0, 0, 2.403 + .111 * j), (0, 0, j % 2 * PI / 2)):
            for s in (-1, 1):
                b.box("Brick", (0, s * .092, 0), (.365, .179, .105), b.rng.choice(ASH),
                      "stone", .012)
    b.box("Coping", (0, 0, 3.15), (.438, .438, .087), "E3C69F", "stone", .016)
    profile = [(.135, 0), (.13, .047), (.123, .11), (.15, .119), (.15, .157),
               (.096, .157), (.095, .033)]
    b.part("Chimney pot", (0, 0, 3.188), lathe(profile, 32 if b.close else 12),
           "BD5133", "slip", .005)
    b.disk("Throat", (0, 0, 3.225), .095, .012, "3C2A29", "stone", rot=(0, 0, 0))


def build_house(b):
    seed = b.rng.getrandbits(32)
    roof(b)
    b.rng = random.Random(seed)
    for x in (-1.451, 1.451):
        for y in (-.95, .95):
            b.box("Post", (x, y, .837), (.143, .144, 1.29), OAK, bevel=.011)
    for i, (origin, locations) in enumerate([((0, -1, 0), [-.94, .94]), ((1.5, 0, 0), [-.38]),
                                             ((0, 1, 0), [0]), ((-1.5, 0, 0), [])]):
        with b.at(origin, (0, 0, i * PI / 2)):
            holes = [(x, .278, .45) for x in locations]
            if i == 0:
                holes.insert(1, (0, .34, 0))
            frame(b, 1 if i % 2 else 1.5, holes)
            if i % 2:
                gable(b)
            for x in locations:
                with b.at((x, 0, 0)):
                    window(b)
            if i == 0:
                entrance(b)
    with b.at((-.88, 0, 0)):
        stack(b)

