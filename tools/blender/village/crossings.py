"""Crossings of the village kit: a timber footbridge and a stone bridge, each built from
modules that repeat along a river, and a ford of stepping stones.

A crossing runs along X. Its modules stand on one tile each: an end on a bank tile, with
the water towards +X (turned half round at the far bank), and a deck or an arch over each
water tile. A trestle or a pier stands on the line between two water tiles. The faces of a
bridge look along -Y (the front, towards the camera) and +Y. Heights are from the grass (0):
the landform kit's river water lies at `WATER` and its bank at `BANK`."""

import math

from mathutils import Vector

import village_catalogue as kit
from shapes import Sculpture, beam, block, boards, box, grid, merge, mix, placed, quad, shade, smooth, wrap
from street import GREY, timber
from walls import DRESSED, MORTAR, OAK, STONE, oak, stone_face

WATER, BANK = kit.WATER, kit.BANK
DECK, RAIL, RAIL_AT, POST = kit.TIMBER_DECK, kit.TIMBER_RAIL, kit.TIMBER_RAIL_AT, kit.TIMBER_POST
PLANK_T = 0.035
#: A stringer's top lies under the planks; its depth.
STRINGER = (0.28, 0.1)
ROAD, FOOT = kit.STONE_DECK, kit.STONE_FOOT
PT, PH = kit.PARAPET
TOP = ROAD + PH
BASE = kit.STONE_BASE
COURSE = (TOP - BASE) / kit.STONE_COURSES
#: The arch: half its span at the springing (the springing is at the water) and its rise.
#: Between two arches a pier 0.22 wide stands on the line between their tiles.
ARCH = (0.39, 0.36)
RING = 0.09
_R = (ARCH[0] ** 2 + ARCH[1] ** 2) / (2 * ARCH[1])
_ZC = WATER + ARCH[1] - _R
#: Gravel of a bridge's road.
GRAVEL = ("A39279", "8C7C64")
FOAM = "C9E4E0"


def intrados(x):
    """The underside of the arch at x, for |x| up to the springing."""
    return _ZC + math.sqrt(max(0.0, _R * _R - x * x))


def prune(b):
    """Drop the faces a clamp has squeezed flat."""
    def area(face):
        p = [b.points[i] for i in face]
        return sum(((p[k] - p[0]).cross(p[k + 1] - p[0])).length for k in range(1, len(p) - 1)) / 2

    b.faces = [face for face in b.faces if area(face) > 1e-7]


def coursed(x0, x1, courses, course, clamp=None):
    """A coursed stone face from x0 to x1, its face on y = 0 looking along -Y and its foot at
    z = 0. `clamp(x, z)` moves a point where an opening or a sloping top cuts the face."""
    b = Sculpture()
    stone_face(b, x0, x1, 0, courses, course=course)
    if clamp:
        for p in b.points:
            p.z = clamp(p.x, p.z)
        prune(b)
    return b


def _gravel(p, u=None, v=None):
    return mix(GRAVEL[0], GRAVEL[1], 0.5 + 0.5 * wrap(p, 6, 4.0))


# --- Timber footbridge -------------------------------------------------------------------

def _planks(b, x0, x1, count, seed):
    def plank(board, p, v):
        return shade(mix(GREY[0], GREY[1], 0.5 + 0.5 * math.sin(2.3 * board + seed)), 0.92 + 0.12 * v)

    boards(b, (x0, -0.43, DECK - PLANK_T), (1, 0, 0), (0, 1, 0), x1 - x0, 0.86, count, plank, thick=PLANK_T, groove=0.008)


def _stringers(b, x0, x1, wood):
    for y in (-STRINGER[0], STRINGER[0]):
        beam(b, [(x0, y, DECK - PLANK_T - STRINGER[1] / 2), (x1, y, DECK - PLANK_T - STRINGER[1] / 2)], 0.08, STRINGER[1], wood)


def _rails(b, path_top, path_mid, wood):
    for side in (-1, 1):
        beam(b, [(x, side * RAIL_AT, z) for x, z in path_top], 0.06, 0.05, wood)
        beam(b, [(x, side * RAIL_AT, z) for x, z in path_mid], 0.04, 0.04, wood)


def _post(b, x, z0, z1, wood, width=POST):
    for side in (-1, 1):
        beam(b, [(x, side * RAIL_AT, z0), (x, side * RAIL_AT, z1)], width, width, wood)


def timber_deck():
    """One tile of footbridge over water: planks across two stringers, and a handrail on a
    post at each side. The stringers and rails run on into the next tile."""
    b = Sculpture()
    wood, rail = timber(GREY, 2.0), timber(GREY, 6.0)
    _stringers(b, -0.5, 0.5, timber(GREY, 1.0))
    _planks(b, -0.5, 0.5, 6, 0.4)
    _post(b, 0.0, DECK - 0.11, DECK + RAIL + 0.03, wood)
    _rails(b, [(-0.5, DECK + RAIL), (0.5, DECK + RAIL)], [(-0.5, DECK + 0.32), (0.5, DECK + 0.32)], rail)
    return b


def _far_rail(b, x0, x1, z0, z1, tint):
    """A handrail from the map stop: a band on each side, seen from either way."""
    for y in (-RAIL_AT, RAIL_AT):
        quad(b, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], lambda p, u, v: tint)
        quad(b, [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], lambda p, u, v: tint)


def far_timber_deck():
    b = Sculpture()
    tint = mix(GREY[0], GREY[1], 0.5)
    box(b, (-0.5, -0.43, DECK - 0.12), (1, 0, 0), (0, 0.86, 0), (0, 0, 0.12), lambda p: tint, skip="zxXY")
    _far_rail(b, -0.5, 0.5, DECK + RAIL - 0.06, DECK + RAIL, shade(tint, 0.9))
    return b


def timber_trestle():
    """A trestle on the line between two water tiles: two piles driven into the river bed, a
    cap beam under the stringers and a brace across."""
    b = Sculpture()
    cap = DECK - PLANK_T - STRINGER[1] - 0.04
    for y in (-STRINGER[0], STRINGER[0]):
        b.coil([((0, y, WATER - 0.12), 0.045), ((0, y, cap), 0.045)], mix(OAK[0], OAK[1], 0.6), segments=8)
    beam(b, [(0, -0.4, cap), (0, 0.4, cap)], 0.09, 0.08, oak(3.0), caps=True)
    beam(b, [(0.0, -STRINGER[0], WATER - 0.03), (0.0, STRINGER[0], cap - 0.05)], 0.035, 0.05, oak(5.0))
    return b


def far_timber_trestle():
    b = Sculpture()
    tint = mix(OAK[0], OAK[1], 0.5)
    for y in (-STRINGER[0], STRINGER[0]):
        quad(b, [(-0.045, y, WATER), (0.045, y, WATER), (0.045, y, DECK - 0.12), (-0.045, y, DECK - 0.12)], lambda p, u, v: tint)
    return b


def timber_end():
    """The end of a footbridge on a bank tile: a plank ramp up from the grass, a sill on
    stone footings at the water's edge carrying the stringers, and tall newel posts where the
    handrails start. The water lies towards +X."""
    b = Sculpture()
    wood, rail, dark = timber(GREY, 3.0), timber(GREY, 7.0), oak(2.0)
    r0, r1 = kit.TIMBER_RAMP
    # Stone footings and the sill at the water's edge, and a ground sill under the deck's start.
    for y in (-0.3, 0.3):
        block(b, 0.3, 0.5, y - 0.12, y + 0.12, BANK - 0.06, 0.03,
              lambda p, n: mix(STONE[1][0], STONE[1][1], 0.5 + 0.4 * wrap(p, 9, 2.0)), r=0.03, steps=2)
    sill = DECK - PLANK_T - STRINGER[1]
    beam(b, [(0.42, -0.42, sill - 0.04), (0.42, 0.42, sill - 0.04)], 0.1, 0.08, dark, caps=True)
    beam(b, [(r1 + 0.04, -0.42, sill / 2), (r1 + 0.04, 0.42, sill / 2)], 0.1, sill, dark, caps=True)
    _stringers(b, r1, 0.5, timber(GREY, 1.0))
    _planks(b, r1, 0.5, 3, 1.3)
    # The ramp: planks laid up the slope, with cleats across for the feet.
    rise = Vector((r1 - r0, 0, DECK - 0.01))
    up = rise.normalized()

    def plank(board, p, v):
        return shade(mix(GREY[0], GREY[1], 0.5 + 0.5 * math.sin(1.7 * board + 2.2)), 0.9 + 0.1 * v)

    front = Vector((0, -1, 0)).cross(up)
    boards(b, Vector((r0, 0.38, 0.01)) - front * PLANK_T, (0, -1, 0), up, 0.76, rise.length, 4, plank, thick=PLANK_T)
    for t in (0.25, 0.55, 0.85):
        at = Vector((r0, 0, 0.01)) + rise * t + front * 0.012
        beam(b, [(at.x, -0.36, at.z), (at.x, 0.36, at.z)], 0.035, 0.025, dark, caps=True)
    for y in (-0.39, 0.39):
        beam(b, [(r0 - 0.03, y, 0.0), (r1 + 0.05, y, DECK - 0.07)], 0.05, 0.1, wood, caps=True)
    # Newel posts with a knob, a post over the sill, and the handrails.
    for side in (-1, 1):
        beam(b, [(r0 + 0.05, side * RAIL_AT, -0.02), (r0 + 0.05, side * RAIL_AT, DECK + RAIL + 0.08)], 0.08, 0.08, dark)
        b.pellet((r0 + 0.05, side * RAIL_AT, DECK + RAIL + 0.1), (0.05, 0.05, 0.04), mix(OAK[0], OAK[1], 0.7), segments=8, bands=4,
                 core=0)
    _post(b, 0.38, DECK - 0.11, DECK + RAIL + 0.03, wood)
    _rails(b, [(r0 + 0.05, DECK + RAIL), (0.5, DECK + RAIL)],
           [(r0 + 0.05, 0.36), (r1 + 0.05, DECK + 0.32), (0.5, DECK + 0.32)], rail)
    return b


def far_timber_end():
    b = Sculpture()
    tint = mix(GREY[0], GREY[1], 0.5)
    r0, r1 = kit.TIMBER_RAMP
    box(b, (r1, -0.43, DECK - 0.12), (0.5 - r1, 0, 0), (0, 0.86, 0), (0, 0, 0.12), lambda p: tint, skip="zxXY")
    quad(b, [(r0, -0.4, 0.01), (r1, -0.4, DECK), (r1, 0.4, DECK), (r0, 0.4, 0.01)], lambda p, u, v: shade(tint, 0.95))
    _far_rail(b, r0, 0.5, DECK + RAIL - 0.06, DECK + RAIL, shade(tint, 0.9))
    _far_rail(b, r0, r0 + 0.08, 0.0, DECK + RAIL + 0.1, mix(OAK[0], OAK[1], 0.5))
    return b


# --- Stone bridge ------------------------------------------------------------------------

def _faces(b, clamp):
    """The bridge's two outer faces, coursed from below the water to the parapet's top.
    `clamp(x, z)` cuts the front face; the back face, turned half round, is cut alike."""
    for side in (-1, 1):
        face = coursed(-0.5, 0.5, kit.STONE_COURSES, COURSE, lambda x, z, s=side: clamp(-s * x, z + BASE) - BASE)
        merge(b, face, placed(0, side * 0.5, BASE, turn=0 if side < 0 else 180))


def _parapets(b, road):
    """The inner faces of the two parapets, two courses following the road `road(x)`, and
    their coping."""
    for side in (-1, 1):
        # The front parapet's inner face looks along +Y: it is turned half round.
        inner = coursed(-0.5, 0.5, 2, PH / 2)
        for p in inner.points:
            p.z += road(-side * p.x)
        merge(b, inner, placed(0, -side * (0.5 - PT), 0, turn=180 if side > 0 else 0))
    cuts = (-0.5, -0.16, 0.18, 0.5)
    for side in (-1, 1):
        y = side * (0.5 - PT / 2)
        for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            tint = mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * math.sin(2.9 * i + side))
            beam(b, [(x0 + 0.008, y, road(x0 + 0.008) + PH + 0.035), (x1 - 0.008, y, road(x1 - 0.008) + PH + 0.035)],
                 PT + 0.04, 0.07, lambda p, n, tint=tint: shade(tint, 1 + 0.05 * math.sin(13 * p.x)), r=0.022, caps=True)


def _road(b, road, x0=-0.5, x1=0.5, steps=4):
    grid(b, [x0 + (x1 - x0) * k / steps for k in range(steps + 1)], (-0.5 + PT, 0.0, 0.5 - PT),
         lambda u, v: (u, v, road(u)), lambda p, u, v: _gravel(p))


def stone_arch():
    """One tile of stone bridge over water: a segmental arch springing from the water, a ring
    of voussoirs on each face, coursed spandrels, a gravel road and two parapets. Half a pier
    stands at each end of the tile, so arches side by side share their piers."""
    b = Sculpture()
    a = ARCH[0]
    _faces(b, lambda x, z: max(z, intrados(x)) if abs(x) < a else z)
    _parapets(b, lambda x: ROAD)
    _road(b, lambda x: ROAD)
    # The barrel under the arch, from face to face.
    spring = math.atan2(WATER - _ZC, a)
    angles = [spring + (math.pi - 2 * spring) * k / 10 for k in range(11)]
    grid(b, angles, (-0.5 + 0.02, 0.0, 0.5 - 0.02), lambda t, y: (_R * math.cos(t), y, _ZC + _R * math.sin(t)),
         lambda p, t, y: shade(mix(STONE[0][0], STONE[0][1], 0.5 + 0.5 * math.sin(23 * t)), 0.78))
    # Voussoirs, a little proud of each face.
    count = 11
    for side in (-1, 1):
        ring = Sculpture()
        for k in range(count):
            t0 = spring + (math.pi - 2 * spring) * k / count + 0.012
            t1 = spring + (math.pi - 2 * spring) * (k + 1) / count - 0.012
            tint = mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * math.sin(3.1 * k + 1.0))

            def at(t, r, y):
                return (r * math.cos(t), y, _ZC + r * math.sin(t))

            paint = lambda p, u, v, tint=tint: shade(tint, 1 + 0.05 * math.sin(17 * p.x + 9 * p.z))
            yf, yb, outer = -0.016, 0.03, _R + RING
            quad(ring, [at(t0, _R, yf), at(t0, outer, yf), at(t1, outer, yf), at(t1, _R, yf)], paint)
            quad(ring, [at(t0, _R, yf), at(t1, _R, yf), at(t1, _R, yb), at(t0, _R, yb)], lambda p, u, v, tint=tint: shade(tint, 0.85))
            quad(ring, [at(t1, outer, yf), at(t0, outer, yf), at(t0, outer, yb), at(t1, outer, yb)], paint)
        merge(b, ring, placed(0, side * 0.5, 0, turn=0 if side < 0 else 180))
    return b


def _arch_outline(x):
    return intrados(x) if abs(x) < ARCH[0] else BASE


def far_stone_arch():
    b = Sculpture()
    tint = mix(STONE[0][0], STONE[1][1], 0.5)
    xs = (-0.5, -ARCH[0], -0.22, 0.0, 0.22, ARCH[0], 0.5)
    face = Sculpture()
    grid(face, xs, (0.0, 1.0), lambda u, v: (u, 0.0, _arch_outline(u) + (TOP - _arch_outline(u)) * v),
         lambda p, u, v: shade(tint, 0.9 + 0.1 * v))
    merge(b, face, placed(0, -0.5, 0))
    merge(b, face, placed(0, 0.5, 0, turn=180))
    quad(b, [(-0.5, -0.5, TOP), (0.5, -0.5, TOP), (0.5, 0.5, TOP), (-0.5, 0.5, TOP)], lambda p, u, v: mix(GRAVEL[0], GRAVEL[1], 0.5))
    grid(b, xs[1:-1], (0.5, -0.5), lambda u, v: (u, v, _arch_outline(u)), lambda p, u, v: shade(tint, 0.7))
    return b


def stone_pier():
    """Cutwaters on the line between two arches: a pointed nose on each face, two courses
    high, under a sloping cap."""
    b = Sculpture()
    half, reach, top = 0.5 - ARCH[0], 0.17, WATER + 0.11
    for side in (-1, 1):
        nose = Sculpture()
        rows = (BASE, WATER + 0.02, WATER + 0.035, top)

        def paint(p, u, v):
            joint = abs(p.z - WATER - 0.0275) < 0.01
            return mix(MORTAR[0], MORTAR[1], 0.5) if joint else mix(STONE[2][0], STONE[2][1], 0.4 + 0.3 * math.sin(11 * p.x + 7 * p.z))

        for (x0, y0), (x1, y1) in ((((-half, 0.0)), (0.0, -reach)), ((0.0, -reach), (half, 0.0))):
            grid(nose, (0.0, 1.0), rows, lambda u, v, x0=x0, y0=y0, x1=x1, y1=y1: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, v), paint)
        cap = lambda p, u, v: mix(DRESSED[0], DRESSED[1], 0.45)
        quad(nose, [(-half, 0.0, top), (0.0, -reach, top), (0.0, -0.01, top + 0.13), (-half + 0.01, -0.01, top + 0.13)], cap)
        quad(nose, [(0.0, -reach, top), (half, 0.0, top), (half - 0.01, -0.01, top + 0.13), (0.0, -0.01, top + 0.13)], cap)
        merge(b, nose, placed(0, side * 0.5, 0, turn=0 if side < 0 else 180))
    return b


def far_stone_pier():
    b = Sculpture()
    half, reach, top = 0.5 - ARCH[0], 0.17, WATER + 0.11
    tint = mix(STONE[2][0], STONE[2][1], 0.5)
    for side in (-1, 1):
        nose = Sculpture()
        quad(nose, [(-half, 0.0, WATER), (0.0, -reach, WATER), (0.0, -reach, top), (-half, 0.0, top + 0.1)], lambda p, u, v: tint)
        quad(nose, [(0.0, -reach, WATER), (half, 0.0, WATER), (half, 0.0, top + 0.1), (0.0, -reach, top)], lambda p, u, v: shade(tint, 0.9))
        merge(b, nose, placed(0, side * 0.5, 0, turn=0 if side < 0 else 180))
    return b


def _ramp(x):
    """The stone bridge's road across a bank tile, from the grass at -0.5 to the arch at 0.5."""
    return FOOT + (ROAD - FOOT) * (x + 0.5)


def stone_end():
    """The end of a stone bridge on a bank tile: an abutment whose road ramps up from the
    grass to the arch, its parapets ending in two stout piers. The water lies towards +X."""
    b = Sculpture()
    _faces(b, lambda x, z: min(z, _ramp(x) + PH))
    _parapets(b, _ramp)
    _road(b, _ramp)
    # The cut end, mostly in the ground.
    quad(b, [(-0.5, 0.5, BASE), (-0.5, -0.5, BASE), (-0.5, -0.5, FOOT), (-0.5, 0.5, FOOT)], lambda p, u, v: mix(MORTAR[0], MORTAR[1], 0.6))
    for side in (-1, 1):
        y0, y1 = (-0.52, -0.5 + PT + 0.02) if side < 0 else (0.5 - PT - 0.02, 0.52)
        top = _ramp(-0.5) + PH + 0.14
        for c, (z0, z1) in enumerate(((BASE, top * 0.5), (top * 0.5, top - 0.08))):
            light, dark = STONE[(c + 2) % len(STONE)]
            block(b, -0.5, -0.32, y0, y1, z0 + 0.006, z1 - 0.006,
                  lambda p, n, tint=mix(light, dark, 0.4 + 0.2 * c): shade(tint, 1 + 0.05 * math.sin(11 * p.x + 9 * p.z)), r=0.02)
        block(b, -0.51, -0.31, y0 - 0.012, y1 + 0.012, top - 0.085, top, lambda p, n: mix(DRESSED[0], DRESSED[1], 0.4), r=0.025,
              steps=2, bottom=True)
    return b


def far_stone_end():
    b = Sculpture()
    tint = mix(STONE[0][0], STONE[1][1], 0.5)
    face = Sculpture()
    quad(face, [(-0.5, 0, BASE), (0.5, 0, BASE), (0.5, 0, TOP), (-0.5, 0, _ramp(-0.5) + PH + 0.14)], lambda p, u, v: tint)
    merge(b, face, placed(0, -0.5, 0))
    merge(b, face, placed(0, 0.5, 0, turn=180))
    quad(b, [(-0.5, -0.5, _ramp(-0.5)), (0.5, -0.5, ROAD), (0.5, 0.5, ROAD), (-0.5, 0.5, _ramp(-0.5))],
         lambda p, u, v: mix(GRAVEL[0], GRAVEL[1], 0.5))
    return b


# --- Ford --------------------------------------------------------------------------------

def _stone(b, x, y, top, size, seed, wet):
    piece = Sculpture()
    rx, ry, rz = size
    piece.pellet((0, 0, 0), (rx, ry, rz), lambda p, n: mix(STONE[seed % 4][0], STONE[seed % 4][1], 0.35 + 0.5 * smooth(-0.6, 0.6, n.z)),
                 rot=(0, 0, 37 * seed), segments=10, bands=6, press=[((0, 0, 1), 0.55)], lump=0.008, lump_scale=11, core=0)
    high = max(p.z for p in piece.points)
    merge(b, piece, placed(x, y, top - high))
    if wet:
        # Wet stone at the waterline, and a ring of foam where the current parts.
        start = len(b.points)
        grid(b, [math.tau * k / 12 for k in range(13)], (0.0, 1.0),
             lambda a, v: (x + (rx + 0.01 + 0.05 * v) * math.cos(a), y + (ry + 0.01 + 0.05 * v) * math.sin(a), WATER + 0.003),
             lambda p, a, v: mix(FOAM, kit.LAND["water"][0], smooth(0.0, 1.0, v)), glaze=0.9)
        for i in range(start, len(b.points)):
            b.glaze[i] = 0.9


def ford():
    """Stepping stones across one water tile, from bank to bank: flat-topped stones a stride
    apart, set firm in the bank's mud and standing clear of the water."""
    b = Sculpture()
    for i, (x, y, top, size) in enumerate(kit.FORD):
        _stone(b, x, y, top, size, i, abs(x) < 0.5)
    return b


def far_ford():
    b = Sculpture()
    for i, (x, y, top, (rx, ry, rz)) in enumerate(kit.FORD):
        quad(b, [(x - rx, y - ry, top), (x + rx, y - ry, top), (x + rx, y + ry, top), (x - rx, y + ry, top)],
             lambda p, u, v, i=i: mix(STONE[i % 4][0], STONE[i % 4][1], 0.4))
    return b
