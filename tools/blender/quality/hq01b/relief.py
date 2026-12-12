"""Bake a sculpt patch directly in its shared high and low UV chart."""

import math

import numpy as np


def _visibility(h, u, v, du, dv):
    """Diffuse visibility within a patch. Sample 16 azimuths out to 0.16 tile."""
    directions = [(1, 0), (2, 1), (1, 1), (1, 2), (0, 1), (-1, 2), (-1, 1), (-2, 1)]
    angles = [math.atan2(y * dv, x * du) for x, y in directions]
    # Opposite rays share the same differences. Weight by angular coverage
    # because both the texel aspect and the spacing of the rays can vary.
    angles = [angles[-1] - math.pi, *angles, math.pi]
    visible = np.zeros_like(h)
    full = np.zeros_like(h)
    for i, (x, y) in enumerate(directions):
        step = math.hypot(x * du, y * dv)
        s = u * (x * du / step) + v * (y * dv / step)
        lo, hi = s.copy(), s.copy()
        k = 1
        while k * step <= 0.16 and k * abs(x) < h.shape[1] and k * y < h.shape[0]:
            # Crop each ray at the chart boundary. The same slope is a
            # potential horizon at the tail and a reverse horizon at the head.
            dx, dy = k * x, k * y
            a = (slice(0, h.shape[0] - dy), slice(max(-dx, 0), h.shape[1] - max(dx, 0)))
            b = (slice(dy, None), slice(max(dx, 0), h.shape[1] - max(-dx, 0)))
            slope = (h[b] - h[a]) / (k * step)
            np.maximum(hi[a], slope, out=hi[a])
            np.minimum(lo[b], slope, out=lo[b])
            k += max(1, k // 4)

        # Integrate (sin e - s cos e) cos e from the horizon elevation e
        # to the zenith on both sides. The normal length and factors of two
        # cancel when divided by the same integral on an unobstructed plane.
        weight = angles[i + 2] - angles[i]
        visible += weight * (
            (1 + s * hi) / (1 + hi * hi)
            + (1 + s * lo) / (1 + lo * lo)
            + s * (np.arctan(hi) + np.arctan(lo))
        )
        full += weight * 2 * (1 + s * np.arctan(s))
    return np.clip(visible / full, 0, 1)


def bake(height, width, length, low):
    """Return tangent XYZ, diffuse visibility and signed convexity per vertex.

    Columns advance along +U, rows along +V. The first and last samples span
    the entire width and length in tiles. Supply low heights at these same UVs
    or None for a flat receiver. Map XYZ from [-1, 1] to [0, 1] for glTF.
    """
    h = np.asarray(height, dtype=np.float32)
    du, dv = width / (h.shape[1] - 1), length / (h.shape[0] - 1)
    v, u = np.gradient(h, dv, du)
    ao = _visibility(h, u, v, du, dv)

    z = 1 / np.sqrt(1 + u * u + v * v)
    x, y = -u * z, -v * z
    # Divergence of the projected unit normal in texels. Soften the edge
    # signal for pigment placement without blurring the normal map.
    edge = np.gradient(x, axis=1) + np.gradient(y, axis=0)
    padded = np.pad(edge, 1, mode="edge")
    rows = (padded[2:] + 2 * padded[1:-1] + padded[:-2]) * 0.25
    curvature = np.clip((rows[:, 2:] + 2 * rows[:, 1:-1] + rows[:, :-2]) * 0.25, -1, 1)
    if low is not None:
        # Project into the retopology frame: T along (1, 0, p), N along
        # (-p, -q, 1), B = N cross T. Subtracting slopes alone would
        # exaggerate small tool marks on the steep faces of the clay.
        q, p = np.gradient(np.asarray(low, dtype=np.float32), dv, du)
        t = np.sqrt(1 + p * p)
        n = np.sqrt(1 + p * p + q * q)
        x, y, z = (
            (x + p * z) / t,
            ((1 + p * p) * y + q * (z - p * x)) / (n * t),
            (z - p * x - q * y) / n,
        )
    return np.stack((x, y, z), axis=-1), ao, curvature


if __name__ == "__main__":
    v, u = np.mgrid[-16:17, -32:33].astype(np.float32)
    u /= 256
    v /= 128
    plane = 2 * u - v
    normal, ao, edge = bake(plane, 0.25, 0.25, plane)
    np.testing.assert_allclose(normal, np.broadcast_to([0, 0, 1], normal.shape), atol=1e-6)
    np.testing.assert_allclose(ao, 1, atol=1e-6)
    np.testing.assert_allclose(edge, 0)
    normal, _, _ = bake(plane, 0.25, 0.25, None)
    np.testing.assert_allclose(normal[0, 0], np.array([-2, 1, 1]) / math.sqrt(6), atol=1e-6)
    # A cone of unit slope admits sky within 45 degrees of vertical at its
    # bottom, exactly half the diffuse irradiance on a horizontal surface.
    cone = np.hypot(u, v)
    normal, ao, edge = bake(cone, 0.25, 0.25, plane)
    np.testing.assert_allclose(np.linalg.norm(normal, axis=-1), 1, atol=1e-6)
    np.testing.assert_allclose(ao[16, 32], 0.5, atol=1e-6)
    assert edge[16, 32] < 0
    _, ao, edge = bake(-cone, 0.25, 0.25, None)
    assert edge[16, 32] > 0 and ao[16, 32] > 0.999
    _, ao, _ = bake((u == u.min()) * 0.1, 0.25, 0.25, None)
    assert ao[16, 2] < 0.8 and ao[16, -1] > 0.999
    print("Relief bake checks passed.")
