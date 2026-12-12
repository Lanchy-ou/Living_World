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
REVEAL = 0.20


def tile(width, length, cut, nick):
    """Hand clip the two shoulders, bow the toe, then lift it one thickness."""
    w = width / 2
    outline = [(-w, 0), (w, 0), (w, length), (-w, length)]
    if cut:
        k = min(0.037, width * 0.21)
        outline = [
            (-w, k),
            (-w + k * 0.74, 0.005 + nick),
            (0, -0.005),
            (w - k * 0.85, 0.004),
            (w, k * 0.86),
            (w, length),
            (-w, length),
        ]
    verts, faces = solid(outline, 0, 0.031)
    for v in verts:
        v[2] += 0.068 - 0.163 * v[1]
    return verts, faces


def course(b, row):
    n = 15
    y = -RUN + row * REVEAL
    width = 2 * HALF / n
    cuts = [-HALF] + [-HALF + (j - (row % 2) / 2) * width for j in range(1, n + row % 2)] + [HALF]
    length = 0.273 if row < ROWS - 1 else 0.214
    rng = b.rng
    if not b.close and b.stage < 6:
        # Each strip keeps a physical nosing. The broad face is split at the bonds.
        strip = []
        faces = []
        for x in cuts:
            strip.extend([(x, 0, 0.061), (x, 0, 0.101), (x, length, 0.101 - 0.18 * length)])
        for i in range(len(cuts) - 1):
            k = 3 * i
            faces.extend([(k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)])
        b.part("Course", (0, y, 0), (strip, faces), "397483", "slip", gain=rng.uniform(0.93, 1.10))
        return
    for left, right in itertools.pairwise(cuts):
        x = (left + right) / 2
        pigment = rng.choice(SLATES)
        offset = rng.uniform(-0.006, 0.006)
        gain = rng.uniform(0.94, 1.06)
        rot = (rng.uniform(-0.006, 0.006), rng.uniform(-0.016, 0.016), rng.uniform(-0.017, 0.017))
        # A five-thousandth seam is only 0.4 device pixels at Mid. Let the dark deck read.
        joint = 0.005 if b.close else 0.012
        shape = tile(round(right - left - joint, 6), length, b.stage >= 2, rng.choice([-0.003, 0.001, 0.005]))
        if not b.close:
            # Keep just the cut face and four exposed edges of the nose.
            # The deck and bargeboards close the sides. The next row hides the head.
            verts, faces = shape
            shape = verts, [faces[i] for i in (1, 2, 3, 4, 5)]
        b.part("Slate", (x, y + offset, rng.uniform(-0.001, 0.001)), shape, pigment, "slip", 0.006, rot, gain)


def deck(b):
    with b.at((0, 0, 2.50), (PI / 4, 0, 0)):
        b.box("Deck", (0, -0.803, -0.006), (3.162, 1.631, 0.061), "243F47", "pine")
        b.box("Tilt fillet", (0, -1.59, 0.038), (3.167, 0.054, 0.05), "76462C")
        b.box("Fascia", (0, -1.579, -0.04), (3.19, 0.069, 0.112), OAK)
        for row in range(ROWS):
            course(b, row)
        for side in (-1, 1):
            b.box("Verge", (side * 1.562, -0.799, -0.025), (0.102, 1.68, 0.156), OAK, bevel=0.013)
            b.box("Barge bead", (side * 1.608, -0.792, -0.026), (0.037, 1.694, 0.058), BONE, "paint")
        if b.close:
            for i in range(-5, 6):
                b.box("Rafter foot", (0.277 * i, -1.401, -0.084), (0.077, 0.356, 0.089), "93522C")
                b.box("Rafter end", (0.277 * i, -1.582, -0.092), (0.069, 0.018, 0.063), "D79D62")


def ridge(b):
    # Barrel caps terminate against the cheeks of the stack.
    for start, end, pieces in [(-1.626, -1.054, 2), (-0.71, 1.626, 8)]:
        pitch = (end - start) / pieces
        for j in range(pieces):
            with b.at((start + pitch * j, 0, 2.564)):
                saddle(b, -0.008, pitch - 0.009, 0.144, RUST)
                if b.close and b.stage >= 2:
                    saddle(b, -0.016, 0.029, 0.156, "DB6844")
    for side in (-1, 1):
        b.disk("End seal", (1.623 * side, 0, 2.571), 0.127, 0.039, RUST, "slip", 0.007, (0, PI / 2, 0))
        if b.close and b.stage >= 2:
            b.disk("Rosette", (1.645 * side, 0, 2.571), 0.081, 0.016, "F69857", "slip", 0.004, (0, PI / 2, 0))
            for i in range(6):
                t = PI * i / 3
                b.disk(
                    "Press",
                    (1.654 * side, 0.051 * sin(t), 2.571 + 0.051 * cos(t)),
                    0.013,
                    0.004,
                    "B8492A",
                    "slip",
                    0.001,
                    (0, PI / 2, 0),
                    8,
                )


def saddle(b, start, end, radius, colour):
    n = 14 if b.close else 6
    arc = [-0.31 + (PI + 0.62) * i / n for i in range(n + 1)]
    profile = [(radius * cos(t), radius * sin(t)) for t in arc]
    profile += [(0.096 * cos(t), 0.096 * sin(t)) for t in reversed(arc)]
    b.part(
        "Barrel",
        (0, 0, 0),
        solid(profile, start, end, 0),
        colour,
        "slip",
        0.006,
        gain=b.rng.uniform(0.93, 1.06),
    )


def roof(b):
    for a in (0, PI):
        with b.at((0, 0, 0), (0, 0, a)):
            deck(b)
    ridge(b)
    if b.stage >= 2:
        # Fold a copper apron over the uppermost course, up each cheek of the stack.
        with b.at((-0.88, 0, 2.50)):
            for s in (-1, 1):
                b.box("Upstand", (0, 0.187 * s, 0.005), (0.403, 0.021, 0.161), "4E6460", "paint", 0.003)
                b.box(
                    "Skirt",
                    (0, 0.224 * s, -0.077),
                    (0.469, 0.153, 0.022),
                    "536B6A",
                    "paint",
                    0.004,
                    rot=(-s * PI / 4, 0, 0),
                )
                b.box("Fold", (0, 0.279 * s, -0.127), (0.468, 0.029, 0.028), "768B79", "paint", 0.005)
                b.box("Cheek", (0.186 * s, 0, 0.026), (0.025, 0.374, 0.119), "4E6460", "paint", 0.004)
                b.box(
                    "Counterflashing", (0, 0.19 * s, 0.082), (0.412, 0.046, 0.035), "CD8750", "brass", 0.006
                )
