"""Build the village kit GLB, its asset record and its catalogue from the triangles exported.

The files live in frontend/specimens/clay/, outside frontend/public/: only the dev-only kit
page reads them, so the production build must not copy them."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buildings  # noqa: E402  (puts the town kit on the path)
import village_catalogue as kit  # noqa: E402
from catalogue import DOOR, STOREY  # noqa: E402  (the town kit's measures)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    asset = args.out.resolve() / kit.FILE
    script = Path(__file__).with_name("sculpt.py").resolve()
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", script, "--", asset],
                   env={**os.environ, "PYTHONHASHSEED": "0"}, check=True)
    data = asset.read_bytes()
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    meshes = [sum(gltf["accessors"][prim["indices"]]["count"] // 3 for prim in mesh["primitives"])
              for mesh in gltf["meshes"]]
    nodes = {node["name"]: meshes[node["mesh"]] for node in gltf["nodes"] if "mesh" in node}
    plans = {name: buildings.plan(spec) for name, spec in kit.HOUSES.items()}
    crossings = {name: buildings.crossing(*entry) for name, entry in kit.CROSSINGS.items()}
    rows = kit.rows(nodes.__getitem__, plans, crossings, {"storey": STOREY, "bay": (kit.BAY_WIDTH, DOOR[1])})
    for row in rows:
        for stop, budget in zip(("close", "mid", "map"), kit.BUDGET[row["budget"]]):
            count = row["triangles"][stop]
            assert count <= budget, f"{row['node']} at {stop}: {count} triangles, budget {budget}"
    record = [{"file": asset.name, "script": kit.SCRIPT, "sha256": hashlib.sha256(data).hexdigest(),
               "triangles": sum(meshes), "licence": kit.LICENCE}]
    asset.with_suffix(".record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8")
    asset.with_suffix(".catalogue.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
