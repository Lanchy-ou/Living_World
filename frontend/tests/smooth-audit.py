"""Compare separate Blender builds against the frozen base and inventory the exported GLBs."""
import argparse
import hashlib
import json
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "69a9ea8"
STANDARD = ROOT / "frontend/public/clay"
HI = ROOT / "frontend/specimens/clay/hi"


def inventory(data):
    """Count each stored mesh once, and each instance when drawn under a figure root."""
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    meshes = [sum(gltf["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"])
              for m in gltf["meshes"]]
    nodes = gltf["nodes"]

    def count(i):
        n = nodes[i]
        return (meshes[n["mesh"]] if "mesh" in n else 0) + sum(map(count, n.get("children", [])))

    return {
        "stored": sum(meshes),
        "meshesByNode": {n["name"]: meshes[n["mesh"]] for n in nodes if "mesh" in n},
        "rootsWithChildren": {nodes[i]["name"]: count(i) for i in gltf["scenes"][gltf["scene"]]["nodes"]},
    }


def equal_cost_meshes(standard, hi):
    """Look for copies where the change costs no indices, vertex bytes or extra draws."""
    def streams(data):
        length, = struct.unpack_from("<I", data, 12)
        doc = json.loads(data[20:20 + length])

        def buffer(index):
            field = doc["accessors"][index]
            view = doc["bufferViews"][field["bufferView"]]
            start = 28 + length + view.get("byteOffset", 0)
            return data[start:start + view["byteLength"]]

        for node in doc["nodes"]:
            if "mesh" in node:
                piece, = doc["meshes"][node["mesh"]]["primitives"]
                yield node["name"], {k: buffer(i) for k, i in
                                     dict(indices=piece["indices"], **piece["attributes"]).items()}

    after = dict(streams(hi))
    rows = {}
    for name, before in streams(standard):
        sizes = {k: len(v) for k, v in before.items()}
        if sizes == {k: len(v) for k, v in after[name].items()}:
            rows[name] = {"bytesPerStream": sizes,
                          "changedStreams": [k for k, v in before.items() if v != after[name][k]]}
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--defaults", type=Path, required=True)
    parser.add_argument("--repeat-hi", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    files, triangles, same_size = {}, {}, {}
    for asset in sorted(STANDARD.iterdir()):
        name = asset.name
        main_data = subprocess.check_output(
            ["git", "-c", f"safe.directory={ROOT.as_posix()}", "show", f"{BASE}:frontend/public/clay/{name}"],
            cwd=ROOT)
        hi = (HI / name).read_bytes()
        builds = dict(main=main_data, defaultBuild=(args.defaults / name).read_bytes(),
                      hi=hi, repeatHi=(args.repeat_hi / name).read_bytes())
        assert builds["main"] == builds["defaultBuild"] == asset.read_bytes(), name
        assert builds["hi"] == builds["repeatHi"], name
        files[name] = {k: hashlib.sha256(data).hexdigest() for k, data in builds.items()}
        files[name].update(standardBytes=len(main_data), hiBytes=len(hi))
        if asset.suffix == ".glb":
            triangles[asset.stem] = {"standard": inventory(main_data), "hi": inventory(hi)}
            same_size[asset.stem] = equal_cost_meshes(main_data, hi)
    report = {
        "base": BASE, "files": files,
        "totalBytes": {key: sum(f[key] for f in files.values()) for key in ("standardBytes", "hiBytes")},
        "triangles": triangles,
        "sameSizeStreams": same_size,
        "figurePeaks": {
            family: {tier: max(t["rootsWithChildren"].values()) for tier, t in triangles[family].items()}
            for family in ("residents", "poses")
        },
        "budgetSources": {
            "frontend-design-v0.2 sections 3.2, 3.3 and 12": {
                "standardFrame": 400000, "standardFigure": 15000, "midTree": 500,
                "fps": 60, "ticksPerSecond": 16, "sampleSeconds": 6, "dpr": 1,
            },
            "RQ-02 guides for owner review": {
                "hiFrame": 1200000, "hiFigure": 40000, "hiBytes": 25000000,
            },
        },
    }
    spec = (ROOT / "docs/spec/frontend-design-v0.2.md").read_text(encoding="utf8").splitlines()
    report["specLines"] = {i: line for i, line in enumerate(spec, 1)
                           if 107 <= i <= 129 or line.startswith("| CV-T09 ")}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "builds.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8", newline="\n")
    print(report["totalBytes"], report["figurePeaks"])


if __name__ == "__main__":
    main()
