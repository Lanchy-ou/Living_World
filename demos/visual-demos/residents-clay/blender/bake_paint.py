"""Bake the authored canvas paint to transparent texture strips for glTF."""

import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.add_script_tag(path=HERE / "face-paint.js")
        for resident in ("ella", "mia", "ryan"):
            url = page.evaluate("resident => faceAtlas(resident)", resident)
            (HERE.parent / "assets" / f"{resident}-paint.png").write_bytes(base64.b64decode(url.split(",")[1]))
        browser.close()


if __name__ == "__main__":
    main()
