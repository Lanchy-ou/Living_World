"""Capture the running local studies and exercise the turntable and face atlas."""

import argparse
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ORIGIN = "http://127.0.0.1:5194"


def check_braid(page, out):
    board = Image.new("RGB", (1000, 350), "#f8f5ee")
    draw = ImageDraw.Draw(board)
    try:
        label = ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        label = ImageFont.load_default(size=18)
    draw.text((15, 10), "Mia", font=label, fill="#343a33")
    views = [("Front", "0"), ("Her right", "90"), ("Back", "-180"), ("Her left", "-90")]
    for i, (title, angle) in enumerate(views):
        page.locator("#angle").fill(angle)
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        panel = page.locator(".lineup canvas").nth(1)
        crop = Image.open(BytesIO(panel.screenshot())).convert("RGB")
        crop.thumbnail((242, 276), Image.Resampling.LANCZOS)
        board.paste(crop, (i * 250 + (250 - crop.width) // 2, 45))
        draw.text((i * 250 + 8, 323), title, font=label, fill="#343a33")
    board.save(out / "mia-turnaround.png")


def capture(out):
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--enable-gpu"])
        page = browser.new_page(viewport={"width": 1280, "height": 820}, device_scale_factor=1)
        host = urlsplit(ORIGIN).netloc

        def local(route):
            url = route.request.url
            if urlsplit(url).netloc == host or url.startswith(f"blob:{ORIGIN}/"):
                route.continue_()
            else:
                problems.append(f"External request {url}")
                route.abort()

        page.route("**/*", local)
        page.on("pageerror", lambda error: problems.append(str(error)))
        page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error"
                and urlsplit(msg.location.get("url", "")).path != "/favicon.ico" else None)
        page.on("response", lambda r: problems.append(f"HTTP {r.status} {r.url}") if r.status >= 400
                and urlsplit(r.url).path != "/favicon.ico" else None)
        page.on("requestfailed", lambda r: problems.append(f"Failed {r.url}") if urlsplit(r.url).path != "/favicon.ico" else None)
        page.on("websocket", lambda ws: problems.append(f"External WebSocket {ws.url}")
                if urlsplit(ws.url).netloc != host else None)
        page.goto(ORIGIN + "/residents-clay/")
        try:
            page.locator("#turntable[data-rendered]").wait_for()
        except Exception:
            print(problems, flush=True)
            raise
        out.mkdir(parents=True, exist_ok=True)
        # A stationary three-quarter view for checking volume and the outfit cues.
        slider = page.locator("#angle")
        slider.fill("-18")
        page.wait_for_function("document.querySelector('output').value === '-18°'")
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        page.locator("main").screenshot(path=out / "turntable.png")
        first = page.locator(".lineup canvas").first
        image_at_rest = first.evaluate("c => c.toDataURL()")
        page.locator("#spin").click()
        page.wait_for_function("document.querySelector('output').value !== '-18°'")
        page.locator("#spin").click()
        assert first.evaluate("c => c.toDataURL()") != image_at_rest
        check_braid(page, out)
        for view, file in [("expressions", "expressions.png"), ("scale", "map-scale.png")]:
            page.locator(f'a[href="#{view}"]').click()
            page.locator(f"#{view}[data-rendered]").wait_for()
            page.mouse.move(0, 0)
            page.locator("main").screenshot(path=out / file)
            if view == "expressions":
                distinct = page.locator("#expressions canvas").evaluate_all(
                    "(nodes) => [0,5,10].map(n => new Set(nodes.slice(n,n+5).map(c=>c.toDataURL())).size)")
                assert distinct == [5, 5, 5], distinct
        print(f"Chrome {browser.version}; 15 distinct portraits within their rows; turntable rotation verified.")
        browser.close()
    if problems:
        raise RuntimeError("\n".join(problems))
    print("No page, console, HTTP or nonlocal network errors.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE.parents[2] / "docs/tasks/post-p3.5/evidence/CH-01")
    capture(parser.parse_args().out)
