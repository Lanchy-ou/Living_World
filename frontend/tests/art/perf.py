"""Measure triangles, draw calls and frame rate of the capture page, for main and this checkout.

Runs Chrome with a window (a headless page is not paced by the display) at 1600 x 1000 and
device pixel ratio 1. Start the dev server first. The triangle count is the renderer's own
and includes the shadow pass. Frame rate is capped by the display's refresh rate.
"""
import argparse
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

from capture import extract_base

SHOTS = [
    {"fixture": "dialogue", "level": "Island", "residents": "fixture"},
    {"fixture": "replay", "level": "Island", "residents": "fixture"},
    {"fixture": "dialogue", "level": "Mid", "x": 36, "z": 30, "residents": "fixture"},
    {"fixture": "dialogue", "level": "Close", "x": 20, "z": 14, "residents": "fixture"},
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5204")
    parser.add_argument("--base-commit", default="ce964b60f8693883f1675b135482cb14017ac346")
    parser.add_argument("--seconds", type=float, default=4)
    args = parser.parse_args()
    extract_base(args.base_commit)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome, headless=False)
        page = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1)
        for shot in SHOTS:
            for base in (1, 0):
                page.goto(args.url + "/tests/art/index.html?" + urlencode({**shot, "base": base, "badges": 0}))
                page.wait_for_selector("body[data-ready='1']", timeout=60000)
                result = page.evaluate("""async seconds => {
                  const stats = window.art.stage.stats, frames = stats.frames, start = performance.now();
                  await new Promise(done => setTimeout(done, seconds * 1000));
                  return { fps: Math.round((stats.frames - frames) * 10000 / (performance.now() - start)) / 10,
                    calls: stats.calls, triangles: stats.triangles };
                }""", args.seconds)
                print("main " if base else "after", shot, result)
        browser.close()


if __name__ == "__main__":
    main()
