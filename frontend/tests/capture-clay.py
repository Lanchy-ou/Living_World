"""Capture the running FE-01 shell at CSS-pixel scale. Requires Playwright, Pillow and Chrome."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
from urllib.parse import urlsplit
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


def open_debug(page):
    """The app opens in Watch, in zh (ACC-01). Switch to Debug; a build that opens in Debug stays there."""
    page.wait_for_selector("main.app[data-mode]")
    if page.locator('main.app[data-mode="Watch"]').count():
        page.get_by_role("button", name="调试", exact=True).click()
    page.wait_for_selector('main.app[data-mode="Debug"]')


def shot(page):
    page.evaluate("document.fonts.ready")
    page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    return Image.open(BytesIO(page.screenshot())).convert("RGB")


def debug(page, width, output, baseline):
    # FE-01's references show the p1_07 fixture, the bundled example until ACC-01 made the showcase
    # replay the example. Load the fixture by file instead (the file name in the bar differs).
    page.get_by_label("Replay file", exact=True).set_input_files(
        str(Path(__file__).parent / "fixtures/display-v2/replay.json"))
    page.locator(".roster-item").first.wait_for()
    panels = []
    for state in ("map", "resident", "events"):
        if state == "resident":
            page.locator(".roster-item").first.click()
        if state == "events":
            page.locator(".roster-item").first.click()
            page.get_by_role("button", name="Events", exact=True).click()
        picture = shot(page)
        path = output / f"debug-{width}-{state}.webp"
        if baseline:
            picture.save(path, lossless=True)
        else:
            reference = Image.open(path).convert("RGB")
            bounds = page.get_by_role("group", name="Viewer mode").bounding_box()
            mask = (int(bounds["x"]) - 2, 0, round(bounds["x"] + bounds["width"]) + 2,
                    round(page.locator(".stage").bounding_box()["y"]))
            # Debug's sea alternates two ambient frames every 900 ms, even when paused.
            for attempt in range(8):
                difference = ImageChops.difference(reference, picture)
                difference.paste((0, 0, 0), mask)
                if difference.getbbox() is None:
                    break
                page.wait_for_timeout(160)
                picture = shot(page)
            else:
                raise AssertionError((width, state, difference.getbbox()))
            panels.append(picture)
    if panels:
        sheet = Image.new("RGB", (width, len(panels) * panels[0].height))
        for i, panel in enumerate(panels):
            sheet.paste(panel, (0, i * panel.height))
        sheet.save(output / f"debug-after-{width}.webp", lossless=True)


def watch(page, width, output):
    page.get_by_role("button", name="Step forward").click()
    before = page.evaluate("performance.getEntriesByType('resource').length")
    page.get_by_role("button", name="Watch", exact=True).click()
    # Watch opens in zh (FE-04). This script reads the English control names.
    page.get_by_role("button", name="EN", exact=True).click()
    canvas = page.locator(".clay-stage canvas")
    page.wait_for_selector('.clay-stage canvas[data-tick="1"]')
    page.evaluate("document.fonts.ready")
    entries = page.evaluate("""performance.getEntriesByType('resource').map(r =>
        ({url:r.name, bytes:r.transferSize, body:r.encodedBodySize}))""")
    nav = page.evaluate("performance.getEntriesByType('navigation')[0].transferSize")
    print("First Watch", width, "cold transfer bytes", nav + sum(r["bytes"] for r in entries),
          "incremental transfer bytes", sum(r["bytes"] for r in entries[before:]),
          "font body bytes", sum(r["body"] for r in entries if ".woff" in r["url"]))
    if width == 1600:
        page.get_by_role("button", name="First tick").click()
        page.get_by_title("16 ticks per second").click()
        perf = page.evaluate("""async () => {
          const el = document.querySelector('.clay-stage canvas');
          await new Promise(r => requestAnimationFrame(r));
          const start = performance.now(), frames = el.renderStats.frames, samples = [];
          document.querySelector('[aria-label="Play"]').click();
          return new Promise(resolve => {
            function read() {
              const tick = Number(el.dataset.tick);
              if (!samples.length || samples.at(-1).tick !== tick)
                samples.push({tick, calls:el.renderStats.calls, triangles:el.renderStats.triangles});
              if (tick === 6) {
                const ms = performance.now() - start, count = el.renderStats.frames - frames;
                resolve({ms, frames:count, fps:count*1000/ms, samples});
              } else requestAnimationFrame(read);
            }
            requestAnimationFrame(read);
          });
        }""")
        print("Bundled 16 ticks/s", json.dumps(perf))
        print("GPU", canvas.evaluate("""el => {
          const gl = el.getContext('webgl2'), info = gl.getExtension('WEBGL_debug_renderer_info');
          return info && gl.getParameter(info.UNMASKED_RENDERER_WEBGL);
        }"""))
    page.get_by_role("button", name="Debug", exact=True).click()
    assert page.locator(".roster-item").count() == 3
    tick = page.get_by_role("spinbutton", name="Seek to tick")
    assert tick.input_value() == ("6" if width == 1600 else "1")
    page.get_by_role("button", name="Watch", exact=True).click()
    fixture = Path(__file__).parent / "fixtures/display-v2/replay.json"
    replay = json.loads(fixture.read_text("utf8"))
    pictures = []
    for label, start in [("day", 6), ("transition", 20), ("night", 22)]:
        if label != "day":
            replay["clock"]["start_hour"] = start
            filename = f"lighting-{label}.json"
            page.get_by_label("Replay file", exact=True).set_input_files({
                "name": filename, "mimeType": "application/json", "buffer": json.dumps(replay).encode()})
            page.wait_for_function("n => document.querySelector('.file-name')?.textContent === n", arg=filename)
        tick.fill("3")
        page.wait_for_selector('.clay-stage canvas[data-tick="3"]')
        for level in ["Island", "Mid", "Close"]:
            page.get_by_role("button", name=level, exact=True).click()
            page.wait_for_function("l => document.querySelector('.clay-stage canvas').dataset.level === l", arg=level)
            assert (float(canvas.get_attribute("data-lens")) > 0) == (level != "Island")
            pictures.append(shot(page))
    w, h = pictures[0].size
    sheet = Image.new("RGB", (3*w, 3*h))
    for i, picture in enumerate(pictures):
        sheet.paste(picture, (i % 3*w, i // 3*h))
    sheet.save(output / f"watch-{width}.webp", quality=88, method=5)
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_selector('.clay-stage canvas[data-lens="0"]')


class QuietFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--url", default="http://127.0.0.1:5201")
    parser.add_argument("--production", action="store_true", help="Serve the local dist on a free port")
    args = parser.parse_args()
    server = None
    if args.production:
        handler = partial(QuietFiles, directory=Path(__file__).resolve().parents[1] / "dist")
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        Thread(target=server.serve_forever, daemon=True).start()
        args.url = f"http://127.0.0.1:{server.server_port}"
    output = Path(__file__).resolve().parents[2] / "docs/tasks/post-p3.5/evidence/FE-01"
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome)
        for width, height in [(1600, 1000), (1280, 800)]:
            page = browser.new_page(viewport={"width": width, "height": height})
            problems = []
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.on("request", lambda req: problems.append(req.url) if
                    urlsplit(req.url).netloc not in ("", urlsplit(args.url).netloc) else None)
            page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)
            page.goto(args.url)
            open_debug(page)
            debug(page, width, output, args.baseline)
            if not args.baseline:
                watch(page, width, output)
            assert not problems, problems
            page.close()
        browser.close()
    if server:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
