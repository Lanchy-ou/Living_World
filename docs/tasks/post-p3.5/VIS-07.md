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

## Handoff

### What changed

The village kit has 43 entries and 129 mesh nodes. The
[record](../../../frontend/specimens/clay/village.record.json) counts
112,191 triangles across the library. Two new street pieces share the
kit's clay, pigment and glaze. The harbour uses one instanced batch per
piece type, even for the paired sections on the small board. Neither
piece defines a crossing, an entrance, a resource or a resident action.

### Commands and results

The following final checks exited 0 in `F:\p35-w1\vis07\Living_World`.
`DEEPSEEK_API_KEY` was unset and `LIVING_WORLD_TMP=F:\li-tmp`. Here
`$s` denotes `F:\li-tmp\VIS-07-float-line`, `$blender` is
`E:\Tools\blender-5.2.5-windows-x64\blender.exe` and `$chrome` is
`C:\Program Files\Google\Chrome\Application\chrome.exe`.

- `python tools/blender/village/build.py --blender $blender --out <dir>`
  ran with `$s/first`, `$s/second`, then `frontend/specimens/clay`.
  Each of the three output files matched byte for byte across these builds.
  The final GLB SHA-256 is
  `35c4ea070479efe53516c8e7daeb8306d83bb837ebe7a5e9f4ab4852078fdc20`.
- The scratch comparison `python $s/verify.py village first second`
  checked the records, GLB indices and attributes against the catalogue.
  All 41 earlier rows, all 123 old mesh nodes with transforms, index and
  vertex streams, and the single material matched the baseline.
  `python $s/join-check.py` measured the deck sections, Map net and Hana.
  `node $s/compare.mjs village` matched 22 original layout outputs, including
  the seed 1, 9, 89 and 1024 village scenes, the market and all crossings.
  All 24 outputs including both new boards repeated exactly.
- Blender 5.2.5 LTS ran `--background --factory-startup --python-exit-code 1
  --python $s/bench.py -- $s/first/village.glb quay_pier net_rack`.
  The same command with `$s/joint.py` and `quay_pier` instanced the same
  geometry twice at two-tile spacing. `python $s/plates.py plates` and
  `python $s/pair-plate.py join` assembled the WebP plates.
- `pnpm --dir frontend install --frozen-lockfile --offline`, then the
  same prefix with `lint`, `typecheck`, `build`, `run test:schema` and
  `run test`, all passed. Schema checks passed 17 + 3 + 4. The full suite
  passed 305/305, including all 15 village tests. The latter also passed
  separately with `node --test frontend/tests/kit-village.test.mjs`.
  Coverage includes all four quarter turns at all stops, the deck end
  profiles, grounding, the weighted hem beside Hana, density and existing
  sets. Lint reported five existing warnings in generated files. Vite
  reported its existing chunk size warning.
- On the local Vite server, ran
  `python frontend/tests/kit-village-capture.py --url http://127.0.0.1:5317 --chrome $chrome --out $s/captures --only quay quay_repeat --measure --quality 74`.
  The first dense WebP exceeded 600,000 bytes. After widening the row to fit the enlarged Map view, the same script with
  `--out $s/repeat --only quay_repeat --quality 60` produced the 550,730-byte
  sheet. All seven WebPs are under 600,000 bytes. Timing uses the original
  run. `python $s/metrics.py captures` checked the adapter, viewport,
  240 rendered frames per observation, instance counts, per-mesh counts,
  shadow peaks and fps against the targets for all 12 observations.
- `python $s/controls.py village quay` tested the village menu, harbour,
  camera, night, Map and return to the original village in Chrome.
  `python $s/watch-check.py` scanned the production output and loaded
  `showcase-day1` in Chinese and `craft-scripted` in English at tick 1
  across all Watch stops. Neither replay requested any kit data. There
  were no page or console errors. `python $s/dist-check.py` compared
  the 1,242 production files in each of VIS-04 and VIS-07 to the unchanged
  frontend built for VIS-01. All paths and SHA-256 digests matched.
  `git diff --cached --check` passed.

### Deviations

**The first build refused the pier at Mid** with 536 triangles against a
400 limit. Its floats still used the Close tessellation. Giving the Mid
floats fewer segments and bands reduced the complete Mid pier to 356.
The same builder accepted it without any change to the budget. Explicit LF
output for the two JSON files also removes a Windows checkout difference.
All final evidence is from the accepted geometry. Scratch files remain
under `$s`.

### Open questions

Should a future pack ever describe a walkable pier with recorded entrances
or a drying net with item states? Both would need a separate owner decision.
The kit contains only the static art.

### Required fields

1. `base_commit` / `result_commit` — `69a9ea808356b145ef6e62a2cb7c25f71c58781e` /
   `58578af84efb4ad92c29b9f9b9895f12afa046b9`. The next commit adds this handoff.
2. `status` — `READY_FOR_REVIEW`. Independent Gate 2 belongs to the coordinator.
3. `scope_changed` — No. The owner selected the coast and harbour cards.
4. `human_interventions` — 0 during implementation after selection.
5. `rework_rounds` — 0 external review rounds. One rejected Mid sculpt was
   simplified before acceptance by the builder.
6. `verification` — Gate 1 passed as above, including 305 frontend tests and
   24 schema checks. `NOT_RUN` for backend and contract jobs on this frontend
   and asset card, PR CI, independent Gate 2 and owner acceptance. No paid calls.
7. `open_questions` — Visual acceptance and possible future crossing and
   drying rules. No production promotion, PR or merge.

## Gate 2 review (Claude Opus, independent reviewer, 2026-12-12)

**Verdict: PASS.** Reviewed `7f1a74b` (implementation `58578af`) against main `69a9ea8`.
The reviewer did not write this work.

| Command (review worktree at `7f1a74b`) | Exit | Result |
| --- | --- | --- |
| `pnpm --dir frontend install --frozen-lockfile` | 0 | |
| `lint` / `typecheck` / `build` | 0 / 0 / 0 | the 5 existing generated-file warnings; the existing chunk-size warning |
| `run test:schema` / `run test` | 0 / 0 | 17 + 3 + 4; 305/305 |
| `node --test frontend/tests/kit-village.test.mjs` | 0 | 15/15 |

- Scope: 20 files, all in the card's allowed list; nothing in production, renderer,
  backend, specs, generated files or the lockfile; `git diff --check` clean; no secrets.
- Independent comparison with main's `village.glb` and catalogue: all 133 old nodes are
  byte-identical (transforms, children, index and attribute bytes), the material is
  unchanged, all 41 old rows are unchanged and in order, two rows are added.
- New meshes: no transform, minimum Y 0, within x ±1 and z ±0.5; 1,490/356/58
  (`quay_pier`) and 1,386/373/54 (`net_rack`) against the street limit 1,500/400/60.
- `dist/` holds no kit strings after the build; the board uses no `Math.random`; the
  rotation convention matches the renderer's `(x, z, -y)` mapping; WebPs at most
  550,730 bytes.
- Mutation checks: moving a pier by 0.05 tiles fails the join test; removing the rack
  fails the hanging-hem test. Both restored; 15/15 again.

Nits (not blocking): the four-rotation join test turns both sections together, so turns
1–3 add little beyond turn 0 (`kit-village.test.mjs:439-452`); `scene.ts:96` uses a
non-null assertion where `clayMesh` throws a named error; the Mid `net_rack` grounding
snaps every vertex below z 0.04 to 0 (`sculpt.py:88-92`); the capture script writes the
Close day file even without `--measure`.
