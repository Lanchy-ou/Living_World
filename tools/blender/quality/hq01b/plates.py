"""Assemble the review plates from HQ-00 output, with no camera or light changes."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

NOTES = {
    "round1": ("01   Cut the slope", "The courses separate. Brick ends pierce the tiles and the ridge still reads as a pipe.",
               "Wrap the corners, fold an apron over the cut and taper the rolls."),
    "round2": ("02   Seat the stack", "The flashing covers the stray bricks. The shutter knots repeat and the window highlights look stuck on.",
               "Reverse one stamp, dish the glass and press a worn wave into the smooth doorstep."),
    "round3": ("03   Work the entry", "The amber panes sit behind the frame. The porthole has a jagged inner ring and the ridge looks too smooth.",
               "Turn concentric seats, add throwing marks to the cap and correct the baked roof normals."),
}

DETAILS = ("roof", "ridge", "eaves", "window", "door", "chimney")
STOPS = ("close", "mid", "map")
LIGHTS = ("day", "dusk", "night")
CROPS = {
    "close": (510, 134, 1590, 1124),
    "mid": (764, 410, 1264, 855),
    "map": (910, 552, 1090, 706),
}


def strip(images):
    w, h = images[0].size
    canvas = Image.new("RGB", (len(images)*w, h))
    for i, image in enumerate(images):
        assert image.size == (w, h)
        canvas.paste(image, (i*w, 0))
    return canvas


def publish(root, target):
    target.mkdir(parents=True, exist_ok=True)

    def plate(name, images, crop=None):
        row = strip([p.crop(crop) if crop else p for p in images])
        if name in NOTES:
            title, one, two = NOTES[name]
            sheet = Image.new("RGB", (row.width, row.height+224), "#1D3440")
            sheet.paste(row)
            pen = ImageDraw.Draw(sheet)
            for x, txt in [(56, "Copper Cove   /   VIS-10"), (2056, title)]:
                pen.text((x, row.height+19), txt, font=ImageFont.load_default(size=47), fill="#F3CA88")
            for i, txt in enumerate([one, two]):
                pen.text((56, row.height+88+i*53), txt, font=ImageFont.load_default(size=38), fill="#FCF1DB")
            row = sheet
        path = target/f"{name}.webp"
        if crop:
            row.save(path, lossless=True, method=4)
            with Image.open(path) as decoded:
                assert decoded.tobytes() == row.tobytes()
        else:
            row.save(path, quality=80 if name.startswith("cove-") else 87, method=4)
        print(path.name, path.stat().st_size)

    def cycles(task, view="close", mode="material"):
        path = root/task/f"cycles-{mode}-{view}-day.png"
        with Image.open(path) as source:
            assert source.size == (2000, 1250)
            return source.convert("RGB")

    def browser(context, view, light, mode):
        path = root/("runtime" if context == "studio" else "cove")/f"{context}-{mode}-{view}-{light}.webp"
        with Image.open(path) as source:
            assert source.size == (4000, 1250)
            return [source.crop((x, 0, x+2000, 1250)) for x in (0, 2000)]

    for task in ("block", "round1", "round2", "round3"):
        plate(task, [cycles("baseline"), cycles(task)])
    for task, view in [("round1", "chimney"), ("round2", "window"), ("round3", "door")]:
        plate(f"{task}-{view}", [cycles("baseline", view), cycles(task, view)])
    for view in ("close", *DETAILS):
        plate(f"cycles-{view}", [cycles(t, view) for t in ("baseline", "firedA")])
    # The right pair holds the game mesh constant and changes only the finish.
    for view in ("close", "mid"):
        plate(f"transfer-{view}", [
            cycles("baseline", view), cycles("firedA", view),
            cycles("firedB", view, "grey"), cycles("firedB", view),
        ], CROPS[view])
    with Image.open(root/"controls"/"mid-controls.webp") as controls:
        plate("mid-controls", [controls.crop((x, 0, x+2000, 1250)) for x in range(0, 8000, 2000)],
              CROPS["mid"])
    for view in STOPS:
        for light in LIGHTS:
            for mode in ("material", "grey", "wire"):
                plate(f"{mode}-{view}-{light}", browser("studio", view, light, mode),
                      CROPS[view] if light == "day" or view != "close" else None)
            plate(f"cove-{view}-{light}", browser("cove", view, light, "material"))
    for view in DETAILS:
        plate(f"runtime-{view}", browser("studio", view, "day", "material"))
    total = sum(p.stat().st_size for p in target.glob("*.webp"))
    print("Total", total)
    assert total <= 15_000_000


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    publish(args.root, args.target)
