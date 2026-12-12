"""Reproduce matched HQ street stills and renderer counters. No timing or frame loop."""

import argparse
import json
import os
import subprocess
from base64 import b64decode
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from itertools import product
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
FRONTEND = ROOT / "frontend"
SETS = FRONTEND / "specimens/quality"
STOPS = ("close", "mid", "map")
LIGHTS = ("day", "dusk", "night")

# Disable Vite env-file loading. Binding port zero lets the OS choose a free local port.
SERVE = """
import { createServer } from 'vite';
const server = await createServer({envDir:false, configFile:false, logLevel:'error',
  server:{host:'127.0.0.1',port:0,watch:null,hmr:false,open:false}});
await server.listen();
console.log(server.httpServer.address().port);
process.stdin.on('end',async()=>{await server.close();process.exit(0)});
process.stdin.resume();
"""


@contextmanager
def studio(kits, log, adapter="high_performance"):
    os.environ.pop("DEEPSEEK_API_KEY", None)
    with (
        log.open("w", encoding="utf8") as errors,
        subprocess.Popen(
            ["node", "--input-type=module", "-e", SERVE],
            cwd=FRONTEND,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=errors,
            text=True,
        ) as server,
    ):
        try:
            port = int(server.stdout.readline())
            url = f"http://127.0.0.1:{port}/specimens/quality/hq05/street.html?"
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    channel="chrome",
                    headless=True,
                    args=["--enable-gpu", "--disable-background-networking", f"--force_{adapter}_gpu"],
                )
                try:
                    page = browser.new_page(viewport={"width": 1600, "height": 1000}, reduced_motion="reduce")
                    issues = []
                    page.on("pageerror", lambda e: issues.append(str(e)))
                    page.on(
                        "console",
                        lambda message: issues.append(message.text) if message.type == "error" else None,
                    )
                    page.goto(url + urlencode({"bare": 1, "kits": ",".join(kits)}))
                    if issues:
                        raise RuntimeError(issues)
                    page.wait_for_function("window.study !== undefined", timeout=60000)
                    yield page
                    if issues:
                        raise RuntimeError(issues)
                finally:
                    browser.close()
        finally:
            server.stdin.close()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.terminate()
                server.wait(timeout=15)


def photo(page, out, key, method="photo"):
    url = page.evaluate(f"study.{method}()")
    data = b64decode(url.split(",")[1])
    with Image.open(BytesIO(data)) as image:
        assert image.size == (2000, 1250)
        digest = sha256(image.convert("RGB").tobytes()).hexdigest()
        if method == "mask":
            left, top, right, bottom = image.convert("L").getbbox()
            assert left > 0 and top > 0 and right < image.width and bottom < image.height, (
                f"Cropped studio lot: {key}"
            )
    (out / f"{key}.png").write_bytes(data)
    return digest


def capture(args):
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    latest = args.kits[-1]
    names = list(json.loads((SETS / latest / "kit.json").read_bytes())["lots"])
    if args.subjects:
        names = args.subjects
    cases = [(board, None) for board in args.boards] + [("studio", name) for name in names]
    data = {}
    fixture = None
    with studio(args.kits, out / "server.log") as page:
        adapter = page.evaluate("""() => {
          const gl=study.rig.renderer.getContext(), gpu=gl.getExtension('WEBGL_debug_renderer_info');
          return gl.getParameter(gpu ? gpu.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
        }""")
        print(adapter, flush=True)
        if "SwiftShader" in adapter:
            raise RuntimeError("Software WebGL cannot establish the comparison")
        for (board, subject), lod, light in product(cases, args.views, args.lights):
            label = subject or board
            variants = ["original", latest]
            if subject == "shore_cottage" and light == "day":
                variants.insert(1, "hq04")
            for variant in variants:
                key = f"{label}-{lod}-{light}-{variant}"
                settings = {
                    "board": board,
                    "lod": lod,
                    "light": light,
                    "variant": variant,
                    "subject": subject,
                }
                row = page.evaluate("s => study.show(s)", settings)
                assert row["size"] == [2000, 1250]
                if variant == latest and board == "studio":
                    assert row["parts"]["sites"] == 1
                    overhead = row["colour"]["triangles"] - row["parts"]["triangles"]
                    if fixture is None:
                        fixture = overhead
                    assert fixture == overhead, (key, fixture, overhead)
                row["rgbSha256"] = photo(page, out, key)
                if board == "studio" and light == "day":
                    photo(page, out, key + "-mask", "mask")
                data[key] = row
            print(label, lod, light, data[key]["parts"], flush=True)
        if args.focus:
            for query in args.focus:
                board, subject = query.split("/")
                for variant in ("original", latest):
                    key = f"{board}-{subject}-focus-{variant}"
                    row = page.evaluate(
                        "s => study.show(s)",
                        {
                            "board": board,
                            "lod": "close",
                            "light": "day",
                            "subject": subject,
                            "focus": subject,
                            "variant": variant,
                        },
                    )
                    row["rgbSha256"] = photo(page, out, key)
                    data[key] = row
        if args.grid:
            for lod in args.views:
                for count in (1, 12, 48):
                    for instanced in (False, True):
                        key = f"repeat-{lod}-{count}-{int(instanced)}"
                        settings = {
                            "board": "studio",
                            "lod": lod,
                            "view": "map",
                            "light": "day",
                            "variant": latest,
                            "roster": names,
                            "count": count,
                            "instanced": instanced,
                        }
                        row = page.evaluate("s => study.show(s)", settings)
                        data[key] = row
                        assert row["colour"]["triangles"] == row["parts"]["triangles"] + fixture
                        if count == 48 and instanced:
                            photo(page, out, key)
    (out / "counts.json").write_text(
        json.dumps({"gpu": adapter, "frames": data}, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--kits", nargs="+", default=["hq05"])
    parser.add_argument("--views", nargs="+", choices=STOPS, default=STOPS)
    parser.add_argument("--lights", nargs="+", choices=LIGHTS, default=LIGHTS)
    parser.add_argument("--subjects", nargs="+")
    parser.add_argument("--boards", nargs="*", default=["cove", "village"])
    parser.add_argument("--grid", action="store_true")
    parser.add_argument("--focus", nargs="+", help="board/lot, one Close selection in Mid surroundings")
    capture(parser.parse_args())
