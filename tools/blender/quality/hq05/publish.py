"""Blender export shared by the four dev-only rollout batches."""

import argparse
import sys
from pathlib import Path

import bpy
from kit import PATCHES, ROOT, Stock, lot_seed, materials_at
from mathutils import Matrix
from packing import STOPS, catalogue, digest, pack, write_json

SEED = 417
SHEETS = ROOT / "frontend/specimens/quality/hq05"


def gltf_transform(matrix):
    axes = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    translation, rotation, scale = (axes @ matrix @ axes.transposed()).decompose()
    return {
        "translation": list(translation),
        "rotation": [rotation.x, rotation.y, rotation.z, rotation.w],
        "scale": list(scale),
    }


def make(name, bench, materials, scratch):
    bpy.ops.object.select_all(action="DESELECT")
    for label, part in [(name, bench), *bench.links.items()]:
        obj = part.mesh(label, PATCHES)
        obj.select_set(True)
        if part.icon:
            obj.data.uv_layers.remove(obj.data.uv_layers.active)
        for material in materials:
            obj.data.materials.append(material)
        tri = obj.modifiers.new("Set bevel diagonals before tangent generation", "TRIANGULATE")
        tri.keep_custom_normals = True
    path = scratch / f"{name}-{bench.stop}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_vertex_color="ACTIVE",
        export_apply=True,
        export_animations=False,
        export_tangents=not bench.icon,
    )
    return path.read_bytes()


def build(task, title, approach, builders, *, sources=None, additional=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument(
        "--only", choices=builders, nargs="+", help="Study subset in a separate output folder"
    )
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    out, scratch = args.out.resolve(), args.scratch.resolve()
    out.mkdir(exist_ok=True, parents=True)
    scratch.mkdir(exist_ok=True, parents=True)
    rows = catalogue(ROOT)
    rows.update(additional or {})
    names = args.only or list(builders)
    lots = {}
    sheets = {}
    for stop in STOPS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        materials = materials_at(stop, scratch, SEED)
        for name in names:
            row = rows[(sources or {}).get(name, name)]
            seed = args.seed if name == "shore_cottage" else lot_seed(args.seed, name)
            bench = Stock(stop, seed)
            builders[name](bench, row)
            data = make(name, bench, materials, scratch)
            transforms = {key: list(map(gltf_transform, ts)) for key, ts in bench.locations.items()}
            lot = lots.setdefault(
                name,
                {
                    "source": row["node"],
                    "kit": row["kit"],
                    "seed": seed,
                    "footprint": row["footprint"],
                    "doors": row.get("doors", []),
                    "stops": {},
                },
            )
            if "sockets" in row:
                lot["sockets"] = row["sockets"]
            lot["stops"][stop] = pack(data, out / f"{name}-{stop}.glb", stop, sheets, row, transforms)
    textures = []
    for filename, pixels in sorted(sheets.items()):
        if task == "hq05":
            (out / filename).write_bytes(pixels)
        else:
            assert (SHEETS / filename).read_bytes() == pixels, filename
        size = int.from_bytes(pixels[16:20], "big")
        textures.append(
            {"file": "../hq05/" + filename, "size": [size, size], "format": "PNG", "sha256": digest(pixels)}
        )
    anchor = "centred, ground y=0, street +Z"
    write_json(
        out / "kit.json",
        {
            "id": task,
            "script": f"tools/blender/quality/{task}/build.py",
            "seed": args.seed,
            "licence": "Project original",
            "anchor": anchor,
            "textures": textures,
            "lots": lots,
        },
    )
    # The unchanged HQ-00 picker previews one actual lot. The street reader loads kit.json.
    hero = lots[names[0]]
    write_json(
        out / "manifest.json",
        {
            "id": task,
            "title": title,
            "approach": approach,
            "stops": hero["stops"],
            "textures": textures,
            "footprint": hero["footprint"],
            "anchor": anchor,
            "preview": names[0],
        },
    )
