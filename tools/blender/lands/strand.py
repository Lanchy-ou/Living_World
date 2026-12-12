"""Decorative shore scatter, from hand-sized flutes and salt marks to broad Map silhouettes."""

from math import cos, sin, tau

from clay import UP, Sculpture, mix, shade
from coast import flatten
from mathutils import Vector


def barnacle(s, point, normal, size, n):
    """Roll the chalk lip inwards over a dark centre."""
    u = normal.orthogonal().normalized()
    v = normal.cross(u)
    rows = []
    for z, r in [(-0.46, 1.12), (0.58, 0.87), (0.77, 0.50), (0.36, 0.28)]:
        ring = []
        for i in range(n):
            a = tau * i / n
            edge = u * cos(a) + v * sin(a)
            ring.append(point + size * (edge * r + normal * (z + 0.12 * sin(2 * a))))
        rows.append(ring)
    s.rings(rows, ["B78D61", "FFE7BA", "FFF4CC", "715343"], glaze=0.14)


def reef(stop):
    """Three tilted shelves, each with one pale seam just above the sea stain."""
    s = Sculpture()
    profile = [
        (0, 0.95, "183847"),
        (0.14, 1.0, "1F505A"),
        (0.22, 0.94, "36777B"),
        (0.26, 0.94, "7CA5A1"),
        (0.33, 0.98, "27384E"),
        (0.55, 0.91, "35445C"),
        (0.61, 0.84, "81939A"),
        (0.65, 0.88, "23354C"),
        (0.83, 0.89, "34465E"),
        (0.96, 0.78, "6A7E93"),
        (1.00, 0.51, "53687C"),
    ]
    levels = {"": range(11), "_mid": (0, 3, 4, 8, 10), "_map": (0, 9)}[stop]
    n = {"": 11, "_mid": 7, "_map": 4}[stop]
    for rock, (cx, cy, rx, ry, height) in enumerate(
        [
            (-0.116, 0.066, 0.297, 0.258, 0.422),
            (0.236, -0.023, 0.193, 0.217, 0.274),
            (-0.072, -0.215, 0.214, 0.136, 0.160),
        ]
    ):
        rows, colors = [], []
        for level in levels:
            z, radius, color = profile[level]
            ring, pigment = [], []
            for i in range(n):
                a = tau * i / n + 0.34 * rock + 0.19
                r = radius * (1 + 0.08 * sin(3 * a + rock) + 0.05 * sin(5 * a + z))
                x = rx * r * flatten(cos(a))
                y = ry * r * flatten(sin(a))
                tilt = 0.22 * x + 0.11 * y + 0.011 * sin(3 * a)
                ring.append(Vector((cx + x - 0.047 * z, cy + y + 0.16 * x, z * (height + tilt))))
                pigment.append(shade(color, 1.0 + 0.14 * sin(4 * a + rock)))
            rows.append(ring)
            colors.append(pigment)
        start = len(s.points)
        s.rings(rows, colors)
        wet = n * min(3, len(rows) - 1)
        s.glaze[start : start + wet] = [0.47] * wet
        # Each chalk mark starts on a shelf vertex so it follows the simplified slope.
        if rock < 2 and stop != "_map":
            k = round((0.82 - rock * 0.11) * n)
            marks = [(k, 0.040)] if stop else [(k, 0.039), (k + 1, 0.027), (k - 1, 0.020)]
            for i, size in marks:
                p = rows[-2][i % n]
                outward = Vector((p.x - cx, p.y - cy, 0.2)).normalized()
                barnacle(s, p, outward, size, 5 if stop else 6)
    return s


def plume(s, base, direction, height, stop):
    """Three swept tufts of chaff along the same curved stem."""
    wind = direction.normalized()
    across = Vector((-wind.y, wind.x, 0)).normalized()
    other = wind.cross(across)
    rings, pigment = [], []
    n = 5 if stop else 6
    widths = (
        [0.009, 0.036, 0.043, 0.028, 0.004]
        if stop
        else [0.008, 0.032, 0.028, 0.041, 0.032, 0.044, 0.028, 0.033, 0.020, 0.016, 0.003]
    )
    for j, width in enumerate(widths):
        t = j / (len(widths) - 1)
        p = base + wind * (height * t - 0.014) + Vector((0.044 * t * t, 0, -0.023 * t * t))
        ring, colors = [], []
        for k in range(n):
            a = tau * k / n + 0.37 * j
            tuft = across * cos(a) + other * sin(a)
            point = p + width * (tuft + wind * (0.37 if k % 2 else 0))
            ring.append(point)
            colors.append(mix("BE843C", "FFF0B5", min(1, 0.2 + t * 0.75 + 0.12 * (k % 2))))
        rings.append(ring)
        pigment.append(colors)
    s.rings(rings, pigment)


def marram(stop):
    """Ochre stalks and folded sage leaves, all combed towards the same wind."""
    s = Sculpture()
    count, bands, sides = {"": (12, 6, 5), "_mid": (7, 4, 4), "_map": (4, 2, 3)}[stop]
    heads = {"": 3, "_mid": 2, "_map": 0}[stop]
    for k in range(count):
        a = k * 2.4 + 0.33
        root = Vector((-0.114 + 0.109 * cos(a), 0.124 * sin(a), 0))
        swing = Vector((0.19 + 0.17 * cos(a), 0.19 * sin(a), 0))
        height = 0.26 + 0.12 * (0.5 + 0.5 * sin(3.5 * k + 0.7))
        stalk = k < heads
        if stalk:
            swing = Vector((0.17 + 0.02 * k, 0.076 * sin(a), 0))
            height = (0.48, 0.424, 0.367)[k]
        rings, colors, centers = [], [], []
        for j in range(bands):
            t = j / (bands - 1)
            p = root + swing * (t * t) + UP * (height * t * (1 if stalk else 1.72 - 0.82 * t))
            w = 0.015 if stalk else 0.053 * (1 - 0.88 * t**2)
            if stop == "_map":
                p = root + swing * t + UP * (t * height * 1.54)
                w = 0.105 - t * 0.052
            centers.append(p)
            ring, shades = [], []
            for i in range(sides):
                angle = tau * i / sides + a + 0.28 * t
                ring.append(p + Vector((0.56 * w * cos(angle), w * sin(angle), 0)))
                leaf = ("96AC67", "E8C569", "91A765", "D09F4A")[k % 4]
                tone = mix("655C2C", "FCD58D" if stalk else leaf, min(1, t * 1.8))
                shades.append(mix(tone, "FFE8AA", 0.35 * t * t + 0.09 * cos(angle) ** 2))
            rings.append(ring)
            colors.append(shades)
        s.rings(rings, colors)
        if stalk:
            plume(s, centers[-1], centers[-1] - centers[-2], 0.206 - 0.012 * k, stop)
    return s


def shells(stop):
    """Rounded scallops with the same flutes pressed into the rim and painted into the fan."""
    s = Sculpture()
    # Each cross-section runs across the crown from left to right and returns
    # under the shell. The narrow first section is the hinge.
    ribs, bands = {"": (12, 7), "_mid": (6, 4), "_map": (2, 2)}[stop]
    for x, y, length, angle, hinge, lip in [
        (-0.19, -0.11, 0.33, 0.39, "BB5950", "FFD7B0"),
        (0.17, 0.03, 0.244, -1.14, "987899", "FFE8DA"),
        (0.018, -0.24, 0.194, 2.70, "C87B4E", "FFF1C3"),
    ]:
        path = Vector((-sin(angle), cos(angle), 0))
        side = Vector((cos(angle), sin(angle), 0))
        origin = Vector((x, y, 0))
        rows, pigment = [], []
        for j in range(bands):
            t = j / (bands - 1)
            ring, colors = [], []
            for i in range(ribs + 1):
                u = 1 - 2 * i / ribs
                ripple = i % 2
                width = 0.13 + 0.46 * t**0.72
                sweep = t * (1.0 - 0.25 * u * u - 0.043 * ripple)
                crown = 0.059 + (1 - u * u) * (0.076 + 0.226 * sin(t * 2.86))
                crown += (0.08 if stop == "_map" else 0.046 * (1 - ripple)) * t
                pos = path * sweep + side * (u * width) + UP * crown
                ring.append(origin + pos * length)
                paint = mix(hinge, lip, 0.14 + 0.77 * t * t)
                colors.append(shade(paint, 0.72 if ripple else 1.11))
            # A broad flat underside touches the sand; the rim curls up just above it.
            for u in [-0.56, 0.56] if not stop else [0]:
                ring.append(origin + length * (path * t * 0.84 + side * u * width))
                colors.append(hinge)
            rows.append(ring[::-1])
            pigment.append(colors[::-1])
        s.rings(rows, pigment, glaze=0.32)
    chips = [
        (-0.28, -0.222, 0.062, "8196A0"),
        (0.286, -0.175, 0.073, "7B8886"),
        (0.247, 0.221, 0.047, "D29B70"),
        (-0.153, 0.303, 0.052, "8A7374"),
        (0.366, -0.063, 0.032, "EACAAA"),
    ]
    for cx, cy, r, color in chips[: {"": 5, "_mid": 3, "_map": 0}[stop]]:
        s.pellet(
            (cx, cy, 0.28 * r),
            (r, 0.74 * r, 0.58 * r),
            color,
            bands=2 if stop else 4,
            segments=5 if stop else 7,
            glaze=0.24,
            lobes=3,
            pinch=0.12,
            floor=0,
        )
    return s


SCULPTS = {"reef": reef, "marram": marram, "shells": shells}
