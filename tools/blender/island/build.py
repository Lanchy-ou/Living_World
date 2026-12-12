"""Build the island scatter GLB and its record from the triangles exported.

The file is a production asset: it goes to frontend/public/clay/, and Watch draws it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "biomes")]
import pieces  # noqa: E402
import catalogue as kit  # noqa: E402  (the landform kit's budgets, read-only)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--detail", choices=("standard", "hi"), default="standard")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    asset = args.out.resolve() / pieces.FILE
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", HERE / "sculpt.py", "--", asset],
                   env={**os.environ, "PYTHONHASHSEED": "0", "LI_CLAY_DETAIL": args.detail}, check=True)
    data = asset.read_bytes()
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    meshes = [sum(gltf["accessors"][prim["indices"]]["count"] // 3 for prim in mesh["primitives"])
              for mesh in gltf["meshes"]]
    nodes = {node["name"]: meshes[node["mesh"]] for node in gltf["nodes"] if "mesh" in node}
    expected = {node + suffix for node, _ in pieces.pieces() for suffix in pieces.STOPS.values()}
    assert set(nodes) == expected, f"nodes differ from pieces.py: {sorted(set(nodes) ^ expected)}"
    for node, kind in pieces.pieces():
        budget = {**kit.BUDGET[kit.BUDGET_OF.get(kind, "scatter")]}
        budget["mid"] = pieces.MID_CAP.get(kind, budget["mid"])
        if args.detail == "hi":
            budget = pieces.HI[kind]
        for stop, suffix in pieces.STOPS.items():
            count = nodes[node + suffix]
            assert count <= budget[stop], f"{node}{suffix}: {count} triangles, budget {budget[stop]}"
    record = [{"file": asset.name, "script": pieces.SCRIPT, "sha256": hashlib.sha256(data).hexdigest(),
               "triangles": sum(meshes), "licence": pieces.LICENCE}]
    asset.with_suffix(".record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
