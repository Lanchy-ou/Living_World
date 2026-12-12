"""A small set of stamps for slab work. Coordinates are Z-up, street at -Y."""

from contextlib import contextmanager
import math

import numpy as np
from mathutils import Euler, Vector

TAU = math.tau


def unit(a):
    return a / np.maximum(1e-12, np.linalg.norm(a, axis=-1, keepdims=True))


def topology(rows, columns):
    k = np.arange(rows * columns, dtype=np.int32).reshape(rows, columns)[:-1, :-1]
    return (k.reshape(-1, 1) + np.array([0, 1, columns + 1, 0, columns + 1, columns],
                                      dtype=np.int32)).reshape(-1, 3)


class Clay:
    def __init__(self, level, atlas):
        self.atlas = atlas
        self.level = level
        self.fine = level in ("high", "close")
        self.far = level in ("map", "block")
        self.vertices = []
        self.tris = []
        self.count = 0
        self.origin = np.zeros(3)
        self.frame = np.eye(3)
        self.res = {"high": 24, "close": 12, "mid": 7, "map": 5, "block": 6}[level]

    @contextmanager
    def at(self, pos, rot=(0, 0, 0)):
        previous = self.origin, self.frame
        self.origin = self.origin + self.frame @ pos
        self.frame = self.frame @ np.array(Euler(rot).to_matrix())
        yield
        self.origin, self.frame = previous

    def put(self, p, tri, normal, uv):
        p = np.asarray(p, np.float32).reshape(-1, 3)
        n = np.asarray(normal, np.float32).reshape(-1, 3)
        data = np.empty((len(p), 8), np.float32)
        data[:, :3] = p @ self.frame.T + self.origin
        data[:, 3:6] = n @ self.frame.T
        data[:, 6:] = self.atlas.swatch(uv) if isinstance(uv, str) else uv.reshape(-1, 2)
        self.vertices.append(data)
        self.tris.append(np.asarray(tri, np.int32) + self.count)
        self.count += len(p)

    def skin(self, points, paint, normals=None):
        p = np.array(points, np.float32)
        if normals is None:
            v, u = np.gradient(p, axis=(0, 1))
            normals = unit(np.cross(u, v))
        self.put(p, topology(*p.shape[:2]), normals, paint)

    def box(self, pos, size, colour, bevel=0.01, rotation=(0, 0, 0)):
        # Project the edge rings onto a smaller cuboid plus a round cutter.
        # Split the faces at the seam but give both halves the same normals.
        half = np.array(size) / 2
        r = min(bevel, min(half) * .94) if self.fine else 0
        cuts = 3 if self.level == "high" else 2
        with self.at(pos, rotation):
            for axis in range(3):
                u, v = (axis + 1) % 3, (axis + 2) % 3
                def coords(extent):
                    ring = np.linspace(extent - r, extent, cuts) if r else np.array([extent])
                    return np.r_[-ring[::-1], ring]
                x, y = np.meshgrid(coords(half[u]), coords(half[v]))
                for sign in [-1, 1]:
                    p = np.empty((*x.shape, 3))
                    p[..., u], p[..., v], p[..., axis] = sign*x, y, sign*half[axis]
                    if r:
                        core = np.clip(p, -half+r, half-r)
                        n = unit(p-core)
                        p = core + r*n
                    else:
                        n = np.zeros_like(p)
                        n[..., axis] = sign
                    self.skin(p, colour, n)

    def ball(self, pos, radii, colour, rotation=(0, 0, 0)):
        count = self.res
        u, v = np.meshgrid(np.linspace(0, TAU, count+1),
                           np.linspace(-TAU/4, TAU/4, count//2+1))
        p = np.stack((np.cos(u)*np.cos(v), np.sin(u)*np.cos(v), np.sin(v)), -1)
        faces = topology(*u.shape).reshape(-1, 2, 3)
        with self.at(pos, rotation):
            self.put(p*radii, np.vstack((faces[count:, 0], faces[:-count, 1])),
                     unit(p/radii), colour)

    def cord(self, points, radius, colour):
        p = np.array(points, float)
        tangent = unit(np.gradient(p, axis=0))
        side = np.array(Vector(tangent[0]).orthogonal().normalized())
        frame = []
        for direction in tangent:
            side = unit(side - np.dot(side, direction)*direction)
            frame.append(side)
        radial = self.res if self.fine else 6
        t = np.linspace(0, TAU, radial+1)[None, :, None]
        n = (np.array(frame)[:, None, :]*np.cos(t)
             + np.cross(tangent, frame)[:, None, :]*np.sin(t))
        rings = p[:, None, :] + n * np.asarray(radius).reshape(-1, 1, 1)
        self.skin(rings, colour, n)
        for i, sign in [(0, -1), (-1, 1)]:
            cap = rings[i, :radial:sign] if sign == 1 else rings[i, radial:0:-1]
            self.put(cap, [(0, k, k+1) for k in range(1, radial-1)],
                     np.broadcast_to(sign*tangent[i], cap.shape), colour)

    def lathe(self, profile, colour):
        r, z = np.array(profile).T
        t = np.linspace(0, TAU, self.res*(3 if self.fine else 2)+1)
        points = np.stack((np.outer(r, np.cos(t)), np.outer(r, np.sin(t)),
                           np.broadcast_to(z[:, None], (len(z), len(t)))), -1)
        v = np.gradient(points, axis=0)
        n = unit(np.cross(np.stack((-np.sin(t), np.cos(t), np.zeros_like(t)), -1), v))
        self.skin(points, colour, n)
