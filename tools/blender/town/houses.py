"""Assemble houses from the kit's modules and nothing else. `plan` turns a catalogue entry
(footprint, wall material per storey, roof material, seed and a few choices) into module
placements: the same entry always gives the same house. No Blender imports here: the build
writes the placements into the catalogue.

A house's footprint is `w` x `d` tiles around its origin; its front is the long side at
-Y and its ridge runs along X, so the roof spans `d` tiles."""

import random

from catalogue import CHIMNEY_SINK, ROOF, STEPS, STOREY


def roof(w, d, material, top, hip=False):
    """Placements (node, x, y, z, turn in degrees) of the roof over a `w` x `d` footprint
    whose wall plate is at `top`. A gabled roof suits every footprint, and so does a hipped
    one: its ridge has no tile over a square (a pyramid), a single ridge closed at both ends
    over one tile, and a ridge end at each end over two or more."""
    dims, span, out = ROOF[material], d, []
    z, ridge = top - dims["eave"], top + d / 2 + dims["thick"] + dims["ridge"]
    if hip:
        length = w - d
        for x, y, turn in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 90), (w / 2, d / 2, 180), (-w / 2, d / 2, 270)):
            out.append((f"roof_{material}_corner_s{span}", x, y, z, turn))
    else:
        length = w
    for i in range(length):
        x = -length / 2 + i + 0.5
        first, last = i == 0, i == length - 1
        if hip or not (first or last):
            front = back = f"slope_s{span}"
        else:
            # A slope turned to the back has its +X end at the building's left.
            front, back = (f"gable_s{span}_l", f"gable_s{span}_r") if first else (f"gable_s{span}_r", f"gable_s{span}_l")
        out.append((f"roof_{material}_{front}", x, -d / 2, z, 0))
        out.append((f"roof_{material}_{back}", x, d / 2, z, 180))
        if first and last:
            out.append((f"roof_{material}_ridge_single", x, 0.0, ridge, 0))
        elif first or last:
            out.append((f"roof_{material}_ridge_end", x, 0.0, ridge, 180 if first else 0))
        else:
            out.append((f"roof_{material}_ridge", x, 0.0, ridge, 0))
    return out


def plan(spec):
    """Placements (node, x, y, z, turn in degrees) and the doorways (x, y, z, turn)."""
    w, d = spec["footprint"]
    rng, extra = random.Random(spec["seed"]), random.Random(7919 * spec["seed"] + 1)
    out, doors = [], []
    # Each side: where it starts, the way it runs, its turn, its length and how often a
    # wall tile has a window (front, right gable, back, left gable).
    sides = [((-w / 2, -d / 2), (1, 0), 0, w, 0.85), ((w / 2, -d / 2), (0, 1), 90, d, 0.5),
             ((w / 2, d / 2), (-1, 0), 180, w, 0.45), ((-w / 2, d / 2), (0, -1), 270, d, 0.5)]
    door = rng.randrange(1, w - 1) if w > 2 else rng.randrange(w)
    door_side = 0
    if spec.get("side_door"):
        door_side, door = 1, 0
    # A lean-to covers two tiles of a gable side, nearest the back.
    lean = {1: 1, -1: 3}.get(spec.get("lean_to"))
    lean_tiles = range(d - 2, d) if lean == 1 else range(0, 2)
    for storey, material in enumerate(spec["walls"]):
        z = storey * STOREY
        for side, ((sx, sy), (dx, dy), turn, length, windows) in enumerate(sides):
            out.append((f"wall_{material}_corner", sx, sy, z, turn))
            for i in range(length):
                x, y = sx + dx * (i + 0.5), sy + dy * (i + 0.5)
                window = rng.random() < windows
                node = f"wall_{material}" + ("_window" if window else "")
                if storey:
                    node = f"wall_{material}_upper" + ("_window" if window else "")
                elif side == door_side and i == door:
                    node = f"wall_{material}_door"
                    doors.append((x, y, STEPS if spec.get("steps") else 0.0, turn))
                    if spec.get("steps"):
                        out.append(("steps_stone", x, y, 0.0, turn))
                elif side == 0 and spec.get("front"):
                    node = spec["front"]
                elif side == lean and i in lean_tiles:
                    node = f"wall_{material}"
                elif window and extra.random() < spec.get("shutters", 0.0):
                    node = f"wall_{material}_shutters"
                out.append((node, x, y, z, turn))
            if storey == 0 and side == lean:
                at = lean_tiles[0] + 1
                out.append(("lean_to", sx + dx * at, sy + dy * at, 0.0, turn))
    for i in range(w):
        for j in range(d):
            out.append(("floor_earth", -w / 2 + i + 0.5, -d / 2 + j + 0.5, 0.0, 0))
    top = len(spec["walls"]) * STOREY
    if not spec.get("hip"):
        for side, turn in ((1, 90), (-1, 270)):
            out.append((f"wall_{spec['walls'][-1]}_gable_s{d}", side * w / 2, 0.0, top, turn))
    out += roof(w, d, spec["roof"], top, spec.get("hip", False))
    if spec.get("chimney"):
        out.append(("chimney_stone", spec["chimney"] * (w / 2 - 0.55), 0.0, top + d / 2 - CHIMNEY_SINK, 0))
    return out, doors
