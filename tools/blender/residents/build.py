"""Build and inventory the resident GLB with a supplied Blender executable."""

import argparse
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def triangle_counts(glb):
    length = struct.unpack_from("<I", glb, 12)[0]
    document = json.loads(glb[20:20 + length])
    mesh_triangles = [
        sum(document["accessors"][primitive["indices"]]["count"] // 3
            for primitive in mesh["primitives"])
        for mesh in document["meshes"]
    ]

    def count(index):
        node = document["nodes"][index]
        total = sum(count(child) for child in node.get("children", []))
        if "mesh" in node:
            total += mesh_triangles[node["mesh"]]
        return total

    roots = document["scenes"][document["scene"]]["nodes"]
    return sum(mesh_triangles), {document["nodes"][i]["name"]: count(i) for i in roots}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True, help="Blender 5.2 executable")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--detail", choices=("standard", "hi"), default="standard")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    asset = out / "residents.glb"
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", str(HERE / "sculpt.py"),
                    "--", str(asset)],
                   env={**os.environ, "LI_CLAY_DETAIL": args.detail}, check=True)
    glb = asset.read_bytes()
    triangles, figures = triangle_counts(glb)
    if max(figures.values()) > (40_000 if args.detail == "hi" else 15_000):
        raise ValueError(f"Resident triangle budget exceeded: {figures}")
    record = [{"file": asset.name, "script": "tools/blender/residents/build.py",
               "sha256": hashlib.sha256(glb).hexdigest(), "triangles": triangles,
               "licence": "project original"}]
    (out / "residents.record.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(record[0])


if __name__ == "__main__":
    main()
