"""FE-04 browser checks and captures for the Watch view.

Requires Playwright, Pillow, Node and a Chrome executable. It drives the running viewer
(a dev server, or the built `dist` with --production), asserts the browser-side acceptance
items and writes small webp captures plus a JSON report to the evidence folder.

    python tests/capture-watch.py --chrome <chrome.exe> [--production] [--low-power]
        [--only layout,busy,...] [--base-dist <dist of the base commit>]

`--low-power` adds Chrome's --force_low_power_gpu (the integrated adapter on a two-adapter
machine). The report names the adapter WebGL used.
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
from threading import Thread

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures/display-v2"
SIZES = [(1600, 1000), (1280, 800)]
LABELS = {
    "zh": {"file": "回放文件", "tick": "跳转到时刻", "play": "播放", "pause": "暂停", "back": "返回岛屿"},
    "en": {"file": "Replay file", "tick": "Seek to tick", "play": "Play", "pause": "Pause", "back": "Back to the island"},
}
PAGE_CHECKS = (HERE / "lib/watch-page-checks.js").read_text("utf8")


def open_debug(page):
    """The app opens in Watch, in zh (ACC-01). Switch to Debug; a build that opens in Debug stays there."""
    page.wait_for_selector("main.app[data-mode]")
    if page.locator('main.app[data-mode="Watch"]').count():
        page.get_by_role("button", name="调试", exact=True).click()
    page.wait_for_selector('main.app[data-mode="Debug"]')


class Viewer:
    def __init__(self, browser, url, size, scenes):
        self.page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=1)
        self.url, self.size, self.scenes, self.lang = url, size, scenes, "zh"
        self.problems = []
        self.page.on("pageerror", lambda e: self.problems.append(str(e)))
        self.page.on("console", lambda m: self.problems.append(m.text) if m.type == "error" else None)

    def open(self, replay, lang="zh"):
        """Load the page fresh in Watch with one replay (a fixture name, or a generated scene)."""
        page = self.page
        page.goto(self.url)
        page.wait_for_selector('main.app[data-mode="Watch"]')  # the app opens in Watch (ACC-01)
        self.lang = "zh"
        path = FIXTURES / replay if (FIXTURES / replay).exists() else self.scenes / (replay + ".json")
        page.get_by_label(LABELS["zh"]["file"], exact=True).set_input_files(str(path))
        page.wait_for_selector(".clay-stage canvas[data-tick]", timeout=60000)
        page.wait_for_function("document.querySelector('.clay-stage canvas').watchScene !== undefined", timeout=60000)
        self.language(lang)
        self.settle()

    def language(self, lang):
        if lang != self.lang:
            self.page.get_by_role("button", name="EN" if lang == "en" else "中文", exact=True).click()
            self.lang = lang

    def settle(self):
        self.page.evaluate("document.fonts.ready")
        self.page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r))))")
        self.page.wait_for_timeout(120)

    def seek(self, tick):
        self.page.get_by_role("spinbutton", name=LABELS[self.lang]["tick"]).fill(str(tick))
        self.page.wait_for_selector(f'.clay-stage canvas[data-tick="{tick}"]')
        self.settle()

    def stop(self, index):
        """Camera stop: 0 Island, 1 Mid, 2 Close."""
        self.page.locator(".zoom button").nth(index).click()
        self.settle()

    def follow(self, index):
        self.page.locator(".hand-card").nth(index).locator(".mini-follow").click()
        self.settle()

    def card(self, index):
        self.page.locator(".hand-card").nth(index).locator(".mini").click()
        self.settle()
        self.page.wait_for_timeout(150)

    def back(self):
        self.page.get_by_role("button", name=LABELS[self.lang]["back"], exact=True).click()
        self.settle()

    def press(self, key):
        self.page.get_by_role("button", name=LABELS[self.lang][key], exact=True).click()

    def scene(self):
        return self.page.evaluate("document.querySelector('.clay-stage canvas').watchScene")

    def checks(self):
        return self.page.evaluate(PAGE_CHECKS)

    def shot(self):
        self.settle()
        return Image.open(BytesIO(self.page.screenshot())).convert("RGB")

    def gpu(self):
        return self.page.evaluate("""() => { const gl = document.querySelector('.clay-stage canvas').getContext('webgl2');
          const info = gl.getExtension('WEBGL_debug_renderer_info'); return info && gl.getParameter(info.UNMASKED_RENDERER_WEBGL); }""")


def save(picture, path, scale=1.0, quality=80):
    if scale != 1.0:
        picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.LANCZOS)
    picture.save(path, quality=quality, method=6)


def sheet(pictures, columns, scale):
    w, h = pictures[0].size
    rows = -(-len(pictures) // columns)
    out = Image.new("RGB", (columns * w, rows * h), "#132b30")
    for i, picture in enumerate(pictures):
        out.paste(picture, (i % columns * w, i // columns * h))
    return out.resize((round(out.width * scale), round(out.height * scale)), Image.LANCZOS)


def clean(result, where, failures):
    for key in ("missing", "overlaps", "covered", "outside", "clipped", "lowContrast", "small"):
        if result[key]:
            failures.append({"where": where, key: result[key]})
    if result["scrolls"]:
        failures.append({"where": where, "scrolls": True})


def layout(viewers, out, report, failures):
    """CV-T10 (zh and en, both sizes), with the CV-T05, CV-T08 and CV-T11 captures."""
    lowest = 99
    for v in viewers:
        w = v.size[0]
        for lang in ("zh", "en"):
            v.open("dialogue.json", lang)
            v.seek(5)
            v.stop(1)
            v.follow(0)
            states = []

            def state(name):
                nonlocal lowest
                result = v.checks()
                clean(result, f"layout {w} {lang} {name}", failures)
                lowest = min(lowest, result["lowestContrast"])
                states.append(v.shot())
                report.setdefault("layout", {})[f"{w}-{lang}-{name}"] = {
                    "texts": result["texts"], "lowestContrast": result["lowestContrast"], "pins": result["pins"]}

            state("map")
            v.page.locator(".older").click()
            state("older")
            v.seek(0)
            v.card(2)
            state("card-ryan")
            v.back()
            v.seek(5)
            v.page.locator(".read-pair").click()
            v.settle()
            state("record")
            v.page.locator(".thread").last.click()
            state("record-broadcast")
            save(sheet(states, 3, 0.5), out / f"cv-t10-{w}-{lang}.webp")
            if lang == "zh":
                for index, name in ((0, "map"), (2, "card"), (3, "record")):
                    save(states[index], out / f"watch-{w}-zh-{name}.webp", quality=82)
                if w == 1600:
                    grey = [states[i].convert("L").convert("RGB") for i in (3, 4, 2, 0)]
                    save(sheet(grey, 2, 0.5), out / "cv-t11-greyscale.webp")
        v.open("needs")
        v.card(2)
        pictures = []
        for tick in (2, 3, 10, 11):
            v.seek(tick)
            clean(v.checks(), f"needs {w} tick {tick}", failures)
            pictures.append(v.shot())
            report.setdefault("needs", {})[f"{w}-tick-{tick}"] = v.page.evaluate(
                """[...document.querySelectorAll('.need')].map(n => [n.dataset.need, n.querySelector('strong').textContent, n.dataset.low])
                   .concat([[document.querySelector('.face-note').dataset.expression, document.querySelector('.cameo canvas').dataset.expression]])""")
        save(sheet(pictures, 2, 0.5), out / f"cv-t08-{w}.webp")
    report["lowestContrast"] = lowest


def busy(viewers, out, report, failures):
    """CV-T07: every tick of the busy window, at Island and at Close, at both sizes."""
    for v in viewers:
        w = v.size[0]
        v.open("busy")
        frames, most = [], 0
        for level, name in ((0, "island"), (2, "close")):
            v.stop(level)
            if level:
                v.follow(1)
            for tick in range(1, 13):
                v.seek(tick)
                result = v.checks()
                clean(result, f"busy {w} {name} tick {tick}", failures)
                if result["pins"] != 5:
                    failures.append({"where": f"busy {w} {name} tick {tick}", "pins": result["pins"]})
                most = max(most, v.page.locator(".cue[data-placed='true']:not([data-compact]) .bubble").count())
                if tick in (6, 9):
                    frames.append(v.shot())
        save(sheet(frames, 2, 0.5), out / f"cv-t07-{w}.webp")
        report.setdefault("busy", {})[str(w)] = {"ticks": 12, "levels": ["Island", "Close"], "pinsPerTick": 5,
                                                  "mostBubblesAtOnce": most}


def placement(viewers, out, report, failures):
    """CV-T04, CV-T04a, CV-T04b and D7 in the rendered scene."""
    v = viewers[0]
    v.open("placement")
    states, wide, close = {}, [], []
    for tick in range(8):
        v.seek(tick)
        clean(v.checks(), f"placement island tick {tick}", failures)
        states[tick] = v.scene()
        wide.append(v.shot())

    def figure(tick, who):
        return next(f for f in states[tick]["figures"] if f["id"] == who)

    def centred(f):
        return abs(f["x"] % 1 - 0.5) < 1e-6 and abs(f["z"] % 1 - 0.5) < 1e-6

    faded = [states[t]["fadedScatter"] for t in range(8)]
    facts = {
        "rest at tile centres (tick 0)": all(centred(figure(0, i)) for i in ("ella", "mia", "ryan", "noor")),
        "landmark stand points, off the tile centre (tick 1)": all(not centred(figure(1, i)) for i in ("ella", "ryan", "noor")),
        "sleeper lies and the resident sharing the cave tile stands apart (tick 2)":
            figure(2, "ryan")["lying"] and not figure(2, "ella")["lying"]
            and [figure(2, "ryan")["x"], figure(2, "ryan")["z"]] != [figure(2, "ella")["x"], figure(2, "ella")["z"]],
        "faded scatter per tick (the walk through the woods is ticks 2 to 4)": faded,
        "hand apples at fruit 0, 2 and 3": [figure(t, "ella")["apples"] for t in (0, 3, 4)],
        "canteen with 2 servings, with 0, after the handover, on its new holder":
            [figure(2, "ryan")["canteen"], figure(3, "ryan")["canteen"], figure(5, "ryan")["canteen"], figure(5, "noor")["canteen"]],
        "corpse lies greyed (tick 6)": figure(6, "noor")["lying"] and figure(6, "noor")["greyed"],
        "two standing residents and the remains share the spring tile (tick 7): distance between the two":
            round(((figure(7, "ella")["x"] - figure(7, "mia")["x"]) ** 2 + (figure(7, "ella")["z"] - figure(7, "mia")["z"]) ** 2) ** 0.5, 3),
        "the unknown resident uses the neutral figure (D7)": figure(0, "noor")["asset"] == "neutral",
        "contact shadow scale: upright, lying": [figure(2, "ella")["contact"], figure(2, "ryan")["contact"]],
    }
    tags = v.page.evaluate("[...document.querySelectorAll('.cue-tag')].map(t => t.textContent)")
    badges = v.page.evaluate("[...document.querySelectorAll('.clay-quantity')].filter(b => !b.hidden).map(b => b.textContent)")
    facts["tags at tick 7 (the dead resident carries the mark)"] = tags
    facts["badges at tick 7 (tree stock, dropped fruit pile and canteen)"] = badges
    ok = (all(value for value in facts.values() if isinstance(value, bool))
          and min(faded[2:5]) > 0 and faded[0] == faded[7] == 0
          and facts["two standing residents and the remains share the spring tile (tick 7): distance between the two"] > 0.15
          and facts["hand apples at fruit 0, 2 and 3"] == [0, 2, 2]
          and facts["canteen with 2 servings, with 0, after the handover, on its new holder"] == [True, True, False, True]
          and any("×" in t for t in tags) and len(badges) == 3)
    if not ok:
        failures.append({"where": "placement", "facts": facts})
    save(sheet(wide, 4, 0.4), out / "cv-t04-island-ticks-0-7.webp")
    for tick, who in ((2, 0), (4, 0), (3, 1), (5, 3), (6, 2), (7, 0)):
        v.seek(tick)
        v.stop(2)
        v.follow(who)
        clean(v.checks(), f"placement close tick {tick}", failures)
        close.append(v.shot())
    save(sheet(close, 3, 0.5), out / "cv-t04-close.webp")
    v.seek(1)
    v.card(2)
    save(v.shot(), out / "cv-t18-neutral-card.webp", 0.6)
    report["placement"] = facts


def recognition(viewers, out, report, failures):
    """CV-T16: landmarks at Island, residents at Mid, faces in the card; day and night."""
    for v in viewers:
        w = v.size[0]
        for scene, name in (("dialogue.json", "day"), ("night", "night")):
            v.open(scene)
            v.seek(3)
            pictures = [v.shot()]
            v.stop(1)
            v.follow(0)
            clean(v.checks(), f"recognition {w} {name} mid", failures)
            pictures.append(v.shot())
            v.card(0)
            pictures.append(v.shot())
            save(sheet(pictures, 3, 0.5), out / f"cv-t16-{w}-{name}.webp", quality=84)
        report.setdefault("recognition", {})[str(w)] = v.gpu()


def interaction(viewers, out, report, failures):
    """CV-T17 and CV-T18: selection, follow, seeking back, reduced motion."""
    v = viewers[0]
    page, facts = v.page, {}
    v.open("placement")
    v.stop(1)
    before = v.scene()["camera"]
    v.press("play")
    v.card(1)
    playing = page.get_by_role("button", name=LABELS["zh"]["pause"], exact=True).count() == 1
    v.back()
    page.locator(".cue-tag").first.click()
    v.settle()
    playing = playing and page.get_by_role("button", name=LABELS["zh"]["pause"], exact=True).count() == 1
    v.back()
    v.press("pause")
    facts["selection keeps the camera"] = v.scene()["camera"] == before
    facts["selection keeps playback running"] = playing
    box = page.locator(".clay-stage canvas").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    v.seek(0)
    ends = []
    for how in ("pan", "zoom", "reselect"):
        v.follow(0)
        on = v.scene()["camera"]["followId"]
        if how == "pan":
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.mouse.move(cx + 60, cy + 30, steps=4)
            page.mouse.up()
        elif how == "zoom":
            page.mouse.move(cx, cy)
            page.mouse.wheel(0, -200)
        else:
            v.card(1)
            v.back()
        v.settle()
        ends.append([how, on, v.scene()["camera"]["followId"]])
    facts["follow ends on pan, zoom and reselection"] = ends
    v.open("dialogue.json")
    counts = {}
    for tick in (5, 1):
        v.seek(tick)
        counts[tick] = {"records": int(page.locator(".pile-count").inner_text()), "marks": page.locator(".mark").count(),
                        "hearing rows": page.locator(".heard-by").count()}
    v.card(2)
    words = {}
    for tick in (0, 1):
        v.seek(tick)
        words[tick] = page.locator(".self-report dd").all_inner_texts()
    v.back()
    holders = {}
    for tick in (2, 3):
        v.seek(tick)
        holders[tick] = page.evaluate("[...document.querySelectorAll('.cue-item')].map(i => i.closest('.cue').dataset.cue + ':' + i.dataset.item)")
    v.seek(1)
    page.get_by_role("button", name="调试").click()
    debug_marks = page.locator(".mark").count()
    facts["seeking back in Watch"] = {"tick 5": counts[5], "tick 1": counts[1], "own words at ticks 0 and 1": words,
                                      "holders before and after the handover (ticks 2, 3)": holders}
    facts["Debug bar marks at tick 1 (whole run)"] = debug_marks
    page.emulate_media(reduced_motion="reduce")
    v.open("placement")
    v.stop(2)
    v.follow(1)
    lens = page.locator(".clay-stage canvas").get_attribute("data-lens")

    def bob():
        v.seek(0)
        v.press("play")
        lift = page.evaluate("""() => new Promise(done => { const el = document.querySelector('.clay-stage canvas'), seen = [];
          const read = () => { seen.push(el.watchScene.figures.find(f => f.id === 'mia').lift);
            if (Number(el.dataset.tick) >= 3) done(Math.max(...seen)); else requestAnimationFrame(read); }; read(); })""")
        v.press("pause")
        return lift

    still = bob()
    page.emulate_media(reduced_motion="no-preference")
    v.settle()
    moving, lens_on = bob(), page.locator(".clay-stage canvas").get_attribute("data-lens")
    facts["reduced motion: lens strength, largest walking bob"] = [lens, still]
    facts["full motion: lens strength, largest walking bob"] = [lens_on, moving]
    ok = (facts["selection keeps the camera"] and playing and all(on is not None and off is None for _, on, off in ends)
          and counts[1]["records"] < counts[5]["records"] and counts[1]["marks"] < counts[5]["marks"] and debug_marks == counts[5]["marks"]
          and words[0] != words[1] and holders[2] != holders[3]
          and float(lens) == 0 and still == 0 and float(lens_on) > 0 and moving > 0)
    if not ok:
        failures.append({"where": "interaction", "facts": facts})
    report["interaction"] = facts


def determinism(viewers, out, report, failures):
    """CV-T13: the same tick and camera give the same scene and overlay state."""
    v = viewers[0]
    state = """() => { const el = document.querySelector('.clay-stage canvas');
      const boxes = q => [...document.querySelectorAll(q)].map(n => { const r = n.getBoundingClientRect();
        return [n.textContent, Math.round(r.left * 10) / 10, Math.round(r.top * 10) / 10]; });
      return JSON.stringify([el.watchScene, boxes('.cue[data-placed="true"]'), boxes('.clay-quantity:not([hidden])'), el.dataset.level, el.dataset.lens]); }"""
    # The scene alone: the interface over the map is left out of this picture.
    bare = ".watch-map > :not(.clay-stage), .watch-map > :not(.clay-stage) *, .clay-overlay, .mast { visibility: hidden !important; }"
    runs, scenes, pages = [], [], []
    for _ in range(3):
        v.open("placement")
        v.seek(4)
        v.stop(1)
        first = v.page.evaluate(state)
        v.seek(7)
        v.seek(4)
        runs.append([first, v.page.evaluate(state)])
        pages.append(v.shot())
        style = v.page.add_style_tag(content=bare)
        scenes.append(v.shot())
        style.evaluate("node => node.remove()")

    def differing(pictures):
        """The largest difference between the first load's picture and another load's."""
        worst = {"pixels": 0, "largest channel difference": 0, "first places": []}
        for other in pictures[1:]:
            change = ImageChops.difference(pictures[0], other).convert("L")
            levels = change.histogram()
            if sum(levels[1:]) > worst["pixels"]:
                data = change.load()
                x0, y0, x1, y1 = change.getbbox()
                places = [[x, y] for y in range(y0, y1) for x in range(x0, x1) if data[x, y]]
                worst = {"pixels": sum(levels[1:]), "largest channel difference": max(k for k, n in enumerate(levels) if n),
                         "first places": places[:6]}
        return worst

    same = all(run == runs[0] and run[0] == run[1] for run in runs)
    scene, page = differing(scenes), differing(pages)
    report["determinism"] = {"same state after seeking away and back, and after two reloads": same,
                             "scene pixels that differ between the three loads": scene,
                             "page pixels that differ between the three loads": page,
                             "adapter": v.gpu()}
    # The state decides CV-T13. In the scene a pixel may round one level apart between loads
    # on some adapters (FE-01 found the same); more than that is a failure. The page picture
    # is reported only: the browser may smooth the corners of an element over a redrawn
    # portrait canvas differently from load to load.
    if not same or scene["largest channel difference"] > 2:
        failures.append({"where": "determinism", **report["determinism"]})


def performance(viewers, out, report, failures):
    """CV-T09 dry run (no pass or fail): 1600 x 1000, DPR 1, 16 ticks per second."""
    v = viewers[0]
    result = {"adapter": None, "runs": {}}
    for replay in ("replay.json", "dialogue.json", "busy"):
        v.open(replay, "en")
        result["adapter"] = v.gpu()
        v.page.get_by_title("16 ticks per second").click()
        for level, name in ((0, "Island"), (1, "Mid"), (2, "Close")):
            v.stop(level)
            if level:
                v.follow(0)
            result["runs"][f"{replay} {name}"] = v.page.evaluate("""async () => {
              const el = document.querySelector('.clay-stage canvas'), last = Number(document.querySelector('.seek').max);
              const click = label => document.querySelector(`[aria-label="${label}"]`).click();
              let frames = 0, ms = 0, triangles = 0, calls = 0;
              for (let pass = 0; pass < 8; pass++) {
                click('First tick');
                await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                const start = performance.now(), from = el.renderStats.frames;
                click('Play');
                await new Promise(done => { const read = () => {
                  triangles = Math.max(triangles, el.renderStats.triangles); calls = Math.max(calls, el.renderStats.calls);
                  if (Number(el.dataset.tick) === last) done(); else requestAnimationFrame(read); }; read(); });
                ms += performance.now() - start; frames += el.renderStats.frames - from;
              }
              return {ticks: last, passes: 8, fps: Math.round(frames * 10000 / ms) / 10, maxTriangles: triangles, maxDrawCalls: calls};
            }""")
    report["performance"] = result


def debug_before_after(browser, urls, out, report, failures):
    """Debug looks as before outside the shared bar: compare its stage with the base build."""
    result = {}
    for size in SIZES:
        pages = []
        for url in urls:
            page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=1)
            page.goto(url)
            open_debug(page)
            page.get_by_label("Replay file", exact=True).set_input_files(str(FIXTURES / "dialogue.json"))
            page.locator(".roster-item").first.wait_for()
            page.get_by_role("spinbutton", name="Seek to tick").fill("3")
            page.locator(".roster-item").first.click()
            page.get_by_role("button", name="Events", exact=True).click()
            page.wait_for_timeout(400)
            boxes = page.evaluate("""['.topbar', '.stage', '.bottombar'].map(q => { const r = document.querySelector(q).getBoundingClientRect();
              return [r.left, r.top, r.width, r.height]; })""")
            pages.append((page, boxes))
        (old, old_boxes), (new, new_boxes) = pages
        x, y, w, h = [round(n) for n in new_boxes[1]]
        region = (x, y, x + w, y + h)
        # Debug's sea alternates two ambient frames every 900 ms, also when paused.
        for _ in range(12):
            a = Image.open(BytesIO(old.screenshot())).convert("RGB")
            b = Image.open(BytesIO(new.screenshot())).convert("RGB")
            difference = ImageChops.difference(a.crop(region), b.crop(region)).getbbox()
            if difference is None:
                break
            new.wait_for_timeout(170)
        result[str(size[0])] = {"top bar, stage and bottom bar boxes before": old_boxes, "after": new_boxes,
                                "stage pixel difference": difference}
        if difference is not None or old_boxes != new_boxes:
            failures.append({"where": f"debug {size[0]}", **result[str(size[0])]})
        pair = Image.new("RGB", (a.width, 2 * a.height))
        pair.paste(a, (0, 0))
        pair.paste(b, (0, a.height))
        save(pair, out / f"debug-before-after-{size[0]}.webp", 0.5)
        old.close()
        new.close()
    report["debug"] = result


def privacy(viewers, out, report, failures):
    """CV-T06 in the browser: an inspection archive loaded in Debug leaves the Watch page as it was."""
    v = viewers[0]
    page, archive = v.page, v.scenes / "debug-ia"
    page.goto(v.url)
    open_debug(page)
    page.get_by_label("Replay file", exact=True).set_input_files(str(archive / "replay.json"))
    page.locator(".roster-item").first.wait_for()
    last = int(page.get_by_role("spinbutton", name="Seek to tick").get_attribute("max"))

    # An element whose inline style was set and cleared keeps an empty attribute: not a difference.
    markup = "document.querySelector('.app').innerHTML.replaceAll(' style=\"\"', '')"

    def watch_pages():
        page.get_by_role("button", name="Watch", exact=True).click()
        page.wait_for_selector(".clay-stage canvas[data-tick]", timeout=60000)
        page.wait_for_function("document.querySelector('.clay-stage canvas').watchScene !== undefined", timeout=60000)
        v.settle()
        pages = {}
        for lang in ("zh", "en"):
            v.language(lang)
            for tick in range(last + 1):
                v.seek(tick)
                pages[f"{lang} tick {tick}"] = page.evaluate(markup)
            v.card(0)
            pages[lang + " card"] = page.evaluate(markup)
            v.back()
            page.locator(".read-pair").click()
            v.settle()
            pages[lang + " record"] = page.evaluate(markup)
            v.back()
            page.keyboard.press("Escape")  # clear the selection the card made
        v.language("zh")
        text = page.evaluate("document.body.innerText")
        v.seek(0)
        page.get_by_role("button", name="调试", exact=True).click()
        page.locator(".roster-item").first.wait_for()
        return pages, text

    before, _ = watch_pages()
    page.get_by_label("Inspection files").set_input_files(sorted(str(f) for f in (archive / "ia").iterdir()))
    page.get_by_text("Inspection loaded", exact=True).wait_for()
    page.locator(".detail-toggles").get_by_role("button", name="Decision debug").click()
    page.get_by_role("button", name="Failed speech", exact=True).click()
    page.get_by_text("Speech the system recorded as failed").first.wait_for()
    sentinel = "failed-speech-sentinel"
    shown_in_debug = sentinel in page.evaluate("document.body.innerText")
    # The ninth entry treatment (failed speech) lives in Debug's inspection view (FE-05).
    save(v.shot().convert("L").convert("RGB"), out / "cv-t11-failed-speech-greyscale.webp", 0.6)
    page.get_by_role("button", name="Close details").click()
    after, text = watch_pages()
    def first_difference(name):
        a, b = before[name], after[name]
        at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        return f"{name}: …{a[max(0, at - 80):at + 80]}… became …{b[max(0, at - 80):at + 80]}…"

    changed = [first_difference(name) for name in before if before[name] != after[name]]
    leaked = [name for name, markup in after.items() if sentinel in markup] + (["page text"] if sentinel in text else [])
    report["privacy"] = {"Watch pages compared before and after loading the archive": len(before),
                         "pages that changed": changed, "pages with the private sentinel": leaked,
                         "the sentinel is shown in Debug's failed speech view": shown_in_debug}
    if changed or leaked or not shown_in_debug:
        failures.append({"where": "privacy", **report["privacy"]})


SECTIONS = {"privacy": privacy, "layout": layout, "busy": busy, "placement": placement, "recognition": recognition,
            "interaction": interaction, "determinism": determinism, "performance": performance}


class QuietFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(directory):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietFiles, directory=str(directory)))
    Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:5202")
    parser.add_argument("--production", action="store_true", help="Serve the local dist on a free port")
    parser.add_argument("--low-power", action="store_true", help="Use the integrated adapter (--force_low_power_gpu)")
    parser.add_argument("--only", default=",".join(SECTIONS))
    parser.add_argument("--base-dist", help="A build of the base commit, for the Debug before and after check (section 'debug')")
    parser.add_argument("--out", default=str(HERE.parents[1] / "docs/tasks/post-p3.5/evidence/FE-04"))
    parser.add_argument("--report", default="checks.json")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    servers, dist_url = [], None
    if args.production or args.base_dist:
        server, dist_url = serve(HERE.parent / "dist")
        servers.append(server)
        if args.production:
            args.url = dist_url
    report, failures = {"served": "production build" if args.production else "dev server", "lowPower": args.low_power}, []
    with tempfile.TemporaryDirectory() as scenes, sync_playwright() as playwright:
        subprocess.run(["node", str(HERE / "lib/watch-scenes.mjs"), scenes], check=True, cwd=HERE.parent, stdout=subprocess.DEVNULL)
        subprocess.run(["node", str(HERE / "lib/debug-ia.mjs"), str(Path(scenes) / "debug-ia")], check=True, cwd=HERE.parent,
                       stdout=subprocess.DEVNULL)
        browser = playwright.chromium.launch(executable_path=args.chrome,
                                             args=["--force_low_power_gpu"] if args.low_power else [])
        viewers = [Viewer(browser, args.url, size, Path(scenes)) for size in SIZES]
        for name in args.only.split(","):
            if name == "debug":
                base, base_url = serve(args.base_dist)
                servers.append(base)
                debug_before_after(browser, [base_url, dist_url], out, report, failures)
            else:
                SECTIONS[name](viewers, out, report, failures)
        problems = [p for v in viewers for p in v.problems]
        if problems:
            failures.append({"where": "console", "problems": problems})
        browser.close()
    for server in servers:
        server.shutdown()
        server.server_close()
    report["failures"] = failures
    (out / args.report).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", "utf8")
    print(json.dumps(failures, indent=1, ensure_ascii=False)[:6000])
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
