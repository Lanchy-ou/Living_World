"""Desert and wetland covers and the edges between them, as one-tile sheets of pressed clay.

The sheets, the dual grid and the border rule are the first kit's (`../biomes/ground.py`,
loaded read-only): along its border a piece shows only the plain clay of a cover or the
straight fade between its two corners, and everything that gives it its own face is pressed
in under a window that is zero, and flat, on the border. So a piece of this kit meets a
piece of the first kit without a seam wherever their corner covers agree, and the edges that
link the two kits (dune sand to beach sand, bog pool to river water...) are drawn here with
the first kit's looks for its covers.
"""

import importlib.util
import math
import random
import sys
from pathlib import Path

import catalogue
from catalogue import CLAY
from clay import mix, shade, smooth


def _biomes_ground():
    """The first kit's ground module. Its own `from catalogue import CLAY` must take the first
    kit's clay, so its catalogue stands in for this one while it loads."""
    spec = importlib.util.spec_from_file_location(
        "biomes_ground", Path(__file__).resolve().parents[1] / "biomes" / "ground.py")
    module = importlib.util.module_from_spec(spec)
    own = sys.modules["catalogue"]
    sys.modules["catalogue"] = catalogue.BIOMES
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules["catalogue"] = own
    return module


B = _biomes_ground()
TAU = math.tau
Detail, window, two_way, choose, blend, corners_of = B.Detail, B.window, B.two_way, B.choose, B.blend, B.corners_of
build_piece = B.build_piece


def rim(x, y, width=0.1):
    """Like the window, zero and flat on the border, but one over most of the piece: for a
    pattern (cracks, ripples, speckle) that should run nearly to the border and not leave a
    lattice of plain bands across a field of tiles."""
    return smooth(0.0, width, 0.5 - abs(x)) * smooth(0.0, width, 0.5 - abs(y))


def speck(x, y, seed):
    """A fixed number in -1..1 for each point: grain held at the sheet's own vertices."""
    return random.Random(f"{seed}:{round(x * 840)}:{round(y * 840)}").uniform(-1, 1)


class Net:
    """A net of polygons, as cracks in dried clay or ridges on a salt crust: seeded points on a
    jittered grid, n to a side. Calling it gives (half the distance between the nearest two
    points' cells, a number 0..1 fixed for the polygon a point is in)."""

    def __init__(self, seed, n, jitter=0.32):
        rng = random.Random(seed)
        step = 1.3 / n
        self.points = [(-0.65 + step * (i + 0.5 + rng.uniform(-jitter, jitter)),
                        -0.65 + step * (j + 0.5 + rng.uniform(-jitter, jitter)), rng.random())
                       for j in range(n) for i in range(n)]

    def __call__(self, x, y):
        near = sorted((math.hypot(x - px, y - py), tag) for px, py, tag in self.points)
        return 0.5 * (near[1][0] - near[0][0]), near[0][1]


class Marks(B.Marks):
    """The first kit's marks of a piece (two kneaded fields and a set of blotches), with the
    sheet's resolution and a net of polygons for the covers that crack."""

    def __init__(self, seed, spots, cells, net=3):
        super().__init__(seed, spots, cells)
        self.cells = cells
        self.seed = seed
        self.net = Net(f"{seed}:net", net)


def lines(distance, half, cells, fade=0.7):
    """Strength 0..1 of a line `half` tiles either side of its middle. A sheet cannot hold a
    line much narrower than a cell, so the line widens on a coarse sheet and fades with it,
    the more so the larger `fade`."""
    wide = max(half, 0.55 / cells)
    return (half / wide) ** fade * (1 - smooth(0.4 * wide, wide, distance))


# Each look gives (height, pigment, glaze) at a point for the marks of one piece. With the
# marks at zero it is the plain cover: the pigment, level and glaze of `catalogue.CLAY`.

def dune(x, y, m):
    """Deep warm sand drifted into long crests: a gentle lit windward slope, a short shaded
    lee, and wind ripples across them."""
    base, level, _ = CLAY["dune"]
    lean = 0.52
    across = x * math.cos(lean) + y * math.sin(lean) + 0.08 * m.a.raw(x, y)
    u = TAU * (across / 0.5 + 0.1 * m.b.raw(0.5 * x, 0.5 * y))
    crest = (math.sin(u) + 0.35 * math.sin(2 * u)) / 1.2
    ripple = math.sin(TAU * across / 0.24 + 1.2 * m.b.raw(x, y)) * smooth(2.6, 4.0, 0.24 * m.cells)
    edge = rim(x, y, 0.16)
    color = two_way(base, "BE8246", "E7B676", 0.6 * m.a(x, y) + 0.75 * edge * crest, 0.7)
    color = shade(color, 1 + 0.06 * edge * ripple)
    return level + edge * (0.011 * crest + 0.0012 * ripple) + 0.003 * m.b(x, y), color, 0.0


def hardpan(x, y, m):
    """Baked red-brown clay broken into plates by dark cracks; each plate a little apart in
    tone. Darker and redder than the dune sand."""
    base, level, _ = CLAY["hardpan"]
    color = two_way(base, "9A5C3A", "C08058", m.a(x, y))
    gap, tag = m.net(x, y)
    edge = rim(x, y, 0.08)
    # Cracks keep their weight at Mid; on the coarse Map sheet they would only print as dots.
    crack = edge * lines(gap, 0.022, m.cells, fade=0.25 if m.cells > 3 else 0.7)
    color = shade(color, 1 + edge * 0.14 * (tag - 0.5))
    color = mix(color, "45291B", 0.92 * crack)
    # Plates curl up a little at their rims, as drying clay does.
    curl = edge * smooth(0.12, 0.0, gap)
    return level + 0.003 * m.b(x, y) + 0.002 * curl - 0.004 * crack, color, 0.0


def gravel(x, y, m):
    """A stony plain: dark grey-brown, speckled with pebbles of many tones."""
    base, level, _ = CLAY["gravel"]
    color = two_way(base, "6C6359", "9E9384", m.a(x, y))
    grain = rim(x, y, 0.06) * speck(x, y, m.seed)
    color = shade(color, 1 + 0.2 * grain)
    stone, tag = m.spots(x, y)
    color = mix(color, choose(tag, "5A514B", "9A6E58", "B8AE9E", "6E5A4C"), 0.6 * stone)
    return level + 0.003 * m.b(x, y) + 0.003 * stone, color, 0.0


def salt(x, y, m):
    """A white salt crust in polygons with raised ridges; a faint sheen."""
    base, level, glaze = CLAY["salt"]
    color = two_way(base, "DCD3C2", "F7F4EE", m.a(x, y), 0.5)
    gap, tag = m.net(x, y)
    edge = rim(x, y, 0.08)
    ridge = edge * lines(gap, 0.022, m.cells)
    # Each polygon is a little greyer towards its middle; dust gathers along the ridges.
    hollow = edge * smooth(0.02, 0.14, gap)
    color = shade(color, 1 - 0.05 * hollow - edge * 0.04 * tag)
    color = mix(color, "C4B9A4", 0.75 * ridge)
    return level + 0.002 * m.b(x, y) + 0.005 * ridge, color, glaze * (1 - 0.7 * ridge)


def oasis(x, y, m):
    """Still green water of a desert spring."""
    base, level, glaze = CLAY["oasis"]
    color = two_way(base, "1F7F6F", "40B29A", m.a(x, y))
    glint, _ = m.spots(x, y)
    return level, mix(color, "5FB8A4", 0.2 * glint), glaze


def marsh(x, y, m):
    """Wet grass: a deep sedge green streaked with straw, with glazed puddles in its hollows."""
    base, level, _ = CLAY["marsh"]
    color = two_way(base, "4A6735", "7A9050", m.a(x, y))
    streak = window(x, y) * smooth(0.35, 0.9, abs(m.b.raw(x, y)))
    color = mix(color, "9C9358", 0.4 * streak)
    pool, _ = m.spots(x, y)
    color = mix(color, "33443A", 0.8 * pool)
    return level + 0.004 * m.b(x, y) - 0.005 * pool, color, 0.85 * pool


def mud(x, y, m):
    """Soft dark mud, wet and shining, with puddles standing in it."""
    base, level, glaze = CLAY["mud"]
    color = two_way(base, "3F3127", "66513F", m.a(x, y))
    pool, _ = m.spots(x, y)
    color = mix(color, "37352D", 0.75 * pool)
    return level + 0.005 * m.b(x, y) - 0.004 * pool, color, glaze + (1 - glaze) * pool


def bog(x, y, m):
    """A pool of dark peat water, near black with an olive cast."""
    base, level, glaze = CLAY["bog"]
    color = two_way(base, "222821", "3E4433", m.a(x, y))
    glint, _ = m.spots(x, y)
    return level, mix(color, "5D5A44", 0.3 * glint), glaze


def peat(x, y, m):
    """Dark peat under hummocks of bog moss: rust red, ochre and green."""
    base, level, _ = CLAY["peat"]
    color = two_way(base, "3D291E", "654634", m.a(x, y))
    moss, tag = m.spots(x, y)
    color = mix(color, choose(tag, "7E4732", "6C7642", "8E6A3E", "7E4732"), 0.55 * moss)
    return level + 0.004 * m.b(x, y) + 0.005 * moss, color, 0.0


def reedbed(x, y, m):
    """Straw of last year's reeds laid over wet ground, dark water showing between."""
    base, level, _ = CLAY["reedbed"]
    color = two_way(base, "8B7B4C", "C4B07A", m.a(x, y))
    laid = rim(x, y) * math.sin(TAU * (x * 0.8 - y * 0.6) / 0.26 + 2.5 * m.b.raw(x, y)) * smooth(2.6, 4.0, 0.26 * m.cells)
    color = shade(color, 1 + 0.1 * laid)
    gap, _ = m.spots(x, y)
    color = mix(color, "4F5038", 0.7 * gap)
    return level + 0.003 * m.b(x, y) - 0.004 * gap, color, 0.6 * gap


#: Cover looks with their blotches (count, smallest and largest radius in tiles) and the
#: polygons a side of their net. The first kit's looks join them for the linked covers.
LOOKS = {
    "dune": (dune, (0, 0.1, 0.12), 3), "hardpan": (hardpan, (0, 0.1, 0.12), 3),
    "gravel": (gravel, (5, 0.07, 0.11), 3), "salt": (salt, (0, 0.1, 0.12), 3),
    "oasis": (oasis, (2, 0.11, 0.16), 3),
    "marsh": (marsh, (3, 0.08, 0.13), 3), "mud": (mud, (3, 0.09, 0.15), 3),
    "bog": (bog, (2, 0.1, 0.15), 3), "peat": (peat, (6, 0.07, 0.11), 3),
    "reedbed": (reedbed, (3, 0.06, 0.1), 3),
}
for _cover in catalogue.LINKED:
    LOOKS[_cover] = (*B.COVERS[_cover], 3)

#: How a pair meets: (half width of the pigment seam, half width of the slope, wobble), as in
#: the first kit. Water meets with a narrow seam and a long slope; sand and grass blend wide.
MEETING = {
    ("dune", "hardpan"): (0.12, 0.25, 0.2), ("dune", "gravel"): (0.12, 0.25, 0.2), ("dune", "salt"): (0.1, 0.25, 0.2),
    ("dune", "oasis"): (0.07, 0.32, 0.16), ("hardpan", "gravel"): (0.1, 0.22, 0.18), ("hardpan", "salt"): (0.08, 0.2, 0.18),
    ("hardpan", "oasis"): (0.06, 0.32, 0.15), ("gravel", "salt"): (0.08, 0.2, 0.18), ("gravel", "oasis"): (0.06, 0.32, 0.15),
    ("salt", "oasis"): (0.06, 0.32, 0.15),
    ("marsh", "mud"): (0.1, 0.25, 0.2), ("marsh", "bog"): (0.06, 0.3, 0.16), ("marsh", "peat"): (0.14, 0.25, 0.2),
    ("marsh", "reedbed"): (0.16, 0.28, 0.2), ("mud", "bog"): (0.06, 0.3, 0.15), ("mud", "peat"): (0.1, 0.22, 0.18),
    ("mud", "reedbed"): (0.12, 0.25, 0.2), ("bog", "peat"): (0.05, 0.3, 0.15), ("bog", "reedbed"): (0.08, 0.3, 0.18),
    ("peat", "reedbed"): (0.12, 0.25, 0.2),
    ("dune", "sand"): (0.16, 0.3, 0.2), ("dune", "grass"): (0.08, 0.25, 0.18), ("hardpan", "earth"): (0.14, 0.25, 0.2),
    ("oasis", "water"): (0.12, 0.3, 0.16), ("oasis", "bank"): (0.05, 0.3, 0.14),
    ("marsh", "grass"): (0.14, 0.28, 0.2), ("marsh", "forest"): (0.12, 0.25, 0.2), ("mud", "bank"): (0.1, 0.25, 0.18),
    ("bog", "water"): (0.12, 0.3, 0.16), ("bog", "bank"): (0.05, 0.3, 0.14),
}


def marks(seed, cover, cells):
    _, spots, net = LOOKS[cover]
    return Marks(seed, spots, cells, net)


def swatch(cover, variant, cells):
    """The look of a swatch variant on a sheet of `cells` cells a side:
    (x, y) -> (height, pigment, glaze)."""
    look = LOOKS[cover][0]
    m = marks(f"{cover}:{variant}", cover, cells)
    return lambda x, y: look(x, y, m)


def edge(first, second, mask, slant, variant, cells):
    """The look of an edge piece: the first kit's `edge` line for line, over the covers and
    meetings of both kits, so a seam is cut and faded exactly as there."""
    seam, slope, wobble = MEETING[(first, second)]
    seam, slope = max(seam, 1.0 / cells), max(slope, 1.4 / cells)
    name = f"{first}-{second}:{mask}{f'/{slant}' if slant else ''}:{variant}"
    bend = Detail(f"{name}:seam", count=4, reach=1.7)
    corners = corners_of(mask)
    a, b = LOOKS[first][0], LOOKS[second][0]
    marks_a, marks_b = marks(f"{name}:{first}", first, cells), marks(f"{name}:{second}", second, cells)

    def look(x, y):
        t, lean = blend(x, y, corners, slant)
        t = max(0.0, min(1.0, t))
        t += wobble * max(-1.0, min(1.0, bend(x, y))) * (4 * t * (1 - t)) ** 2
        wide = 1 + (B.DIAGONAL - 1) * lean
        w = smooth(0.5 - min(0.5, seam * wide), 0.5 + min(0.5, seam * wide), t)
        rise = smooth(0.5 - min(0.5, slope * wide), 0.5 + min(0.5, slope * wide), t)
        ha, ca, ga = a(x, y, marks_a)
        hb, cb, gb = b(x, y, marks_b)
        groove = max(0.0, 1 - abs(2 * w - 1)) ** 3
        color = shade(mix(ca, cb, w), 1 - 0.08 * groove)
        level = 1 - 4 * rise * (1 - rise) if abs(hb - ha) > 0.01 else 1.0
        return ha + (hb - ha) * rise - 0.002 * groove, color, (ga + (gb - ga) * w) * level
    return look
