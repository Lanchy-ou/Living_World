"""RQ-02. Drive the dev page in real Chrome. Write timings only for a verified RTX 3070."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

# Map and shadow passes go through the actual Watch stage. Walk every land centre of
# the FE-07 grids at fixed ticks first, then time playback at each peak in rounds.
SWEEP = """async ticks => {
  const { place, stats, store, rows, scatter, replay, hi } = window.smoothTrial;
  const frame = () => new Promise(requestAnimationFrame);
  const canvas = document.querySelector("canvas");
  const gl = canvas.getContext("webgl2");
  const ext = gl.getExtension("WEBGL_debug_renderer_info");
  const device = gl.getParameter(ext.UNMASKED_RENDERER_WEBGL);
  const files = performance.getEntriesByType("resource")
    .map(entry => new URL(entry.name).pathname).filter(path => path.endsWith(".glb"));
  const grid = {};
  for (const [stop, step] of [["Island", 0], ["Mid", 5], ["Close", 3]]) {
    const tiles = [];
    if (step) {
      for (let z = 2; z < rows.length; z += step)
        for (let x = 2; x < rows[z].length; x += step)
          if (rows[z][x] !== "~") tiles.push([x, z]);
    } else tiles.push(null);
    const places = [];
    for (const tile of tiles) {
      place(stop, tile);
      const triangles = [];
      for (const tick of ticks) {
        store.seek(tick);
        await frame();
        if (+canvas.dataset.tick !== tick || canvas.dataset.level !== stop) throw Error("stale frame");
        triangles.push(stats.triangles);
      }
      places.push({tile, triangles, peak: Math.max(...triangles)});
    }
    grid[stop] = { step, peak: places.reduce((a,b) => a.peak > b.peak ? a : b), places };
  }
  return {device, files, replay, hi, scatter, ticks, grid, dpr: devicePixelRatio,
    viewport: [innerWidth, innerHeight], buffer: [canvas.width, canvas.height]};
}"""

SAMPLE = """async ([stop, tile, duration]) => {
  const {place, stats, store} = window.smoothTrial;
  const frame = () => new Promise(requestAnimationFrame);
  place(stop, tile);
  store.seek(0);
  for (let i = 0; i < 30; i++) await frame();
  const visited = [0];
  const unsubscribe = store.subscribe(() => {
    const tick = store.getState().currentTick;
    if (tick !== visited.at(-1)) visited.push(tick);
  });
  const gaps = [];
  const start = await frame(), first = stats.frames;
  let prev = start, triangles = 0, calls = 0;
  store.play();
  do {
    const now = await frame();
    gaps.push(now - prev);
    prev = now;
    triangles = Math.max(triangles, stats.triangles);
    calls = Math.max(calls, stats.calls);
  } while (prev - start < duration);
  store.pause();
  unsubscribe();
  const frames = stats.frames - first;
  if (frames !== gaps.length || visited.some((t,i) => t !== i)) throw Error("missed frame or tick");
  const elapsed = prev - start;
  gaps.sort((a,b) => a-b);
  const slow = gaps.slice(-Math.ceil(gaps.length / 100));
  const round = n => Math.round(100*n)/100;
  return {stop, tile, triangles, calls, frames, elapsedMs:round(elapsed), fps:round(1000*frames/elapsed),
    speed:store.getState().speed, lastTick:visited.at(-1), medianMs:round(gaps[Math.floor(gaps.length/2)]),
    slowestPercentMs:round(slow.reduce((a,b) => a+b)/slow.length)};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", required=True, help="Loopback Vite root")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--sweep-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome, headless=args.sweep_only,
                                     args=["--force_high_performance_gpu"])
        page = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1.25)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: print(m.text) if m.type == "error" else None)
        for replay in ("craft", "showcase"):
            page.goto(f"{args.url.rstrip('/')}/smooth.html?view=island&replay={replay}")
            page.wait_for_function("window.smoothTrial || document.querySelector('output')?.value.includes('Error')")
            page.bring_to_front()
            # Watch starts on tick zero. Change ticks for every sample, including
            # the first one, so a cached shadow cannot hide the cost of a redraw.
            data = page.evaluate(SWEEP, [36, 90, 120, 0])
            print(replay, data["device"], data["files"], flush=True)
            assert not errors and "RTX 3070" in data["device"], errors or data["device"]
            assert len(data["files"]) == (5 if replay == "craft" else 3)
            assert all(path.startswith("/specimens/clay/hi/") for path in data["files"])
            print({k: v["peak"] for k, v in data["grid"].items()}, flush=True)
            data.update(chrome=browser.version, headed=not args.sweep_only, runs=[])
            if not args.sweep_only:
                for i in range(args.rounds):
                    for stop, grid in data["grid"].items():
                        run = page.evaluate(SAMPLE, [stop, grid["peak"]["tile"], 6000])
                        print(i, run, flush=True)
                        data["runs"].append(run)
            assert not errors, errors
            (args.out / f"timing-{replay}.json").write_text(json.dumps(data, indent=2) + "\n",
                                                           encoding="utf8", newline="\n")
        browser.close()


if __name__ == "__main__":
    main()
