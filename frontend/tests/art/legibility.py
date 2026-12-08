"""Report the median greyscale value of each terrain class in the Island view (spec 2.1).

Uses the capture page of capture.py: start the dev server first. A sample is the mean of
3 x 3 pixels at a tile centre whose four neighbours have the same class, so objects and
shadows on the tile count, as in ENV-01. A class with no such tile uses all its tiles.
"""
import argparse
from io import BytesIO
from pathlib import Path
from statistics import median
from urllib.parse import urlencode

from PIL import Image
from playwright.sync_api import sync_playwright

from capture import extract_base

CLASSES = {"~": "sea", ".": "beach", ",": "grass", "W": "woods", "^": "rock", "M": "moss"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5204")
    parser.add_argument("--base-commit", default="ce964b60f8693883f1675b135482cb14017ac346")
    parser.add_argument("--maps", nargs="*", default=["", "gallery"], help="'' is the fixture map")
    parser.add_argument("--hours", nargs="*", type=float, default=[14, 23])
    parser.add_argument("--grey", type=Path, help="Folder for greyscale Island frames of this checkout")
    args = parser.parse_args()
    extract_base(args.base_commit)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome)
        page = browser.new_page()
        for size in ((1600, 1000), (1280, 800)):
            page.set_viewport_size({"width": size[0], "height": size[1]})
            for name in args.maps:
                for hour in args.hours:
                    for base in (1, 0):
                        page.goto(args.url + "/tests/art/index.html?" + urlencode(
                            {"base": base, "map": name, "badges": 0, "level": "Island", "hour": hour}))
                        page.wait_for_selector("body[data-ready='1']", timeout=60000)
                        grey = Image.open(BytesIO(page.screenshot())).convert("L")
                        points = page.evaluate("""() => {
                          const rows = window.art.state.bundle.map.rows, out = [];
                          rows.forEach((row, z) => [...row].forEach((symbol, x) => {
                            const same = [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([dx, dz]) =>
                              (rows[z + dz]?.[x + dx] ?? "~") === symbol);
                            const p = window.art.rig.project(x + 0.5, 0, z + 0.5);
                            if (p.inside) out.push([symbol, same, p.x, p.y]);
                          }));
                          return out;
                        }""")
                        values = {}
                        for symbol, same, x, y in points:
                            if symbol not in CLASSES:
                                continue
                            box = grey.crop((round(x) - 1, round(y) - 1, round(x) + 2, round(y) + 2))
                            values.setdefault(symbol, {True: [], False: []})[same].append(
                                sum(box.getdata()) / 9)
                        report = {CLASSES[symbol]: round(median(found[True] or found[False]), 1)
                                  for symbol, found in values.items()}
                        print(f"{size[0]}x{size[1]} map={name or 'fixture'} hour={hour:g} "
                              f"{'main ' if base else 'after'}",
                              " ".join(f"{k}={v}" for k, v in sorted(report.items(), key=lambda kv: kv[1])))
                        if args.grey and not base and hour == 14 and not name:
                            args.grey.mkdir(parents=True, exist_ok=True)
                            grey.resize((size[0] // 2, size[1] // 2), Image.LANCZOS).save(
                                args.grey / f"island-grey-{size[0]}.webp", quality=80, method=6)
        browser.close()


if __name__ == "__main__":
    main()
