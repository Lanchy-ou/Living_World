"""Build Cockle House. Run in Blender 5.2.5, factory startup and one thread."""

import argparse
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "hq01c"), str(HERE.parent / "hq01b")]
import cottage
import kiln
import roof
from workshop import Bench


def make(stop, seed, out, scratch):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bench = Bench(stop, seed)
    for draw in (roof.pitch, roof.stack, cottage.frame, cottage.porch, cottage.casements):
        start = len(bench.faces)
        draw(bench)
        print(draw.__name__, sum(len(f) - 2 for f in bench.faces[start:]))
    obj = bench.mesh("Cockle House", kiln.PATCHES)
    for material in kiln.materials(stop, scratch, seed):
        obj.data.materials.append(material)
    if bench.icon:
        obj.data.uv_layers.remove(obj.data.uv_layers.active)
    cut = obj.modifiers.new("Fix bevel diagonals before tangent generation", "TRIANGULATE")
    cut.keep_custom_normals = True
    path = out / f"{stop}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_vertex_color="ACTIVE",
        export_apply=True,
        export_animations=False,
        export_tangents=not bench.icon,
    )
    data = path.read_bytes()
    doc = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
    triangles = sum(doc["accessors"][p["indices"]]["count"] for p in doc["meshes"][0]["primitives"]) // 3
    print(stop, triangles, "triangles,", len(data), "bytes")
    return {"file": path.name, "triangles": triangles}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=417)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = {
        "id": "hq04",
        "title": "Cockle House",
        "approach": "Hybrid · Lapped clay, a copper hood and a shell fanlight",
        "stops": {stop: make(stop, args.seed, out, args.scratch.resolve()) for stop in kiln.SIZES},
        "textures": kiln.textures(),
        "footprint": [3, 2],
        "anchor": "centred, ground y=0, street +Z",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
