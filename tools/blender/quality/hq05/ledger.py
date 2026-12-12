"""Verify scene counters and print reproducible report tables from the raw captures."""

import argparse
import json
from pathlib import Path

import numpy as np
from capture import SETS, STOPS
from PIL import Image


def pigment(folder, key):
    with Image.open(folder / (key + "-mask.png")) as mask:
        inside = np.asarray(mask.convert("L")) > 250
    with Image.open(folder / (key + ".png")) as image:
        rgb = np.asarray(image.convert("RGB"))[inside].astype(float)
    assert len(rgb)
    width = np.ptp(rgb, axis=1)
    y = rgb @ [0.2126, 0.7152, 0.0722]
    return int(np.percentile(width, 95)), round(y.std(), 1)


def row(*args):
    return "| " + " | ".join(str(x) for x in args) + " |"


def stops(values):
    return " / ".join(f"{value:,}" for value in values)


def table(folder, kit):
    task = kit.upper().replace("HQ", "HQ-")
    data = json.loads((folder / "counts.json").read_bytes())
    shots = data["frames"]
    lots = json.loads((SETS / kit / "kit.json").read_bytes())["lots"]
    lines = [
        "## Static ledger",
        "",
        f"Adapter: {data['gpu']}. All figures below are counters or file sizes.",
        "",
        "### Individual lots",
        "",
        (
            "Each name opens a matched plate. Read triples in Close / Mid / Map order. The primitive count is the "
            "unique mesh primitives in the file. C and S count colour and shadow draws **for that subject alone**, "
            "with repeated parts grouped. Triangle counts include every part transform per pass. The last columns "
            "compare old → new on the raw daylight Close masks (interior coverage above 250 of 255). "
            "C95 is the 95th percentile of max RGB minus min RGB, in 8-bit output codes. "
            "Contrast is the standard deviation of 0.2126 R + 0.7152 G + 0.0722 B in the same codes."
        ),
        "",
        row("Lot", "Triangles", "Primitives", "C", "S", "GLB bytes", "C95", "Contrast"),
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    amounts = {k: [0, 0, 0] for k in ("triangles", "bytes")}
    for name, lot in lots.items():
        cells = [f"[{name}](evidence/{task}/{name}.webp)"]
        entries = [lot["stops"][k] for k in STOPS]
        old = [shots[f"{name}-{stop}-day-original"] for stop in STOPS]
        new = [shots[f"{name}-{stop}-day-{kit}"] for stop in STOPS]
        for stop, entry, first, last in zip(STOPS, entries, old, new):
            assert entry["triangles"] == last["parts"]["triangles"]
            assert entry["bytes"] == last["parts"]["glbBytes"]
            assert last["parts"]["textures"] == {"close": 3, "mid": 3, "map": 0}[stop]
            for side in ("colour", "shadow"):
                # The original sculpt draws as one mesh. Subtract the same fixture with it removed.
                calls = last[side]["calls"] - (first[side]["calls"] - 1)
                assert calls == last["parts"]["batches"], (name, side, calls, last["parts"])
            if name == "shore_cottage":
                assert last["rgbSha256"] == shots[f"{name}-{stop}-day-hq04"]["rgbSha256"]
        for k, values in amounts.items():
            for i, entry in enumerate(entries):
                values[i] += entry[k]
        cells.extend(stops(e[k] for e in entries) for k in ("triangles", "primitives"))
        cells.extend(
            stops(a[side]["calls"] - b[side]["calls"] + 1 for a, b in zip(new, old))
            for side in ("colour", "shadow")
        )
        cells.append(stops(e["bytes"] for e in entries))
        pairs = [pigment(folder, f"{name}-close-day-{v}") for v in ("original", kit)]
        cells.extend(f"{a} → {b}" for a, b in zip(*pairs))
        lines.append(row(*cells))
    lines.extend(
        [
            "",
            (
                f"One of each in this batch costs {stops(amounts['triangles'])} triangles per pass "
                f"and {stops(amounts['bytes'])} GLB bytes ({sum(amounts['bytes']):,} bytes total)."
            ),
            "",
            "### Complete scenes",
            "",
            (
                "Daylight, 2,000 × 1,250 drawing buffer. Measured at the named camera, including people and terrain. "
                "The first paint refreshes the sun. The second reuses its shadow. Subtraction isolates S. "
                "Kit bytes count the distinct new GLBs and the exact mip chain of the shared new sheets. "
                "Scene textures estimate all referenced maps including the original stage, in RGBA8 with mipmaps where enabled. "
                "Targets and driver overhead are separate. Mixed rows put the camera on the selected Close subject and keep "
                "the surroundings at Mid. Forced rows use one stop everywhere."
            ),
            "",
            row(
                "View",
                "Side",
                "C triangles",
                "S triangles",
                "Sum",
                "C + S calls",
                "Kit GLB bytes",
                "Kit texture bytes",
                "Scene texture estimate",
            ),
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )

    def pair(key, label):
        for version in ("original", kit):
            record = shots[key + "-" + version]
            c, s, p = record["colour"], record["shadow"], record["parts"]
            lines.append(
                row(
                    label,
                    version,
                    f"{c['triangles']:,}",
                    f"{s['triangles']:,}",
                    f"{c['triangles'] + s['triangles']:,}",
                    f"{c['calls']} + {s['calls']}",
                    f"{p['glbBytes']:,}",
                    f"{p['textureBytes']:,}",
                    f"{record['bytes']['textureBytes']:,}",
                )
            )

    for board in ("cove", "village", "street"):
        for stop in STOPS:
            key = f"{board}-{stop}-day"
            if key + "-" + kit in shots:
                pair(key, f"[{board} · {stop}](evidence/{task}/{key}.webp)")
    for key in shots:
        if key.endswith("-focus-original"):
            pair(key.removesuffix("-original"), key.split("-")[1] + " · mixed")
    if "repeat-close-1-0" in shots:
        lines.extend(
            [
                "",
                "### Repeated parts",
                "",
                (
                    "The batch cycles in kit order on the Map camera, forcing one stop. "
                    "Totals cover the whole grid including the same floor and Ella. "
                    "No motion or lens. A plain mesh per part and the grouped version submit the same triangles."
                ),
                "",
                row(
                    "Stop",
                    "Copies",
                    "C triangles",
                    "S triangles",
                    "Unbatched C + S calls",
                    "Grouped C + S calls",
                    "Kit groups",
                    "Shared texture bytes",
                ),
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for stop in STOPS:
            for count in (1, 12, 48):
                a, b = [shots[f"repeat-{stop}-{count}-{i}"] for i in (0, 1)]
                for side in ("colour", "shadow"):
                    assert a[side]["triangles"] == b[side]["triangles"], (stop, count, side)
                    assert a[side]["calls"] >= b[side]["calls"]
                lines.append(
                    row(
                        stop,
                        count,
                        f"{a['colour']['triangles']:,}",
                        f"{a['shadow']['triangles']:,}",
                        *(f"{r['colour']['calls']} + {r['shadow']['calls']}" for r in (a, b)),
                        b["parts"]["batches"],
                        f"{b['parts']['textureBytes']:,}",
                    )
                )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--kit", default="hq05")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(table(args.input, args.kit), encoding="utf8", newline="\n")
