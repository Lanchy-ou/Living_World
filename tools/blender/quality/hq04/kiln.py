"""Painted stock for the first fit."""

import slip

PATCHES = slip.PATCHES
SIZES = {"close": 512, "mid": 256, "map": 0}


def textures():
    return [{"file": f"{stop}.glb#{name}.png", "size": [size, size], "format": "PNG"}
            for stop, size in SIZES.items() if size for name in ("wash", "cut", "drag")]


def materials(stop, scratch, seed):
    # Use the half-size C sheet for the first colour and fit study.
    directory = scratch / stop
    directory.mkdir(parents=True, exist_ok=True)
    return slip.materials("map" if stop == "map" else "mid", directory, seed)
