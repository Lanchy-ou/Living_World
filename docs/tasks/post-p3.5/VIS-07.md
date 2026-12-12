# Task VIS-07 · Float line

## Brief

| Field | Agreement |
| --- | --- |
| Task | VIS-07 · Join a pier to a drying yard |
| Baseline | `69a9ea808356b145ef6e62a2cb7c25f71c58781e` on main, branch `task/VIS-07-float-line` |
| Selection | Owner selected the coast and harbour from [VIS-01, card 6](https://github.com/Lanchy-ou/Living_World/blob/3da80b6ca9de3539bcc50cbb87d795cdd21d290f/docs/tasks/post-p3.5/VIS-01-proposal.md) |
| Goal | Add two instancable 2 × 1 street pieces to the village kit. Show joined decks and a hanging net beside Hana. Preserve the market and crossings. |
| Lane | B, development only. Reuse the town kit and shared clay unchanged. [Expansion plan §§2–3](../../plans/asset-expansion-plan-v0.1.md). |
| Allowed | `tools/blender/village/`, `frontend/specimens/clay/village.{glb,record.json,catalogue.json}`, `frontend/kits-village.html`, `frontend/src/kits/village/`, `frontend/tests/kit-village{.test.mjs,-capture.py}`, this card and `evidence/VIS-07/*.webp`. |
| Excluded | Production assets, Watch, shared renderer and clay, dependencies, engine, specifications, generated types, any new world fact or interaction. |
| Deliverables | Source sculpts, complete GLB and both builder manifests, a board and regression tests, six Blender views per piece, day and night browser sheets and measured limits. |
| Acceptance | Test end joins and grounding in all four rotations, keep the hanging curve at Map, compare old layouts and repeat the selection. Verify every old row and keep kit data out of production. |
| Verification | Build twice with Blender 5.2.5 and compare the final export. Run locked frontend checks, the kit capture script and a production Watch smoke test. |
| Deferred | The coordinator owns independent Gate 2. Owner visual acceptance and any production promotion remain separate. |

## Float line

[![Hana beside the net on the bank and two sections of the pier over water.](evidence/VIS-07/quay-close.webp)](evidence/VIS-07/quay-close.webp)

Open [the village kit](../../../frontend/kits-village.html) on the Vite
dev server at `/kits-village.html?set=quay`. The red and cream floats run
from the net to the outer edge of the jetty. Hana stands on the bank as a
scale figure. Choose **Float line, dense repeat** for the repetition test.
The original village remains the default.

### The two exports

Each linked Blender plate shows the Close, Mid and Map meshes from a
three-quarter angle and straight down on neutral clay. The orthographic
heights are 6.5, 15 and 56 tiles. Each Map inset enlarges the same pixels
four times. The detail at left is closer than any standard camera stop.
The [catalogue](../../../frontend/specimens/clay/village.catalogue.json)
and the exported indices agree on every count.

| Street piece | Near / Mid / Map | Ceiling | Footprint |
| --- | ---: | ---: | --- |
| [Rope pier](evidence/VIS-07/plate-quay-pier.webp) · `quay_pier` | 1,490 / 356 / 58 | 1,500 / 400 / 60 | 2 × 1 |
| [Drying rack](evidence/VIS-07/plate-net-rack.webp) · `net_rack` | 1,386 / 373 / 54 | 1,500 / 400 / 60 | 2 × 1 |

### The join

[![Two deck sections joined at their ends, with three matching top views of the joint.](evidence/VIS-07/pier-joint.webp)](evidence/VIS-07/pier-joint.webp)

The outer boards have matching ends at x = −1 and +1 tile. The seven inside
boards keep their slight irregularity. Mid uses a continuous grooved surface.
The arrows mark the joint at the same magnification for all three meshes.
The right column is a geometry comparison. Use the kit sheets below to judge
the real viewing distances.

An independent cut through the GLB triangles at 21 positions across the
middle of the deck found a maximum gap and height mismatch of 0.000000
tiles at each stop. The original study left a gap of up to 0.022625 tiles
at Close. All six new meshes have a minimum Y of zero. The weighted net
becomes a solid teal curve at Map, with its centre 0.25 tile below its
two ends. The [resident file](../../../frontend/public/clay/residents.record.json)
contains 13,220 triangles under Hana's full node, below the 15,000 limit.

### Browser observations

The links show the village page by day and night. Each cell pairs the
largest frame triangle count, including a forced shadow update, with the
lower of the two observed average frame rates in fps. The capture script
measured 240 frame intervals in each of the 12 views on Intel Iris Xe,
1600 × 1000, DPR 1. The standard target is at most 400,000 triangles and
at least 60 fps.

| Board | Close | Mid | Map |
| --- | ---: | ---: | ---: |
| [Hana, one rack and two decks](evidence/VIS-07/quay.webp) | 277,573 / 164.3 | 142,337 / 139.4 | 58,742 / 159.7 |
| [Dense repeat · 24 of each](evidence/VIS-07/quay_repeat.webp) | 374,033 / 154.7 | 149,555 / 146.1 | 38,370 / 156.5 |

[The dense Close frame](evidence/VIS-07/quay_repeat-close.webp) shows the
12 × 8 tile test arrangement. The 48 pieces occupy just two instanced
batches. The ordinary frame took 305,009 triangles and the shadow redraw
took 374,033. The dense board omits Hana. Her presence in the small board
accounts for much of its higher cost at Map. These are static kit samples.
