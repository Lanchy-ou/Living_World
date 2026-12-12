"""Mount raw browser frames as matched WebP plates. Both halves use the same native crop."""

import argparse
import json
from pathlib import Path

from capture import LIGHTS, SETS, STOPS
from PIL import Image, ImageDraw, ImageFont

INK = "#253836"
PAPER = "#f7f4eb"
SUB = "#6a7168"
FONT = ImageFont.load_default(size=20)
SMALL = ImageFont.load_default(size=16)


def read(folder, key):
    with Image.open(folder / f"{key}.png") as image:
        return image.convert("RGB")


def pair(folder, key, kit, box):
    a = read(folder, key + "-original").crop(box)
    b = read(folder, key + "-" + kit).crop(box)
    out = Image.new("RGB", (2 * a.width + 2, a.height), PAPER)
    out.paste(a)
    out.paste(b, (a.width + 2, 0))
    return out


def save(image, path, quality):
    path.parent.mkdir(exist_ok=True, parents=True)
    image.save(path, method=5, quality=quality, lossless=quality == 100)
    with Image.open(path) as proof:
        proof.load()
        assert proof.size == image.size and proof.format == "WEBP"


def bounds(folder, name, kit, stop):
    boxes = []
    for version in ("original", kit):
        mask = read(folder, f"{name}-{stop}-day-{version}-mask").convert("L")
        boxes.append(mask.getbbox())
    pad = {"close": 42, "mid": 28, "map": 18}[stop]
    left, top, right, bottom = zip(*boxes)
    return (
        max(0, min(left) - pad),
        max(0, min(top) - pad),
        min(2000, max(right) + pad),
        min(1250, max(bottom) + pad),
    )


def subject(folder, kit, name):
    """One row per light. Pair at Close, then native Mid and Map directly alongside it."""
    crops = {stop: bounds(folder, name, kit, stop) for stop in STOPS}
    close = crops["close"]
    width = {k: (c[2] - c[0]) * 2 + 2 for k, c in crops.items()}
    # The right column fits both smaller stops with native pixels throughout.
    right = max(358, width["mid"], width["map"])
    height = max(close[3] - close[1], sum(crops[k][3] - crops[k][1] + 39 for k in ("mid", "map")))
    out = Image.new("RGB", (width["close"] + right + 62, 3 * (height + 53) + 77), PAPER)
    draw = ImageDraw.Draw(out)
    draw.text((20, 21), name.replace("_", " ").title(), INK, font=FONT)
    draw.text(
        (out.width - 20, 22),
        "ORIGINAL   /   " + kit.upper().replace("HQ", "HQ-") + "     +     NATIVE PIXELS",
        SUB,
        font=SMALL,
        anchor="ra",
    )
    draw.line((20, 57, out.width - 20, 57), "#c4c6b9", width=1)
    for i, light in enumerate(LIGHTS):
        y = 70 + i * (height + 53)
        x = width["close"] + 42
        draw.text((20, y), light.upper() + "     /     CLOSE", INK, font=SMALL)
        draw.text((x, y), "MID", INK, font=SMALL)
        for stop in STOPS:
            frame = pair(folder, f"{name}-{stop}-{light}", kit, crops[stop])
            if stop == "map":
                y += crops["mid"][3] - crops["mid"][1] + 45
                draw.text((x, y), "MAP", INK, font=SMALL)
            out.paste(frame, (20 if stop == "close" else x, y + 27))
    return out


def board(folder, key, kit):
    frame = pair(folder, key, kit, (0, 0, 2000, 1250))
    out = Image.new("RGB", (4002, 1302), PAPER)
    out.paste(frame, (0, 52))
    draw = ImageDraw.Draw(out)
    name, stop, light = key.split("-")
    for x, title in ((20, "ORIGINAL"), (2022, kit.upper().replace("HQ", "HQ-"))):
        draw.text(
            (x, 14),
            f"{name.upper()}     /     {stop.upper()}     /     {light.upper()}      +      {title}",
            INK,
            font=FONT,
        )
    return out


def album(folder, kit, out, quality=91, boards=("cove", "village"), names=None, lights=LIGHTS):
    lots = json.loads((SETS / kit / "kit.json").read_bytes())["lots"]
    for name in names or lots:
        save(subject(folder, kit, name), out / f"{name}.webp", quality)
    for scene in boards:
        for stop in STOPS:
            for light in lights:
                key = f"{scene}-{stop}-{light}"
                save(board(folder, key, kit), out / f"{key}.webp", min(quality, 87))
    files = list(out.glob("*.webp"))
    size = sum(p.stat().st_size for p in files)
    print(len(files), "plates", size, "bytes")
    assert size <= 20_000_000


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--kit", default="hq05")
    parser.add_argument("--boards", nargs="*", default=["cove", "village"])
    parser.add_argument("--quality", type=int, default=91)
    args = parser.parse_args()
    album(args.input, args.kit, args.out, args.quality, args.boards)
