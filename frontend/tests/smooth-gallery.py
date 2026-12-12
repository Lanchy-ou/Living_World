"""Paired day crops from the running smooth.html gallery.

With the Vite server running, pass --url http://127.0.0.1:PORT --chrome PATH
--out DIRECTORY. Requires Python, Pillow and Playwright. Both Watch-scale and
inspection crops are read at their rendered resolution, with no resampling.
"""
import argparse
import base64
import hashlib
import json
from io import BytesIO
from itertools import groupby
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright


# Each pair shares a camera. Native cells must fit the cave and the tallest trees.
SIZES = {"Close": (480, 372), "Mid": (224, 176), "Inspect": (256, 228)}
PAPER, INK, PINE = "#fffbef", "#312f28", "#255347"


def pages(family, rows):
    """Keep related distance copies, figure poses and item variants together."""
    def category(asset):
        node = asset["node"]
        if family == "props":
            if node.startswith(("coast_", "rock_", "moss_", "pebble")):
                return 1
            if node.startswith(("tree_pine", "tree_round", "tuft")):
                return 2
        if family == "island":
            if node.startswith(("boulder", "rocks")):
                return 1
            if node.startswith(("bush", "flowers")):
                return 2
            if node.startswith(("reeds", "tallgrass")):
                return 3
        if family == "library":
            return node.split("_")[0]
        if family == "poses":
            return node.split("-")[0]
        return 0

    for kind, members in groupby(sorted(rows, key=category), key=category):
        group = list(members)
        size = len(group)
        if kind == "item":
            group.sort(key=lambda a: a["node"].removesuffix("_carry").removesuffix("_pile"))
            size = 9
        elif kind in ("deposit", "structure"):
            size = 6
        for start in range(0, len(group), size):
            yield group[start:start + size]


def capture(page, asset, stop, inspect, night=False, angle=0):
    width, height = SIZES["Inspect" if inspect else stop]
    result = page.evaluate(
        """([asset, view, width, height]) => {
          const canvas = document.querySelector("canvas");
          canvas.style.width = width + "px";
          canvas.style.height = height + "px";
          const stats = window.smooth.draw(asset, view);
          return { ...stats, png: canvas.toDataURL().split(",")[1] };
        }""",
        [asset, dict(stop=stop, inspect=inspect, night=night, angle=angle), width * 2, height],
    )
    picture = Image.open(BytesIO(base64.b64decode(result.pop("png")))).convert("RGB")
    assert picture.size == (width * 2, height)
    pair = [picture.crop((x, 0, x + width, height)) for x in (0, width)]
    for image in pair:
        if not ImageChops.difference(image, Image.new("RGB", image.size, image.getpixel((0, 0)))).getbbox():
            raise RuntimeError(f"Empty gallery crop for {asset} at {stop}")
    return pair, result


def row(page, asset):
    pictures = {}
    entry = {"node": asset["node"]}
    for stop in ("Close", "Mid"):
        for inspect in (False, True):
            key = f"{stop} / " + ("Inspect" if inspect else "Watch scale")
            pictures[key], entry[key] = capture(page, asset, stop, inspect)
    return pictures, entry


def check_turntable(page, tree):
    """Compare a fixed Map frame before and after changing light and angle."""
    def digest(night=False, angle=0):
        pair, _ = capture(page, tree, "Map", True, night, angle)
        return hashlib.sha256(b"".join(image.tobytes() for image in pair)).hexdigest()

    day, night, turned = digest(), digest(True), digest(angle=90)
    if len({day, night, turned}) != 3 or digest() != day:
        raise RuntimeError("Map frame failed the day, night, turn and reset check")
    return {"node": tree["node"], "stop": "Map", "day": day, "night": night, "day90": turned, "reset": "identical"}


def sheet(family, batch):
    """Centre-crop the empty margins of each pair equally. Keep clipped shadows."""
    labels = ["Close / Inspect", "Mid / Inspect", "Close / Watch scale", "Mid / Watch scale"]
    widths = {}
    for label in labels:
        w = 0
        for pictures, _ in batch:
            for image in pictures[label]:
                background = Image.new("RGB", image.size, image.getpixel((0, 0)))
                left, _, right, _ = ImageChops.difference(image, background).getbbox()
                w = max(w, 2 * max(image.width // 2 - left, right - image.width // 2))
        widths[label] = min(image.width, max(128, w + 20))
    gap, header = 14, 94
    heights = []
    for pictures, _ in batch:
        height = SIZES["Inspect"][1]
        for image in pictures["Close / Watch scale"]:
            background = Image.new("RGB", image.size, image.getpixel((0, 0)))
            _, top, _, bottom = ImageChops.difference(image, background).getbbox()
            height = max(height, min(image.height, 2 * max(image.height // 2 - top, bottom - image.height // 2) + 16))
        heights.append(height)
    canvas = Image.new("RGB", (2 * sum(widths.values()) + 5 * gap, header + sum(heights) + 38 * len(batch)), PAPER)
    pen = ImageDraw.Draw(canvas)
    big = ImageFont.load_default(size=22)
    normal = ImageFont.load_default(size=16)
    small = ImageFont.load_default(size=14)
    pen.text((gap, 8), f"Smooth clay   /   {family}.glb   /   Day", font=big, fill=INK)
    x = gap
    for label, width in widths.items():
        pen.rectangle((x, 44, x + 2 * width - 1, 92), fill=PINE)
        pen.text((x + width, 56), label, fill=PAPER, font=normal, anchor="mm")
        for i, text in enumerate(("Standard", "High detail")):
            pen.text((x + width * (i + 0.5), 79), text, fill=PAPER, font=small, anchor="mm")
        x += 2 * width + gap
    y = header
    for (pictures, entry), height in zip(batch, heights):
        pen.text((gap, y + 7), entry["node"], fill=INK, font=normal)
        y += 30
        x = gap
        for label, width in widths.items():
            for image in pictures[label]:
                left = (image.width - width) // 2
                top = max(0, (image.height - height) // 2)
                cropped = image.crop((left, top, left + width, image.height - top))
                canvas.paste(cropped, (x, y + (height - cropped.height) // 2))
                x += width
            pen.line((x - width, y, x - width, y + height - 1), fill=PAPER, width=2)
            x += gap
        y += height + 8
    return canvas


def save(picture, path):
    for quality in (96, 92, 88, 84):
        data = BytesIO()
        picture.save(data, "WEBP", quality=quality)
        if data.tell() < 600_000:
            path.write_bytes(data.getvalue())
            return {"bytes": data.tell(), "quality": quality, "sha256": hashlib.sha256(data.getvalue()).hexdigest()}
    raise RuntimeError(f"WebP exceeds 0.6 MB: {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="Vite server URL")
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {"light": "Day", "turn": 0, "dpr": 1, "pitch": 45, "yaw": 28, "watchCanvas": [1600, 924],
              "tilesHigh": {"Close": 6.5, "Mid": 15, "Map": 56}, "triangles": ["standard", "hi"], "sheets": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chrome, args=["--force_high_performance_gpu"])
        page = browser.new_page(viewport={"width": 960, "height": 372}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.goto(args.url.rstrip("/") + "/smooth.html?bare=1")
        page.wait_for_selector("body[data-ready='1']", timeout=60000)
        assets = page.evaluate("window.smooth.assets")
        report.update(assets=len(assets), browser=browser.version, gpu=page.evaluate("window.smooth.gpu"))
        report["turntable"] = check_turntable(page, next(a for a in assets if a["node"] == "tree_fruit"))
        for family, rows in groupby(assets, key=lambda a: a["family"]):
            for number, group in enumerate(pages(family, rows), 1):
                batch = [row(page, asset) for asset in group]
                name = f"gallery-{family}-{number:02d}.webp"
                info = save(sheet(family, batch), args.out / name)
                report["sheets"][name] = {**info, "assets": [entry for _, entry in batch]}
                print(name, info["bytes"], flush=True)
        browser.close()
        if errors:
            raise RuntimeError(errors)
    report["webpBytes"] = sum(info["bytes"] for info in report["sheets"].values())
    data = (json.dumps(report, indent=2) + "\n").encode()
    if report["webpBytes"] + len(data) >= 12_000_000:
        raise RuntimeError("Gallery evidence exceeds 12 MB")
    (args.out / "gallery.json").write_bytes(data)


if __name__ == "__main__":
    main()
