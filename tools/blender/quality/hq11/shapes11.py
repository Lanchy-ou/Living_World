"""Small shared forms in tile coordinates. Source colours are sRGB like HQ-05."""

from math import cos, sin, tau

from mathutils import Matrix
from workshop import linear


def scale(b, x, y, z):
    """Call inside a local frame. Linked parts retain their unsquashed master."""
    b.transform = b.transform @ Matrix.Diagonal((x, y, z, 1))


def grade(b, first, corner, paint):
    """Tint by continuous height or position in the master, keeping the baked patch."""
    for face in b.faces[first:]:
        for i in face:
            n, _, patch, uv = b.corners[corner]
            b.corners[corner] = (n, paint(b.positions[i]), patch, uv)
            corner += 1


def mix(a, c, t):
    t = min(1, max(0, t))
    return tuple(x + (y - x) * t for x, y in zip(linear(a), linear(c), strict=True))


def loft(b, rings, tint, patch="stone", smooth=False):
    """Closed, uncrossed rings, with flat or rounded shoulders."""
    count = len(rings[0])
    last = count * (len(rings) - 1)
    faces = [tuple(range(count)), tuple(range(last, last + count))]
    for k in range(0, last, count):
        for i in range(count):
            j = (i + 1) % count
            faces.append((k + i, k + j, k + count + j, k + count + i))
    b.solid([point for ring in rings for point in ring], faces, tint, 0, patch, smooth)


def stone(b, centre, w, d, profile, tint, n, phase=0, shape=0.13, smooth=False):
    """Ridge phase follows the stone through the stops. A flat top can take a foot."""
    x, y, z = centre
    ring = []
    for i in range(n):
        a = tau * i / n
        r = 1 - shape * (0.53 - 0.23 * cos(3 * a + phase) - 0.24 * sin(5 * a + 0.61 * phase))
        ring.append((r * w * cos(a), r * d * sin(a)))
    loft(b, [[(x + s * u, y + s * v, z + h) for u, v in ring] for s, h in profile], tint, "stone", smooth)
