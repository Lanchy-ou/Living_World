"""A lapped roof, built from the eave up. Coordinates on each deck are in-plane."""

import itertools
from math import cos, sin

from bench import PI, solid

RUST = "CA5939"
OAK = "663722"
BONE = "F6D59B"
SLATES = ("386D7D", "3F7C84", "366F7D", "437E89", "397580", "457D86", "376C7C")
HALF = 1.6
RUN = 1.635
ROWS = 8
REVEAL = .20


def tile(width, length, cut, nick):
    """Hand clip the two shoulders, bow the toe, then lift it one thickness."""
    w = width / 2
    outline = [(-w, 0), (w, 0), (w, length), (-w, length)]
    if cut:
        k = min(.037, width * .21)
        outline = [(-w, k), (-w + k * .74, .005 + nick), (0, -.005),
                   (w - k * .85, .004), (w, k * .86), (w, length), (-w, length)]
    verts, faces = solid(outline, 0, .031)
    for v in verts:
        v[2] += .068 - .163 * v[1]
    return verts, faces


def course(b, row):
    n = 15
    y = -RUN + row * REVEAL
    width = 2 * HALF / n
    cuts = [-HALF] + [-HALF + (j - (row % 2) / 2) * width
                      for j in range(1, n + row % 2)] + [HALF]
    length = .273 if row < ROWS - 1 else .214
    rng = b.rng
    if not b.close:
        # Each strip keeps a physical nosing. The broad face is split at the bonds.
        strip = []
        faces = []
        for x in cuts:
            strip.extend([(x, 0, .061), (x, 0, .101), (x, length, .101 - .18 * length)])
        for i in range(len(cuts) - 1):
            k = 3 * i
            faces.extend([(k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)])
        b.part("Course", (0, y, 0), (strip, faces), "397483", "slip",
               gain=rng.uniform(.93, 1.10))
        return
    for left, right in itertools.pairwise(cuts):
        x = (left + right) / 2
        pigment = rng.choice(SLATES)
        offset = rng.uniform(-.006, .006)
        gain = rng.uniform(.94, 1.06)
        rot = (rng.uniform(-.006, .006), rng.uniform(-.016, .016), rng.uniform(-.017, .017))
        shape = tile(round(right - left - .005, 6), length, b.stage >= 2,
                     rng.choice([-.003, .001, .005]))
        b.part("Pantile", (x, y + offset, rng.uniform(-.001, .001)), shape,
               pigment, "slip", .006, rot, gain)


def deck(b):
    with b.at((0, 0, 2.50), (PI / 4, 0, 0)):
        b.box("Deck", (0, -.803, -.006), (3.162, 1.631, .061), "243F47", "pine")
        b.box("Tilt fillet", (0, -1.59, .038), (3.167, .054, .05), "76462C")
        b.box("Fascia", (0, -1.579, -.04), (3.19, .069, .112), OAK)
        for row in range(ROWS):
            course(b, row)
        for side in (-1, 1):
            b.box("Verge", (side * 1.562, -.799, -.025), (.102, 1.68, .156), OAK, bevel=.013)
            b.box("Barge bead", (side * 1.608, -.792, -.026), (.037, 1.694, .058),
                  BONE, "paint")
        if b.close:
            for i in range(-5, 6):
                b.box("Rafter foot", (.277 * i, -1.401, -.084), (.077, .356, .089), "93522C")
                b.box("Rafter end", (.277 * i, -1.582, -.092), (.069, .018, .063), "D79D62")


def ridge(b):
    # Barrel caps terminate against the cheeks of the stack.
    for start, end, pieces in [(-1.626, -1.054, 2), (-.71, 1.626, 8)]:
        pitch = (end - start) / pieces
        for j in range(pieces):
            with b.at((start + pitch * j, 0, 2.564)):
                saddle(b, -.008, pitch - .009, .144, RUST)
                if b.close and b.stage >= 2:
                    saddle(b, -.016, .029, .156, "DB6844")
    for side in (-1, 1):
        b.disk("End seal", (1.623 * side, 0, 2.571), .127, .039, RUST,
               "slip", .007, (0, PI / 2, 0))
        if b.close and b.stage >= 2:
            b.disk("Rosette", (1.645 * side, 0, 2.571), .081, .016, "F69857",
                   "slip", .004, (0, PI / 2, 0))
            for i in range(6):
                t = PI * i / 3
                b.disk("Press", (1.654 * side, .051 * sin(t), 2.571 + .051 * cos(t)),
                       .013, .004, "B8492A", "slip", .001, (0, PI / 2, 0), 8)


def saddle(b, start, end, radius, colour):
    n = 14 if b.close else 6
    arc = [-.31 + (PI + .62) * i / n for i in range(n + 1)]
    profile = [(radius * cos(t), radius * sin(t)) for t in arc]
    profile += [(.096 * cos(t), .096 * sin(t)) for t in reversed(arc)]
    b.part("Barrel", (0, 0, 0), solid(profile, start, end, 0),
           colour, "slip", .006, gain=b.rng.uniform(.93, 1.06))


def roof(b):
    for a in (0, PI):
        with b.at((0, 0, 0), (0, 0, a)):
            deck(b)
    ridge(b)
    if b.stage >= 2:
        # Fold a copper apron over the uppermost course, up each cheek of the stack.
        with b.at((-.88, 0, 2.50)):
            for s in (-1, 1):
                b.box("Upstand", (0, .187 * s, .005), (.403, .021, .161),
                      "4E6460", "paint", .003)
                b.box("Skirt", (0, .224 * s, -.077), (.469, .153, .022),
                      "536B6A", "paint", .004, rot=(-s * PI / 4, 0, 0))
                b.box("Fold", (0, .279 * s, -.127), (.468, .029, .028),
                      "768B79", "paint", .005)
                b.box("Cheek", (.186 * s, 0, .026), (.025, .374, .119),
                      "4E6460", "paint", .004)
                b.box("Counterflashing", (0, .19 * s, .082), (.412, .046, .035),
                      "CD8750", "brass", .006)

