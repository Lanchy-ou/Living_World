"""Mid material controls, using the unchanged HQ-00 page and capture functions.

Only the glTF material binding changes. Serve the selected in-memory GLB at
the same URL on each pass so the camera, scene, LOD and renderer stay put.
"""

import argparse
import json
from pathlib import Path
import runpy
import struct

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
DRIVER = runpy.run_path(str(ROOT/"frontend/tests/quality-capture.py"))
SOURCE = ROOT/"frontend/specimens/quality/hq01b/mid.glb"


def unbind(original, key):
    size, = struct.unpack_from("<I", original, 12)
    document = json.loads(original[20:20+size])
    del document["materials"][0][key]
    body = json.dumps(document, separators=(",", ":")).encode()
    body += b" "*(-len(body) % 4)
    binary = original[20+size:]
    header = struct.pack("<4sIII4s", b"glTF", 2, 20+len(body)+len(binary), len(body), b"JSON")
    return header+body+binary


def run(url, out):
    out.mkdir(exist_ok=True, parents=True)
    original = SOURCE.read_bytes()
    variants = {"full": original, "no-normal": unbind(original, "normalTexture"),
                "no-ao": unbind(original, "occlusionTexture"), "repeat": original}
    images = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True,
                                     args=["--force_high_performance_gpu", "--disable-background-networking"])
        page = browser.new_page(viewport={"width": 1600, "height": 1000},
                                device_scale_factor=1.25, reduced_motion="reduce")
        page.goto(url.rstrip("/")+"/quality.html?bare=1")
        page.wait_for_selector('body[data-ready="1"]', timeout=60000)
        DRIVER["show"](page, "baseline", view="mid")
        images.append(DRIVER["photo"](page))
        for name, data in variants.items():
            page.route("**/hq01b/mid.glb", lambda route: route.fulfill(
                body=data, content_type="model/gltf-binary"), times=1)
            DRIVER["show"](page, "hq01b", view="mid")
            assert page.evaluate("quality.stats().glbBytes") == len(data)
            images.append(DRIVER["photo"](page))
        browser.close()
    assert images[1].tobytes() == images.pop().tobytes()
    # Fixed patch across the lit mid-slope, clear of the chimney, gable and sky.
    area = (913, 545, 1053, 595)
    roof = [np.asarray(im.crop(area), dtype=np.int16) for im in images]
    for name, sample in zip(("no-normal", "no-ao"), roof[2:]):
        delta = np.abs(sample-roof[1])
        print(name, "mean absolute RGB change", delta.mean(),
              "pixels changed", np.any(delta != 0, axis=2).sum(), "/", delta.size//3)
    row = Image.new("RGB", (8000, 1250))
    for i, image in enumerate(images):
        row.paste(image, (2000*i, 0))
    row.save(out/"mid-controls.webp", lossless=True, method=3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.url, args.out)
