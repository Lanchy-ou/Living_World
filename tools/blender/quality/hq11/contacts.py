"""Independent checks at actual exported contact planes. Run with ordinary Python."""

import json
import sys
from math import cos, radians, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "hq05"), str(HERE.parent / "hq09"), str(HERE.parents[1] / "village")]
from anchors import record
from audit import tops, triangles
from check import ROOT, STOPS
from packing import catalogue, decode, socket
from village_catalogue import FORD

KIT = ROOT / "frontend/specimens/quality/hq11"
PUBLIC = ROOT / "frontend/public/clay"
SAMPLES = ROOT / "frontend/specimens/clay"
SHORE = {"seastack_a", "reef_a", "kelp_a", "marram_a", "shells_a", "bush_c", "broadleaf_small_a"}
MARKERS = {"tree_fruit", "spring", "cave"}


def source_boxes(doc):
    result = {}
    for node in doc["nodes"]:
        if "mesh" not in node or node["name"].endswith(("_map", "_mid")):
            continue
        p = doc["meshes"][node["mesh"]]["primitives"][0]
        a = doc["accessors"][p["attributes"]["POSITION"]]
        result[node["name"]] = [a["min"], a["max"]]
    return result


def expected_slots():
    props, _ = decode((PUBLIC / "props.glb").read_bytes())
    parent = next(n for n in props["nodes"] if n["name"] == "tree_fruit")
    fruit = [{k: v for k, v in props["nodes"][index].items() if k != "mesh"} for index in parent["children"]]
    assert len(fruit) == 8
    # Town/street.py and the centre, height, turn columns of village_catalogue.FORD.
    sets = {
        "ford": ("stone", [(x, y, z, 0) for x, y, z, _ in FORD]),
        "handcart": ("axle", [(-0.22, s * 0.305, 0.27, 0) for s in (-1, 1)]),
        "barrels": ("", [(-0.2, 0.06, 0, 10), (0.19, -0.02, 0, 75), (0, 0.02, 0.42, 40)]),
        "crates": ("", [(-0.2, 0.06, 0, 8), (0.2, -0.03, 0, -12), (-0.1, 0.03, 0.305, 24)]),
        "signpost": ("arm", [(0, -0.052, 1.2, 12), (0, 0.052, 0.98, 190)]),
    }
    result = {
        name: [socket("_".join(filter(None, [name, part, str(i)])), pose) for i, pose in enumerate(poses)]
        for name, (part, poses) in sets.items()
    }
    return {
        **result,
        "tree_fruit": fruit,
        "fence_gate": [socket("fence_gate_leaf", [-0.45, 0, 0.02, -20])],
        "lamp_post": [socket("lamp_post_lantern", [0.3, 0, 1.62, 0])],
    }


def check_contact(name, stop, doc, tris, bounds):
    lo, hi = bounds
    rays = 0
    if name == "ford":
        assert lo[0] > -1.5 and hi[0] < 1.5 and max(abs(lo[2]), hi[2]) < 0.5
        for x, y, top, (w, d, _) in FORD:
            # Entire inner tread including the exact point the resident stands on.
            points = [
                (x + u * w, -y + v * d)
                for u in np.linspace(-0.43, 0.43, 9)
                for v in np.linspace(-0.43, 0.43, 9)
            ]
            assert np.allclose(list(tops(tris, points)), top, atol=1e-6)
            rays += len(points)
    elif name == "quay_pier":
        assert np.allclose([lo[0], hi[0], lo[1]], [-1, 1, 0]) and max(-lo[2], hi[2]) <= 0.5
        ends = [(side, z) for side in (-1, 1) for z in np.linspace(-0.459, 0.459, 113)]
        assert np.allclose(list(tops(tris, ends)), 0.25)
        rays += len(ends)
        if stop != "map":
            linked = [n["translation"] for n in doc["nodes"] if n["name"].startswith("float_coral")]
            assert np.allclose(
                linked, [(x, 0.492 + 0.32 * x * x + 0.024 * x, -0.372) for x in (-0.57, 0, 0.57)]
            )
    elif name in ("fence", "wall_low"):
        assert np.isclose(hi[0], 0.5) and np.isclose(lo[1], 0)
        if name == "wall_low":
            assert np.isclose(lo[0], -0.5)
    elif name == "fence_gate":
        # Project every vertex on the leaf axis in the renderer's x/z plane.
        a = radians(20)
        reach = (tris[:, :, 0] + 0.45) * cos(a) + tris[:, :, 2] * sin(a)
        assert np.isclose(reach.max(), 0.86, atol=1e-5)
    elif name == "handcart":
        for z in (-0.305, 0.305):
            foot = tris[(tris[:, :, 1] < 1e-6) & (tris[:, :, 2] * z > 0) & (abs(tris[:, :, 0] + 0.22) < 1e-6)]
            contacts = np.unique(foot, axis=0)
            assert contacts.shape == (2, 3)
            assert np.allclose(contacts.mean(axis=0), [-0.22, 0, z], atol=1e-6)
            assert np.isclose(np.ptp(contacts[:, 2]), 0.056 if stop == "map" else 0.05)
    elif name in ("lamp_post", "signpost", "bench", "barrels", "crates", "fence_post", "wall_low_pier"):
        assert abs(lo[1]) < 1e-5
        assert all(m["name"] != "Amber" for m in doc["materials"])
    elif name in ("road_paved", "road_dirt"):
        assert np.allclose(bounds[:, [0, 2]], [[-0.5, -0.5], [0.5, 0.5]])
        probes = np.unique(np.r_[np.linspace(-0.5, 0.5, 67), -1 / 6, 1 / 6])
        edges = [np.array(list(tops(tris, [(x, z) for z in probes]))) for x in (-0.5, 0.5)]
        assert np.allclose(*edges, atol=1e-6)
        rays += 2 * len(probes)
        if name == "road_dirt":
            grooves = list(tops(tris, [(0, -1 / 6), (0, 1 / 6)]))
            assert np.allclose(grooves, 0.012 if stop == "map" else 0.004)
            rays += 2
    elif name.startswith("road_"):
        width = 0.12 if name.startswith("road_paved") else 0.19
        if name.endswith("_corner"):
            assert np.allclose(bounds[:, [0, 2]], [[-width, 0], [0, width]], atol=1e-6)
        else:
            assert np.isclose(lo[2], 0) and np.allclose(bounds[:, 0], [-hi[0], hi[0]])
            assert width <= hi[2] + 1e-6 < 0.211
    return rays


def inspect():
    assert record() == (KIT / "flags.json").read_bytes()
    slots = expected_slots()
    lots = json.loads((KIT / "kit.json").read_bytes())["lots"]
    public = source_boxes(decode((PUBLIC / "island.glb").read_bytes())[0])
    raw = {
        **source_boxes(decode((SAMPLES / "biomes.glb").read_bytes())[0]),
        **source_boxes(decode((SAMPLES / "lands.glb").read_bytes())[0]),
        **source_boxes(decode((PUBLIC / "props.glb").read_bytes())[0]),
        **public,
    }
    planted = set(public) | SHORE | MARKERS
    assert len(public) == 25 and len(lots) == 54 and planted <= set(lots)
    refs = catalogue(ROOT)
    rays = 0
    for name, lot in lots.items():
        assert lot["source"] == name
        assert lot.get("sockets", []) == slots.get(name, [])
        for stop in STOPS:
            entry = lot["stops"][stop]
            doc, blob = decode((KIT / entry["file"]).read_bytes())
            tris = np.concatenate(list(triangles(doc, blob)))
            bounds = np.array([tris.min(axis=(0, 1)), tris.max(axis=(0, 1))])
            if name in planted:
                assert np.allclose(bounds, raw[name], atol=1e-6, rtol=0), (name, stop, bounds, raw[name])
                assert entry["primitives"] == 1 and lot["footprint"] == [1, 1]
                if name not in MARKERS:
                    tree = refs[name]["kind"] in ("broadleaf", "conifer")
                    budget = {"close": 3000, "mid": 500 if tree else 800, "map": 70 if tree else 45}[stop]
                    assert len(tris) <= budget, (name, stop, len(tris))
            else:
                rays += check_contact(name, stop, doc, tris, bounds)
    print(
        len(planted) * 3,
        "exact source envelopes,",
        len(public),
        "public scatter kinds,",
        sum(map(len, slots.values())),
        "retained sockets per stop,",
        rays,
        "contact rays",
    )


if __name__ == "__main__":
    inspect()
