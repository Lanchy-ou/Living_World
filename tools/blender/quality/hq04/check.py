"""Inspect HQ-04 exports, adapted from HQ-01C's binary checker.

This is a check of this builder's packed, uncompressed glTF layout. Supply a
second directory to require identical output from a fresh Blender process.
"""

import json
import struct
import sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image


def inspect(data, name):
    magic, version, length, n, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, length, kind) == (b"glTF", 2, len(data), b"JSON")
    doc = json.loads(data[20 : 20 + n])
    binary = memoryview(data)[28 + n :]
    assert struct.unpack_from("<I4s", data, 20 + n) == (len(binary), b"BIN\0")
    assert len(doc["nodes"]) == 1 and set(doc["nodes"][0]) == {"mesh", "name"}
    assert len(doc["meshes"]) == 1 and len(doc["meshes"][0]["primitives"]) == 2

    def buffer(index):
        view = doc["bufferViews"][index]
        start = view.get("byteOffset", 0)
        end = start + view["byteLength"]
        assert end <= len(binary)
        return binary[start:end]

    def array(index):
        item = doc["accessors"][index]
        dtype = {5123: "<u2", 5126: "<f4"}[item["componentType"]]
        values = np.frombuffer(buffer(item["bufferView"]), dtype=dtype).reshape(item["count"], -1)
        assert np.isfinite(values).all()
        return values

    images = {}
    for item in doc.get("images", []):
        with Image.open(BytesIO(buffer(item["bufferView"]))) as image:
            image.load()
            images[name + "#" + item["name"] + ".png"] = (image.format, list(image.size))

    texels = sum(w * h for _, (w, h) in images.values())
    assert texels * 4 * 4 / 3 <= 4 * 1024**2
    if images:
        body, glass = doc["materials"]
        pbr = body["pbrMetallicRoughness"]
        assert body["occlusionTexture"] == pbr["metallicRoughnessTexture"]
        assert body["normalTexture"] != body["occlusionTexture"]
        lookup = doc["textures"]
        a = lookup[pbr["baseColorTexture"]["index"]]
        b = lookup[glass["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
        assert a["source"] == b["source"] and a.get("sampler") == b.get("sampler")
    triangles = 0
    low, high = np.full(3, np.inf), np.full(3, -np.inf)
    floor = float("inf")
    for primitive in doc["meshes"][0]["primitives"]:
        attr = {k: array(i) for k, i in primitive["attributes"].items()}
        idx = array(primitive["indices"]).reshape(-1, 3)
        pos, normals = attr["POSITION"], attr["NORMAL"]
        assert len(set(map(len, attr.values()))) == 1
        assert idx.max() < len(pos) and len(np.unique(idx)) == len(pos)
        assert np.allclose(np.linalg.norm(normals, axis=1), 1, atol=0.001)
        low, high = np.minimum(low, pos.min(axis=0)), np.maximum(high, pos.max(axis=0))
        if images:
            assert 0 <= attr["TEXCOORD_0"].min() and attr["TEXCOORD_0"].max() <= 1
        else:
            assert "TEXCOORD_0" not in attr
        # A bevel that consumes a half-tile can leave coincident corners or a
        # folded triangle. Check actual area and winding after triangulation.
        a, b, c = pos[idx].astype("d").transpose(1, 0, 2)
        cross = np.cross(b - a, c - a)
        assert (np.linalg.norm(cross, axis=1) > 0).all()
        assert (np.sum(cross * normals[idx].mean(axis=1), axis=1) >= 0).all()
        if images:
            tangents = attr["TANGENT"]
            assert np.allclose(np.linalg.norm(tangents[:, :3], axis=1), 1, atol=0.001)
            assert (abs(tangents[:, 3]) == 1).all()
            assert abs(np.sum(normals * tangents[:, :3], axis=1)).max() < 0.001
        triangles += len(idx)
        floor = min(floor, pos[:, 1].min())
    assert floor == 0
    print(low, high, texels, "texels")
    print(name, triangles, "triangles,", len(data), "bytes")
    return triangles, images


def check(root, repeat=None):
    def read(name):
        data = (root / name).read_bytes()
        if repeat:
            assert data == (repeat / name).read_bytes(), name
        return data

    manifest = json.loads(read("manifest.json"))
    assert manifest["footprint"] == [3, 2]
    assert manifest["anchor"] == "centred, ground y=0, street +Z"
    total = 0
    textures = {}
    for key, limit in (("close", 60000), ("mid", 8000), ("map", 700)):
        stop = manifest["stops"][key]
        data = read(stop["file"])
        total += len(data)
        count, images = inspect(data, stop["file"])
        assert count == stop["triangles"] <= limit
        textures.update(images)
    assert total <= 10_000_000
    print(total, "GLB bytes")
    assert textures == {t["file"]: (t["format"], t["size"]) for t in manifest["textures"]}


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
