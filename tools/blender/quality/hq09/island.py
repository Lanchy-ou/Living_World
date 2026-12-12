"""Read the real Watch counters, compare lossless frames and cover the full native Mid extent."""

import argparse
import json
import sys
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
from itertools import product
from pathlib import Path
from urllib.parse import urljoin

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from capture import FRONTEND, studio

TICKS = (0, 79, 93, 95, 115, 118, 126)
EXPECTED = {
    0: [],
    79: ["campfire_burning"],
    93: ["campfire_embers", "shelter_site_marked"],
    95: ["campfire_embers", "shelter_site_stocked"],
    115: ["shelter_site_worked"],
    118: ["shelter_site_nearly_done"],
    126: ["shelter_built"],
}
STOPS = ("Island", "Mid", "Close")


def cases(columns, quick):
    for tick, level in product((0, 95, 126) if quick else TICKS, STOPS):
        yield f"{tick}-{level}", {"tick": tick, "level": level}
    for tick in (79, 126):
        yield f"{tick}-Wide", {"tick": tick, "level": "Mid", "wide": True}
        if not quick:
            for x, y in product(range(columns), repeat=2):
                yield f"{tick}-tile-{x}-{y}", {"tick": tick, "level": "Mid", "tile": [x, y]}


def pixels(row, path):
    raw = b64decode(row.pop("image").split(",")[1])
    if path:
        path.write_bytes(raw)
    with Image.open(BytesIO(raw)) as image:
        assert image.size == (1600, 1000)
        rgb = np.array(image.convert("RGB"))
    row["sha256"] = sha256(rgb.tobytes()).hexdigest()
    return rgb


def study(out, kit, quick, adapter):
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    with studio(["hq09"], out / "server.log", adapter) as page:
        url = urljoin(page.url, f"/specimens/quality/{kit}/island.html?bare")
        page.goto(url)
        page.wait_for_function("window.island !== undefined", polling=100, timeout=60000)
        meta = page.evaluate(
            "() => { const {adapter, whole, columns} = island;return {adapter,whole,columns} }"
        )
        print(meta, flush=True)
        assert "SwiftShader" not in meta["adapter"]
        for key, pose in cases(meta["columns"], quick):
            base = page.evaluate("s => island.base(s)", pose)
            a = pixels(base, out / f"{key}-original.png")
            changed = page.evaluate("island.replace()")
            b = pixels(changed, out / f"{key}-{kit}.png")
            restored = page.evaluate("island.off()")
            c = pixels(restored, None)
            assert pose["tick"] == changed["tick"] == base["tick"]
            assert changed["camera"] == base["camera"]
            assert changed["lens"] == base["lens"] == "0"
            assert sorted(changed["names"]) == ["structure_" + n for n in EXPECTED[pose["tick"]]]
            assert all(base[k] == restored[k] for k in base if k != "sha256")
            for row in (base, changed):
                assert row["shadow"]["calls"] >= 0 and row["shadow"]["triangles"] >= 0
            drift = np.abs(a.astype(np.int16) - c)
            diff = np.any(a != b, axis=2)
            yy, xx = np.where(diff)
            bounds = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1] if xx.size else None
            result[key] = {
                "original": base,
                kit: changed,
                "restored": restored["sha256"],
                "offPixels": int(np.any(drift, axis=2).sum()),
                "offMax": int(drift.max()),
                "changes": int(diff.sum()),
                "box": bounds,
            }
            print(
                key,
                changed["names"],
                changed["colour"],
                changed["shadow"],
                "delta",
                int(diff.sum()),
                "off",
                result[key]["offPixels"],
                flush=True,
            )
            if "tile" not in pose and pose["tick"]:
                assert diff.any(), key
            if kit == "hq09" and not pose["tick"]:
                assert not diff.any(), key
        page.evaluate("island.end()")
    files = ["island", "props", "residents", "library", "poses"]
    meta["glbs"] = {f: (FRONTEND / f"public/clay/{f}.glb").stat().st_size for f in files}
    meta.update({"kit": kit, "frames": result})
    (out / "watch.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")
    print(len(result), "cases", sum(r["offPixels"] == 0 for r in result.values()), "exact restorations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--kit", default="hq09")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--adapter", choices=["low_power", "high_performance"], default="low_power")
    opts = parser.parse_args()
    study(opts.out.resolve(), opts.kit, opts.quick, opts.adapter)
