"""Sweep the three normal Watch stops at every frozen Craft endpoint. Static counters only."""

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from capture import studio

SAMPLE = """
async tick => {
  const views = [];
  for (const level of ["Island","Mid","Close"]) {
    const a = island.base({tick,level});
    const b = await island.replace();
    const c = island.off();
    if (a.tick !== tick || b.tick !== tick || b.camera.level !== level ||
      JSON.stringify(a) !== JSON.stringify(c) || JSON.stringify(a.camera) !== JSON.stringify(b.camera))
      throw Error("Unmatched control at " + tick + " " + level);
    views.push([level, a, b]);
  }
  return views;
}
"""


def total(row):
    return row["colour"]["triangles"] + row["shadow"]["triangles"]


def report(shots, kit):
    lines = [
        "## Static sweep of Craft",
        "",
        "Every endpoint in the scripted display, with the sun map refreshed. The camera resets to the",
        "island centre, then targets the recorded work site, or the fire when no shelter stands.",
        "The same pose is used on both sides. Each row gives the peak on that side.",
        "",
        "| Stop | Art | Ticks | Peak tick | C triangles | S triangles | Peak combined | Calls C + S at peak | Above 400k |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    for level, views in shots.items():
        for key in ("original", kit):
            sequence = [r[key] for r in views]
            row = max(sequence, key=total)
            c, s = row["colour"], row["shadow"]
            lines.append(
                f"| {level} | {key} | {len(sequence)} | {row['tick']} | {c['triangles']:,} | "
                f"{s['triangles']:,} | {total(row):,} | {c['calls']} + {s['calls']} | "
                f"{sum(total(r) > 400000 for r in sequence)} |"
            )
    return "\n".join(lines) + "\n"


def sweep(out, kit):
    shots = {}
    with studio(["hq09"], out / "sweep-server.log", "low_power") as page:
        page.goto(urljoin(page.url, f"/specimens/quality/{kit}/island.html?bare&counts"))
        page.wait_for_function("window.island !== undefined", polling=100, timeout=60000)
        adapter = page.evaluate("island.adapter")
        assert "SwiftShader" not in adapter
        print(adapter, flush=True)
        for tick in range(page.evaluate("island.ticks")):
            for level, a, b in page.evaluate(SAMPLE, tick):
                shots.setdefault(level, []).append({"original": a, kit: b})
            if tick % 20 == 0:
                print("Tick", tick, flush=True)
        page.evaluate("island.end()")
    (out / "sweep.json").write_text(
        json.dumps({"gpu": adapter, "stops": shots}, indent=2) + "\n", encoding="utf8"
    )
    body = report(shots, kit)
    (out / "sweep.md").write_text(body, encoding="utf8", newline="\n")
    print(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--kit", default="hq09")
    opts = parser.parse_args()
    opts.out.mkdir(exist_ok=True, parents=True)
    sweep(opts.out.resolve(), opts.kit)
