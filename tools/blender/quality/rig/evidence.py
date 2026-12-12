"""Package HQ-00 full-frame previews. Keep source PNGs and lossless pairs in scratch."""
import argparse
from itertools import product
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
RIG = json.loads((ROOT / "frontend/src/kits/quality/rig.json").read_text())
SIZE = (round(RIG["width"] * RIG["dpr"]), round(RIG["height"] * RIG["dpr"]))
STOPS = ("close", "mid", "map")


def centre(image, width=480, height=360):
    x, y = SIZE[0] // 2, SIZE[1] // 2
    return image.crop((x - width // 2, y - height // 2, x + width // 2, y + height // 2))


def lod_sheet(folder):
    """One variable per row. Keep native pixels and the same crop across all columns."""
    details = ("roof", "eaves", "window", "door")
    width, height, gap = 1040, 700, 12
    size = ((width + gap) * len(STOPS) - gap, (height + gap) * len(details) - gap)
    sheet = Image.new("RGB", size, "#172925")
    for i, lod in enumerate(STOPS):
        for j, view in enumerate(details):
            with Image.open(folder / lod / f"eevee-material-{view}-day.png") as image:
                sheet.paste(centre(image, width, height), ((width + gap) * i, (height + gap) * j))
    return sheet


def frames(blender, runtime):
    for engine, mode, view, light in product(
        ["eevee", "cycles", "three", "cove"], ["material", "grey", "wire"],
        RIG["views"], ["day", "dusk", "night"]
    ):
        key = f"{mode}-{view}-{light}"
        if engine == "cove":
            if mode != "material" or view not in STOPS:
                continue
            source = runtime / f"cove-{key}.webp"
        elif engine == "three":
            source = runtime / f"studio-{key}.webp"
        else:
            source = blender / f"{engine}-{key}.png"
        with Image.open(source) as image:
            if image.size == (2 * SIZE[0], SIZE[1]) and engine in {"three", "cove"}:
                # The reference is always the left half in quality-capture.py.
                image = image.crop((0, 0, *SIZE))
            if image.size != SIZE:
                raise ValueError(f"Unexpected dimensions for {source}")
            yield f"{engine}-{key}", image, engine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--forced", type=Path, help="folder of forced close, mid and map PNG sets")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, image, engine in frames(args.blender, args.runtime):
        dest = args.out / f"{name}.webp"
        image.save(dest, quality=76 if engine == "cove" else 82, method=4)
        total += dest.stat().st_size
        if engine != "cove" and name.endswith(
            ("-material-roof-day", "-material-window-day", "-material-door-day")
        ):
            lossless = args.out / f"{name}-crop.webp"
            centre(image).save(lossless, lossless=True)
            total += lossless.stat().st_size
    if args.forced:
        sheet = args.out / "lod-crops-day.webp"
        lod_sheet(args.forced).save(sheet, lossless=True)
        total += sheet.stat().st_size
    print(f"Frames and crops: {total:,} bytes")
    if total > 15_000_000:
        raise SystemExit("Over evidence budget")


if __name__ == "__main__":
    main()
