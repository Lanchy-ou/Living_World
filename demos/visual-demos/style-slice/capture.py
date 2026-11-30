"""Capture the style slice at the three viewing distances, plus the fruit-tree and face checks.

Usage (dev server running on 5190):
  python demos/visual-demos/style-slice/capture.py [OUT_DIR]
"""

import os
import sys

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:5190/style-slice/"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
MOODS = ["calm", "happy", "hungry", "tired", "worried"]


def main():
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--enable-gpu"])
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.goto(URL + "#full")
        page.wait_for_function("window.__ready === true", timeout=30000)
        page.wait_for_timeout(800)

        def view(v, name):
            page.click(f"[data-view={v}]")
            page.wait_for_timeout(1600)
            page.screenshot(path=os.path.join(OUT, f"{name}.png"))

        view("full", "slice-1-full")
        view("mid", "slice-2-mid")
        view("close", "slice-3-close")
        page.click("[data-picked]")
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(OUT, "slice-3-close-picked.png"))
        page.click("[data-picked]")
        view("portrait", "slice-4-portrait")
        for m in MOODS:
            page.click(f"[data-mood={m}]")
            page.wait_for_timeout(250)
            page.screenshot(path=os.path.join(OUT, f"face-{m}.png"), clip={"x": 560, "y": 160, "width": 480, "height": 480})
        browser.close()
    print("errors:", errors or "none")


if __name__ == "__main__":
    main()
