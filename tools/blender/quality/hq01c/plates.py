"""Pair HQ-00 renders without scaling, colour changes or labels over the art.

Run in the capture Python environment. Leave every full-resolution source in scratch.
The paper studies and the change log are optional for a new final-only capture.
"""

import argparse
from pathlib import Path

from PIL import Image

REVIEWS = {
    1: "The roof reads in courses. Two dark wedges interrupt the valley. The bevel profile cuts "
       "square notches in the step and window rails. Fill the valley and round the mitres.",
    2: "The flashing, boards and sill now meet. Glass reads like a blank yellow card and the ridge "
       "looks extruded. Bring the glass under the wash and add grit to fired clay.",
    3: "The glancing strokes separate the panes and seams remain clear. The house lacks a resident's "
       "touch. Carry the float colours back to the ledge and give the gable a trade sign.",
    4: "The fish and floats hold at Mid. Leaf tips pierce the planter and a muntin stops short of "
       "the sill. Lift the leaves, lengthen the bar and save hidden faces at Mid.",
}
STOPS = ("close", "mid", "map")
INSPECTIONS = ("roof", "ridge", "eaves", "window", "door", "chimney")
LIGHTS = ("day", "dusk", "night")
MODES = ("material", "grey", "wire")
# Identical native-pixel crops include the entire house and Ella on both halves.
CUTS = {"close": (490, 120, 1510, 1140), "mid": (745, 375, 1255, 885),
        "map": (906, 535, 1094, 723)}


def join(folder, key, halves, *, crop=None, lossless=False, caption=None):
    assert all(im.size == (2000, 1250) for im in halves)
    if crop:
        halves = [im.crop(crop) for im in halves]
    w, h = halves[0].size
    pair = Image.new("RGB", (2 * w, h))
    for i, im in enumerate(halves):
        pair.paste(im, (w * i, 0))
    folder.mkdir(parents=True, exist_ok=True)
    exif = Image.Exif()
    if caption:
        exif[270] = caption
    path = folder / f"{key}.webp"
    pair.save(path, quality=89, method=4, lossless=lossless, exif=exif)
    print(path.name, path.stat().st_size, flush=True)


def load(root, folders, file):
    return [Image.open(root / f / f"{file}.png").convert("RGB") for f in folders]


def studies(root, out):
    for view in ("front", "side", "quarter", "top"):
        panels = load(root / "design", ("baseline", "paper"), view)
        join(out, f"block-{view}", panels)
    for i, note in REVIEWS.items():
        for view in ("close", "roof", "window", "door"):
            panels = load(root, ("b5", f"r{i}"), f"cycles-material-{view}-day")
            join(out, f"round-{i}-{view}", panels, caption=note)


def selections():
    for view in STOPS:
        for mode in MODES:
            yield f"{mode}-{view}-day", view
        for light in LIGHTS[1:]:
            yield f"material-{view}-{light}", view
    for view in INSPECTIONS:
        yield f"material-{view}-day", view


def finals(root, out, engine):
    for name, view in selections():
        if engine == "cycles":
            halves = load(root, ("base", "art"), f"cycles-{name}")
        else:
            batch = "runtime" if view in STOPS else "detail"
            with Image.open(root / batch / f"studio-{name}.webp") as pair:
                halves = [pair.crop((x, 0, x + 2000, 1250)) for x in (0, 2000)]
        # Keep twilight and night at Close in their full frames to show the cast shadow.
        crop = CUTS.get(view) if view != "close" or name.endswith("-day") else None
        join(out, f"{engine}-{name}", halves, crop=crop, lossless=bool(crop))
    if engine == "three":
        for view in STOPS:
            for light in LIGHTS:
                key = f"cove-material-{view}-{light}"
                with Image.open(root / "runtime" / f"{key}.webp") as pair:
                    halves = [pair.crop((x, 0, x + 2000, 1250)) for x in (0, 2000)]
                    join(out, key, halves)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scratch", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("sets", nargs="+", choices=("studies", "cycles", "three"))
    args = parser.parse_args()
    for name in args.sets:
        if name == "studies":
            studies(args.scratch, args.out)
        else:
            finals(args.scratch, args.out, name)
    size = sum(p.stat().st_size for p in args.out.glob("*.webp"))
    print(size, "bytes")
    assert size < 15_000_000


if __name__ == "__main__":
    main()
