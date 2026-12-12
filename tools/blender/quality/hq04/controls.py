"""Hold the Mid camera fixed, then test the normal and AO bindings at the eave."""

import argparse
import json
import runpy
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq01b"))
from ablation import unbind

ROOT = HERE.parents[3]
DRIVER = runpy.run_path(str(ROOT / "frontend/tests/quality-capture.py"))
MODELS = ("baseline", "hq01c", "hq04")


def collect(page, folder):
    def take(model, view, lod="auto"):
        DRIVER["show"](
            page,
            model,
            context="studio",
            view=view,
            lod=lod,
            mode="material",
            light="day",
            lens=False,
            count=1,
        )
        return DRIVER["photo"](page)

    def row(view, label, crop, frames):
        x, y, right, bottom = crop
        plate = Image.new("RGB", ((right - x) * 3, bottom - y))
        for i, frame in enumerate(frames):
            plate.paste(frame.crop(crop), (i * (right - x), 0))
        plate.save(folder / f"{view}-{label}.webp", lossless=True, method=4)

    for stop in ("close", "mid", "map"):
        row("mid", stop, (802, 455, 1202, 832), [take(name, "mid", stop) for name in MODELS])

    # Same glTF binary section, one material reference removed per trial.
    original = (ROOT / "frontend/specimens/quality/hq04/close.glb").read_bytes()
    area = (1030, 140, 1420, 416)
    reference = [take(name, "eaves") for name in MODELS]
    row("eaves", "full", area, reference)
    changes = {}
    for label, field in (("normal", "normalTexture"), ("ao", "occlusionTexture")):
        body = unbind(original, field)
        page.route(
            "**/hq04/close.glb",
            lambda route, *, data=body: route.fulfill(body=data, content_type="model/gltf-binary"),
            times=1,
        )
        trial = take("hq04", "eaves")
        assert page.evaluate("quality.stats().glbBytes") == len(body)
        row("eaves", label, area, [*reference[:2], trial])
        diff = abs(np.asarray(reference[-1].crop(area), dtype=np.int16) - np.asarray(trial.crop(area)))
        changes[label] = {"pixels": int(np.any(diff, axis=2).sum()), "meanAbsoluteRGB": float(diff.mean())}
    assert take("hq04", "eaves").tobytes() == reference[-1].tobytes()
    text = json.dumps(changes, indent=2)
    print(text)
    (folder / "measurements.json").write_text(text + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5270")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--force_high_performance_gpu", "--disable-background-networking"],
        )
        try:
            page = browser.new_page(
                viewport={"width": 1600, "height": 1000}, device_scale_factor=1.25, reduced_motion="reduce"
            )
            page.goto(args.url.rstrip("/") + "/quality.html?bare=1")
            page.wait_for_selector('body[data-ready="1"]', timeout=60000)
            collect(page, args.out)
        finally:
            browser.close()
