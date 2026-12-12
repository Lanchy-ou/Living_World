"""Paired, full-resolution Chrome renders and six-second grid samples. Start Vite first."""
import argparse
from base64 import b64decode
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

RIG = json.loads((Path(__file__).parents[1] / "src/kits/quality/rig.json").read_text())
STOPS = ("close", "mid", "map")
LIGHTS = ("day", "dusk", "night")
MODES = ("material", "grey", "wire")
UNCAPPED_FLAGS = ("--disable-gpu-vsync", "--disable-frame-rate-limit")


def show(page, model, **options):
    page.evaluate("s => quality.show(s)", dict(id=model, **options))


def photo(page):
    raw = page.evaluate("quality.png()")
    return Image.open(BytesIO(b64decode(raw.split(",")[1]))).convert("RGB")


def shots(page, args, models):
    """Capture pixels directly from the paused WebGL canvas, without UI or resampling."""
    hashes = {}
    for context in args.context:
        for view, light, mode in product(args.view, args.light, args.mode):
            if context == "cove" and (mode != "material" or view not in STOPS):
                continue
            key = f"{context}-{mode}-{view}-{light}"
            pictures = []
            for model in models:
                show(page, model, view=view, light=light, mode=mode, context=context,
                     lens=args.lens, count=1, lod=args.lod)
                picture = photo(page)
                if picture.size != (2000, 1250):
                    raise RuntimeError(f"Wrong capture dimensions {picture.size}")
                hashes[f"{key}/{model}"] = sha256(picture.tobytes()).hexdigest()
                pictures.append(picture)
            if len(pictures) == 2:
                if args.verify_identical:
                    difference = ImageChops.difference(*pictures)
                    if difference.getbbox():
                        for model, picture in zip(models, pictures):
                            picture.save(args.out / f"{key}-{model}.png")
                        raise RuntimeError(f"{key}: duplicate differs in {difference.getbbox()}")
                pair = Image.new("RGB", (4000, 1250))
                for x, picture in enumerate(pictures):
                    pair.paste(picture, (2000 * x, 0))
            else:
                pair = pictures[0]
            pair.save(args.out / f"{key}.webp", lossless=True, method=2)
            print(key, flush=True)
    return hashes


def grid(page, models):
    """Use one wide framing at every LOD, so the entire grid contributes to every sample."""
    rows = []
    for model, lod, count in product(models, STOPS, (1, 12, 48)):
        options = dict(context="studio", mode="material", view="map",
                       light="day", lod=lod, lens=False, count=count)
        if count == 1:
            show(page, model, **options)  # Warm each file before its first measured load.
        show(page, model, **options)
        row = page.evaluate("quality.measure()")
        row["loadCache"] = "warm (repeat fetch and parse)"
        if (row["cssWidth"], row["cssHeight"], row["width"], row["height"], row["dpr"]) != (
                1600, 1000, 2000, 1250, 1.25) or row["elapsedMs"] < 6000:
            raise RuntimeError(f"Invalid measurement window {row}")
        print(model, lod, count, row["method"], f'{row["frameMs"]:.4f} ms',
              f'{row["fps"]:.1f} completed fps', flush=True)
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, help="manifest id, or baseline for single frames")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5270")
    parser.add_argument("--view", choices=RIG["views"], nargs="+", default=list(RIG["views"]))
    parser.add_argument("--light", choices=LIGHTS, nargs="+", default=LIGHTS)
    parser.add_argument("--mode", choices=MODES, nargs="+", default=MODES)
    parser.add_argument("--context", choices=("studio", "cove"), nargs="+", default=["studio", "cove"])
    parser.add_argument("--lod", choices=("auto", *STOPS), default="auto")
    parser.add_argument("--lens", action="store_true")
    parser.add_argument("--verify-identical", action="store_true", help="fail on any differing pixel")
    parser.add_argument("--idle-gpu", action="store_true",
                        help="operator confirms an idle GPU for this pass (default: CONTENDED)")
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--images-only", action="store_true")
    operation.add_argument("--timing-only", action="store_true")
    args = parser.parse_args()
    models = list(dict.fromkeys(["baseline", args.candidate]))
    if args.verify_identical and (len(models) != 2 or args.timing_only):
        parser.error("--verify-identical requires paired images")
    args.out.mkdir(parents=True, exist_ok=True)
    errors = []
    flags = ["--force_high_performance_gpu", "--disable-background-networking"]
    if not args.images_only:
        flags.extend(("--enable-automation", *UNCAPPED_FLAGS))
    with sync_playwright() as pw, closing(pw.chromium.launch(channel="chrome", headless=True, args=flags)) as browser:
        if not args.images_only:
            # Check our Chrome process's actual launch switches. Keep only the
            # pacing flags in the report, never the profile or other arguments.
            session = browser.new_browser_cdp_session()
            launched = session.send("Browser.getBrowserCommandLine")["arguments"]
            session.detach()
        page = browser.new_page(viewport={"width": RIG["width"], "height": RIG["height"]},
                                device_scale_factor=RIG["dpr"], reduced_motion="reduce")
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(args.url.rstrip("/") + "/quality.html?bare=1")
        status = page.wait_for_function("['1','error'].includes(document.body.dataset.ready) && document.body.dataset.ready",
                                        timeout=60000).json_value()
        if status == "error":
            raise RuntimeError(page.locator("#message").text_content())
        ids = page.evaluate("quality.ids")
        if args.candidate not in ids:
            parser.error(f"Unknown candidate {args.candidate!r}, available: {ids}")
        report = dict(chrome=browser.version, gpu=page.evaluate("quality.stats().gpu"),
                      models=models, photoLens=args.lens, photoLod=args.lod)
        if not args.timing_only:
            report["rgbSha256"] = shots(page, args, models)
            if not report["rgbSha256"]:
                parser.error("Copper Cove captures use material at close, mid or map")
        if not args.images_only:
            report["timingFlags"] = [arg for arg in UNCAPPED_FLAGS if arg in launched]
            report["refreshCapped"] = len(report["timingFlags"]) != len(UNCAPPED_FLAGS)
            report["timingStatus"] = "IDLE" if args.idle_gpu else "CONTENDED"
            print("Timing status", report["timingStatus"], "refresh capped", report["refreshCapped"], flush=True)
            report["measurements"] = grid(page, models)
    if errors:
        raise RuntimeError("\n".join(errors))
    (args.out / "measurements.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
