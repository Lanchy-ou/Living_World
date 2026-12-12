"""Run interleaved, repeated HQ-00 measurements on the bare Vite page."""

import argparse
import json
import random
import runpy
from contextlib import closing, contextmanager
from itertools import product
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
DRIVER = runpy.run_path(str(ROOT / "frontend/tests/quality-capture.py"))
MODELS = ("baseline", "hq01c", "hq04")
SEED = 417


def schedule():
    """Shuffle the nine blocks per pass. Each model takes each position once per block."""
    rng = random.Random(SEED)
    blocks = list(product(DRIVER["STOPS"], (1, 12, 48)))
    orders = {block: rng.sample(MODELS, len(MODELS)) for block in blocks}
    for offset in range(len(MODELS)):
        rng.shuffle(blocks)
        for lod, count in blocks:
            order = orders[lod, count]
            for model in order[offset:] + order[:offset]:
                yield offset + 1, lod, count, model


@contextmanager
def session(url, idle_gpu):
    rig = DRIVER["RIG"]
    uncapped = DRIVER["UNCAPPED_FLAGS"]
    flags = [
        "--force_high_performance_gpu",
        "--disable-background-networking",
        "--enable-automation",
        *uncapped,
    ]
    errors = []
    with (
        sync_playwright() as pw,
        closing(pw.chromium.launch(channel="chrome", headless=True, args=flags)) as browser,
    ):
        cdp = browser.new_browser_cdp_session()
        launched = cdp.send("Browser.getBrowserCommandLine")["arguments"]
        cdp.detach()
        if not set(uncapped).issubset(launched):
            raise RuntimeError("Missing uncapped Chrome flags")
        page = browser.new_page(
            viewport={"width": rig["width"], "height": rig["height"]},
            device_scale_factor=rig["dpr"],
            reduced_motion="reduce",
        )
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(url.rstrip("/") + "/quality.html?bare=1")
        page.wait_for_selector('body[data-ready="1"]', timeout=60000)
        yield (
            page,
            {
                "chrome": browser.version,
                "gpu": page.evaluate("quality.stats().gpu"),
                "timingStatus": "IDLE" if idle_gpu else "CONTENDED",
                "timingFlags": uncapped,
                "refreshCapped": False,
            },
        )
    if errors:
        raise RuntimeError("\n".join(errors))


def check_sample(row):
    if (
        row["method"] != "EXT_disjoint_timer_query_webgl2"
        or row["elapsedMs"] < 6000
        or not row["validSamples"]
        or row["validSamples"] + row["discarded"] != row["frames"]
        or row["gpuMs"] <= 0
    ):
        raise RuntimeError(f"Invalid GPU timing {row}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5270")
    parser.add_argument(
        "--idle-gpu", action="store_true", help="operator verified <10%% for 30 s before launch"
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with session(args.url, args.idle_gpu) as (page, report):
        rows = []
        report.update(seed=SEED, models=MODELS, measurements=rows)
        for repeat, lod, count, model in schedule():
            settings = {
                "context": "studio",
                "mode": "material",
                "view": "map",
                "light": "day",
                "lod": lod,
                "lens": False,
                "count": count,
            }
            # Warm the file even if the previous block used a different stop.
            DRIVER["show"](page, model, **settings)
            DRIVER["show"](page, model, **settings)
            row = page.evaluate("quality.measure()")
            check_sample(row)
            if (row["cssWidth"], row["cssHeight"], row["width"], row["height"], row["dpr"]) != (
                1600,
                1000,
                2000,
                1250,
                1.25,
            ):
                raise RuntimeError(f"Unexpected grid dimensions {row}")
            rows.append(dict(row, repeat=repeat, loadCache="warm (repeat fetch and parse)"))
            print(
                len(rows), model, lod, count, f"{row['gpuMs']:.4f} GPU ms", report["timingStatus"], flush=True
            )
            (args.out / "measurements.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
