"""Capture UI-02B on the local worktree's Vite server. Use --plates for source art."""
import argparse
import json
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[4] / "demos/visual-demos/ui-cards/assets"
BASE = "http://127.0.0.1:5197"


def audited_page(browser, width, height, problems):
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
    host = urlsplit(BASE).netloc

    def local(route):
        if urlsplit(route.request.url).netloc == host or route.request.url.startswith(f"blob:{BASE}/"):
            route.continue_()
        else:
            problems.append(f"External request {route.request.url}")
            route.abort()

    page.route("**/*", local)
    page.on("websocket", lambda ws: problems.append(ws.url) if urlsplit(ws.url).netloc != host else None)
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("console", lambda m: problems.append(m.text) if m.type == "error" and
            urlsplit(m.location.get("url", "")).path != "/favicon.ico" else None)
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 and
            urlsplit(r.url).path != "/favicon.ico" else None)
    return page


def plates(browser, problems):
    ASSETS.mkdir(parents=True, exist_ok=True)
    page = audited_page(browser, 1600, 1000, problems)
    anchors = {}
    for view in ("full", "mid", "close"):
        page.goto(f"{BASE}/style-slice-clay/?plate={view}#{view}")
        page.wait_for_function("window.__ready === true", timeout=90000)
        assert page.locator("[data-minute='845']").get_attribute("aria-pressed") == "true"
        anchors[view] = page.locator(".tag").evaluate_all("""tags => Object.fromEntries(tags.map(t => {
            const box = t.getBoundingClientRect();
            return [t.textContent, [+(100*(box.x+box.width/2)/innerWidth).toFixed(3),
                +(100*box.bottom/innerHeight).toFixed(3)]];
        }))""")
        page.add_style_tag(content=".bar,.tag { visibility:hidden!important }")
        frame = Image.open(BytesIO(page.screenshot())).convert("RGB")
        frame.save(ASSETS / f"{view}.webp", quality=93, method=5)
    (ASSETS / "anchors.json").write_text(json.dumps(anchors, indent=2) + "\n", encoding="utf8")
    page.goto(f"{BASE}/residents-clay/#expressions")
    page.locator("#expressions[data-rendered]").wait_for()
    page.add_style_tag(content="header,.controls,.legend {visibility:hidden} #expressions {grid-template-columns:65px repeat(5,360px)} #expressions canvas {aspect-ratio:1.1}")
    page.evaluate("window.dispatchEvent(new Event('resize'))")
    page.wait_for_function("document.querySelector('#expressions canvas').width >= 540")
    for name, expression in [("Ella", "worried"), ("Ella", "calm"), ("Mia", "calm"),
                             ("Ryan", "tired"), ("Ryan", "calm")]:
        canvas = page.get_by_label(f"{name}, {expression}", exact=True)
        frame = Image.open(BytesIO(canvas.screenshot())).convert("RGB")
        frame.save(ASSETS / f"{name.lower()}-{expression}.webp", quality=95)
    page.close()


def set_time(page, minute):
    page.locator(".timeline input").fill(str(minute))


def ready(page):
    page.evaluate("""async () => {
        await document.fonts.ready;
        await Promise.all(Array.from(document.images, im => im.decode()));
        await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
    }""")


def luminance(rgb):
    linear = [v / 3294.6 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in rgb]
    return sum(v * w for v, w in zip(linear, (.2126, .7152, .0722)))


def check_text(page):
    # Sample the actual surface beneath each visible text fragment, including map/gradient.
    samples = page.evaluate("""() => {
        const walker = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
        const samples = [];
        while (walker.nextNode()) {
            const node = walker.currentNode, el = node.parentElement;
            if (!node.textContent.trim()) continue;
            const style = getComputedStyle(el);
            const range = new Range();
            range.selectNodeContents(node);
            for (const r of range.getClientRects()) {
                const x = Math.floor(r.x + r.width/2), y = Math.floor(r.y + r.height/2);
                if (r.width && r.height && el.contains(document.elementFromPoint(x,y))) {
                    samples.push([node.textContent, style.color, parseFloat(style.fontSize), x, y]);
                }
            }
        }
        return samples;
    }""")
    hidden = page.add_style_tag(content="* {-webkit-text-fill-color:transparent !important; text-shadow:none !important}")
    surface = Image.open(BytesIO(page.screenshot())).convert("RGB")
    hidden.evaluate("s => s.remove()")
    for label, color, size, x, y in samples:
        if re.search(r"[\u3400-\u9fff]", label):
            assert size >= 15, (label, size)
        foreground = luminance([int(n) for n in re.findall(r"\d+", color)[:3]])
        background = luminance(surface.getpixel((x, y)))
        ratio = (max(foreground, background) + .05) / (min(foreground, background) + .05)
        assert ratio >= 4.5, (label, round(ratio, 2), x, y)


def shot(page, filename):
    ready(page)
    page.mouse.move(2, 2)
    if "-grey" not in filename:
        check_text(page)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.evaluate("document.documentElement.scrollHeight === innerHeight")
    if page.locator(".detail-board").count():
        assert page.evaluate("""() => {
            const head = document.querySelector('.mast').getBoundingClientRect().bottom;
            const foot = document.querySelector('.clock-bar').getBoundingClientRect().top;
            return [...document.querySelector('.detail-board').children].every(el => {
                const box = el.getBoundingClientRect();
                return box.top >= head && box.bottom < foot;
            });
        }"""), filename
    for selector in (".record-side .stack", ".face-stats .need", ".watch-pile .entry-body"):
        assert page.locator(selector).evaluate_all(
            "els => els.every(el => el.scrollWidth <= el.clientWidth+1 && el.scrollHeight <= el.clientHeight+1)"
        ), (filename, selector)
    Image.open(BytesIO(page.screenshot())).convert("RGB").save(HERE / filename, lossless=True, method=4)


def chronological(page):
    minutes = page.locator(".stack .entry").evaluate_all("nodes => nodes.map(n => +n.dataset.minute)")
    assert minutes == sorted(minutes), minutes
    return minutes


def study(browser, problems):
    for width, height in ((1600, 1000), (1280, 800)):
        dims = f"{width}x{height}"
        page = audited_page(browser, width, height, problems)
        for lang in ("zh", "en"):
            page.goto(f"{BASE}/ui-cards/?capture={lang}#watch")
            page.locator(f".languages [lang={lang}]").click()
            assert page.locator(".clock").inner_text() == "14:05"
            assert chronological(page) == [840, 841]
            shot(page, f"watch-{lang}-{dims}.webp")
            page.locator(".older").click()
            assert chronological(page) == [820, 830, 840, 841]
            page.locator(".pile-toggle").click()
            assert not page.locator(".watch-pile .stack").count()
            page.locator(".pile-toggle").click()
            for index, scale in enumerate(("full", "mid", "close")):
                page.locator(".zoom button").nth(index).click()
                assert page.locator(".map-plate").get_attribute("src").endswith(scale + ".webp")
            page.locator(".zoom button").first.click()
            for name in ("ella", "mia", "ryan"):
                page.locator(f".watch-hand [data-resident={name}]").click()
                page.wait_for_url(f"**#resident/{name}")
                assert page.locator(".resident-face .cameo img").get_attribute("src").split("/")[-1].startswith(name)
                shot(page, f"resident-{name}-{lang}-{dims}.webp")
                page.locator(".map-return").click()
            set_time(page, 860)
            if page.locator(".older").get_attribute("aria-expanded") == "false":
                page.locator(".older").click()
            assert chronological(page) == [820, 830, 840, 841, 860]
            assert not page.locator("[data-kind=draft]").count()
            page.locator(".read-pair").click()
            page.wait_for_url("**#dialogue")
            page.locator(".record-side").wait_for()
            assert chronological(page) == [830, 840, 841, 860]
            assert page.locator(".clock").inner_text() == "14:20"
            assert page.locator("html").get_attribute("lang").startswith(lang)
            shot(page, f"dialogue-{lang}-{dims}.webp")
            if lang == "en" and width == 1280:
                page.add_style_tag(content=".table {filter:grayscale(1)}").evaluate("s => s.id='grey'")
                shot(page, "dialogue-en-1280x800-grey.webp")
                page.locator("#grey").evaluate("s => s.remove()")
            page.locator(".aside-entry summary").first.click()
            assert page.locator(".aside-entry .utterance").is_visible()
            page.locator(".aside-entry summary").first.click()
            page.locator(".mast-tools .switch").first.locator("button").nth(1).click()
            assert page.locator(".aside-entry .draft").is_visible()
            if lang == "en" and width == 1280:
                shot(page, "dialogue-debug-en-1280x800.webp")
            page.locator(".mast-tools .switch").first.locator("button").first.click()
            assert not page.locator("[data-kind=draft]").count()
            set_time(page, 815)
            assert not chronological(page)
            page.locator(".play").click()
            page.wait_for_function("document.querySelector('.clock').textContent !== '13:35'")
            page.locator(".play").click()
        page.close()
    page = audited_page(browser, 1280, 800, problems)
    page.goto(f"{BASE}/ui-cards/#icons")
    ready(page)
    assert page.locator(".icon-sheet svg").evaluate_all("a => a.length > 0 && a.every(s => s.getBoundingClientRect().width === 16)")
    page.locator(".icon-sheet").screenshot(path=HERE / "icons-16px.png")
    page.close()
    print("Captured both locales and viewports, all residents, debug, greyscale and 16 px marks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plates", action="store_true")
    args = parser.parse_args()
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--enable-gpu"])
        if args.plates:
            plates(browser, problems)
        else:
            study(browser, problems)
        browser.close()
    if problems:
        raise RuntimeError("\n".join(problems))
