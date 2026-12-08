"""Render comparison sheets for the resident GLB with identical studio settings.

FE-02 compares the CH-01 study with the production figures. CH-03 sets Leo and Hana
beside their CH-02 design sheets and lines up all five named residents.
"""

import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

NAMES = ("ella", "mia", "ryan")
NEW = ("leo", "hana")
MOODS = ("calm", "happy", "hungry", "tired", "worried")
VIEWS = ("Front", "Three-quarter", "Map 45°")
# CH-02 sheet views: the turned figures face the right of the page.
TURNS = (("Front", 0, 0), ("Three-quarter", -38, 4), ("Side", -90, 0), ("Back", 180, 0), ("Map 45°", 28, 45))
ROOT = Path(__file__).resolve().parents[3]
PRODUCTION = ROOT / "frontend/public/clay/residents.glb"


def render(source, asset, scratch):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(asset))
    roots = [bpy.data.objects[name] for name in (*NAMES, *NEW, "neutral") if name in bpy.data.objects]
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

    def capture(label, yaw, pitch, center, height, size, aside=0):
        yaw, pitch = math.radians(yaw), math.radians(pitch)
        aim = Vector((aside, 0, center))
        eye = Vector((math.sin(yaw)*math.cos(pitch), -math.cos(yaw)*math.cos(pitch), math.sin(pitch)))
        camera.location = aim + 4 * eye
        camera.rotation_euler = (-eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = size
        camera.data.ortho_scale = height * max(1, size[0] / size[1])
        scene.render.filepath = str(scratch / f"{source}-{label}.png")
        bpy.ops.render.render(write_still=True)

    def show(visible):
        for root in roots:
            for obj in root.children_recursive:
                obj.hide_render = root.name not in visible or (
                    obj.name.endswith("-canteen") and root.name != "ella")

    def expressions(name, center, height=.40):
        uvs = bpy.data.objects[f"{name}-face"].data.uv_layers.active.data
        original = [loop.uv.x for loop in uvs]
        for i, mood in enumerate(MOODS):
            for loop, u in zip(uvs, original):
                loop.uv.x = u + i / len(MOODS)
            capture(f"{name}-{mood}", 5, 2, center, height, (126, 128))
        for loop, u in zip(uvs, original):
            loop.uv.x = u

    if source == "CH-03":
        for name in NEW:
            show({name})
            for label, yaw, pitch in TURNS:
                capture(f"{name}-{label}", yaw, pitch, .51, 1.15, (292, 420))
            expressions(name, .8, .46)
        cast = (*NAMES, *NEW)
        for i, name in enumerate(cast):
            bpy.data.objects[name].location.x = (i - 2) * .66
        show(set(cast))
        for label, yaw, pitch, height in (("lineup", 0, 0, 1.16), ("lineup-map", 0, 45, 1.3)):
            capture(label, yaw, pitch, .53, height, (1110, 380))
        return

    for current in roots:
        name = current.name
        if name in NEW:
            continue
        show({name})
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
                capture(f"{name}-{i}", 22, 5, .5, 1.15, (146, 210))
            continue
        for i, (yaw, pitch) in enumerate(((0, 0), (38, 8), (28, 45))):
            capture(f"{name}-{i}", yaw, pitch, .51, 1.15, (146, 210))
        expressions(name, .89 if name == "ryan" else .84)


def blender(executable, source, asset, scratch):
    subprocess.run([executable, "-b", "--factory-startup", "--threads", "8",
                    "--python-exit-code", "1", "--python", __file__, "--",
                    source, str(asset), str(scratch)], check=True)


def board(scratch, evidence):
    from PIL import Image, ImageDraw, ImageFont

    paper = "#f5f0e7"
    ink = "#393831"
    font = ImageFont.load_default(size=16)

    def sheet(filename, headings, rows, size):
        w, h = size
        page = Image.new("RGB", (136 + len(headings)*w, 38 + len(rows)*h), paper)
        draw = ImageDraw.Draw(page)
        for col, title in enumerate(headings):
            draw.text((136+(col+.5)*w, 20), title, fill=ink, font=font, anchor="mm")
        for row, (label, tiles) in enumerate(rows):
            top = 38 + row*h
            draw.text((12, top + h/2), label, fill=ink, font=font, anchor="lm")
            for col, tile in enumerate(tiles):
                if tile is None:
                    continue
                if not isinstance(tile, Image.Image):
                    tile = Image.open(scratch / f"{tile}.png")
                tile = tile.convert("RGBA")
                page.paste(tile, (136+col*w + (w - tile.width)//2, top + (h - tile.height)//2), tile)
        page.save(evidence / filename, quality=91, method=6)

    return sheet


def fe02(args):
    scratch = Path(tempfile.mkdtemp(prefix="fe02-comparison-"))
    evidence = ROOT / "docs/tasks/post-p3.5/evidence/FE-02"
    evidence.mkdir(parents=True, exist_ok=True)
    for source, asset in [
        ("CH-01", ROOT / "demos/visual-demos/residents-clay/assets/residents-clay.glb"),
        ("FE-02", PRODUCTION),
    ]:
        blender(args.blender, source, asset, scratch)
    sheet = board(scratch, evidence)
    pairs = [(name, source) for name in NAMES for source in ("CH-01", "FE-02")]
    sheet("figures.webp", VIEWS, [(f"{name.title()}  {src}", [f"{src}-{name}-{i}" for i in range(3)])
                                  for name, src in pairs], (146, 210))
    sheet("expressions.webp", [m.title() for m in MOODS],
          [(f"{name.title()}  {src}", [f"{src}-{name}-{m}" for m in MOODS]) for name, src in pairs],
          (126, 128))
    sheet("neutral.webp", ("A", "B"), [("D7 neutral", ["FE-02-neutral-0", "FE-02-neutral-1"])],
          (146, 210))


def ch03(args):
    import io

    from PIL import Image

    scratch = Path(tempfile.mkdtemp(prefix="ch03-comparison-"))
    evidence = ROOT / "docs/tasks/post-p3.5/evidence/CH-03"
    evidence.mkdir(parents=True, exist_ok=True)
    blender(args.blender, "CH-03", PRODUCTION, scratch)

    def drawing(name):
        blob = subprocess.run(["git", "show", f"{args.sheets}:docs/tasks/post-p3.5/evidence/CH-02/{name}.png"],
                              cwd=ROOT, check=True, capture_output=True).stdout
        return Image.open(io.BytesIO(blob)).convert("RGB")

    def fit(tile, size):
        tile.thumbnail(size, Image.LANCZOS)
        return tile

    sheet = board(scratch, evidence)
    # Sheet crops: four body views on the upper row, five heads on the lower row.
    bodies = {"leo": ((55, 405), (425, 735), (785, 1035), (1115, 1465)),
              "hana": ((65, 405), (435, 735), (775, 1015), (1110, 1460))}
    heads = {"leo": (45, 340, 630, 920, 1210), "hana": (25, 325, 610, 905, 1200)}
    for name in NEW:
        page = drawing(name)
        turns = [fit(page.crop((x0, 0, x1, 660)), (292, 420)) for x0, x1 in bodies[name]]
        sheet(f"{name}.webp", [label for label, _, _ in TURNS],
              [(f"{name.title()}  CH-02", [*turns, None]),
               (f"{name.title()}  CH-03", [f"CH-03-{name}-{label}" for label, _, _ in TURNS])], (292, 420))
        faces = [fit(page.crop((x, 668, x + 300, 1010)), (126, 128)) for x in heads[name]]
        sheet(f"{name}-expressions.webp", [m.title() for m in MOODS],
              [(f"{name.title()}  CH-02", faces),
               (f"{name.title()}  CH-03", [f"CH-03-{name}-{m}" for m in MOODS])], (126, 128))
    sheet("lineup.webp", ("Ella, Mia, Ryan, Leo, Hana",),
          [("CH-02 cast", [fit(drawing("cast"), (1110, 420))]), ("CH-03 clay", ["CH-03-lineup"]),
           ("Map 45°", ["CH-03-lineup-map"])], (1110, 420))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True)
    parser.add_argument("--task", choices=("FE-02", "CH-03"), default="FE-02")
    parser.add_argument("--sheets", default="origin/task/CH-02-resident-sheets",
                        help="Git revision that holds the CH-02 design sheets")
    args = parser.parse_args()
    (fe02 if args.task == "FE-02" else ch03)(args)


if __name__ == "__main__":
    if "--" in sys.argv:
        source, asset, scratch = sys.argv[sys.argv.index("--") + 1:]
        render(source, Path(asset), Path(scratch))
    else:
        main()
