"""Freeze the assembly into indexed glTF primitives grouped by surface finish.

One colour per corner transfers the pigment and a short-range contact bake.
No baked light direction. Blender masters and the unlit export share geometry.
"""

import json
import math
import struct
import zlib
from collections import defaultdict

import numpy as np
from bench import FINISH, linear
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SIDE = 512


def tooth(seed):
    """Repeatable two-scale clay tooth. Periodic central differences give seamless edges."""
    rng = np.random.default_rng(seed)
    field = rng.normal(size=(SIDE, SIDE))
    rough = field.copy()
    for _ in range(5):
        for axis in (0, 1):
            field = (np.roll(field, 1, axis) + 2 * field + np.roll(field, -1, axis)) / 4
    height = field * 0.46 + rough * 0.045
    normals = np.stack(
        [
            np.roll(height, 1, 1) - np.roll(height, -1, 1),
            np.roll(height, -1, 0) - np.roll(height, 1, 0),
            np.ones_like(height),
        ],
        axis=-1,
    )
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    pixels = np.rint(127.5 * (normals + 1)).astype("u1")

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    scan = b"".join(b"\0" + row.tobytes() for row in pixels)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">2I5B", SIDE, SIDE, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(scan, 9))
        + chunk(b"IEND", b"")
    )


def contact(objects):
    points, faces = [], []
    for obj in objects:
        base = len(points)
        points.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        faces.extend(tuple(base + i for i in t.vertices) for t in obj.data.loop_triangles)
    tree = BVHTree.FromPolygons(points, faces, all_triangles=True)
    rays = []
    for i in range(24):
        r = math.sqrt((i + 0.5) / 24)
        t = 2.399963 * i
        rays.append(Vector((r * math.cos(t), r * math.sin(t), math.sqrt(1 - r * r))))

    def exposure(p, n):
        frame = n.to_track_quat("Z", "Y")
        origin = p + 0.0005 * n
        obscured = 0
        for ray in rays:
            distance = tree.ray_cast(origin, frame @ ray, 0.108)[3]
            if distance is not None:
                obscured += 1 - distance / 0.108
        return 1 - 0.54 * obscured / len(rays)

    return exposure


def primitive(objects, exposure, textured):
    """Split only at shading boundaries. Use one projection per timber or tile."""
    attributes = defaultdict(list)
    indices = []
    for obj in objects:
        m = obj.data
        transform = obj.matrix_world
        rotation = transform.to_3x3()
        unique = {}
        # Face the two broadest local axes. Small returns use an oblique projection.
        dims = np.ptp([v.co[:] for v in m.vertices], axis=0)
        u, v, w = np.argsort(-dims, kind="stable")
        origin = transform.translation
        for tri in m.loop_triangles:
            for loop in tri.loops:
                vi = m.loops[loop].vertex_index
                local_normal = m.corner_normals[loop].vector
                key = (vi, local_normal[:])
                if key not in unique:
                    unique[key] = len(attributes["POSITION"])
                    co = m.vertices[vi].co
                    p = transform @ co
                    n = (rotation @ local_normal).normalized()
                    gain = exposure(p, n) if exposure else 1
                    attributes["POSITION"].append((p.x, p.z, -p.y))
                    attributes["NORMAL"].append((n.x, n.z, -n.y))
                    attributes["COLOR_0"].append(
                        [min(255, round(c * 255 * gain)) for c in obj.color[:3]] + [255]
                    )
                    if textured:
                        attributes["TEXCOORD_0"].append(
                            (1.6 * (co[u] + 0.62 * co[w] + origin.x), 1.6 * (co[v] - 0.37 * co[w] + origin.z))
                        )
                indices.append(unique[key])
    return attributes, indices


class Buffer:
    def __init__(self):
        self.blob = bytearray()
        self.views = []
        self.accessors = []

    def view(self, data):
        self.views.append({"buffer": 0, "byteOffset": len(self.blob), "byteLength": len(data)})
        self.blob.extend(data)
        self.blob.extend(bytes(-len(data) % 4))
        return len(self.views) - 1

    def add(self, key, raw):
        dtype = "u1" if key == "COLOR_0" else "<f4"
        if key == "indices":
            dtype = "<u4" if max(raw) > 65535 else "<u2"
        data = np.array(raw, dtype=dtype)
        accessor = {
            "bufferView": self.view(data.tobytes()),
            "count": len(data),
            "componentType": {"f": 5126, "B": 5121, "H": 5123, "I": 5125}[data.dtype.char],
            "type": "SCALAR" if data.ndim == 1 else "VEC" + str(data.shape[1]),
        }
        if key == "POSITION":
            accessor.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        if key == "COLOR_0":
            accessor["normalized"] = True
        self.accessors.append(accessor)
        return len(self.accessors) - 1


def pack(b, path, seed):
    buffer = Buffer()
    materials = []
    primitives = []
    doc = {
        "asset": {"version": "2.0", "generator": "Living Island / HQ-01A"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "Tidekeeper", "mesh": 0}],
        "meshes": [{"primitives": primitives}],
        "materials": materials,
        "accessors": buffer.accessors,
        "bufferViews": buffer.views,
    }
    objects = list(b.house.objects)
    exposure = contact(objects) if b.close else None
    if b.close:
        doc["images"] = [
            {"name": "tooth.png", "mimeType": "image/png", "bufferView": buffer.view(tooth(seed))}
        ]
        doc["textures"] = [{"source": 0}]
    groups = defaultdict(list)
    for obj in objects:
        name = obj.active_material.name
        if not b.close and b.stage >= 6 and name != "glass":
            # From Mid the wood, clay and paint share one dry lobe.
            name = "slip"
        groups[name].append(obj)
    triangles = 0
    for name, parts in groups.items():
        rough, metal, depth = FINISH[name]
        pbr = {"roughnessFactor": rough, "metallicFactor": metal}
        material = {"name": name, "pbrMetallicRoughness": pbr, "doubleSided": not b.close}
        textured = b.close and name not in ("glass", "brass")
        if textured:
            material["normalTexture"] = {"index": 0, "scale": depth * 630}
        if name == "glass":
            material["emissiveFactor"] = linear("FFBC52", 0.43)[:3]
        attrs, indices = primitive(parts, exposure, textured)
        triangles += len(indices) // 3
        primitives.append(
            {
                "attributes": {k: buffer.add(k, v) for k, v in attrs.items()},
                "indices": buffer.add("indices", indices),
                "material": len(materials),
            }
        )
        materials.append(material)
    doc["buffers"] = [{"byteLength": len(buffer.blob)}]
    header = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    with path.open("wb") as out:
        out.write(
            struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(buffer.blob), len(header), b"JSON")
        )
        out.write(header)
        out.write(struct.pack("<I4s", len(buffer.blob), b"BIN\0"))
        out.write(buffer.blob)
    print(path.name, triangles, "triangles,", path.stat().st_size, "bytes", flush=True)
    return {"file": path.name, "triangles": triangles}
