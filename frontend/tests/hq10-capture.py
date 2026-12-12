"""Static Watch draw counts and paired native captures, with no timing."""
import argparse
import json
import os
from pathlib import Path
import runpy
from shutil import copyfile
import subprocess

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent
capture = runpy.run_path(str(HERE / "hq06-capture.py"))
STOPS = ("Island", "Mid", "Close")
HQ04 = "399222fde976347e48421660723378d0d4a6c4c2"


def prepare(root):
    for file in ("biomes.catalogue.json", "lands.catalogue.json", "lands.glb", "biomes.glb", "village.glb"):
        copyfile(HERE.parent / "specimens" / "clay" / file, root / file)
    for stop, lod in zip(STOPS, ("map", "mid", "close"), strict=True):
        blob = f"{HQ04}:frontend/specimens/quality/hq04/{lod}.glb"
        (root / f"{stop}.glb").write_bytes(subprocess.check_output(["git", "show", blob], cwd=HERE))


def collect(browser, root, out, kind, enabled, high=False):
    query = f"?scene={kind}" + ("&instancing=on" if enabled else "") + ("&quality=high" if high else "")
    rows = {}
    with capture["watch_page"](browser, root, query, reduced=not high) as page:
        page.wait_for_function("window.capture != null", timeout=90000)
        gpu = capture["adapter"](page)
        print(kind, enabled, high, gpu, flush=True)
        cases = [(f"{kind}-{s}", [s]) for s in STOPS]
        if kind == "grid":
            cases = [(f"{model}-{n}-{s}", [s, n, model]) for model in ("village", "hq04")
                     for n in (48, 200) for s in STOPS]
        for key, args in cases:
            row = page.evaluate("a => capture(...a)", args)
            assert row["instancing"] == enabled
            radius = {"Island": 0, "Mid": .57, "Close": .76}[args[0]] if high else 0
            assert abs(row["lens"] - radius) < 1e-12
            capture["save_image"](out, key, row)
            print(key, row["colour"], row["shadow"], row["triangles"], flush=True)
            rows[key] = row
        if kind in ("showcase", "craft"):
            rows["selection"] = page.evaluate("selection()")
        page.evaluate("stopWatch()")
    record = {"gpu": gpu, "chrome": browser.version, "rows": rows}
    (out / f"{kind}.json").write_text(json.dumps(record, indent=1), encoding="utf8")
    return rows


def main():
    os.environ.pop("DEEPSEEK_API_KEY", None)
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scenes", nargs="+", default=["showcase", "craft", "cove", "grid"])
    args = parser.parse_args()
    prepare(args.fixture)
    for name in ("off", "on", "high"):
        (args.out / name).mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=args.chrome,
                                         args=["--enable-gpu", "--force_high_performance_gpu"])
        try:
            for scene in args.scenes:
                before = collect(browser, args.fixture, args.out / "off", scene, False)
                after = collect(browser, args.fixture, args.out / "on", scene, True)
                for key, row in before.items():
                    if key == "selection":
                        assert after[key] == row
                        continue
                    other = after[key]
                    assert other["state"] == row["state"], key
                    assert other["triangles"] == row["triangles"], key
                    for draw in ("colour", "shadow"):
                        assert other[draw] <= row[draw], key
                if scene == "showcase":
                    collect(browser, args.fixture, args.out / "high", scene, True, high=True)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
