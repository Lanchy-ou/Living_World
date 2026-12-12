"""Record the source beach brush calls in memory. Verify the press is byte-identical."""

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FRONTEND = ROOT / "frontend"
SOURCE = FRONTEND / "specimens/quality/hq11/flags.json"

# Run the original once and then observe only the small square tool in a fresh module.
# No copy of the RNG schedule, no edited source file and no re-sampled path.
TRACE = """
import {registerHooks} from "node:module";
import {createHash} from "node:crypto";
import {pressBeach} from "./src/kits/lands/covePress.ts";
import {SEED,MARGIN} from "./src/kits/lands/coveLayout.ts";
const before = pressBeach(SEED);
const capture = new URL("./src/kits/lands/covePress.ts?observe", import.meta.url).href;
globalThis.flags = [];
registerHooks({
  load(url,context,next) {
    const raw=next(url,context);
    if(url!==capture) return raw;
    const text=Buffer.from(raw.source).toString("utf8"), token="const cx = x * RES";
    if(text.split(token).length!==2) throw Error("Inspect the beach press before updating the observer");
    return {...raw,source:text.replace(token,
      "if(square) globalThis.flags.push([x,z,a,b,angle,ink]); "+token)};
  }
});
const after=(await import(capture)).pressBeach(SEED);
if(!Buffer.from(before).equals(after) || !flags.length) throw Error("Press or path changed");
console.log(JSON.stringify({seed:SEED,margin:MARGIN,
  stamp:createHash("sha256").update(before).digest("hex"),flags}));
"""


def record():
    result = subprocess.check_output(["node", "--input-type=module"], input=TRACE.encode(), cwd=FRONTEND)
    data = json.loads(result)
    print(len(data["flags"]), "unchanged stone marks in", data["stamp"])
    return (json.dumps(data, indent=2) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    payload = record()
    if args.out:
        args.out.parent.mkdir(exist_ok=True, parents=True)
        args.out.write_bytes(payload)
    else:
        assert SOURCE.read_bytes() == payload
