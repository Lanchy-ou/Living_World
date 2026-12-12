"""Measure an HQ-02 build or check the original Watch page. Scratch files only."""
import argparse
import base64
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

CASES = (
    "default off gentle dpr msaa ref1 resolve noaa smaa fxaa taa ref2 size fit bias soft vsm "
    "ref3 contact sao sao-half gtao gtao-half ref4 sky replace agx neutral exposure ref5 "
    "linear stamp aniso mip physical ref6"
).split()
TIMES = {"day": 36, "dusk": 87, "night": 90}
STOPS = ["Island", "Mid", "Close"]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def photograph(page, path):
    uri = page.evaluate("""() => new Promise(resolve => requestAnimationFrame(() =>
        resolve(document.querySelector('canvas').toDataURL())))""")
    path.write_bytes(base64.b64decode(uri.split(",")[1]))


def framebuffer(page):
    """Compare RGBA directly, independently of Chrome's PNG encoding."""
    return page.evaluate("""() => new Promise(resolve => requestAnimationFrame(async () => {
      const g = document.querySelector('.clay-stage canvas').getContext('webgl2');
      const w = g.drawingBufferWidth, h = g.drawingBufferHeight;
      const pixels = new Uint8Array(w*h*4);
      g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,pixels);
      const hash = await crypto.subtle.digest('SHA-256',pixels);
      resolve([w,h,g.getError(),Array.from(new Uint8Array(hash))]);
    }))""")


def run(browser, url, case, args):
    high = args.gpu == "high"
    folder = args.out / case
    folder.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1000},
                            device_scale_factor=1.25 if high else 1)
    errors, warnings = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else
            warnings.append(m.text) if m.type == "warning" else None)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
    # Read the actual allocation, since ANGLE may round a two-sample request up.
    page.add_init_script("""window.allocations = [];
      const proto = WebGL2RenderingContext.prototype;
      const allocate = proto.renderbufferStorageMultisample;
      proto.renderbufferStorageMultisample = function(...a) {
        allocate.apply(this,a);
        if (a[2] === this.RGBA16F) allocations.push([a[3],a[4],a[1],
          this.getRenderbufferParameter(this.RENDERBUFFER, this.RENDERBUFFER_SAMPLES)]);
      };""")
    query = "" if case == "default" or case.startswith("ref") else "?hq-" + case.replace("+", "&hq-")
    page.goto(url + query)
    if args.app:
        page.locator('input[type=file]').first.set_input_files(args.dist / "examples/showcase-day1.json")
        page.wait_for_function("document.querySelector('.clay-stage canvas')?.watchScene != null")
    else:
        page.wait_for_function("window.trial != null")
    gpu = page.evaluate("""() => {
        const g=document.querySelector('canvas').getContext('webgl2');
        return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
    }""")
    if ("RTX 3070" if high else "Iris") not in gpu:
        raise RuntimeError(gpu)
    print(case, gpu, flush=True)
    data = dict(gpu=gpu, chrome=browser.version, query=query, warnings=warnings, rows={})
    if args.count:
        data["timingStatus"] = "CONTENDED"
    if args.detail:
        for name, uri in page.evaluate("trial.detail()").items():
            (folder / f"{name}.png").write_bytes(base64.b64decode(uri.split(",")[1]))
    for index, stop in enumerate([] if args.detail else STOPS):
        if args.app:
            page.locator(".zoom button").nth(index).click()
        for time, tick in TIMES.items():
            views = ["main"]
            if not args.app and args.photos and stop != "Island" and case in ("default", "off", "gentle"):
                views += ["roof", "face"]
            for view in views:
                key = f"{stop}-{time}-{view}"
                if args.app:
                    page.get_by_role("spinbutton").first.fill(str(tick))
                    page.wait_for_selector(f'.clay-stage canvas[data-level={stop}][data-tick="{tick}"]')
                    page.evaluate("document.fonts.ready")
                    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                    row = page.evaluate("document.querySelector('.clay-stage canvas').watchScene")
                    row["rgba"] = framebuffer(page)
                    if row["rgba"][2]:
                        raise RuntimeError(row["rgba"])
                else:
                    row = page.evaluate("a=>trial.place(...a)", [stop, tick, view])
                    if row["error"]:
                        errors.append(str(row["error"]))
                    if args.count and view == "main":
                        row["draws"] = page.evaluate("n=>trial.measure(n)", args.count)
                if args.photos and not case.startswith("ref"):
                    photograph(page, folder / f"{key}.png")
                if errors:
                    raise RuntimeError(errors)
                data["rows"][key] = row
    data["allocations"] = page.evaluate("window.allocations")
    (folder / "data.json").write_text(json.dumps(data, indent=1), "utf8")
    page.close()


def main():
    os.environ.pop("DEEPSEEK_API_KEY", None)
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--gpu", choices=["high", "low"], default="high")
    parser.add_argument("--count", type=int, default=0)
    parser.add_argument("--photos", action="store_true")
    parser.add_argument("--detail", action="store_true", help="Pan and spring supplement only")
    parser.add_argument("--app", action="store_true", help="Use the production app for parity checks")
    parser.add_argument("--against", type=Path, help="Production base build, same Chrome process")
    parser.add_argument("--cases", nargs="+", default=CASES)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(args.dist))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            flag = "--force_high_performance_gpu" if args.gpu == "high" else "--force_low_power_gpu"
            browser = p.chromium.launch(executable_path=args.chrome, args=[flag, "--enable-gpu"])
            if args.against:
                assert args.app
                with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(args.against))) as other:
                    Thread(target=other.serve_forever, daemon=True).start()
                    run(browser, f"http://127.0.0.1:{other.server_port}/", "ref-base", args)
                    other.shutdown()
            for case in args.cases:
                run(browser, f"http://127.0.0.1:{server.server_port}/", case, args)
            browser.close()
        server.shutdown()


if __name__ == "__main__":
    main()
