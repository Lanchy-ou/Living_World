"""Build the second landform kit GLB, its record and its catalogue from the triangles exported.

The committed files live in frontend/specimens/clay/, outside frontend/public/: only the
dev-only kit page reads them, so the production build must not copy them.

`--only` builds a subset (groups `cover`, `edge`, `scatter` or kinds, comma-separated) for a
quick look; it writes the GLB alone and checks the budgets of what it built.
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


def check_budgets(rows, only=None):
    """Reject a missing or oversized distance copy before writing the record."""
    for row in rows:
        if only and row["triangles"]["close"] is None:
            continue
        budget = catalogue.BUDGET[row["budget"]]
        for stop, count in row["triangles"].items():
            assert count is not None, f"{row['node']}: no {stop} copy"
            assert count <= budget[stop], f"{row['node']} {stop}: {count} triangles, budget {budget[stop]}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--only")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    asset = args.out.resolve() / catalogue.FILE
    script = Path(__file__).with_name("sculpt.py").resolve()
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", script, "--", asset, *([args.only] if args.only else [])],
                   env={**os.environ, "PYTHONHASHSEED": "0"}, check=True)
    data = asset.read_bytes()
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    meshes = [sum(gltf["accessors"][prim["indices"]]["count"] // 3 for prim in mesh["primitives"])
              for mesh in gltf["meshes"]]
    nodes = {node["name"]: meshes[node["mesh"]] for node in gltf["nodes"] if "mesh" in node}
    rows = catalogue.rows(nodes.get)
    check_budgets(rows, args.only)
    if args.only:
        return
    record = [{"file": asset.name, "script": catalogue.SCRIPT, "sha256": hashlib.sha256(data).hexdigest(),
               "triangles": sum(meshes), "licence": catalogue.LICENCE}]
    asset.with_suffix(".record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8", newline="\n")
    catalogue_file = {"file": asset.name, "budgets": catalogue.BUDGET, "covers": catalogue.cover_rows(),
                      "shapes": {shape: {"mask": mask, "slant": slant} for shape, (mask, slant) in catalogue.SHAPES.items()},
                      "pieces": rows}
    asset.with_suffix(".catalogue.json").write_text(json.dumps(catalogue_file, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
