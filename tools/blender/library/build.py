"""Build the library GLB and its catalogue from the triangles actually exported.

The committed files live in frontend/public/clay/: Watch draws them for a replay whose
frames carry entity rows (FE-06), and the dev-only specimen gallery shows every row.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue  # noqa: E402

#: Close-stop budgets of asset-library-plan-v0.1 §2.5.
BUDGET = {"deposit": 6000, "structure": 6000, "item": 1500}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--detail", choices=("standard", "hi"), default="standard")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    asset = args.out.resolve() / catalogue.FILE
    script = Path(__file__).with_name("sculpt.py").resolve()
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", script, "--", asset],
                   env={**os.environ, "PYTHONHASHSEED": "0", "LI_CLAY_DETAIL": args.detail}, check=True)
    data = asset.read_bytes()
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    meshes = [sum(gltf["accessors"][prim["indices"]]["count"] // 3 for prim in mesh["primitives"])
              for mesh in gltf["meshes"]]
    nodes = {node["name"]: meshes[node["mesh"]] for node in gltf["nodes"] if "mesh" in node}
    specimens = catalogue.rows(nodes.get)
    for row in specimens:
        budget = BUDGET[row["group"]] * (2 if args.detail == "hi" else 1)
        per_piece = row["triangles"]["close"] // row.get("slots", 1)
        assert per_piece <= budget, f"{row['node']}: {per_piece} triangles, budget {budget}"
    record = [{"file": asset.name, "script": catalogue.SCRIPT, "sha256": hashlib.sha256(data).hexdigest(),
               "triangles": sum(meshes), "licence": catalogue.LICENCE, "specimens": specimens}]
    asset.with_suffix(".record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
