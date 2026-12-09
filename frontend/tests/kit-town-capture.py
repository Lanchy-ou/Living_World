"""Capture evidence sheets of the town kit from its kit page.

Requires Playwright, Pillow and Chrome. Start the dev server first:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5212 --strictPort` (pass another port with `--url`).

Each sheet shows one set of the kit page at the Close, Mid and Map stops, by day and at
night, in frames of 1600 x 1000 CSS pixels cropped to the pieces. Close and Mid are shown
at their own size; Map is shown at its own size and enlarged four times without smoothing.
`--near` adds a row nearer than any camera stop, only to judge the sculpt.

The street scene is wider than the Close stop shows, so its Close frames look at two places:
the resident on a doorstep, by day and at night, and the middle of the scene.
"""
import argparse
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SIZE = (1600, 1000)
HOURS = (("day", 14), ("night", 23))
PAPER, INK = (255, 249, 235), (40, 34, 28)


def frame(page, url, set_id, level, hour, height=None, at=None):
    params = {"set": set_id, "level": level, "hour": hour, "bare": 1}
    if height:
        params["height"] = height
    if at:
        params["at"] = f"{at[0]:g},{at[1]:g}"
    page.goto(url + "/kits-town.html?" + urlencode(params))
    page.wait_for_selector("body[data-ready='1']", timeout=60000)
    box = page.evaluate("window.townKit.box()")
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
    parser.add_argument("--url", default="http://127.0.0.1:5212")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="*", help="Set ids to capture (default: every set)")
    parser.add_argument("--near", type=float, help="Also a day row framed this many tiles high")
    parser.add_argument("--near-only", action="store_true", help="Only the near row, for a quick look")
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
        page.goto(args.url + "/kits-town.html?bare=1")
        page.wait_for_selector("body[data-ready='1']", timeout=60000)
        sets = page.evaluate("window.townKit.sets.map(s => ({ id: s.id, title: s.title,"
                             " labels: s.pieces.map(p => p.label),"
                             " doorstep: s.pieces[0].kind === 'assembly' && s.pieces[0].residents.length"
                             " ? [s.pieces[0].residents[0].x, s.pieces[0].residents[0].y] : null }))")
        for entry in sets:
            name = entry["id"]
            if args.only and name not in args.only:
                continue
            rows = []
            if not args.near_only:
                shots = {(level, time): frame(page, args.url, name, level, hour)
                         for level in ("Island", "Mid", "Close") for time, hour in HOURS}
                far = [shots["Island", time] for time, _ in HOURS]
                if entry["doorstep"]:
                    rows = [tag(frame(page, args.url, name, "Close", hour, at=entry["doorstep"]),
                                f"Close, {time}, a resident on a doorstep") for time, hour in HOURS]
                    rows.append(tag(frame(page, args.url, name, "Close", 14, at=(0, 0)), "Close, day, the middle"))
                else:
                    rows = [tag(shots["Close", time], f"Close, {time}") for time, _ in HOURS]
                rows.append(flow([tag(shots["Mid", time], f"Mid, {time}") for time, _ in HOURS], 1500))
                rows.append(flow(far + [tag(p.resize((p.width * 4, p.height * 4), Image.NEAREST), f"Map x4, {time}")
                                        for p, (time, _) in zip(far, HOURS)], 1500))
            if args.near:
                rows.append(tag(frame(page, args.url, name, "Close", 14, args.near),
                                f"Nearer than Close ({args.near:g} tiles high, kit page only), day"))
            width = max(row.width for row in rows)
            rows = [row if row.width == width else flow([row], width) for row in rows]
            head = Image.new("RGB", (width, 22), PAPER)
            ImageDraw.Draw(head).text((6, 4), f"{name} ({entry['title']}), left to right: " + " | ".join(entry["labels"]),
                                      fill=INK)
            rows.insert(0, head)
            sheet = Image.new("RGB", (width, sum(r.height for r in rows) + 6 * (len(rows) - 1)), PAPER)
            y = 0
            for row in rows:
                sheet.paste(row, (0, y))
                y += row.height + 6
            sheet.save(args.out / f"{name}.webp", quality=args.quality, method=6)
        browser.close()
    assert not problems, problems


if __name__ == "__main__":
    main()
