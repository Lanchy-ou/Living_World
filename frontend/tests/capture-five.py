"""CH-03 browser checks and captures: Leo and Hana beside Ella, Mia and Ryan in Watch.

Requires Playwright, Pillow, Node and a Chrome executable. It serves the built `dist` on
the given port, loads the synthetic five-resident scene by day and by night, checks what
the scene reports and writes webp captures plus a JSON report to the evidence folder.

    pnpm --dir frontend build
    python frontend/tests/capture-five.py --chrome <chrome.exe> [--low-power] [--port 5207]
"""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("capture_watch", HERE / "capture-watch.py")
watch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(watch)

CAST = ["ella", "mia", "ryan", "leo", "hana"]
# The roster cards follow the declared id order.
CARD = {name: index for index, name in enumerate(sorted(CAST))}
FACES = {"leo": ["calm", "hungry", "worried", "tired"], "hana": ["calm", "tired", "hungry", "worried"]}
CELLS = {"calm": "0", "hungry": "2", "tired": "3", "worried": "4"}
# The tags and quantity badges are hidden for the captures a reviewer names the residents from.
UNLABELLED = ".cue-layer, .clay-overlay { opacity: 0 !important; }"


def crop(picture, box):
    return picture.crop(tuple(round(v) for v in box))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--port", type=int, default=5207)
    parser.add_argument("--low-power", action="store_true", help="Use the integrated adapter (--force_low_power_gpu)")
    parser.add_argument("--out", default=str(HERE.parents[1] / "docs/tasks/post-p3.5/evidence/CH-03"))
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(watch.QuietFiles, directory=str(HERE.parent / "dist")))
    Thread(target=server.serve_forever, daemon=True).start()
    report, failures = {"served": "production build", "lowPower": args.low_power}, []

    def expect(where, facts):
        report[where] = facts
        if not all(value for value in facts.values() if isinstance(value, bool)):
            failures.append({"where": where, "facts": facts})

    with tempfile.TemporaryDirectory() as scenes, sync_playwright() as playwright:
        subprocess.run(["node", str(HERE / "lib/five-residents.mjs"), scenes], check=True, cwd=HERE.parent,
                       stdout=subprocess.DEVNULL)
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.low_power else [])
        v = watch.Viewer(browser, f"http://127.0.0.1:{args.port}", (1600, 1000), Path(scenes))
        page = v.page

        def stage():
            box = page.locator(".clay-stage canvas").bounding_box()
            return box["x"], box["y"], box["x"] + box["width"], box["y"] + box["height"]

        def figures():
            return {f["id"]: f for f in v.scene()["figures"]}

        def unlabelled(width, height):
            """The middle of the stage, around the followed resident, without tags."""
            tag = page.add_style_tag(content=UNLABELLED)
            left, top, right, bottom = stage()
            x, y = (left + right) / 2, (top + bottom) / 2
            picture = crop(v.shot(), (x - width / 2, y - height / 2, x + width / 2, y + height / 2))
            tag.evaluate("node => node.remove()")
            return picture

        # Recognition at Mid and Close, by day and at night, with and without the tags.
        for scene, name in (("five", "day"), ("five-night", "night")):
            v.open(scene)
            v.seek(0)
            v.stop(1)
            v.follow(CARD["ryan"])
            seen = figures()
            expect(f"{name} mid", {
                "each resident uses its own figure": all(seen[who]["asset"] == who for who in CAST),
                "all five stand": not any(seen[who]["lying"] for who in CAST),
                "tags": page.evaluate("[...document.querySelectorAll('.cue-tag')].map(t => t.textContent.trim())"),
            })
            watch.save(unlabelled(840, 520), out / f"watch-{name}-mid-unlabelled.webp", quality=90)
            watch.save(crop(v.shot(), stage()), out / f"watch-{name}-mid.webp", 0.6)
            close = []
            v.stop(2)
            for who in ("leo", "hana"):
                v.follow(CARD[who])
                close.append(unlabelled(640, 480))
            watch.save(watch.sheet(close, 2, 1), out / f"watch-{name}-close.webp", quality=90)
        report["adapter"] = v.gpu()

        # Loads, sleep and death at Close, by day.
        v.open("five")
        v.stop(2)
        states = []
        for tick, label in ((1, "loads"), (3, "asleep"), (5, "dead")):
            v.seek(tick)
            seen = figures()
            if tick == 1:
                expect("loads", {"Leo carries two apples": seen["leo"]["apples"] == 2 and not seen["leo"]["canteen"],
                                 "Hana carries two apples and the canteen": seen["hana"]["apples"] == 2 and seen["hana"]["canteen"]})
            else:
                expect(label, {f"{who} lies, greyed only when dead": seen[who]["lying"] and seen[who]["greyed"] == (tick == 5)
                               for who in ("leo", "hana")}
                       | {f"{who} lift above the ground": round(seen[who]["lift"], 4) for who in ("leo", "hana")})
            for who in ("leo", "hana"):
                v.follow(CARD[who])
                states.append(unlabelled(520, 400))
        watch.save(watch.sheet(states, 2, 1), out / "watch-loads-asleep-dead.webp", quality=88)

        # Roster portraits and the two resident cards with the recorded-need expressions.
        v.seek(0)
        v.stop(1)
        roster = page.locator(".hand-card")
        boxes = [roster.nth(i).bounding_box() for i in range(roster.count())]
        left, top = min(b["x"] for b in boxes), min(b["y"] for b in boxes)
        right, bottom = max(b["x"] + b["width"] for b in boxes), max(b["y"] + b["height"] for b in boxes)
        watch.save(crop(v.shot(), (left - 6, top - 6, right + 6, bottom + 6)), out / "watch-roster.webp", quality=90)
        expect("roster", {"letters": page.evaluate("[...document.querySelectorAll('.hand-card .letter')].map(l => l.textContent)"),
                          "five cards": roster.count() == 5})
        for who in ("leo", "hana"):
            v.card(CARD[who])
            cards, shown = [], []
            for tick in (0, 1, 2, 4):
                v.seek(tick)
                shown.append([page.locator(".face-note").get_attribute("data-expression"),
                              page.locator(".cameo canvas").get_attribute("data-expression")])
                cards.append(v.shot())
            expect(f"card {who}", {"expressions at ticks 0, 1, 2 and 4": shown,
                                   "the portrait wears the recorded-need expression":
                                       shown == [[face, CELLS[face]] for face in FACES[who]]})
            watch.save(watch.sheet(cards, 2, 0.5), out / f"watch-card-{who}.webp", quality=84)
            v.back()
        if v.problems:
            failures.append({"where": "console", "problems": v.problems})
        browser.close()
    server.shutdown()
    server.server_close()
    report["failures"] = failures
    (out / "checks.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", "utf8")
    print(json.dumps(failures, indent=1, ensure_ascii=False)[:6000])
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
