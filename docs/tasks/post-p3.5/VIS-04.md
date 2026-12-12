# Task VIS-04 · Tideline

## Brief

| Field | Agreement |
| --- | --- |
| Task | VIS-04 · Build the three-piece shore |
| Baseline | `69a9ea808356b145ef6e62a2cb7c25f71c58781e` on main, branch `task/VIS-04-tideline` |
| Selection | Owner selected the coast and harbour from [VIS-01, card 3](https://github.com/Lanchy-ou/Living_World/blob/3da80b6ca9de3539bcc50cbb87d795cdd21d290f/docs/tasks/post-p3.5/VIS-01-proposal.md) |
| Goal | Add a shallow pool, forked rock and kelp to the full desert and wetland kit. Keep the existing shoreline and all earlier views. |
| Lane | B, development only. Reuse the biomes swatches and shared clay unchanged. [Expansion plan §§2–3](../../plans/asset-expansion-plan-v0.1.md). |
| Allowed | `tools/blender/lands/`, `frontend/specimens/clay/lands.{glb,record.json,catalogue.json}`, `frontend/kits-lands.html`, `frontend/src/kits/lands/`, `frontend/tests/kit-lands{.test.mjs,-capture.py}`, this card and `evidence/VIS-04/*.webp`. |
| Excluded | Production assets, Watch, shared renderer and clay, dependencies, engine, specifications, generated types, any new world fact or interaction. |
| Deliverables | Source sculpts, complete GLB and both builder manifests, a board and regression tests, six Blender views per piece, day and night browser sheets and measured limits. |
| Acceptance | Only full sand takes a pool. Check edges from both sides, four rotations, missing and oversized copies, and deterministic placement. Verify every old row and keep kit data out of production. |
| Verification | Build twice with Blender 5.2.5 and compare the final export. Run locked frontend checks, the kit capture script and a production Watch smoke test. |
| Deferred | The coordinator owns independent Gate 2. Owner visual acceptance and any production promotion remain separate. |

## The strand at low water

[![Four thumbprint pools along the beach, with red stacks and green kelp.](evidence/VIS-04/tideline.webp)](evidence/VIS-04/tideline.webp)

Open [the lands page](../../../frontend/kits-lands.html) on the Vite dev server
at `/kits-lands.html?landform=coast`. Select **Dense repeat** for the seam
and density check. **Desert** and **Wetland** retain their original sheets.

The pool takes the place of one existing interior sand swatch. Its rim rises
above the sand at Close and Mid. At Map only the coloured dip remains.
The stacks keep their split tips and a dark base band as the salt beads
disappear. The kelp reads as a fan around a light knot.

### The three exports

Each name opens a Blender plate with the actual Close, Mid and Map meshes.
The upper row shows a three-quarter view and the lower row looks straight
down. The orthographic heights are 6.5, 15 and 56 tiles. The Map inset enlarges
the same pixels four times. The larger image at left is an extra detail view.
Counts come from the [catalogue](../../../frontend/specimens/clay/lands.catalogue.json)
and were recounted from the GLB indices.

| Piece | Near / Mid / Map | Ceiling | Placement |
| --- | ---: | ---: | --- |
| [Thumbprint pool](evidence/VIS-04/plate-cover-tidepool-a.webp) · `cover_tidepool_a` | 392 / 112 / 24 | 400 / 120 / 24 | Four sand neighbours around the corner |
| [Split stack](evidence/VIS-04/plate-seastack-a.webp) · `seastack_a` | 2,756 / 718 / 40 | 3,000 / 800 / 45 | Scatter on sand |
| [Ribbon kelp](evidence/VIS-04/plate-kelp-a.webp) · `kelp_a` | 2,941 / 719 / 40 | 3,000 / 800 / 45 | Scatter on sand |

### Browser observations

Sheets open at full resolution. Each cell pairs the largest triangle count,
including the shadow redraw, with the lower of the two observed day and night
frame rates in fps. Chrome ran on Intel Iris Xe, 1600 × 1000, DPR 1. Each
observation covered 240 frame intervals on the static board. The standard
limits are 400,000 triangles and at least 60 fps.

| 16 × 16 board | Close | Mid | Map |
| --- | ---: | ---: | ---: |
| [Shore · seed 89](evidence/VIS-04/coast_map.webp) | 309,909 / 162.3 | 83,947 / 132.0 | 8,578 / 165.0 |
| [Dense repeat · seed 89](evidence/VIS-04/coast_repeat.webp) | 391,185 / 161.7 | 97,491 / 152.9 | 9,114 / 165.0 |
| [Wetland meets grass · seed 2](evidence/VIS-04/wetland_meet.webp) | 360,525 / 165.0 | 175,465 / 165.0 | 40,788 / 165.0 |

The first board has four pools, eight stacks and 22 kelp clumps with 17 groups
of the first kit's stones. Dense repeat has 12 pools, 12 stacks and 36 kelp
clumps. Its Close frame rises from 252,237 to 391,185 triangles on a shadow
refresh. Only 8,815 triangles remain in that frame. These measurements apply
to static specimens. They do not measure Watch playback or a populated island.

## Handoff

### What changed

The complete lands library now has 474 catalogue entries and 1,422 distance
nodes. The [record](../../../frontend/specimens/clay/lands.record.json) totals
310,276 triangles across the whole library. The board instances only the
pieces it needs. The new layout, kit controls, sculpt, catalogue, tests and
[reproduction notes](../../../tools/blender/lands/README.md) stay within the
development kit. The three pieces remain decorative.

### Commands and results

All final checks below exited 0. Work ran in `F:\p35-w1\vis04\Living_World`
with `DEEPSEEK_API_KEY` unset and `LIVING_WORLD_TMP=F:\li-tmp`. Here
`$s` denotes `F:\li-tmp\VIS-04-tideline`, `$blender` is
`E:\Tools\blender-5.2.5-windows-x64\blender.exe` and `$chrome` is
`C:\Program Files\Google\Chrome\Application\chrome.exe`.

- Ran `python tools/blender/lands/build.py --blender $blender --out <dir>`
  for `$s/first`, `$s/second`, then `frontend/specimens/clay`. All three
  files compared byte for byte across all three exports. GLB SHA-256
  `28a8cc4c9206224fb71caa7a62dd6e4a093e65c05b0a6ab55554c91eadbf27cd`.
  A separate `--only tidepool,seastack,kelp` build wrote just a scratch GLB.
- `python tools/blender/lands/test_build.py -v` passed 2 tests. The host
  accepted the nine boundary counts, rejected each synthetic limit plus
  one and caught an absent Map mesh in a partial build. No actual sculpt
  was refused. No budget was adjusted.
- The temporary check `python $s/verify.py lands first second` compared the
  recorded SHA, GLB indices, bounds and attributes with the catalogue.
  All 471 previous rows and all 1,413 old node transforms, index and vertex
  streams matched the main baseline. The single material is unchanged.
  All six new scatter meshes touch Y = 0. The pool uses the original sand
  border and deliberately dips below it. `node $s/compare.mjs lands`
  matched 32 earlier layout outputs, including both 256 × 256 stress fields,
  and repeated both seed 89 layouts exactly.
- `pnpm --dir frontend install --frozen-lockfile --offline` and the same
  prefix with `lint`, `typecheck`, `build`, `run test:schema` and `run test`
  passed. Schema checks passed 17 + 3 + 4. The full suite passed 304/304,
  including 16 lands tests. Checks include four pool rotations on both
  sides of a shore at three distances. Lint reported five existing generated
  file warnings. Vite reported its existing chunk size warning.
- Blender 5.2.5 LTS ran `--background --factory-startup --python-exit-code 1
  --python $s/bench.py -- $s/first/lands.glb cover_tidepool_a seastack_a kelp_a`.
  `python $s/plates.py plates` assembled the 18 views and three details.
  On the local Vite server at port 5314, ran
  `python frontend/tests/kit-lands-capture.py --url http://127.0.0.1:5314 --chrome $chrome --out $s/capture --measure --quality 81`
  with `--landforms coast --sheets map repeat` and
  `--landforms wetland --sheets meet`. All 18 day and night observations
  met both targets. The seven WebPs above are each under 600,000 bytes.
- `python $s/controls.py lands` exercised the real menu, views, lighting
  and distance controls in Chrome. `python $s/watch-check.py` scanned
  1,242 production files and loaded `showcase-day1` in Chinese and
  `craft-scripted` in English at tick 1 across all three Watch stops.
  Neither replay requested any kit data. No page or console errors.
  `git diff --cached --check` passed.

### Deviations

None in scope or budget. The negative budget fixtures inject counts into
the builder's own check without changing an exported file. Scratch scripts
and raw measurements remain under `$s`. Only WebP evidence is tracked.

### Open questions

Would a usable pool require water quality and source rules? Should a stack
ever block a tile? Would collectable kelp need a recorded deposit and
depletion states? None of those behaviours is part of this card.

### Required fields

1. `base_commit` / `result_commit` — `69a9ea808356b145ef6e62a2cb7c25f71c58781e` /
   `c969a97d4fc3cc4d959c07022ca6d0e760bcf9a1`. The next commit adds this handoff.
2. `status` — `READY_FOR_REVIEW`. Independent Gate 2 belongs to the coordinator.
3. `scope_changed` — No. The owner selected VIS-04 and VIS-07, each on its own branch.
4. `human_interventions` — 0 during implementation after card selection.
5. `rework_rounds` — 0 external review rounds.
6. `verification` — Gate 1 passed as above, including 304 frontend and 2 builder
   tests. `NOT_RUN` for backend and contract jobs on this frontend and asset
   card, PR CI, independent Gate 2 and owner acceptance. No paid calls.
7. `open_questions` — Visual acceptance and the three potential world
   interactions above. No production promotion, PR or merge.

## Gate 2 review (Claude Opus, independent reviewer, 2026-12-12)

**Verdict: PASS.** Reviewed `0fe2640` (implementation `c969a97`) against main `69a9ea8`.
The reviewer did not write this work.

| Command (review worktree at `0fe2640`) | Exit | Result |
| --- | --- | --- |
| `pnpm --dir frontend install --frozen-lockfile` | 0 | |
| `lint` / `typecheck` / `build` | 0 / 0 / 0 | the 5 known generated-file warnings; no kit names in `dist/` |
| `run test:schema` / `run test` | 0 / 0 | 17 + 3 + 4; 304/304 (16 lands tests, 3 new) |
| `python tools/blender/lands/test_build.py -v` | 0 | 2 tests |

- Scope: 23 files, all in the card's allowed list; nothing in production, renderer,
  backend, specs, generated files or the lockfile; no `runs/` files or secrets.
- Independent comparison with main's `lands.glb`: all 1,413 old nodes byte-identical
  (transforms, indices, attribute streams, the one shared material); exactly 9 new nodes.
- Budgets from the GLB indices: `cover_tidepool_a` 392/112/24 (ground 400/120/24),
  `seastack_a` 2,756/718/40 and `kelp_a` 2,941/719/40 (scatter 3,000/800/45). Record
  total 310,276 is correct; the GLB SHA-256 matches the record.
- Pieces carry no node transforms, rest at Y = 0, pool anchored at the tile corner;
  placement seeded through `noise()`, no `Math.random`.
- Mutation checks: removing the sand check in `pressPool` and moving a pool onto a beach
  edge each fail one kit test; restored and clean.

Nits (not blocking): the page's coast view list is not covered by a node test
(`frontend/src/kits/lands/main.ts:19-22`, the same gap ART-08 had); `pressPool` silently
skips a non-sand corner (`coast.ts:30`, tested); the capture script's `--stops` skip also
applies to the desert and wetland sheets; the pool profiles key on literal resolutions
14, 7 and 3 (`tools/blender/lands/coast.py:31-41`).
