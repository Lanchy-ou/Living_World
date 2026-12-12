"""Capture evidence sheets of the village kit from its kit page.

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5231 --strictPort` (pass another port with `--url`).

Each sheet shows one set of the kit page at the Close, Mid and Map stops, by day and at
night, in frames of 1600 x 1000 CSS pixels cropped to the pieces. Close and Mid are shown
at their own size; Map is shown at its own size and enlarged four times without smoothing.
`--near` adds a row nearer than any camera stop, only to judge the sculpt.

`--at X,Z` frames the Close rows at a point of the stage instead of the middle of its pieces,
for a scene wider than the Close stop shows.

For Float line use --only quay quay_repeat --measure. The report samples the actual
1600 x 1000 stage over 240 animation-frame intervals including one forced shadow draw.
Each board also gets its own Close daylight WebP before the sheet is labelled.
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


SAMPLE = """async () => {
  const { stage, set } = window.villageKit;
  const canvas = document.querySelector("#stage");
  const gl = canvas.getContext("webgl2");
  const info = gl.getExtension("WEBGL_debug_renderer_info");
  const gpu = gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
  const batches = [];
  stage.scene.traverseVisible(mesh => {
    if (mesh.isInstancedMesh && (mesh.name === "net_rack" || mesh.name === "quay_pier"))
      batches.push({ node: mesh.name, instances: mesh.count, triangles: mesh.geometry.index.count / 3 });
  });
  const next = () => new Promise(resolve => requestAnimationFrame(resolve));
  const start = await next(), firstFrame = stage.stats.frames, intervals = [];
  let previous = start, peak = 0, peakCalls = 0;
  stage.invalidateShadows();
  for (let i = 0; i < 240; i++) {
    const now = await next();
    intervals.push(now - previous);
    previous = now;
    peak = Math.max(peak, stage.stats.triangles);
    peakCalls = Math.max(peakCalls, stage.stats.calls);
  }
  intervals.sort((a, b) => a - b);
  const { frames, triangles, calls } = stage.stats;
  return { set: set.id, level: stage.rig.level, gpu, width: canvas.width, height: canvas.height,
    dpr: devicePixelRatio, batches, triangles, calls, peak, peakCalls, frames: frames - firstFrame,
    intervals: intervals.length, medianMs: intervals[120], elapsedMs: previous - start,
    fps: intervals.length * 1000 / (previous - start) };
}"""


def frame(page, url, set_id, level, hour, height=None, at=None, report=None, out=None):
    params = {"set": set_id, "level": level, "hour": hour, "bare": 1}
    if height:
        params["height"] = height
    if at:
        params["at"] = f"{at[0]:g},{at[1]:g}"
    page.goto(url + "/kits-village.html?" + urlencode(params))
    page.wait_for_selector("body[data-ready='1']", timeout=60000)
    if report is not None:
        sample = page.evaluate(SAMPLE)
        assert sample["set"] == set_id and sample["level"] == level
        report[f"{level} {hour}"] = sample
    box = page.evaluate("window.villageKit.box()")
    left, top = max(0, round(box["left"])), max(0, round(box["top"]))
    right, bottom = min(SIZE[0], round(box["right"])), min(SIZE[1], round(box["bottom"]))
    picture = Image.open(BytesIO(page.screenshot())).convert("RGB")
    if out and set_id in ("quay", "quay_repeat") and level == "Close" and hour == 14:
        label = "detail" if height else "close"
        picture.save(out / f"{set_id}-{label}.webp", quality=90, method=6)
    return picture.crop((left, top, right, bottom))


def tag(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((6, 4), text)
    draw.rectangle((box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3), fill=PAPER)
    draw.text((6, 4), text, fill=INK)
    return picture


def flow(pictures, width, gap=6):
    """Lay pictures left to right on paper `width` wide, starting a new line when one is full."""
    # A single Map enlargement can be wider than the usual row.
    width = max(width, max(picture.width for picture in pictures))
    lines, line, used = [], [], 0
    for picture in pictures:
        if line and used + picture.width > width:
            lines.append(line)
            line, used = [], 0
        line.append(picture)
        used += picture.width + gap
    lines.append(line)
    heights = [max(p.height for p in line) for line in lines]
    out = Image.new("RGB", (width, sum(heights) + gap * (len(lines) - 1)), PAPER)
    y = 0
    for line, height in zip(lines, heights):
        x = 0
        for picture in line:
            out.paste(picture, (x, y))
            x += picture.width + gap
        y += height + gap
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5231")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="*", help="Set ids to capture (default: every set)")
    parser.add_argument("--at", type=lambda text: tuple(float(v) for v in text.split(",")),
                        help="Frame the Close rows at this point (x,z) of the stage")
    parser.add_argument("--near", type=float, help="Also a day row framed this many tiles high")
    parser.add_argument("--near-only", action="store_true", help="Only the near row, for a quick look")
    parser.add_argument("--gpu", choices=("default", "low-power"), default="low-power",
                        help="low-power selects the integrated adapter, the budget's reference")
    parser.add_argument("--measure", action="store_true", help="sample 240 intervals at each standard stop")
    parser.add_argument("--quality", type=int, default=82, help="WebP quality of the sheets")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.gpu == "low-power" else [])
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=1)
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        page.goto(args.url + "/kits-village.html?bare=1")
        page.wait_for_selector("body[data-ready='1']", timeout=60000)
        sets = page.evaluate("window.villageKit.sets.map(s => ({ id: s.id, title: s.title,"
                             " labels: s.pieces.map(p => p.label) }))")
        for entry in sets:
            name = entry["id"]
            if args.only and name not in args.only:
                continue
            rows = []
            if not args.near_only:
                samples = report.setdefault(name, {}) if args.measure else None
                shots = {(level, time): frame(page, args.url, name, level, hour, report=samples, out=args.out)
                         for level in ("Island", "Mid", "Close") for time, hour in HOURS}
                far = [shots["Island", time] for time, _ in HOURS]
                if args.at:
                    rows = [tag(frame(page, args.url, name, "Close", hour, at=args.at), f"Close, {time}")
                            for time, hour in HOURS]
                else:
                    rows = [tag(shots["Close", time], f"Close, {time}") for time, _ in HOURS]
                rows.append(flow([tag(shots["Mid", time], f"Mid, {time}") for time, _ in HOURS], 1500))
                rows.append(flow(far + [tag(p.resize((p.width * 4, p.height * 4), Image.NEAREST), f"Map x4, {time}")
                                        for p, (time, _) in zip(far, HOURS)], 1500))
            if args.near:
                rows.append(tag(frame(page, args.url, name, "Close", 14, args.near, out=args.out),
                                f"Nearer than Close ({args.near:g} tiles high, kit page only), day"))
            width = max(row.width for row in rows)
            rows = [row if row.width == width else flow([row], width) for row in rows]
            head = Image.new("RGB", (width, 22), PAPER)
            ImageDraw.Draw(head).text((6, 4), f"{name} ({entry['title']}), left to right: " + " | ".join(entry["labels"]),
                                      fill=INK)
            rows.insert(0, head)
            sheet = Image.new("RGB", (width, sum(r.height for r in rows) + 6 * (len(rows) - 1)), PAPER)
            y = 0
            for row in rows:
                sheet.paste(row, (0, y))
                y += row.height + 6
            sheet.save(args.out / f"{name}.webp", quality=args.quality, method=6)
        browser.close()
    if args.measure:
        (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8", newline="\n")
    assert not problems, problems


if __name__ == "__main__":
    main()
