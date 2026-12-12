"""Assemble native-pixel HQ-00 triptychs. Left to right: VIS-10, HQ-01C, HQ-04."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from PIL import Image

STOPS = ("close", "mid", "map")
DETAILS = ("roof", "ridge", "eaves", "window", "door", "chimney")
STUDIO = {
    "close": (505, 140, 1525, 1150),
    "mid": (774, 403, 1234, 863),
    "map": (892, 523, 1108, 727),
}
COVE = {
    "close": (348, 0, 1768, 1200),
    "mid": (403, 200, 1563, 1070),
    "map": (748, 409, 1252, 841),
}


def three(root, label, key):
    """Read both original halves and require a match to the capture log."""
    folder = root / label
    log = json.loads((folder / "measurements.json").read_text())
    assert not log["photoLens"] and log["photoLod"] == "auto"
    with Image.open(folder / f"{key}.webp") as pair:
        pictures = [pair.crop((x, 0, x + 2000, 1250)) for x in (0, 2000)]
    for model, photo in zip(log["models"], pictures):
        assert sha256(photo.tobytes()).hexdigest() == log["rgbSha256"][key + "/" + model]
    return pictures


def gallery(root, out, group):
    def plate(name, images, crop=None, quality=None):
        assert all(im.size == (2000, 1250) for im in images)
        if crop:
            images = [im.crop(crop) for im in images]
        w, h = images[0].size
        sheet = Image.new("RGB", (w * 3, h))
        for i, im in enumerate(images):
            sheet.paste(im, (w * i, 0))
        path = out / f"{name}.webp"
        if quality:
            sheet.save(path, quality=quality, method=4)
        else:
            sheet.save(path, lossless=True, method=4)
            with Image.open(path) as result:
                assert sheet.tobytes() == result.tobytes()
        print(name, path.stat().st_size, flush=True)

    def cycles(label, suffix):
        return [
            Image.open(root / folder / f"cycles-{suffix}.png").convert("RGB")
            for folder in ("baseline", "hq01c", label)
        ]

    if group == "rounds":
        for number, (label, view) in enumerate(
            (("fit", "roof"), ("fold", "roof"), ("stamp", "roof"), ("dress", "window")), 1
        ):
            for v in ("close", view):
                area = (215, 0, 1445, 1100) if v == "roof" else STUDIO.get(v)
                plate(f"r{number}-{v}", cycles(label, f"material-{v}-day"), area, 78)
        plate("r4-mid", cycles("dress", "material-mid-day"), STUDIO["mid"])
        return

    def browser(key, suffix):
        a, c = three(root, "c" + suffix, key)
        reference, hybrid = three(root, "hybrid" + suffix, key)
        assert a.tobytes() == reference.tobytes(), key
        return [reference, c, hybrid]

    for view in (*STOPS, *DETAILS):
        for mode, light in (
            ("material", "day"),
            ("material", "dusk"),
            ("material", "night"),
            ("grey", "day"),
            ("wire", "day"),
        ):
            detail = view in DETAILS
            if (group == "cove" and (detail or mode != "material")) or (
                detail and (light != "day" or mode != "material")
            ):
                continue
            key = f"{mode}-{view}-{light}"
            name = f"{group}-{key}"
            if group == "cycles":
                pictures = cycles("hq04", key)
            else:
                suffix = "-detail" if detail else "-light" if light != "day" else ""
                pictures = browser(("cove-" if group == "cove" else "studio-") + key, suffix)
            if group == "cove":
                plate(name, pictures, COVE[view], 79 if view != "map" else 88)
            elif detail:
                plate(name, pictures, quality=84)
                if group == "three" and view == "roof":
                    plate("slates", pictures, (1230, 550, 1570, 842))
            else:
                # Keep native-pixel daylight for measurement. Save room for the
                # Cove by using review copies of the large secondary studies.
                photo = (view != "map" and mode != "material") or (view == "close" and light != "day")
                plate(name, pictures, STUDIO[view], 89 if photo else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("groups", nargs="+", choices=("rounds", "cycles", "three", "cove"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for group in args.groups:
        gallery(args.root, args.out, group)
    files = list(args.out.glob("*.webp"))
    size = sum(p.stat().st_size for p in files)
    print(len(files), "plates,", size, "bytes")
    assert size <= 15_000_000
