# Task MAP-01: A generated large map from the kits (dev-only demo)

Direction 2, part B. The owner chose on 2026-12-10 to bring the asset-expansion kits into
use. [FE-07](FE-07.md) (part A, run at the same time) draws the Watch island with the
temperate kit. This task builds a dev-only demo page that generates a large map from both
kits, the [ART-05](ART-05.md) landform kit (temperate and snow) and the [ART-06](ART-06.md)
town kit, to prepare later large worlds. It also answers ART-05's open question 3 (three
covers at one corner, and cover pairs the kit has no edge for).

Nothing here is a world rule or the game's map generator: the world, content and Watch do
not change, and the page stays out of the production build like the kit pages
([asset expansion plan](../../plans/asset-expansion-plan-v0.1.md) §2.5).

## Brief

```text
Task ID / title: MAP-01 — A generated large map from the kits (dev-only demo)
Spec baseline (commit SHA): 3e6ee4b (main after #100).
Executor: Claude Code session on Claude Fable 5.2 (look work).
  Gate 2: Claude Code (coordinator). Gate 3: the owner looks at the sheets.
Goal:
  1. Generator. A seeded, deterministic generator for a 256 x 256 tile map: a temperate
     region (grassland, meadow, forest, rivers to the sea, coast), a snow region with a
     believable transition (not a straight cut), and one or two small pre-industrial towns
     (houses from the town kit's assembled houses or `roofPlan` footprints, streets joining
     them, placed on dry flat ground away from water). Same seed, same map (test); three
     seeds give visibly different maps.
  2. Covers and open question 3. Decide how the generated ground is drawn so that three
     covers at one corner and pairs without a kit edge (forest-water, sand-earth,
     ice-frozen ground, ...) never show seams or holes. Either keep to the kit's twelve
     edge pairs with constraints in the generator, or draw ground as blended pigments
     (the approach of `frontend/src/render3d/field.ts`, reimplemented or imported
     read-only) with kit scatter on top, or a mix; say why in the Handoff, with a sheet of
     the hard cases. If new kit pieces would be needed, list them as a proposal; do not
     build them.
  3. Page. `frontend/maps.html` with `frontend/src/kits/map/**`: the whole map at a Field
     stop and the kit's Map, Mid and Close stops (pan to a chosen spot: a town, a river
     mouth, the snow line), Day and Night, a resident from residents.glb for scale, seed
     input, and a readout of triangles drawn and median frame time per stop.
  4. Budget. Report triangles and median frame time per stop on this machine, against the
     island budget of 400,000 triangles and 30 fps at Field; if a stop cannot hold, propose
     densities or rules in the Handoff (the owner decides), as ART-05 did.
Non-goals: Watch, Debug, the specimen gallery, render3d, world, content, backend; new kit
  pieces or changes to the biomes or town Blender families; height or relief; animals,
  weather, seasons as behaviour; interiors.
Allowed files: `frontend/maps.html`, `frontend/src/kits/map/**`,
  `frontend/tests/kit-map.test.mjs` and capture scripts beside it, the dev-page list in
  `frontend/vite.config.ts` only if the kit pages are registered there (keep it dev-only),
  `docs/tasks/post-p3.5/MAP-01.md`, new `docs/tasks/post-p3.5/evidence/MAP-01/**`.
  Read-only: everything else, in particular `frontend/specimens/clay/{biomes,town}.*`
  (load them as the kit pages do), `frontend/src/kits/biomes/**`, `frontend/src/kits/town/**`
  (import helpers read-only), `frontend/src/render3d/**`, `tools/blender/**`.
  FE-07 edits `frontend/src/render3d/**` and `frontend/public/clay/**` at the same time:
  do not depend on its changes.
  No new dependencies; no third-party models, textures or generation services.
Acceptance:
  1. Determinism: same seed, same map and same placed pieces (test over a hash of the
     layout); generation of 256 x 256 under 2 s on this machine (report the time).
  2. Hard cases: three covers at a corner, every unlisted pair that the generator can
     produce, river into sea, river through snow (ice), a town edge against forest: no
     seams or holes at Mid and Close (sheet, Day and Night).
  3. Sheets under `evidence/MAP-01/` for three seeds: Field overview, and Map, Mid and
     Close at a town, a river mouth and the snow line, Day and Night.
  4. Budgets reported per stop as in goal 4.
  5. Negative: the production build has no `maps.html`, no map module and no biomes or
     town file; Watch, Debug and gallery tests pass untouched.
  6. All AGENTS.md frontend checks pass; backend and contract untouched.
Verification: the frontend commands of AGENTS.md; headless Chrome captures as ART-05 did.
```

## Working rules

- Commit on `task/MAP-01-generated-map-demo` and push after every working step. Do not
  open a PR or merge.
- Checkpoint: after the first Field overview and one town at Mid, tell the coordinator,
  who shows it to the owner. Stop there until the reply.
- Code, comments and docs in English.
- When done, append a Handoff with the seven required fields, and tell the coordinator.

## Checkpoint (2026-12-10, executor)

State at the checkpoint: the first Field overview and one town at Mid. Not a handoff.

Sheets in `evidence/MAP-01/` (by `frontend/tests/kit-map-capture.py`; `report.json` has the numbers):
`seed1_field.webp`, `seed2_field.webp`, `seed3_field.webp` (the whole map at Field, Day and
Night) and `seed1_town.webp` (a town at Mid, Day and Night, with Ella for scale).

What the page does now (`/maps.html?seed=N&stop=Field|Map|Mid|Close&spot=town|mouth|snowline&hour=14|23`):

- Generator (`src/kits/map/terrain.ts`, `town.ts`, `layout.ts`), seeded, about 0.25 s for
  256 x 256 in Chrome and in Node. Sea along one or two sides with bays and a beach; snow in
  the north behind a wandering snow line with tongues and thawed patches; two or three
  rivers that walk down a smoothed distance-to-the-sea field with a meander, widen towards
  the sea and freeze under snow (open in fast reaches); forest, meadow and bare earth; one
  or two towns on dry ground near water with a wood at the edge.
- Towns: a paved street with a market square (well, stalls, bench, lamp posts, goods), dirt
  lanes, houses whose fronts stand on the street: the kit's assembled houses and shells of
  its modules (`shellPlan`, with a door and windows swapped into the walls), gardens with
  fences, a signpost at each end, and a dirt road between two towns where it can run on dry
  land.
- Ground (open question 3), a mix: a kit swatch or kit edge piece wherever the kit has one
  (95 percent of the corners), and a **joiner** for every other corner (three or four covers,
  or a pair the kit does not list). A joiner is built at run time by the kit's own sheet rule
  (`ground.py`): on its border it shows exactly what a kit piece shows there (the plain clay,
  or the pair's straight fade), so it meets the kit without a seam; inside, three or four
  covers are blended pairwise, each pair with its own seam. Seed 1 has 3,493 joiners of 103
  kinds. At Field the ground is a sheet of cover pigments (one quad a tile), the trees are
  thinned to 3,500 and small scatter is left out.

Numbers (Intel Iris Xe, headless Chrome, 1600 x 1000):

| Sheet | Stop | Triangles | Draw calls | Median frame |
| --- | --- | --- | --- | --- |
| seed 1 | Field | 364,911 | 60 | 6.1 ms |
| seed 2 | Field | 365,250 | 65 | 6.1 ms |
| seed 3 | Field | 366,922 | 63 | 6.1 ms |
| seed 1, town | Mid | 303,050 | 115 | 6.1 ms |

Found on the way: `kit-biomes.test.mjs` and `kit-town.test.mjs` (read-only here) fail if any
module under `frontend/src/` outside each kit's own folder names that kit (`biomes`,
`town.glb`, `kits/town`). So `src/kits/map/` imports nothing from `src/kits/biomes/`: the page
names the files (`maps.html` data attributes), and the kit stage's rig, `turnMask` and the
scatter densities are repeated in `src/kits/map/`. It imports `shellPlan` and the town
catalogue's row type from `src/kits/town/`, which the tests allow.

Left: the hard-case sheet (three covers, every unlisted pair, river into sea, river through
snow, town edge against forest) at Mid and Close, Day and Night; Map, Mid and Close sheets at
the town, the river mouth and the snow line for three seeds; budgets at every stop; the test
(`kit-map.test.mjs`: determinism over a layout hash, generation time, joiner borders equal to
the kit's borders read from the GLB); the Handoff.

## Handoff (2026-12-10, executor)

After the checkpoint the coordinator passed on the owner's look change (bare earth and
frozen ground fewer and more coherent, tied to places) and decided the kit-test question
(take a narrow exemption, import the kit code). Both are done; no further checkpoint was
needed.

### What changed

**Page** (`frontend/maps.html`, `frontend/src/kits/map/main.ts`). It is a dev page served
by `vite` only. Query: `seed`, `stop=Field|Map|Mid|Close`, `spot=town|mouth|snowline|edge`,
`at=x,z`, `hour`, `view=hard`, `bare=1`. The buttons cover the seed (Generate), the four
stops, the four spots, Day and Night, and Map or Hard cases. Ella stands at the spot for
scale. The readout gives the generation time, hash, pieces, joiners and hard corners, plus
the stop's triangles, draw calls and median frame time; it refreshes every 30 frames.
`window.mapKit` exposes `measure()`, `look(x, z)` and the board's cases for the capture
script.

- `town`: the first town's square.
- `mouth`: where the longest river meets the sea.
- `snowline`: where a river leaves the snow, so a river through snow (ice) and the snow
  line show in one view. Without one, the middle of the line.
- `edge`: the town edge with the most forest beyond it.

**Kit code imported, not copied.** The map stage (`stage.ts`) is now built on the landform
kit page's `openKitStage` (`vast: true`): its clay material, light rig, camera stops,
instanced and culled kit pieces, residents and stats. It adds three things:

- town kit pieces, one instanced mesh per node and 32-tile chunk;
- joiner sheets, merged by chunk and built per stop when first shown;
- the Field sheet.

`layout.ts` imports `DENSITY`, `TREES`, `turnMask` and the catalogue types from
`src/kits/biomes/layout.ts`, and the repeated rig, camera, `turnMask` and density code is
gone. The exemption is one line in each kit test, limited to `src/kits/map/`
(`maps.html` did not need it):

- `kit-biomes.test.mjs`: the no-kit-names scan skips `/src/kits/map/` as well as
  `/src/kits/biomes/`.
- `kit-town.test.mjs`: files naming the town kit may sit in `src/kits/map/` as well as
  `src/kits/town/`.

**Look change (owner, 2026-12-10)** in `terrain.ts`. The scattered noise blobs of bare
earth (`fbm > 0.7`) and frozen ground (`fbm > 0.69`) are gone. In their place:

- Bare earth: gravel flats in long stretches beside river banks. These are grass or meadow
  tiles up to 3 steps from water, where a slow lattice noise (16 tiles) is high. Roads and
  gardens are earth as before.
- Frozen ground:
  - a thaw band just inside the snow line, 1 to 4 tiles wide and broken in long reaches;
  - frozen banks along rivers under snow;
  - the frozen beach, as before.
- Any earth or frozen area under 10 tiles (four-way connected) goes back to grass or snow.
  A test checks that no smaller area is left.

The sheets show the effect: earth reads as river flats at Mid, frozen ground as a grey band
at the snow line.

**Fixes found by the new tests.**

- A river walker about to leave the map now follows the distance field's path to the sea.
  Before, seed 3's rivers ran off the map edge and the mouth spot fell back to the middle.
- A street house must lie fully along the street, so its door opens onto it.
- The kit's shop has its door on its east side (`doors: [[1, -0.5, 0, 90]]`). Assembled
  houses now turn by their door's way, so every door faces its street or lane.
- The kit has no bridge, so a second town is placed only where a road from the first can
  reach it over dry land. Before, seed 2 had two towns on either side of a river with no
  road between them.

**Hard-case board** (`view=hard`, `hardBoard` in `layout.ts`). It has 142 patches of 6 x 6
tiles with 3 tiles of grass between them:

- every pair of the 12 covers the kit has no edge for (54);
- every three-cover (68) and four-cover (20) corner class that the maps of seeds 1 to 6
  hold.

Each pair patch has straight borders, outer and inner corners and a diagonal run. Three
covers meet at the middle as two quarters and a half; four covers as four quarters.

**Tests** (`frontend/tests/kit-map.test.mjs`, 8 tests):

- same seed, same hash; three seeds give different hashes and differ in over 30 percent of
  tiles; generation under 2 s;
- snow, sea, rivers into the sea and one or two towns; every spot on the map;
- no earth or frozen area under 10 tiles;
- every one of the 257 x 257 corners is drawn once: by a kit swatch, a kit edge piece (a
  node of the catalogue) or a joiner, and a joiner only where the kit has no piece;
- **joiners against the kit GLB.** Every joiner kind of seeds 1 to 3 and of the board is
  built at Close, Mid and Map. Each border is compared, point for point, with the border
  the kit's own pieces draw between the same two covers, read from `biomes.glb`: height,
  pigment and glaze within 2e-4, upward normal within 0.01. A border the kit never draws
  (an unlisted pair) is compared with the first joiner that drew it. Each stop checks more
  than 1,000 joiner borders against kit borders.
- the board holds every hard class that the maps make;
- houses stand on dry, snow-free ground off the roads and do not overlap; the tile outside
  every door is a road; the road network is connected;
- `index.html` and `vite.config.ts` do not name the page; no module outside
  `src/kits/map/` names it; a built `dist/` has no map, kit, biomes or town file, and no
  page text.

**Capture** (`frontend/tests/kit-map-capture.py`). It adds the `edge` spot and `--hard`:
every board patch at Mid (a crop at full size) and at Close (a crop at half size), Day and
Night, 12 patches to a sheet. `report.json` is written with LF line ends.

### Open question 3: the answer

Use a mix: kit pieces where the kit has them, and joiners built at run time from the kit's
own border rule everywhere else. No generator constraints, and no blended-pigment ground
except at Field.

- **Kit pieces where the kit has them.** A tile corner whose four covers are one cover,
  or a listed pair, takes the kit's swatch or edge piece, chosen and turned as the kit
  chooses it. That is about 96 percent of the corners (seed 1: 63,260 kit pieces,
  2,789 joiners).
- **A joiner everywhere else.** That covers three or four covers at a corner, or a pair the
  kit does not list. The joiner is a 1 x 1 sheet built from `ground.py`'s own rule (port in
  `joiner.ts`):
  - on its border it draws exactly what a kit piece draws there: the plain clay, or the
    pair's fade (with the slant on a diagonal run);
  - an unlisted pair takes a neutral meeting, `[0.08, 0.28, 0.16]`;
  - inside, each cover's share is the kit blend of its own corners, and the covers are
    weighed pairwise, each pair with its own seam.

  So a joiner meets kit pieces and other joiners without a seam at every stop. The test
  proves it against the GLB, and the hard-case sheets show it.
- **Why not the other two options.** Keeping to the kit's 12 pairs would forbid most
  natural meetings the generator makes, for example forest against meadow (699 corners in
  seed 1), bank against forest, or three covers at a bank. A pigment field at every stop
  would drop the kit's relief, glaze and edge shapes up close. The pigment sheet is used
  only at Field, where a piece is under 4 pixels.
- **New kit pieces: none are needed.** If the owner wants authored looks in place of
  joiners for the commonest unlisted pairs, the candidates by count in seed 1 are
  forest|meadow (699), bank|forest (401), bank|earth (174), earth|meadow (173) and
  frozen|grass (131). That is a
  proposal only; nothing was built.

### Budgets

Measured on Intel Iris Xe (headless Chrome, `--force_low_power_gpu`, 1600 x 1000). Each
figure is the most triangles drawn in a frame without the shadow map, and the median frame
time over 240 frames. Headless frames come in steps of the display tick, 6.1 ms, so 12.2
and 18.2 ms are two and three ticks.

| Stop | Frames measured | Triangles, worst | Median frame, worst | Over 400,000 |
| --- | --- | --- | --- | --- |
| Field | 3 | 365,859 (seed 3) | 12.2 ms (82 fps) | none |
| Map | 12 | 344,298 (seed 1, snow line) | 18.2 ms (55 fps) | none |
| Mid | 12 | 405,677 (seed 3, town edge) | 18.2 ms (55 fps) | 2: seed 3 town edge 405,677; seed 1 snow line 400,756 |
| Close | 12 | 341,759 (seed 1, snow line) | 18.0 ms (56 fps) | none |

Every figure is in `evidence/MAP-01/report.json`.

- **Frame rate.** Every stop holds 30 fps with room to spare.
- **Field.** It holds 400,000 triangles (the island budget the card names).
- **Mid.** It goes just over in 2 of 12 views, both over the thickest woods: temperate
  forest at the town edge, and the conifers of a snow wood. Proposals (the owner decides):
  1. Accept it: 1.5 percent over, at 55 fps, in the densest views only.
  2. Thin the snow woods' conifers on this map from 0.62 to 0.55 a tile (`SNOW_WOOD` is this
     map's own table), and accept the temperate forest case.
  3. At Mid, draw nine in ten trees of a wood on this page (a page rule, like Field's
     3,500 trees); the kit's densities stay as they are.

Generation of 256 x 256 takes 408 to 614 ms in Chrome over the 15 page loads per seed, and
about 0.3 to 0.6 s in Node.

### Evidence (`docs/tasks/post-p3.5/evidence/MAP-01/`, by the capture script)

The sheets total 13 MB, more than earlier cards' evidence because of the 15 spot sheets at
full size.

- `seed<N>_field.webp` (N = 1, 2, 3): the whole map at Field, Day and Night.
- `seed<N>_town.webp`, `seed<N>_mouth.webp`, `seed<N>_snowline.webp`, `seed<N>_edge.webp`:
  Map, Mid and Close at the spot, Day and Night, with Ella.
  - Seed 3 has no river leaving the snow, so its snow-line sheet is at the line's middle;
    its river through snow is in `seed1_snowline` and `seed2_snowline`.
  - River into the sea: `seed<N>_mouth`. Town edge against forest: `seed<N>_edge`.
- `hard_01.webp` to `hard_12.webp`: the 142 board patches at Mid and Close, Day and Night.
  The order is in `report.json` (`hard.order`).
- `report.json`: per frame, triangles, draw calls, median frame, adapter, and the map's
  numbers.

Map numbers:

| Seed | Hash | Kit ground pieces | Joiners | Hard corner kinds | Scatter (trees) | Houses |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `55ab9248` | 63,260 | 2,789 | 88 | 27,547 (14,449) | 14 |
| 2 | `36d6155e` | 63,900 | 2,149 | 71 | 29,669 (17,166) | 13 |
| 3 | `53795087` | 64,053 | 1,996 | 62 | 26,754 (14,860) | 15 |

### Commands and results

| Command | Result |
|---|---|
| `pnpm --dir frontend install --frozen-lockfile` | exit 0 |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings in generated files, as on main |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0; `dist/` holds `assets`, `clay`, `examples`, `index.html`, `licences`: no map page |
| `pnpm --dir frontend run test:schema` | exit 0; 17, 3 and 4 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 271 tests, 271 pass (8 of them `kit-map.test.mjs`) |
| `node --test tests/kit-map.test.mjs` | exit 0; 8 pass (the joiner test takes about 11 s) |
| `python frontend/tests/kit-map-capture.py --chrome <Chrome> --out docs/tasks/post-p3.5/evidence/MAP-01 --hard` (dev server on port 5223) | exit 0; 15 spot sheets, 12 hard sheets, no page errors |

The backend and contract are untouched, so their checks were not run (card acceptance 6).
The dev server on port 5223 is stopped.

### Deviations

- Kit tests: as decided by the coordinator, `kit-biomes.test.mjs` and `kit-town.test.mjs`
  each have a one-line exemption for `src/kits/map/` (listed above). No other line of them
  changed.
- `joiner.ts` repeats `ground.py`'s per-pair meeting table (`MEETING`), its low and high
  colours per cover, and its border rule. They live in a Blender script, and the
  catalogue does not carry them. The joiner test checks the port against the GLB, so a
  change in `ground.py` that is not carried over fails the test.
- The town generator changed after the checkpoint, so the seed hashes in the checkpoint
  section are out of date. The table above is current. Three changes:
  - the second-town reachability rule;
  - doors turned by their way;
  - fronts kept along the street.
- Extra spot `edge` (town edge against forest), so the card's hard case has its own sheet.
- The `snowline` spot changed meaning, from "a frozen river opening" to "where a river
  leaves the snow", so it shows the snow line.

### Open questions

1. Mid goes up to 405,677 triangles over the thickest woods (see Budgets): which proposal,
   if any? For the owner.
2. The town kit has no bridge or ford, so towns on a generated map never sit on two sides of
   a river. If larger worlds need that, a bridge piece is a town kit task (proposal only).
3. On the hard-case board, a patch with grass as one of its covers shows that cover merged
   into the grass between patches. The corner is still there and tested; only the sheet
   reads less clearly. Accept, or use another cover between patches?

### Required fields

1. `base_commit` / `result_commit`: `3e6ee4b` (card `f35a9e0`) / `3c2744c` for the work. The
   commit that adds this Handoff follows it on `task/MAP-01-generated-map-demo`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: yes, by the coordinator's decision: the two kit tests joined the
   allowed files for the one-line exemption.
4. `human_interventions`: 1 (the owner's look change at the checkpoint, passed on by the
   coordinator).
5. `rework_rounds`: 1 (the look change and the switch to imported kit code after the
   checkpoint).
6. `verification`: see "Commands and results". `NOT_RUN`: backend and contract checks
   (untouched), a second machine, the owner's look (Gate 3).
7. `open_questions`: the three above; 1 and 3 are for the owner.

## Gate 2 review

Reviewer: Claude Code (coordinator), 2026-12-10. The reviewer wrote this card, not the code.

**Verdict: PASS.**

In a separate worktree at `8cc2fa0` (main `3e6ee4b` plus this branch; every changed file is
inside the card's allowed list, with the two kit-test lines the coordinator added to it):

- Frontend: install 0; lint 0 errors; typecheck 0; build 0, and `dist/` holds `assets`,
  `clay`, `examples`, `index.html` and `licences` only (no map page, kit page, biomes or
  town file); `test:schema` passed; `test` 271 passed, 0 failed.
- Backend, contract and generated types: untouched.
- Kit-test exemptions: one line each in `kit-biomes.test.mjs` and `kit-town.test.mjs`,
  limited to `src/kits/map/`, as decided at the checkpoint. The map modules do not name the
  `specimens` folder; `maps.html` does, as the kit pages do.
- Sheets: the hard-case board shows no seam or hole between kit pieces and joiners at Mid
  and Close, Day and Night; the snow line, a river through snow, the river mouths and the
  town edges read as intended; the owner's checkpoint change (earth as river flats, frozen
  ground as a thaw band) is visible.

Nit (no rework needed): `joiner.ts` `coverLook` falls back to `["000000", "FFFFFF", 0, 0]`
when `KNEAD` lacks a cover, but `KNEAD` lists all twelve covers, so no input reaches the
fallback (AGENTS.md, validate once). Remove it in a later touch of the file.

For the owner at Gate 3: the look, and open questions 1 (Mid at up to 405,677 triangles in
2 of 12 views) and 3 (hard-case patches with grass merge into the grass between patches).
Open question 2 (no bridge piece) is a proposal for a later town-kit round.

## Gate 3

Signed by the owner on 2026-12-10: "签收，合并" (signed, merge).

- Open question 1: accepted as it is. Mid may reach about 405,700 triangles over the
  thickest woods on this dev page; density rules for real large worlds are decided when
  that work starts.
- Open question 3: the hard-case sheets stay as they are.
- Open question 2: a bridge or ford piece waits for a later town-kit round.
