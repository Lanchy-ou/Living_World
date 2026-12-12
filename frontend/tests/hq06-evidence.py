"""Pack native lossless Watch evidence and print crop statistics. Run from frontend."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def sheet(path, columns):
    w, h = columns[0][1].size
    image = Image.new("RGB", ((w + 6) * len(columns) - 6, h + 28), "#20343c")
    for i, (title, cell) in enumerate(columns):
        x = i * (w + 6)
        assert cell.size == (w, h)
        ImageDraw.Draw(image).text((x + 8, 6), title, fill="#faf8ef", font_size=13)
        image.paste(cell, (x, 28))
    image.save(path, lossless=True, method=4)
    assert Image.open(path).tobytes() == image.tobytes()
    print(path.name, path.stat().st_size, "bytes")


def edges(image):
    grey = np.asarray(image).astype(float) @ [.2126, .7152, .0722]
    lap = (grey[1:-1, :-2] + grey[1:-1, 2:] + grey[:-2, 1:-1] + grey[2:, 1:-1]
           - 4 * grey[1:-1, 1:-1])
    return round(float(np.var(lap)), 2)


def load(folder, name):
    with Image.open(folder / f"{name}.png") as image:
        return image.convert("RGB")


def parity(root, out):
    runs = ["base1", "branch1", "branch2", "base2"]
    data = [json.loads((root / run / "parity.json").read_text("utf8")) for run in runs]
    assert all(row == data[0] for row in data)
    print("Repeated raw parity", data[0]["digest"])
    for stop in ("Island", "Mid", "Close"):
        frames = [load(root / run, f"{stop}-36") for run in runs[:2]]
        assert frames[0].tobytes() == frames[1].tobytes()
        sheet(out / f"default-{stop.lower()}.webp", list(zip(["Base", "Branch"], frames, strict=True)))


def shadow_edge(image, stop):
    # Above the cast shadow, clear of the tree and the tufts at the top.
    grey = np.asarray(image.convert("L"), dtype=float)
    columns = range(267, 303) if stop == "Mid" else range(316, 385)
    edge = []
    for x in columns:
        line = grey[60:, x]
        i = np.flatnonzero((line[:-1] > 150) & (line[1:] <= 150))[0]
        edge.append(i + (150 - line[i]) / (line[i + 1] - line[i]))
    return np.asarray(edge)


def optics(root, out):
    for stop, rect in [("Mid", (954, 1042, 1046, 1140)), ("Close", (900, 917, 1100, 1145))]:
        edge = []
        for name in ("standard", "high", "reduced"):
            im = load(root / name, f"{stop}-edge-0")
            print(stop, name, "Laplacian variance", edges(im.crop(rect)))
            edge.append((name.capitalize(), im.crop((856, 893, 1144, 1155))))
        sheet(out / f"ella-{stop.lower()}.webp", edge)
        pans = []
        for shift in (0, 4, 16, 48):
            im = load(root / "high", f"{stop}-pan-{shift}")
            x = 1000 + shift * 5 // 4
            crop = im.crop((x - 196, 349, x + 196, 677))
            if pans:
                diff = np.abs(np.asarray(crop).astype(int) - np.asarray(pans[0][1]))
                drift = abs(shadow_edge(crop, stop) - shadow_edge(pans[0][1], stop))
                print(stop, shift, "shadow edge displacement in pixels", drift.mean(), drift.max())
                print(stop, shift, "MAE", round(float(diff.mean()), 4),
                      "p99", np.percentile(diff, 99), "max", diff.max())
            pans.append((f"Pan +{shift} CSS px", crop))
        sheet(out / f"pan-{stop.lower()}.webp", pans)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parity", type=Path, required=True)
    parser.add_argument("--optics", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    parity(args.parity, args.out)
    if args.optics:
        optics(args.optics, args.out)
