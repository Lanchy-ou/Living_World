"""Clay kit: pressed pellets, rolled coils, kneaded pigments and baked contact occlusion."""

import math

import bpy
from mathutils import Euler, Vector, noise
from mathutils.bvhtree import BVHTree

TAU = math.tau
UP = Vector((0, 0, 1))


def linear(hex_color):
    rgb = [int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(
        v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb
    )


def tone(value):
    return linear(value) if isinstance(value, str) else value


def mix(a, b, t):
    a, b = tone(a), tone(b)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def shade(color, value):
    return tuple(v * value for v in tone(color))


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def knead(p, scale, seed=0.0):
    """Smooth pigment variation in -1..1, as left by folding two clays together."""
    return noise.noise(Vector((p.x * scale + seed, p.y * scale - seed, p.z * scale + 2 * seed)))


class Sculpture:
    """Disconnected pieces share a single drawable with per-vertex pigment and glaze."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.colors = []
        self.glaze = []
        self.owner = []
        self.solids = []

    def rings(self, rows, pigment, closed=True, *, glaze=0.0, normals=None, owner=-1):
        """Skin consecutive rings. `pigment` is one colour, one per ring, one per point
        (a list of lists), or paint(point, normal)."""
        offset = len(self.points)
        n = len(rows[0])
        for j, row in enumerate(rows):
            row = [Vector(p) for p in row]
            centre = sum(row, Vector()) / n
            for k, p in enumerate(row):
                if callable(pigment):
                    normal = normals[j][k] if normals else (p - centre).normalized()
                    color = pigment(p, normal)
                elif isinstance(pigment, list):
                    color = pigment[j][k] if isinstance(pigment[j], list) else pigment[j]
                else:
                    color = pigment
                self.points.append(p)
                self.colors.append(tone(color))
                self.glaze.append(glaze)
                self.owner.append(owner)
            if j:
                for k in range(n):
                    a = offset + (j - 1) * n
                    l = (k + 1) % n
                    self.faces.append((a + k, a + l, a + n + l, a + n + k))
        if closed:
            self.faces.append(tuple(reversed(range(offset, offset + n))))
            last = offset + (len(rows) - 1) * n
            self.faces.append(tuple(range(last, last + n)))

    def pellet(
        self,
        center,
        radii,
        pigment,
        *,
        rot=(0, 0, 0),
        aim=None,
        segments=12,
        bands=7,
        lobes=0,
        pinch=0,
        taper=0,
        press=(),
        lump=0.0,
        lump_scale=3.0,
        floor=None,
        glaze=0.0,
        core=0.9,
    ):
        """A rolled ball. `press` lists (direction, depth) thumb flats in the ball's own
        frame, `lump` is uneven rolling in tiles, `floor` sits it on a surface and `core`
        is the share of the ball that hides the inside faces of its neighbours."""
        if aim is not None:
            spin = Vector(aim).to_track_quat("Z", "Y").to_matrix()
        else:
            spin = Euler(tuple(math.radians(v) for v in rot)).to_matrix()
        center = Vector(center)
        flats = [(Vector(d).normalized(), depth) for d, depth in press]
        rows, normals = [], []
        for j in range(bands + 1):
            lat = -1.52 + 3.04 * j / bands
            row, facing = [], []
            for k in range(segments):
                a = TAU * k / segments
                f = math.cos(lat) * (1 - taper * math.sin(lat))
                f *= (
                    1
                    + pinch
                    * math.cos(lobes * a + 0.7 * math.sin(lat))
                    * math.cos(lat) ** 2
                )
                u = Vector((f * math.cos(a), f * math.sin(a), math.sin(lat)))
                for direction, depth in flats:
                    over = u.dot(direction) - depth
                    # A soft maximum rounds the border of each flat.
                    u -= direction * 0.9 * 0.5 * (over + math.sqrt(over * over + 0.0025))
                p = Vector((radii[0] * u.x, radii[1] * u.y, radii[2] * u.z))
                normal = (spin @ Vector((u.x / radii[0], u.y / radii[1], u.z / radii[2]))).normalized()
                p = center + spin @ p
                if lump:
                    p += normal * lump * noise.noise(p * lump_scale)
                if floor is not None and p.z < floor:
                    p.z = floor
                row.append(p)
                facing.append(normal)
            rows.append(row)
            normals.append(facing)
        owner = -1
        if core:
            owner = len(self.solids)
            self.solids.append((center, spin.transposed(), [r * core for r in radii]))
        self.rings(rows, pigment, glaze=glaze, normals=normals, owner=owner)

    def coil(self, path, pigment, *, segments=10, glaze=0.0, squash=1.0):
        """A rolled coil through (point, radius) pairs with rounded ends."""
        rows = []
        points = [Vector(p) for p, _ in path]
        side = None
        for i, (p, radius) in enumerate(path):
            ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            if side is None:
                side = ahead.orthogonal().normalized()
            side = (side - ahead * side.dot(ahead)).normalized()
            other = ahead.cross(side)
            rows.append([points[i] + radius * (side * math.cos(TAU * k / segments)
                                               + other * squash * math.sin(TAU * k / segments))
                         for k in range(segments)])
        self.rings(rows, pigment, glaze=glaze)

    def _visible(self):
        """Drop faces buried in a neighbouring pellet and the points they alone used."""
        hidden = []
        for p, owner in zip(self.points, self.owner):
            buried = False
            for index, (center, unspin, radii) in enumerate(self.solids):
                if index == owner:
                    continue
                q = unspin @ (p - center)
                if (q.x / radii[0]) ** 2 + (q.y / radii[1]) ** 2 + (q.z / radii[2]) ** 2 < 1:
                    buried = True
                    break
            hidden.append(buried)
        faces = [f for f in self.faces if not all(hidden[i] for i in f)]
        used = sorted({i for f in faces for i in f})
        remap = {old: new for new, old in enumerate(used)}
        return used, [tuple(remap[i] for i in f) for f in faces]

    def finish(self, name, mat, subdiv=0, *, ground=True):
        used, faces = self._visible()
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([self.points[i] for i in used], [], faces)
        mesh.update()
        attr = mesh.color_attributes.new(
            name="Pigment", type="FLOAT_COLOR", domain="POINT"
        )
        glaze = mesh.attributes.new(name="_glaze", type="FLOAT", domain="POINT")
        for item, wet, i in zip(attr.data, glaze.data, used):
            item.color = (*self.colors[i], 1)
            wet.value = self.glaze[i]
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        if subdiv:
            mod = ob.modifiers.new("Soften hand-formed seams", "SUBSURF")
            mod.levels = subdiv
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
        for poly in ob.data.polygons:
            poly.use_smooth = True
        bake_occlusion(ob.data, ground)
        return ob


def bake_occlusion(mesh, ground=True):
    """Hemisphere rays darken seams between pieces (short reach), the undersides of
    forms (long reach) and, for a piece that stands on the island, its foot."""
    points = [v.co for v in mesh.vertices]
    polygons = [p.vertices[:] for p in mesh.polygons]
    low = min(p.z for p in points)
    size = max(max(p.z for p in points) - low, 0.15)
    if ground:
        n = len(points)
        points = points + [Vector((x, y, low)) for x, y in ((-9, -9), (9, -9), (9, 9), (-9, 9))]
        polygons.append((n, n + 1, n + 2, n + 3))
    bvh = BVHTree.FromPolygons(points, polygons)
    colors = mesh.color_attributes["Pigment"].data
    rays = 12
    for v, item in zip(mesh.vertices, colors):
        n = v.normal
        x = n.orthogonal().normalized()
        y = n.cross(x)
        occlusion = 0
        for reach, weight in ((0.09 * size, 0.5), (0.36 * size, 0.5)):
            for i in range(rays):
                z = (i + 0.5) / rays
                a = i * 2.399963
                ray = n * z + (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - z * z)
                hit = bvh.ray_cast(v.co + n * 0.001, ray, reach)[3]
                if hit is not None:
                    occlusion += weight * (1 - hit / reach) / rays
        occlusion = min(1.0, 1.5 * occlusion)
        r, g, b, _ = item.color
        item.color = (
            r * (1 - 0.56 * occlusion),
            g * (1 - 0.63 * occlusion),
            b * (1 - 0.66 * occlusion),
            1,
        )


def clay_material():
    mat = bpy.data.materials.new("Matte clay")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.89
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Pigment"
    mat.node_tree.links.new(color.outputs["Color"], shader.inputs["Base Color"])
    return mat
