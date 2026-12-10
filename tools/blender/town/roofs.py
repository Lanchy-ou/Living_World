"""Roof modules of the town kit, in thatch and in clay tile. Every roof has a 45-degree
pitch, so a roof over a span of `s` tiles rises s / 2 above the wall plate. A slope module is
one tile long (X) and covers one side of the roof from the eave to the ridge; a gable-end
module is a slope module whose edge hangs over the gable wall (`_r` at +X, `_l` at -X); a
ridge module caps the joint of the two slopes; a corner module is the hip where two slopes
meet over a footprint's corner (the building lies towards +X and +Y, as for a wall corner).
A ridge end closes the ridge at +X; a single ridge is one tile closed at both ends, for a
hipped roof whose ridge is one tile long.

Each sculpt rests on the ground for the kit sheet. A slope or a corner is mounted with its
lowest point `eave` below the wall plate; a ridge with its lowest point `ridge` below the top
of the joint of the slopes (`catalogue.ROOF`)."""

import math
import random

from mathutils import Vector, noise

from catalogue import ROOF
from shapes import TAU, Sculpture, add_point, floor_of, grid, lift, mix, quad, shade, smooth  # noqa: I001

#: Thatch is laid in courses; each shows this much of its length down the slope (in Y).
LAP = 0.25
STRAW = {"gold": "DDBE70", "pale": "E8D08C", "old": "AD9869", "butt": "9C7F47", "cut": "8F7848", "under": "5E4E36",
         "ridge": "BC9C5C"}
#: Sections along one tile of slope: eight flutes of combed straw, or four tiles.
COLUMNS = [-0.5 + k / 8 for k in range(9)]
SCALLOP = (0.22, 0.07)

#: Clay tiles: how much of a tile shows, how thick its foot is, and its pigments.
TILE_LAP = 0.2
TILE_FOOT = 0.045
TILES = ["C4694A", "B55B40", "CF7A55", "A9543B", "BC6A4E", "C7775A"]
TILE = {"joint": "7A4233", "under": "6B4A3C", "old": "8F6F5C", "ridge": "B25A40"}


def lumps(x, y, seed):
    """Unevenness of hand-laid thatch in -1..1; it repeats every tile along the ridge."""
    r = 4.5 / TAU
    return noise.noise(Vector((r * math.cos(TAU * x) + seed, r * math.sin(TAU * x) - seed, 4.5 * y)))


def thatch_loop(span, x):
    """The section of a thatched slope at `x`: (y, z, pigment) around the slab,
    counter-clockwise seen from +X, with y = 0 at the wall's outer face and z = 0 at the
    wall plate."""
    half, eave, thick = span / 2, ROOF["thatch"]["eave"], ROOF["thatch"]["thick"]
    courses = round((half + eave) / LAP)
    out = [(-eave, -eave, STRAW["under"]), (half, half, STRAW["under"]), (half, half + thick, STRAW["ridge"])]
    # Where one course ends and the next shows: a hand-laid line, not a ruled one.
    bounds = [half - (half + eave) * c / courses + (0.014 * lumps(x, 3.1 * c, 21.0) if 0 < c < courses else 0.0)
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
            out.append((high - 0.006, high + thick + 0.002, mix(straw, STRAW["under"], 0.45)))
        out.append((mid, mid + thick + 0.03 + swell, straw))
        out.append((low + 0.035, low + thick + 0.066 + swell, mix(straw, STRAW["pale"], 0.25)))
        out.append((low, low + thick + 0.05 + 0.5 * swell, mix(straw, STRAW["butt"], 0.6)))
    out.append((-eave - 0.035, -eave + 0.62 * thick, STRAW["cut"]))
    out.append((-eave - 0.022, -eave + 0.2 * thick, shade(STRAW["cut"], 0.85)))
    return out


def tile_loop(span, x):
    """The section of a tiled slope at `x`, as `thatch_loop`. Tiles are a quarter of a tile
    wide and laid in courses, each course half a tile along from the one below. A section
    cuts either through the middle of a course's tiles or through the joint between two, so
    every tile is a soft pillow of clay with a dark joint around it."""
    half, eave, thick = span / 2, ROOF["tile"]["eave"], ROOF["tile"]["thick"]
    courses = round((half + eave) / TILE_LAP)
    k = round((x + 0.5) * 8)
    out = [(-eave, -eave, TILE["under"]), (half, half, TILE["under"])]
    for c in range(courses):
        high, low = half - (half + eave) * c / courses, half - (half + eave) * (c + 1) / courses
        middle = (k + c) % 2 == 0
        rng = random.Random(4000 + 131 * c + ((k + c) // 2) % 4)
        clay = mix(rng.choice(TILES), TILE["old"], 0.5 * rng.random() ** 2 + 0.12 * lumps(x, low, 41.0))
        top = clay if middle else mix(TILE["joint"], clay, 0.25)
        # The head of a tile lies under the foot of the one above it, in its shade.
        out.append((high, high + thick, shade(top, 0.7 if c else 0.9)))
        out.append((low, low + thick + TILE_FOOT - (0.0 if middle else 0.018), top))
    return out


LOOP = {"thatch": thatch_loop, "tile": tile_loop}
#: How a slope ends over a gable: sections at (share of the verge, share of the thickness
#: kept, droop). The last one is pressed flat, as a thumb closes the end of a clay roll.
VERGE = {"thatch": ((0.6, 0.94, 0.006), (1.0, 0.62, 0.03), (1.1, 0.0, 0.075)),
         "tile": ((0.6, 1.0, 0.0), (1.0, 0.85, 0.008), (1.22, 0.0, 0.03))}


def _skin(b, loops, mirrored=False):
    """Skin sections placed along X. A mirrored piece runs towards -X, so its sections are
    taken the other way round to keep the faces looking out."""
    rows, colors = [], []
    for x, loop in loops:
        if mirrored:
            x, loop = -x, loop[::-1]
        rows.append([Vector((x, y, z)) for y, z, _ in loop])
        colors.append([color for *_, color in loop])
    b.rings(rows, colors, closed=False)


def slope(material, span, end=None):
    """One tile of roof slope. `end` is None for a piece between two others, "r" for the
    piece at the +X gable (the roof folds over the verge) and "l" for its mirror."""
    b = Sculpture()
    dims, loop = ROOF[material], LOOP[material]
    loops = [(x, loop(span, x)) for x in COLUMNS]
    if end:
        for reach, keep, droop in VERGE[material]:
            x = 0.5 + reach * dims["verge"]
            # Towards the verge the roof is pressed thinner around its middle and rolls down.
            loops.append((x, [(y, y + dims["thick"] / 2 + (z - y - dims["thick"] / 2) * keep - droop, color)
                              for y, z, color in loop(span, x)]))
    _skin(b, loops, end == "l")
    lift(b, dims["eave"])
    return b


def corner(material, span):
    """The hip over a footprint's corner: the ends of the two slopes that meet there, cut
    along the diagonal, and a roll (thatch) or a row of hip tiles over their joint. The
    corner is at the origin and the piece covers half the span each way, so two of them
    close the end of a roof and four of them make a pyramid."""
    b = Sculpture()
    dims, loop = ROOF[material], LOOP[material]
    half, eave, thick = span / 2, dims["eave"], dims["thick"]
    step = 0.25 if material == "thatch" else 0.125
    xs = [half - j * step for j in range(round((half + eave) / step) + 1) if half - j * step > -eave + 0.04]
    lip = 0.035 if material == "thatch" else 0.0
    xs = [-eave - lip - 0.004, -eave] + xs[::-1]
    # A section at x keeps only what lies before the diagonal y = x; what lay behind it is
    # pressed onto the cut. Its phase along the roof makes its last section meet a slope module.
    loops = [(x, [(min(y, x), min(y, x) + z - y, color) for y, z, color in loop(span, x - half + 0.5)]) for x in xs]
    _skin(b, loops)
    # The other slope is the same piece seen in the mirror of the diagonal.
    half_points = len(b.points)
    for i in range(half_points):
        b.points.append(Vector((b.points[i].y, b.points[i].x, b.points[i].z)))
        for values in (b.colors, b.glaze, b.moss, b.owner):
            values.append(values[i])
    b.faces += [tuple(half_points + i for i in reversed(face)) for face in b.faces]
    # The joint is capped from the eave's corner to the top.
    foot, top = Vector((-eave, -eave, -eave + 0.8 * thick)), Vector((half, half, half + thick))
    path, colors = [], []
    if material == "thatch":
        for k in range(9):
            t = k / 8
            p = foot.lerp(top, t) + Vector((0, 0, 0.02 * math.sin(math.pi * t)))
            path.append((p, 0.045 + 0.05 * smooth(0.0, 0.25, t)))
            colors.append(mix(STRAW["ridge"], STRAW["old"], 0.4 + 0.3 * lumps(t, 0.0, 14.0)))
        path.append((top + Vector((0.04, 0.04, 0.03)), 0.05))
        colors.append(STRAW["ridge"])
    else:
        tiles = round((top - foot).length / 0.3)
        for k in range(tiles):
            # Each hip tile is narrow at its head and wide at its foot, which laps the next.
            for t, radius, dark in ((0.0, 0.068, 0.72), (0.16, 0.094, 1.0)):
                path.append((foot.lerp(top, (k + t) / tiles), radius))
                colors.append(shade(TILES[(2 * k + 1) % len(TILES)], dark))
        path.append((top + Vector((0.03, 0.03, 0.025)), 0.075))
        colors.append(TILE["ridge"])
    b.coil(path, colors, segments=8 if material == "thatch" else 6, squash=0.85)
    lift(b, eave)
    return b


def ridge_loop(material, x):
    """The section of a ridge: (y, z, pigment), with z = 0 at the top of the joint of the
    two slopes. Thatch: a roll with a skirt cut in scallops, one to each half tile. Tile: a
    row of half-round tiles, three to a tile, each with a raised lip over the next."""
    if material == "thatch":
        a = SCALLOP[0] + SCALLOP[1] * abs(math.sin(TAU * x))
        straw = mix(STRAW["ridge"], STRAW["old"], 0.4 + 0.3 * lumps(x, 0.0, 14.0))
        edge = shade(STRAW["cut"], 0.95)
        return [(-a, -a - 0.005, edge), (0.0, -0.03, edge), (a, -a - 0.005, edge),
                (a + 0.012, -a + 0.06, mix(straw, STRAW["cut"], 0.5)), (0.5 * a, -0.5 * a + 0.085, straw),
                (0.07, 0.045, straw), (0.0, 0.085, shade(straw, 1.04)), (-0.07, 0.045, straw),
                (-0.5 * a, -0.5 * a + 0.085, straw), (-a - 0.012, -a + 0.06, mix(straw, STRAW["cut"], 0.5))]
    # How near the section is to the lip of one of the three ridge tiles.
    lip = max(0.0, 1 - abs(((x + 0.5) * 3 + 0.5) % 1 - 0.5) / 0.105)
    r, foot = 0.125 * (1 + 0.14 * lip), ROOF["tile"]["ridge"]
    clay = shade(TILES[(math.floor((x + 0.5) * 3 + 0.5) * 2) % len(TILES)], 1 - 0.3 * lip)
    low = math.asin(0.62)
    arch = [(r * math.cos(a), foot + r * (math.sin(a) + 0.62)) for a in (-low + (math.pi + 2 * low) * k / 6 for k in range(7))]
    return [(0.0, foot + 0.05, TILE["under"])] + [(y, z, shade(clay, 0.8 + 0.2 * smooth(foot, 0.0, z))) for y, z in arch]


RIDGE_END = {"thatch": ((0.7, 0.96, 1.0), (1.12, 0.7, 1.0), (1.2, 0.55, 0.0)),
             "tile": ((0.6, 1.0, 1.0), (1.0, 0.92, 1.0), (1.2, 0.6, 0.0))}


def ridge(material, ends=0):
    """One tile of ridge. With one end it runs on over the verge at +X and is closed there;
    with two it is closed the same way at -X too. A section at -0.5 equals the one at 0.5,
    so both ends are the same shape."""
    b = Sculpture()
    xs = COLUMNS if material == "thatch" else sorted({-0.5, 0.5, *(lip + d for lip in (-1 / 3, 0.0, 1 / 3)
                                                                   for d in (-0.105, -0.035, 0.0, 0.105))})
    loops = [(x, ridge_loop(material, x)) for x in xs]

    def closed(reach, keep, flat, side):
        # The roll is pinched smaller towards its end and pressed flat onto the verge.
        return (side * (0.5 + reach * ROOF[material]["verge"]),
                [(y * keep, -abs(y * keep) + (z + abs(y)) * keep * flat - 0.12 * (1 - keep), color)
                 for y, z, color in ridge_loop(material, side * 0.5)])

    if ends:
        loops += [closed(*section, 1) for section in RIDGE_END[material]]
    if ends == 2:
        loops = [closed(*section, -1) for section in reversed(RIDGE_END[material])] + loops
    _skin(b, loops)
    assert abs(floor_of(b) - ROOF[material]["ridge"]) < 1e-6 or ends, (material, floor_of(b))
    lift(b, -ROOF[material]["ridge"])
    return b


def _mean(material):
    return mix(STRAW["gold"], STRAW["old"], 0.5) if material == "thatch" else mix(TILES[0], TILE["old"], 0.3)


def far_slope(material, span, end=None):
    """A slope from the map stop: its top, its eave and, at a gable, its verge."""
    b = Sculpture()
    dims, half = ROOF[material], span / 2
    eave, verge, top = dims["eave"] + 0.02, dims["verge"], dims["thick"] + 0.03
    x0, x1 = (-0.5 - verge if end == "l" else -0.5), (0.5 + verge if end == "r" else 0.5)
    tint, cut = _mean(material), STRAW["cut"] if material == "thatch" else shade(_mean(material), 0.7)
    grid(b, (x0, x1), (-eave, half / 2, half), lambda u, v: (u, v, v + top), lambda p, u, v: shade(tint, 0.94 + 0.1 * v / half))
    grid(b, (x0, x1), (0.0, 1.0), lambda u, v: (u, -eave, -eave + v * top), lambda p, u, v: cut)
    if end:
        x = x1 if end == "r" else x0
        us = (-eave, half) if end == "r" else (half, -eave)
        grid(b, us, (0.0, 1.0), lambda u, v: (x, u, u + v * top), lambda p, u, v: cut)
    lift(b, dims["eave"])
    return b


def far_corner(material, span):
    """A hip corner from the map stop: the two triangles of its slopes and their eaves."""
    b = Sculpture()
    dims, half = ROOF[material], span / 2
    eave, top = dims["eave"] + 0.02, dims["thick"] + 0.03
    tint, cut = _mean(material), STRAW["cut"] if material == "thatch" else shade(_mean(material), 0.7)
    a, c = (-eave, -eave, -eave + top), (half, half, half + top)
    base = len(b.points)
    for p, value in ((a, 0.94), ((half, -eave, -eave + top), 0.94), (c, 1.04), (a, 0.9), (c, 1.0),
                     ((-eave, half, -eave + top), 0.9)):
        add_point(b, p, shade(tint, value))
    b.faces += [(base, base + 1, base + 2), (base + 3, base + 4, base + 5)]
    quad(b, [(-eave, -eave, -eave), (half, -eave, -eave), (half, -eave, -eave + top), a], lambda p, u, v: cut)
    quad(b, [(-eave, half, -eave), (-eave, -eave, -eave), a, (-eave, half, -eave + top)], lambda p, u, v: cut)
    lift(b, dims["eave"])
    return b


def far_ridge(material, ends=0):
    b = Sculpture()
    x0, x1 = -0.5 - (ROOF[material]["verge"] if ends == 2 else 0.0), 0.5 + (ROOF[material]["verge"] if ends else 0.0)
    a = SCALLOP[0] + 0.5 * SCALLOP[1] if material == "thatch" else 0.11
    tint = mix(STRAW["ridge"], STRAW["old"], 0.4) if material == "thatch" else shade(TILE["ridge"], 0.9)
    grid(b, (x0, x1), (-a, 0.0, a), lambda u, v: (u, v, 0.07 - abs(v)), lambda p, u, v: tint)
    lift(b, -ROOF[material]["ridge"])
    return b
