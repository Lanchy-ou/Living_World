"""Pack lossless, unscaled Watch comparisons. Run only on completed capture folders."""
import argparse
import json
import os
import runpy
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image, ImageDraw, ImageFont

capture = runpy.run_path(str(Path(__file__).with_name("hq02-capture.py")))
STOPS, TIMES, CASES = capture["STOPS"], capture["TIMES"], capture["CASES"]
GROUPS = {
    "lens": ["off", "gentle"],
    "samples": ["dpr", "msaa", "noaa"],
    "edges": ["noaa", "smaa", "fxaa", "taa"],
    "shadows": ["size", "fit", "bias", "soft", "vsm"],
    "depth": ["resolve", "contact", "sao", "sao-half", "gtao", "gtao-half"],
    "light": ["sky", "replace", "physical"],
    "tone": ["agx", "neutral", "exposure", "linear"],
    "texture": ["stamp", "aniso", "mip"],
}
# Coordinates in the 2000 x 1155 drawing buffer. Relative to the fixed test camera.
BOXES = {"Island": (544, 384, 722, 550), "Mid": (841, 433, 1159, 753),
         "Close": (615, 640, 871, 919)}
REGIONS = {
    "Close": {"roof": (731, 3, 1100, 191), "face": (951, 976, 1049, 1155)},
    "Mid": {"roof": (882, 31, 1072, 172), "face": (974, 1055, 1026, 1148)},
}
INK, PAPER, ACCENT = "#243942", "#f5f2e9", "#ad522e"


def read(folder):
    return json.loads((folder / "data.json").read_text("utf8"))


def rgb(path):
    with Image.open(path) as im:
        return im.convert("RGB")


def laplace(crop):
    y = np.asarray(crop, dtype=np.float64) @ np.array([.2126, .7152, .0722])
    return np.var(y[1:-1, 2:] + y[1:-1, :-2] + y[2:, 1:-1] + y[:-2, 1:-1] - 4 * y[1:-1, 1:-1])


def verify(before, after):
    assert read(before)["rows"] == read(after)["rows"]
    if "rgba" in read(before)["rows"]["Island-day-main"]:
        print("Nine raw Watch RGBA hashes and scene descriptions match")
        return
    for stop in STOPS:
        for time in TIMES:
            key = f"{stop}-{time}-main.png"
            a, b = rgb(before / key), rgb(after / key)
            assert a.size == b.size == (2000, 1155)
            np.testing.assert_array_equal(np.asarray(a), np.asarray(b), err_msg=key)
    print("Nine full Watch canvases and scene descriptions match")


def timings(root):
    data = {c: read(root / c) for c in CASES}
    controls = [i for i, c in enumerate(CASES) if not data[c]["query"]]
    rows = []
    print("CONTENDED (provisional)", data["default"]["gpu"], data["default"]["chrome"])
    for i, case in enumerate(CASES):
        report = data[case]
        assert report["gpu"] == data["default"]["gpu"]
        if report["warnings"]:
            print(case, report["warnings"][:2])
        frames = []
        by_stop = []
        for stop in STOPS:
            work = []
            for time in TIMES:
                key = f"{stop}-{time}-main"
                row = report["rows"][key]
                base = data["default"]["rows"][key]
                assert not row["error"] and row["camera"] == base["camera"]
                assert row["size"] == ([2400, 1386] if case == "dpr" else base["size"])
                draws = row["draws"]
                assert len(draws) == 16 and sum(x["redraw"] for x in draws) == 8
                frames.extend(draws)
                work.extend(x["ms"] for x in draws)
            by_stop.append(median(work))
        costs = [median([x["ms"] for x in frames if x["redraw"] == redraw]) for redraw in (False, True)]
        peak = max(x["triangles"] for x in frames)
        calls = max(x["calls"] for x in frames)
        overall = median(x["ms"] for x in frames)
        left = max(j for j in controls if j <= i)
        right = min(j for j in controls if j >= i)
        rows.append((case, *by_stop, *costs, overall, peak, calls, left, right))
    for case, island, mid, close, held, fresh, overall, peak, calls, a, b in rows:
        control = (rows[a][6] + rows[b][6]) / 2
        print(f"| CONTENDED | {case} | {island:.2f} / {mid:.2f} / {close:.2f} | {held:.2f} / {fresh:.2f} "
              f"| {overall:.2f} | {overall - control:+.2f} | {peak:,} / {calls} |")


def grid(path, title, cases, rows):
    # Every cell is copied verbatim. Render labels into separate gutters.
    widths = [max(88, rows[0][1][i].width) for i in range(len(cases))]
    heights = [max(cell.height for cell in cells) for _, cells in rows]
    canvas = Image.new("RGB", (46 + sum(w + 6 for w in widths),
                               70 + sum(h + 6 for h in heights)), PAPER)
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 8), title, font=ImageFont.load_default(size=20), fill=INK)
    small = ImageFont.load_default(size=14)
    x = 46
    for i, (case, width) in enumerate(zip(cases, widths, strict=True)):
        label = "Default" if case == "default" else "hq-" + case
        draw.text((x, 39), label, font=small, fill=ACCENT if i == 0 else INK)
        x += width + 6
    y = 62
    for (time, cells), height in zip(rows, heights, strict=True):
        draw.text((5, y + 3), time.title(), font=small, fill=INK)
        x = 46
        for cell, width in zip(cells, widths, strict=True):
            canvas.paste(cell, (x + (width - cell.width) // 2, y + (height - cell.height) // 2))
            x += width + 6
        y += height + 6
    canvas.save(path, lossless=True, method=4)
    np.testing.assert_array_equal(np.asarray(rgb(path)), np.asarray(canvas))


def edge(root, out):
    """Sample a high-contrast roof edge between the chimney and the gable."""
    cases = ["default", "noaa", "msaa", "smaa", "fxaa", "taa", "dpr"]
    strips = []
    for case in cases:
        image = rgb(root / case / "Close-day-main.png")
        q = image.width / 2000
        pixels = np.asarray(image)
        heights = []
        for x in range(round(945 * q), round(1115 * q)):
            top = round(q * (380 + (x / q - 928) * .376)) - 10
            line = pixels[top:top + 20, x] @ [.2126, .7152, .0722]
            j = np.flatnonzero(line < 130)[0]
            assert j > 0
            f = (line[j - 1] - 130) / (line[j - 1] - line[j])
            heights.append((top + j - .5 + f) / q)
        print(case, "mean absolute second difference", np.mean(np.abs(np.diff(heights, n=2))))
        strips.append(image.crop((round(932*q), round(420*q) - 61, round(1128*q), round(420*q) + 61)))
    grid(out / "ridge.webp", "Close    /    Roof silhouette", cases, [("day", strips)])


def supplement(root, out):
    cases = ["default", "taa"]
    grid(out / "pan.webp", "Close    /    48 CSS px pan", cases, [
        (step, [rgb(root / case / f"{step}.png").crop((662, 617, 983, 920)) for case in cases])
        for step in ("pan", "still")])
    cases = ["default", "physical"]
    grid(out / "resin.webp", "Close    /    Spring resin", cases, [
        ("day", [rgb(root / case / "spring.png").crop((812, 399, 1188, 705)) for case in cases])])


def overview(root, out):
    cases = ["default", "physical"]
    grid(out / "cottage.webp", "Close    /    Cottage, Ella and orchard", cases, [
        ("day", [rgb(root / case / "Close-day-main.png").crop((572, 176, 1672, 1020)) for case in cases])])


def pack(root, out, optics):
    out.mkdir(parents=True, exist_ok=True)
    for stop in STOPS:
        for group, tests in GROUPS.items():
            cases = ["default", *tests]
            box = BOXES[stop]
            if stop == "Close" and group in ("light", "shadows"):
                box = (990, 602, 1280, 969)
            if group == "lens" and stop != "Island":
                box = REGIONS[stop]["roof"]
            rows = []
            for time in TIMES:
                view = "roof" if group == "lens" and stop != "Island" else "main"
                name = f"{stop}-{time}-{view}.png"
                cells = []
                for case in cases:
                    sample = rgb((optics if group == "lens" else root) / case / name)
                    # Preserve the CSS rectangle and show every rendered pixel.
                    x, y, r, b = box
                    if case == "dpr":
                        x, r = round(x * 1.2), round(r * 1.2)
                        y, b = round(y * 1.2), round(b * 1.2)
                    cells.append(sample.crop((x, y, r, b)))
                rows.append((time, cells))
            grid(out / f"{group}-{stop.lower()}.webp", f"{stop}    /    {group.title()}", cases, rows)
        if stop == "Island":
            continue
        rows = []
        cases = ["default", "off", "gentle"]
        for time in TIMES:
            for view, box in REGIONS[stop].items():
                cells = [rgb(optics / case / f"{stop}-{time}-{view}.png").crop(box) for case in cases]
                values = [laplace(cell) for cell in cells]
                print(stop, time, view, *(round(x, 2) for x in values),
                      "retained", *(round(100 * values[i] / values[1], 1) for i in (0, 2)))
                if view == "face":
                    rows.append((time, cells))
            centre = [rgb(optics / case / f"{stop}-{time}-main.png") for case in cases]
            band = (0, 220, 2000, 935)
            raw = [np.asarray(im.crop(band), dtype=np.int16) for im in centre]
            for case, other in zip(cases[1:], raw[1:], strict=True):
                diff = np.abs(other - raw[0]).max(axis=2)
                print(stop, time, case, "centre changes", np.count_nonzero(diff), "max", diff.max())
        grid(out / f"ella-{stop.lower()}.webp", f"{stop}  /  Ella", cases, rows)
    edge(root, out)
    overview(root, out)
    print("Lossless WebP bytes", sum(p.stat().st_size for p in out.glob("*.webp")))


if __name__ == "__main__":
    os.environ.pop("DEEPSEEK_API_KEY", None)
    parser = argparse.ArgumentParser()
    parser.add_argument("--parity", nargs=2, type=Path)
    parser.add_argument("--timings", type=Path)
    parser.add_argument("--pack", nargs=2, type=Path)
    parser.add_argument("--optics", type=Path)
    parser.add_argument("--detail", type=Path)
    args = parser.parse_args()
    if args.parity:
        verify(*args.parity)
    if args.timings:
        timings(args.timings)
    if args.pack:
        if args.detail:
            args.pack[1].mkdir(parents=True, exist_ok=True)
            supplement(args.detail, args.pack[1])
        pack(*args.pack, args.optics or args.pack[0])
