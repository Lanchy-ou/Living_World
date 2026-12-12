"""Small Blender modelling tools. Coordinates are in tiles, Z up, street at -Y."""

from contextlib import contextmanager
from math import cos, pi, sin, sqrt, tau
from random import Random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def linear(tone):
    def decode(c):
        x = int(c, 16) / 255
        return x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return tuple(decode(tone[i:i + 2]) for i in (0, 2, 4))


def hemisphere(count):
    for k in range(count):
        z = sqrt((k + 0.5) / count)
        a = pi * (3 - sqrt(5)) * k
        r = sqrt(1 - z * z)
        yield Vector((r * cos(a), r * sin(a), z))


class Bench:
    def __init__(self, stop, seed):
        self.close = stop == "close"
        self.icon = stop in ("map", "block")
        self.rng = Random(seed)
        self.transform = Matrix.Identity(4)
        self.positions = []
        self.faces = []
        self.corners = []
        self.panes = []

    @contextmanager
    def frame(self, origin=(0, 0, 0), turn=0, tilt=0, roll=0):
        previous = self.transform
        self.transform = (previous @ Matrix.Translation(origin) @ Matrix.Rotation(turn, 4, 'Z')
                          @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y'))
        try:
            yield
        finally:
            self.transform = previous

    def solid(self, verts, faces, tone, radius=0, surface="clay", smooth=False):
        """Bevel before placement. Keep large faces flat and blend their mitres."""
        bm = bmesh.new()
        points = [bm.verts.new(v) for v in verts]
        for f in faces:
            bm.faces.new([points[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.normal_update()
        if self.icon or (not self.close and radius < 0.022):
            radius = 0
        if radius:
            edges = [e for e in bm.edges if e.calc_face_angle() > 0.57]
            segments = 2 if self.close and radius >= 0.01 else 1
            bmesh.ops.bevel(bm, geom=[*bm.verts, *edges], offset=radius, profile=0.5,
                            segments=segments, affect='EDGES', clamp_overlap=True)
            bm.normal_update()

        bm.verts.index_update()
        start = len(self.positions)
        self.positions.extend(self.transform @ v.co for v in bm.verts)
        low = [min(v.co[i] for v in bm.verts) for i in range(3)]
        span = [max(v.co[i] for v in bm.verts) - low[i] for i in range(3)]
        weights = {f: f.calc_area() ** 0.8 for f in bm.faces}
        if radius:
            for v in bm.verts:
                v.normal = sum((f.normal * weights[f] for f in v.link_faces), Vector()).normalized()
        col = linear(tone)
        rotation = self.transform.to_3x3()
        for f in bm.faces:
            # Project in part space. The long dimension of a timber follows the grain.
            axis = max(range(3), key=lambda i: abs(f.normal[i]))
            a, b = ((1, 2), (0, 2), (0, 1))[axis]
            if surface == "wood" and span[a] < span[b]:
                a, b = b, a
            patch = surface
            if surface.startswith("tile") and (axis != 2 or f.normal.z < 0):
                patch = "edge"
            self.faces.append(tuple(start + v.index for v in f.verts))
            self.panes.append(surface == "glass")
            for v in f.verts:
                n = v.normal if radius or smooth else f.normal
                uv = ((v.co[a] - low[a]) / span[a], (v.co[b] - low[b]) / span[b])
                self.corners.append((rotation @ n, col, patch, uv))
        bm.free()

    def plate(self, outline, z0, z1, *args):
        n = len(outline)
        faces = [tuple(range(n)), tuple(range(n, 2 * n))]
        faces += [((i - 1) % n, i, i + n, (i - 1) % n + n) for i in range(n)]
        self.solid([(x, y, z) for z in (z0, z1) for x, y in outline], faces, *args)

    def lap(self, half, length, lip, tone, variant):
        """Mid roof field. Only the face and the downturned toe survive at this scale."""
        corners = ((-half, 0, 0), (half, 0, 0), (-half, 0, lip),
                   (half, 0, lip), (-half, length, lip), (half, length, lip))
        start = len(self.positions)
        self.positions.extend(self.transform @ Vector(v) for v in corners)
        for offset, patch, axis in ((0, "edge", (0, -1, 0)), (2, variant, (0, 0, 1))):
            self.faces.append(tuple(start + offset + i for i in (0, 1, 3, 2)))
            self.panes.append(False)
            normal = self.transform.to_3x3() @ Vector(axis)
            for uv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                self.corners.append((normal, linear(tone), patch, uv))

    def box(self, center, size, *args):
        x, y, z = center
        a, b, c = (v / 2 for v in size)
        self.plate([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)],
                   z - c, z + c, *args)

    def panel(self, outline, y, depth, *args):
        with self.frame((0, y, 0), tilt=pi / 2):
            self.plate(outline, -depth / 2, depth / 2, *args)

    def lathe(self, center, profile, tone, surface="clay", sides=16, closed=False):
        """Turn a profile of (radius, height) around local Z."""
        x, y, z = center
        count = sides if self.close else max(6, sides // 2)
        ring = [(cos(tau * i / count), sin(tau * i / count)) for i in range(count)]
        vs = [(x + r * a, y + r * b, z + h) for r, h in profile for a, b in ring]
        fs = []
        for j in range(len(profile) if closed else len(profile) - 1):
            p = j * count
            q = (p + count) % len(vs)
            for i in range(count):
                k = (i + 1) % count
                fs.append((p + i, p + k, q + k, q + i))
        if not closed:
            fs += [tuple(range(count)), tuple(range(len(vs) - count, len(vs)))]
        self.solid(vs, fs, tone, 0, surface, True)

    def mesh(self, name, patches):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.positions, [], self.faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        for polygon, glass in zip(mesh.polygons, self.panes):
            polygon.use_smooth = True
            polygon.material_index = int(glass)
        mesh.normals_split_custom_set([n for n, *_ in self.corners])
        uv = mesh.uv_layers.new()
        pigment = mesh.color_attributes.new(name="Slip", type='BYTE_COLOR', domain='CORNER')
        tree = BVHTree.FromPolygons(self.positions, self.faces)
        rays = tuple(hemisphere(20))
        shades = {}
        for i, (normal, color, patch, (u, v)) in enumerate(self.corners):
            left, base, width, height = patches[patch]
            uv.data[i].uv = (left + u * width, base + v * height)
            index = mesh.loops[i].vertex_index
            p = self.positions[index]
            # Cache per bevel vertex. The short local rays do not bake a sun direction.
            key = (index, tuple(normal))
            if key not in shades:
                shade = 0.76 + 0.24 * min(p.z / 1.9, 1)
                shade *= 0.56 + 0.44 * min(p.z / 0.11, 1)
                if not self.icon:
                    rot = normal.to_track_quat('Z', 'Y')
                    origin = p + normal * 0.002
                    covered = 0
                    for ray in rays:
                        d = tree.ray_cast(origin, rot @ ray, 0.18)[3]
                        if d is not None:
                            covered += 1 - d / 0.18
                    shade *= 1 - 0.68 * covered / len(rays)
                shades[key] = shade
            k = shades[key] if patch != 'glass' else 1
            pigment.data[i].color = (*[min(1, c * k) for c in color], 1)
        return obj
