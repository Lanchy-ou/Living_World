"""Capture before/after sheets of the clay scene. Requires Playwright, Pillow and Chrome.

Start `pnpm --dir frontend exec vite --host 127.0.0.1 --port 5204 --strictPort` first. The
"before" column renders render3d and the clay assets of --base-commit, extracted into
frontend/node_modules/.art02-base (ignored by git), through the same harness page, map,
clock and camera as the "after" column.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tarfile
from urllib.parse import urlencode

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

FRONTEND = Path(__file__).resolve().parents[2]
BASE = FRONTEND / "node_modules/.art02-base"


def extract_base(commit):
    """Unpack the baseline renderer and assets, and point its loader at the baseline GLBs."""
    marker = BASE / "commit.txt"
    if marker.exists() and marker.read_text() == commit:
        return
    data = subprocess.run(
        ["git", "archive", commit, "frontend/src/render3d", "frontend/src/replay/clock.ts",
         "frontend/public/clay"], cwd=FRONTEND.parent, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=BytesIO(data)) as archive:
        for member in archive.getmembers():
            member.name = member.name.removeprefix("frontend/")
            if member.isfile():
                archive.extract(member, BASE, filter="data")
    for source in (BASE / "src/render3d").rglob("*.ts"):
        text = source.read_text("utf8")
        source.write_text(text.replace('import.meta.env.BASE_URL + "clay/',
                                       '"/node_modules/.art02-base/public/clay/'), "utf8")
    marker.write_text(commit)


def shot(page, url, params, size):
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto(url + "/tests/art/index.html?" + urlencode(params))
    page.wait_for_selector("body[data-ready='1']", timeout=60000)
    return Image.open(BytesIO(page.screenshot())).convert("RGB")


def crop(picture, box):
    """box = (centre x, centre y, width, height) as fractions of the frame."""
    if not box:
        return picture
    cx, cy, w, h = box
    W, H = picture.size
    left, top = round((cx - w / 2) * W), round((cy - h / 2) * H)
    return picture.crop((left, top, left + round(w * W), top + round(h * H)))


def label(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((8, 6), text)
    draw.rectangle((box[0] - 5, box[1] - 4, box[2] + 5, box[3] + 4), fill=(255, 249, 235))
    draw.text((8, 6), text, fill=(40, 34, 28))
    return picture


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5204")
    parser.add_argument("--base-commit", default="ce964b60f8693883f1675b135482cb14017ac346")
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("sheets.json"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="*", help="Sheet names to capture")
    parser.add_argument("--after-only", action="store_true", help="Skip the baseline column")
    parser.add_argument("--png", action="store_true", help="Also keep lossless single frames")
    parser.add_argument("--stats", action="store_true", help="Print renderer counters per frame")
    parser.add_argument("--quality", type=int, default=80, help="WebP quality of the sheets")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text("utf8"))
    if not args.after_only:
        extract_base(args.base_commit)
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome)
        page = browser.new_page()
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        for sheet in plan:
            if args.only and sheet["name"] not in args.only:
                continue
            for size in sheet.get("sizes", [[1600, 1000]]):
                rows = []
                for cell in sheet["cells"]:
                    params = {**sheet.get("params", {}), **cell["params"]}
                    pair = []
                    for base in ([] if args.after_only else [1]) + [0]:
                        picture = crop(shot(page, args.url, {**params, "base": base}, size),
                                       cell.get("crop", sheet.get("crop")))
                        scale = sheet.get("scale", 1)
                        if scale != 1:
                            picture = picture.resize((round(picture.width * scale), round(picture.height * scale)),
                                                     Image.LANCZOS)
                        if args.stats:
                            print(sheet["name"], cell["label"], "base" if base else "after",
                                  page.evaluate("JSON.stringify(window.art.stage.stats)"))
                        if args.png:
                            picture.save(args.out / f"{sheet['name']}-{size[0]}-{cell['label']}-"
                                         f"{'before' if base else 'after'}.png".replace(" ", "_"))
                        pair.append(label(picture, f"{cell['label']} · {'before' if base else 'after'}"))
                    rows.append(pair)
                w, h = rows[0][0].size
                page_sheet = Image.new("RGB", (len(rows[0]) * w, len(rows) * h))
                for j, pair in enumerate(rows):
                    for i, picture in enumerate(pair):
                        page_sheet.paste(picture, (i * w, j * h))
                page_sheet.save(args.out / f"{sheet['name']}-{size[0]}.webp", quality=args.quality, method=6)
        browser.close()
    assert not problems, problems


if __name__ == "__main__":
    main()
