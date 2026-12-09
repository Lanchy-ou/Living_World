"""Ground covers and the edges between them, as one-tile sheets of pressed clay.

A piece is a square sheet from -0.5 to 0.5 in x and y (Blender frame, north is +y), centred
on a corner of the world's tiles. Along its border a piece shows only what its neighbour
shows there: the plain pigment and level of the cover, or, between two corners of different
covers, the same straight fade from one to the other. Everything that gives a piece its
own face (kneaded blotches, flowers, pebbles, drifts, the bends of a seam) is pressed in
under a window that is zero, and flat, along the border. So any two pieces whose corner
covers agree meet without a seam, at any quarter turn, and the slow variation across many
tiles is left to the clay material, which kneads its tone in world space.
"""

import math
import random

import bpy
from mathutils import Vector

from catalogue import CLAY
from clay import mix, shade, smooth, tone

TAU = math.tau
#: Grid cells along a side at each stop: 2 * n * n triangles (392, 98 and 18).
RESOLUTION = {"": 14, "_mid": 7, "_map": 3}


def window(x, y):
    """One in the middle of a piece; zero, with zero slope, on its border."""
    return (math.cos(math.pi * x) * math.cos(math.pi * y)) ** 2


class Detail:
    """Kneaded variation in about -1..1: a few free waves, under the window."""

    def __init__(self, seed, count=5, reach=2.4):
        rng = random.Random(seed)
        self.terms = [(rng.uniform(-reach, reach), rng.uniform(-reach, reach), rng.uniform(0, TAU))
                      for _ in range(count)]
        self.scale = 1.5 / math.sqrt(count)

    def raw(self, x, y):
        return self.scale * sum(math.cos(TAU * (kx * x + ky * y) + p) for kx, ky, p in self.terms)

    def __call__(self, x, y):
        return window(x, y) * self.raw(x, y)


class Spots:
    """Soft pressed-in blotches (a drift of flowers, a patch of gravel) at seeded places
    clear of the border. A sheet of vertex pigments cannot hold a mark much smaller than
    its cells (it breaks into sparks), so a blotch fades out on a sheet too coarse for it;
    single flowers and pebbles are scatter, not ground. Calling it gives (strength 0..1, a
    fixed number 0..1 that tells one blotch from another)."""

    def __init__(self, seed, count, small, large, cells):
        rng = random.Random(seed)
        self.marks = []
        for _ in range(count):
            r = rng.uniform(small, large)
            reach = 0.47 - r
            self.marks.append((rng.uniform(-reach, reach), rng.uniform(-reach, reach), r, rng.random(),
                               smooth(0.8, 1.5, r * cells)))

    def __call__(self, x, y):
        best, which = 0.0, 0.0
        for cx, cy, r, tag, shown in self.marks:
            strength = shown * smooth(1.0, 0.2, math.hypot(x - cx, y - cy) / r)
            if strength > best:
                best, which = strength, tag
        return best, which


class Marks:
    """What one piece presses into one cover: two kneaded fields and a set of blotches."""

    def __init__(self, seed, spots, cells):
        self.a = Detail(f"{seed}:a")
        self.b = Detail(f"{seed}:b")
        self.spots = Spots(f"{seed}:spots", *spots, cells)


def two_way(base, low, high, value, share=0.6):
    """`base` kneaded towards `low` where value is negative and `high` where positive."""
    return mix(mix(base, low, share * smooth(0.05, 0.9, -value)), high, share * smooth(0.05, 0.9, value))


def choose(tag, *colors):
    return colors[min(len(colors) - 1, int(tag * len(colors)))]


# Each look gives (height, pigment, glaze) at a point for the marks of one piece. With the
# marks at zero it is the plain cover: the pigment, level and glaze of `catalogue.CLAY`.

def grass(x, y, m):
    base, level, _ = CLAY["grass"]
    color = two_way(base, "7C9963", "A7B47D", m.a(x, y))
    tuft, _ = m.spots(x, y)
    return level + 0.004 * m.b(x, y) + 0.003 * tuft, mix(color, "6F9058", 0.4 * tuft), 0.0


def meadow(x, y, m):
    base, level, _ = CLAY["meadow"]
    color = two_way(base, "A6AE5C", "CCCB7E", m.a(x, y))
    bloom, tag = m.spots(x, y)
    return level + 0.004 * m.b(x, y) + 0.005 * bloom, mix(color, choose(tag, "F7EFDC", "EDC24A", "DD95AC", "F7EFDC"), 0.75 * bloom), 0.0


def forest(x, y, m):
    base, level, _ = CLAY["forest"]
    color = two_way(base, "596F40", "83683F", m.a(x, y), 0.7)
    leaf, tag = m.spots(x, y)
    return level + 0.006 * m.b(x, y) + 0.003 * leaf, mix(color, choose(tag, "A9853F", "8E5A36", "B79A52"), 0.5 * leaf), 0.0


def earth(x, y, m):
    base, level, _ = CLAY["earth"]
    color = two_way(base, "84684E", "B1926F", m.a(x, y))
    clod, tag = m.spots(x, y)
    return level + 0.005 * m.b(x, y) + 0.004 * clod, mix(color, choose(tag, "7A6048", "B9A58A"), 0.45 * clod), 0.0


def bank(x, y, m):
    base, level, glaze = CLAY["bank"]
    color = two_way(base, "66594A", "8D7C62", m.a(x, y))
    pebble, tag = m.spots(x, y)
    return (level + 0.003 * m.b(x, y) + 0.007 * pebble,
            mix(color, choose(tag, "ACA69A", "8F8A82", "C2B9A8"), 0.55 * pebble), glaze * (1 - pebble))


def water(x, y, m):
    base, level, glaze = CLAY["water"]
    color = two_way(base, "2C7684", "469BA5", m.a(x, y))
    glint, _ = m.spots(x, y)
    return level, mix(color, "A6D8D6", 0.4 * glint), glaze


def shallows(x, y, m):
    base, level, glaze = CLAY["shallows"]
    color = two_way(base, "50AFB0", "8ED4C8", m.a(x, y))
    glint, _ = m.spots(x, y)
    return level, mix(color, "D2EEDF", 0.5 * glint), glaze


def sand(x, y, m):
    base, level, _ = CLAY["sand"]
    color = two_way(base, "D6BC92", "ECD7B0", m.a(x, y))
    bit, tag = m.spots(x, y)
    return level + 0.003 * m.b(x, y), mix(color, choose(tag, "C9AE86", "F3E6CC"), 0.4 * bit), 0.0


def snow(x, y, m):
    drift = m.a(x, y)
    base, level, _ = CLAY["snow"]
    color = two_way(base, "D2DDEA", "F7F8F8", drift, 0.8)
    return level + 0.013 * drift, color, 0.0


def packed(x, y, m):
    base, level, glaze = CLAY["packed"]
    color = two_way(base, "8F9495", "BBBFC0", m.a(x, y))
    trodden, _ = m.spots(x, y)
    return level + 0.003 * m.b(x, y) - 0.003 * trodden, mix(color, "7D7B74", 0.6 * trodden), glaze


def ice(x, y, m):
    base, level, glaze = CLAY["ice"]
    color = two_way(base, "98C1D2", "C6E1EA", m.a(x, y))
    crack = (1 - smooth(0.0, 0.07, abs(m.b.raw(x, y)))) * smooth(0.02, 0.3, window(x, y))
    return level, mix(color, "EAF4F7", 0.75 * crack), glaze * (1 - 0.6 * crack)


def frozen(x, y, m):
    base, level, _ = CLAY["frozen"]
    color = two_way(base, "787061", "978E7B", m.a(x, y))
    frost, _ = m.spots(x, y)
    frost = max(frost, 0.7 * smooth(0.25, 0.9, m.b(x, y)))
    return level + 0.004 * m.b(x, y), mix(color, "CBCECB", 0.75 * frost), 0.0


#: Cover looks with their blotches: (count, smallest and largest radius in tiles).
COVERS = {
    "grass": (grass, (2, 0.11, 0.15)), "meadow": (meadow, (4, 0.1, 0.14)),
    "forest": (forest, (3, 0.1, 0.14)), "earth": (earth, (2, 0.1, 0.14)),
    "water": (water, (2, 0.11, 0.16)), "bank": (bank, (3, 0.1, 0.14)),
    "shallows": (shallows, (2, 0.11, 0.16)), "sand": (sand, (2, 0.1, 0.13)),
    "snow": (snow, (0, 0.1, 0.12)), "packed": (packed, (3, 0.1, 0.14)),
    "ice": (ice, (0, 0.1, 0.12)), "frozen": (frozen, (3, 0.11, 0.16)),
}

#: How a pair meets: (half width of the pigment seam, half width of the slope, wobble).
#: Wobble is how far, in tiles, the seam may bend from its line, like a hand-cut edge; a
#: wide seam is a soft fade.
MEETING = {
    ("grass", "meadow"): (0.2, 0.3, 0.2), ("grass", "forest"): (0.12, 0.25, 0.2),
    ("grass", "earth"): (0.07, 0.2, 0.18), ("grass", "bank"): (0.07, 0.32, 0.16),
    ("bank", "water"): (0.05, 0.3, 0.14), ("grass", "sand"): (0.08, 0.25, 0.18),
    ("sand", "shallows"): (0.09, 0.35, 0.16), ("snow", "packed"): (0.1, 0.25, 0.16),
    ("snow", "ice"): (0.05, 0.3, 0.15), ("snow", "frozen"): (0.12, 0.25, 0.2),
    ("grass", "snow"): (0.1, 0.28, 0.22), ("snow", "water"): (0.05, 0.3, 0.14),
}


def corners_of(mask):
    """Second-cover share at the corners NW, NE, SE, SW."""
    return [float(mask >> i & 1) for i in range(4)]


#: The corners NW, NE, SE, SW in (u, v): u runs west to east and v north to south.
PLACES = ((0, 0), (1, 0), (1, 1), (0, 1))
#: How much wider a seam is drawn across a slanted border, so it is as wide on a diagonal
#: (where the share changes faster across the seam) as on a straight run.
DIAGONAL = math.sqrt(2)


def cut(u, v, corner, slant):
    """The share of an odd corner, cut off from the other three: (share, lean).

    p and q run from the corner along the border before it and the border after it,
    clockwise. A square crossing is the quarter circle 1 - |(p, q)|, whose share does not
    change across the border; a slanted crossing is the plane 1 - (p + q), whose share
    runs on straight through the border into the next piece, which cuts off the corner at
    the other end. Both give the same straight fade along the border. `lean` (0..1) says
    how much of the plane a point has: it turns about the corner from one border to the
    other, flat on both, so each border has the crossing its slant bit names."""
    (cu, cv), (bu, bv), (au, av) = PLACES[corner], PLACES[corner - 1], PLACES[(corner + 1) % 4]
    p = (u - cu) * (bu - cu) + (v - cv) * (bv - cv)
    q = (u - cu) * (au - cu) + (v - cv) * (av - cv)
    before, after = slant >> (corner - 1) % 4 & 1, slant >> corner & 1
    turn = smooth(0.0, 1.0, math.atan2(q, p) / (math.pi / 2))
    lean = before * (1 - turn) + after * turn
    circle, plane = 1 - math.hypot(p, q), 1 - (p + q)
    return circle + (plane - circle) * lean, lean


def blend(x, y, corners, slant=0):
    """Share of the second cover at a point and how far the seam leans to the diagonal
    there. Along every border the share is the straight fade between that border's two
    corners, whatever the other two hold, so pieces agree where they meet. Inside, one odd
    corner is cut off (see `cut`; four quarter circles make a lone tile round), two
    corners side by side by a straight line, and two opposite corners join across the
    middle."""
    u, v = x + 0.5, 0.5 - y
    held = sum(corners)
    if held == 1:
        return cut(u, v, corners.index(1.0), slant)
    if held == 3:
        share, lean = cut(u, v, corners.index(0.0), slant)
        return 1 - share, lean
    if corners[0] == corners[2]:
        return min(1.0, sum(max(0.0, 1 - math.hypot(u - cu, v - cv)) for (cu, cv), c in zip(PLACES, corners) if c)), 0.0
    nw, ne, se, sw = corners
    return nw * (1 - u) * (1 - v) + ne * u * (1 - v) + se * u * v + sw * (1 - u) * v, 0.0


def swatch(cover, variant, cells):
    """The look of a swatch variant on a sheet of `cells` cells a side:
    (x, y) -> (height, pigment, glaze)."""
    look, spots = COVERS[cover]
    marks = Marks(f"{cover}:{variant}", spots, cells)
    return lambda x, y: look(x, y, marks)


def edge(first, second, mask, slant, variant, cells):
    """The look of an edge piece on a sheet of `cells` cells a side. A seam narrower than
    a cell would break into teeth along the grid, so a coarser sheet gets a wider seam."""
    seam, slope, wobble = MEETING[(first, second)]
    seam, slope = max(seam, 1.0 / cells), max(slope, 1.4 / cells)
    name = f"{first}-{second}:{mask}{f'/{slant}' if slant else ''}:{variant}"
    bend = Detail(f"{name}:seam", count=4, reach=1.7)
    corners = corners_of(mask)
    (a, spots_a), (b, spots_b) = COVERS[first], COVERS[second]
    marks_a, marks_b = Marks(f"{name}:{first}", spots_a, cells), Marks(f"{name}:{second}", spots_b, cells)

    def look(x, y):
        t, lean = blend(x, y, corners, slant)
        t = max(0.0, min(1.0, t))
        # The bend is zero on the border, where the neighbour decides, and far from the seam.
        t += wobble * max(-1.0, min(1.0, bend(x, y))) * (4 * t * (1 - t)) ** 2
        # Half a tile is the widest fade that still ends, flat, at the corners.
        wide = 1 + (DIAGONAL - 1) * lean
        w = smooth(0.5 - min(0.5, seam * wide), 0.5 + min(0.5, seam * wide), t)
        rise = smooth(0.5 - min(0.5, slope * wide), 0.5 + min(0.5, slope * wide), t)
        ha, ca, ga = a(x, y, marks_a)
        hb, cb, gb = b(x, y, marks_b)
        # A shallow groove where the two clays were pressed together.
        groove = max(0.0, 1 - abs(2 * w - 1)) ** 3
        color = shade(mix(ca, cb, w), 1 - 0.08 * groove)
        # The slope between two levels stays matte: a glazed slope would mirror the sky.
        level = 1 - 4 * rise * (1 - rise) if abs(hb - ha) > 0.01 else 1.0
        return ha + (hb - ha) * rise - 0.002 * groove, color, (ga + (gb - ga) * w) * level
    return look


def sheet(name, look, mat, n):
    """A square sheet of n x n cells with normals from the height field itself, so two
    pieces that meet share their border normals as well as their border points."""
    points, colors, glaze = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = -0.5 + i / n, -0.5 + j / n
            h, color, g = look(x, y)
            points.append(Vector((x, y, h)))
            colors.append(tone(color))
            glaze.append(g)
    e = 0.004
    normals = []
    for p in points:
        dx = (look(p.x + e, p.y)[0] - look(p.x - e, p.y)[0]) / (2 * e)
        dy = (look(p.x, p.y + e)[0] - look(p.x, p.y - e)[0]) / (2 * e)
        normals.append(Vector((-dx, -dy, 1)).normalized())
    faces = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i

            def apart(p, q):
                """How unlike two corners of a cell are, in level, pigment and glaze."""
                return ((40 * (points[p].z - points[q].z)) ** 2 + (glaze[p] - glaze[q]) ** 2
                        + sum((c - d) ** 2 for c, d in zip(colors[p], colors[q])))
            # A seam that runs along one diagonal of a cell is cut along it: cut across,
            # it would fold into teeth. Everywhere else the diagonals alternate, so a seam
            # at any other angle is cut the same way on both sides.
            falling, rising = apart(a, a + n + 2), apart(a + 1, a + n + 1)
            along = max(falling, rising) > 4e-3 and min(falling, rising) < 0.25 * max(falling, rising)
            if falling < rising if along else (i + j) % 2:
                faces.append((a, a + 1, a + n + 2))
                faces.append((a, a + n + 2, a + n + 1))
            else:
                faces.append((a, a + 1, a + n + 1))
                faces.append((a + 1, a + n + 2, a + n + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    attr = mesh.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    wet = mesh.attributes.new(name="_glaze", type="FLOAT", domain="POINT")
    for item, value, color, g in zip(attr.data, wet.data, colors, glaze):
        item.color = (*color, 1)
        value.value = g
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.normals_split_custom_set_from_vertices([tuple(v) for v in normals])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    mesh.materials.append(mat)
    return ob


def build_piece(node, look_for, mat):
    """The three stops of a piece; `look_for(cells)` gives its look on a sheet that fine."""
    for suffix, n in RESOLUTION.items():
        sheet(node + suffix, look_for(n), mat, n)
