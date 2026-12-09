"""Capture FE-06 evidence from a display/0.3 replay in the Watch scene.

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5213 --strictPort`.

    python tests/fixtures/fe06/capture.py --chrome <chrome.exe> --out <folder>
        [--set hand|craft] [--only <names>] [--png]

The page is the development view `specimens.html?replay=...` (src/specimens/replay.ts): the
production Watch scene without the Watch interface. Frames are 1600 x 1000 CSS pixels at
DPR 1.

`--set hand` (default) is `tests/fixtures/fe06/hand.json`. Each view is taken by day (tick
t) and at night (tick t + 9, the same plate of the fixture). `poses-*` sheets crop every
working resident of every plate from a Close frame centred on it.

`--set craft` is the bundled run `public/examples/craft-scripted.json`, written to
`craft-*` files and `craft-report.json`. Its views are single frames of the recording; it
builds the shelter after dark, so the site stages exist at night only. `budget` steps
through every tick at each camera stop and reports the busiest frame; `inspector` opens the
run in the app and captures the entity inspector of the Debug drawer in both languages.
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

CRAFT = "examples/craft-scripted.json"
CAMP = (38, 31)
#: name, camera stop, tile to centre on, tick of the craft run.
CRAFT_VIEWS = [
    ("island-gather", "Island", None, 11),
    ("knap-close", "Close", (37, 29), 11),
    ("gather-close", "Close", (30, 35), 11),
    ("axe-close", "Close", CAMP, 54),
    ("cut-close", "Close", (46, 31), 60),
    ("light-close", "Close", CAMP, 78),
    ("fire-mid", "Mid", CAMP, 80),
    ("fire-close", "Close", CAMP, 80),
    ("fire-mid", "Mid", CAMP, 91),
    ("fire-close", "Close", CAMP, 91),
    ("embers-site-marked-close", "Close", CAMP, 94),
    ("island-busiest", "Island", None, 104),
    ("site-stocked-close", "Close", CAMP, 110),
    ("site-worked-mid", "Mid", CAMP, 116),
    ("site-worked-close", "Close", CAMP, 116),
    ("site-nearly-done-close", "Close", CAMP, 118),
    ("shelter-mid", "Mid", CAMP, 123),
    ("shelter-close", "Close", CAMP, 123),
]
#: tick and the row to pick in the entity inspector, by its English name.
INSPECT = [(91, "Campfire"), (118, "Shelter site")]
#: What a frame cost and what the layer shows: rows on tiles, fire lights, glow.
STATE = ("(() => { const { stage, describe } = window.specimens.scene, { entities } = describe();"
         " return { triangles: stage.stats.triangles, calls: stage.stats.calls, pieces: entities.pieces.length,"
         " markers: entities.pieces.filter(p => p.node === null).length,"
         " lights: entities.lights.map(l => +l.intensity.toFixed(3)), glow: +entities.glow.toFixed(3) }; })()")


def is_day(clock, tick):
    hour = (clock["start_hour"] + tick * clock["tick_minutes"] / 60) % 24
    return clock["day_start_hour"] <= hour < clock["day_end_hour"]


def show(page, url, level, at, tick, replay=REPLAY):
    params = {"replay": replay, "level": level, "tick": tick}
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
    parser.add_argument("--set", choices=("hand", "craft"), default="hand")
    parser.add_argument("--only", nargs="*", help="View names to capture, or `poses`, `budget`, `inspector`"
                        " (default: everything of the set)")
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
        if args.set == "craft":
            craft(page, args, wanted, save, report)
        for name, level, at, plate in VIEWS if args.set == "hand" else []:
            if not wanted(name):
                continue
            for time, tick in (("day", plate), ("night", plate + NIGHT)):
                picture = show(page, args.url, level, at, tick)
                report[f"{name}-{time}"] = page.evaluate(STATE)
                save(tag(picture, f"{name}: {level}, {time} (fixture tick {tick})"), f"{name}-{time}")
        if args.set == "hand" and wanted("poses"):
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
        name = "report.json" if args.set == "hand" else "craft-report.json"
        (args.out / name).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
    assert not problems, problems


def craft(page, args, wanted, save, report):
    """The bundled craft run: single frames, the busiest frame of each stop, the inspector."""
    replay = json.loads((Path(__file__).resolve().parents[3] / "public" / CRAFT).read_text(encoding="utf8"))
    clock, ticks = replay["clock"], len(replay["frames"])
    for name, level, at, tick in CRAFT_VIEWS:
        time = "day" if is_day(clock, tick) else "night"
        if not wanted(name):
            continue
        picture = show(page, args.url, level, at, tick, CRAFT)
        report[f"{name}-{time}"] = {"tick": tick, **page.evaluate(STATE)}
        save(tag(picture, f"craft run, {name}: {level}, {time} (tick {tick} of {ticks - 1})"), f"craft-{name}-{time}")
    if wanted("budget"):
        # Every tick at every stop, in one page: seek, let three frames draw, read the renderer.
        for level, at in (("Island", None), ("Mid", CAMP), ("Close", CAMP)):
            show(page, args.url, level, at, 0, CRAFT)
            counts = page.evaluate(
                "async (ticks) => { const { scene, seek } = window.specimens, out = [];"
                " const frame = () => new Promise(done => requestAnimationFrame(done));"
                " for (let tick = 0; tick < ticks; tick++) { seek(tick); await frame(); await frame(); await frame();"
                " out.push(scene.stage.stats.triangles); } return out; }", ticks)
            report[f"budget-{level}"] = {"ticks": ticks, "most_triangles": max(counts), "at_tick": counts.index(max(counts)),
                                         "least_triangles": min(counts)}
    if wanted("inspector"):
        page.goto(args.url + "/")
        page.get_by_role("button", name="EN", exact=True).click()
        page.get_by_role("button", name="Scripted craft", exact=True).click()
        page.wait_for_selector("input[type=number]", timeout=60000)
        for tick, row in INSPECT:
            page.get_by_role("button", name="Watch", exact=True).click()
            box = page.locator("input[type=number]")
            box.fill(str(tick))
            box.press("Enter")
            page.get_by_role("button", name="Debug", exact=True).click()
            if page.get_by_role("tab", name="Entities").count() == 0:
                page.get_by_role("button", name="Entities", exact=True).click()
            page.get_by_role("tab", name="Entities").click()
            panel = page.locator(".entity-panel")
            panel.get_by_role("button", name=row, exact=True).click()
            for language, label in (("en", "EN"), ("zh", "中文")):
                panel.get_by_role("button", name=label, exact=True).click()
                page.wait_for_timeout(200)
                report[f"inspector-{tick}-{language}"] = panel.locator(".entity-detail").inner_text().split("\n")
                save(Image.open(BytesIO(page.screenshot())).convert("RGB"), f"craft-inspector-tick{tick}-{language}")
            panel.get_by_role("button", name="EN", exact=True).click()


if __name__ == "__main__":
    main()
