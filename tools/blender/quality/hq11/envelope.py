"""Retain the source ground anchor and full-size outer limits through all stops."""

from functools import cache, wraps

from kit import ROOT
from mathutils import Vector
from packing import decode


@cache
def library(kit):
    location = "public" if kit == "props" else "specimens"
    doc, _ = decode((ROOT / f"frontend/{location}/clay/{kit}.glb").read_bytes())
    return doc


def envelope(row):
    doc = library(row["kit"])
    index = next(n["mesh"] for n in doc["nodes"] if n["name"] == row["node"])
    xyz = doc["meshes"][index]["primitives"][0]["attributes"]["POSITION"]
    acc = doc["accessors"][xyz]
    a, c = acc["min"], acc["max"]
    return ((a[0], -c[2], a[1]), (c[0], -a[2], c[1]))


def planted(draw):
    """In the local frame, fit the six half-axes independently. Zero never moves.
    Use the same Close envelope even on the deliberately simpler silhouettes.
    """

    @wraps(draw)
    def make(b, row):
        draw(b, row)
        target = envelope(row)
        ends = [[op(p[k] for p in b.positions) for k in range(3)] for op in (min, max)]
        scales = []
        for hi in (0, 1):
            scale = []
            for goal, built in zip(target[hi], ends[hi], strict=True):
                if abs(goal) < 1e-6:
                    assert abs(built) < 1e-6, (row["node"], built)
                    scale.append(1)
                else:
                    assert goal * built > 0, (row["node"], goal, built)
                    scale.append(goal / built)
            scales.append(scale)
        factor = [Vector([scales[int(p[k] > 0)][k] for k in range(3)]) for p in b.positions]
        b.positions = [
            Vector([p[k] * s[k] for k in range(3)]) for p, s in zip(b.positions, factor, strict=True)
        ]
        j = 0
        for face in b.faces:
            for i in face:
                n, col, patch, uv = b.corners[j]
                normal = Vector([n[k] / factor[i][k] for k in range(3)]).normalized()
                b.corners[j] = (normal, col, patch, uv)
                j += 1

    return make


def apples():
    return [
        {"name": n["name"], "translation": n["translation"]}
        for n in library("props")["nodes"]
        if n["name"].startswith("apple_") and n["name"][6:].isdigit()
    ]
