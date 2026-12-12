"""Shared clay stock. Blender axes: Z up, door looking down -Y. Measures in tiles."""

import hashlib
import sys
from math import atan2, cos, hypot, pi, sin, tau
from pathlib import Path

from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE)] + [str(HERE.parent / task) for task in ("hq04", "hq01c", "hq01b")]
import cottage
import kiln
import roof
from workshop import Bench

PATCHES = kiln.PATCHES
materials_at = kiln.materials

PINE = "b37e50"
OAK = "805238"
BARK = "573d30"
BONE = "f0d8ae"
HONEY = "f8c579"
BRASS = "dba55d"
PEWTER = "4a5d5b"
TEAL = "447b70"
LIGHT = "719a83"
IRON = "33494b"
RUST = "b95d40"
RED = "c97654"
FLAX = "d8b371"
SLATE = ("47727b", "527d82", "436f78", "47767d")
FIRED = ("c57856", "ba6849", "c57852", "ca805b", "b5694c")
REED = ("c59b5b", "d0a564", "d8b575", "c4975b")
STONES = ("af9985", "c4ac91", "b9a08a", "c3a588", "d3bb9b")


def lot_seed(seed, name):
    return int.from_bytes(hashlib.sha256(f"{seed}:{name}".encode()).digest()[:4], "little")


class Stock(Bench):
    """Colour and wear can vary. Placement, seat and span belong to the catalogue."""

    def __init__(self, stop, seed):
        super().__init__(stop, seed)
        self.stop = stop
        self.mid = stop == "mid"
        self.links = {}
        self.locations = {}

    def link(self, name, draw):
        """One local mesh, multiple transforms. The exporter hashes the actual geometry."""
        if name not in self.links:
            part = Stock(self.stop, lot_seed(417, name))
            draw(part)
            self.links[name] = part
            self.locations[name] = []
        self.locations[name].append(self.transform.copy())

    def plank(self, pos, size, tone=OAK, roll=0.007, surface="wood"):
        self.box(pos, size, tone, min(roll, min(size) * 0.32), surface)

    def bar(self, a, b, width, tone=OAK, depth=None, roll=0.006, surface="wood"):
        """Rectangular stock with its length along the straight cut a to b."""
        p, q = Vector(a), Vector(b)
        v = q - p
        with self.frame((p + q) / 2, turn=atan2(v.y, v.x), roll=-atan2(v.z, hypot(v.x, v.y))):
            self.plank((0, 0, 0), (v.length, depth or width, width), tone, roll, surface)

    def cord(self, path, radius, tone, sides=6, surface="clay", loop=False):
        """Sweep small ties and rails. Transport the section to avoid flips at a bend."""
        vs, fs = [], []
        pts = list(map(Vector, path))
        n = sides if self.close else 3 if self.icon else max(3, sides // 2)
        u = None
        for j, p in enumerate(pts):
            lo = pts[j - 1] if j or loop else p
            hi = pts[(j + 1) % len(pts)] if j + 1 < len(pts) or loop else p
            normal = (hi - lo).normalized()
            if u is None:
                u = normal.orthogonal().normalized()
            v = normal.cross(u).normalized()
            u = v.cross(normal).normalized()
            vs.extend(p + radius * (u * cos(tau * i / n) + v * sin(tau * i / n)) for i in range(n))
            if j or loop:
                for i in range(n):
                    prev = (j - 1) % len(pts) * n
                    end = (i + 1) % n
                    fs.append((prev + i, prev + end, j * n + end, j * n + i))
        if not loop:
            fs.extend((tuple(range(n)), tuple(range(len(vs) - n, len(vs)))))
        self.solid(vs, fs, tone, 0, surface, True)

    def disc(self, pos, radius, height, tone, sides=16, surface="metal"):
        self.lathe(pos, [(radius, 0), (radius, height)], tone, surface, sides)

    def button(self, pos, radius=0.014, tone=BRASS):
        with self.frame(pos, tilt=pi / 2):
            self.lathe((0, 0, 0), [(radius, 0), (radius, 0.009), (radius * 0.65, 0.015)], tone, "metal", 8)

    def hoop(self, pos, outside, thickness, height, tone, sides=32, surface="metal"):
        inner = outside - thickness
        self.lathe(
            pos, [(inner, 0), (outside, 0), (outside, height), (inner, height)], tone, surface, sides, True
        )

    def bead(self, pos, r, tone, sides=10):
        self.lathe(
            pos,
            [(r * 0.39, -r), (r * 0.88, -r * 0.64), (r, 0), (r * 0.88, r * 0.64), (r * 0.39, r)],
            tone,
            "clay",
            sides,
        )


def cockle(b, row):
    # This order is part of the seeded assembly. Check every output array against HQ-04.
    for draw in (roof.pitch, roof.stack, cottage.frame, cottage.porch, cottage.casements):
        draw(b)
