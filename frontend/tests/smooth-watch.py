"""RQ-02. Photograph matched stills from the built Watch at native size.

From the repository root, after the production build and the hi builds:
    python frontend/tests/smooth-watch.py --chrome <executable> --dist frontend/dist \
        --hi frontend/specimens/clay/hi --out <folder>

Requires Playwright and Pillow 10.1+. Pass frontend/public/clay for --hi to
measure pixel differences with identical input files.
"""

import argparse
import hashlib
import json
import math
import runpy
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageChops, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

watch = runpy.run_path(str(Path(__file__).with_name("capture-watch.py")))
REPLAY = "craft-scripted"
SIZE = (1600, 1000)
CELL = (448, 304)
LEVELS = {"Close": 2, "Mid": 1}
FILES = {
    "props.glb", "island.glb", "residents.glb", "poses.glb", "library.glb",
    "poses.record.json", "library.record.json",
}

# Caption, tick, target tile and crop offset from the stage centre in Close pixels.
# Keep the lens, badges, cue placement, lights and shadow casters as Watch draws them.
VIEWS = {
    "fruit": ("Fruit tree", 36, (17, 13), (0, -85)),
    "woods": ("Broadleaf and conifer crowns", 36, (42, 47), (0, -70)),
    "rocks": ("Boulders, pebbles, grass and flowers", 36, (26, 27), (-65, -76)),
    "cave": ("Cave and damp moss", 36, (13, 32), (60, 0)),
    "spring": ("Spring and clay bank", 1, (38, 30), (-62, -12)),
    "ella": ("Ella", 0, (29, 25), (0, -80)),
    "mia": ("Mia", 0, (36, 43), (0, -80)),
    "ryan": ("Ryan with canteen", 0, (13, 32), (0, -40)),
    "flint": ("Ella gathering flint", 1, (29, 25), (-70, -94)),
    "vines": ("Mia gathering vines", 7, (36, 43), (-40, 22)),
    "stone": ("Ella striking by the stone outcrop", 11, (37, 29), (0, -94)),
    "grass": ("Ryan gathering grass", 11, (30, 35), (30, -85)),
    "deadwood": ("Ella gathering deadwood", 17, (46, 31), (105, -2)),
    "combine": ("Ella combining materials", 37, (38, 31), (0, -78)),
    "light": ("Ella lighting a fire", 78, (38, 31), (0, -64)),
    "build": ("Ella building at night", 92, (38, 31), (0, -32)),
    "team": ("Joint work at the shelter site", 104, (38, 31), (42, -5)),
    "shelter": ("Ella sleeping under the shelter", 121, (38, 31), (40, -35)),
}


def centre(viewer, tile):
    """Drag the map by the projected displacement to the requested tile (FE-07)."""
    scene = viewer.scene()
    camera = scene["camera"]
    x, z = tile[0] + 0.5 - camera["x"], tile[1] + 0.5 - camera["z"]
    yaw = math.radians(28)
    dx = -scene["pxPerTile"] * (math.cos(yaw) * x - math.sin(yaw) * z)
    dy = -scene["pxPerTile"] * (math.sin(yaw) * x + math.cos(yaw) * z) / math.sqrt(2)
    if not round(dx) and not round(dy):
        return
    page = viewer.page
    # A press near the centre can open the resident card via a cue. Start
    # outside the crop and check that the canvas itself receives the drag.
    page.mouse.move(180, 440)
    page.mouse.down()
    page.locator(".clay-stage canvas").dispatch_event("pointermove", {
        "pointerId": 1, "buttons": 1, "movementX": round(dx), "movementY": round(dy),
    })
    page.mouse.up()
    viewer.settle()


def capture(viewer, level, tick, tile, offset, stage):
    if viewer.scene()["tick"] != tick:
        viewer.seek(tick)
    centre(viewer, tile)
    scene = viewer.scene()
    camera = scene["camera"]
    if viewer.page.get_by_role("button", name="Back to the island").count():
        raise RuntimeError(f"Detail panel obscures the map at {tile}, tick {tick}")
    if scene["tick"] != tick or camera["level"] != level:
        raise RuntimeError(f"Wrong Watch frame at {tile}: {camera}, tick {scene['tick']}")
    miss = math.dist((camera["x"], camera["z"]), (tile[0] + 0.5, tile[1] + 0.5))
    if miss * scene["pxPerTile"] > 1:
        raise RuntimeError(f"Camera missed tile {tile}: {camera}")

    width, height = CELL
    scale = 6.5 / camera["height"]
    clip = {
        "x": round(stage["x"] + (stage["width"] - width) / 2 + offset[0] * scale),
        "y": round(stage["y"] + (stage["height"] - height) / 2 + offset[1] * scale),
        "width": width, "height": height,
    }
    raw = viewer.page.screenshot(clip=clip)
    crop = Image.open(BytesIO(raw)).convert("RGB")
    residents = [
        {key: figure[key] for key in ("id", "stance", "lying", "holds", "item")}
        for figure, head in zip(scene["figures"], scene["heads"], strict=True)
        if 0 <= stage["x"] + head["x"] - clip["x"] < width
        and 0 <= stage["y"] + head["y"] - clip["y"] < height
    ]
    return crop, {
        "camera": camera, "crop": clip, "pixelsPerTile": scene["pxPerTile"],
        "residentsWithHeadsInCrop": residents,
    }


def photograph(browser, url, dist, hi=None):
    viewer = watch["Viewer"](browser, url, SIZE, dist / "examples")
    page = viewer.page
    hashes = {}

    def local_only(route):
        target = route.request.url
        if not target.startswith(url + "/"):
            route.abort()
            raise RuntimeError(f"Unexpected non-local request: {target}")
        path = urlsplit(target).path
        if hi and path.startswith("/clay/"):
            # Hash the bytes we send. Chrome can evict large GLBs from its
            # inspector cache before response.body() is available to the test.
            name = Path(path).name
            data = (hi / name).read_bytes()
            hashes[name] = hashlib.sha256(data).hexdigest()
            mime = "application/json" if name.endswith(".json") else "model/gltf-binary"
            route.fulfill(body=data, content_type=mime)
        else:
            route.continue_()

    def stock(response):
        path = urlsplit(response.url).path
        if path.startswith("/clay/"):
            hashes[Path(path).name] = hashlib.sha256(response.body()).hexdigest()

    page.route("**/*", local_only)
    if hi is None:
        page.on("response", stock)
    viewer.open(REPLAY, "en")
    if set(hashes) != FILES:
        raise RuntimeError(f"Unexpected Watch asset set: {sorted(hashes)}")
    stage = page.locator(".clay-stage canvas").bounding_box()
    report = {"adapter": viewer.gpu(), "stage": stage, "shots": {}}
    crops = {}
    for level, index in LEVELS.items():
        print(f"Photographing {'hi' if hi else 'standard'} at {level}", flush=True)
        viewer.stop(index)
        for key, (_, tick, tile, offset) in VIEWS.items():
            crop, shot = capture(viewer, level, tick, tile, offset, stage)
            crops[key, level] = crop
            report["shots"].setdefault(key, {})[level] = shot
    if viewer.problems:
        raise RuntimeError(viewer.problems)
    page.close()
    return dict(sorted(hashes.items())), report, crops


def comparison(key, standard, hi):
    label, tick, tile, _ = VIEWS[key]
    width, height = CELL
    margin, header, line = 12, 46, 32
    sheet = Image.new("RGB", (width * 2 + margin * 3, header + 2 * (line + height) + margin), "#f7f4eb")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.load_default(size=21)
    text = ImageFont.load_default(size=15)
    draw.text((margin, 12), label, font=title, fill="#1c3034")
    draw.text((sheet.width - margin, 17), f"Watch   /   Tick {tick}   /   Tile {tile[0]}, {tile[1]}",
              anchor="ra", font=text, fill="#345b58")
    for row, level in enumerate(LEVELS):
        y = header + row * (height + line)
        for col, (name, frames) in enumerate((("Standard", standard), ("High detail", hi))):
            x = margin + col * (width + margin)
            draw.text((x, y + 8), f"{level}   /   {name}", font=text, fill="#345b58")
            sheet.paste(frames[key, level], (x, y + line))
    buffer = BytesIO()
    sheet.save(buffer, "WEBP", lossless=True, method=5)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome", required=True)
    for name in ("dist", "out", "hi"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    server, url = watch["serve"](args.dist)
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=args.chrome, args=["--force_high_performance_gpu"],
            )
            before, report, standard = photograph(browser, url, args.dist)
            after, matched, hi = photograph(browser, url, args.dist, args.hi)
            chrome = browser.version
            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    if report != matched:
        raise RuntimeError("Watch adapter, stage, camera or residents differ between captures")
    replay = args.dist / "examples" / (REPLAY + ".json")
    report.update({
        "replay": replay.name, "replaySha256": hashlib.sha256(replay.read_bytes()).hexdigest(),
        "chrome": chrome, "viewport": SIZE, "devicePixelRatio": 1, "lossless": True,
        "responseSha256": {"standard": before, "hi": after},
    })
    args.out.mkdir(parents=True, exist_ok=True)
    for key, (label, tick, tile, _) in VIEWS.items():
        for level in LEVELS:
            # Independent GPU draws can differ at isolated pixels even on
            # identical inputs. Record the actual difference before encoding.
            r, g, b = ImageChops.difference(standard[key, level], hi[key, level]).split()
            delta = ImageChops.lighter(ImageChops.lighter(r, g), b)
            report["shots"][key][level].update({
                "changedPixels": sum(delta.histogram()[1:]), "maxChannelDelta": delta.getextrema()[1],
            })
        data = comparison(key, standard, hi)
        if len(data) > 600_000:
            raise RuntimeError(f"{key} sheet exceeds 0.6 MB: {len(data)} bytes")
        path = args.out / (key + ".webp")
        path.write_bytes(data)
        report["shots"][key].update({
            "label": label, "tick": tick, "tile": tile, "file": path.name, "bytes": len(data),
        })
    (args.out / "watch.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(VIEWS)} paired Watch sheets on {report['adapter']}")


if __name__ == "__main__":
    main()
