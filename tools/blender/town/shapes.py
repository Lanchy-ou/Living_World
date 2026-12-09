"""Town kit helpers on top of the props clay kit: the tile-grid measures every module shares,
gridded surfaces, rounded beams, boxes and noise that repeats once per tile, so two modules
laid side by side meet without a seam in shape or pigment.

Blender axes: X along a wall, Y into the building (a module's outer face is at y = 0 and
faces -Y, towards the map camera), Z up. One tile is one unit."""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / name) for name in ("props", "library")]
from clay import TAU, Sculpture, mix, shade, smooth, tone  # noqa: E402,F401
from kit import merge, placed  # noqa: E402,F401  (library helpers)

#: Height of one storey, ground to wall plate. A resident is 1.0 tall.
STOREY = 1.5
#: Stone courses per storey; openings start and stop on course lines.
COURSES = 8
COURSE = STOREY / COURSES
#: Wall thickness. The outer face lies on the footprint's edge; the wall stands inside it.
WALL = 0.14
#: A doorway: clear width and height. A resident is 0.5 wide, 0.32 deep and 1.0 tall.
DOOR_WIDTH = 0.62
DOOR_HEIGHT = 7 * COURSE
#: A window: clear width, sill and head (course lines 3 and 6).
WINDOW_WIDTH = 0.42
WINDOW_SILL = 3 * COURSE
WINDOW_HEAD = 6 * COURSE
#: Roof pitch is 45 degrees for every roof, so the rise is half the span.
PITCH = 1.0


def wrap(p, scale, seed=0.0):
    """Smooth noise in -1..1 that repeats every tile along X: the modules of one wall carry
    the same pigment at their shared edge."""
    r = scale / TAU
    a = TAU * p.x
    return noise.noise(Vector((r * math.cos(a) + seed, r * math.sin(a) - seed, p.z * scale + 0.37 * p.y * scale)))


def add_point(b, p, color, glaze=0.0):
    b.points.append(Vector(p))
    b.colors.append(tone(color))
    b.glaze.append(glaze)
    b.moss.append(0.0)
    b.owner.append(-1)
    return len(b.points) - 1


def grid(b, us, vs, at, paint, *, skip=None, glaze=0.0):
    """A surface over the grid `us` x `vs`: `at(u, v)` places a point, `paint(p, u, v)` colours
    it. Faces wind so their normal is d(at)/du x d(at)/dv. `skip(i, j)` drops cell (i, j)."""
    base = len(b.points)
    for v in vs:
        for u in us:
            p = Vector(at(u, v))
            add_point(b, p, paint(p, u, v), glaze(p) if callable(glaze) else glaze)
    n = len(us)
    for j in range(len(vs) - 1):
        for i in range(n - 1):
            if skip and skip(i, j):
                continue
            a = base + j * n + i
            b.faces.append((a, a + 1, a + n + 1, a + n))


def quad(b, corners, paint, glaze=0.0):
    """One flat face through four corners, wound counter-clockwise seen from its front."""
    grid(b, (0, 1), (0, 1), lambda u, v: corners[[0, 1, 3, 2][2 * v + u]], paint, glaze=glaze)


def rounded(w, d, r, steps=2):
    """A rounded rectangle w x d (centred) as a loop of points, counter-clockwise."""
    r = min(r, w / 2 - 1e-4, d / 2 - 1e-4)
    loop = []
    for cx, cy, start in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90),
                          (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for s in range(steps + 1):
            a = math.radians(start + 90 * s / steps)
            loop.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return loop


def beam(b, path, w, d, paint, *, r=0.018, steps=1, caps=False, up=Vector((0, 0, 1)), glaze=0.0):
    """A squared timber along `path` (points), `w` by `d` across. For a horizontal beam
    along X, `w` is its depth in Y and `d` its height; for a post (along Z), `w` is its width
    in X and `d` its depth in Y; for a brace in a wall, `w` is its depth in Y. Its arrises
    are rounded like pressed clay. Open ends meet the next module flush; `caps` closes them."""
    points = [Vector(p) for p in path]
    loop = rounded(w, d, r, steps)
    rows = []
    for i, p in enumerate(points):
        ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        side = ahead.cross(up)
        if side.length < 1e-6:
            side = ahead.cross(Vector((0, 1, 0)))
        side.normalize()
        other = ahead.cross(side)
        rows.append([p + side * x + other * y for x, y in loop])
    start = len(b.points)
    b.rings(rows, paint, closed=caps)
    for i in range(start, len(b.points)):
        b.glaze[i] = glaze


def block(b, x0, x1, y0, y1, z0, z1, paint, *, r=0.012, steps=1, bottom=False):
    """A rounded box standing on its base: a ring around Z skinned from z0 to z1, with a top
    cap and, if `bottom`, a bottom cap."""
    loop = rounded(x1 - x0, y1 - y0, r, steps)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rows = [[(cx + x, cy + y, z) for x, y in loop] for z in (z0, z1)]
    offset = len(b.points)
    b.rings(rows, paint, closed=False)
    n = len(loop)
    last = offset + n
    b.faces.append(tuple(range(last, last + n)))
    if bottom:
        b.faces.append(tuple(reversed(range(offset, offset + n))))


def lift(b, dz):
    """Move every point of a sculpture up by `dz`."""
    for p in b.points:
        p.z += dz


def floor_of(b):
    return min(p.z for p in b.points)
