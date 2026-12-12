# Task VIS-10 · Copper Cove

## Brief

| Field | Agreement |
| --- | --- |
| Task | VIS-10 · Bring the coast and harbour together and improve the ground |
| Spec baseline | Main at `69a9ea808356b145ef6e62a2cb7c25f71c58781e` · [asset plan §2–3](../../plans/asset-expansion-plan-v0.1.md) |
| Branch | `task/VIS-10-copper-cove` on `192f58de43b40e4a107104252afa505821c6b153` |
| Dependencies | Lane B · [VIS-04](VIS-04.md) plus [VIS-07](VIS-07.md). The owner requested a larger coastal scene with better ground detail. |
| Goal | Make the landing, two cottages and beacon read as one place. Show the same view with and without the surface work. |
| Allowed | The lands and village sculpt modules, catalogues, READMEs and tests, their six specimen outputs, the two kit layouts and menus, the cove dev entry and styles, kit tests, lands capture script, this card and its WebPs. |
| Excluded | Shared clay and renderer changes, production assets, Watch, dependency changes, replay data, backend, specs and game logic. |
| Deliverables | Six pieces, eleven separately reusable components, a seeded diorama, Blender plates, two kit pages with new selections and browser comparisons. |
| Acceptance | Keep old rows and mesh streams stable. Check grounding, all three distances, piece budgets, day and night, repeatability, the detail toggle, a narrow screen and the last part of Close before Mid. Keep the kits out of the production build. |
| Verification | Repeat both Blender builds, compare records and geometry, run the locked frontend checks, capture in Chrome and inspect production Watch. |
| Deferred | Coordinator review, owner visual acceptance, reuse outside the kit and any world semantics. |

## Visit the cove

[![Two blue roofs, a striped beacon and a forked path to the pier.](evidence/VIS-10/cove-day.webp)](evidence/VIS-10/cove-day.webp)

Start `pnpm --dir frontend dev` in the task checkout. Open
[`/kits-cove.html`](../../../frontend/kits-cove.html). Choose **Cottage path**
or **Shell beach**, then switch **Ground detail** off and on. The camera stays
in place. Drag to pan or use the wheel to zoom. The [night view](evidence/VIS-10/cove-night.webp)
uses the same placement, with warm light at the windows and the top of the tower.
This is a non-replay study. Hana is a scale figure.

### Ground at the same camera position

[![The original lawn on the left and pressed grass and paving on the right.](evidence/VIS-10/ground-garden.webp)](evidence/VIS-10/ground-garden.webp)

[![The same beach before and after adding sand ripples and a damp edge.](evidence/VIS-10/ground-beach.webp)](evidence/VIS-10/ground-beach.webp)

A single seeded 1,728 × 1,728 RGBA texture covers the central 18 × 18 tiles.
It records tool height, pigment, the grass-to-water transition and the path.
The shader uses those values to catch light on combed grass, add fine grit and
shallow ripples, darken the wet edge and press irregular stones into the path.
The marks follow world coordinates across tile edges and soften through mipmaps
as the camera rises. The shore outline, glazed pools and cast shadows still
come from the meshes. The program is local to this board.

With ground detail on, the beach averaged 153.46 fps against 164.99 with it
off. The cottage path averaged 146.11 against 159.67. These are paired Close
day samples on one machine. Both pairs used identical triangle counts,
including the shadow update. The extra shading has a measurable cost.
Restoring the detail reproduced the original detailed frame pixel for pixel.

### Sculpt library

Each linked plate has a detail view and both three-quarter and top views
of the Near, Mid and Map meshes on neutral clay. The triangle counts come
from the [lands catalogue](../../../frontend/specimens/clay/lands.catalogue.json)
and [village catalogue](../../../frontend/specimens/clay/village.catalogue.json),
checked against the GLB indices. Near is called Close in the viewer.

| Blender plate and node | Near / Mid / Map | Use |
| --- | ---: | --- |
| [Harbour light](evidence/VIS-10/plate-harbour-beacon.webp) · `harbour_beacon` | 6,216 / 1,774 / 300 | Building · 2 × 2 |
| [Shore cottage](evidence/VIS-10/plate-shore-cottage.webp) · `shore_cottage` | 5,634 / 1,622 / 146 | Building · 3 × 2 |
| [Beached hull](evidence/VIS-10/plate-beached-hull.webp) · `beached_hull` | 1,354 / 372 / 46 | Street · 2 × 1 |
| [Slate reef](evidence/VIS-10/plate-reef-a.webp) · `reef_a` | 978 / 270 / 36 | Scatter |
| [Marram grass](evidence/VIS-10/plate-marram-a.webp) · `marram_a` | 1,056 / 288 / 32 | Scatter |
| [Shell drift](evidence/VIS-10/plate-shells-a.webp) · `shells_a` | 948 / 258 / 36 | Scatter |
| [Tower foot](evidence/VIS-10/plate-beacon-foot.webp) · `beacon_foot` | 1,232 / 240 / 48 | Beacon module |
| [Arched entrance](evidence/VIS-10/plate-beacon-entry.webp) · `beacon_entry` | 650 / 338 / 28 | Beacon module |
| [Banded shaft](evidence/VIS-10/plate-beacon-shaft.webp) · `beacon_shaft` | 1,428 / 300 / 60 | Beacon module |
| [Gallery](evidence/VIS-10/plate-beacon-gallery.webp) · `beacon_gallery` | 1,336 / 366 / 56 | Beacon module |
| [Lantern](evidence/VIS-10/plate-beacon-lantern.webp) · `beacon_lantern` | 744 / 280 / 48 | Beacon module |
| [Copper canopy](evidence/VIS-10/plate-beacon-cap.webp) · `beacon_cap` | 826 / 250 / 60 | Beacon module |
| [Board window](evidence/VIS-10/plate-wall-board-window.webp) · `wall_board_window` | 516 / 308 / 8 | Town module in village |
| [Short gable](evidence/VIS-10/plate-wall-board-gable-s2.webp) · `wall_board_gable_s2` | 80 / 47 / 3 | Town module in village |
| [Slate roof](evidence/VIS-10/plate-roof-slate-slope-s2.webp) · `roof_slate_slope_s2` | 224 / 134 / 6 | Town module in village |
| [Left verge](evidence/VIS-10/plate-roof-slate-gable-s2-l.webp) · `roof_slate_gable_s2_l` | 308 / 183 / 8 | Town module in village |
| [Right verge](evidence/VIS-10/plate-roof-slate-gable-s2-r.webp) · `roof_slate_gable_s2_r` | 308 / 183 / 8 | Town module in village |

The limits in the same order are 12,000 / 3,000 / 400 for an assembled
building, 1,500 / 400 / 60 per street piece or module and 3,000 / 800 / 45
per scatter. The last five rows expose existing town shapes in the village
kit. They are counted separately from the six new pieces. All 51 additional
meshes meet the ground at Y = 0 and use the kit clay with vertex pigment,
seam occlusion and glaze.

The individual browser sheets show the [harbour](evidence/VIS-10/harbour.webp),
[light](evidence/VIS-10/harbour_beacon.webp), [cottage](evidence/VIS-10/shore_cottage.webp),
[strand](evidence/VIS-10/strand.webp) and [coast scatter](evidence/VIS-10/coast_scatter.webp).

### Joined scene

At seed 89 the 36 × 36 board has 1,369 ground placements with view culling,
29 placements on grass, 33 on sand and 10 in the shallows including two
joined pier sections. Three tide pools, the stacks, kelp, pier and rack
come from the two earlier cards. The night study uses three unshadowed
lights. The resident remains within the 15,000 triangle limit at 13,220.

Chrome used Intel Iris Xe at 1,600 × 1,000, DPR 1. Each day and night
observation covered 240 frame intervals. The last column gives the lower
of the two averages. The standard target is at least 60 fps and at most
400,000 triangles. These samples cover a static kit scene.

| View | Ordinary frame | With shadow update | Lower fps |
| --- | ---: | ---: | ---: |
| [Harbour · Close](evidence/VIS-10/cove-stops.webp) | 185,158 | 313,859 | 118.91 |
| Harbour · Mid | 111,796 | 162,879 | 123.37 |
| Harbour · Map | 40,917 | 56,382 | 164.98 |
| [Shell beach · Close](evidence/VIS-10/cove-beach.webp) | 185,942 | 314,643 | 124.93 |
| [Cottage path · Close](evidence/VIS-10/cove-garden.webp) | 185,550 | 314,251 | 119.63 |
| [Lighthouse · Close](evidence/VIS-10/cove-lantern.webp) | 185,550 | 314,251 | 119.27 |

A separate sweep at a camera height of 10.75 tiles, still using Close
geometry, peaked at 390,691 triangles including shadows. Check this view
again before adding more objects. A larger island or a moving replay needs
its own measurement.

## Handoff

### What changed

The [lands record](../../../frontend/specimens/clay/lands.record.json) now
covers 477 catalogue entries, 1,431 mesh nodes and 314,178 triangles.
The [village record](../../../frontend/specimens/clay/village.record.json)
covers 57 entries, 171 mesh nodes and 140,269 triangles. Those are whole
library totals. The browser table above measures what the scene draws.

The new coastal pieces are a beached hull, two building designs, a slate
reef, marram and shell clusters. Six lighthouse parts and five existing
town shapes are individually available in village. The two kits retain
their own pages. The separate cove page brings them together, adds four
camera presets, daylight and night studies, and a reversible surface pass.
All of this stays in the dev kits.

### Commands and results

These final checks exited 0. The integrated checkout is
`F:\p35-w1\vis10\Living_World`. With `DEEPSEEK_API_KEY` unset and
`LIVING_WORLD_TMP=F:\li-tmp`, the scratch directories under that root
are `VIS-10A-harbour-buildings` (A), `VIS-10B-reef` (B) and
`VIS-10-copper-cove` (C). The Blender and Chrome paths below are
`E:\Tools\blender-5.2.5-windows-x64\blender.exe` and
`C:\Program Files\Google\Chrome\Application\chrome.exe`.

- In isolated kit checkouts, ran
  `python tools/blender/village/build.py --blender $blender --out <dir>`
  for A and `python tools/blender/lands/build.py --blender $blender --out <dir>`
  for B. Each kit produced two scratch builds in `first` and `second`
  and a final export under `frontend/specimens/clay`. The integrated
  checkout received the sculpt sources and the builder outputs together.
- From the integrated checkout, ran
  `python $C/verify.py village ../VIS-10A-harbour-buildings/first ../VIS-10A-harbour-buildings/second`
  and `python $C/verify.py lands ../VIS-10B-reef/first ../VIS-10B-reef/second`.
  All three copies of each GLB, record and catalogue matched byte for byte.
  The comparison with the stacked baseline preserved 517 original rows,
  both materials and all 1,551 previous mesh transforms, vertex and index
  streams. The new meshes passed the attribute, contact and budget checks.
  The SHA-256 digests are
  `10028d8ef1fae0597e6c2af860f79d043cc13b5d5aa453e438097b72c2dc2b2c`
  for lands and
  `7f292536885d4c8c6a88c7960ba5fd11c336d9babe0e32d557e8dcd28cb10914`
  for village.
- Blender 5.2.5 LTS ran
  `--background --factory-startup --threads 5 --python-exit-code 1 --python <scratch>/bench.py -- <scratch>/first/<kit>.glb <nodes>`
  in A and B. Cycles rendered 102 distance views and 17 close studies.
  `python <scratch>/plates.py plates` assembled the plates.
  `python tools/blender/lands/test_build.py -v` passed 2/2 tests,
  including the synthetic over-budget and missing-copy cases. The
  builder rejected no real VIS-10 piece.
- Ran `pnpm --dir frontend install --offline --frozen-lockfile`, then
  `pnpm --dir frontend run` with each of `lint`, `typecheck`, `build`,
  `test:schema` and `test`. The integrated run passed 17 + 3 + 4 schema
  checks and 317/317 tests with zero skipped, including four cove tests.
  The two isolated runs passed 309/309 in A and 305/305 in B. Lint still
  reports five generated-file warnings and Vite reports its existing
  large-chunk warning.
- Ran the following Chrome captures against local Vite servers.
  `python frontend/tests/kit-village-capture.py --chrome $chrome --url http://127.0.0.1:5326 --out $A/captures --only harbour harbour_beacon shore_cottage strand --quality 80`,
  `python frontend/tests/kit-lands-capture.py --chrome $chrome --url http://127.0.0.1:5324 --out $B/capture --landforms coast --sheets scatter --measure --quality 81`
  and `python frontend/tests/kit-lands-capture.py --chrome $chrome --url http://127.0.0.1:5339 --out $C/measured --quality 86 --cove --measure`.
  The last command produced the paired ground views and timings above.
  `python $C/links.py VIS-10` checked the local links and decoded all 30
  WebPs. The set totals 2,865,072 bytes with each file below 600,000.
- `python $C/controls.py` checked the real controls, one canvas, HTTP and
  console errors, and a 390 × 844 viewport without overflow.
  `python $C/wheel.py` checked six pans just before the detail switch.
  `node $C/portable.mjs` built a local single-file preview under C.
  `python $C/offline.py` used it in offline Chrome, switching the ground,
  beach, night and Map with no external requests or errors. The preview
  and helper scripts stay in scratch.
- `python $C/watch-check.py` opened the production build at tick 1 in
  Chinese for `showcase-day1` and English for `craft-scripted` across all
  three Watch distances. There were no errors or requests for kit files.
  `python $C/dist-check.py` matched all 1,242 production output paths and
  hashes against the unchanged frontend built for VIS-01.
  `git diff --cached --check` and `git diff --check 192f58d HEAD` passed.

### Deviations

The two selected kits were still on separate branches. This branch starts
with VIS-04 at `0fe2640` and carries the two VIS-07 commits by cherry-pick
with source references. Review the new work from `192f58d`. The coordinator
will need to account for those dependencies if the earlier cards land first.

The first simplified Mid beacon lost its stripes. An authored Mid shaft
preserves them within budget. The path spacing and rack position were
adjusted after inspecting the close views. A ground test initially sampled
the transition at the edge of the sand. Its sample now sits inside the
sand. The final browser capture also includes the dev page icon fix.

### Open questions

- Should the beacon ever have a recorded light state or the cottages
  provide shelter? Either would need a structure definition and recorded
  state. The separate tower and cottage modules inherit that decision.
- Should the hull have salvage, the reef affect passage, or the grass
  and shells be collectible? Each use would need an owner-approved pack
  entry and rules for its effects. All four are decorative here.
- Should the ground treatment extend to other terrain? A larger board
  needs its own memory and performance check. A navigable road would
  need a recorded path. The current path is painted into the clay.

### Required fields

1. `base_commit` / `result_commit` — `192f58de43b40e4a107104252afa505821c6b153` /
   `543c81ded02fc2c55ccd90abb1b91ca4e54f34ae`. The next commit adds this handoff.
2. `status` — `READY_FOR_REVIEW`. Independent Gate 2 stays with the coordinator.
3. `scope_changed` — No change after the owner requested the larger coastal
   settlement and ground treatment following VIS-04 and VIS-07.
4. `human_interventions` — 0 after that selection.
5. `rework_rounds` — 0 external review rounds. Internal visual refinements
   are listed above.
6. `verification` — Gate 1 passed with the above measurements, 317 frontend
   tests, 24 schema checks and 2 builder tests. `NOT_RUN` for backend and
   contract jobs on this asset and frontend card, PR CI, independent Gate 2
   and owner acceptance. No paid calls.
7. `open_questions` — Visual acceptance, wider reuse of the ground and any
   future recorded semantics. No production promotion, PR or merge.

## Gate 2 review (Claude Opus, independent reviewer, 2026-12-12)

**Verdict: PASS.** Reviewed `7e11525`: the coordinator's merge of main `98e6808` (with
VIS-01, VIS-04 and VIS-07) into the executor's result `2beedf3`. VIS-10 carried copies of
the VIS-04 and VIS-07 patches with identical patch ids, so its side of every conflicted code
and generated file was kept; the VIS-07 card took main's version. The reviewer did not
write this work.

| Command (review worktree at `7e11525`) | Exit | Result |
| --- | --- | --- |
| `pnpm --dir frontend install --frozen-lockfile` | 0 | |
| `lint` / `typecheck` / `build` | 0 / 0 / 0 | existing chunk-size warning; no kit names or kit GLBs in `dist/` |
| `run test:schema` / `run test` | 0 / 0 | 17 + 3 + 4; 317/317 (VIS-04, VIS-07 and VIS-10 tests included) |
| `python tools/blender/lands/test_build.py -v` | 0 | 2/2 |

- Scope: 63 files, all in the card's allowed list; nothing in production, `render3d/`,
  backend, specs, generated types or the lockfile; the VIS-01/04/07 cards equal main.
- Merge correctness, scripted against main: all 1,422 lands nodes and all 139 village nodes
  byte-equal; all 474 lands rows and 43 village rows unchanged and in order; 9 new lands
  nodes and 44 new village nodes; record SHA-256 values match the GLBs; triangle totals
  314,178 (lands) and 140,269 (village) match the index sums.
- Budgets met at every copy (largest: `harbour_beacon` 6,216/1,774/300, `shore_cottage`
  5,634/1,622/146), minimum Y 0, `_mid`/`_map` present.
- The ground-detail shader patches only the page's own instance of `clayMaterial()`;
  `render3d/` is untouched. Seeded noise, no `Math.random`. 30 WebPs, largest 252 KB;
  two viewed and confirmed as real captures.
- Mutation check: moving the second pier from x 14.22 to 14.5 fails the cove join test.

Nits (not blocking): `coveSurface.ts:407-467` injects GLSL that relies on private names in
the production clay shader (`material.ts:194-196`) with no automated test, so a rename
would break the dev page silently; `cove.ts:111` reads `?seed=` without a check (NaN on a
non-number); VIS-10 relaxed the VIS-04 row test (`kit-lands.test.mjs:391-397`) but pins the
full 474-row baseline hash instead.
