"""Check trade sockets and the actual front-to-back gap between the two placed houses."""

import json
import subprocess
import sys
from math import cos, radians, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from check import ROOT, STOPS, check_stop, geometry, placed
from packing import catalogue, decode

SPECIMENS = ROOT / "frontend/specimens/quality"
QUERY = """
import {readFileSync} from 'node:fs';
import {coveLayout} from './src/kits/lands/coveLayout.ts';
import {turnAngle,joined} from './src/kits/lands/layout.ts';
const data=id=>JSON.parse(readFileSync('./specimens/clay/'+id+'.catalogue.json','utf8'));
const lots=coveLayout(joined(data("lands"),data("biomes"))).grass.filter(p=>p.node==="shore_cottage");
console.log(JSON.stringify(lots.map(p=>[p.z,turnAngle(p.turn),p.scale])));
"""


def projected(root, lot, stop, z, angle, scale):
    doc, blob = decode((root / lot["stops"][stop]["file"]).read_bytes())
    pieces = [[geometry(doc, blob, p, stop != "map")[0] for p in m["primitives"]] for m in doc["meshes"]]
    points = np.concatenate(
        [placed(v, node) for node in doc["nodes"] if "mesh" in node for v in pieces[node["mesh"]]]
    )
    depths = z + scale * (points[:, 2] * cos(angle) - points[:, 0] * sin(angle))
    return float(depths.min()), float(depths.max())


def inspect():
    rows = catalogue(ROOT)
    lots = {}
    for task in ("hq05", "hq07"):
        root = SPECIMENS / task
        data = json.loads((root / "kit.json").read_bytes())
        for name, lot in data["lots"].items():
            lots[name] = (lot, root)
    anchors = 0
    for lot, _ in lots.values():
        for socket in lot.get("sockets", []):
            part = socket["name"].removeprefix(lot["source"] + "_")
            [(x, y, z, angle)] = [p[1:] for p in rows[lot["source"]]["modules"] if p[0] == part]
            assert socket["translation"] == [x, z, -y]
            assert np.allclose(socket["rotation"], [0, sin(radians(angle) / 2), 0, cos(radians(angle) / 2)])
            anchors += 1
    assert anchors == 7
    print(anchors, "work and roof sockets")
    placements = json.loads(
        subprocess.check_output(["node", "--input-type=module"], input=QUERY.encode(), cwd=ROOT / "frontend")
    )
    assert len(placements) == 2
    for stop in STOPS:
        spans = []
        surfaces = []
        for (z, angle, scale), name in zip(placements, ("shore_cottage", "rear_cottage")):
            lot, root = lots[name]
            bounds = check_stop(name, root, lot, stop, lambda f, root=root: (root / f).read_bytes())
            points = [
                z + scale * (back * cos(angle) - x * sin(angle))
                for x in bounds[[0, 3]]
                for back in bounds[[2, 5]]
            ]
            spans.append((min(points), max(points)))
            surfaces.append(projected(root, lot, stop, z, angle, scale))
        clearance = spans[0][0] - spans[1][1]
        assert clearance > 0, (stop, spans)
        gap = surfaces[0][0] - surfaces[1][1]
        assert gap + 1e-6 >= clearance
        print(stop, "box separation", round(clearance, 6), "actual mesh separation along Z", round(gap, 6))


if __name__ == "__main__":
    inspect()
