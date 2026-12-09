"""Assemble houses from the kit's modules and nothing else. `plan` turns a catalogue entry
(footprint, wall material per storey, roof material, seed) into module placements: the same
entry always gives the same house.

A house's footprint is `w` x `d` tiles around its origin; its front is the long side at
-Y and its ridge runs along X, so the roof spans `d` tiles."""

import random

from roofs import MOUNT, THATCH
from shapes import STOREY


def plan(spec):
    """Placements (node, x, y, z, turn in degrees) and the doorways (x, y, turn)."""
    w, d = spec["footprint"]
    rng = random.Random(spec["seed"])
    out, doors = [], []
    # Each side: where it starts, the way it runs, its turn, its length and how often a
    # wall tile has a window (front, right gable, back, left gable).
    sides = [((-w / 2, -d / 2), (1, 0), 0, w, 0.85), ((w / 2, -d / 2), (0, 1), 90, d, 0.5),
             ((w / 2, d / 2), (-1, 0), 180, w, 0.45), ((-w / 2, d / 2), (0, -1), 270, d, 0.5)]
    door = rng.randrange(1, w - 1) if w > 2 else rng.randrange(w)
    for storey, material in enumerate(spec["walls"]):
        z = storey * STOREY
        for side, ((sx, sy), (dx, dy), turn, length, windows) in enumerate(sides):
            out.append((f"wall_{material}_corner", sx, sy, z, turn))
            for i in range(length):
                x, y = sx + dx * (i + 0.5), sy + dy * (i + 0.5)
                kind = "_window" if rng.random() < windows else ""
                if storey == 0 and side == 0 and i == door:
                    kind = "_door"
                    doors.append((x, y, turn))
                out.append((f"wall_{material}{kind}", x, y, z, turn))
    for i in range(w):
        for j in range(d):
            out.append(("floor_earth", -w / 2 + i + 0.5, -d / 2 + j + 0.5, 0.0, 0))
    top, roof, span = len(spec["walls"]) * STOREY, spec["roof"], d
    for side, turn in ((1, 90), (-1, 270)):
        out.append((f"wall_{spec['walls'][-1]}_gable_s{span}", side * w / 2, 0.0, top, turn))
    for i in range(w):
        x = -w / 2 + i + 0.5
        # A slope turned to the back has its +X end at the building's left.
        front = "gable_s%d_l" % span if i == 0 else "gable_s%d_r" % span if i == w - 1 else "slope_s%d" % span
        back = "gable_s%d_r" % span if i == 0 else "gable_s%d_l" % span if i == w - 1 else "slope_s%d" % span
        out.append((f"roof_{roof}_{front}", x, -d / 2, top + MOUNT["slope"], 0))
        out.append((f"roof_{roof}_{back}", x, d / 2, top + MOUNT["slope"], 180))
        ridge = top + span / 2 + THATCH + MOUNT["ridge"]
        if i in (0, w - 1):
            out.append((f"roof_{roof}_ridge_end", x, 0.0, ridge, 180 if i == 0 else 0))
        else:
            out.append((f"roof_{roof}_ridge", x, 0.0, ridge, 0))
    return out, doors
