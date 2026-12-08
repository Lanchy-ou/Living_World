"""Capture evidence sheets of the asset library from the specimen gallery.

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5206 --strictPort` (pass another port with `--url`).

Each sheet shows one gallery set at the Close, Mid and Island stops, by day and at night,
in frames of 1600 x 1000 CSS pixels cropped to the plot. Close and Mid are shown at their
own size; Island is shown at its own size and enlarged four times without smoothing. A last
row shows each library piece in the gallery's Detail view, which is closer than any stop
of the Watch camera and exists only to judge the sculpt.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SIZE = (1600, 1000)
HOURS = (("day", 14), ("night", 23))
#: Sets shown without a legend, for naming a specimen from its look alone.
BLIND = ("deposits_", "items_ground", "structures_", "stances_")
PAPER, INK = (255, 249, 235), (40, 34, 28)


def frame(page, url, set_id, level, hour, piece=None):
    params = {"set": set_id, "level": level, "hour": hour, "bare": 1}
    if piece is not None:
        params["piece"] = piece
    page.goto(url + "/specimens.html?" + urlencode(params))
    page.wait_for_selector("body[data-ready='1']", timeout=60000)
    box = page.evaluate("index => window.specimens.box(index ?? undefined)", piece)
    left, top = max(0, round(box["left"])), max(0, round(box["top"]))
    right, bottom = min(SIZE[0], round(box["right"])), min(SIZE[1], round(box["bottom"]))
    picture = Image.open(BytesIO(page.screenshot())).convert("RGB")
    return picture.crop((left, top, right, bottom))


def tag(picture, text):
    draw = ImageDraw.Draw(picture)
    box = draw.textbbox((6, 4), text)
    draw.rectangle((box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3), fill=PAPER)
    draw.text((6, 4), text, fill=INK)
    return picture


def flow(pictures, width, gap=6):
    """Lay pictures left to right on paper `width` wide, starting a new line when one is full."""
    lines, line, used = [], [], 0
    for picture in pictures:
        if line and used + picture.width > width:
            lines.append(line)
            line, used = [], 0
        line.append(picture)
        used += picture.width + gap
    lines.append(line)
    heights = [max(p.height for p in line) for line in lines]
    out = Image.new("RGB", (width, sum(heights) + gap * (len(lines) - 1)), PAPER)
    y = 0
    for line, height in zip(lines, heights):
        x = 0
        for picture in line:
            out.paste(picture, (x, y))
            x += picture.width + gap
        y += height + gap
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5206")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="*", help="Set ids to capture (default: every set)")
    parser.add_argument("--detail-only", action="store_true", help="Only the Detail row, for a quick look")
    parser.add_argument("--grey", nargs="*", default=[], help="Set ids that also get a greyscale sheet")
    parser.add_argument("--gpu", choices=("default", "low-power"), default="low-power",
                        help="low-power selects the integrated adapter, the budget's reference")
    parser.add_argument("--quality", type=int, default=82, help="WebP quality of the sheets")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.gpu == "low-power" else [])
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=1)
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        page.goto(args.url + "/specimens.html?bare=1")
        page.wait_for_selector("body[data-ready='1']", timeout=60000)
        sets = page.evaluate("window.specimens.sets.map(s => ({ id: s.id, title: s.title,"
                             " labels: s.pieces.map(p => p.label), kinds: s.pieces.map(p => p.kind) }))")
        # A partial capture updates the sets it names and keeps the rest of the report.
        kept = args.out / "report.json"
        report = json.loads(kept.read_text(encoding="utf8")) if args.only and kept.exists() else {}
        for entry in sets:
            name = entry["id"]
            if args.only and name not in args.only:
                continue
            rows = []
            if not args.detail_only:
                shots = {}
                for level in ("Island", "Mid", "Close"):
                    for time, hour in HOURS:
                        shots[level, time] = frame(page, args.url, name, level, hour)
                # The page still shows Close: read the hand check there.
                report[name] = {"carried": page.evaluate("window.specimens.crossings()")}
                island = [shots["Island", time] for time, _ in HOURS]
                rows = [tag(shots["Close", time], f"Close, {time}") for time, _ in HOURS]
                rows.append(flow([tag(shots["Mid", time], f"Mid, {time}") for time, _ in HOURS], 1500))
                rows.append(flow(island + [tag(p.resize((p.width * 4, p.height * 4), Image.NEAREST),
                                               f"Island x4, {time}") for p, (time, _) in zip(island, HOURS)], 1500))
            # The library's own pieces up close; the props that stand beside them for scale are left out.
            own = [i for i, kind in enumerate(entry["kinds"]) if kind in ("specimen", "pile", "carried", "shelter", "posed")
                   or (kind == "prop" and name.startswith(("pair_", "apart_")))]
            details = [frame(page, args.url, name, "Detail", 14, i) for i in own]
            rows.append(flow([tag(details[0], "Detail (gallery only), day")] + details[1:], 1500))
            width = max(row.width for row in rows)
            blind = name.startswith(BLIND)
            legend = name if blind else f"{name} ({entry['title']}), left to right: " + " | ".join(entry["labels"])
            rows = [row if row.width == width else flow([row], width) for row in rows]
            head = Image.new("RGB", (width, 22), PAPER)
            ImageDraw.Draw(head).text((6, 4), legend, fill=INK)
            rows.insert(0, head)
            sheet = Image.new("RGB", (width, sum(r.height for r in rows) + 6 * (len(rows) - 1)), PAPER)
            y = 0
            for row in rows:
                sheet.paste(row, (0, y))
                y += row.height + 6
            sheet.save(args.out / f"{name}.webp", quality=args.quality, method=6)
            if name in args.grey:
                sheet.convert("L").save(args.out / f"{name}-grey.webp", quality=args.quality, method=6)
        browser.close()
    kept.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    assert not problems, problems
    # A held item must not cross the face: none of its points may lie inside a head.
    crossed = [f"{name}: {item['label']}" for name, entry in report.items() for item in entry["carried"]
               if item.get("head")]
    assert not crossed, crossed


if __name__ == "__main__":
    main()
