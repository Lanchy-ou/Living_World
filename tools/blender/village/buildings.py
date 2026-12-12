"""Assemble the village kit's buildings and crossings from modules: the town kit's and this
kit's. `plan` turns a building's entry into module placements and doorways; `crossing` turns
a bridge's material and span into placements and the line a resident walks. The same entry
always gives the same result. No Blender imports here: the build writes the placements into
the catalogue.

A building's footprint is `w` x `d` tiles around its origin; its front is the long side at
-Y and its ridge runs along X, as in the town kit. A crossing runs along X over `span` tiles
of water, with a bank tile at each end; its origin is the middle of the water."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "town"))
from catalogue import CHIMNEY_SINK, STEPS, STOREY  # noqa: E402  (the town kit's measures)
from houses import roof  # noqa: E402  (the town kit's roof rule)

import village_catalogue as kit  # noqa: E402

#: The modules a kind of wall tile names, per wall material.
KINDS = {"": "", "door": "_door", "window": "_window", "shutters": "_shutters", "bay": "_bay",
         "upper": "_upper", "upper_window": "_upper_window", "cart": "_cart"}


def sides(w, d):
    """Each side: where it starts, the way it runs, its turn and its length (front, right
    gable, back, left gable)."""
    return [((-w / 2, -d / 2), (1, 0), 0, w), ((w / 2, -d / 2), (0, 1), 90, d),
            ((w / 2, d / 2), (-1, 0), 180, w), ((-w / 2, d / 2), (0, -1), 270, d)]


def hall(spec):
    """A market hall's placements and doorways: a post on every point of the footprint's
    edge, a plate along every edge tile, a flagstone floor and a roof on the plates."""
    w, d = spec["footprint"]
    out, doors = [], []
    for (sx, sy), (dx, dy), turn, length in sides(w, d):
        for i in range(length):
            out.append(("hall_post", sx + dx * i, sy + dy * i, 0.0, 0))
            out.append(("hall_plate", sx + dx * (i + 0.5), sy + dy * (i + 0.5), 0.0, turn))
            if turn == 0:
                doors.append((sx + dx * (i + 0.5), sy, 0.0, 0))
    for i in range(w):
        for j in range(d):
            out.append(("floor_flags", -w / 2 + i + 0.5, -d / 2 + j + 0.5, 0.0, 0))
    out += roof(w, d, spec["roof"], STOREY, spec.get("hip", False))
    out += spec.get("extras", [])
    return out, doors


def plan(spec):
    """Placements (node, x, y, z, turn in degrees) and the doorways (x, y, z, turn)."""
    if "stack" in spec:
        return [(node, 0.0, 0.0, z, 0) for node, z in spec["stack"]], spec["doors"]
    if spec.get("hall"):
        return hall(spec)
    yard = spec.get("yard", 0)
    w, d = spec["footprint"]
    w -= yard
    out, doors = [], []
    for storey, (material, kinds) in enumerate(zip(spec["walls"], spec["sides"])):
        z = storey * STOREY
        for side, ((sx, sy), (dx, dy), turn, length) in enumerate(sides(w, d)):
            assert len(kinds[side]) == length, (spec, side)
            out.append((f"wall_{material}_corner", sx, sy, z, turn))
            for i, kind in enumerate(kinds[side]):
                x, y = sx + dx * (i + 0.5), sy + dy * (i + 0.5)
                out.append((f"wall_{material}{KINDS[kind]}", x, y, z, turn))
                if kind in ("door", "cart"):
                    doors.append((x, y, STEPS if spec.get("steps") else 0.0, turn))
                    if spec.get("steps"):
                        out.append(("steps_stone", x, y, 0.0, turn))
    for i in range(w):
        for j in range(d):
            out.append(("floor_earth", -w / 2 + i + 0.5, -d / 2 + j + 0.5, 0.0, 0))
    top = len(spec["walls"]) * STOREY
    if not spec.get("hip"):
        for side, turn in ((1, 90), (-1, 270)):
            out.append((f"wall_{spec['walls'][-1]}_gable_s{d}", side * w / 2, 0.0, top, turn))
    for node, x, y, z, turn in roof(w, d, spec["roof"], top, spec.get("hip", False)):
        if spec.get("blue_tiles") and not node.startswith("roof_tile_ridge"):
            node = node.replace("roof_tile_", "roof_slate_")
        out.append((node, x, y, z, turn))
    for x in spec.get("chimneys", ()):
        out.append(("chimney_stone", x, 0.0, top + d / 2 - CHIMNEY_SINK, 0))
    out += spec.get("extras", [])
    # The walls stand at the footprint's -X end, the yard beside them.
    shift = -yard / 2
    return ([(node, x + shift, y, z, turn) for node, x, y, z, turn in out],
            [(x + shift, y, z, turn) for x, y, z, turn in doors])


def crossing(material, span):
    """A bridge's placements, its walking line [(x, z)] along the middle of its deck from one
    end to the other, and the clear width of its deck."""
    half = span / 2
    end, over, between = (("bridge_timber_end", "bridge_timber_deck", "bridge_timber_trestle") if material == "timber"
                          else ("bridge_stone_end", "bridge_stone_arch", "bridge_stone_pier"))
    out = [(end, -half - 0.5, 0.0, 0.0, 0), (end, half + 0.5, 0.0, 0.0, 180)]
    out += [(over, -half + i + 0.5, 0.0, 0.0, 0) for i in range(span)]
    out += [(between, -half + i, 0.0, 0.0, 0) for i in range(1, span)]
    if material == "timber":
        # Up a short plank ramp on each bank, then level over the water.
        (r0, r1), deck = kit.TIMBER_RAMP, kit.TIMBER_DECK
        line = [(-half - 1, 0.0), (-half - 0.5 + r0, 0.0), (-half - 0.5 + r1, deck), (half + 0.5 - r1, deck),
                (half + 0.5 - r0, 0.0), (half + 1, 0.0)]
        width = 2 * kit.TIMBER_RAIL_AT - kit.TIMBER_POST
    else:
        # The road rises across each bank tile and runs level over the arches.
        deck = kit.STONE_DECK
        line = [(-half - 1, kit.STONE_FOOT), (-half, deck), (half, deck), (half + 1, kit.STONE_FOOT)]
        width = 1 - 2 * kit.PARAPET[0]
    return out, line, width
