"""Audit generated kit assets independently of Blender. Compare two builds byte for byte."""

import argparse
import json
from io import BytesIO
from pathlib import Path

import numpy as np
from packing import STOPS, catalogue, decode, digest, doorway, signature, view_data
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "frontend/specimens/quality/hq04"


def geometry(doc, blob, primitive, mapped):
    def read(i):
        acc = doc["accessors"][i]
        dtype = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[acc["componentType"]]
        data = np.frombuffer(view_data(doc, blob, acc["bufferView"]), dtype=dtype).reshape(acc["count"], -1)
        assert np.isfinite(data).all()
        return data

    attrs = {key: read(i) for key, i in primitive["attributes"].items()}
    assert len({len(v) for v in attrs.values()}) == 1
    pos, norm = attrs["POSITION"], attrs["NORMAL"]
    idx = read(primitive["indices"]).reshape(-1, 3)
    assert idx.max() < len(pos) and len(np.unique(idx)) == len(pos)
    assert np.allclose(np.linalg.norm(norm, axis=1), 1, atol=0.001)
    a, b, c = pos[idx].astype("d").transpose(1, 0, 2)
    cross = np.cross(b - a, c - a)
    assert (np.linalg.norm(cross, axis=1) > 0).all(), "collapsed face"
    winding = np.sum(cross * norm[idx].mean(axis=1), axis=1)
    assert (winding >= -1e-10).all(), f"{sum(winding < -1e-10)} reversed triangles"
    assert ("TEXCOORD_0" in attrs) == mapped
    if mapped:
        uv = attrs["TEXCOORD_0"]
        tangent = attrs["TANGENT"]
        assert 0 <= uv.min() and uv.max() <= 1
        assert np.allclose(np.linalg.norm(tangent[:, :3], axis=1), 1, atol=0.001)
        assert (abs(tangent[:, 3]) == 1).all()
        assert abs(np.sum(norm * tangent[:, :3], axis=1)).max() < 0.001
    return pos, len(idx)


def placed(points, node):
    if "rotation" not in node:
        return points
    x, y, z, w = node["rotation"]
    assert abs(x * x + y * y + z * z + w * w - 1) < 1e-6
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return (points * node["scale"]) @ (np.eye(3) + 2 * cross @ (w * np.eye(3) + cross)).T + node[
        "translation"
    ]


def check_stop(name, root, lot, stop, files):
    entry = lot["stops"][stop]
    data = files(entry["file"])
    assert (len(data), digest(data)) == (entry["bytes"], entry["sha256"])
    doc, blob = decode(data)
    assert doc["scenes"][0]["nodes"] == list(range(len(doc["nodes"])))
    anchors = [node for node in doc["nodes"] if "mesh" not in node]
    assert anchors == [doorway(lot["source"], i, d) for i, d in enumerate(lot["doors"])] + lot.get(
        "sockets", []
    )
    textures = {i["uri"] for i in doc.get("images", [])}
    assert textures == (
        {f"../hq05/{stop}-{s}.png" for s in ("press", "orm", "wash")} if stop != "map" else set()
    )
    for mat in doc["materials"]:
        if mat["name"] == "Fired slip" and textures:
            assert mat["occlusionTexture"] == mat["pbrMetallicRoughness"]["metallicRoughnessTexture"]
            assert mat["normalTexture"] != mat["occlusionTexture"]
    shapes = []
    for mesh in doc["meshes"]:
        ids = [signature(doc, blob, p) for p in mesh["primitives"]]
        assert mesh["extras"]["batch"] == "/".join(ids)
        shapes.append([geometry(doc, blob, p, bool(textures)) for p in mesh["primitives"]])
    points = []
    total = 0
    for node in doc["nodes"]:
        if "mesh" in node:
            for vertices, tris in shapes[node["mesh"]]:
                points.append(placed(vertices, node))
                total += tris
    assert total == entry["triangles"]
    assert sum(map(len, shapes)) == entry["primitives"]
    if name == "shore_cottage" and lot["seed"] == 417:
        old, raw = decode((BASE / f"{stop}.glb").read_bytes())
        assert len(shapes) == 1
        assert old["materials"] == doc["materials"]
        assert [signature(old, raw, p) for p in old["meshes"][0]["primitives"]] == ids
        for image in old.get("images", []):
            assert (
                view_data(old, raw, image["bufferView"])
                == (root / f"{stop}-{image['name']}.png").read_bytes()
            )
    xyz = np.concatenate(points)
    # These two four-tile lots meet at x = -3 in villageScene. Include all linked parts.
    if name == "house_inn":
        assert xyz[:, 0].max() < 2, ("east party wall", xyz[:, 0].max())
    elif name == "house_mill":
        assert xyz[:, 0].min() > -2, ("west party wall", xyz[:, 0].min())
    return np.r_[xyz.min(axis=0), xyz.max(axis=0)]


def check(root, repeat=None):
    def files(name):
        data = (root / name).read_bytes()
        if repeat:
            assert data == (repeat / name).read_bytes(), f"repeat mismatch in {name}"
        return data

    record = json.loads(files("kit.json"))
    hero = json.loads(files("manifest.json"))
    assert hero["stops"] == record["lots"][hero["preview"]]["stops"]
    source = catalogue(ROOT)
    totals = {stop: 0 for stop in STOPS}
    for tex in record["textures"]:
        path = Path(tex["file"])
        data = (
            files(path.name)
            if record["id"] == "hq05"
            else (ROOT / "frontend/specimens/quality/hq05" / path.name).read_bytes()
        )
        assert digest(data) == tex["sha256"]
        with Image.open(BytesIO(data)) as image:
            assert image.format == tex["format"] and list(image.size) == tex["size"]
        totals[path.name.split("-")[0]] += sum(
            4 * (image.width >> i) ** 2 for i in range(image.width.bit_length())
        )
    assert sum(totals.values()) <= 4 * 1024**2
    print("Shared sheets (RGBA8 + mip estimate)", totals)
    for name, lot in record["lots"].items():
        if lot["source"] in source:
            row = source[lot["source"]]
            assert lot["footprint"] == row["footprint"] and lot["doors"] == row.get("doors", [])
        box = []
        for stop in STOPS:
            try:
                box.append(check_stop(name, root, lot, stop, files))
            except AssertionError as e:
                raise AssertionError(f"{name} {stop}: {e}") from e
        print(name, "bounds", np.round(np.array(box), 4).tolist())
    expected = {entry["file"] for lot in record["lots"].values() for entry in lot["stops"].values()}
    assert expected == {p.name for p in root.glob("*.glb")}
    print(
        len(expected),
        "GLBs,",
        sum((root / file).stat().st_size for file in expected),
        "bytes",
        "repeat identical" if repeat else "checked",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("repeat", type=Path, nargs="?")
    args = parser.parse_args()
    check(args.root, args.repeat)
