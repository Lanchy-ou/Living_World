"""Pack HQ-00 frames without reframing either subject. Run under host Python with Pillow."""

import argparse
from itertools import product
from pathlib import Path

from PIL import Image

STOPS = ("close", "mid", "map")
LIGHTS = ("day", "dusk", "night")
DETAILS = ("roof", "ridge", "eaves", "chimney", "window", "door")
WIDTH, HEIGHT = 2000, 1250


def read(file, copies=1):
    with Image.open(file) as im:
        if im.size != (WIDTH * copies, HEIGHT):
            raise ValueError(f"Unexpected dimensions for {file}")
        return im.convert("RGB")


def join(images, vertical=False):
    w, h = images[0].size
    result = Image.new("RGB", (w, h * len(images)) if vertical else (w * len(images), h))
    for j, im in enumerate(images):
        result.paste(im, (0, h * j) if vertical else (w * j, 0))
    return result


def crop_pair(pair, bounds):
    x, y, r, b = bounds
    return join([pair.crop((x + shift, y, r + shift, b)) for shift in (0, WIDTH)])


def save(folder, name, im, quality=87):
    target = folder / (name + ".webp")
    im.save(target, lossless=quality == 100, method=4, quality=quality)
    print(target.name, target.stat().st_size, flush=True)


def cycles(work, name, model="master"):
    return join([read(work / path / ("cycles-" + name + ".png")) for path in ("baseline", model)])


def rounds(work, folder):
    for step, views in enumerate(
        [("close", "roof"), ("close", "roof", "window"), ("close", "window"), ("window",), ("window",)],
        start=1,
    ):
        for view in views:
            result = cycles(work, f"material-{view}-day", f"study{step}")
            save(folder, f"study-{step}-{view}", result, 84)
    designs = []
    for view in ("front", "side", "street", "top"):
        frames = [read(work / "sketch" / f"{model}-{view}.png") for model in ("baseline", "mass")]
        designs.append(crop_pair(join(frames), (535, 164, 1455, 1104)))
    save(folder, "blockout", join(designs, vertical=True))
    mid = [
        read(work / trial / "studio-material-mid-day.webp", 2) for trial in ("strips", "fittings", "views")
    ]
    cells = [crop_pair(im, (780, 416, 1220, 824)) for im in mid]
    save(folder, "study-mid", join(cells, vertical=True), 100)


def finals(work, folder, runtime):
    views = list(product(STOPS, LIGHTS)) + [(v, "day") for v in DETAILS]
    for view, light in views:
        name = f"material-{view}-{light}"
        shot = work / ("detail" if view in DETAILS else "views")
        if runtime:
            result = read(shot / f"studio-{name}.webp", 2)
        else:
            result = cycles(work, name)
        prefix = "three" if runtime else "cycles"
        save(folder, f"{prefix}-{view}-{light}", result, 89)
        if view == "close" and light == "day":
            save(folder, f"{prefix}-scale", crop_pair(result, (540, 188, 1460, 1128)), 100)
        if view == "mid" and light == "day":
            save(folder, f"{prefix}-mid", crop_pair(result, (780, 416, 1220, 824)), 100)
        if runtime and view in STOPS:
            cove = read(shot / f"cove-{name}.webp", 2)
            save(folder, f"cove-{view}-{light}", cove, 80)
    for mode in ("wire", "grey"):
        name = f"{mode}-close-day"
        if runtime:
            result = read(work / "views" / f"studio-{name}.webp", 2)
        else:
            result = cycles(work, name)
        save(folder, f"{prefix}-{mode}", result, 91)


def controls(work, folder):
    cameras = ("force-close", "views", "force-map")
    mid = [read(work / d / "studio-material-mid-day.webp", 2) for d in cameras]
    cells = [crop_pair(im, (780, 416, 1220, 824)) for im in mid]
    save(folder, "forced-mid", join(cells, vertical=True), 100)
    for view, rect in [("close", (665, 356, 1320, 780)), ("window", (591, 441, 1321, 1116))]:
        name = f"material-{view}-day"
        source = work / ("detail" if view == "window" else "views")
        rows = [cycles(work, name), cycles(work, name, "packed"), read(source / f"studio-{name}.webp", 2)]
        save(folder, "transfer-" + view, join([crop_pair(row, rect) for row in rows], vertical=True), 100)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--set", choices=["rounds", "cycles", "three", "controls", "all"], default="all")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.set in ("rounds", "all"):
        rounds(args.work, args.out)
    if args.set in ("controls", "all"):
        controls(args.work, args.out)
    for group in ("three", "cycles"):
        if args.set in (group, "all"):
            finals(args.work, args.out, group == "three")
    total = sum(f.stat().st_size for f in args.out.glob("*.webp"))
    print("Evidence bytes", total)
    if total > 15_000_000:
        raise ValueError("Evidence exceeds the candidate allowance")


if __name__ == "__main__":
    main()
