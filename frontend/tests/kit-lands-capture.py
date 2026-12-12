"""Capture evidence sheets of the desert, wetland and coast kit from the dev-only kit page.

Use --cove --measure for Copper Cove or --valley --measure for Fern Falls.
It includes pixel-matched ground comparisons and a day/night sheet.

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5241 --strictPort` (pass another port with `--url`).

Each sheet shows one view of the kit page in frames of 1600 x 1000 CSS pixels: the Close and
Mid stops at their own size, and the Map stop at its own size and enlarged four times without
smoothing, by day and at night. `report.json` records the triangles each frame drew.

The stress sheet shows the 256 x 256 field at its four stops with the page's own note, and
`report.json` records what each stop drew: triangles, draw calls, the median time from one
frame to the next over 240 frames, and the graphics adapter. Chrome runs headless here, so
frames are not held to a visible window, but they still follow the display's refresh.

`--sheets` captures some sheets only (names without the landform, and `stress`); `--stops`
limits the stops of those sheets. For Tideline use --landforms coast --sheets map repeat.
With --measure, record 240 frame intervals at each stop, including a shadow redraw.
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
#: Sheets: (name suffix, view, stops, whether labels are drawn).
SHEETS = (("map", "map", ("Close", "Mid", "Map"), False), ("meet", "meet", ("Close", "Mid", "Map"), False),
          ("covers", "cover", ("Close", "Mid", "Map"), True), ("covers_unlabelled", "cover", ("Mid",), False),
          ("edge_pieces", "edge", ("Mid",), True), ("edge_cases", "edges", ("Close", "Mid", "Map"), False),
          ("scatter", "scatter", ("Close", "Mid", "Map"), True), ("scatter_unlabelled", "scatter", ("Mid",), False))
COAST_SHEETS = (("map", "map", ("Close", "Mid", "Map"), False),
                ("repeat", "repeat", ("Close", "Mid", "Map"), False),
                ("covers", "cover", ("Close", "Mid", "Map"), True),
                ("scatter", "scatter", ("Close", "Mid", "Map"), True))
STRESS = ("Field", "Map", "Mid", "Close")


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


# Read the renderer after the stage has drawn each frame. Its normal counts and
# its count including shadow triangles are separate. Request one fresh shadow
# map during the sample even if nothing has moved since the first settled draw.
SAMPLE = """async () => {
  const { stage, view, landform, seed, stop } = kit;
  const next = () => new Promise(resolve => requestAnimationFrame(resolve));
  const start = await next(), intervals = [];
  let previous = start, peak = 0;
  stage.renderer.shadowMap.needsUpdate = true;
  for (let i = 0; i < 240; i++) {
    const now = await next();
    intervals.push(now - previous);
    previous = now;
    peak = Math.max(peak, stage.renderer.info.render.triangles);
  }
  const { triangles, shadowTriangles, calls } = stage.stats;
  intervals.sort((a,b) => a - b);
  return { view, landform, seed, stop, gpu: stage.gpu, width: innerWidth, height: innerHeight,
    dpr: devicePixelRatio, triangles, shadowTriangles, peak, calls, frames: intervals.length,
    medianMs: intervals[120], elapsedMs: previous - start, fps: 240000 / (previous - start) };
}"""


def diorama(page, args, report):
    """The connected diorama, plus matching crops with the same light and camera."""
    board = "valley" if args.valley else "cove"
    main_view = "valley" if args.valley else "harbour"
    comparisons = {"grove": (387, 228), "bend": (382, 230)} if args.valley else {"beach": (210, 306), "garden": (400, 310)}
    views = ("grove", "bend", "ridge", "falls") if args.valley else ("beach", "garden", "lantern")

    def visit(stop, hour, place=main_view):
        query = urlencode(dict(stop=stop, hour=hour, place=place, bare=1))
        page.goto(args.url + f"/kits-{board}.html?" + query)
        page.wait_for_selector("body[data-ready='1']", timeout=60000)
        page.wait_for_function("document.querySelector('canvas').dataset.level === "
                               "(kit.stop === 'Map' ? 'Island' : kit.stop === 'Wide' ? 'Mid' : kit.stop)")
        page.wait_for_timeout(250)

    def photo():
        return Image.open(BytesIO(page.screenshot())).convert("RGB")

    def sample(name, slot):
        if args.measure:
            report.setdefault(name, {})[slot] = page.evaluate(SAMPLE)

    def save(picture, name):
        picture.save(args.out / f"{name}.webp", quality=args.quality, method=6)

    rows = []
    for stop in ("Close", "Mid", "Map"):
        pair = []
        for time, hour in HOURS:
            visit(stop, hour)
            sample(board, f"{stop} {time}")
            photo_at_stop = photo()
            if stop == "Mid":
                save(photo_at_stop, f"{board}-{time}")
            pair.append(tag(photo_at_stop.resize((800, 500), Image.LANCZOS), f"{stop}, {time} (half size)"))
        rows.append(beside(pair))
    save(stack(rows), f"{board}-stops")

    if args.valley:
        for time, hour in HOURS:
            visit("Wide", hour)
            sample(board, f"Wide {time}")
            save(photo(), f"{board}-wide-{time}")

    if args.valley:
        for stop in ("Wide", "Close", "Mid", "Map"):
            for time, hour in HOURS:
                visit(stop, hour, "trail")
                sample("trail", f"{stop} {time}")
                if time != "day":
                    continue
                if stop == "Wide":
                    save(photo(), "trail-wide")
                if stop == "Close":
                    # A flat-ground cull used to drop the area below the lookout.
                    # Include the full displacement range at every trail stop.
                    page.evaluate("""async () => {
                        const {stage, size} = kit;
                        const point = document.querySelector('#point');
                        const next = () => new Promise(resolve => requestAnimationFrame(resolve));
                        for (let i = 0; i <= Number(point.max); i++) {
                            point.value = i;
                            point.dispatchEvent(new Event('input'));
                            await next();
                            await next();
                            const visible = new Set();
                            stage.scene.traverse(o => {
                                if (!o.isInstancedMesh || !o.visible || !o.geometry.attributes.terrain?.getX(0)) return;
                                const m = o.instanceMatrix.array;
                                for (let j = 0; j < o.count; j++) visible.add(m[16*j+12] + ',' + m[16*j+14]);
                            });
                            for (let x = 0; x <= size; x++) for (let z = 0; z <= size; z++) {
                                const foot = stage.rig.project(x, 0, z), top = stage.rig.project(x, 4, z);
                                if (foot.x < 0 || foot.x > innerWidth || foot.y < 0 || top.y > innerHeight) continue;
                                if (!visible.has(x + ',' + z)) throw Error('Missing ground at ' + [i, x, z]);
                            }
                        }
                    }""")
                    frames = []
                    for step, title in ((0, "Foot"), (8, "First bend"), (16, "Second bend"), (23, "Lookout")):
                        page.evaluate("""i => { const p = document.querySelector('#point');
                            p.value = i; p.dispatchEvent(new Event('input')); }""", step)
                        page.wait_for_timeout(250)
                        frames.append(tag(photo().crop((430, 214, 1170, 786)), f"{title}  /  {step}"))
                    save(stack([beside(frames[:2]), beside(frames[2:])]), "trail-positions")
                if stop == "Mid":
                    page.locator('[data-step="23"]').evaluate("el => el.click()")
                    page.wait_for_timeout(250)
                    save(photo(), "trail-lookout")

    # Measure every close preset as well. A retained light or camera change
    # would invalidate a comparison. Toggle just the surface on the live page.
    for place in views:
        for time, hour in HOURS:
            visit("Close", hour, place)
            sample(f"{board}-{place}", f"Close {time}")
            if time != "day":
                continue
            marked = photo()
            save(marked, f"{board}-{place}")
            if place not in comparisons:
                continue
            page.evaluate("kit.setDetail(false)")
            page.wait_for_timeout(200)
            sample("plain", place)
            plain = photo()
            page.evaluate("kit.setDetail(true)")
            page.wait_for_timeout(200)
            assert photo().tobytes() == marked.tobytes(), place
            assert plain.tobytes() != marked.tobytes(), place
            if args.measure:
                assert report["plain"][place]["triangles"] == report[f"{board}-{place}"]["Close day"]["triangles"]
            x, y = comparisons[place]
            box = (x, y, x + 800, y + 660)
            save(beside([tag(plain.crop(box), "Original clay"), tag(marked.crop(box), "Ground detail")]),
                 f"ground-{place}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5241")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--landforms", nargs="*", default=["desert", "wetland"])
    parser.add_argument("--sheets", nargs="*", help="sheet names without the landform; `stress` for the stress sheet")
    parser.add_argument("--stops", nargs="*", help="only these stops of the chosen sheets")
    parser.add_argument("--gpu", choices=("default", "low-power"), default="low-power",
                        help="low-power selects the integrated adapter, the budget's reference")
    parser.add_argument("--quality", type=int, default=80, help="WebP quality of the sheets")
    parser.add_argument("--measure", action="store_true", help="measure 240 frames per static view")
    boards = parser.add_mutually_exclusive_group()
    boards.add_argument("--valley", action="store_true", help="capture Fern Falls and compare surfaces")
    boards.add_argument("--cove", action="store_true", help="capture the joined coast and harbour and compare surfaces")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    kept = args.out / "report.json"
    report = json.loads(kept.read_text(encoding="utf8")) if kept.exists() else {}
    wanted = set(args.sheets) if args.sheets else None
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.gpu == "low-power" else [])
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=1)
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        if args.cove or args.valley:
            diorama(page, args, report)
        for landform in ([] if args.cove or args.valley else args.landforms):
            sheets = COAST_SHEETS if landform == "coast" else SHEETS
            if landform == "valley":
                sheets = (("scatter", "scatter", ("Close", "Mid", "Map"), True),)
            for suffix, view, stops, labelled in sheets:
                if wanted is not None and suffix not in wanted:
                    continue
                if args.stops and not set(stops).intersection(args.stops):
                    continue
                name = f"{landform}_{suffix}"
                rows, report[name] = [], {}
                for stop in stops:
                    if args.stops and stop not in args.stops:
                        continue
                    frames = []
                    for time, hour in HOURS:
                        query = {"view": view, "landform": landform, "stop": stop, "hour": hour, "bare": 0 if labelled and stop != "Map" else 1}
                        page.goto(args.url + "/kits-lands.html?" + urlencode(query))
                        page.wait_for_selector("body[data-ready='1']", timeout=60000)
                        page.wait_for_timeout(250)
                        report[name][f"{stop} {time}"] = page.evaluate(SAMPLE if args.measure else
                            "({ triangles: kit.stage.stats.triangles, calls: kit.stage.stats.calls })")
                        picture = Image.open(BytesIO(page.screenshot())).convert("RGB")
                        if name == "coast_map" and stop == "Close" and time == "day":
                            picture.save(args.out / "tideline.webp", quality=args.quality, method=6)
                        if stop == "Map":
                            # The far stop is small on a kit sheet: crop to the ground and show it again enlarged.
                            box = page.evaluate("kit.box()")
                            picture = picture.crop((max(0, round(box["left"]) - 8), max(0, round(box["top"]) - 8),
                                                    min(SIZE[0], round(box["right"]) + 8), min(SIZE[1], round(box["bottom"]) + 8)))
                            large = picture.resize((picture.width * 4, picture.height * 4), Image.NEAREST)
                            frames += [tag(picture, f"Map, {time}"), tag(large, f"Map x4, {time}")]
                        else:
                            frames.append(tag(picture, f"{stop}, {time}"))
                    rows.append(beside(frames))
                head = Image.new("RGB", (max(row.width for row in rows), 22), PAPER)
                ImageDraw.Draw(head).text((6, 4), name if not labelled else f"{name} (labels are node names)", fill=INK)
                stack([head] + rows).save(args.out / f"{name}.webp", quality=args.quality, method=6)
            if landform in ("coast", "valley") or (wanted is not None and "stress" not in wanted):
                continue
            frames, report[f"{landform}_stress"] = [], {}
            for stop in STRESS:
                page.goto(args.url + "/kits-lands.html?" + urlencode({"view": "stress", "landform": landform, "stop": stop}))
                page.wait_for_selector("body[data-ready='1']", timeout=180000)
                page.wait_for_function("kit.measure().frames >= 240", timeout=180000)
                # The page's note is refreshed every thirty frames.
                page.wait_for_timeout(1500)
                frames.append(tag(Image.open(BytesIO(page.screenshot())).convert("RGB").resize((SIZE[0] // 2, SIZE[1] // 2), Image.LANCZOS),
                                  f"{stop}, day (half size)"))
                report[f"{landform}_stress"][stop] = page.evaluate("({ ...kit.measure(), field: kit.field })")
            stack([beside(frames[:2]), beside(frames[2:])]).save(args.out / f"{landform}_stress.webp", quality=args.quality, method=6)
        browser.close()
    kept.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    assert not problems, problems


if __name__ == "__main__":
    main()
