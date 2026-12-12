"""Build the props GLB and record the triangles actually exported."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--detail", choices=("standard", "hi"), default="standard")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    asset = args.out.resolve() / "props.glb"
    script = Path(__file__).with_name("sculpt.py").resolve()
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "1",
                    "--python-exit-code", "1", "--python", script, "--", asset],
                   env={**os.environ, "PYTHONHASHSEED": "0", "LI_CLAY_DETAIL": args.detail}, check=True)
    data = asset.read_bytes()
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])
    triangles = sum(gltf["accessors"][prim["indices"]]["count"] // 3
                    for mesh in gltf["meshes"] for prim in mesh["primitives"])
    record = [{"file": asset.name, "script": "tools/blender/props/build.py",
               "sha256": hashlib.sha256(data).hexdigest(), "triangles": triangles,
               "licence": "project original"}]
    asset.with_suffix(".record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
