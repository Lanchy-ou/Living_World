"""Render the committed CH-01 and production GLBs with identical studio settings."""

import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

NAMES = ("ella", "mia", "ryan")
MOODS = ("calm", "happy", "hungry", "tired", "worried")
VIEWS = ("Front", "Three-quarter", "Map 45°")
ROOT = Path(__file__).resolve().parents[3]


def render(source, asset, scratch):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(asset))
    roots = [bpy.data.objects[name] for name in (*NAMES, "neutral") if name in bpy.data.objects]
    for root in roots:
        root.location = (0, 0, 0)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.72, .72, .72, 1)
    bpy.ops.object.light_add(type="AREA", location=(-2, -3, 4))
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
    light.data.energy, light.data.size = 215, 3
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    scene.camera = camera

    def capture(label, yaw, pitch, center, height, size):
        yaw, pitch = math.radians(yaw), math.radians(pitch)
        aim = Vector((0, 0, center))
        eye = Vector((math.sin(yaw)*math.cos(pitch), -math.cos(yaw)*math.cos(pitch), math.sin(pitch)))
        camera.location = aim + 4 * eye
        camera.rotation_euler = (-eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = size
        camera.data.ortho_scale = height * max(1, size[0] / size[1])
        scene.render.filepath = str(scratch / f"{source}-{name}-{label}.png")
        bpy.ops.render.render(write_still=True)

    for current in roots:
        name = current.name
        for root in roots:
            for obj in root.children_recursive:
                obj.hide_render = root != current or (obj.name.endswith("-canteen") and name != "ella")
        if name == "neutral":
            nodes = bpy.data.objects["neutral-shirt"].data.materials[0].node_tree
            base = nodes.nodes.get("Principled BSDF").inputs["Base Color"]
            pigment = base.links[0].from_socket
            tint = nodes.nodes.new("ShaderNodeMixRGB")
            tint.blend_type = "MULTIPLY"
            tint.inputs[0].default_value = 1
            nodes.links.new(pigment, tint.inputs[1])
            nodes.links.new(tint.outputs[0], base)
            for i, rgb in enumerate(((.34, .17, .43), (.48, .32, .08))):
                tint.inputs[2].default_value = (*rgb, 1)
                capture(i, 22, 5, .5, 1.15, (146, 210))
            continue
        for i, (yaw, pitch) in enumerate(((0, 0), (38, 8), (28, 45))):
            capture(i, yaw, pitch, .51, 1.15, (146, 210))
        uvs = bpy.data.objects[f"{name}-face"].data.uv_layers.active.data
        original = [loop.uv.x for loop in uvs]
        for i, mood in enumerate(MOODS):
            for loop, u in zip(uvs, original):
                loop.uv.x = u + i / len(MOODS)
            capture(mood, 5, 2, .89 if name == "ryan" else .84, .40, (126, 128))


def main():
    from PIL import Image, ImageDraw, ImageFont

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True)
    args = parser.parse_args()
    scratch = Path(tempfile.mkdtemp(prefix="fe02-comparison-"))
    evidence = ROOT / "docs/tasks/post-p3.5/evidence/FE-02"
    evidence.mkdir(parents=True, exist_ok=True)
    for source, asset in [
        ("CH-01", ROOT / "demos/visual-demos/residents-clay/assets/residents-clay.glb"),
        ("FE-02", ROOT / "frontend/public/clay/residents.glb"),
    ]:
        subprocess.run([args.blender, "-b", "--factory-startup", "--threads", "8",
                        "--python-exit-code", "1", "--python", __file__, "--",
                        source, str(asset), str(scratch)], check=True)

    paper = "#f5f0e7"
    ink = "#393831"
    font = ImageFont.load_default(size=16)

    def sheet(filename, headings, rows, size):
        w, h = size
        board = Image.new("RGB", (136 + len(headings)*w, 38 + len(rows)*h), paper)
        draw = ImageDraw.Draw(board)
        for col, title in enumerate(headings):
            draw.text((136+(col+.5)*w, 20), title, fill=ink, font=font, anchor="mm")
        for row, (label, files) in enumerate(rows):
            top = 38 + row*h
            draw.text((12, top + h/2), label, fill=ink, font=font, anchor="lm")
            for col, stem in enumerate(files):
                with Image.open(scratch / f"{stem}.png") as tile:
                    board.paste(tile, (136+col*w, top), tile.getchannel("A"))
        board.save(evidence / filename, quality=91, method=6)

    pairs = [(name, source) for name in NAMES for source in ("CH-01", "FE-02")]
    sheet("figures.webp", VIEWS, [(f"{name.title()}  {src}", [f"{src}-{name}-{i}" for i in range(3)])
                                  for name, src in pairs], (146, 210))
    sheet("expressions.webp", [m.title() for m in MOODS],
          [(f"{name.title()}  {src}", [f"{src}-{name}-{m}" for m in MOODS]) for name, src in pairs],
          (126, 128))
    sheet("neutral.webp", ("A", "B"), [("D7 neutral", ["FE-02-neutral-0", "FE-02-neutral-1"])],
          (146, 210))


if __name__ == "__main__":
    if "--" in sys.argv:
        source, asset, scratch = sys.argv[sys.argv.index("--") + 1:]
        render(source, Path(asset), Path(scratch))
    else:
        main()
