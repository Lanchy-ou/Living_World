"""Compare fresh orthographic GLB renders with the standing views in CH-00."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[3] / "docs/tasks/post-p3.5/evidence"
BACKGROUND = "#f9f4ed"
VIEWS = ("front", "side", "back")
# Windows exclude the perspective drawing and expression row. All outline edges
# and interior air gaps remain inside the windows.
WINDOWS = {
    "ella": [(55, 0, 430, 692), (780, 0, 1090, 692), (1100, 0, 1490, 692)],
    "mia": [(58, 0, 425, 657), (778, 0, 1060, 657), (1095, 0, 1465, 657)],
    "ryan": [(30, 0, 410, 700), (780, 0, 1060, 700), (1095, 0, 1495, 700)],
}


def reference(crop):
    paper = Image.new("RGB", crop.size, crop.getpixel((0, 0)))
    channels = ImageChops.difference(crop, paper).split()
    difference = ImageChops.lighter(ImageChops.lighter(*channels[:2]), channels[2])
    return difference.point(lambda d: 255 if d > 45 else 0)


def align(image, mask, target_height):
    box = mask.getbbox()
    figure, outline = image.crop(box), mask.crop(box)
    width = round(figure.width * target_height / figure.height)
    size = width, target_height
    return figure.resize(size, Image.Resampling.LANCZOS), outline.resize(size, Image.Resampling.NEAREST)


def centered(mask, width):
    result = Image.new("L", (width, mask.height))
    result.paste(mask, ((width - mask.width) // 2, 0))
    return result


def font(size):
    for filename in ("DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(filename, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def compare(name, renders, out):
    sheet = Image.open(EVIDENCE / "CH-00" / f"{name}.png").convert("RGB")
    board = Image.new("RGB", (1200, 560), BACKGROUND)
    draw = ImageDraw.Draw(board)
    draw.text((24, 16), name.capitalize(), fill="#3d302c", font=font(30))
    draw.text((24, 61), "CH-00 drawing   /   CH-01 clay", fill="#675c55", font=font(17))
    for i, (view, window) in enumerate(zip(VIEWS, WINDOWS[name])):
        ref = sheet.crop(window)
        mask = reference(ref)
        target_height = mask.getbbox()[3] - mask.getbbox()[1]
        ref, mask = align(ref, mask, target_height)
        actual = Image.open(renders / f"{name}-{view}.png").convert("RGBA")
        actual, rendered_mask = align(actual, actual.getchannel("A").point(lambda a: 255 if a >= 128 else 0), target_height)
        width = max(mask.width, rendered_mask.width)
        a, b = centered(mask, width), centered(rendered_mask, width)
        score = ImageChops.darker(a, b).histogram()[255] / ImageChops.lighter(a, b).histogram()[255]
        print(f"{name:4s}  {view:5s}  {score:.4f}", flush=True)
        for j, figure in enumerate((ref, actual)):
            figure = figure.resize((round(figure.width * 360 / target_height), 360), Image.Resampling.LANCZOS)
            x = i * 400 + j * 195 + 101 - figure.width // 2
            board.paste(figure, (x, 480 - figure.height), figure if j else None)
        draw.text((i * 400 + 24, 510), f"{view.capitalize()}     IoU  {score:.4f}", fill="#473a36", font=font(19))
        if view == "front":
            thumb = actual.resize((round(actual.width * 32 / actual.height), 32), Image.Resampling.LANCZOS)
            yield thumb, score
        else:
            yield None, score
    board.save(out / f"compare-{name}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default=os.environ.get("BLENDER") or shutil.which("blender") or "E:/Tools/blender-5.2.5-windows-x64/blender.exe")
    parser.add_argument("--out", type=Path, default=EVIDENCE / "CH-01")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    thumbs = Image.new("RGB", (96, 32), BACKGROUND)
    passed = True
    directory = HERE.parent / "build" / "orthographic"
    directory.mkdir(parents=True, exist_ok=True)
    subprocess.run([args.blender, "-b", "-t", "4", "--factory-startup", "--python-exit-code", "1", "--python", str(HERE / "render_views.py"), "--", str(HERE.parent / "assets/residents-clay.glb"), str(directory)], check=True)
    for i, name in enumerate(WINDOWS):
        for thumb, score in compare(name, directory, args.out):
            passed &= score >= .85
            if thumb is not None:
                thumbs.paste(thumb, (32 * i + (32 - thumb.width) // 2, 0), thumb)
    thumbs.save(args.out / "front-32px.png")
    if not passed:
        raise SystemExit("At least one silhouette is below 0.85.")


if __name__ == "__main__":
    main()
