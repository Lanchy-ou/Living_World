"""Capture the five local study routes and exercise their shared playback state."""

from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/tasks/post-p3.5/evidence/UI-01"
ORIGIN = "http://127.0.0.1:5195"
VIEWS = ("watch", "resident", "dialogue", "expressions", "style")


def navigate(page, view):
    page.locator(f'nav a[href="#{view}"]').click()
    expect(page.locator("nav a[aria-current]")).to_have_attribute("href", f"#{view}")


def seek(page, minute):
    slider = page.get_by_role("slider")
    slider.focus()
    slider.press("Home")
    for _ in range(minute - int(slider.get_attribute("min"))):
        slider.press("ArrowRight")
    expect(slider).to_have_value(str(minute))


def settle(page):
    page.evaluate("""async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map(image => image.decode()));
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")


def audit(page, width, height):
    """Check visible text against its surface, clipping ancestors and viewport."""
    return page.evaluate("""([width,height]) => {
      const errors = [];
      const rgb = text => text.match(/[\\d.]+/g).map(Number);
      const luminance = c => c.slice(0, 3).map(v => {
        const x = v / 255;
        return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
      }).reduce((sum, v, i) => sum + v * [.2126,.7152,.0722][i], 0);
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let text; (text = walker.nextNode());) {
        const el = text.parentElement;
        if (!text.textContent.trim() || el.closest('script,style,button:disabled')) continue;
        const range = document.createRange();
        range.selectNodeContents(text);
        const bounds = range.getBoundingClientRect();
        if (!bounds.width || !bounds.height) continue;
        let bg;
        for (let p = el; p; p = p.parentElement) {
          const style = getComputedStyle(p);
          const colour = rgb(style.backgroundColor);
          if (!bg && (colour.length === 3 || colour[3] === 1)) bg = colour;
          if (/(hidden|clip)/.test(style.overflow)) {
            const box = p.getBoundingClientRect();
            if (bounds.x < box.x-1 || bounds.right > box.right+1 ||
                bounds.y < box.y-1 || bounds.bottom > box.bottom+1)
              errors.push('clipped: '+text.textContent);
          }
        }
        if (bounds.x < -1 || bounds.right > width+1 || bounds.y < -1 || bounds.bottom > height+1)
          errors.push('outside viewport: '+text.textContent);
        const ink = luminance(rgb(getComputedStyle(el).color)), paper = luminance(bg);
        if ((Math.max(ink,paper)+.05)/(Math.min(ink,paper)+.05) < 4.5)
          errors.push('contrast: '+text.textContent);
      }
      if (document.documentElement.scrollWidth>width || document.documentElement.scrollHeight>height)
        errors.push('document overflows viewport');
      const tags = [...document.querySelectorAll('.map-tag,.bubble,.map-listener')].map(e=>e.getBoundingClientRect());
      if (tags.some((a,i)=>tags.slice(i+1).some(b=>a.x<b.right && a.right>b.x && a.y<b.bottom && a.bottom>b.y)))
        errors.push('map annotations overlap');
      return errors;
    }""", [width, height])


def capture(browser, width, height, lang, problems):
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
    origin = urlsplit(ORIGIN).netloc

    def local(route):
        if urlsplit(route.request.url).netloc != origin:
            problems.append(f"External request {route.request.url}")
            route.abort()
        else:
            route.continue_()

    page.route("**/*", local)
    page.on("websocket", lambda ws: problems.append(ws.url) if urlsplit(ws.url).netloc != origin else None)
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.goto(ORIGIN + "/ui-study/")
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    if lang == "en":
        page.get_by_role("button", name="EN", exact=True).click()
    for view in VIEWS:
        navigate(page, view)
        if view == "dialogue":
            page.locator('[data-ref="g-1"]').click()
        elif view == "expressions":
            seek(page, 845)
        page.mouse.move(0, 0)
        page.evaluate("document.activeElement.blur()")
        settle(page)
        page.screenshot(path=OUT / f"{view}-{lang}-{width}x{height}.png")
        problems.extend(f"{view}/{lang}/{width}: {e}" for e in audit(page, width, height))
        if (width, lang, view) == (1280, "en", "dialogue"):
            sheet = page.add_style_tag(content="html { filter: grayscale(1) }")
            page.screenshot(path=OUT / "dialogue-en-1280x800-greyscale.png")
            sheet.evaluate("el => el.remove()")
    verify(page, lang, width, height, problems)
    page.close()


def verify(page, lang, width, height, problems):
    navigate(page, "watch")
    expect(page.locator(".marks button")).to_have_count(5)
    expect(page.locator(".bubble")).to_have_count(2)
    expect(page.locator(".map-tag")).to_have_count(3)
    expect(page.locator(".clock-block time")).to_have_text("14:05")
    page.locator(".segment button").last.click()
    expect(page.locator(".map-debug")).to_contain_text("ryan")
    expect(page.locator(".watch-report")).to_contain_text("去泉水补水。")
    page.locator(".segment button").first.click()
    page.locator(".map-zoom button").last.click()
    expect(page.locator(".map-photo")).to_have_attribute("src", "/ui-study/assets/map-close.webp")
    page.locator(".map-tag").first.click()
    apples = page.locator(".inventory")
    expect(apples).to_have_attribute("data-apples", "2")
    expect(page.locator(".report dd").first).to_have_text("去泉水补水。")
    expect(page.locator(".debug-note")).to_have_count(0)
    page.locator(".segment button").last.click()
    expect(page.locator(".debug-note")).to_be_visible()
    page.locator(".segment button").first.click()
    seek(page, 859)
    expect(apples).to_have_attribute("data-apples", "2")
    page.get_by_role("slider").press("ArrowRight")
    expect(apples).to_have_attribute("data-apples", "0")
    page.locator(".picker button").nth(1).click()
    expect(apples).to_have_attribute("data-apples", "2")
    navigate(page, "dialogue")
    expect(page.locator(".clock-block time")).to_have_text("14:20")
    for kind in ("utterance", "rule_utterance", "request", "reply", "agreement", "delivery", "draft"):
        expect(page.locator(f'[data-kind="{kind}"]')).to_have_count(1)
    expect(page.locator("blockquote")).to_contain_text("13:50")
    expect(page.locator(".heard")).to_have_count(3)
    draft = "要不要请莱恩陪我去泉水？"
    expect(page.locator(".drafts")).to_contain_text(draft)
    expect(page.locator(".transcript")).not_to_contain_text(draft)
    navigate(page, "watch")
    expect(page.locator("main")).not_to_contain_text(draft)
    expect(page.locator(".rail-feed [data-kind=delivery]")).to_have_count(1)
    seek(page, 859)
    expect(page.locator(".rail-feed [data-kind=delivery]")).to_have_count(0)
    navigate(page, "resident")
    expect(apples).to_have_attribute("data-apples", "0")
    expect(page.locator(".picker button[aria-pressed=true]")).to_have_text("米娅" if lang=="zh" else "Mia")
    navigate(page, "expressions")
    expect(page.locator(".face-table td img")).to_have_count(15)
    navigate(page, "watch")
    page.locator(".segment button").last.click()
    for mark in ("u-1", "u-2", "u-3", "a-1", "g-1"):
        page.locator(f'[data-ref="{mark}"]').click()
        problems.extend(f"watch/{mark}/{lang}/{width}: {e}" for e in audit(page, width, height))
    page.locator(".segment button").first.click()
    page.locator(".play").click()
    expect(page.locator(".clock-block time")).to_have_text("14:21", timeout=2500)
    page.locator(".play").click()
    seek(page, 849)
    navigate(page, "dialogue")
    expect(page.locator(".drafts [data-kind=draft]")).to_have_count(0)
    page.get_by_role("slider").press("ArrowRight")
    expect(page.locator(".drafts [data-kind=draft]")).to_have_count(1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for width, height in ((1600, 1000), (1280, 800)):
            for lang in ("zh", "en"):
                capture(browser, width, height, lang, problems)
                print(f"{width}x{height} {lang} captured and exercised", flush=True)
        print(f"Chrome {browser.version}")
        browser.close()
    if problems:
        raise RuntimeError("\n".join(problems))


if __name__ == "__main__":
    main()
