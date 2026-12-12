"""RQ-02. Isolate silhouettes and normals from baked pigment in exported clay.

Host Python (Pillow) lays out the evidence. Blender imports both GLBs, measures
the raw NORMAL streams with its bundled NumPy and renders the same orthographic
grid twice in Workbench. No world, material, grain, shadows or lens pass.
"""

import argparse
import hashlib
import json
import math
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STANDARD = ROOT / "frontend/public/clay"
TIERS = ("standard", "hi")
YAW, PITCH = 28, 45
CONSTANT_DEG = 0.01


def measure(path):
    """Read the export directly, before Blender's importer encodes custom normals."""
    import numpy as np

    data = path.read_bytes()
    length, = struct.unpack_from("<I", data, 12)
    gltf = json.loads(data[20:20 + length])

    def values(index):
        entry = gltf["accessors"][index]
        view = gltf["bufferViews"][entry["bufferView"]]
        offset = 28 + length + view.get("byteOffset", 0) + entry.get("byteOffset", 0)
        dtype = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[entry["componentType"]])
        width = {"VEC3": 3, "SCALAR": 1}[entry["type"]]
        stride = view.get("byteStride", width * dtype.itemsize)
        return np.ndarray((entry["count"], width), dtype, data, offset, (stride, dtype.itemsize))

    def metrics(mesh):
        primitive, = mesh["primitives"]
        attr = primitive["attributes"]
        xyz = values(attr["POSITION"]).astype(float)
        normals = values(attr["NORMAL"]).astype(float)
        indices = values(primitive["indices"]).reshape(-1, 3)

        # Count positions with more than one exported normal, including contacts
        # of independent pieces. These are candidates for splits, not proof.
        pairs = np.unique(np.column_stack((xyz, normals)), axis=0)
        positions, counts = np.unique(pairs[:, :3], axis=0, return_counts=True)
        split = positions[counts > 1]
        a, b, c = xyz[indices].transpose(1, 0, 2)
        areas = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        valid = areas > 0
        corners = normals[indices[valid]]
        corners /= np.linalg.norm(corners, axis=2, keepdims=True)
        dots = (corners * np.roll(corners, 1, axis=1)).sum(axis=2)
        span = np.degrees(np.arccos(dots.min(axis=1).clip(-1, 1)))
        constant = span <= CONSTANT_DEG
        down = corners[:, :, 1].max(axis=1) <= -math.cos(math.radians(CONSTANT_DEG))
        # Weight by area so tiny pole triangles cannot dominate the statistic.
        order = np.argsort(span)
        weights = np.cumsum(areas[valid][order])
        p95 = span[order[np.searchsorted(weights, weights[-1] * 0.95)]]
        return {
            "triangles": len(indices),
            "zeroArea": int((~valid).sum()),
            "constantNormals": int(constant.sum()),
            "constantDown": int((constant & down).sum()),
            "splitPositions": len(split),
            "splitBounds": [split.min(axis=0).tolist(), split.max(axis=0).tolist()] if len(split) else None,
            "p95NormalSpanDeg": round(float(p95), 2),
        }

    meshes = [metrics(mesh) for mesh in gltf["meshes"]]
    return {n["name"]: meshes[n["mesh"]] for n in gltf["nodes"] if "mesh" in n}


def groups(family, roots):
    """Group related roots together. Skip empties for carrying and placement."""
    def matching(*prefixes):
        return sorted(name for name in roots if name.startswith(prefixes)
                      and not name.endswith(("_mid", "_map")) and roots[name].type == "MESH")

    if family == "island":
        yield "broadleaves", matching("broadleaf", "bush")
        yield "conifers", matching("conifer")
        yield "stones", matching("boulder", "rocks")
        yield "blades", matching("tallgrass", "reeds")
        yield "flowers", matching("flowers")
    elif family == "props":
        yield "landmarks", ["cave", "spring", "apple", "canteen"]
        yield "trees", matching("tree")
        yield "rocks", matching("rock", "pebble", "coast")
        yield "tufts", matching("tuft", "moss")
    elif family == "library":
        deposits = matching("deposit")
        for state in ("full", "partial", "empty"):
            yield f"deposits-{state}", [name for name in deposits if name.endswith(state)]
        items = matching("item")
        yield "items-1", items[:7]
        yield "items-2", items[7:]
        yield "fire", matching("structure_campfire")
        yield "shelter", matching("structure_shelter")
    elif family == "poses":
        for figure in sorted({name.split("-")[0] for name in roots}):
            yield f"poses-{figure}", sorted(name for name in roots if name.startswith(figure + "-"))
    else:
        yield "residents", sorted(roots)


def load(path):
    import bpy

    bpy.ops.import_scene.gltf(filepath=str(path), import_shading="NORMALS", merge_vertices=False)
    roots = {obj.name: obj for obj in bpy.context.selected_objects if obj.parent is None}
    # Free up node names for the next import while keeping relative transforms.
    for obj in bpy.context.selected_objects:
        obj.name = "Source-" + obj.name
        obj.hide_render = True
    return roots


def pieces(roots, name, suffix):
    """Use the base root for children, including the apples at both distances."""
    from mathutils import Euler

    yaw = 0 if name in ("spring", "cave") else YAW
    view = Euler((math.radians(90 - PITCH), 0, math.radians(yaw))).to_matrix().transposed()
    root = roots[name]
    # Leave out transparent face paint. Workbench would draw it as an opaque mask.
    if root.type == "MESH":
        yield roots[name + suffix].data, view.to_4x4() @ root.matrix_world
    for obj in root.children_recursive:
        if obj.type == "MESH" and obj.data.color_attributes:
            yield obj.data, view.to_4x4() @ obj.matrix_world


def place(cells, y):
    """One shared camera-plane bounding box and scale per comparison row."""
    import bpy
    import numpy as np
    from mathutils import Matrix

    projected = []
    for cell in cells:
        for mesh, transform in cell:
            xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
            mesh.vertices.foreach_get("co", xyz.ravel())
            projected.append(xyz @ np.asarray(transform)[:2, :3].T + np.asarray(transform)[:2, 3])
    points = np.concatenate(projected)
    center = (points.min(axis=0) + points.max(axis=0)) / 2
    scale = 0.90 / np.ptp(points, axis=0).max()
    fit = Matrix.Scale(scale, 4) @ Matrix.Translation((-center[0], -center[1], 0))
    for x, cell in enumerate(cells):
        for mesh, transform in cell:
            copy = bpy.data.objects.new("Swatch", mesh)
            bpy.context.collection.objects.link(copy)
            copy.matrix_world = Matrix.Translation((x + 0.5, -y - 0.5, 0)) @ fit @ transform
    return round(float(scale), 5)


def render(hi, scratch):
    import bpy

    report = {
        "blender": bpy.app.version_string,
        "engine": "Workbench / studio.sl single color and flat vertex color",
        "projection": {"type": "orthographic", "pitch": PITCH, "yaw": YAW, "caveAndSpringYaw": 0},
        "scope": "Clay geometry at equal magnification per row. Include apples and flasks, omit face decals.",
        "metricNotes": {
            "source": "Indexed GLB triangles per drawable node, including shared meshes under each name.",
            "splitPositions": "Exact same POSITION, distinct NORMAL in one mesh. Includes touching pieces.",
            "splitBounds": "Min and max XYZ of split positions in local Y-up coordinates, in tiles.",
            "constantNormals": "Nonzero-area triangles with all corner normals within the stated angle.",
            "constantDown": "Of constantNormals, triangles with all normals within that angle of -Y.",
            "constantThresholdDeg": CONSTANT_DEG,
            "p95NormalSpanDeg": "Area-weighted p95 of the largest angle between corner normals on each triangle.",
        },
        "normals": {tier: {} for tier in TIERS},
        "sha256": {tier: {} for tier in TIERS},
        "sheets": {},
    }
    for family in ("island", "props", "library", "residents", "poses"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        roots = {}
        for tier, folder in zip(TIERS, (STANDARD, hi)):
            asset = folder / (family + ".glb")
            report["sha256"][tier][family] = hashlib.sha256(asset.read_bytes()).hexdigest()
            report["normals"][tier][family] = measure(asset)
            roots[tier] = load(asset)

        scene = bpy.context.scene
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.render.film_transparent = True
        scene.render.dither_intensity = 0
        scene.render.resolution_percentage = 100
        scene.view_settings.view_transform = "Standard"
        scene.display.render_aa = "16"
        shading = scene.display.shading
        shading.show_object_outline = False
        shading.show_cavity = False
        shading.show_shadows = False
        shading.show_specular_highlight = False
        shading.single_color = (0.72, 0.70, 0.65)
        bpy.ops.object.camera_add()
        scene.camera = camera = bpy.context.object
        camera.data.type = "ORTHO"

        for group, names in groups(family, roots["standard"]):
            stem = "blender-" + group
            separate_mid = names[0] + "_mid" in roots["standard"]
            suffixes = ("", "_mid") if separate_mid else ("",)
            columns = len(TIERS) * len(suffixes)
            size = 210 if separate_mid else 272
            rows = {}
            for y, name in enumerate(names):
                cells = [list(pieces(roots[tier], name, suffix))
                         for suffix in suffixes for tier in TIERS]
                rows[name] = place(cells, y)

            camera.location = (columns / 2, -len(names) / 2, 10)
            camera.data.ortho_scale = max(columns, len(names))
            scene.render.resolution_x = size * columns
            scene.render.resolution_y = size * len(names)
            for mode, light, color in (("studio", "STUDIO", "SINGLE"), ("pigment", "FLAT", "VERTEX")):
                shading.light, shading.color_type = light, color
                if light == "STUDIO":
                    shading.studio_light = "studio.sl"
                scene.render.filepath = str(scratch / f"{stem}-{mode}.png")
                bpy.ops.render.render(write_still=True)

            report["sheets"][stem] = {
                "family": family, "separateMid": separate_mid, "cellPx": size,
                "cellsPerTileByRow": rows,
            }
            for obj in scene.objects:
                if obj.type == "MESH":
                    obj.hide_render = True
    (scratch / "blender.json").write_text(json.dumps(report, allow_nan=False), encoding="utf8")


def boards(scratch, out):
    from PIL import Image, ImageDraw, ImageFont

    report = json.loads((scratch / "blender.json").read_text(encoding="utf8"))
    out.mkdir(parents=True, exist_ok=True)
    ink, accent = "#243738", "#13665F"
    small = ImageFont.load_default(size=16)
    title = ImageFont.load_default(size=23)
    for stem, sheet in report["sheets"].items():
        size = sheet["cellPx"]
        names = list(sheet["cellsPerTileByRow"])
        copies = ("Close", "Mid") if sheet["separateMid"] else ("Close + Mid",)
        left, top = 218, 103
        width = left + 4 * size * len(copies)
        page = Image.new("RGB", (width, top + len(names) * size), "#F6F4EF")
        draw = ImageDraw.Draw(page)
        draw.text((16, 13), f"{sheet['family']}.glb    /    {stem[8:].replace('-', ' ').title()}",
                  fill=ink, font=title)
        draw.text((width - 16, 25), "BLENDER     /     Orthographic     /     Same scale across each row",
                  fill=ink, font=small, anchor="rm")
        for row, name in enumerate(names):
            y = top + row * size
            if row % 2 == 0:
                draw.rectangle((0, y, width, y + size - 1), fill="#E9EBE7")
            label = name.replace("structure_", "").replace("deposit_", "")
            draw.text((16, y + size // 2), label, fill=ink, font=small, anchor="lm")

        for mode_index, mode in enumerate(("studio", "pigment")):
            grid = Image.open(scratch / f"{stem}-{mode}.png").convert("RGBA")
            x = left + mode_index * grid.width
            for index, copy in enumerate(copies):
                edge = x + index * 2 * size
                color = ink if mode_index == 0 else accent
                draw.rectangle((edge, 48, edge + 2 * size - 2, 76), fill=color)
                caption = "Studio light" if mode_index == 0 else "Unlit pigment"
                draw.text((edge + size, 62), f"{caption}   /   {copy}", fill="white", font=small, anchor="mm")
                for col, tier in enumerate(("Standard", "Hi")):
                    draw.text((edge + size * (col + 0.5), 90), tier, fill=color, font=small, anchor="mm")
                draw.line((edge, top, edge, page.height), fill="#CFD6D1")
            page.paste(grid, (x, top), grid)
        output = out / (stem + ".webp")
        page.save(output, quality=95, method=5)
        sheet["bytes"] = output.stat().st_size
        if sheet["bytes"] > 600_000:
            raise ValueError(f"{output.name} exceeds the evidence limit")
        print(output.name, sheet["bytes"])
    (out / "blender.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", type=Path, required=True)
    parser.add_argument("--hi", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True, help="Parent of a new directory for raw PNGs")
    args = parser.parse_args()
    args.scratch.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="smooth-", dir=args.scratch.resolve()))
    subprocess.run([args.blender, "--background", "--factory-startup", "--threads", "4",
                    "--python-exit-code", "1", "--python", Path(__file__).resolve(),
                    "--", args.hi.resolve(), scratch], check=True)
    boards(scratch, args.out)


if __name__ == "__main__":
    if "--" in sys.argv:
        render(*map(Path, sys.argv[sys.argv.index("--") + 1:]))
    else:
        main()
