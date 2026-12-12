"""Check the static comparisons and pack native, lossless WebP evidence."""
import argparse
import json
from pathlib import Path
import runpy

import numpy as np


images = runpy.run_path(str(Path(__file__).with_name("hq06-evidence.py")))
# Crops are in backing pixels, upper left inclusive and lower right exclusive.
CROPS = {
    "craft-Mid": (600, 250, 1400, 900),
    "showcase-Close": (674, 240, 1350, 840),
    "cove-Island": (650, 330, 1290, 800),
    "cove-Mid": (300, 145, 1540, 990),
    "cove-Close": (360, 140, 1560, 820),
    "village-48-Mid": (580, 275, 1420, 890),
    "village-200-Island": (0, 0, 2000, 1155),
    "hq04-48-Mid": (580, 275, 1420, 890),
    "hq04-200-Mid": (0, 0, 2000, 1155),
}


def pack(root, out):
    for scene in ("showcase", "craft", "cove", "grid"):
        before, after = [json.loads((root / mode / f"{scene}.json").read_text("utf8"))["rows"]
                         for mode in ("off", "on")]
        for key, a in before.items():
            if key == "selection":
                continue
            b = after[key]
            pair = [images["load"](root / mode, key) for mode in ("off", "on")]
            delta = np.max(abs(np.asarray(pair[0]).astype(np.int16) - np.asarray(pair[1])), axis=2)
            print(key, "changed", int((delta > 0).sum()), "over 8", int((delta > 8).sum()),
                  "max", int(delta.max()), flush=True)
            if key in CROPS:
                columns = []
                for title, counts, frame in zip(["Separate", "Instanced"], [a, b], pair, strict=True):
                    label = f"{title}    {counts['colour']} colour + {counts['shadow']} shadow"
                    columns.append((label, frame.crop(CROPS[key])))
                images["sheet"](out / f"{key.lower()}.webp", columns)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--static", type=Path, required=True)
    parser.add_argument("--parity", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    images["parity"](args.parity, args.out)
    pack(args.static, args.out)
    size = sum(p.stat().st_size for p in args.out.glob("*.webp"))
    print("Total", size)
    assert size <= 20_000_000
