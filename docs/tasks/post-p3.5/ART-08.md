# Task ART-08: Landform kit, round 2 (desert and wetland)

Second landform round of the [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md).
On 2026-12-10 the owner asked for more asset-library work running in parallel, which opens
the later rounds the plan §4 kept waiting. It runs beside [ART-09](ART-09.md) (town kit
round 2), which owns other files.

Round 1 ([ART-05](ART-05.md)) built the temperate and snow landforms in `tools/blender/biomes/`.
Two files depend on its exact output: Watch's `island.glb` ([FE-07](FE-07.md)) and the
generated map demo ([MAP-01](MAP-01.md)). So this round is a new specimen family, `lands`, and
leaves the biomes family and its files byte for byte as they are.

## Brief

```text
Task ID / title: ART-08 — Landform kit, round 2: desert and wetland
Spec baseline (commit SHA): 4d03632 (main after FE-07, #102).
Executor: Claude Code session on Claude Fable 5.2 (look work).
  Gate 2: Claude Code (coordinator). Gate 3: the owner looks at the sheets.
Goal: a clay landform kit for desert and wetland, in the same style, tile grid, budgets
  and file shape as ART-05, seen on a dev-only kit page.
  Sources: asset-expansion-plan-v0.1 (all of it, §3 budgets including the owner's Map
  scatter limits); ART-05's card, Handoff and kit (tools/blender/biomes/**,
  frontend/src/kits/biomes/**), which this kit imports read-only for the clay, light rig,
  stage, ground border rule (`ground.py`) and catalogue shape; frontend-design-v0.2 §3.2
  and §3.3; tools/blender/README.md.
  1. Ground covers, one-tile swatch families with variants:
     - desert: dune sand (a desert sand distinct from ART-05's beach sand), hardpan
       (cracked dry earth), gravel plain, salt flat, oasis water;
     - wetland: marsh grass, mud, bog pool (dark water), peat, reed bed.
     Edges, so that neighbours read as one ground: the pairs inside each landform, plus
     the links to round 1 a map would need: dune sand to beach sand and to temperate
     grass, hardpan to bare earth, oasis water and bog pool to river water and river
     bank, marsh grass to temperate grass and to forest floor, mud to river bank. Use
     ART-05's border rule so a lands edge meets a biomes piece without a seam. Give the
     pigment values for each cover too, as ART-05 did.
  2. Scatter, at least three seeded variants each, trees in two sizes:
     - desert: date palm, dry shrub, succulent clump, desert boulder (wind-worn), small
       stones, dead bush, dune grass tuft;
     - wetland: willow, alder, cattail clump, tussock, lily pads (on water), stump, fallen
       branch, sedge.
     Nothing that reads as an animal, a resource the world does not have, or a building.
  3. Distance detail: Close, `_mid` and `_map` meshes for every piece within plan §3;
     identical pieces share one mesh and material; the catalogue says which are
     instancable.
  4. Files: `tools/blender/lands/**` builds `frontend/specimens/clay/lands.glb`,
     `lands.record.json` (the five standard fields only) and `lands.catalogue.json` (one
     row per piece: node, cover or scatter kind, landform, variant, footprint, triangles
     per stop, instancable), with ART-05's row shape so a later map generator can read
     both catalogues alike. `tools/blender/build.py` already lists `lands` as a specimen
     family (the card commit).
  5. Kit page: `frontend/kits-lands.html` with `frontend/src/kits/lands/**`: every piece
     alone at the three stops by day and night; a 16 x 16 sample map per landform from a
     seeded layout, plus one 16 x 16 sample where each landform meets temperate land (so
     the cross-kit edges show), with a resident from residents.glb for scale; a stress page
     as ART-05's (256 x 256 at stated densities, triangles and median frame time per stop).
Non-goals: any change to `tools/blender/biomes/**` or `frontend/specimens/clay/biomes.*`
  (they must stay byte-identical); Watch, Debug, the gallery, render3d, the MAP-01 page
  and its tests; world, content, backend; relief; animals; weather; town pieces (ART-09).
Allowed files:
  - `tools/blender/lands/**`;
  - `frontend/specimens/clay/lands.{glb,record.json,catalogue.json}` (built only);
  - `frontend/kits-lands.html`, `frontend/src/kits/lands/**`;
  - `frontend/tests/kit-lands.test.mjs` and capture scripts beside it;
  - `frontend/tests/kit-biomes.test.mjs`: only a one-line exemption for `src/kits/lands/` in
    its no-kit-names scan, if the lands page imports biomes kit code (as MAP-01 did);
  - `docs/tasks/post-p3.5/ART-08.md`, new `docs/tasks/post-p3.5/evidence/ART-08/**`.
  Read-only: everything else. ART-09 edits `tools/blender/village/**`,
  `frontend/src/kits/village/**` and `kit-town.test.mjs` at the same time.
  No new dependencies; no third-party models, textures or generation services.
Acceptance:
  1. Every piece has a catalogue row and a kit-page view; a reviewer names each cover and
     scatter kind from the Mid sheet without labels; the samples read as desert and
     wetland with no tile seams at Mid, including against temperate land.
  2. Budgets: the test checks every catalogue row against plan §3; the stress page reports
     per stop; proposals if a stop cannot hold (the owner decides).
  3. Negative: `biomes.glb`, `island.glb` and every other committed GLB are unchanged; the
     production build has no lands page or file; no module outside `src/kits/lands/` names
     the lands files (test).
  4. Determinism: two Blender 5.2.5 builds give the committed SHA-256; record and catalogue
     match the build.
  5. Day and Night sheets at Close, Mid and Map under `evidence/ART-08/`.
  6. All AGENTS.md frontend checks pass; backend and contract untouched.
Verification: `tools/blender/lands/build.py` twice into fresh directories with
  `E:\Tools\blender-5.2.5-windows-x64\blender.exe`; the frontend commands of AGENTS.md.
```

## Working rules

- Commit on `task/ART-08-lands-kit` and push after every working step. Do not open a PR
  or merge.
- Checkpoint: after the first Mid sheet of each landform's covers and scatter, tell the
  coordinator, who shows it to the owner. Stop there until the reply.
- Never hand-edit generated files; rebuild them. Code, comments and docs in English.
- When done, append a Handoff with the seven required fields, and tell the coordinator.

## Handoff

### Checkpoint and what was done for it

Checkpoint 1 (`9b1d872`, 2026-12-10): the first Mid sheets of covers and scatter of both
landforms. The owner approved the direction through the coordinator the same day and
asked to fix the four weak points the executor had named, then finish without another
checkpoint. `fixes_before_after.webp` shows each before (the checkpoint build) and after.

1. **Hardpan** was pale and nearly the colour of the sheet table. It is now a darker,
   redder baked clay (`#A86B4A`, against dune `#D49A5B`) in larger plates with dark cracks.
   The ground sheet cannot hold a line much thinner than a cell, and the first kit's rule
   fades such a line on the coarse Mid and Map sheets. Hardpan keeps more of its cracks
   at Mid (`fade=0.25` in `ground.py`); at Map they fade as in the first kit, since there
   a strong crack only printed as a grid of dots.
2. **Dry shrub** read as a cactus clump (one soft mass). It is now five or six thin
   grey-brown stems forking from the sand, each tip with a small grey-green leaf tuft,
   the sand showing between; variant `c` has yellow flowers painted on its tufts.
3. **Desert boulder** read as a loaf. It is now stacked sandstone beds with straight
   sides (five or six faces, three points a side so the faces stay flat under smooth
   shading), square ledges where the beds are hard, cut-back soft beds, the deepest at the
   foot, a flat top, longest along the wind, and a sand drift in its lee. Two variants have
   a lower broken block beside the main one; the third stands taller.
4. **Willow** read as a striped lampshade. It now has a leaning trunk, an uneven crown of
   four or five lobes, and six or seven clumps of trailing strands of uneven length with
   gaps between them, where the trunk shows. Each clump is two-sided, so a gap shows the
   inside of the clumps behind it, not nothing.

All four stay within their budgets (see the table below).

### What changed

All inside the card's allowed files; base `e16aa7a`.

- `tools/blender/lands/` (new family): `catalogue.py`, `ground.py`, `scatter.py`,
  `sculpt.py`, `build.py`, `README.md`. The first kit's `catalogue.py`, `ground.py` and
  `scatter.py` and the props clay kit are loaded read-only.
- `frontend/specimens/clay/lands.glb`, `lands.record.json`, `lands.catalogue.json` (built
  by the scripts only, LF line endings).
- `frontend/kits-lands.html`, `frontend/src/kits/lands/{layout,stage,main}.ts`.
- `frontend/tests/kit-lands.test.mjs` (13 tests), `frontend/tests/kit-lands-capture.py`.
- `frontend/tests/kit-biomes.test.mjs`: one added line, the exemption for
  `src/kits/lands/` in its no-kit-names scan (the lands page imports the first kit's
  layout and stage).
- `docs/tasks/post-p3.5/ART-08.md`, `docs/tasks/post-p3.5/evidence/ART-08/`.

`tools/blender/biomes/**` and `frontend/specimens/clay/biomes.*` are untouched;
`git diff --stat e16aa7a..HEAD -- '*.glb'` lists `lands.glb` only.

The kit (`lands.glb`: 10,291,488 bytes, 302,534 triangles over the three stops, 471
pieces, SHA-256 `366b17ac7faefbaa9699f7bb31e51d0856c20db2034d2a6784eacb53ed28c3ca`):

| Group | Pieces | Close | Mid | Map |
| --- | --- | --- | --- | --- |
| Cover swatches: 10 covers x 3 variants | 30 | 392 | 98 | 18 |
| Edge pieces: 30 pairs x 13 | 390 | 392 | 98 | 18 |
| Date palm (3 large, 2 small; tree line) | 5 | 1,231 to 2,799 | 664 to 720 | 58 to 60 |
| Dry shrub | 3 | 1,050 to 1,260 | 566 to 680 | 25 to 30 |
| Succulent clump | 3 | 1,286 to 1,466 | 692 to 720 | 27 to 31 |
| Desert boulder | 3 | 556 to 996 | 298 to 536 | 37 to 38 |
| Small stones | 3 | 520 to 728 | 280 to 392 | 26 to 28 |
| Dead bush | 3 | 546 to 1,092 | 294 to 588 | 21 to 42 |
| Dune grass tuft | 3 | 797 to 1,013 | 429 to 545 | 17 to 23 |
| Willow (3 large, 2 small; tree line) | 5 | 1,658 to 1,884 | 719 to 720 | 59 to 60 |
| Alder (3 large, 2 small; tree line) | 5 | 1,650 to 2,126 | 719 to 720 | 60 to 61 |
| Cattail clump | 3 | 768 to 958 | 411 to 511 | 18 to 23 |
| Tussock | 3 | 1,244 to 1,388 | 670 to 720 | 31 to 35 |
| Lily pads (on bog water) | 3 | 744 to 1,068 | 400 to 576 | 24 to 28 |
| Stump | 3 | 380 to 476 | 204 to 256 | 37 to 38 |
| Fallen branch | 3 | 190 to 456 | 102 to 244 | 17 to 25 |
| Sedge | 3 | 1,040 to 1,162 | 560 to 626 | 24 to 27 |

Budgets (plan §3, written out in the test): ground 400 / 120 / 24; scatter 3,000 / 800 /
45; a tree with a crown 3,000 / 800 / 70. The build refuses a piece over budget; the test
checks every row.

- Pairs with edge pieces: all ten pairs inside each landform, and the card's ten links to
  the first kit: dune–beach sand, dune–grass, hardpan–bare earth, oasis–river water,
  oasis–river bank, bog–river water, bog–river bank, marsh–grass, marsh–forest floor,
  mud–river bank. A linked cover of the first kit uses the first kit's look and clay, so
  its borders are the first kit's; a test compares the borders of every piece of both
  GLBs at every stop.
- The catalogue rows have ART-05's shape (a test compares the keys), and the catalogue
  lists the plain clay of every cover:

| Cover | Landform | Pigment | Level (tiles) | Glaze |
| --- | --- | --- | --- | --- |
| dune sand | desert | `#D49A5B` (beach sand is `#E2C99F`) | 0.006 | 0 |
| hardpan | desert | `#A86B4A` | -0.002 | 0 |
| gravel plain | desert | `#857A6E` | 0.002 | 0 |
| salt flat | desert | `#EEE8DC` | -0.006 | 0.15 |
| oasis water | desert | `#2C9A86` | -0.06 | 1 |
| marsh grass | wetland | `#5F7D44` | -0.008 | 0 |
| mud | wetland | `#54422F` | -0.022 | 0.3 |
| bog pool | wetland | `#2D3329` | -0.065 | 1 |
| peat | wetland | `#4E3527` | -0.006 | 0 |
| reed bed | wetland | `#A99560` | -0.014 | 0 |

- Kit page (`/kits-lands.html`, dev server only): every piece alone (`cover`, `edge`,
  `scatter`), every pair's edge cases (`edges`, links drawn with the first kit's pieces),
  the 16 x 16 samples (`map`, desert and wetland seed 4), the 16 x 16 samples where each
  landform meets temperate land (`meet`, seed 2), each with a resident from
  `residents.glb`, and the stress field (`stress`), at Close, Mid and Map, by day and at
  night. The samples hold every cover and scatter kind of their landform (test); the meet
  samples hold every link of the card for every seed tried (test, seeds 1 to 12).

### Stress page

`/kits-lands.html?view=stress`: a 256 x 256 tile field per landform from the seeded layout
(seed 7): 66,049 ground pieces and the scatter the stated densities give (`DENSITY`,
`PALMS` in `layout.ts`). As in ART-05, every node is one instanced mesh with the one clay
material, and a frame draws only the pieces in view.

Machine: Intel Iris Xe Graphics (`ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x000046A6)
Direct3D11)`), Chrome headless with `--force_low_power_gpu`, canvas 1600 x 1000, median
time between frames over 240 frames. The Map stop is 56 tiles tall; Field is the whole
field in view.

| Landform | Stop | Triangles | Draw calls | Median frame | Frames per second |
| --- | --- | --- | --- | --- | --- |
| desert | Field | 1,844,751 | 101 | 18.3 ms | 55 |
| desert | Map | 215,732 | 94 | 12.2 ms | 82 |
| desert | Mid | 172,003 | 72 | 12.1 ms | 83 |
| desert | Close | 155,794 | 55 | 12.1 ms | 83 |
| wetland | Field | 1,874,409 | 108 | 18.1 ms | 55 |
| wetland | Map | 216,689 | 106 | 6.1 ms | 164 |
| wetland | Mid | 181,528 | 85 | 18.1 ms | 55 |
| wetland | Close | 112,795 | 45 | 6.1 ms | 164 |

- Close, Mid and Map hold the island budget of 400,000 triangles in both landforms, with
  room to spare (at most 217,000), and every stop runs above 30 frames per second.
- The frame times are ticks of about 6.1 ms (the fastest frame this headless Chrome hands
  out) and their multiples. Another session ran a GPU capture on the same machine during
  this one, so some stops came out at two or three ticks; the page's own time to cull and
  issue a frame was 0.6 to 0.9 ms at every stop. Read the frames per second as a floor.
- Field is over the budget (1.8 and 1.9 million triangles), as in ART-05: a whole 256 x
  256 map in view is a view the present island never has (ART-05 open question 2).
- Densities: the desert field has 0.065 trees and 0.288 scatter a tile (18,861 pieces),
  the wetland field 0.054 and 0.332 (21,779 pieces). Both are lighter than ART-05's
  temperate field (0.366 trees a tile), so no stop is near its limit; no budget proposal.
- The 16 x 16 samples draw 215,071 / 82,854 / 22,197 triangles at Close / Mid / Map
  (desert, 55 to 64 draw calls) and 231,705 / 96,710 / 22,254 (wetland, 60 to 63); the
  meet samples 193,422 / 80,675 / 21,882 (desert) and 226,361 / 102,290 / 23,391
  (wetland), both kits drawn together.

### Acceptance, point by point

| Acceptance | Result |
| --- | --- |
| Every piece has a catalogue row and a kit-page view | Tests "every piece has a catalogue row..." and "every piece has a view on the kit page". |
| A reviewer names each cover and scatter kind from the Mid sheet without labels | For Gate 2: `*_covers_unlabelled.webp`, `*_scatter_unlabelled.webp`. Not judged by the executor. |
| The samples read as desert and wetland, no tile seams at Mid, also against temperate land | `desert_map.webp`, `wetland_map.webp`, `desert_meet.webp`, `wetland_meet.webp`; the border test compares every border of every piece of both GLBs at every stop. The look is for Gate 2 and the owner. |
| Budgets; stress page per stop | Test "every catalogue row is within the budgets..."; "Stress page" above. |
| `biomes.glb`, `island.glb` and every other committed GLB unchanged | `git diff --stat e16aa7a..HEAD -- '*.glb'` lists `lands.glb` only; test "the first kit it builds on is the one ART-05 committed" pins `biomes.glb`. |
| No lands page or file in the production build; no module outside `src/kits/lands/` names the lands files | Test "the kit stays out of the scene and out of the production build", run after `pnpm build`. |
| Determinism | Two builds into fresh scratch folders give the committed SHA-256, and `lands.record.json` and `lands.catalogue.json` equal to the committed files byte for byte; tests on the samples, the meet samples and the stress field. |
| Day and Night sheets at Close, Mid and Map | `evidence/ART-08/`: per landform `map`, `meet`, `covers`, `edge_cases`, `scatter` at the three stops (Map also enlarged four times), `covers_unlabelled`, `edge_pieces`, `scatter_unlabelled` at Mid, and `stress`; `fixes_before_after.webp`; `report.json`. |
| AGENTS.md frontend checks; backend and contract untouched | "Commands and results"; no file under `backend/`, `scripts/` or a generated folder changed. |

### Commands and results

Windows 11, Blender 5.2.5, Node and pnpm as in the README, locked dependencies.

| Command | Result |
| --- | --- |
| `python tools/blender/lands/build.py --blender <blender> --out frontend/specimens/clay` | exit 0; SHA-256 `366b17ac7faefbaa9699f7bb31e51d0856c20db2034d2a6784eacb53ed28c3ca` |
| The same build twice more, each into a new empty scratch folder (`--out <scratch>`) | exit 0 both; the same SHA-256; record and catalogue identical to the committed files (`cmp`) |
| `pnpm --dir frontend install --frozen-lockfile` | exit 0 |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings, all in generated files this task does not touch |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0; `dist/` holds `assets`, `clay`, `examples`, `index.html`, `licences`: no kit page and no lands file |
| `pnpm --dir frontend run test:schema` | exit 0; 3 and 4 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 290 tests, 290 pass, 0 fail, 0 skipped (13 are ART-08's) |
| `python frontend/tests/kit-lands-capture.py --chrome <chrome> --out docs/tasks/post-p3.5/evidence/ART-08` (dev server on port 5241) | exit 0; 18 sheets and `report.json` |
| `git diff --stat e16aa7a..HEAD -- '*.glb'` | `lands.glb` only |
| `git diff --stat e16aa7a..HEAD -- backend scripts tools/blender/biomes frontend/specimens/clay/biomes.*` | empty |
| Backend checks and the contract job | `NOT_RUN`: no backend, contract or generated file changed, and the card asks for the frontend commands |

### Deviations

- **Executor model.** The card names Claude Fable 5.2; the coordinator started this
  session on Claude Opus 5.5.
- **The meet samples place each link at a fixed spot** (scaled with the map size): a dry
  pan, two springs, a beach; a wooded island, two bog pools, a mud flat, a pond. Seeded
  drift layouts put them too close to each other or to the border, where three covers
  met and the layout had to drop them. The seed still moves the border, the beach and the
  patches between them, and every seed from 1 to 12 shows all ten links (test).
- **Scatter view of water scatter.** Lily pads sit at the bog's water level, below the
  sheet table, so the `scatter` view draws them on a bog swatch, both raised together.
  In a map they stand on bog tiles at ground level like any scatter.
- **`MAP_AIM` of dry shrub and desert boulder lowered from 46 to 44** so that no aim exceeds the
  scatter budget of 45.
- **The capture's frame times were taken while another session's GPU capture ran** on the
  same machine; see the stress page.

### Open questions

1. **Covers repeat by the tile at Mid.** The border rule keeps every piece's border plain,
   so the marks of a cover (hardpan cracks, dune crests, salt ridges) stop short of each
   tile's border and a large field of one cover reads as a regular tiling at Mid
   (`desert_map.webp`, the hardpan). Enough for now, or should a later round let marks run
   across borders (a change to the border rule of both kits)?
2. **Pairs beyond the card's ten links.** A map generator will meet dune against bare
   earth, gravel against grass, reed bed against river water, desert against wetland and
   so on. The kit has no piece for those, as ART-05's open question 3 said for round 1; a
   generator must keep a buffer of the open cover between them, or a later round adds
   pairs.
3. **Look calls for the owner**: whether the reworked willow (crown and trailing clumps)
   and dry shrub (stems and tufts) now read right at Mid; and whether hardpan's red-brown
   is far enough from bare earth (`#9C7D5E`), which it meets.

### Required fields

1. `base_commit` / `result_commit`: `e16aa7a` / the commit that adds this Handoff on
   `task/ART-08-lands-kit` (pushed).
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no. The owner's checkpoint reply asked for four look fixes inside the
   card's scope. No file outside the allowed list changed.
4. `human_interventions`: 1. The owner's checkpoint verdict (2026-12-10, through the
   coordinator): direction approved, fix the four named weak points, finish without
   another checkpoint.
5. `rework_rounds`: 1. Hardpan, dry shrub, desert boulder and willow did not read right
   at the checkpoint (too pale; a cactus clump; a loaf; a lampshade).
6. `verification`: see "Commands and results". Every command listed there exits 0; 290
   frontend tests pass. `NOT_RUN`: backend lint, mypy, import-linter, pytest and the
   contract job.
7. `open_questions`: the three above; none blocks review.

## Gate 2 review

Reviewer: Claude Code (coordinator session), which wrote the card and wrote none of the kit.
Reviewed `8e5294e`, merged with `main` at `4d03632` (no conflict) in a separate worktree.

**Verdict: PASS.**

Checks run by the reviewer:

- `python tools/blender/lands/build.py --blender <Blender 5.2.5> --out <fresh dir>`, twice:
  both exit 0; both `lands.glb` files have the committed SHA-256 `366b17ac…c3ca`, and the
  record and catalogue are byte-identical to the committed files (LF).
- `biomes.glb` and `tools/blender/biomes/**` are unchanged against `main`.
- `pnpm --dir frontend install --frozen-lockfile`, `lint`, `typecheck`, `build`,
  `run test:schema`, `run test`: all exit 0; 290 tests, 290 pass.
- `frontend/dist/clay/` holds only the production families; no lands or kit file.
- The diff touches only the card's allowed files: the one-line exemption in
  `kit-biomes.test.mjs`, and the `SPECIMEN_FAMILIES` line in `tools/blender/build.py` that
  the coordinator added with the card (the same line as on ART-09's branch).

Read: the Handoff against the card's acceptance, the lands page modules and their fallbacks
(the remaining `??` defaults cover reachable cases: covers with no scatter, pages with no
resident, absent query values), the build's budget refusal, and the evidence, with
`fixes_before_after`, both scatter sheets and both cover sheets at full size. The four
fixes the owner asked for at the checkpoint are visible in `fixes_before_after.webp`.

Nits (no change needed for this task):

1. The stress timings ran while another session captured on the same GPU; the Handoff says
   so and reads the numbers as a floor. A later map task that leans on them should re-time.
2. The willow reads far better; at Close its trailing clumps still look a little like
   ribbons. The owner may want another pass when the wetland is first used in a scene.

## Gate 3

The owner signed ART-08 on 2026-12-10 after seeing the before-and-after sheet of the four
checkpoint fixes (hardpan, dry shrub, desert boulder, willow) and the Gate 2 summary. The
willow may get another pass when the wetland is first used in a scene; no change is asked
for now.
