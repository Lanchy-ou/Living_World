"""Last fixed buildings, crossings, markets and Watch structure states."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "hq05")]
from bridges import CROSSINGS
from kit import ROOT
from packing import catalogue, decode, socket
from publish import build
from square import MARKET
from starter import STRUCTURES
from township import cottage, shop, townhouse, workshop

TOWN = {
    "house_shop": shop,
    "house_cottage": cottage,
    "house_townhouse": townhouse,
    "house_workshop": workshop,
}
if __name__ == "__main__":
    rows = catalogue(ROOT)
    extra = {}
    for name in TOWN:
        row = rows[name]
        seats = [
            socket(name + "_" + part, values)
            for part, *values in row["modules"]
            if part in ("chimney_stone", "lean_to")
        ]
        if seats:
            extra[name] = {**row, "sockets": seats}
    for name in CROSSINGS:
        row = rows[name]
        extra[name] = {
            **row,
            "sockets": [socket(f"{name}_deck_{i}", [x, 0, z, 0]) for i, (x, z) in enumerate(row["deck"])],
        }
    library, _ = decode((ROOT / "frontend/public/clay/library.glb").read_bytes())
    beds = [
        n
        for n in library["nodes"]
        if n["name"].startswith("structure_shelter_built_sleepers_") and "_slot_" in n["name"]
    ]
    for name in STRUCTURES:
        extra[name] = {
            "node": name,
            "kit": "library",
            "footprint": [1, 1],
            "sockets": beds if name == "structure_shelter_built" else [],
        }
    build(
        "hq09",
        "The produce shop",
        "Town, bridges and recorded structures",
        {**TOWN, **MARKET, **CROSSINGS, **STRUCTURES},
        additional=extra,
    )
