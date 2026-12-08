"""FE-05 Debug captures and browser checks. Requires Playwright, Pillow and Chrome.

Serves a built `dist` on a free local port. First write the synthetic IA directory with
`node tests/lib/debug-ia.mjs <ia-dir>`; it holds `replay.json` and `ia/*.json`.

--label before   captures the map, resident panel, event drawer and inspection view only.
--label after    also checks the Watch/Debug tick round trip and that loading an IA in
                 Debug leaves Watch's DOM unchanged (CV-T06, CV-T18).
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright


class QuietFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def open_debug(page):
    """The app opens in Watch, in zh (ACC-01). Switch to Debug; a build that opens in Debug stays there."""
    page.wait_for_selector("main.app[data-mode]")
    if page.locator('main.app[data-mode="Watch"]').count():
        page.get_by_role("button", name="调试", exact=True).click()
    page.wait_for_selector('main.app[data-mode="Debug"]')


def shot(page, path):
    page.evaluate("document.fonts.ready")
    page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    Image.open(BytesIO(page.screenshot())).convert("RGB").save(path, quality=82, method=6)
    print("saved", path.name)


def seek(page, tick):
    box = page.get_by_role("spinbutton", name="Seek to tick")
    box.fill(str(tick))
    box.press("Enter")
    page.wait_for_function("t => document.querySelector('[aria-label=\"Seek to tick\"]').value === t", arg=str(tick))


def watch_dom(page, tick):
    page.get_by_role("button", name="Watch", exact=True).click()
    page.wait_for_selector(f'.clay-stage canvas[data-tick="{tick}"]')
    page.wait_for_timeout(400)
    return page.evaluate("document.querySelector('.stage').innerHTML")


def run(page, width, label, output, ia_dir):
    files = sorted(str(p) for p in (ia_dir / "ia").iterdir())
    page.get_by_label("Replay file", exact=True).set_input_files(str(ia_dir / "replay.json"))
    page.locator(".roster-item").first.wait_for()
    seek(page, 3)
    name = lambda state: output / f"{label}-{width}-{state}.webp"

    if label == "after":
        # CV-T18: the tick survives a Watch/Debug round trip.
        before_ia = watch_dom(page, 3)
        page.get_by_role("button", name="调试", exact=True).click()  # Watch is in zh
        page.locator(".roster-item").first.wait_for()
        assert page.get_by_role("spinbutton", name="Seek to tick").input_value() == "3"
        print(width, "tick 3 kept across Watch -> Debug")

    shot(page, name("map"))
    page.locator(".roster-item").first.click()
    page.locator(".resident-panel").wait_for()
    shot(page, name("resident"))
    page.get_by_role("button", name="Events", exact=True).click()
    page.locator(".events").wait_for()
    page.get_by_label("Filter by resident").select_option("ella")
    shot(page, name("events"))
    page.get_by_label("Filter by resident").select_option("")

    if label == "after":
        page.get_by_role("tab", name="Decision debug").click()
        page.get_by_text("No inspection loaded").first.wait_for()
        shot(page, name("inspection-none"))

    page.get_by_label("Inspection files").set_input_files(files)
    toggle = page.locator(".detail-toggles").get_by_role("button", name="Decision debug")
    toggle.wait_for()
    if label == "after":
        # Loading an IA closes an open inspection view; reopen it from the bottom bar.
        toggle.click()
        page.get_by_role("button", name="Failed speech", exact=True).click()
        page.get_by_text("Speech the system recorded as failed").wait_for()
    else:
        toggle.click()
        select = page.locator(".p3-selectors select")
        option = select.locator("option", has_text=":0000000002:ella")
        select.select_option(option.get_attribute("value"))
        page.get_by_text("Show failed speech").wait_for()
    shot(page, name("inspection"))

    if label == "after":
        # The join seen from single packets: a resolved failure, and feedback with no submission.
        page.get_by_role("button", name="Records", exact=True).click()
        select = page.locator(".p3-selectors select")
        for suffix, state, text in [(":0000000002:ella", "packet", "Speech the system recorded as failed"),
                                    (":0000000005:mia", "packet-unresolved", "Failed-speech join unresolved")]:
            select.select_option(select.locator("option", has_text=suffix).get_attribute("value"))
            page.get_by_text(text).wait_for()
            shot(page, name(state))

        # CV-T06: a bound IA loaded in Debug leaves Watch's DOM as it was.
        page.get_by_role("button", name="Close details").click()
        page.get_by_role("button", name="Close resident panel").click()
        after_ia = watch_dom(page, 3)
        assert after_ia == before_ia, "Watch DOM changed after loading an IA"
        assert "failed-speech-sentinel" not in page.evaluate("document.body.innerText")
        print(width, "Watch DOM unchanged with the IA loaded")
        page.get_by_role("button", name="调试", exact=True).click()  # Watch is in zh


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--label", choices=["before", "after"], required=True)
    parser.add_argument("--ia-dir", required=True, type=Path)
    parser.add_argument("--dist", type=Path, default=Path(__file__).resolve().parents[1] / "dist")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[2] / "docs/tasks/post-p3.5/evidence/FE-05")
    args = parser.parse_args()
    handler = partial(QuietFiles, directory=args.dist)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.chrome)
            for width, height in [(1600, 1000), (1280, 800)]:
                page = browser.new_page(viewport={"width": width, "height": height})
                problems = []
                page.on("pageerror", lambda e: problems.append(str(e)))
                page.on("request", lambda req: problems.append(req.url) if
                        urlsplit(req.url).netloc not in ("", urlsplit(url).netloc) else None)
                page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)
                page.goto(url)
                open_debug(page)
                run(page, width, args.label, args.output, args.ia_dir)
                assert not problems, problems
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
