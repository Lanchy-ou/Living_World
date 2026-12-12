"""Run with Blender in background and pass arguments after --."""

import argparse
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bench import Bench, finish
from blockout import mass
from pack import SIDE, pack


def build(stop, seed, stage):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    finish.cache_clear()
    b = Bench(stop, seed, stage)
    if stage == 0 or b.far:
        mass(b)
    else:
        from cottage import build_house

        build_house(b)
    bpy.context.view_layer.update()
    print(stop, len(b.house.objects), "parts from", len(b.library), "masters")
    return b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=1212)
    parser.add_argument("--stage", type=int, choices=range(7), default=6)
    parser.add_argument("--stop", choices=["close", "mid", "map"], default="close")
    parser.add_argument("--export", type=Path, help="Pack all three stops into this directory")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    args.scratch.mkdir(exist_ok=True, parents=True)
    stops = {}
    for stop in ["mid", "map", "close"] if args.export else [args.stop]:
        b = build(stop, args.seed, args.stage)
        bpy.context.preferences.filepaths.save_version = 0
        filepath = args.scratch / f"{stop}-{args.stage}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(filepath), compress=True)
        if args.export:
            args.export.mkdir(exist_ok=True, parents=True)
            stops[stop] = pack(b, args.export / (stop + ".glb"), args.seed)
    if args.export:
        manifest = {
            "id": "hq01a",
            "title": "Tidekeeper's cottage",
            "approach": "A · Discrete scale model",
            "stops": stops,
            "textures": [{"file": "tooth.png", "size": [SIDE, SIDE], "format": "PNG"}],
            "footprint": [3, 2],
            "anchor": "centred, ground y=0, street +Z",
        }
        (args.export / "manifest.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
