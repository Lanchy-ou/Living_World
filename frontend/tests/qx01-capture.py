"""QX-01 captures and measurements: Watch quality levers, side by side, on a chosen GPU.

Requires Playwright, Pillow and a Chrome executable, like fe07-capture.py, whose viewer
helpers it reuses. It serves a production build (`--dist`) or drives a running viewer
(`--url`), opens the bundled showcase replay in Watch once per variant, and writes
comparison sheets and a JSON report:

    python tests/qx01-capture.py --chrome <chrome.exe> --dist dist --out <folder> --prefix <name>
        --gpu low|high|default --variants "today=;ratio2=qx-ratio=2;..." [--dsf 1.25]
        [--only shots,fps] [--stops island,mid,close] [--raw <folder>] [--cost]

A variant is `name=query`, where the query is the `qx-` switches of
`src/render3d/quality.ts` (`today=` is Watch with no switch). The first variant is the
"before" column of every sheet. `--groups "ratio=today,ratio 2;shadow=today,tight fit"`
captures every variant once and writes one set of sheets per group, named after the group.

Sections:
  shots  Day (tick 36) and Night (tick 90) at Island, and at Mid and Close on the FE-07
         places plus the densest Mid place. One sheet per stop and time: a row per place,
         a column per variant, each cell a crop of the middle of the frame at the capture's
         own resolution (never scaled). The report holds triangles and draw calls of each
         still frame.
  fps    Headed, playing at 16 ticks per second for 6 s at Island and at the densest Mid and
         Close places, in `--samples` rounds; each round opens every variant once, so a busy
         spell on the machine shows as a difference between rounds. The most triangles and
         draw calls of any frame, and the median and 1%-low (mean of the slowest 1 percent)
         interval between animation frames, which a display paces to its refresh. With
         `--cost` each frame ends by reading one pixel back, which waits for the GPU; the
         time from the frame's start to that point is the work of the frame (page script
         and GPU, without the browser's own compositing), and its median and 1%-low are
         reported as `workMs` and `workLow1Ms`. A sample from a covered or background window
         (under 5 frames a second) is taken again.
  adapter  Only the WebGL adapter each variant gets (for `--gpu default`: what the page's
         own `powerPreference` selects).

`--raw` also keeps every full frame as a PNG. `--compare A B` compares two such folders
pixel by pixel, file names alike (used for "no switch draws as on main" and for the
two GPUs); with `--out` it writes the result to that file.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageStat
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cw = load("capture_watch", "capture-watch.py")
fe07 = load("fe07_capture", "fe07-capture.py")

EXAMPLES = HERE.parent / "public/examples"
REPLAY = "showcase-day1"
TIMES = [("day", 36), ("night", 90)]
#: The FE-07 places and the densest Mid place of its sweep.
PLACES = fe07.PLACES + [("densest Mid place", (42, 37))]
#: Where the frame rate is sampled: (stop index, tile). FE-07's densest Mid and Close places.
FPS_PLACES = [("island", 0, None), ("mid", 1, (42, 37)), ("close", 2, (41, 47))]
STOPS = {"island": 0, "mid": 1, "close": 2}
GPU_FLAGS = {"low": ["--force_low_power_gpu"], "high": ["--force_high_performance_gpu"], "default": []}

SAMPLE = """async ([sampleMs, sync]) => {
  const el = document.querySelector('.clay-stage canvas');
  // Reading one pixel back waits for the GPU to finish everything drawn so far.
  const gl = el.getContext('webgl2'), pixel = new Uint8Array(4);
  const click = label => document.querySelector(`[aria-label="${label}"]`).click();
  const frame = () => new Promise(r => requestAnimationFrame(r));
  click('First tick');
  await frame(); await frame();
  const startFrames = el.renderStats.frames, gaps = [], work = [], ticks = [];
  let triangles = 0, calls = 0;
  click('Play');
  let last = await frame();
  const start = last;
  while (last - start < sampleMs) {
    // The stage's own frame callback was queued first, so the frame is drawn by now.
    const now = await frame();
    if (sync) { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel); work.push(performance.now() - now); }
    gaps.push(now - last); last = now;
    triangles = Math.max(triangles, el.renderStats.triangles); calls = Math.max(calls, el.renderStats.calls);
    const t = Number(el.dataset.tick); if (ticks[ticks.length - 1] !== t) ticks.push(t);
  }
  const frames = el.renderStats.frames - startFrames;
  click('Pause');
  const round = n => Math.round(n * 100) / 100;
  const middle = list => round(list.sort((a, b) => a - b)[list.length >> 1]);
  const low1 = list => { const slow = list.sort((a, b) => a - b).slice(-Math.max(1, Math.round(list.length / 100)));
    return round(slow.reduce((a, b) => a + b, 0) / slow.length); };
  return { frames, fps: round(frames * 1000 / (last - start)), medianMs: middle(gaps), low1Ms: low1(gaps),
    ...sync && { workMs: middle(work), workLow1Ms: low1(work) },
    maxTriangles: triangles, maxDrawCalls: calls, ticksShown: ticks.length,
    everyTickInOrder: ticks.slice(1).every((t, i) => t === ticks[i] + 1) };
}"""

REFRESH = """async () => {
  const frame = () => new Promise(r => requestAnimationFrame(r));
  const gaps = []; let last = await frame();
  while (gaps.length < 120) { const now = await frame(); gaps.push(now - last); last = now; }
  gaps.sort((a, b) => a - b);
  return Math.round(10000 / gaps[gaps.length >> 1]) / 10;
}"""

BUFFER = """(() => { const c = document.querySelector('.clay-stage canvas');
  return { width: c.width, height: c.height, devicePixelRatio: window.devicePixelRatio }; })()"""


class Viewer(cw.Viewer):
    """capture-watch's viewer at a chosen device pixel ratio, with a variant's query."""

    def __init__(self, browser, url, size, scenes, dsf, query):
        super().__init__(browser, url + ("?" + query if query else ""), size, scenes)
        self.page.close()
        self.page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=dsf)
        self.page.on("pageerror", lambda e: self.problems.append(str(e)))
        self.page.on("console", lambda m: self.problems.append(m.text) if m.type in ("error", "warning") else None)


def stop_at(v, level, tile=None):
    v.stop(level)
    if tile:
        fe07.centre(v, tile)
    # Shadows and scatter follow the camera on the next frames.
    v.settle()
    v.page.wait_for_timeout(250)


def crop(picture, size):
    w, h = picture.size
    cw_, ch = min(size[0], w), min(size[1], h)
    left, top = (w - cw_) // 2, (h - ch) // 2
    return picture.crop((left, top, left + cw_, top + ch))


def label(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((8, 6), text)
    draw.rectangle((box[0] - 5, box[1] - 3, box[2] + 5, box[3] + 3), fill="#fff8ea")
    draw.text((8, 6), text, fill="#1d2b2f")
    return picture


def sheet(rows):
    """Cells side by side at their own size: one row per place, one column per variant."""
    w, h = rows[0][0].size
    out = Image.new("RGB", (len(rows[0]) * w + (len(rows[0]) - 1) * 4, len(rows) * h + (len(rows) - 1) * 4), "#132b30")
    for j, row in enumerate(rows):
        for i, cell in enumerate(row):
            out.paste(cell, (i * (w + 4), j * (h + 4)))
    return out


def compare(a, b, out=None):
    a, b = Path(a), Path(b)
    result = {}
    for file in sorted(a.glob("*.png")):
        other = b / file.name
        if not other.exists():
            result[file.name] = "missing"
            continue
        diff = ImageChops.difference(Image.open(file).convert("RGB"), Image.open(other).convert("RGB"))
        histogram = diff.convert("L").histogram()
        result[file.name] = {"differing pixels": sum(histogram[1:]), "pixels": sum(histogram),
                             "pixels differing by more than 8 of 255": sum(histogram[9:]),
                             "largest channel difference": max(hi for _, hi in diff.getextrema()),
                             "mean channel difference": round(sum(ImageStat.Stat(diff).mean) / 3, 4)}
    same = all(isinstance(r, dict) and r["differing pixels"] == 0 for r in result.values())
    summary = {"files": len(result), "identical": same,
               "largest mean channel difference": max((r["mean channel difference"] for r in result.values() if isinstance(r, dict)), default=None),
               "largest share of pixels differing by more than 8": max((round(r["pixels differing by more than 8 of 255"] / r["pixels"], 6)
                                                                        for r in result.values() if isinstance(r, dict)), default=None)}
    text = json.dumps({"summary": summary, "files": result}, indent=2)
    if out:
        Path(out).write_text(text + "\n", encoding="utf8")
    print(json.dumps(summary, indent=2))
    return 0 if same else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"))
    parser.add_argument("--chrome")
    parser.add_argument("--url", help="A running viewer (a dev server)")
    parser.add_argument("--dist", help="Serve this production build instead of --url")
    parser.add_argument("--out")
    parser.add_argument("--prefix", default="qx01")
    parser.add_argument("--gpu", choices=sorted(GPU_FLAGS), default="low")
    parser.add_argument("--variants", default="today=")
    parser.add_argument("--groups", help="name=variant,variant;... : a set of sheets per group (default: one set of all variants)")
    parser.add_argument("--only", default="shots")
    parser.add_argument("--stops", default="island,mid,close")
    parser.add_argument("--times", default="day,night")
    parser.add_argument("--dsf", type=float, default=1.25,
                        help="Device pixels per CSS pixel of the captured page (shots); 1.25 is the owner's display")
    parser.add_argument("--fps-dsf", type=float, default=1, help="The same for the fps windows (CV-T09 uses 1)")
    parser.add_argument("--crop", default="600x440", help="Cell size in captured pixels at Mid and Close")
    parser.add_argument("--island-crop", default="900x560")
    parser.add_argument("--quality", type=int, default=86)
    parser.add_argument("--raw", help="Also keep every full frame as a PNG in this folder")
    parser.add_argument("--cost", action="store_true", help="fps: wait for the GPU in every frame and report the frame's work")
    parser.add_argument("--samples", type=int, default=3)
    args = parser.parse_args()
    if args.compare:
        return compare(*args.compare, args.out)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    raw = Path(args.raw) if args.raw else None
    if raw:
        raw.mkdir(parents=True, exist_ok=True)
    only, stops, times = set(args.only.split(",")), args.stops.split(","), args.times.split(",")
    variants = [tuple(item.split("=", 1)) for item in args.variants.split(";")]
    size = lambda text: tuple(int(n) for n in text.split("x"))
    server = None
    if args.dist:
        server, args.url = cw.serve(Path(args.dist))
    report = {"gpu flag": args.gpu, "variants": dict(variants)}
    with sync_playwright() as p:
        if "shots" in only or "adapter" in only:
            browser = p.chromium.launch(executable_path=args.chrome, headless=True, args=GPU_FLAGS[args.gpu])
            frames = {}
            section = report["shots"] = {"page": f"1600 x 1000 CSS pixels, device pixel ratio {args.dsf}"}
            for name, query in variants:
                v = Viewer(browser, args.url, (1600, 1000), EXAMPLES, args.dsf, query)
                v.open(REPLAY, "en")
                mine = section[name] = {"adapter": v.gpu(), "drawing buffer": v.page.evaluate(BUFFER)}
                if "shots" in only:
                    for time, tick in TIMES:
                        if time not in times:
                            continue
                        v.seek(tick)
                        for stop in stops:
                            for caption, tile in ([("whole island", None)] if stop == "island" else PLACES):
                                stop_at(v, STOPS[stop], tile)
                                key = f"{stop}-{time}-" + ("island" if tile is None else f"{tile[0]}_{tile[1]}")
                                mine[key] = fe07.counts(v)
                                frames[name, key] = (v.shot(), caption)
                                if raw:
                                    frames[name, key][0].save(raw / f"{args.prefix}-{name}-{key}.png")
                mine["problems"] = v.problems
                v.page.close()
            browser.close()
            groups = ([(group.split("=", 1)[0], group.split("=", 1)[1].split(",")) for group in args.groups.split(";")]
                      if args.groups else [("", [name for name, _ in variants])])
            for group, columns in groups if "shots" in only else []:
                for stop in stops:
                    cell = size(args.island_crop if stop == "island" else args.crop)
                    for time, tick in TIMES:
                        if time not in times:
                            continue
                        keys = [key for (name, key) in frames if name == columns[0] and key.startswith(f"{stop}-{time}-")]
                        rows = [[label(crop(frames[name, key][0].copy(), cell), f"{name} | {stop.title()}, {time}, tick {tick}: {frames[name, key][1]}")
                                 for name in columns] for key in keys]
                        file = "-".join(part for part in (group, args.prefix, stop, time) if part) + ".webp"
                        sheet(rows).save(out / file, quality=args.quality, method=6)
        if "fps" in only:
            flags = ["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"]
            browser = p.chromium.launch(executable_path=args.chrome, headless=False, args=flags + GPU_FLAGS[args.gpu])
            section = report["fps"] = {"page": f"1600 x 1000 CSS pixels, device pixel ratio {args.fps_dsf}, headed",
                                       "waits for the GPU each frame": args.cost, "speed": "16 ticks per second", "sample ms": 6000,
                                       "rounds": args.samples}
            # One sample of every variant per round, so that a busy spell on the machine
            # touches every variant alike and shows as a difference between rounds.
            for round_ in range(args.samples):
                for name, query in variants:
                    v = Viewer(browser, args.url, (1600, 1000), EXAMPLES, args.fps_dsf, query)
                    v.open(REPLAY, "en")
                    mine = section.setdefault(name, {"adapter": v.gpu(), "drawing buffer": v.page.evaluate(BUFFER),
                                                     "refreshHz": [], "problems": []})
                    v.page.get_by_title("16 ticks per second").click()
                    v.page.bring_to_front()
                    mine["refreshHz"].append(v.page.evaluate(REFRESH))
                    for stop, level, tile in FPS_PLACES:
                        if stop not in stops:
                            continue
                        stop_at(v, level, tile)
                        at = mine.setdefault(stop, {"tile": tile, "retaken": 0, "runs": []})
                        for _ in range(7):
                            run = v.page.evaluate(SAMPLE, [6000, args.cost])
                            if run["fps"] >= 5:
                                break
                            # A covered or background window: about one frame a second.
                            at["retaken"] += 1
                            v.page.bring_to_front()
                            v.page.wait_for_timeout(1000)
                        at["runs"].append(run)
                    mine["problems"] += v.problems
                    v.page.close()
            for name, _ in variants:
                for stop, _, _ in FPS_PLACES:
                    if stop not in stops:
                        continue
                    at, runs = section[name][stop], section[name][stop]["runs"]
                    median = lambda key: sorted(r[key] for r in runs)[len(runs) // 2]
                    at.update(maxTriangles=max(r["maxTriangles"] for r in runs), maxDrawCalls=max(r["maxDrawCalls"] for r in runs),
                              fps=median("fps"), lowestFps=min(r["fps"] for r in runs), highestFps=max(r["fps"] for r in runs),
                              medianMs=median("medianMs"), low1Ms=median("low1Ms"))
                    if args.cost:
                        at.update(workMs=median("workMs"), leastWorkMs=min(r["workMs"] for r in runs), workLow1Ms=median("workLow1Ms"))
            browser.close()
    if server:
        server.shutdown()
    (out / f"{args.prefix}-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
