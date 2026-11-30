"""Capture the local clay source plates (--plates) or the bilingual desk study."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import expect, sync_playwright

OUT = Path(__file__).resolve().parent
ASSETS = OUT.parents[4] / "demos/visual-demos/ui-desk/assets"
ORIGIN = "http://127.0.0.1:5196"


def plates(browser):
    ASSETS.mkdir(parents=True, exist_ok=True)
    width, height = 1400, 920
    page = browser.new_page(viewport={"width": width, "height": height})
    anchors = {}
    for view in ("full", "mid", "close"):
        page.goto(f"{ORIGIN}/style-slice-clay/?plate={view}#{view}")
        page.wait_for_function("window.__ready === true", timeout=90000)
        expect(page.locator('[data-minute="845"]')).to_have_attribute("aria-pressed", "true")
        anchors[view] = page.locator(".tag").evaluate_all("""tags => Object.fromEntries(tags.map(t => {
          const box = t.getBoundingClientRect();
          return [t.textContent, [(box.x + box.width / 2) / innerWidth, box.bottom / innerHeight]];
        }))""")
        page.add_style_tag(content=".overlay, .bar { visibility: hidden }")
        frame = Image.open(BytesIO(page.locator("#app canvas").screenshot()))
        frame.save(ASSETS / f"{view}.webp", quality=95, method=5)
    (ASSETS / "anchors.json").write_text(json.dumps(anchors, indent=2) + "\n", encoding="utf-8")
    page.goto(f"{ORIGIN}/residents-clay/#expressions")
    page.wait_for_selector("#expressions[data-rendered]", timeout=90000)
    page.add_style_tag(content="#expressions {grid-template-columns: 65px repeat(5,390px)} "
                               "#expressions canvas {width: 390px; height: 320px}")
    page.evaluate("window.dispatchEvent(new Event('resize'))")
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    for name, mood in (("Ella", "worried"), ("Ella", "calm"), ("Mia", "calm"),
                       ("Ryan", "tired"), ("Ryan", "calm")):
        panel = page.locator(f'canvas[aria-label="{name}, {mood}"]')
        # Render just the source portrait canvas. Labels and controls stay outside the crop.
        frame = Image.open(BytesIO(panel.screenshot()))
        frame.save(ASSETS / f"{name.lower()}-{mood}.webp", quality=97)
    page.close()


def settle(page):
    page.mouse.move(0, 0)
    page.evaluate("""async () => {
      document.activeElement.blur();
      await document.fonts.ready;
      await Promise.all([...document.images].map(im => im.decode()));
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    }""")


def audit(page):
    return page.evaluate("""() => {
      const issues = [];
      const w = document.documentElement;
      if (w.scrollHeight > innerHeight || w.scrollWidth > innerWidth) issues.push('viewport');
      for (const e of document.querySelectorAll('.notebook-feed,.left-leaf,.right-leaf,.file-paper,.file-values')) {
        if (e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2)
          issues.push(e.className + ' overflow ' + [e.clientWidth,e.scrollWidth,e.clientHeight,e.scrollHeight]);
      }
      const collides = (a,b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
      const shapes = [...document.querySelectorAll('.bubble,.map-letter,.roster-slip,.map-caption,.lenses')];
      for (const [i, a] of shapes.entries()) for (const b of shapes.slice(i + 1)) {
        if (collides(a.getBoundingClientRect(),b.getBoundingClientRect()))
          issues.push(a.className + ' overlaps ' + b.className);
      }
      // Count obscured words by checking their glyph boxes against browser hit testing.
      const walker = document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT);
      for(let t; t=walker.nextNode();) {
        if (!t.textContent.trim()) continue;
        const el = t.parentElement;
        const range = new Range(); range.selectNodeContents(t);
        for(const rect of range.getClientRects()) {
          if(rect.width === 0) continue;
          if (rect.left < 0 || rect.top < 0 || rect.right > innerWidth+1 || rect.bottom > innerHeight+1)
            issues.push('outside: ' + t.textContent);
          if (el.closest('.bubble')) continue;
          const top = document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2);
          if (top && top !== el && !el.contains(top) && !top.contains(el))
            issues.push('covered: ' + t.textContent + ' by ' + top.className);
        }
      }
      return issues;
    }""")


def check_print(page, issues, label):
    """Sample the actual paper behind each text run, including shaded folds and labels."""
    runs = page.evaluate(r"""() => {
      const walker = document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT);
      const out = [];
      for (let t; t = walker.nextNode();) {
        if (!t.textContent.trim()) continue;
        const range = new Range(); range.selectNodeContents(t);
        const style = getComputedStyle(t.parentElement);
        for (const r of range.getClientRects()) {
          if (r.width && r.height) out.push({text:t.textContent, x:Math.floor(r.x+r.width/2),
            y:Math.floor(r.y+r.height/2), ink:style.color.match(/[\d.]+/g).slice(0,3).map(Number),
            small:/[\u3400-\u9fff]/u.test(t.textContent) && parseFloat(style.fontSize)<15});
        }
      }
      return out;
    }""")
    hidden = page.add_style_tag(content="main * {-webkit-text-fill-color: transparent !important}")
    paper = Image.open(BytesIO(page.screenshot())).convert("RGB")
    hidden.evaluate("el => el.remove()")

    def luminance(rgb):
        def linear(value):
            x = value / 255
            return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
        return sum(w * linear(c) for c, w in zip(rgb, (.2126, .7152, .0722)))

    ratios = []
    for run in runs:
        if run["small"]:
            issues.append(f"{label}: Chinese text below 15 px: {run['text']}")
        light, dark = sorted((luminance(run["ink"]), luminance(paper.getpixel((run["x"], run["y"])))), reverse=True)
        ratio = (light + .05) / (dark + .05)
        ratios.append(ratio)
        if ratio < 4.5:
            issues.append(f"{label}: contrast {ratio:.2f}: {run['text']}")
    return min(ratios)


def seek(page, minute):
    page.get_by_role("slider").fill(str(minute))
    expect(page.locator(".clock-block time")).to_have_text(f"{minute//60:02d}:{minute%60:02d}")


def capture(browser, width, height, lang, issues):
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
    host = urlsplit(ORIGIN).netloc

    def local(route):
        if urlsplit(route.request.url).netloc == host:
            route.continue_()
        else:
            issues.append("external " + route.request.url)
            route.abort()

    page.route("**/*", local)
    page.on("pageerror", lambda e: issues.append(str(e)))
    page.on("console", lambda msg: issues.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda r: issues.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)
    page.on("websocket", lambda ws: issues.append(ws.url) if urlsplit(ws.url).netloc != host else None)
    page.goto(ORIGIN + "/ui-desk/")
    if lang == "en":
        page.locator(".lang").click()
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN" if lang == "zh" else "en")

    def check(label):
        settle(page)
        issues.extend(f"{label}/{lang}/{width}: {p}" for p in audit(page))

    ratios = []

    def save(label):
        check(label)
        ratios.append(check_print(page, issues, f"{label}/{lang}/{width}"))
        page.screenshot(path=OUT / f"{label}-{lang}-{width}x{height}.webp", type="webp", quality=93)

    save("watch")
    expect(page.locator(".bubble")).to_have_count(2)
    expect(page.locator(".map-letter")).to_have_count(3)
    for i, zoom in enumerate(("full", "mid", "close")):
        page.locator(".lenses button").nth(i).click()
        expect(page.locator(".plate")).to_have_attribute("src", f"./assets/{zoom}.webp")
        check("watch-" + zoom)
    page.locator(".map-letter").first.click()
    for id in ("ella", "mia", "ryan"):
        page.locator(f'.file-tabs a[href="#resident/{id}"]').click()
        save("resident-" + id)
    page.locator('.tabs a[href="#dialogue"]').click()
    page.locator('[data-ref="g-1"]').click()
    save("dialogue")
    if width == 1280 and lang == "en":
        sheet = page.add_style_tag(content="html {filter: grayscale(1)}")
        page.screenshot(path=OUT / "dialogue-en-1280x800-greyscale.png")
        sheet.evaluate("el => el.remove()")
    expect(page.locator(".right-leaf [data-entry]")).to_have_count(3)
    expect(page.locator('.separate [data-entry="g-1"]')).to_have_count(1)
    expect(page.locator("[data-failed]")).to_have_count(0)
    page.locator(".mode button").last.click()
    expect(page.locator("[data-failed]")).to_have_count(1)
    check("dialogue-debug")
    seek(page, 849)
    expect(page.locator("[data-failed]")).to_have_count(0)
    seek(page, 850)
    expect(page.locator("[data-failed]")).to_have_count(1)
    page.locator('.tabs a[href="#watch"]').click()
    expect(page.locator("[data-failed]")).to_have_count(0)
    for ref in ("u-1", "u-2", "u-3", "a-1", "g-1"):
        page.locator(f'[data-ref="{ref}"]').click()
        check("watch-debug-" + ref)
    times = page.locator(".notebook-feed time").all_text_contents()
    assert times == sorted(times) and len(times) == 5
    page.locator('.tabs a[href="#resident/ryan"]').click()
    page.locator('.file-tabs a[href="#resident/ella"]').click()
    seek(page, 859)
    expect(page.locator("[data-apples]")).to_have_attribute("data-apples", "2")
    seek(page, 860)
    expect(page.locator("[data-apples]")).to_have_attribute("data-apples", "0")
    page.locator('.file-tabs a[href="#resident/mia"]').click()
    expect(page.locator("[data-apples]")).to_have_attribute("data-apples", "2")
    page.locator(".play").click()
    expect(page.locator(".clock-block time")).to_have_text("14:21")
    page.locator(".play").click()
    page.locator(".lang").click()
    expect(page.locator('.file-tabs a[aria-current]')).to_have_attribute("href", "#resident/mia")
    page.close()
    print(f"{width}x{height} {lang}: minimum sampled contrast {min(ratios):.2f}:1", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plates", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome", args=["--enable-gpu"])
        if args.plates:
            plates(browser)
        else:
            issues = []
            for width, height in ((1600, 1000), (1280, 800)):
                for lang in ("zh", "en"):
                    capture(browser, width, height, lang, issues)
            print(f"Chrome {browser.version}, 20 colour frames and one greyscale frame")
            if issues:
                raise AssertionError("\n".join(issues))
        browser.close()
