"""Publish RQ-01 evidence from the scratch directory. No browser or network access.

python -B frontend/tests/rq01-evidence.py [--out PATH] [--diagnosis-only]
"""
import argparse
import hashlib
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
study = runpy.run_path(str(HERE / "rq01-capture.py"))
ROOT = study["SCRATCH"]
EVIDENCE = HERE.parents[1] / "docs/tasks/post-p3.5/evidence/RQ-01"
STOPS = study["STOPS"]
CROPS = {
    "meadow": ("craft-day-mid", (554, 170, 959, 432)),
    "rock": ("craft-day-mid", (142, 155, 530, 560)),
    "woods": ("craft-day-island", (989, 161, 1218, 400)),
    "edge": ("showcase-night-mid", (442, 101, 1002, 321)),
    "scatter": ("craft-day-close", (185, 453, 635, 779)),
    "contact": ("craft-day-close", (627, 367, 990, 538)),
    "sand": ("showcase-day-close", (322, 398, 724, 556)),
    "resin": ("showcase-day-close", (45, 112, 660, 328)),
    "bank": ("showcase-day-close", (187, 285, 774, 458)),
    "shadow": ("showcase-night-mid", (929, 385, 1150, 846)),
}
TIMINGS = ["optics-1", "optics-125", "terrain-1", "terrain-125", "iris", "iris-repeat",
           "iris-check", "rtx-repeat", "work", "lean-a", "lean-b", "lean-c", "lean-rtx",
           "lean-125", "economy-a", "economy-b", "economy-c", "economy-rtx", "economy-125", "economy-work"]
# Label the trial by its actual switches. The initial candidate with water
# was called standard during collection, before it missed the Iris budget.
LABELS = {"&".join("rq-" + flag for flag in flags.split()): key
          for key, flags in study["PACKAGES"].items()}


def read(name):
    run = json.loads((ROOT / (name + ".json")).read_text(encoding="utf8"))
    run["variants"] = {LABELS.get(v["query"], k): v for k, v in run["variants"].items()}
    return run


def save(out, name, data):
    (out / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def picture(prefix, case, key):
    return Image.open(ROOT / prefix / case / (key + ".png")).convert("RGB")


def webp(im, path):
    for quality in [92, 88, 84, 78, 72]:
        im.save(path, quality=quality, method=4)
        if path.stat().st_size <= 600_000:
            return
    raise ValueError(path)


def diagnose(out):
    for item, (source, rect) in CROPS.items():
        webp(picture("main", "default", source).crop(rect), out / f"crop-{item}.webp")


def captures(out):
    sources = {k: read(k) for k in ["main", "looks", "low-looks", "final-low", "final-rtx"]}
    checks = {}
    for replay in study["REPLAYS"]:
        def records(prefix, case):
            return sources[prefix]["variants"][case][replay]
        for time, tick in study["qx"]["TIMES"]:
            for stop in STOPS:
                key = f"{replay}-{time}-{stop}"
                base = records("main", "default")[key]
                assert base["tick"] == tick and base["camera"]["level"].lower() == stop
                frames = {}
                for prefix, case, label in [
                    ("main", "default", "before"), ("final-rtx", "default", "default"),
                    ("final-rtx", "standard", "standard"), ("looks", "high", "high"),
                    ("low-looks", "default", "iris-before"), ("final-low", "standard", "iris-standard"),
                ]:
                    meta = records(prefix, case)[key]
                    assert meta["camera"] == base["camera"] and meta["tick"] == tick, (key, label)
                    pic = frames[label] = picture(prefix, case, key)
                    assert hashlib.sha256(pic.tobytes()).hexdigest() == meta["rgb"]
                    if label != "default":
                        webp(pic, out / f"{key}-{label}.webp")
                delta = ImageChops.difference(frames["before"], frames["default"])
                # The page also includes browser-rasterized DOM edges. Report
                # it, but apply the CV-T13 gate to the bare scene and state.
                scene = picture("main", "default", key + "-canvas")
                assert scene.size == (1600, 924) and scene.convert("L").getextrema()[1] > 0
                canvas = ImageChops.difference(scene, picture("final-rtx", "default", key + "-canvas"))
                def stats(image):
                    rgb = image.split()
                    changes = ImageChops.lighter(ImageChops.lighter(rgb[0], rgb[1]), rgb[2])
                    return dict(pixels=image.width * image.height, different=sum(changes.histogram()[1:]),
                                maxChannel=changes.getextrema()[1])
                same = records("final-rtx", "default")[key]["state"] == base["state"]
                checks[key] = dict(page=stats(delta), canvas=stats(canvas), sameState=same)
                assert same and checks[key]["canvas"]["maxChannel"] <= 2, (key, checks[key])
    save(out, "captures", dict(baseline="69a9ea808356b145ef6e62a2cb7c25f71c58781e",
                               inputs=study["REPLAYS"], crops=CROPS, tolerance=2, comparisons=checks, captures=sources))
    print("Default frames within CV-T13 tolerance", len(checks))
    detail = read("detail")
    reference = detail["variants"]["default"]["showcase"]
    for case, variant in detail["variants"].items():
        assert variant["showcase"]["camera"] == reference["camera"]
        webp(Image.open(ROOT / f"detail-{case}.png"), out / f"detail-{case}.webp")
    save(out, "detail", detail)


def timings(out):
    summary = {}
    for name in TIMINGS:
        run = read(name)
        if name.startswith("optics-"):
            # The initial air and finish trials preceded the visual revision.
            # Report only the final versions, timed again at both DPRs.
            suffix = name.split("-")[1]
            final = read("revision-1" if suffix == "1" else "terrain-125")
            for case in ["air", "finish"]:
                run["variants"][case] = final["variants"][case]
            run["retimed"] = ["air", "finish"]
        if name == "terrain-125":
            for case in ["air", "finish"]:
                run["variants"].pop(case)
        summary[name] = {}
        for case, variant in run["variants"].items():
            record = variant["showcase"]
            assert not record["problems"]
            summary[name][case] = []
            for stop in STOPS:
                r = record[stop]
                assert r["elapsed"] >= run["durationMs"] and r["fps"] >= 5
                assert r["camera"]["level"].lower() == stop
                summary[name][case].append([r[k] for k in ("fps", "median", "p05", "maxTriangles")])
                if case in ("standard", "high") and run["mode"] == "timing":
                    assert r["maxTriangles"] <= 400_000 and r["fps"] >= 60, (case, stop, r)
            print(name, case, summary[name][case])
        save(out, name, run)
    for suffix in ["1", "125"]:
        cases = summary["optics-" + suffix].keys() | summary["terrain-" + suffix].keys()
        cases |= summary["lean-rtx" if suffix == "1" else "lean-125"].keys()
        cases |= summary["economy-rtx" if suffix == "1" else "economy-125"].keys()
        assert cases == set(study["FLAGS"]) | set(study["PACKAGES"])
    assert set(study["STANDARD"].split()) <= (summary["iris"].keys() | summary["economy-a"].keys())
    save(out, "index", dict(stops=STOPS, columns=["frames per second", "median fps", "p05 fps", "maximum triangles"],
                            targets=dict(minFps=60, maxTriangles=400000, msaa=4, shadowMap=4096,
                                         aoScale=0.5, standardShadowMap=1024, shadowRadius=[1.7, 6],
                                         shoreCells=[8, 16], standardMsaa=2, clockBlendHours=1),
                            runs=summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=EVIDENCE)
    parser.add_argument("--diagnosis-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    diagnose(args.out)
    if not args.diagnosis_only:
        captures(args.out)
        timings(args.out)
    files = list(args.out.iterdir())
    assert all(p.suffix in {".json", ".webp"} for p in files)
    size = sum(p.stat().st_size for p in files)
    print("Evidence bytes", size)
    assert size <= 40_000_000
