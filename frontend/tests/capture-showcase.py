"""ACC-01 browser checks on a recorded showcase replay: CV-T09 and CV-T15.

Requires Playwright, Pillow and a Chrome executable, like capture-watch.py, whose viewer
helpers it reuses. It serves the built `dist` on a free local port (production build) unless
--url names a running viewer.

    python tests/capture-showcase.py --chrome <chrome.exe> --replay <display/0.2 replay.json>
        [--inspection <export directory>] [--low-power] [--headed] [--only budget,play,...]
        [--out <folder>]

Sections:
  default      the app opens in Watch; Watch -> Debug -> Watch keeps the replay and the tick
  example      the Example button fetches public/examples/showcase-day1.json only when pressed, and
               the showcase's inspection archive loads against it (with --inspection)
  budget       CV-T09: 1600 x 1000, DPR 1, Island, 16 ticks/s, sampled over 6 s
  play         CV-T15: play tick 0 to the last tick at 16 ticks/s, then seek through every tick
  captures     CV-T15: both sizes, zh and en, day and night; Island, Mid with follow, a card per
               resident, the dialogue stack and the full record
  checks       the overlap, clipping, contrast and scroll checks (capture-watch.py) at every tick,
               at Island and at Mid following each resident in turn, both sizes, zh (en every 8th)
  privacy      CV-T06 on the showcase: loading its inspection archive in Debug leaves every
               sampled Watch page as it was, and Watch shows no inspection identifier
  debug        the inspection archive in Debug, one decision record opened
  determinism  two loads and a seek away and back give the same scene and overlay state

CV-T09 passes with at most 400,000 triangles and at least 60 frames per second. Use --headed
for the verdict: a visible window paces frames to the display's refresh. The report names the
adapter, the replay's SHA-256 and the display refresh it measured.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("capture_watch", HERE / "capture-watch.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

BUDGET_TRIANGLES = 400_000
BUDGET_FPS = 60
SAMPLE_MS = 6000
# Inspection identifiers that must never reach Watch: turn, call and decision ids, prompts.
PRIVATE = re.compile(r"\b[a-z]+:t\d{6}\b|:decision\b|:recall\b|:morning\b|prompt|reasoning|p:[a-z]+:\d")


def day_and_night(replay):
    """A day tick with the most recent speech and a night tick with the most sleepers."""
    clock, frames = replay["clock"], replay["frames"]
    per_day = 24 * 60 // clock["tick_minutes"]

    def hour(tick):
        return (clock["start_hour"] + tick * clock["tick_minutes"] / 60) % 24

    def is_day(tick):
        return clock["day_start_hour"] <= hour(tick) < clock["day_end_hour"]

    spoken = {}
    for event in replay["events"]:
        if event["type"] == "utterance_spoken":
            spoken[event["tick"]] = spoken.get(event["tick"], 0) + 1
    day_ticks = [f["tick"] for f in frames if is_day(f["tick"])]
    night_ticks = [f["tick"] for f in frames if not is_day(f["tick"])]
    recent = {t: sum(spoken.get(t - k, 0) for k in range(6)) for t in day_ticks}
    day = max(day_ticks, key=lambda t: (recent[t], -abs(hour(t) - 12)))
    sleepers = {f["tick"]: sum(1 for r in f["residents"] if (r["active_action"] or {}).get("action_type") == "sleep")
                for f in frames}
    night = max(night_ticks, key=lambda t: (sleepers[t], -abs(t % per_day - per_day * 0.75)), default=None)
    return {"day": day, "night": night, "speech in the six ticks to the day tick": recent[day],
            "sleepers at the night tick": sleepers.get(night)}


def viewer(browser, url, size):
    """A capture-watch viewer page; the showcase replay is opened by its absolute path."""
    return cw.Viewer(browser, url, size, HERE)


def section_default(browser, args, report, failures):
    v = viewer(browser, args.url, (1600, 1000))
    page = v.page
    page.goto(args.url)
    page.wait_for_selector("main.app[data-mode]")
    opened = page.evaluate("[document.querySelector('main.app').dataset.mode, document.querySelector('main.app').lang]")
    page.get_by_label("回放文件", exact=True).set_input_files(args.replay)
    page.wait_for_function("document.querySelector('.clay-stage canvas')?.watchScene !== undefined", timeout=60000)
    tick = args.last * 2 // 3
    v.seek(tick)
    page.get_by_role("button", name="调试", exact=True).click()
    page.locator(".roster-item").first.wait_for()
    debug_tick = page.get_by_role("spinbutton", name="Seek to tick").input_value()
    residents = page.locator(".roster-item").count()
    page.get_by_role("button", name="Watch", exact=True).click()
    page.wait_for_selector(f'.clay-stage canvas[data-tick="{tick}"]', timeout=30000)
    facts = {"opens in": opened, "tick before the switch": tick, "tick in Debug": int(debug_tick),
             "residents in Debug": residents, "tick back in Watch": int(page.locator(".clay-stage canvas").get_attribute("data-tick"))}
    report["default"] = facts
    if opened != ["Watch", "zh-CN"] or facts["tick in Debug"] != tick or facts["tick back in Watch"] != tick or residents != args.residents:
        failures.append({"where": "default", **facts})
    failures.extend({"where": "default console", "problem": p} for p in v.problems)
    page.close()


SAMPLE = """async ([sampleMs]) => {
  const el = document.querySelector('.clay-stage canvas');
  const click = label => document.querySelector(`[aria-label="${label}"]`).click();
  const frame = () => new Promise(r => requestAnimationFrame(r));
  // The display refresh: rAF intervals while paused, over one second.
  const gaps = []; let last = await frame();
  while (gaps.length < 120) { const now = await frame(); gaps.push(now - last); last = now; }
  gaps.sort((a, b) => a - b);
  const refresh = 1000 / gaps[gaps.length >> 1];
  click('First tick');
  await frame(); await frame();
  const startFrames = el.renderStats.frames, ticks = [];
  let triangles = 0, calls = 0, rafs = 0;
  click('Play');
  const start = performance.now();
  while (performance.now() - start < sampleMs) {
    await frame();
    rafs++;
    triangles = Math.max(triangles, el.renderStats.triangles); calls = Math.max(calls, el.renderStats.calls);
    const t = Number(el.dataset.tick); if (ticks[ticks.length - 1] !== t) ticks.push(t);
  }
  const ms = performance.now() - start, frames = el.renderStats.frames - startFrames;
  click('Pause');
  const skipped = ticks.slice(1).filter((t, i) => t !== ticks[i] + 1);
  return {displayRefreshHz: Math.round(refresh * 10) / 10, sampledMs: Math.round(ms), renderedFrames: frames,
          fps: Math.round(frames * 10000 / ms) / 10, animationFrames: rafs, maxTriangles: triangles, maxDrawCalls: calls,
          firstTick: ticks[0], lastTick: ticks[ticks.length - 1], ticksShown: ticks.length,
          everyTickInOrder: skipped.length === 0, outOfOrder: skipped.slice(0, 5)};
}"""


def section_budget(browser, args, report, failures):
    v = viewer(browser, args.url, (1600, 1000))
    v.open(args.replay, "en")
    v.stop(0)
    v.page.get_by_title("16 ticks per second").click()
    v.page.bring_to_front()
    runs = [v.page.evaluate(SAMPLE, [SAMPLE_MS]) for _ in range(args.repeat)]
    # A covered or background window gets about one animation frame a second: not a measurement.
    throttled = [i for i, r in enumerate(runs) if r["displayRefreshHz"] < 30]
    result = {"adapter": v.gpu(), "headed": args.headed, "replay sha256": args.sha256, "size": "1600 x 1000, DPR 1",
              "stop": "Island", "speed": "16 ticks per second", "runs": runs,
              "maxTriangles": max(r["maxTriangles"] for r in runs), "maxDrawCalls": max(r["maxDrawCalls"] for r in runs),
              "lowestFps": min(r["fps"] for r in runs), "throttled samples": throttled}
    result["pass"] = (not throttled and result["maxTriangles"] <= BUDGET_TRIANGLES and result["lowestFps"] >= BUDGET_FPS
                      and all(r["everyTickInOrder"] for r in runs))
    report.setdefault("budget", []).append(result)
    if not result["pass"]:
        failures.append({"where": "budget", **result})
    failures.extend({"where": "budget console", "problem": p} for p in v.problems)
    v.page.close()


def section_play(browser, args, report, failures):
    v = viewer(browser, args.url, (1600, 1000))
    page = v.page
    v.open(args.replay, "en")
    page.get_by_title("16 ticks per second").click()
    played = page.evaluate("""async () => {
      const el = document.querySelector('.clay-stage canvas'), last = Number(document.querySelector('.seek').max);
      const click = label => document.querySelector(`[aria-label="${label}"]`).click();
      click('First tick');
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const ticks = [Number(el.dataset.tick)], start = performance.now();
      click('Play');
      await new Promise(done => { const read = () => {
        const t = Number(el.dataset.tick); if (ticks[ticks.length - 1] !== t) ticks.push(t);
        if (t === last) done(); else requestAnimationFrame(read); }; read(); });
      const skipped = ticks.slice(1).filter((t, i) => t !== ticks[i] + 1);
      return {first: ticks[0], last, ticksShown: ticks.length, seconds: Math.round(performance.now() - start) / 1000,
              everyTickInOrder: skipped.length === 0 && ticks.length === last + 1, outOfOrder: skipped.slice(0, 5)};
    }""")
    sought = []
    for tick in [*range(args.last, -1, -7), *range(0, args.last + 1)]:
        v.page.get_by_role("spinbutton", name=cw.LABELS["en"]["tick"]).fill(str(tick))
        page.wait_for_selector(f'.clay-stage canvas[data-tick="{tick}"]', timeout=30000)
        sought.append(tick)
    report["play"] = {"replay sha256": args.sha256, "playback at 16 ticks per second": played,
                      "seeks (backwards by 7, then every tick forwards)": len(sought)}
    if not played["everyTickInOrder"]:
        failures.append({"where": "play", **played})
    failures.extend({"where": "play console", "problem": p} for p in v.problems)
    page.close()


def section_captures(browser, args, report, failures):
    out = Path(args.out)
    picks = report["ticks"]
    for size in cw.SIZES:
        v = viewer(browser, args.url, size)
        w = size[0]
        v.open(args.replay)
        for lang in ("zh", "en"):
            v.language(lang)
            for when in ("day", "night"):
                tick = picks[when]
                if tick is None:
                    continue
                v.seek(tick)
                v.stop(0)
                pictures = [v.shot()]  # Island, with the dialogue stack
                v.stop(1)
                v.follow(0)
                pictures.append(v.shot())  # Mid following the first resident
                for index in range(args.residents):
                    v.card(index)
                    pictures.append(v.shot())
                    v.back()
                v.page.keyboard.press("Escape")
                v.stop(0)
                v.page.locator(".read-pair").click()
                v.settle()
                pictures.append(v.shot())  # the full record
                v.back()
                cw.save(cw.sheet(pictures, 3, 0.5), out / f"cv-t15-{w}-{lang}-{when}.webp", quality=82)
                if w == 1600:
                    for index, name in ((0, "island"), (1, "mid")):
                        cw.save(pictures[index], out / f"cv-t15-{w}-{lang}-{when}-{name}.webp", quality=84)
        failures.extend({"where": f"captures {w} console", "problem": p} for p in v.problems)
        v.page.close()


def section_checks(browser, args, report, failures):
    counts = {}
    for size in cw.SIZES:
        v = viewer(browser, args.url, size)
        w = size[0]
        v.open(args.replay)
        for lang in ("zh", "en"):
            v.language(lang)
            ticks = range(0, args.last + 1) if lang == "zh" else range(0, args.last + 1, 8)
            for level, name in ((0, "island"), (1, "mid")):
                v.stop(level)
                for tick in ticks:
                    v.seek(tick)
                    if level:
                        v.follow(tick % args.residents)
                    cw.clean(v.checks(), f"checks {w} {lang} {name} tick {tick}", failures)
                    counts[f"{w} {lang} {name}"] = counts.get(f"{w} {lang} {name}", 0) + 1
                if level:
                    v.page.keyboard.press("Escape")
        failures.extend({"where": f"checks {w} console", "problem": p} for p in v.problems)
        v.page.close()
    report["checks"] = {"pages checked": counts}


def inspection_files(directory):
    return sorted(str(p) for p in Path(directory).rglob("*.json"))


def section_privacy(browser, args, report, failures):
    v = viewer(browser, args.url, (1600, 1000))
    page = v.page
    page.goto(args.url)
    cw.open_debug(page)
    page.get_by_label("Replay file", exact=True).set_input_files(args.replay)
    page.locator(".roster-item").first.wait_for()
    markup = "document.querySelector('.app').innerHTML.replaceAll(' style=\"\"', '')"
    sample = sorted({*range(0, args.last + 1, 12), *report["ticks"].values(), args.last} - {None})

    def watch_pages():
        page.get_by_role("button", name="Watch", exact=True).click()
        page.wait_for_function("document.querySelector('.clay-stage canvas')?.watchScene !== undefined", timeout=60000)
        v.lang = "zh"
        v.settle()
        pages = {}
        for lang in ("zh", "en"):
            v.language(lang)
            for tick in sample:
                v.seek(tick)
                pages[f"{lang} tick {tick}"] = page.evaluate(markup)
            for index in range(args.residents):
                v.card(index)
                pages[f"{lang} card {index}"] = page.evaluate(markup)
                v.back()
            page.keyboard.press("Escape")
            page.locator(".read-pair").click()
            v.settle()
            pages[lang + " record"] = page.evaluate(markup)
            v.back()
        v.language("zh")
        v.seek(0)
        page.get_by_role("button", name="调试", exact=True).click()
        page.locator(".roster-item").first.wait_for()
        return pages

    before = watch_pages()
    files = inspection_files(args.inspection)
    page.get_by_label("Inspection files").set_input_files(files)
    page.get_by_text("Inspection loaded", exact=True).wait_for(timeout=120000)
    after = watch_pages()
    changed = [name for name in before if before[name] != after[name]]
    leaked = sorted({m.group(0) for markup in after.values() for m in PRIVATE.finditer(re.sub(r"<[^>]+>", " ", markup))})
    report["privacy"] = {"inspection files loaded": len(files), "Watch pages compared": len(before),
                         "pages that changed": changed, "inspection identifiers in Watch text": leaked}
    if changed or leaked:
        failures.append({"where": "privacy", **report["privacy"]})
    failures.extend({"where": "privacy console", "problem": p} for p in v.problems)
    page.close()


def section_debug(browser, args, report, failures):
    out = Path(args.out)
    v = viewer(browser, args.url, (1600, 1000))
    page = v.page
    page.goto(args.url)
    cw.open_debug(page)
    page.get_by_label("Replay file", exact=True).set_input_files(args.replay)
    page.locator(".roster-item").first.wait_for()
    page.get_by_label("Inspection files").set_input_files(inspection_files(args.inspection))
    page.get_by_text("Inspection loaded", exact=True).wait_for(timeout=120000)
    page.locator(".detail-toggles").get_by_role("button", name="Decision debug").click()
    select = page.get_by_label("Inspection record")
    options = select.locator("optgroup[label='Decisions'] option")
    options.first.wait_for(state="attached")  # the inspection view loads lazily
    names = options.all_text_contents()
    record = args.decision if args.decision in names else names[len(names) // 2]
    select.select_option(options.nth(names.index(record)).get_attribute("value"))
    page.wait_for_timeout(800)
    cw.save(v.shot(), out / "acc01-debug-decision.webp", quality=84)
    text = page.evaluate("document.querySelector('.p3-debug').innerText")
    report["debug"] = {"decision records": len(names), "first three listed": names[:3], "opened": record,
                       "detail characters": len(text)}
    if len(text) < 200:
        failures.append({"where": "debug", **report["debug"]})
    failures.extend({"where": "debug console", "problem": p} for p in v.problems)
    page.close()


def section_determinism(browser, args, report, failures):
    state = """() => { const el = document.querySelector('.clay-stage canvas');
      const boxes = q => [...document.querySelectorAll(q)].map(n => { const r = n.getBoundingClientRect();
        return [n.textContent, Math.round(r.left * 10) / 10, Math.round(r.top * 10) / 10]; });
      return JSON.stringify([el.watchScene, boxes('.cue[data-placed="true"]'), boxes('.clay-quantity:not([hidden])'), el.dataset.level]); }"""
    v = viewer(browser, args.url, (1600, 1000))
    tick = report["ticks"]["day"]
    runs = []
    for _ in range(2):
        v.open(args.replay)
        v.seek(tick)
        v.stop(1)
        first = v.page.evaluate(state)
        v.seek(args.last)
        v.seek(tick)
        runs.append([first, v.page.evaluate(state)])
    same = all(run == runs[0] and run[0] == run[1] for run in runs)
    report["determinism"] = {"tick": tick, "same scene and overlay state after a reload and a seek away and back": same}
    if not same:
        failures.append({"where": "determinism", **report["determinism"]})
    failures.extend({"where": "determinism console", "problem": p} for p in v.problems)
    v.page.close()


def section_example(browser, args, report, failures):
    """Gate 3 decision 4: the Example button fetches the showcase replay on demand."""
    v = viewer(browser, args.url, (1600, 1000))
    page = v.page
    requests = []
    page.on("request", lambda r: requests.append(r.url))
    page.goto(args.url)
    page.wait_for_selector('main.app[data-mode="Watch"]')
    before = [u for u in requests if "showcase-day1" in u]
    page.get_by_role("button", name="示例", exact=True).click()
    page.wait_for_function("document.querySelector('.clay-stage canvas')?.watchScene !== undefined", timeout=60000)
    fetched = [u for u in requests if "showcase-day1" in u]
    last = int(page.get_by_role("spinbutton", name="跳转到时刻").get_attribute("max"))
    v.seek(last)
    facts = {"requested before the click": before, "requested by the click": fetched, "last tick": last}
    if args.inspection:
        page.get_by_role("button", name="调试", exact=True).click()
        page.get_by_label("Inspection files").set_input_files(inspection_files(args.inspection))
        page.get_by_text("Inspection loaded", exact=True).wait_for(timeout=120000)
        facts["the showcase inspection archive loads against the example"] = True
    report["example"] = facts
    if before or len(fetched) != 1 or last != args.last:
        failures.append({"where": "example", **facts})
    failures.extend({"where": "example console", "problem": p} for p in v.problems)
    page.close()


SECTIONS = {"default": section_default, "example": section_example, "budget": section_budget, "play": section_play, "captures": section_captures,
            "checks": section_checks, "privacy": section_privacy, "debug": section_debug, "determinism": section_determinism}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--replay", required=True, help="The display/0.2 showcase replay.json")
    parser.add_argument("--inspection", help="The inspection export directory (index.json and shards)")
    parser.add_argument("--url", help="A running viewer; by default the local dist is served on a free port")
    parser.add_argument("--low-power", action="store_true", help="Use the integrated adapter (--force_low_power_gpu)")
    parser.add_argument("--high-performance", action="store_true",
                        help="Use the discrete adapter (--force_high_performance_gpu); without a flag Chrome may pick either")
    parser.add_argument("--headed", action="store_true", help="A visible window, paced to the display refresh")
    parser.add_argument("--repeat", type=int, default=3, help="CV-T09 samples")
    parser.add_argument("--decision", help="The decision record the debug section opens (default: the middle one)")
    parser.add_argument("--only", default=",".join(SECTIONS))
    parser.add_argument("--out", default=str(HERE.parents[1] / "docs/tasks/post-p3.5/evidence/ACC-01"))
    parser.add_argument("--report", default="showcase.json")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    raw = Path(args.replay).read_bytes()
    replay = json.loads(raw)
    args.sha256 = hashlib.sha256(raw).hexdigest()
    args.last = replay["frames"][-1]["tick"]
    args.residents = len(replay["residents"])
    sections = args.only.split(",")
    if {"privacy", "debug"} & set(sections) and not args.inspection:
        parser.error("the privacy and debug sections need --inspection")
    server = None
    if args.url is None:
        server, args.url = cw.serve(HERE.parent / "dist")
    report = {"served": args.url if server is None else "production build", "replay": args.replay, "replay sha256": args.sha256,
              "frames": len(replay["frames"]), "last tick": args.last, "lowPower": args.low_power, "headed": args.headed,
              "ticks": day_and_night(replay)}
    failures = []
    with sync_playwright() as playwright:
        # A visible window that Chrome must not throttle when another window covers it; vsync still
        # paces its frames to the display.
        flags = ["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"] if args.headed else []
        browser = playwright.chromium.launch(executable_path=args.chrome, headless=not args.headed,
                                             args=flags + (["--force_low_power_gpu"] if args.low_power else [])
                                             + (["--force_high_performance_gpu"] if args.high_performance else []))
        for name in sections:
            try:
                SECTIONS[name](browser, args, report, failures)
            except Exception as error:  # report the section and go on with the next one
                failures.append({"where": name, "error": f"{type(error).__name__}: {error}"})
        browser.close()
    if server:
        server.shutdown()
        server.server_close()
    report["failures"] = failures
    (out / args.report).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", "utf8")
    print(json.dumps({k: report[k] for k in report if k not in ("checks",)}, indent=1, ensure_ascii=False)[:8000])
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
