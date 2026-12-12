"""Cove's rear cottage and the three trades on the east bank."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "hq05")]

from east import barn, carpenter, rear, smithy
from kit import ROOT
from packing import catalogue, socket
from publish import build

if __name__ == "__main__":
    rows = catalogue(ROOT)
    seats = {
        "forge",
        "anvil",
        "quench_trough",
        "sawhorse",
        "timber_stack",
        "chimney_stone",
        "wall_board_cart",
    }
    updated = {}
    for name in ("shore_cottage", "house_barn", "house_smithy", "house_carpenter"):
        sockets = []
        for part, *transform in rows[name]["modules"]:
            if part in seats:
                sockets.append(socket(f"{name}_{part}", transform))
        updated[name] = {**rows[name], "sockets": sockets}
    build(
        "hq07",
        "The net mender’s cottage",
        "The second shore house and east bank",
        {"rear_cottage": rear, "house_smithy": smithy, "house_carpenter": carpenter, "house_barn": barn},
        sources={"rear_cottage": "shore_cottage"},
        additional=updated,
    )
