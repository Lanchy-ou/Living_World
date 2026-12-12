"""Complete the HQ-05 scene ledger with the separately loaded path and fruit check."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from ledger import SETS, STOPS, row, table
from packing import decode

KIT = SETS / "hq11"


def stone(road, stop):
    entry = road["stops"][stop]
    doc, _ = decode((KIT / entry["file"]).read_bytes())
    name = "road_paved" if stop == "map" else "beach_sett"
    index = next(node["mesh"] for node in doc["nodes"] if node["name"] == name)
    (primitive,) = doc["meshes"][index]["primitives"]
    return doc["accessors"][primitive["indices"]]["count"] // 3, entry["bytes"]


def tables(folder, fruit):
    data = json.loads((folder / "counts.json").read_bytes())["frames"]
    kit = json.loads((KIT / "kit.json").read_bytes())["lots"]
    markers = json.loads((KIT / "flags.json").read_bytes())["flags"]
    renders = json.loads((fruit / "fruit.json").read_bytes())
    base = table(folder, "hq11").replace("Adapter: ", "Adapter — ")
    first, rest = base.split("### Complete scenes")
    _, grid = rest.split("### Repeated parts")
    lines = [
        first.rstrip(),
        "",
        "### Apple visibility",
        "",
        (
            "At the original eight attachment points, hide one apple at a time. "
            "Each cell counts changed colour pixels from a new draw with the same cached shadows. "
            "The all-on image must restore exactly. The [full tree](evidence/HQ-11/fruit.webp) "
            "tests visibility independently of the replay’s stock."
        ),
        "",
        row("Stop", "Side", *range(8)),
        "|---|---|" + "---:|" * 8,
    ]
    for lod in STOPS:
        for side in ("original", "hq11"):
            counts = renders[f"{lod}-{side}"]
            assert len(counts) == 8 and min(counts) > 0
            lines.append(row(lod, side, *counts))
    lines.extend(
        [
            "",
            "### Copper Cove impressions",
            "",
            (
                "The Cove uses a single linked stone from the paved road file, or the whole Map master. "
                "Load the file once and share its three sheets with the rest of the street. "
                "The following numbers are **already included** in the next table. "
                "Triangle counts here are submitted for the group on each pass when in view."
            ),
            "",
            row("Detail", "Marks", "Triangles each", "Group triangles", "C + S calls", "Distinct GLB bytes"),
            "|---|---:|---:|---:|---|---:|",
        ]
    )
    path = {stop: stone(kit["road_paved"], stop) for stop in STOPS}
    for lod, (tris, size) in path.items():
        lines.append(row(lod, len(markers), tris, f"{len(markers) * tris:,}", "1 + 1", f"{size:,}"))
    lines.extend(
        [
            "",
            "### Complete scenes",
            "",
            (
                "Daylight at 2,000 × 1,250. C is a colour pass with a cached shadow, S the additional work with a refreshed sun. "
                "The renderer counts people, foreground and terrain. The GLB column counts distinct candidate files at the "
                "requested stops, including the path once. Texture bytes cover the shared sheets and the full scene estimate "
                "respectively. They exclude targets and driver allocation. Forced frames use one stop across the board. "
                "Mixed views select one Close type with Mid surroundings, including Mid path stones."
            ),
            "",
            row(
                "View",
                "Side",
                "C triangles",
                "S triangles",
                "Sum",
                "C + S calls",
                "Kit GLB bytes",
                "Kit texture bytes",
                "Scene texture estimate",
            ),
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )

    def scene(key, title, lod):
        for side in ("original", "hq11"):
            shot = data[key + "-" + side]
            c, s = shot["colour"], shot["shadow"]
            parts = shot["parts"]
            glb = parts["glbBytes"]
            if side == "hq11" and key.startswith("cove-"):
                assert parts["sites"] == 72
                glb += path[lod][1]
            lines.append(
                row(
                    title,
                    side,
                    f"{c['triangles']:,}",
                    f"{s['triangles']:,}",
                    f"{c['triangles'] + s['triangles']:,}",
                    f"{c['calls']} + {s['calls']}",
                    f"{glb:,}",
                    f"{parts['textureBytes']:,}",
                    f"{shot['bytes']['textureBytes']:,}",
                )
            )

    for board in ("cove", "village", "street"):
        for lod in STOPS:
            key = f"{board}-{lod}-day"
            scene(key, f"[{board} · {lod}](evidence/HQ-11/{key}.webp)", lod)
    for key in data:
        if key.endswith("-focus-original"):
            scene(key.removesuffix("-original"), key.split("-")[1] + " · mixed", "mid")
    return "\n".join(lines) + "\n\n### Repeated parts" + grid


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--fruit", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.write_text(tables(args.input, args.fruit), encoding="utf8")
