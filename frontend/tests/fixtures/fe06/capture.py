"""Capture FE-06 evidence from the hand fixture in the Watch scene.

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5213 --strictPort`.

The page is the development view `specimens.html?replay=...` (src/specimens/replay.ts): the
production Watch scene on `tests/fixtures/fe06/hand.json`, without the Watch interface.
Frames are 1600 x 1000 CSS pixels at DPR 1. Each view is taken by day (tick t) and at
night (tick t + 9, the same plate of the fixture). `poses-*` sheets crop every working
resident of every plate from a Close frame centred on it.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SIZE = (1600, 1000)
REPLAY = "tests/fixtures/fe06/hand.json"
NIGHT = 9
PAPER, INK = (255, 249, 235), (40, 34, 28)
#: name, camera stop, tile to centre on, plate (tick by day).
VIEWS = [
    ("camp-mid", "Mid", (38, 35), 1),
    ("camp-island", "Island", None, 1),
    ("deposits-close-west", "Close", (31, 35), 0),
    ("deposits-close-east", "Close", (36, 35), 0),
    ("items-fires-close", "Close", (43, 34), 0),
    ("sites-shelter-close", "Close", (44, 37), 2),
    ("work-close", "Close", (40, 34), 1),
    ("builders-close", "Close", (45, 37), 4),
    ("sleepers-close", "Close", (47, 37), 8),
]
#: The plates of the fixture: what each resident does in a tick (tests/fixtures/fe06/build.mjs).
PLATES = range(9)


def show(page, url, level, at, tick):
    params = {"replay": REPLAY, "level": level, "tick": tick}
    if at:
        params["at"] = f"{at[0]},{at[1]}"
    page.goto(url + "/specimens.html?" + urlencode(params))
    page.wait_for_selector("body[data-ready='1']", timeout=60000)
    page.wait_for_timeout(250)
    return Image.open(BytesIO(page.screenshot())).convert("RGB")


def tag(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((6, 4), text)
    draw.rectangle((box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3), fill=PAPER)
    draw.text((6, 4), text, fill=INK)
    return picture


def row(pictures, gap=6):
    out = Image.new("RGB", (sum(p.width for p in pictures) + gap * (len(pictures) - 1), max(p.height for p in pictures)), PAPER)
    x = 0
    for picture in pictures:
        out.paste(picture, (x, 0))
        x += picture.width + gap
    return out


def stack(pictures, gap=6):
    out = Image.new("RGB", (max(p.width for p in pictures), sum(p.height for p in pictures) + gap * (len(pictures) - 1)), PAPER)
    y = 0
    for picture in pictures:
        out.paste(picture, (0, y))
        y += picture.height + gap
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5213")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="*", help="View names to capture, or `poses` (default: everything)")
    parser.add_argument("--png", action="store_true", help="Write lossless frames, for a close look while working")
    parser.add_argument("--gpu", choices=("default", "low-power"), default="low-power",
                        help="low-power selects the integrated adapter, the budget's reference")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    wanted = lambda name: not args.only or name in args.only
    save = lambda picture, name: picture.save(args.out / (name + (".png" if args.png else ".webp")),
                                              **({} if args.png else {"quality": 86, "method": 6}))
    report = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.gpu == "low-power" else [])
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=1)
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        for name, level, at, plate in VIEWS:
            if not wanted(name):
                continue
            for time, tick in (("day", plate), ("night", plate + NIGHT)):
                picture = show(page, args.url, level, at, tick)
                # What the frame cost and what the layer shows: rows on tiles, fire lights, glow.
                report[f"{name}-{time}"] = page.evaluate(
                    "(() => { const { stage, describe } = window.specimens.scene, { entities } = describe();"
                    " return { triangles: stage.stats.triangles, calls: stage.stats.calls, pieces: entities.pieces.length,"
                    " markers: entities.pieces.filter(p => p.node === null).length,"
                    " lights: entities.lights.map(l => +l.intensity.toFixed(3)), glow: +entities.glow.toFixed(3) }; })()")
                save(tag(picture, f"{name}: {level}, {time} (fixture tick {tick})"), f"{name}-{time}")
        if wanted("poses"):
            for time, shift in (("day", 0), ("night", NIGHT)):
                strips = []
                for plate in PLATES:
                    crops = []
                    tick = plate + shift
                    # One Mid frame tells where everyone is; then a Close frame per resident.
                    show(page, args.url, "Mid", (40, 35), tick)
                    figures = page.evaluate("window.specimens.scene.describe().figures")
                    for figure in figures:
                        tile = (int(figure["x"]), int(figure["z"]))
                        picture = show(page, args.url, "Close", tile, tick)
                        seen = [f for f in page.evaluate("window.specimens.scene.describe().figures") if f["id"] == figure["id"]][0]
                        at = page.evaluate("([x, y, z]) => window.specimens.scene.stage.rig.project(x, y, z)",
                                           [seen["x"], seen["y"] + 0.45, seen["z"]])
                        half = 205
                        box = (round(at["x"]) - half, round(at["y"]) - half, round(at["x"]) + half, round(at["y"]) + half)
                        label = f"{figure['id']}: {seen['stance'] or ('lying' if seen['lying'] else 'standing')}"
                        if seen["holds"]:
                            label += " + " + ", ".join(h.replace("item_", "") for h in seen["holds"])
                        if seen["item"]:
                            label += " (in hand: " + seen["item"].replace("item_", "") + ")"
                        crops.append(tag(picture.crop(box), label))
                    strips.append(row(crops))
                sheet = stack(strips)
                head = Image.new("RGB", (sheet.width, 22), PAPER)
                ImageDraw.Draw(head).text((6, 4), f"FE-06 hand fixture, work stances at Close, {time}: one row per plate"
                                          f" (ticks {shift} to {shift + 8}); Ella, Mia, Ryan", fill=INK)
                save(stack([head, sheet]), f"poses-{time}")
        browser.close()
    if report:
        (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    assert not problems, problems


if __name__ == "__main__":
    main()
