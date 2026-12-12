"""Library helpers on top of the props clay kit: shaped ground sheets, turned vessels,
per-point glaze and placing one sculpture inside another."""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "props"))
from clay import HI, TAU, Sculpture, knead, mix, shade, smooth, tone  # noqa: E402,F401


def glaze_since(b, start, value):
    """Set the glaze of every point added after `start`: a number or value(point)."""
    for i in range(start, len(b.points)):
        b.glaze[i] = value(b.points[i]) if callable(value) else value


def merge(into, piece, matrix):
    """Copy a finished-in-place sculpture into another under `matrix` (rotation, uniform
    scale, translation). Buried-face culling keeps working across the two."""
    offset = len(into.points)
    linear = matrix.to_3x3()
    scale = linear.median_scale
    turn = linear.normalized()
    into.points.extend(matrix @ p for p in piece.points)
    into.faces.extend(tuple(i + offset for i in f) for f in piece.faces)
    into.colors.extend(piece.colors)
    into.glaze.extend(piece.glaze)
    into.moss.extend(piece.moss)
    base = len(into.solids)
    into.owner.extend(o + base if o >= 0 else -1 for o in piece.owner)
    for centre, unspin, radii in piece.solids:
        into.solids.append((matrix @ centre, unspin @ turn.transposed(), [r * scale for r in radii]))


def placed(x, y, z=0.0, turn=0.0, scale=1.0, tilt=(0.0, 0.0)):
    """A placement matrix: tilt about X and Y (degrees), turn about Z, then move."""
    rot = (Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt[1]), 4, "Y")
           @ Matrix.Rotation(math.radians(tilt[0]), 4, "X"))
    return Matrix.Translation((x, y, z)) @ rot @ Matrix.Scale(scale, 4)


def sheet(b, outline, height, paint, *, centre=(0.0, 0.0), rings=9, segments=36, glaze=0.0, skirt=0.012):
    """A low pressed sheet over the ground around `centre`: `outline(a)` is its radius at
    angle a and `height(x, y, t)` its top at fraction t of the way to the rim. The rim folds
    down under the ground so the sheet sits in the island, not on it."""
    if HI:
        rings = round(rings * 1.25)
        segments = round(segments * 1.25)
    cx, cy = centre
    rows = []
    for j in range(rings + 1):
        t = 0.03 + 0.97 * (j / rings) ** 0.85
        row = []
        for k in range(segments):
            a = TAU * k / segments
            r = outline(a) * t
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            row.append(Vector((x, y, height(x, y, t))))
        rows.append(row)
    rim = [Vector((cx + (p.x - cx) * 1.03, cy + (p.y - cy) * 1.03, -skirt)) for p in rows[-1]]
    rows.append(rim)
    # Skinned from the rim inwards, so the faces look up.
    rows.reverse()
    start = len(b.points)
    b.rings(rows, paint, glaze=0.0 if callable(glaze) else glaze, separate_base=HI)
    if callable(glaze):
        glaze_since(b, start, glaze)


#: The pigment of the island's grass cover (`render3d/field.ts`). Every deposit of the pack
#: stands on grass or in the woods (starter-content-v0.1 §5.8).
GRASS = "8FA575"


def soft(b, outline, height, paint, *, centre=(0.0, 0.0), seed=0, rings=8, segments=28, broken=0.2, glaze=None):
    """A patch of bare ground with no edge. Towards its rim the sheet turns into the grass
    around it and then slips under the ground at a shallow angle, along a broken line, so
    there is no plate and no step. `glaze(p)` is the wetness of the bare part."""
    cx, cy = centre

    def bare(x, y):
        t = math.hypot(x - cx, y - cy) / outline(math.atan2(y - cy, x - cx))
        return smooth(0.94, 0.45, t + broken * knead(Vector((x, y, 0)), 12, seed))

    def top(x, y, t):
        share = bare(x, y)
        return -0.006 + 0.01 * smooth(0.0, 0.5, share) + height(x, y, t) * smooth(0.25, 0.9, share)

    start = len(b.points)
    sheet(b, outline, top, lambda p, n: mix(GRASS, paint(p, n), smooth(0.4, 0.95, bare(p.x, p.y))), centre=centre,
          rings=rings, segments=segments)
    if glaze:
        glaze_since(b, start, lambda p: glaze(p) * smooth(0.4, 0.95, bare(p.x, p.y)))


def turned(b, profile, paint, *, segments=24, glaze=0.0):
    """A thrown vessel: `profile` lists (radius, height) from the foot up the outside, over
    the lip and down the inside to the floor, so the mouth shows its dark inside."""
    rows = [[Vector((r * math.cos(TAU * k / segments), r * math.sin(TAU * k / segments), z))
             for k in range(segments)] for r, z in profile]
    start = len(b.points)
    b.rings(rows, paint, glaze=0.0 if callable(glaze) else glaze)
    if callable(glaze):
        glaze_since(b, start, glaze)


def blade(b, x, y, height, turn, bend, low, high, width=0.02, base=0.0):
    """A blade pinched to a point and bent outward (the props tuft blade, from `base`)."""
    path, colors = [], []
    for i in range(5):
        t = i / 4
        path.append(((x + math.cos(turn) * bend * t * t, y + math.sin(turn) * bend * t * t,
                      base + height * t - 0.012), width * (1 - 0.85 * t)))
        colors.append(mix(low, high, t))
    b.coil(path, colors, segments=5, squash=0.55)


def cord(b, path, light, dark, *, plies=2, pitch=0.03, segments=8, squash=1.0):
    """A twisted cord along (point, radius) pairs: `plies` strands wound around each other,
    one turn every `pitch` tiles, with dark grooves between them."""
    along, colors = 0.0, []
    for i, (p, _) in enumerate(path):
        if i:
            along += (Vector(p) - Vector(path[i - 1][0])).length
        row = []
        for k in range(segments):
            groove = 0.5 + 0.5 * math.cos(plies * (TAU * k / segments - TAU * along / pitch))
            row.append(mix(dark, light, smooth(0.2, 0.7, groove)))
        colors.append(row)
    b.coil(path, colors, segments=segments, squash=squash)


def arc(points, count):
    """Catmull-Rom through hand-placed points, `count` samples per span."""
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for s in range(count):
            f = s / count
            out.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                              + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    out.append(pts[-1])
    return out
