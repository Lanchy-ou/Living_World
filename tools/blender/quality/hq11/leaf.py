"""Hand-folded tips and rolled leaf masses. The atlas supplies the pressed surface."""

from math import cos, sin, tau

from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapes11 import grade, loft, mix


def almond(b, base, end, r, tone, facing=(0, 0, 1)):
    """A short folded blade. The central seam catches the window light."""
    p, q = Vector(base), Vector(end)
    axis = q - p
    across = axis.cross(Vector(facing)).normalized() * r
    up = across.cross(axis).normalized() * r
    v = [
        p,
        p + axis * 0.39 - across,
        p + axis * 0.74 - 0.69 * across,
        q,
        p + axis * 0.67 + 0.87 * across,
        p + axis * 0.31 + 0.9 * across,
        p + axis * 0.47 + 0.57 * up,
        p + axis * 0.48 - 0.22 * up,
    ]
    b.solid(v, [(i, (i + 1) % 6, k) for k in (6, 7) for i in range(6)], tone, 0, "clay")


def cloud(b, centre, radii, tones, n, phase, detailed):
    x, y, z = centre
    w, d, h = radii
    bands = (
        ((0.27, -1), (0.77, -0.74), (0.974, -0.29), (1, 0.17), (0.791, 0.677), (0.345, 1))
        if detailed
        else ((0.49, -1), (1, -0.13), (0.84, 0.62), (0.33, 1))
        if n >= 7
        else ((0.51, -1), (1, 0.09), (0.46, 1))
    )
    rings = []
    first, corner = len(b.faces), len(b.corners)
    for s, t in bands:
        points = []
        for i in range(n):
            a = tau * i / n + phase
            lobe = 0.071 * cos(a * 3 + phase) + 0.056 * cos(a * 5 - 1.1 * phase)
            radius = s * (1 + lobe * (1 - abs(t) * 0.65))
            tip = t + (0.084 * sin(a * 3 + phase) + 0.063 * cos(a * 2)) * (1 - t * t)
            points.append(
                (x + w * (radius * cos(a) + t * 0.104), y + d * (radius * sin(a) + 0.04 * t), z + h * tip)
            )
        rings.append(points)
    loft(b, rings, tones[0], "stone", True)
    grade(
        b,
        first,
        corner,
        lambda p: mix(*tones, 0.37 + 0.48 * (p.z - z) / h + 0.07 * sin(16 * p.x + 13 * p.y + phase)),
    )


def sprays(b, source, radius, palette, count, start=0, orchard=False):
    """A couple of turned-over leaves along a break in each crown."""
    tree = BVHTree.FromPolygons(b.positions, b.faces[start:])
    for i in range(count):
        a = -2.38 + i * 2.399
        up = 0.18 + 0.77 * ((0.34 + 0.38 * i) % 1)
        v = Vector((cos(a), sin(a), up)).normalized()
        hit, n, _, _ = tree.ray_cast(Vector(source) + v * 2, -v)
        # Keep the picking face clear of leaf tips where fruit can appear.
        if orchard and -0.447 < hit.x < 0.411 and hit.y < -0.106 and 0.921 < hit.z < 1.58:
            continue
        across = v.cross(Vector((0, 0, 1))).normalized()
        tilt = across.cross(n).normalized()
        for j in (-1, 1):
            p = hit - n * (radius * 0.083)
            end = hit + radius * (
                across * (j * 0.66) + tilt * (0.7 if i % 2 else -0.64) + n * (0.07 if j == 1 else 0.24)
            )
            almond(b, p, end, radius * 0.27, palette[(i + j // 2) % len(palette)], n)
