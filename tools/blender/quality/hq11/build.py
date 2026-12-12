"""HQ-11. Shared palette, true part meshes and unchanged public placement data."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "hq05"), str(HERE.parents[1] / "village")]

from boundary import BOUNDARY
from cargo import CARGO, CASKS, CRATES
from envelope import apples
from furniture import ARMS, FURNITURE
from kit import ROOT
from landmarks import LANDMARKS
from meadow import FIELD
from mineral import MINERAL
from packing import catalogue, socket
from publish import build
from roads import ROADS
from trees import TREES
from water import FORD, WATER

if __name__ == "__main__":
    rows = catalogue(ROOT)
    extra = {
        "tree_fruit": {
            "kit": "props",
            "node": "tree_fruit",
            "variant": "fruit",
            "footprint": [1, 1],
            "sockets": apples(),
        }
    }
    for name in LANDMARKS:
        extra[name] = {"kit": "props", "node": name, "footprint": [1, 1]}
    extra["ford"] = {
        **rows["ford"],
        "sockets": [socket(f"ford_stone_{i}", [x, y, z, 0]) for i, (x, y, z, _) in enumerate(FORD)],
    }
    for name, stack in (("barrels", CASKS), ("crates", CRATES)):
        extra[name] = {
            **rows[name],
            "sockets": [socket(f"{name}_{i}", pose[:4]) for i, pose in enumerate(stack)],
        }
    extra["handcart"] = {
        **rows["handcart"],
        "sockets": [socket(f"handcart_axle_{i}", [-0.22, y, 0.27, 0]) for i, y in enumerate((-0.305, 0.305))],
    }
    extra["signpost"] = {
        **rows["signpost"],
        "sockets": [
            socket(f"signpost_arm_{j}", [0, 0.052 if j else -0.052, z, turn])
            for j, (z, turn) in enumerate(ARMS)
        ],
    }
    extra["lamp_post"] = {**rows["lamp_post"], "sockets": [socket("lamp_post_lantern", [0.3, 0, 1.62, 0])]}
    extra["fence_gate"] = {
        **rows["fence_gate"],
        "sockets": [socket("fence_gate_leaf", [-0.45, 0, 0.02, -20])],
    }
    build(
        "hq11",
        "Float line",
        "Dressed waterfront, street and island",
        {**WATER, **CARGO, **FURNITURE, **BOUNDARY, **ROADS, **TREES, **MINERAL, **FIELD, **LANDMARKS},
        additional=extra,
    )
