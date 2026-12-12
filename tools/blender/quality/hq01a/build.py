"""Run with Blender in background and pass arguments after --."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bench import Bench
from blockout import mass


def build(stop, seed, stage):
    bpy.ops.wm.read_factory_settings(use_empty=True)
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
    parser.add_argument("--stage", type=int, default=0)
    parser.add_argument("--stop", choices=["close", "mid", "map"], default="close")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.scratch.mkdir(exist_ok=True, parents=True)
    build(args.stop, args.seed, args.stage)
    bpy.context.preferences.filepaths.save_version = 0
    filepath = args.scratch / f"{args.stop}-{args.stage}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath), compress=True)


if __name__ == "__main__":
    main()
