"""Pair the unmodified Watch and dressed Watch views at matching native camera positions."""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from plates import FONT, INK, PAPER, SMALL, SUB, read, save

CASES = [
    (79, "Burning"),
    (93, "Embers and marked site"),
    (95, "Embers and stocked site"),
    (115, "Posts"),
    (118, "Half cover"),
    (126, "Complete"),
]


def mount(a, b, title, task):
    assert a.size == b.size
    w, h = a.size
    img = Image.new("RGB", (2 * w + 4, h + 54), PAPER)
    draw = ImageDraw.Draw(img)
    for x, side, frame in ((0, "ORIGINAL", a), (w + 4, task, b)):
        draw.text((x + 17, 14), title + "    /    " + side, INK, font=FONT)
        img.paste(frame, (x, 54))
    return img


def mosaic(root, tick, v, columns, height):
    # No blending between adjacent orthographic panels. Clip symmetrically to the
    # native Island extent and downsample only once, after joining all the panels.
    board = Image.new("RGB", (1600 * columns, 1000 * columns))
    for x in range(columns):
        for y in range(columns):
            board.paste(read(root, f"{tick}-tile-{x}-{y}-{v}"), (x * 1600, y * 1000))
    w, h = [round(n * height / 15) for n in (1600, 1000)]
    x = (board.width - w) // 2
    y = (board.height - h) // 2
    return board.crop((x, y, x + w, y + h)).resize((1920, 1200), Image.Resampling.LANCZOS)


def proof(root, out, data, quality):
    kit = data["kit"]
    task = kit.upper().replace("HQ", "HQ-")
    for tick in (79, 126):
        for key, label in (("Island", "MAP"), ("Mid", "MID"), ("Mosaic", "MID    /    FULL MOSAIC")):
            sides = []
            for v in ("original", kit):
                sides.append(
                    mosaic(root, tick, v, data["columns"], data["whole"])
                    if key == "Mosaic"
                    else read(root, f"{tick}-{key}-{v}")
                )
            image = mount(*sides, f"CRAFT    /    {tick}    /    {label}", task)
            save(image, out / f"island-{tick}-{key.lower()}.webp", quality)

    # A single continuous sequence of matched native crops. Keep the actors in context.
    frame = (319, 212, 1199, 740)
    w, h = frame[2] - frame[0], frame[3] - frame[1]
    image = Image.new("RGB", (2 * w + 48, len(CASES) * (h + 48) + 75), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((16, 17), "CRAFT     /     CLOSE     /     PAUSED", INK, font=FONT)
    draw.text(
        (image.width - 16, 20),
        "ORIGINAL    /    " + task + "     +     NATIVE PIXELS",
        SUB,
        font=SMALL,
        anchor="ra",
    )
    draw.line((16, 57, image.width - 16, 57), "#c4c6b9")
    for i, (tick, label) in enumerate(CASES):
        y = 69 + i * (h + 48)
        draw.text((16, y), f"TICK {tick}     /     {label.upper()}", INK, font=SMALL)
        for j, version in enumerate(("original", kit)):
            image.paste(read(root, f"{tick}-Close-{version}").crop(frame), (16 + j * (w + 16), y + 26))
    save(image, out / "island-work.webp", quality)
    print(sum(p.stat().st_size for p in out.glob("island-*.webp")), "bytes for seven Watch pairs")
    print(sum(p.stat().st_size for p in out.glob("*.webp")), "evidence bytes")


def item(*fields):
    return "| " + " | ".join(str(v) for v in fields) + " |"


def table(data):
    kit = data["kit"]
    shots = data["frames"]
    lines = [
        "## Watch counters",
        "",
        f"Adapter — {data['adapter']}.",
        "C denotes the colour draw with a cached shadow. S is the extra work on a forced shadow refresh.",
        "The bytes column covers visible-scene textures, including private clay and ground stamps, water RG8,",
        "resident maps and the dressing. It excludes render targets, driver allocation and shadow storage.",
        "The GLB column counts only additional selected art. Baseline Watch files remain loaded in the test page.",
        "",
    ]
    lines.append(
        "Common GLBs, in bytes — "
        + ", ".join(f"{n} {v:,}" for n, v in data["glbs"].items())
        + f". Total {sum(data['glbs'].values()):,}."
    )
    lines.extend(
        [
            "",
            item(
                "Tick · view",
                "Art",
                "C triangles",
                "S triangles",
                "C + S",
                "C + S calls",
                "Texture bytes",
                "Kit GLB bytes",
                "Changed px",
            ),
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for key, r in shots.items():
        if "tile" in key:
            continue
        for art in ("original", kit):
            frame = r[art]
            c, s = frame["colour"], frame["shadow"]
            glb = frame.get("parts", {}).get("glbBytes", 0)
            if frame.get("scenery"):
                glb += frame["scenery"]["glbBytes"]
            lines.append(
                item(
                    key.replace("-", " · "),
                    art,
                    f"{c['triangles']:,}",
                    f"{s['triangles']:,}",
                    f"{c['triangles'] + s['triangles']:,}",
                    f"{c['calls']} + {s['calls']}",
                    f"{frame['textureBytes']:,}",
                    f"{glb:,}",
                    f"{r['changes']:,}" if art == kit else "—",
                )
            )
    lines.extend(
        [
            "",
            "Each panorama uses the following native Mid panels. Rows count individual views.",
            "Tiles are numbered from the top left. Empty sea still draws water.",
            "",
            item(
                "Tick · x · y",
                "Old C + S triangles",
                "New C + S triangles",
                "Old C + S calls",
                "New C + S calls",
                "Changed px",
            ),
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for key, r in shots.items():
        if "tile" not in key:
            continue
        lines.append(
            item(
                key.replace("-tile-", "-").replace("-", " · "),
                *(
                    f"{r[v]['colour'][field]:,} + {r[v]['shadow'][field]:,}"
                    for field in ("triangles", "calls")
                    for v in ("original", kit)
                ),
                f"{r['changes']:,}",
            )
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--table", type=Path, required=True)
    parser.add_argument("--quality", type=int, default=84)
    args = parser.parse_args()
    data = json.loads((args.input / "watch.json").read_bytes())
    proof(args.input, args.out, data, args.quality)
    args.table.write_text(table(data), encoding="utf8", newline="\n")
