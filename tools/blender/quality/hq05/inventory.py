"""Audit the original Watch and development-board sculpts without a renderer.

Run with Python 3.13 and Node 24. The small Node query imports the same pure
layout and display helpers as the viewer, with no npm packages or server.
"""

import argparse
import hashlib
import json
import struct
import subprocess
from collections import Counter
from pathlib import Path

FRONTEND = Path(__file__).resolve().parents[4] / "frontend"
STOPS = ("close", "mid", "map")

# Keep the world and placement decisions in TypeScript. Group names match
# instances() in kits/biomes/stage.ts and fillBoard() in kits/village/scene.ts.
QUERY = """
import { readFileSync } from "node:fs";
import { frameEntities } from "./src/replay/types.ts";
import { describeFrame } from "./src/render3d/description.ts";
import { terrainField } from "./src/render3d/field.ts";
import { libraryCatalogue } from "./src/render3d/entityRows.ts";
import { coveLayout, SEED } from "./src/kits/lands/coveLayout.ts";
import { PAPER } from "./src/kits/lands/covePress.ts";
import { joined } from "./src/kits/lands/layout.ts";
import { villageScene } from "./src/kits/village/layout.ts";
import { floatLine } from "./src/kits/village/sets.ts";
import { streetScene } from "./src/kits/town/street.ts";

const read = file => JSON.parse(readFileSync(file));
const library = libraryCatalogue(read("public/clay/library.record.json")[0].specimens);
function watch(name) {
  const raw = read("public/examples/" + name + ".json");
  const {map, frames, clock} = raw.display ?? raw;
  const {landmarks} = terrainField(map.rows, raw.relief?.elevations);
  const fixed = landmarks.filter(p => p.symbol !== "F").map(p => p.symbol === "C" ? "cave" : "spring");
  return frames.map(frame => {
    const {trees} = describeFrame(frame, clock);
    const nodes = [...fixed, ...trees.flatMap(t => ["tree_fruit", ...t.apples.map(() => "apple")])];
    const rows = frameEntities(frame);
    const inside = new Map();
    for (const {where} of rows) if (where.kind === "in")
      inside.set(where.id, (inside.get(where.id) ?? 0) + 1);
    for (const row of rows) if (row.where.kind === "tile") {
      const shape = library.sculpt(row, inside.get(row.id) ?? 0);
      if (shape.kind === "site") nodes.push(shape.node);
    }
    return [frame.tick, nodes];
  });
}

const [town, village, land, lands] = ["town", "village", "biomes", "lands"]
  .map(name => read("specimens/clay/" + name + ".catalogue.json"));
const cove = coveLayout(joined(lands, land), SEED);
const board = villageScene({town, village, land}, SEED);
const street = streetScene(town, SEED);
const fixtures = ["showcase-day1", "spring-ridge", "craft-scripted"];
console.log(JSON.stringify({
  seed: SEED,
  paper: PAPER,
  watch: Object.fromEntries(fixtures.map(name => [name, watch(name)])),
  cove: [cove.grass, cove.sand, cove.reef, cove.ground].map(layer => layer.map(p => p.node)),
  village: board.pieces.map(p => p.node),
  batched: board.pieces.filter(p => floatLine(p.node)).map(p => p.node),
  street: street.placements.map(([node]) => node)
}));
"""


def catalogue(kit):
    folder = "public" if kit in ("props", "library") else "specimens"
    base = FRONTEND / folder / "clay" / kit
    (record,) = json.loads(base.with_suffix(".record.json").read_bytes())
    path = base.with_suffix(".glb")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise ValueError(f"{path} differs from the build record")
    length = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + length])
    if gltf.get("textures"):
        raise ValueError(f"{kit} now needs texture accounting")
    meshes = {n["name"]: gltf["meshes"][n["mesh"]] for n in gltf["nodes"] if "mesh" in n}

    if kit == "props":
        rows = [{"node": node} for node in ("spring", "cave", "tree_fruit", "apple")]
    elif kit == "library":
        rows = [
            r
            for r in record["specimens"]
            if r["group"] != "item" and r["state"] != "occupied" and not r["state"].endswith("_pot")
        ]
    else:
        rows = json.loads(base.with_suffix(".catalogue.json").read_bytes())
        if kit in ("lands", "biomes"):
            rows = rows["pieces"]
        else:
            rows = [r for r in rows if r["group"] != "module"]

    for row in rows:
        name = row["node"]
        triangles, views = [], set()
        for suffix in ("", "_mid", "_map"):
            # Watch's props.ts keeps full geometry if the Mid copy is absent.
            key = name + suffix
            if kit == "props" and key not in meshes:
                key = name
            (primitive,) = meshes[key]["primitives"]
            if primitive.get("mode", 4) != 4:
                raise ValueError(f"{key} is no longer a triangle list")
            indices = primitive["indices"]
            accessors = gltf["accessors"]
            triangles.append(accessors[indices]["count"] // 3)
            for index in [indices, *primitive["attributes"].values()]:
                views.add(accessors[index]["bufferView"])
        if "triangles" in row and triangles != [row["triangles"][stop] for stop in STOPS]:
            raise ValueError(f"{name} differs from the catalogue")
        row["kit"] = kit
        row["tris"] = triangles
        row["bytes"] = sum(gltf["bufferViews"][v]["byteLength"] for v in views)
    return (
        path.relative_to(FRONTEND.parent).as_posix(),
        record["script"],
        len(data),
        rows,
    )


def mip_bytes(side):
    """One RGBA8 square and the complete mip chain, down to 1×1."""
    return sum(4 * (side >> level) ** 2 for level in range(side.bit_length()))


def triple(values):
    return " / ".join(f"{value:,}" for value in values)


def total(counts, assets):
    return [sum(n * assets[name]["tris"][i] for name, n in counts.items()) for i in range(3)]


def watch_rows(lines, watch, assets):
    frames = {name: {tick: Counter(nodes) for tick, nodes in sample} for name, sample in watch.items()}
    lines.extend(
        [
            "### Watch · recorded 64 × 64 islands",
            "",
            "The three counts are independent per-node maxima over every recorded tick in "
            + ", ".join(f"`{name}` (0–{max(sample)})" for name, sample in frames.items())
            + " under `frontend/public/examples/`. Each listed mesh is drawn individually. "
            "The apple row counts visible fruit on trees only. None of these Watch nodes appears in the Cove.",
            "",
            (
                "In `frontend/src/render3d/`, `field.ts` and `props.ts` place fruit trees at the recorded "
                "centres and shift spring and cave by −0.12 Z, scaling them by 0.78 and 0.64. "
                "Spring, cave and apple keep the Close sculpt at Mid. `entities.ts` centres sites and deposits "
                "on their recorded tile and turns them toward the camera. These are tile anchors without "
                "catalogue lots or door nodes. The shelter is open on all sides. `entityRows.ts` never "
                "selects a pot variant. Sleeper slots are transforms on the built shelter."
            ),
            "",
            "| Node | Triangles · Close / Mid / Map | Mesh bytes | Day1 / Ridge / Craft |",
            "|---|---:|---:|---:|",
        ]
    )
    stages = []
    for name, row in assets.items():
        if row["kit"] not in ("props", "library"):
            continue
        counts = [max(c[name] for c in sample.values()) for sample in frames.values()]
        lines.append(f"| `{name}` | {triple(row['tris'])} | {row['bytes']:,} | {triple(counts)} |")
        if row.get("group") == "structure":
            ticks = [t for t, c in frames["craft-scripted"].items() if c[name]]
            if ticks:
                span = f"{ticks[0]}–{ticks[-1]}" if len(ticks) > 1 else str(ticks[0])
                stages.append((ticks[0], f"`{name.removeprefix('structure_')}` {span}"))
    lines.extend(
        [
            "",
            "Craft ticks include " + ", ".join(label for _, label in sorted(stages)) + ". "
            "Each site has one stage at a time. The following totals use one actual tick per replay.",
            "",
            "| Replay · final tick | Meshes | Triangles per pass · Close / Mid / Map | Colour / shadow calls |",
            "|---|---:|---:|---:|",
        ]
    )
    for name, sample in frames.items():
        tick = max(sample)
        counts = sample[tick]
        n = counts.total()
        lines.append(f"| {name} · {tick} | {n} | {triple(total(counts, assets))} | {n} / {n} |")


def board_rows(lines, data, assets):
    lines.extend(
        [
            "### Development boards · all assembled buildings and street pieces",
            "",
            (
                f"Counts run in order of Copper Cove, 16 × 12 village and 12 × 12 street, all at seed {data['seed']}. "
                "This is Cove’s seed. The village and street pages default to 9. Watch places zero of "
                "every row below. Each board is independent. The generated MAP-01 "
                "demo, module galleries and the HQ studio grids are separate layouts."
            ),
            "",
            (
                "Lots use catalogue tiles, including any yard. A zero dimension marks an edge or corner. "
                "Each door gives local X right, Y toward the back, Z up and outward turn in degrees. "
                "The GLB maps these to (X, Z, −Y) with +Z facing the street at turn zero. "
                "Props inside merged houses already contribute to their house geometry."
            ),
            "",
            "| Node | File | Lot | Door(s) | Triangles · Close / Mid / Map | Mesh bytes | Cove / Village / Street |",
            "|---|---|---|---|---:|---:|---:|",
        ]
    )
    grass, sand, reef, ground = map(Counter, data["cove"])
    cove = grass + sand + reef
    village, street = Counter(data["village"]), Counter(data["street"])
    kit = {name for name, row in assets.items() if row["kit"] in ("town", "village")}
    for group in ("house", "crossing", "street"):
        for name, row in assets.items():
            if name not in kit or row["group"] != group:
                continue
            lot = "×".join(map(str, row["footprint"]))
            doors = "<br>".join(", ".join(f"{v:g}" for v in door) for door in row.get("doors", []))
            copies = triple([cove[name], village[name], street[name]])
            lines.append(
                f"| `{name}` | {row['kit']} | {lot} | {doors or '—'} | {triple(row['tris'])} "
                f"| {row['bytes']:,} | {copies} |"
            )

    lines.extend(
        [
            "",
            (
                "In `frontend/src/kits/`, `lands/coveLayout.ts` feeds `lands/cove.ts` and "
                "`biomes/stage.ts`. Each layer batches by node, including both cottages and both pier "
                "sections. `village/layout.ts` feeds `village/scene.ts`, which batches only pier and rack. "
                "`town/street.ts` feeds `town/scene.ts`, which places individual meshes. "
                "All three use the same stop in both passes. Cove ground receives shadows only."
            ),
            "",
            "| Scope | Copies | Triangles · Close / Mid / Map | Colour / shadow calls |",
            "|---|---:|---:|---:|",
        ]
    )
    for label, counts, batches in [
        ("Cove", cove, cove),
        ("Village", village, set(data["batched"])),
        ("Street", street, set()),
    ]:
        for group, label_suffix in [("house", "houses"), (None, "all listed pieces")]:
            selected = Counter(
                {
                    name: n
                    for name, n in counts.items()
                    if name in kit and (not group or assets[name]["group"] == group)
                }
            )
            draws = sum(1 if name in batches else n for name, n in selected.items())
            lines.append(
                f"| {label} · {label_suffix} | {selected.total()} | {triple(total(selected, assets))} "
                f"| {draws} / {draws} |"
            )
    extras = Counter({name: n for name, n in cove.items() if name not in kit})
    draws = sum(len(layer.keys() - kit) for layer in (grass, sand, reef))
    lines.extend(
        [
            f"| Cove · additional scatter | {extras.total()} | {triple(total(extras, assets))} | {draws} / {draws} |",
            f"| Cove · ground, colour only | {ground.total():,} | {triple(total(ground, assets))} | {len(ground)} / 0 |",
        ]
    )


def appendix():
    data = json.loads(
        subprocess.check_output(["node", "--input-type=module"], input=QUERY.encode(), cwd=FRONTEND)
    )
    assets = {}
    clay, beach = 512, data["paper"]  # render3d/material.ts and kits/lands/covePress.ts
    lines = [
        "## Appendix · original geometry and placements",
        "",
        (
            "Regenerate with `python tools/blender/quality/hq05/inventory.py --out <scratch>/appendix.md` "
            "using Python 3.13 and Node 24. The audit checks GLB hashes against the records, reads "
            "the GLB index counts and runs the original layout and replay helpers without rendering."
        ),
        "",
        (
            "Each listed node has **one primitive per stop**, costing **one colour and one sun-shadow "
            "call** per unbatched copy or per instance batch on a shadow refresh. Cached shadows add "
            "zero calls. A refresh repeats the listed triangle count for casters. These are "
            "whole-layout costs before camera culling. They exclude people, loose items, terrain "
            "and post-processing unless a row explicitly includes them."
        ),
        "",
        (
            "Mesh bytes sum distinct index and attribute buffer views across all stops of one node. "
            "The files below also include metadata, unused variants and individual modules. "
            "No listed GLB carries textures. The shared clay stamp in `frontend/src/render3d/material.ts` "
            f"uses {mip_bytes(clay):,} bytes once per stage ({clay}² RGBA8 with all mip levels). "
            "Watch uses a second stamp of that size on the ground. The separate Cove stage adds "
            f"one {beach}² RGBA8 beach stamp ({mip_bytes(beach):,} bytes with mipmaps)."
        ),
        "",
        "| File | Builder | GLB bytes |",
        "|---|---|---:|",
    ]
    for kit in ("props", "library", "village", "town", "biomes", "lands"):
        path, script, size, rows = catalogue(kit)
        lines.append(f"| `{path}` | `{script}` | {size:,} |")
        assets.update({r["node"]: r for r in rows})
    lines.extend(
        [
            "",
            (
                "Under `tools/blender/`, Watch landmarks come from `props/sculpt.py`, structures from "
                "`library/structures.py` and deposits from `library/deposits.py`. "
                "Town uses `town/houses.py` and `town/street.py`. Village uses `village/buildings.py` "
                "with `village/village_catalogue.py`, including `beacon.py` and `cottage.py` for the "
                "harbour, `crossings.py` for bridges and ford, `market.py` for the square, "
                "`quay.py` for rack and pier, and `hull.py` for the wreck."
            ),
            "",
        ]
    )
    watch_rows(lines, data["watch"], assets)
    lines.append("")
    board_rows(lines, data, assets)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Markdown appendix")
    destination = parser.parse_args().out
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(appendix(), encoding="utf-8", newline="\n")
