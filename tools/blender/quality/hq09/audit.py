"""Cross-check live catalogue anchors and intersect each exported deck, including linked parts."""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from check import ROOT, STOPS, placed
from packing import catalogue, decode, socket, view_data

KIT = ROOT / "frontend/specimens/quality/hq09"


def triangles(doc, blob):
    def read(index):
        ac = doc["accessors"][index]
        kind = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[ac["componentType"]]
        return np.frombuffer(view_data(doc, blob, ac["bufferView"]), dtype=kind)

    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            vertices = placed(read(p["attributes"]["POSITION"]).reshape(-1, 3), node)
            yield vertices[read(p["indices"]).reshape(-1, 3)]


def tops(tris, xz):
    """Highest face beneath each vertical probe, calculated from the final glTF."""
    a, b, c = tris.astype("d").transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0] * v[:, 2] - v[:, 0] * u[:, 2]
    ok = np.abs(det) > 1e-12
    a, u, v, det = a[ok], u[ok], v[ok], det[ok]
    for x, z in xz:
        x0, z0 = x - a[:, 0], z - a[:, 2]
        s = (x0 * v[:, 2] - z0 * v[:, 0]) / det
        t = (z0 * u[:, 0] - x0 * u[:, 2]) / det
        valid = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6)
        assert valid.any(), ("gap", x, z)
        yield (a[:, 1] + s * u[:, 1] + t * v[:, 1])[valid].max()


def crossing(name, lot, row):
    knots, heights = np.array(row["deck"]).T
    seats = [socket(f"{name}_deck_{i}", [x, 0, h, 0]) for i, (x, h) in enumerate(row["deck"])]
    assert lot["sockets"] == seats
    half = row["width"] * 0.5
    probes = np.array(
        [
            (x, z)
            for z in (0, half - 0.028, -half + 0.028)
            for x in np.r_[knots, np.linspace(knots[0], knots[-1], 181)]
        ]
    )
    target = np.interp(probes[:, 0], knots, heights)
    for stop in STOPS:
        doc, blob = decode((KIT / lot["stops"][stop]["file"]).read_bytes())
        tris = np.concatenate(list(triangles(doc, blob)))
        extent = tris.reshape(-1, 3)
        assert np.allclose([extent[:, 0].min(), extent[:, 0].max()], knots[[0, -1]])
        assert np.abs(extent[:, 2]).max() <= 0.500001
        delta = np.array(list(tops(tris, probes))) - target
        ends = delta.reshape(3, -1)[:, : len(knots)]
        assert np.abs(ends).max() < 1e-6, (name, stop, ends)
        # At a seam feet can see the recessed continuous bed. Never a hole or a raised tread.
        assert delta.min() >= -0.015001 and delta.max() < 1e-6, (name, stop, delta.min(), delta.max())
        if name == "crossing_stone_s2":
            for height in tops(tris, [(x, 0) for x in (-0.6, 0.15, 0.6)]):
                assert abs(height - 0.44) < 1e-6, (stop, height)
        print(name, stop, len(delta), "rays, min and max", round(delta.min(), 5), round(delta.max(), 5))
    return len(probes) * len(STOPS)


def inspect():
    rows = catalogue(ROOT)
    lots = json.loads((KIT / "kit.json").read_bytes())["lots"]
    library, _ = decode((ROOT / "frontend/public/clay/library.glb").read_bytes())
    slots = [
        node
        for node in library["nodes"]
        if "_slot_" in node["name"] and node["name"].startswith("structure_shelter_built_sleepers_")
    ]
    assert len(slots) == 6
    assert lots["structure_shelter_built"]["sockets"] == slots
    assert lots["house_shop"]["doors"] == [[1, -0.5, 0, 90]]
    assert len(lots) == 24
    rays = 0
    for name, lot in lots.items():
        if name.startswith("crossing_"):
            rays += crossing(name, lot, rows[name])
        elif name.startswith("structure_"):
            assert lot["footprint"] == [1, 1] and not lot["doors"]
            for stop, spec in lot["stops"].items():
                prefix = {"close": "", "mid": "_mid", "map": "_map"}[stop]
                assert any(n["name"] == name + prefix for n in library["nodes"])
                doc, _ = decode((KIT / spec["file"]).read_bytes())
                hot = {m["name"] for m in doc["materials"] if m["name"] == "Amber"}
                assert bool(hot) == name.endswith(("burning", "embers"))
                if name == "structure_shelter_built":
                    assert slots == [node for node in doc["nodes"] if "mesh" not in node]
        elif name.startswith("house_"):
            modules = rows[name]["modules"]
            expected = [
                socket(f"{name}_{key}", coords)
                for key, *coords in modules
                if key in ("lean_to", "chimney_stone")
            ]
            assert expected == lot.get("sockets", [])
        for stop, limit in zip(STOPS, (60000, 8000, 700), strict=True):
            assert lot["stops"][stop]["triangles"] <= limit, (name, stop)
            assert lot["stops"][stop]["primitives"] <= 3
    print(rays, "deck samples, all sleeper and trade sockets, door rotation and state materials checked")


if __name__ == "__main__":
    inspect()
