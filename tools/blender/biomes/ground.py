"""Ground covers and the edges between them, as one-tile sheets of pressed clay.

A piece is a square sheet from -0.5 to 0.5 in x and y (Blender frame, north is +y), centred
on a corner of the world's tiles. Everything a neighbour can see is a function of where a
point lies in the world, not of the piece: the slow pigment and height fields of each cover
repeat once per tile and do not change under a quarter turn, so a swatch beside an edge
piece, or an edge piece turned four ways, meets its neighbours without a seam. What makes
one variant differ from another is pressed in under a window that is zero, and flat, along
the border.
"""

import math
import random

import bpy
from mathutils import Vector

from clay import mix, shade, smooth, tone

TAU = math.tau
#: Grid cells along a side at each stop: 2 * n * n triangles (392, 98 and 18).
RESOLUTION = {"": 14, "_mid": 7, "_map": 3}


class Waves:
    """A smooth field in about -1..1 made of plane waves with whole-number frequencies, so
    it repeats once per tile. `turned` sums it over the four quarter turns about a tile
    corner, so it reads the same in a piece turned by any whole number of quarters."""

    def __init__(self, seed, count=6, reach=3, turned=True):
        rng = random.Random(seed)
        self.terms = []
        while len(self.terms) < count:
            kx, ky = rng.randint(-reach, reach), rng.randint(-reach, reach)
            if kx or ky:
                self.terms.append((kx, ky, rng.uniform(0, TAU)))
        self.turns = 4 if turned else 1
        self.scale = 1.5 / math.sqrt(count * self.turns)

    def __call__(self, x, y):
        total = 0.0
        for _ in range(self.turns):
            total += sum(math.cos(TAU * (kx * x + ky * y) + phase) for kx, ky, phase in self.terms)
            x, y = -y, x
        return total * self.scale


class Detail:
    """Variant detail: free waves (not periodic) under a window that vanishes, with its
    slope, on the border of the piece."""

    def __init__(self, seed, count=5, reach=2.6):
        rng = random.Random(seed)
        self.terms = [(rng.uniform(-reach, reach), rng.uniform(-reach, reach), rng.uniform(0, TAU))
                      for _ in range(count)]
        self.scale = 1.5 / math.sqrt(count)

    def __call__(self, x, y):
        window = (math.cos(math.pi * x) * math.cos(math.pi * y)) ** 2
        return window * self.scale * sum(math.cos(TAU * (kx * x + ky * y) + p) for kx, ky, p in self.terms)


def window(x, y):
    return (math.cos(math.pi * x) * math.cos(math.pi * y)) ** 2


class Cover:
    """One cover's look: `look(x, y, detail)` gives (height, linear pigment, glaze)."""

    def __init__(self, name, look):
        self.name = name
        self.look = look


def _waves(name, *salts, **kw):
    return [Waves(f"{name}:{salt}", **kw) for salt in salts]


def grass_look(name="grass", low="7E9966", high="9CB17D", lush="6F8C58", dry="B2B57D"):
    w1, w2, w3, w4 = _waves(name, 1, 2, 3, 4)

    def look(x, y, d):
        tint = 0.5 + 0.42 * w2(x, y)
        color = mix(low, high, tint)
        color = mix(color, lush, 0.5 * smooth(0.2, 0.7, w3(x, y) + d))
        color = mix(color, dry, 0.45 * smooth(0.35, 0.8, w4(x, y) - d))
        return 0.004 * w1(x, y) + 0.004 * d, shade(color, 1 + 0.04 * w1(x, y)), 0.0
    return look


def meadow_look():
    base = grass_look("meadow", low="93AA6D", high="AFBC7C", lush="86A260", dry="C2C182")
    w5, w6, w7 = _waves("meadow-flowers", 5, 6, 7, reach=4)

    def look(x, y, d):
        h, color, g = base(x, y, d)
        bloom = smooth(0.42, 0.75, w5(x, y) + 0.4 * d)
        petal = "F1E6CB" if w6(x, y) > 0.1 else ("E7C45A" if w7(x, y) > -0.2 else "D9A0AE")
        return h, mix(color, petal, 0.7 * bloom), g
    return look


def forest_look():
    w1, w2, w3, w4 = _waves("forest", 1, 2, 3, 4, reach=4)

    def look(x, y, d):
        color = mix("575A3A", "6E6B45", 0.5 + 0.45 * w2(x, y))
        color = mix(color, "8A6C45", 0.55 * smooth(0.3, 0.75, w3(x, y) + 0.5 * d))  # fallen leaves
        color = mix(color, "5E7342", 0.5 * smooth(0.35, 0.8, w4(x, y) - 0.5 * d))  # moss
        return 0.006 + 0.007 * w1(x, y) + 0.006 * d, color, 0.0
    return look


def earth_look():
    w1, w2, w3 = _waves("earth", 1, 2, 3, reach=4)

    def look(x, y, d):
        color = mix("8F7155", "AC8C69", 0.5 + 0.45 * w2(x, y))
        color = mix(color, "7A5F48", 0.5 * smooth(0.4, 0.8, w3(x, y) + 0.6 * d))
        return -0.004 + 0.006 * w1(x, y) + 0.005 * d, color, 0.0
    return look


def bank_look():
    w1, w2, w3 = _waves("bank", 1, 2, 3, reach=5)

    def look(x, y, d):
        color = mix("6E604B", "86765E", 0.5 + 0.45 * w2(x, y))
        pebble = smooth(0.45, 0.7, w3(x, y) + 0.5 * d)
        color = mix(color, "A9A397", 0.75 * pebble)
        return -0.03 + 0.004 * w1(x, y) + 0.004 * pebble, color, 0.3 * (1 - pebble)
    return look


def water_look(name="water", deep="2C7684", light="4196A0"):
    w1, w2 = _waves(name, 1, 2)

    def look(x, y, d):
        return -0.075, mix(deep, light, 0.5 + 0.4 * w1(x, y) + 0.2 * d), 1.0
    return look


def shallows_look():
    w1, w2 = _waves("shallows", 1, 2, reach=4)

    def look(x, y, d):
        color = mix("4FAFB0", "86CFC5", 0.5 + 0.4 * w1(x, y) + 0.3 * d)
        color = mix(color, "C4E6D8", 0.5 * smooth(0.5, 0.8, w2(x, y)))  # light on sand ripples
        return -0.05, color, 1.0
    return look


def sand_look():
    w1, w2 = _waves("sand", 1, 2)

    def look(x, y, d):
        ripple = math.sin(TAU * (3 * x + y) + 2.0 * w1(x, y))
        color = mix("D8BE94", "EAD3AA", 0.5 + 0.3 * w2(x, y) + 0.2 * ripple + 0.3 * d)
        return -0.006 + 0.0025 * ripple, color, 0.0
    return look


def snow_look():
    w1, w2, w3 = _waves("snow", 1, 2, 3)

    def look(x, y, d):
        drift = w1(x, y) + 0.6 * d
        color = mix("D3DEEA", "F3F5F6", smooth(-0.8, 0.6, drift + 0.3 * w2(x, y)))
        color = mix(color, "FFFDF8", 0.4 * smooth(0.5, 0.9, w3(x, y)))
        return 0.03 + 0.014 * drift, color, 0.0
    return look


def packed_look():
    w1, w2, w3 = _waves("packed", 1, 2, 3, reach=4)

    def look(x, y, d):
        color = mix("C3C4BE", "DADBD6", 0.5 + 0.45 * w2(x, y))
        color = mix(color, "AFA595", 0.5 * smooth(0.35, 0.75, w3(x, y) + 0.5 * d))  # trodden earth
        return 0.014 + 0.004 * w1(x, y), color, 0.1
    return look


def ice_look():
    w1, w2 = _waves("ice", 1, 2, reach=4)

    def look(x, y, d):
        color = mix("98C1D2", "C4E0EA", 0.5 + 0.45 * w1(x, y) + 0.3 * d)
        crack = 1 - smooth(0.0, 0.07, abs(w2(x, y)))
        return 0.004, mix(color, "EAF4F7", 0.7 * crack), 0.8 * (1 - 0.6 * crack)
    return look


def frozen_look():
    w1, w2, w3 = _waves("frozen", 1, 2, 3, reach=4)

    def look(x, y, d):
        color = mix("7C7465", "958B78", 0.5 + 0.45 * w2(x, y))
        frost = smooth(0.15, 0.6, w3(x, y) + 0.5 * d)
        return 0.003 + 0.005 * w1(x, y), mix(color, "C8CBC8", 0.75 * frost), 0.0
    return look


COVERS = {
    "grass": grass_look(), "meadow": meadow_look(), "forest": forest_look(), "earth": earth_look(),
    "water": water_look(), "bank": bank_look(), "shallows": shallows_look(), "sand": sand_look(),
    "snow": snow_look(), "packed": packed_look(), "ice": ice_look(), "frozen": frozen_look(),
}

#: How a pair meets: (half width of the pigment seam, half width of the slope, wobble).
#: Wobble bends the seam like a hand-cut edge; a wide seam is a soft fade.
MEETING = {
    ("grass", "meadow"): (0.2, 0.3, 0.42), ("grass", "forest"): (0.12, 0.25, 0.36),
    ("grass", "earth"): (0.08, 0.2, 0.34), ("grass", "bank"): (0.08, 0.32, 0.3),
    ("bank", "water"): (0.06, 0.3, 0.26), ("grass", "sand"): (0.1, 0.25, 0.34),
    ("sand", "shallows"): (0.1, 0.35, 0.3), ("snow", "packed"): (0.1, 0.25, 0.3),
    ("snow", "ice"): (0.06, 0.3, 0.28), ("snow", "frozen"): (0.14, 0.25, 0.42),
    ("grass", "snow"): (0.12, 0.28, 0.48), ("snow", "water"): (0.06, 0.3, 0.26),
}


def corners_of(mask):
    """Second-cover share at the corners NW, NE, SE, SW."""
    return [float(mask >> i & 1) for i in range(4)]


def blend(x, y, corners):
    """Bilinear share of the second cover; u runs west to east and v north to south."""
    u, v = x + 0.5, 0.5 - y
    nw, ne, se, sw = corners
    return nw * (1 - u) * (1 - v) + ne * u * (1 - v) + se * u * v + sw * (1 - u) * v


def swatch(cover, variant):
    """The look function of a swatch variant: (x, y) -> (height, pigment, glaze)."""
    look = COVERS[cover]
    detail = Detail(f"{cover}:{variant}") if variant != "a" else (lambda x, y: 0.0)
    return lambda x, y: look(x, y, 0.8 * detail(x, y))


def edge(first, second, mask, variant):
    seam, slope, wobble = MEETING[(first, second)]
    bend = Waves(f"{first}-{second}:seam", count=5, reach=2)
    detail = Detail(f"{first}-{second}:{mask}:{variant}", count=4, reach=1.8)
    corners = corners_of(mask)
    a, b = COVERS[first], COVERS[second]

    def look(x, y):
        t = blend(x, y, corners)
        t += wobble * (bend(x, y) + 0.8 * detail(x, y)) * 4 * t * (1 - t)
        w = smooth(0.5 - seam, 0.5 + seam, t)
        rise = smooth(0.5 - slope, 0.5 + slope, t)
        ha, ca, ga = a(x, y, 0.0)
        hb, cb, gb = b(x, y, 0.0)
        # A shallow groove where the two clays were pressed together.
        groove = max(0.0, 1 - abs(2 * w - 1)) ** 3
        color = shade(mix(ca, cb, w), 1 - 0.08 * groove)
        return ha + (hb - ha) * rise - 0.002 * groove, color, ga + (gb - ga) * w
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
            faces.append((a, a + 1, a + n + 2))
            faces.append((a, a + n + 2, a + n + 1))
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


def build_piece(node, look, mat):
    for suffix, n in RESOLUTION.items():
        sheet(node + suffix, look, mat, n)
