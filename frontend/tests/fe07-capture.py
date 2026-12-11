"""FE-07 captures and measurements of the Watch island, on a recorded replay.

Requires Playwright, Pillow and a Chrome executable, like capture-watch.py, whose viewer
helpers it reuses. It drives the running viewer (a dev server, `--url`) in Watch with the
bundled showcase replay and writes webp sheets and a JSON report:

    python tests/fe07-capture.py --chrome <chrome.exe> (--url http://127.0.0.1:5219/ | --dist dist)
        --out <folder> [--prefix before|after] [--only island,mid,close,walk,counts]
        [--low-power]

Sheets (Day is tick 36, 12:00; Night is tick 90, 21:00):
  island  the whole island, Day and Night
  mid     Mid centred on a full fruit tree in the woods, an empty one, the spring and the cave
  close   the same four places at Close
  walk    Close, following a resident through the woods: scatter under a body is faded
  counts  triangles and draw calls of the drawn frame at each stop
  sweep   Mid (sweepclose: Close) over the whole island on a 5-tile grid, each place playing at 16 ticks per
          second for 1.5 s (figures move, so shadows are drawn again): the most triangles
          and draw calls of any frame, and the densest place
  midfps  CV-T09's sample (capture-showcase.py) at Mid on the densest place of the sweep:
          16 ticks per second, 6 s, three samples; use --headed for a frame rate

The Island frame rate is CV-T09's own path, capture-showcase.py --only budget.
"""
import argparse
import importlib.util
import json
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("capture_watch", HERE / "capture-watch.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

spec = importlib.util.spec_from_file_location("capture_showcase", HERE / "capture-showcase.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

EXAMPLES = HERE.parent / "public/examples"
REPLAY = "showcase-day1"
DAY, NIGHT = 36, 90
YAW = 28 * 3.141592653589793 / 180
#: (caption, tile) of each place on the Mid and Close sheets. Fruit tree stocks at ticks 36
#: and 90: (17, 13) holds 2, (42, 11) holds 0.
PLACES = [("fruit tree, stock 2", (17, 13)), ("fruit tree, empty", (42, 11)),
          ("spring", (38, 30)), ("cave and damp moss", (14, 32))]


def centre(v, tile):
    """Drag the map until the camera target is on the middle of `tile`."""
    import math
    cos, sin, pitch = math.cos(YAW), math.sin(YAW), math.sqrt(0.5)
    w, h = v.size
    for _ in range(4):
        scene = v.scene()
        cam, ppt = scene["camera"], scene["pxPerTile"]
        dx_w, dz_w = tile[0] + 0.5 - cam["x"], tile[1] + 0.5 - cam["z"]
        u, b = cos * dx_w - sin * dz_w, sin * dx_w + cos * dz_w
        dx, dy = -u * ppt, -b * ppt * pitch
        if abs(dx) < 1 and abs(dy) < 1:
            break
        # A real press gives the canvas pointer capture; the moves are dispatched with
        # movement values, which injected mouse moves do not carry.
        v.page.mouse.move(w * 0.5, h * 0.5)
        v.page.mouse.down()
        v.page.evaluate("""([dx, dy]) => { const c = document.querySelector('.clay-stage canvas');
          for (let i = 0; i < 8; i++) c.dispatchEvent(new PointerEvent('pointermove',
            { pointerId: 1, buttons: 1, movementX: dx / 8, movementY: dy / 8, bubbles: true })); }""", [dx, dy])
        v.page.mouse.up()
        v.settle()


def caption(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((14, 12), text)
    draw.rectangle((box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4), fill="#fff8ea")
    draw.text((14, 12), text, fill="#1d2b2f")
    return picture


PLAY = """async ([ms]) => {
  const el = document.querySelector('.clay-stage canvas');
  const click = label => document.querySelector(`[aria-label="${label}"]`).click();
  const frame = () => new Promise(r => requestAnimationFrame(r));
  click('First tick'); await frame(); await frame();
  click('Play');
  let triangles = 0, calls = 0; const start = performance.now();
  while (performance.now() - start < ms) {
    await frame();
    triangles = Math.max(triangles, el.renderStats.triangles); calls = Math.max(calls, el.renderStats.calls);
  }
  click('Pause');
  return { triangles, calls };
}"""


def counts(v):
    stats = v.page.evaluate("(() => { const s = document.querySelector('.clay-stage canvas').renderStats;"
                            " return { triangles: s.triangles, calls: s.calls }; })()")
    return {**stats, "faded": v.scene()["fadedScatter"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", help="A running viewer (a dev server)")
    parser.add_argument("--dist", help="Serve this production build instead of --url")
    parser.add_argument("--out", required=True)
    parser.add_argument("--prefix", default="after")
    parser.add_argument("--only", default="island,mid,close,walk,counts")
    parser.add_argument("--low-power", action="store_true")
    parser.add_argument("--headed", action="store_true", help="A visible window, paced to the display refresh")
    parser.add_argument("--at", help="x,z;x,z... of the midfps places (default: the densest place of the sweep)")
    parser.add_argument("--fps-stop", type=int, default=1, help="Camera stop of midfps: 1 Mid, 2 Close")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(","))
    server = None
    if args.dist:
        server, args.url = cw.serve(Path(args.dist))
    report = {}
    with sync_playwright() as p:
        flags = ["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"] if args.headed else []
        browser = p.chromium.launch(executable_path=args.chrome, headless=not args.headed,
                                    args=flags + (["--force_low_power_gpu"] if args.low_power else []))
        v = cw.Viewer(browser, args.url, (1600, 1000), EXAMPLES)
        v.open(REPLAY, "en")
        report["adapter"] = v.gpu()

        def stop_at(level, tile=None):
            v.stop(level)
            if tile:
                centre(v, tile)
            # Shadows and scatter follow the camera on the next frames.
            v.settle()
            v.page.wait_for_timeout(250)

        if "island" in only or "counts" in only:
            shots = []
            for name, tick in (("Day", DAY), ("Night", NIGHT)):
                v.seek(tick)
                stop_at(0)
                report[f"island {name}"] = counts(v)
                shots.append(caption(v.shot(), f"Island, {name.lower()}, tick {tick}"))
            if "island" in only:
                cw.save(cw.sheet(shots, 2, 0.5), out / f"{args.prefix}-island.webp")
        for level, stop in ((1, "mid"), (2, "close")):
            if stop not in only and "counts" not in only:
                continue
            for name, tick in (("Day", DAY), ("Night", NIGHT)):
                v.seek(tick)
                shots = []
                for label, tile in PLACES:
                    stop_at(level, tile)
                    report[f"{stop} {name} {tile[0]},{tile[1]}"] = counts(v)
                    shots.append(caption(v.shot(), f"{stop.title()}, {name.lower()}, tick {tick}: {label} at {tile[0]},{tile[1]}"))
                if stop in only:
                    cw.save(cw.sheet(shots, 2, 0.5), out / f"{args.prefix}-{stop}-{name.lower()}.webp")
        if "walk" in only:
            # Mia walks through the eastern woods in the early morning (ticks 4 to 7).
            shots = []
            for tick in (4, 5, 6, 7):
                v.seek(tick)
                v.stop(2)
                v.follow(1)
                v.page.wait_for_timeout(250)
                scene = v.scene()
                mia = next(f for f in scene["figures"] if f["id"] == "mia")
                report[f"walk {tick}"] = {**counts(v), "mia": [round(mia["x"], 2), round(mia["z"], 2)]}
                shots.append(caption(v.shot(), f"Close, following Mia, tick {tick}: {report[f'walk {tick}']['faded']} scatter pieces faded"))
            cw.save(cw.sheet(shots, 2, 0.5), out / f"{args.prefix}-walk.webp")
        for section, level, step in (("sweep", 1, 5), ("sweepclose", 2, 3)):
            if section not in only:
                continue
            rows = json.loads((EXAMPLES / (REPLAY + ".json")).read_text("utf8"))["map"]["rows"]
            v.page.get_by_title("16 ticks per second").click()
            places = []
            for z in range(2, len(rows), step):
                for x in range(2, len(rows[0]), step):
                    if rows[z][x] == "~":
                        continue
                    stop_at(level, (x, z))
                    cam = v.scene()["camera"]
                    places.append({"tile": [x, z], "camera": [round(cam["x"], 1), round(cam["z"], 1)],
                                   **v.page.evaluate(PLAY, [1500])})
            densest = max(places, key=lambda place: place["triangles"])
            report[section] = {"places": len(places), "densest": densest,
                               "most draw calls": max(place["calls"] for place in places), "all": places}
        if "midfps" in only:
            places = ([[int(n) for n in at.split(",")] for at in args.at.split(";")] if args.at
                      else [report["sweep"]["densest"]["tile"]])
            v.page.get_by_title("16 ticks per second").click()
            report["midfps"] = []
            for at in places:
                stop_at(args.fps_stop, at)
                v.page.bring_to_front()
                runs = [v.page.evaluate(cs.SAMPLE, [cs.SAMPLE_MS]) for _ in range(3)]
                report["midfps"].append({"tile": at, "stop": ["Island", "Mid", "Close"][args.fps_stop],
                                         "headed": args.headed, "runs": runs,
                                         "maxTriangles": max(r["maxTriangles"] for r in runs),
                                         "maxDrawCalls": max(r["maxDrawCalls"] for r in runs),
                                         "lowestFps": min(r["fps"] for r in runs),
                                         "refreshHz": [r["displayRefreshHz"] for r in runs]})
        report["problems"] = v.problems
        browser.close()
    if server:
        server.shutdown()
    (out / f"{args.prefix}-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
