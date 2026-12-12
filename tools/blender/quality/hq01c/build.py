"""Build Mackerel House with Blender 5.2.5. See HQ-01C-report.md for commands."""

import argparse
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import house
import joinery
import slip


def export(stop, out, scratch, seed):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bench = house.build(stop, seed, joinery)
    obj = bench.mesh("Mackerel House", slip.PATCHES)
    directory = scratch / stop
    directory.mkdir(parents=True, exist_ok=True)
    for mat in slip.materials(stop, directory, seed):
        obj.data.materials.append(mat)
    triangles = obj.modifiers.new("Keep tangents across cut corners", 'TRIANGULATE')
    triangles.keep_custom_normals = True
    path = out / f"{stop}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_vertex_color="ACTIVE",
                              export_apply=True, export_animations=False, export_tangents=stop != "map")
    data = path.read_bytes()
    doc = json.loads(data[20:20 + int.from_bytes(data[12:16], 'little')])
    prims = doc["meshes"][0]["primitives"]
    assert all("COLOR_0" in prim["attributes"] for prim in prims)
    triangles = sum(doc["accessors"][p["indices"]]["count"] for p in prims) // 3
    print(stop, triangles, "triangles,", len(data), "bytes")
    return {"file": path.name, "triangles": triangles}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=73)
    parser.add_argument("--stops", nargs="+", default=["close", "mid", "map"])
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    stops = {stop: export(stop, out, args.scratch.resolve(), args.seed) for stop in args.stops}
    textures = [{"file": f"{stop}.glb#{name}.png", "size": [size, size], "format": "PNG"}
                for stop, size in (("close", 1024), ("mid", 512)) if stop in stops
                for name in ("wash", "cut", "drag")]
    manifest = {
        "id": "hq01c",
        "title": "Mackerel House",
        "approach": "C · Painted clay, cut slate and enamelled joinery",
        "stops": stops,
        "textures": textures,
        "footprint": [3, 2],
        "anchor": "centred, ground y=0, street +Z",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
