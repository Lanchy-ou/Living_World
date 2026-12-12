"""Audit Cockle against the approved geometry and compare its night windows on the Cove."""

import argparse
import json
from pathlib import Path

import numpy as np
from capture import STOPS, photo, studio
from PIL import Image, ImageDraw
from plates import FONT, INK, PAPER, SUB, read, save


def controls(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    frames = json.loads((folder / "counts.json").read_bytes())["frames"]
    sheet = Image.new("RGB", (2420, 1346), PAPER)
    draw = ImageDraw.Draw(sheet)
    for x, label in enumerate(("HQ-04", "HQ-05     /     REBUILT")):
        draw.text((20 + 1200 * x, 18), label + "     +     DAY     /     CLOSE, MID, MAP", INK, font=FONT)
    for i, stop in enumerate(STOPS):
        keys = [f"shore_cottage-{stop}-day-{v}" for v in ("hq04", "hq05")]
        assert frames[keys[0]]["rgbSha256"] == frames[keys[1]]["rgbSha256"]
        a, b = (read(folder, k) for k in keys)
        assert np.array_equal(a, b)
        print(stop, frames[keys[0]]["rgbSha256"])
        for x, frame in enumerate((a, b)):
            if not i:
                sheet.paste(frame.crop((410, 86, 1590, 1126)), (20 + 1200 * x, 54))
            else:
                crop = frame.crop((700, 433, 1300, 891)) if i == 1 else frame.crop((882, 548, 1118, 737))
                crop.thumbnail((475, 216))
                sheet.paste(crop, (20 + 1200 * x + ((i - 1) * 320), 1110))
                draw.text(
                    (720 + 1200 * x, 1145 + i * 44),
                    stop.upper() + "     /     EXACT     /     2,500,000 PX",
                    SUB,
                    font=FONT,
                )
    save(sheet, out / "identity.webp", 100)
    # No solver, animation clock or post-processing. These are all the same camera and light.
    detail = Image.new("RGB", (2820, 1570), PAPER)
    brush = ImageDraw.Draw(detail)
    with studio(["hq05"], folder / "controls.log") as page:
        for row, (light, view, board) in enumerate((("day", "door", "studio"), ("night", "close", "cove"))):
            for i, variant in enumerate(("original", "hq04", "hq05")):
                key = f"detail-{light}-{variant}"
                settings = {
                    "subject": "shore_cottage",
                    "lod": "close",
                    "variant": variant,
                    "light": light,
                    "view": view,
                    "board": board,
                }
                # On the full Cove, HQ-04 is inserted only on the selected cottage.
                page.evaluate("s => study.show(s)", settings)
                photo(page, folder, key)
                frame = read(folder, key).crop((540, 260, 1460, 990))
                brush.text(
                    (18 + i * 934, 13 + row * 781),
                    light.upper() + "     /     " + variant.upper(),
                    INK,
                    font=FONT,
                )
                detail.paste(frame, (18 + i * 934, 48 + row * 781))
                if row:
                    rgb = np.asarray(frame, dtype=float)
                    print(
                        "night",
                        variant,
                        "Y95, Y99 and Y > 200",
                        np.percentile(rgb @ [0.2126, 0.7152, 0.0722], [95, 99]),
                        ((rgb @ [0.2126, 0.7152, 0.0722]) > 200).sum(),
                    )
    save(detail, out / "threshold.webp", 93)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    controls(args.input, args.out)
