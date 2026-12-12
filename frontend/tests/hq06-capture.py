"""Compare repeated, paused Watch frames and capture the High optics without timing."""
import argparse
import base64
import hashlib
import json
import os
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class LocalFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def watch_page(browser, directory, query="", reduced=True, dpr=1.25):
    handler = partial(LocalFiles, directory=str(directory))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever)
        worker.start()
        url = f"http://127.0.0.1:{server.server_port}/"
        page = browser.new_page(viewport={"width": 1600, "height": 1000},
                                device_scale_factor=dpr,
                                reduced_motion="reduce" if reduced else "no-preference")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
        page.add_init_script("""window.allocations = [];
          const proto = WebGL2RenderingContext.prototype;
          const storage = proto.renderbufferStorageMultisample;
          proto.renderbufferStorageMultisample = function(...a) {
            storage.apply(this, a);
            allocations.push([a[2], a[3], a[4], a[1],
              this.getRenderbufferParameter(this.RENDERBUFFER, this.RENDERBUFFER_SAMPLES)]);
          };""")
        try:
            page.goto(url + query)
            yield page
            if errors:
                raise RuntimeError(errors)
        finally:
            page.close()
            server.shutdown()
            worker.join()


def save_image(folder, name, row):
    raw = base64.b64decode(row.pop("image").split(",")[1])
    (folder / f"{name}.png").write_bytes(raw)


def adapter(page):
    return page.evaluate("""() => {
      const gl = document.querySelector("canvas").getContext("webgl2");
      return gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL);
    }""")


def parity(browser, base, branch, out, replay, dpr, ticks):
    # Compare the actual shipping UI and its WebGL buffer, independently of PNG encoding.
    all_rows = []
    for name, root in [("base1", base), ("branch1", branch), ("branch2", branch), ("base2", base)]:
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        with watch_page(browser, root, dpr=dpr) as page:
            page.locator("input[type=file]").first.set_input_files(root / "examples" / replay)
            page.wait_for_function("document.querySelector('.clay-stage canvas')?.watchScene != null")
            page.evaluate("document.fonts.ready")
            rows = {}
            for i, stop in enumerate(("Island", "Mid", "Close")):
                page.locator(".zoom button").nth(i).click()
                for tick in ticks:
                    page.get_by_role("spinbutton").first.fill(str(tick))
                    page.wait_for_selector(f'.clay-stage canvas[data-level={stop}][data-tick="{tick}"]')
                    page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                    row = page.evaluate("""() => new Promise(resolve => requestAnimationFrame(() =>
                      requestAnimationFrame(async () => {
                        const c = document.querySelector(".clay-stage canvas");
                        const gl = c.getContext("webgl2");
                        const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
                        const pixels = new Uint8Array(w*h*4);
                        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
                        const result = { scene:c.watchScene, size:[w,h], error:gl.getError(),
                          lens:c.dataset.lens, image:c.toDataURL() };
                        const hash = await crypto.subtle.digest("SHA-256", pixels);
                        resolve({ ...result, hash:Array.from(new Uint8Array(hash)) });
                      })))""")
                    key = f"{stop}-{tick}"
                    assert not row["error"] and row["lens"] == "0" and row["scene"]["tick"] == tick
                    save_image(folder, key, row)
                    rows[key] = row
            assert not page.evaluate("allocations")
            digest = hashlib.sha256(b"".join(bytes(rows[k]["hash"]) for k in sorted(rows))).hexdigest()
            data = {"gpu": adapter(page), "chrome": browser.version, "digest": digest, "rows": rows}
            print(name, data["gpu"], digest, flush=True)
            (folder / "parity.json").write_text(json.dumps(data, indent=1), encoding="utf8")
            all_rows.append(data)
    assert all(row == all_rows[0] for row in all_rows), "Parity failed, inspect the raw hashes and PNGs"


def optics(browser, fixture, out):
    for name, query, reduced in [("standard", "", False), ("high", "?quality=high", False),
                                 ("reduced", "?quality=high", True)]:
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        with watch_page(browser, fixture, query, reduced) as page:
            page.wait_for_function("window.capture != null")
            rows = {}
            for stop in ("Mid", "Close"):
                for view, shift in [("edge", 0), ("pan", 0), ("pan", 4), ("pan", 16), ("pan", 48)]:
                    if name != "high" and view == "pan":
                        continue
                    key = f"{stop}-{view}-{shift}"
                    row = page.evaluate("a => capture(...a)", [stop, view, shift])
                    assert not row["error"] and row["at"]["inside"]
                    save_image(folder, key, row)
                    rows[key] = row
                    if shift:
                        start = rows[f"{stop}-pan-0"]
                        assert row["span"] == start["span"]
                        for before, after in zip(start["texel"], row["texel"], strict=True):
                            delta = after - before
                            assert abs(delta - round(delta)) < 1e-8, delta
            data = dict(rows=rows, gpu=adapter(page), allocations=page.evaluate("allocations"))
            print(name, data["gpu"], data["allocations"], flush=True)
            (folder / "optics.json").write_text(json.dumps(data, indent=1), encoding="utf8")
            page.evaluate("stopWatch()")


def main():
    os.environ.pop("DEEPSEEK_API_KEY", None)
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--branch", type=Path, default=Path("dist"))
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--gpu", choices=["high", "low"], default="high")
    parser.add_argument("--parity-dpr", type=float, help="Override device scale for the production UI only")
    parser.add_argument("--ticks", type=int, nargs="+", default=[36, 87, 90])
    parser.add_argument("--replay", default="showcase-day1.json")
    args = parser.parse_args()
    if not args.base and not args.fixture:
        parser.error("Supply a parity base or the optics fixture.")
    with sync_playwright() as driver:
        gpu = "--force_high_performance_gpu" if args.gpu == "high" else "--force_low_power_gpu"
        browser = driver.chromium.launch(executable_path=args.chrome, args=["--enable-gpu", gpu])
        try:
            if args.fixture:
                optics(browser, args.fixture, args.out)
            if args.base:
                parity(browser, args.base, args.branch, args.out, args.replay,
                       args.parity_dpr or (1.25 if args.gpu == "high" else 1), args.ticks)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
