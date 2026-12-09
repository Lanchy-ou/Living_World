"""Roof modules of the town kit. Every roof has a 45-degree pitch, so a roof over a span of
`s` tiles rises s / 2 above the wall plate. A slope module is one tile long (X) and covers
one side of the roof from the eave to the ridge; a gable-end module is a slope module whose
edge hangs over the gable wall (`_r` at +X, `_l` at -X); a ridge module caps the joint of
the two slopes. Each sculpt rests on the ground for the kit sheet; `MOUNT` says how far
below its mount point (the outer top edge of the wall for a slope, the top of the slopes'
joint for a ridge) its lowest point lies."""

import math

from mathutils import Vector, noise

from shapes import TAU, Sculpture, grid, lift, mix, shade, smooth

#: How far the thatch hangs over the wall at the eave and over the gable at the verge.
EAVE = 0.25
VERGE = 0.15
#: Thickness of the thatch, measured straight up.
THATCH = 0.28
#: Thatch is laid in courses; each shows this much of its length down the slope (in Y).
LAP = 0.25
STRAW = {"gold": "DDBE70", "pale": "E8D08C", "old": "AD9869", "butt": "9C7F47", "cut": "8F7848", "under": "5E4E36",
         "ridge": "BC9C5C"}
#: Sections along one tile of slope: eight flutes of combed straw.
COLUMNS = [-0.5 + k / 8 for k in range(9)]
SCALLOP = (0.22, 0.07)

MOUNT = {"slope": -EAVE, "ridge": -(SCALLOP[0] + SCALLOP[1] + 0.005)}


def lumps(x, y, seed):
    """Unevenness of hand-laid thatch in -1..1; it repeats every tile along the ridge."""
    r = 4.5 / TAU
    return noise.noise(Vector((r * math.cos(TAU * x) + seed, r * math.sin(TAU * x) - seed, 4.5 * y)))


def thatch_loop(span, x):
    """The section of a thatched slope at `x`: (y, z, pigment) around the slab,
    counter-clockwise seen from +X, with y = 0 at the wall's outer face and z = 0 at the
    wall plate."""
    half = span / 2
    courses = round((half + EAVE) / LAP)
    out = [(-EAVE, -EAVE, STRAW["under"]), (half, half, STRAW["under"]), (half, half + THATCH, STRAW["ridge"])]
    # Where one course ends and the next shows: a hand-laid line, not a ruled one.
    bounds = [half - (half + EAVE) * c / courses + (0.014 * lumps(x, 3.1 * c, 21.0) if 0 < c < courses else 0.0)
              for c in range(courses + 1)]
    # Combed straw lies in bundles down the slope: each has its own tone and stands a little
    # higher or lower than the next.
    bundle = lumps(x * 3, 0.0, 33.0)
    for c in range(courses):
        high, low = bounds[c], bounds[c + 1]
        mid = (high + low) / 2
        weathered = 0.5 + 0.5 * lumps(x, mid, 5.0)
        straw = mix(STRAW["gold"], STRAW["old"], 0.15 + 0.45 * weathered + 0.2 * smooth(0.0, half, mid))
        straw = mix(straw, STRAW["pale"] if bundle > 0 else STRAW["butt"], 0.5 * abs(bundle))
        swell = 0.012 * lumps(x, mid * 1.7, 9.0) + 0.012 * bundle
        if c:
            # The thin upper end of a course lies in the shade of the butts above it.
            out.append((high - 0.006, high + THATCH + 0.002, mix(straw, STRAW["under"], 0.45)))
        out.append((mid, mid + THATCH + 0.03 + swell, straw))
        out.append((low + 0.035, low + THATCH + 0.066 + swell, mix(straw, STRAW["pale"], 0.25)))
        out.append((low, low + THATCH + 0.05 + 0.5 * swell, mix(straw, STRAW["butt"], 0.6)))
    out.append((-EAVE - 0.035, -EAVE + 0.62 * THATCH, STRAW["cut"]))
    out.append((-EAVE - 0.022, -EAVE + 0.2 * THATCH, shade(STRAW["cut"], 0.85)))
    return out


def _skin(b, loops, mirrored=False):
    """Skin sections placed along X. A mirrored piece runs towards -X, so its sections are
    taken the other way round to keep the faces looking out. A piece is closed by a last
    section pressed flat, as a thumb closes the end of a clay roll."""
    rows, colors = [], []
    for x, loop in loops:
        if mirrored:
            x, loop = -x, loop[::-1]
        rows.append([Vector((x, y, z)) for y, z, _ in loop])
        colors.append([color for *_, color in loop])
    b.rings(rows, colors, closed=False)


def thatch_slope(span, end=None):
    """One tile of thatched slope. `end` is None for a piece between two others, "r" for
    the piece at the +X gable (its thatch folds over the verge) and "l" for its mirror."""
    b = Sculpture()
    loops = [(x, thatch_loop(span, x)) for x in COLUMNS]
    if end:
        for reach, keep, droop in ((0.6, 0.94, 0.006), (1.0, 0.62, 0.03), (1.1, 0.0, 0.075)):
            x = 0.5 + reach * VERGE
            # Towards the verge the thatch is pressed thinner around its middle and rolls down.
            loops.append((x, [(y, y + THATCH / 2 + (z - y - THATCH / 2) * keep - droop, color)
                              for y, z, color in thatch_loop(span, x)]))
    _skin(b, loops, end == "l")
    lift(b, -MOUNT["slope"])
    return b


def ridge_loop(x):
    """The section of a thatch ridge: a roll over the joint of the two slopes with a skirt
    cut in scallops, one to each half tile. z = 0 is the top of the joint."""
    a = SCALLOP[0] + SCALLOP[1] * abs(math.sin(TAU * x))
    straw = mix(STRAW["ridge"], STRAW["old"], 0.4 + 0.3 * lumps(x, 0.0, 14.0))
    edge = shade(STRAW["cut"], 0.95)
    return [(-a, -a - 0.005, edge), (0.0, -0.03, edge), (a, -a - 0.005, edge),
            (a + 0.012, -a + 0.06, mix(straw, STRAW["cut"], 0.5)), (0.5 * a, -0.5 * a + 0.085, straw),
            (0.07, 0.045, straw), (0.0, 0.085, shade(straw, 1.04)), (-0.07, 0.045, straw),
            (-0.5 * a, -0.5 * a + 0.085, straw), (-a - 0.012, -a + 0.06, mix(straw, STRAW["cut"], 0.5))]


def thatch_ridge(end=False):
    """One tile of ridge. The end piece runs on over the verge at +X and is closed there."""
    b = Sculpture()
    loops = [(-0.5 + k / 8, ridge_loop(-0.5 + k / 8)) for k in range(9)]
    if end:
        for reach, keep, flat in ((0.7, 0.96, 1.0), (1.12, 0.7, 1.0), (1.2, 0.55, 0.0)):
            x = 0.5 + reach * VERGE
            # The roll is pinched smaller towards its end and pressed flat onto the verge.
            loops.append((x, [(y * keep, -abs(y * keep) + (z + abs(y)) * keep * flat - 0.12 * (1 - keep), color)
                              for y, z, color in ridge_loop(0.5)]))
    _skin(b, loops)
    lift(b, -MOUNT["ridge"])
    return b


def far_slope(span, end=None):
    """A slope from the map stop: the top of the thatch, its eave and, at a gable, its verge."""
    b = Sculpture()
    half = span / 2
    x0, x1 = (-0.5 - VERGE if end == "l" else -0.5), (0.5 + VERGE if end == "r" else 0.5)
    straw = mix(STRAW["gold"], STRAW["old"], 0.5)
    top = THATCH + 0.03
    grid(b, (x0, x1), (-EAVE - 0.03, half / 2, half), lambda u, v: (u, v, v + top),
         lambda p, u, v: shade(straw, 0.94 + 0.1 * v / half))
    grid(b, (x0, x1), (0.0, 1.0), lambda u, v: (u, -EAVE - 0.03, -EAVE + v * (top - 0.03)),
         lambda p, u, v: STRAW["cut"])
    if end:
        x, sign = (x1, 1) if end == "r" else (x0, -1)
        us = (-EAVE - 0.03, half) if sign > 0 else (half, -EAVE - 0.03)
        grid(b, us, (0.0, 1.0), lambda u, v: (x, u, u + v * top), lambda p, u, v: STRAW["cut"])
    lift(b, -MOUNT["slope"])
    return b


def far_ridge(end=False):
    b = Sculpture()
    x1 = 0.5 + (VERGE if end else 0.0)
    straw = mix(STRAW["ridge"], STRAW["old"], 0.4)
    a = SCALLOP[0] + 0.5 * SCALLOP[1]
    grid(b, (-0.5, x1), (-a, 0.0, a), lambda u, v: (u, v, 0.07 - abs(v)), lambda p, u, v: straw)
    lift(b, -MOUNT["ridge"])
    return b
