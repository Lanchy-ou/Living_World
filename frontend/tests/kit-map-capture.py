"""Capture evidence sheets of the generated map page (MAP-01).

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5223 --strictPort` (pass another port with `--url`).

For each seed:
- `seed<N>_field.webp`: the whole map at the Field stop, by day and at night;
- `seed<N>_<spot>.webp` for the town, the river mouth, the snow line (where a river leaves
  the snow) and the town edge with the most forest beyond it: the Map, Mid and Close stops
  there, by day and at night.
With `--hard`, `hard_<NN>.webp`: every patch of the hard-case board (`view=hard`) at the Mid
stop (a crop at full size) and the Close stop (a crop at half size), by day and at night.
`report.json` records, per frame, the triangles drawn (a frame without the shadow map),
draw calls, the median time from one frame to the next over 240 frames, the graphics
adapter, and the map's own numbers (generation time, hash, pieces, joiners).

Chrome runs headless, so frames are not held to a visible window, but they still follow
the display's refresh: 6.1 ms (164 a second) is the fastest frame this setup hands out.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SIZE = (1600, 1000)
HOURS = (("day", 14), ("night", 23))
PAPER, INK = (255, 249, 235), (40, 34, 28)
SPOTS = ("town", "mouth", "snowline", "edge")
CROP = (560, 350)
PER_SHEET, PER_ROW = 12, 3
STOPS = ("Map", "Mid", "Close")


def tag(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((6, 4), text)
    draw.rectangle((box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3), fill=PAPER)
    draw.text((6, 4), text, fill=INK)
    return picture


def stack(pictures, gap=6):
    out = Image.new("RGB", (max(p.width for p in pictures), sum(p.height for p in pictures) + gap * (len(pictures) - 1)), PAPER)
    y = 0
    for picture in pictures:
        out.paste(picture, (0, y))
        y += picture.height + gap
    return out


def beside(pictures, gap=6):
    out = Image.new("RGB", (sum(p.width for p in pictures) + gap * (len(pictures) - 1), max(p.height for p in pictures)), PAPER)
    x = 0
    for picture in pictures:
        out.paste(picture, (x, 0))
        x += picture.width + gap
    return out


def headed(text, picture):
    head = Image.new("RGB", (picture.width, 22), PAPER)
    ImageDraw.Draw(head).text((6, 4), text, fill=INK)
    return stack([head, picture])


def shoot(page, url, query, measure):
    """Open the page with `query`, wait for it, and return the screenshot and the page's numbers."""
    page.goto(url + "/maps.html?" + urlencode({**query, "bare": 1}))
    page.wait_for_selector("body[data-ready='1']", timeout=180000)
    if measure:
        page.wait_for_function("mapKit.measure().frames >= 240", timeout=180000)
    page.wait_for_timeout(400)
    picture = Image.open(BytesIO(page.screenshot())).convert("RGB")
    numbers = page.evaluate("({ ...mapKit.measure(), map: mapKit.map })")
    numbers["map"]["hard"] = len(numbers["map"]["hard"])
    return picture, numbers


def hard(page, url, out, quality):
    """The hard-case sheets: every patch at Mid and Close, by day and at night."""
    crops = {}
    for stop, scale in (("Mid", 1), ("Close", 2)):
        for time, hour in HOURS:
            page.goto(url + "/maps.html?" + urlencode({"view": "hard", "stop": stop, "hour": hour, "bare": 1}))
            page.wait_for_selector("body[data-ready='1']", timeout=180000)
            cases = page.evaluate("mapKit.board")
            w, h = CROP[0] * scale, CROP[1] * scale
            clip = {"x": (SIZE[0] - w) / 2, "y": (SIZE[1] - h) / 2, "width": w, "height": h}
            for case in cases:
                page.evaluate("([x, z]) => mapKit.look(x, z)", [case["x"], case["z"]])
                page.wait_for_timeout(300)
                picture = Image.open(BytesIO(page.screenshot(clip=clip))).convert("RGB")
                crops.setdefault(case["name"], []).append(tag(picture.resize(CROP, Image.LANCZOS), f"{stop}, {time}"))
    names = list(crops)
    for first in range(0, len(names), PER_SHEET):
        blocks = [headed(name, stack([beside(crops[name][0:2]), beside(crops[name][2:4])])) for name in names[first:first + PER_SHEET]]
        rows = [beside(blocks[k:k + PER_ROW]) for k in range(0, len(blocks), PER_ROW)]
        number = first // PER_SHEET + 1
        headed(f"hard_{number:02d}: hard cases {first + 1} to {first + len(blocks)} of {len(names)} (Mid at full size, Close at half size)",
               stack(rows)).save(out / f"hard_{number:02d}.webp", quality=quality, method=6)
    return {"cases": len(names), "sheets": (len(names) + PER_SHEET - 1) // PER_SHEET,
            "order": names}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5223")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", nargs="*", type=int, default=[1, 2, 3])
    parser.add_argument("--sheets", nargs="*", default=["field", *SPOTS], help="field and any of the spots")
    parser.add_argument("--stops", nargs="*", default=list(STOPS), help="stops of a spot sheet")
    parser.add_argument("--gpu", choices=("default", "low-power"), default="low-power",
                        help="low-power selects the integrated adapter, the budget's reference")
    parser.add_argument("--quality", type=int, default=82, help="WebP quality of the sheets")
    parser.add_argument("--hard", action="store_true", help="the hard-case sheets as well")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    kept = args.out / "report.json"
    report = json.loads(kept.read_text(encoding="utf8")) if kept.exists() else {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.gpu == "low-power" else [])
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=1)
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        for seed in args.seeds:
            for sheet in args.sheets:
                name = f"seed{seed}_{sheet}"
                report[name] = {}
                stops = ("Field",) if sheet == "field" else args.stops
                rows = []
                for stop in stops:
                    frames = []
                    for time, hour in HOURS:
                        query = {"seed": seed, "stop": stop, "hour": hour}
                        if sheet != "field":
                            query["spot"] = sheet
                        # Budgets are measured by day; the night frame is the same geometry.
                        picture, numbers = shoot(page, args.url, query, measure=time == "day")
                        if time == "day":
                            report[name][stop] = numbers
                        frames.append(tag(picture, f"{stop}, {time}"))
                    rows.append(beside(frames))
                numbers = report[name][stops[0]]["map"]
                title = (f"{name}: seed {seed}, hash {numbers['hash']}, {sheet if sheet != 'field' else 'the whole map'}"
                         + (f" at {', '.join(stops)}" if sheet != "field" else " at the Field stop"))
                headed(title, stack(rows)).save(args.out / f"{name}.webp", quality=args.quality, method=6)
                print(name, {stop: (report[name][stop]["triangles"], round(report[name][stop]["frameMs"], 1)) for stop in stops})
        if args.hard:
            report["hard"] = hard(page, args.url, args.out, args.quality)
            print("hard", report["hard"]["cases"], "cases on", report["hard"]["sheets"], "sheets")
        browser.close()
    kept.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8", newline="\n")
    assert not problems, problems


if __name__ == "__main__":
    main()
