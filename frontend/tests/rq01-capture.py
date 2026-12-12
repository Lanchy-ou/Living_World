"""Capture Watch, or sample headed playback. See RQ-01-report.md for the run list.

Use Python -B, Pillow, Playwright and Chrome. PNG originals stay under LIVING_WORLD_TMP.
Each timing file covers one adapter and DPR. The display probe uses no emulation.
"""
import argparse
import base64
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import runpy
import statistics

from playwright.sync_api import sync_playwright

qx = runpy.run_path(str(Path(__file__).with_name("qx01-capture.py")))
EXAMPLES = qx["EXAMPLES"]
SCRATCH = Path(os.environ["LIVING_WORLD_TMP"]) / "rq01-study"
REPLAYS = {"craft": "craft-scripted", "showcase": "showcase-day1"}
PLACES = {"craft": [None, (34, 30), (38, 31)], "showcase": [None, (48, 21), (16, 13)]}
STOPS = ["island", "mid", "close"]
# Sample the bare WebGL canvas before the browser composites the UI. As in
# capture-watch.py CV-T13, compare the overlay state separately from pixels.
BARE = """() => new Promise(resolve => requestAnimationFrame(() => {
  const el = document.querySelector('.clay-stage canvas');
  const labels = [...document.querySelectorAll('.cue[data-placed="true"], .clay-quantity:not([hidden])')];
  const boxes = labels.map(n => {
    const r = n.getBoundingClientRect();
    return [n.textContent, Math.round(10*r.left), Math.round(10*r.top)];
  });
  resolve([JSON.stringify([el.watchScene, boxes, el.dataset.level, el.dataset.lens]), el.toDataURL()]);
}))"""
FLAGS = "ground press scatter forest light clay water air focus grade smaa ao finish economy".split()
LEAN = "ground scatter forest light"
STANDARD = LEAN + " economy"
COAST = LEAN + " water"
HIGH = COAST + " press clay air finish"
PACKAGES = {"default": "", "standard": STANDARD, "lean": LEAN, "coast": COAST, "high": HIGH,
            "full": HIGH + " grade focus smaa ao"}

# Retain the distribution so median and lower-tail FPS can be recomputed. Never
# insert gl.readPixels in a paced run. Use a separate run for the QX work probe.
SAMPLE = """async ([duration, sync]) => {
  const el = document.querySelector('.clay-stage canvas');
  const gl = el.getContext('webgl2'), pixel = new Uint8Array(4);
  const click = label => document.querySelector('[aria-label="' + label + '"]').click();
  const frame = () => new Promise(r => requestAnimationFrame(r));
  click('First tick');
  await frame(); await frame();
  const gaps = [], work = [], ticks = [];
  let maxTriangles = 0, maxCalls = 0;
  click('Play');
  let last = await frame();
  const start = last, first = el.renderStats.frames;
  while (last - start < duration) {
    const now = await frame();
    if (sync) {
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
      work.push(performance.now() - now);
    }
    gaps.push(now - last);
    last = now;
    maxTriangles = Math.max(maxTriangles, el.renderStats.triangles);
    maxCalls = Math.max(maxCalls, el.renderStats.calls);
    const tick = Number(el.dataset.tick);
    if (ticks.at(-1) !== tick) ticks.push(tick);
  }
  click('Pause');
  return {gaps, work, maxTriangles, maxCalls, frames: el.renderStats.frames - first,
          elapsed: last - start, ticks: ticks.length, firstTick: ticks[0], lastTick: ticks.at(-1),
          skipped: ticks.slice(1).filter((t,i) => t !== ticks[i] + 1)};
}"""


def sample(viewer, sync):
    raw = viewer.page.evaluate(SAMPLE, [6000, sync])
    gaps = [round(t, 3) for t in raw.pop("gaps")]
    work = raw.pop("work")
    fps = sorted(1000 / t for t in gaps)
    raw["elapsed"] = round(raw["elapsed"], 2)
    raw["fps"] = round(1000 * raw["frames"] / raw["elapsed"], 2)
    raw["median"] = round(statistics.median(fps), 2)
    raw["p05"] = round(fps[(len(fps) - 1) // 20], 2)
    raw["intervalsMs"] = dict(sorted(Counter(gaps).items()))
    if sync:
        raw["workMedianMs"] = round(statistics.median(work), 3)
    return raw


def capture(v, folder, replay, out):
    folder.mkdir(exist_ok=True, parents=True)
    for time, tick in qx["TIMES"]:
        v.seek(tick)
        for level, stop in enumerate(STOPS):
            qx["stop_at"](v, level, PLACES[replay][level])
            name = f"{replay}-{time}-{stop}"
            frame = v.shot()
            frame.save(folder / (name + ".png"))
            out[name] = dict(tick=tick, camera=v.scene()["camera"],
                             rgb=hashlib.sha256(frame.tobytes()).hexdigest())
            if folder.name == "default":
                state, data = v.page.evaluate(BARE)
                (folder / (name + "-canvas.png")).write_bytes(base64.b64decode(data.split(",")[1]))
                out[name]["state"] = hashlib.sha256(state.encode()).hexdigest()


def time_run(v, out, work):
    v.page.get_by_title("16 ticks per second").click()
    v.page.bring_to_front()
    out["refreshHz"] = v.page.evaluate(qx["REFRESH"])
    for stop, level, tile in qx["FPS_PLACES"]:
        qx["stop_at"](v, level, tile)
        result = sample(v, work)
        out[stop] = dict(tile=tile, camera=v.scene()["camera"], **result)
        print(stop, result["fps"], result["median"], result["p05"], result["maxTriangles"], flush=True)


def run(args, browser, url):
    probe = browser.new_page(no_viewport=True)
    native = probe.evaluate("() => [devicePixelRatio, screen.width, screen.height]")
    probe.close()
    report = dict(mode=args.mode, chrome=browser.version, gpu=args.gpu, native=native,
                  dpr=args.dpr, viewport=[1600, 1000], speed=16, durationMs=6000, variants={})
    replays = REPLAYS if args.mode == "shots" else [args.replay]
    for name in args.cases.split(","):
        flags = PACKAGES.get(name, name).split()
        assert all(f in FLAGS for f in flags)
        query = "&".join("rq-" + f for f in flags)
        variant = report["variants"][name] = dict(query=query)
        for replay in replays:
            print(args.prefix, name, replay, flush=True)
            v = qx["Viewer"](browser, url, (1600, 1000), EXAMPLES, args.dpr, query)
            v.open(REPLAYS[replay], "en")
            adapter = v.gpu()
            assert ("RTX 3070" if args.gpu == "high" else "Iris(R) Xe") in adapter, adapter
            record = variant[replay] = dict(adapter=adapter, buffer=v.page.evaluate(qx["BUFFER"]))
            if args.mode == "shots":
                capture(v, SCRATCH / args.prefix / name, replay, record)
            elif args.mode == "detail":
                v.seek(36)
                qx["stop_at"](v, 2, PLACES[replay][2])
                record.update(tick=36, camera=v.scene()["camera"], crop=[630, 80, 1210, 760])
                v.shot().crop(record["crop"]).save(SCRATCH / f"{args.prefix}-{name}.png")
            else:
                time_run(v, record, args.mode == "work")
            record["problems"] = v.problems
            v.page.close()
            assert not v.problems, v.problems
        (SCRATCH / (args.prefix + ".json")).write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["shots", "detail", "timing", "work"])
    parser.add_argument("prefix")
    parser.add_argument("--dist", type=Path, default=EXAMPLES.parents[1] / "dist")
    parser.add_argument("--chrome", default="C:/Program Files/Google/Chrome/Application/chrome.exe")
    parser.add_argument("--gpu", default="high", choices=["low", "high"])
    parser.add_argument("--dpr", type=float, default=1)
    parser.add_argument("--cases", default="default")
    parser.add_argument("--replay", choices=REPLAYS, default="showcase")
    args = parser.parse_args()
    SCRATCH.mkdir(exist_ok=True, parents=True)
    server, url = qx["cw"].serve(args.dist.resolve())
    try:
        with sync_playwright() as p:
            flags = ["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"]
            browser = p.chromium.launch(executable_path=args.chrome, headless=args.mode in ("shots", "detail"),
                                        args=flags + qx["GPU_FLAGS"][args.gpu])
            run(args, browser, url)
            browser.close()
    finally:
        server.shutdown()
