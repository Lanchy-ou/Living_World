# Task ART-05: Landform kit, round 1 (temperate and snow)

First task of the [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md)
(accepted by the owner on 2026-12-09). It builds the first landform kit for later large
generated maps, and the stress page that checks the plan's budgets. Runs beside ART-06
(town kit), which owns disjoint files.

## Brief

```text
Task ID / title: ART-05 — Landform kit, round 1: temperate and snow
Spec baseline (commit SHA): the tip of task/PLAN-asset-expansion that this branch starts
  from (main 5ece39d plus the expansion plan and the biomes/town specimen families).
Executor: Claude Code session on Claude Fable 5.2 (look work).
Goal / non-goals:
  Goal: a clay landform kit a map generator could assemble, seen on a dev-only kit page.
  Sources: asset-expansion-plan-v0.1 (all of it); asset-library-plan-v0.1 §2;
  frontend-design-v0.2 §3.2 and §3.3 (clay look, distance detail); tools/blender/README.md;
  the ART-02 clay material and light rig; ART-03's library helpers and gallery as a model.
  1. Ground covers, each as a one-tile swatch family with variants: temperate grass,
     meadow (grass with flowers), forest floor, bare earth, river water, river bank, sea
     shallows, beach sand; snow, packed snow, ice, frozen ground. Edges: a set of edge
     and corner pieces between neighbouring covers (at least grass-forest, grass-earth,
     grass-bank-water, sand-shallows, grass-snow, snow-ice) so any two neighbours in a tile
     grid read as one ground. Propose whether a future viewer should draw covers as these
     meshes or as pigment values for the existing field renderer (render3d/field.ts), and
     give the pigment values either way; do not change the field renderer.
  2. Scatter, each with at least three variants (seeded, deterministic): temperate
     broadleaf tree, conifer, bush, tall grass clump, flowers, fallen log, boulder, small
     rocks, reeds by water; snow conifer (snow-laden), bare winter tree, snow-capped
     boulder, ice rocks, dry grass through snow. Trees in at least two sizes.
  3. Distance detail: Close, `_mid` and `_map` meshes for every piece, within the plan §3
     budgets. Identical pieces share one mesh and one material so a viewer can instance
     them; say in the catalogue which nodes are instancable.
  4. Files (plan §5): tools/blender/biomes/** builds `frontend/specimens/clay/biomes.glb`,
     `biomes.record.json` (the five standard fields only) and `biomes.catalogue.json` (one
     row per piece: node, cover or scatter kind, landform, variant, footprint in tiles,
     triangles per stop, instancable).
  5. Kit page: `frontend/kits-biomes.html` with `frontend/src/kits/biomes/**`: every piece
     alone at the three stops by day and night; a 16 x 16 sample map per landform assembled
     from the kit by a seeded layout (not hand-placed), with a resident from residents.glb
     for scale; the stress page below.
  6. Stress page: a 256 x 256 tile field filled with each landform at a stated density
     (trees per tile, scatter per tile), drawn with instancing, reporting triangles drawn
     and median frame time per camera stop on this machine. If a stop exceeds the plan's
     island budget of 400,000 triangles or runs below 30 frames per second, propose new
     budgets or densities in the handoff; the owner decides.
  Non-goals: any Watch, Debug or specimen-gallery change; map legend, map generator or
  world changes; height or relief; animals, weather, seasons as behaviour (snow is a
  landform look, not a season); town pieces (ART-06).
Lane / depends on: asset expansion, round 1. Parallel with ART-06.
Allowed files / forbidden dependencies:
  - tools/blender/biomes/** (new family; build.py already lists `biomes`).
  - frontend/specimens/clay/biomes.glb, biomes.record.json, biomes.catalogue.json (built by
    the scripts only).
  - frontend/kits-biomes.html, frontend/src/kits/biomes/**.
  - frontend/tests/kit-biomes.test.mjs and capture scripts beside it.
  - docs/tasks/post-p3.5/ART-05.md, docs/tasks/post-p3.5/evidence/ART-05/**.
  - Read-only: everything else. In particular do not edit frontend/src/render*/**,
    frontend/src/specimens/**, frontend/specimens.html, vite.config.ts,
    frontend/tests/asset-record.test.mjs, tools/blender/build.py, the library, poses,
    props or residents families, or any committed GLB outside this kit. Kit code may import
    the existing clay material, light rig and stage modules read-only, and the props clay
    kit (tools/blender/props/clay.py) and library helpers (tools/blender/library/kit.py).
  - No new dependencies. No third-party models, textures or generation services.
  - Do not edit docs/spec/, docs/adr/, docs/product/, docs/plans/ or
    docs/spec/open-questions.md; write gaps as open questions in the handoff.
Deliverables: the kit, its catalogue, the kit page and stress page, tests, evidence (webp),
  the handoff.
Acceptance (positive, negative, edge, determinism):
  - Positive: every piece has a catalogue row and a kit-page view; a reviewer names each
    cover and scatter kind from the Mid sheet without labels; the two sample maps read as
    temperate and snow land with no visible tile seams at Mid.
  - Negative: Watch, Debug and the specimen gallery are unchanged (their tests pass
    untouched); the production build contains no kit page and no biomes file; no module
    outside frontend/src/kits/biomes/ references biomes.glb (test).
  - Edge: every edge pair in both directions and at the four corners; a lone tile of one
    cover inside another; water next to snow.
  - Budgets: the test checks every catalogue row against plan §3.
  - Determinism: two builds give the committed SHA-256; the sample maps and the stress
    field are the same for the same seed.
Verification commands: AGENTS.md frontend and contract commands; two Blender builds and
  their SHA-256; the kit-page captures; the stress-page numbers.
Open risks / deferred decisions:
  - Whether covers become meshes or field pigments is for the future viewer task; propose,
    do not decide.
  - The stress numbers come from one machine; state its GPU.
```

## Working rules

- One mandatory checkpoint, early: when the temperate covers with their edges and three temperate scatter kinds have first builds, and the temperate 16 x 16 sample map shows them, stop and report with kit-page captures
  (webp, Day and Night, Close, Mid and Map) and a list of what is left. The coordinator shows
  them to the owner and relays the verdict before the rest. The owner's quota resets on
  2026-12-11, so reach the checkpoint quickly and commit and push after every working step;
  nothing on the branch is lost at a reset.
- Blender: `E:\Tools\blender-5.2.5-windows-x64\blender.exe`. Chrome:
  `C:\Program Files\Google\Chrome\Application\chrome.exe` (`--force_low_power_gpu` selects
  the Intel Iris Xe).
- Preview port 5211 for the dev server (another kit task runs at the same time).
- Run the frontend tests after `pnpm --dir frontend build`: one ACC-01 test reads `dist/`
  when it exists.
- Build into scratch folders when checking determinism (`build.py --out <scratch>
  --specimens-out <scratch>`), so the check does not overwrite committed files.
- Commit on `task/ART-05-landform-kit`; push; do not open a PR or merge.
- Append the Handoff with the seven required fields when done.

## Checkpoint (2026-12-09, executor)

State at the mandatory checkpoint. Not a handoff: the task is not done.

Built so far (`biomes.glb`, SHA-256 `c5a9b99f...65e70e`, 84,220 triangles in 336 meshes, 2.46 MB;
two builds give the same hash):

- Ground: all twelve covers as swatches in three variants (temperate: grass, meadow, forest
  floor, earth, river water, river bank, sea shallows, sand; the four snow covers have first
  builds too, not yet reviewed) and edge pieces for twelve pairs (temperate: grass-meadow,
  grass-forest, grass-earth, grass-bank, bank-water, grass-sand, sand-shallows). Every ground
  piece is 392 / 98 / 18 triangles at Close / Mid / Map (budget 400 / 120 / 24).
- How the ground is assembled: on the dual grid. A ground piece is one tile wide and centred
  on a corner of the world's tiles; its four corners take the covers of the four tiles that
  meet there. One cover at all corners is a swatch; two covers is one of four edge shapes
  (one corner, two side by side, two opposite, three), drawn at whole quarter turns. So a
  pair needs five meshes (the straight edge has two variants), a lone tile comes out round,
  and both directions of a pair use the same pieces. Along its border a piece shows only the
  plain cover or the straight fade between its two corners; its own detail is pressed in
  under a window that is zero on the border. A test reads the GLB and checks that every
  border with the same two corner covers is the same, point for point, at every stop.
- Scatter (temperate): broadleaf tree (three large, two small), conifer (three large, two
  small), boulder (three), flower patch (three). Close 912 to 1,752 triangles (budget 3,000),
  Mid 720 (800), Map 119 to 135 (150).
- Kit page `frontend/kits-biomes.html` (dev server only): views `map` (16 x 16 sample from a
  seeded layout, with Ella for scale), `cover`, `edge`, `scatter` (each piece alone on a
  table), `edges` (every pair's edge cases assembled: a ring round a lone tile, a lone tile,
  two diagonals); stops Map, Mid, Close; day and night. All pieces are drawn as instances
  of one mesh per node with the one clay material.
- Tests: `frontend/tests/kit-biomes.test.mjs` (10 tests); the whole frontend suite passes
  (200 of 200, after `pnpm --dir frontend build`), lint and typecheck are clean.

Captures (`docs/tasks/post-p3.5/evidence/ART-05/`, by
`frontend/tests/kit-biomes-capture.py`; each has Day and Night at Close, Mid and Map unless
noted; `report.json` has the triangles each frame drew):

- `temperate_map.webp`: the temperate 16 x 16 sample (seed 5). It drew 163,873 triangles at
  Close, 63,998 at Mid and 23,175 at Map, in 61 to 66 draw calls.
- `temperate_covers.webp`, `temperate_covers_unlabelled.webp` (Mid only, for naming).
- `temperate_edge_cases.webp`, `temperate_edge_pieces.webp` (Mid only).
- `temperate_scatter.webp`, `temperate_scatter_unlabelled.webp` (Mid only, for naming).

Choices the owner may want to change:

- Ground detail is soft. A sheet of vertex pigments at 400 triangles a tile cannot hold a
  mark smaller than about a seventh of a tile, so single flowers, pebbles and leaves are
  scatter, and the slow variation across tiles comes from the clay material's own kneaded
  tone. The meadow reads mostly through its flower scatter.
- The Map stop on the kit page is 56 tiles tall (about the present island's Island stop),
  so far meshes are judged at the size a map shows them; the sheets also enlarge it four times.
- The sample layout keeps a ring of bank round river water and of sand round the sea, and
  leaves a tile of grass between forest, meadow and earth, because the kit has no piece for
  three covers at one corner or for pairs it does not list.

Left to do: snow look review and the snow sample map; the remaining scatter (bush, tall
grass, fallen log, small rocks, reeds; the five snow kinds); the 256 x 256 stress page and
its numbers; the cover-as-mesh or cover-as-pigment proposal with pigment values; the kit's
README; the determinism test of the stress field; snow captures; the Handoff.

Found on the way (for the Handoff's open questions):

- `frontend/tests/library.test.mjs` (ART-03, read-only here) fails if any module under
  `frontend/src/` outside the gallery contains the word `specimens`, but plan §5 puts the kit
  files in `frontend/specimens/clay/`. The kit page therefore names that folder in
  `kits-biomes.html` (`data-files`), not in its modules. ART-06 will meet the same test.

### Checkpoint verdict (owner, 2026-12-09)

PASS, continue, with one change. Diagonal borders between covers read as stair steps at Mid
and Map (the sand and grass coast, the earth patches, the forest floor), while the present
island's ground draws straight diagonals and round bays. The kit must draw a diagonal run of
a cover border as a straight diagonal and convex or concave bends as rounded, not as tile
steps, within the plan's per-tile budgets and with the seamless-border test kept. The method
is the executor's choice and is described in the Handoff. The `specimens` word workaround in
`kits-biomes.html` stands; FE-06 owns that test and will revisit it.

## Handoff

### Checkpoint verdict and what was done for it

The owner's verdict of 2026-12-09 is recorded above: PASS, continue, with one change, that
a diagonal run of a cover border reads as a straight diagonal and bends as rounded, not as
tile steps.

Method (the kit's `README.md` has the rule a viewer needs): more dual-grid edge shapes,
keyed on the neighbouring corners.

- Before, every seam crossed every piece border squarely at its middle, so a piece that
  cuts one corner off (`c1`, `c3`) had to cut a quarter circle, and a staircase of tiles
  came out as a row of quarter circles: rounded steps.
- Now each of `c1` and `c3` has three more forms whose seam crosses one or both of its
  borders at 45 degrees: `c1s` and `c3s` cut the corner straight, `c1p`, `c1q`, `c3p` and
  `c3q` bend from a square crossing into a diagonal. A pair has 13 meshes (was 5).
- A border is crossed on the slant only where the two pieces that share it cut off the
  corners at its two ends, which is exactly a step of a diagonal run. Both pieces can tell
  from the six tiles around the border, so they always agree. A staircase is then one
  straight line through the middles of the tile edges; a single step in a straight run is
  a soft S; the corner of a patch, a bay and a lone tile keep their quarter circles.
- Inside a piece the share of the second cover is a quarter circle's distance for a square
  crossing and a plane for a slanted one, turned from one into the other about the odd
  corner. Both give the same straight fade along the border, so the border test still
  compares pigment, level and glaze point for point; a slanted border is keyed apart only
  because its normals differ. A seam is drawn wider across a slanted border by the square
  root of two, so it is as wide on a diagonal as on a straight run.
- Sheets cut a cell along the diagonal the seam runs along (it was always alternate), so a
  diagonal seam is not folded into teeth on the coarse Mid and Map sheets.
- Budgets are unchanged: every ground piece is 392 / 98 / 18 triangles.
- The beach of the sample layout now follows a slow drift, not a per-tile dice roll, so
  the coast is a line and not a row of lobes.
- Limit: only runs at 45 degrees are straight. A run of two tiles along and one across is
  drawn as straight pieces joined by soft S bends.

### What changed

All inside the card's allowed files.

- `tools/blender/biomes/` (new family): `catalogue.py`, `ground.py`, `scatter.py`,
  `sculpt.py`, `build.py`, `README.md`.
- `frontend/specimens/clay/biomes.glb`, `biomes.record.json`, `biomes.catalogue.json`
  (built by the scripts only).
- `frontend/kits-biomes.html`, `frontend/src/kits/biomes/{layout,stage,main}.ts`.
- `frontend/tests/kit-biomes.test.mjs` (12 tests), `frontend/tests/kit-biomes-capture.py`.
- `docs/tasks/post-p3.5/ART-05.md`, `docs/tasks/post-p3.5/evidence/ART-05/` (16 sheets and
  `report.json`).

The kit (`biomes.glb`: 5,837,152 bytes, 177,173 triangles in 717 meshes, SHA-256
`d77f806f8bbc341a4973850ac68984ca62a5a480e582b3ef9587533f37474b1e`):

| Group | Pieces | Close | Mid | Map |
| --- | --- | --- | --- | --- |
| Cover swatches: 12 covers x 3 variants | 36 | 392 | 98 | 18 |
| Edge pieces: 12 pairs x 13 | 156 | 392 | 98 | 18 |
| Broadleaf (3 large, 2 small) | 5 | 1,274 to 1,494 | 686 to 719 | 60 to 61 |
| Conifer (3 large, 2 small) | 5 | 1,320 to 1,752 | 712 to 720 | 60 |
| Bush | 3 | 938 to 1,294 | 504 to 697 | 41 to 43 |
| Tall grass | 3 | 598 to 972 | 322 to 524 | 14 to 22 |
| Flowers | 3 | 1,226 to 1,558 | 660 to 720 | 23 to 29 |
| Fallen log | 3 | 256 to 532 | 136 to 286 | 31 to 36 |
| Boulder | 3 | 912 to 1,228 | 492 to 662 | 41 to 42 |
| Small rocks | 3 | 680 to 816 | 366 to 440 | 27 to 28 |
| Reeds | 3 | 752 to 846 | 404 to 456 | 17 to 19 |
| Snow-laden conifer (3 large, 1 small) | 4 | 1,576 to 2,008 | 720 | 58 |
| Bare winter tree | 3 | 1,108 to 1,352 | 596 to 720 | 104 to 110 |
| Snow-capped boulder | 3 | 1,188 to 1,232 | 640 to 665 | 41 to 42 |
| Ice rocks | 3 | 324 to 540 | 174 to 290 | 28 |
| Dry grass through snow | 3 | 658 to 908 | 354 to 488 | 17 to 20 |

Budgets (plan §3): ground 400 / 120 / 24, scatter 3,000 / 800 / 150. The build refuses a
piece over budget and a test checks every row.

- Covers: temperate grass, meadow, forest floor, bare earth, river water, river bank, sea
  shallows, beach sand; snow, packed snow, ice, frozen ground.
- Pairs with edge pieces: grass-meadow, grass-forest, grass-earth, grass-bank, bank-water,
  grass-sand, sand-shallows; snow-packed, snow-ice, snow-frozen, grass-snow, snow-water.
  The same pieces draw a pair in both directions.
- The catalogue has one row per piece (node, group, kind, landform, variant, footprint,
  triangles per stop, instancable, anchor; for an edge its covers, shape, corner mask and
  slant; for scatter what it stands on), the shapes, the budgets, and the plain clay of
  every cover.
- Kit page (`/kits-biomes.html`, dev server only): every piece alone (`cover`, `edge`,
  `scatter`), every pair's edge cases assembled (`edges`), the two 16 x 16 samples (`map`,
  temperate seed 5 and snow seed 12, with Ella for scale) and the stress field (`stress`),
  at the stops Close, Mid and Map, by day and at night.

### Stress page

`/kits-biomes.html?view=stress`: a 256 x 256 tile field per landform from the seeded layout
(seed 7): 66,049 ground pieces and the scatter the stated densities give. Every node is one
instanced mesh with the one clay material; each frame draws only the pieces in view, so a
frame costs one draw call per node in view.

Machine: Intel Iris Xe Graphics (`ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x000046A6)
Direct3D11)`), Chrome headless with `--force_low_power_gpu`, canvas 1600 x 1000. Median
time from one frame to the next over 240 frames. The Map stop is 56 tiles tall, as on the
kit sheets; Field is the camera's own far stop drawn back until the whole field is in
view, which the present island never reaches.

| Landform | Stop | Triangles | Draw calls | Median frame | Frames per second |
| --- | --- | --- | --- | --- | --- |
| temperate | Field | 3,076,383 | 136 | 18.2 ms | 55 |
| temperate | Map | 378,344 | 110 | 6.1 ms | 164 |
| temperate | Mid | 378,160 | 89 | 6.2 ms | 161 |
| temperate | Close | 254,841 | 57 | 6.1 ms | 164 |
| snow | Field | 2,039,341 | 97 | 18.2 ms | 55 |
| snow | Map | 234,731 | 96 | 6.1 ms | 164 |
| snow | Mid | 182,982 | 75 | 6.2 ms | 161 |
| snow | Close | 130,803 | 51 | 6.1 ms | 164 |

- Close, Mid and Map hold the island budget of 400,000 triangles in both landforms, and
  every stop runs above 30 frames per second on this adapter.
- The times look like ticks, not loads. 6.1 ms (164 a second) is the fastest this headless
  Chrome hands out frames; Field's 18.2 ms is three such ticks, in both landforms though
  one draws half as much again as the other. So Close, Mid and Map most likely cost less
  than 6.1 ms a frame, and Field between 12.2 and 18.2 ms. The page's own count of the time it
  spends culling and issuing a frame is 0.5 to 0.7 ms at every stop.
- Field is over the budget: 3.1 and 2.0 million triangles. It is the camera's farthest
  stop on a whole 256 x 256 field, a view the present island never has.
- The temperate field is a hard case on purpose: 43 percent of its tiles are forest floor
  at 0.92 scatter a tile. The field has 0.366 trees and 0.598 scatter a tile (39,215
  pieces); the snow field 0.128 and 0.272 (17,833 pieces).
- The 16 x 16 samples draw 179,551 / 74,884 / 21,258 triangles at Close / Mid / Map
  (temperate, 82 to 97 draw calls) and 193,121 / 75,786 / 22,172 (snow, 60 to 68).
- **What fills a stop is scatter, not ground.** With tree Map copies at their budget of
  150 the temperate Map stop drew 759,042 triangles; at 84 it drew 422,371, still over.
  The Map copies now aim lower (`MAP_AIM` in `catalogue.py`) and come out at about 60 for
  a tree with a crown, 40 for a bush or boulder and 15 to 35 for small scatter: 378,344.
  Trees still read as trees at four times enlargement (`*_scatter.webp`). The bare winter
  tree is the exception: its thin boughs broke apart at 35 triangles, so it keeps about
  105.
- **Proposals, for the owner to decide:**
  1. Plan §3, scatter at Map: lower "≤ 150" to about 70 for a tree and 45 for other
     scatter (the bare winter tree about 110). At 150 the Map stop cannot hold 400,000
     with forest in view.
  2. State what the island budget covers. It holds for a view up to the present island's
     size (56 tiles tall). A whole 256 x 256 map in view is 1.19 million triangles of
     ground alone at 18 a piece. For that distance, draw covers as pigments of the field
     renderer (two triangles a tile, 131,000 for the field) and only trees as scatter; see
     the next section.
  3. Densities: no change proposed. Forest floor at 0.46 broadleaf and 0.34 conifer a
     tile is what the samples use, and the temperate Map stop holds the budget with it,
     with 5 percent to spare. A denser forest would need lower Map copies again.

### Covers as meshes or as field pigments (proposal, not a decision)

Use both, by distance.

- **Close and Mid: the kit's meshes.** They carry what one pigment a tile cannot: levels
  (water and bank sunk, snow raised, with a slope at the seam), glaze on water and ice, the
  hand-cut wobble of a seam, pressed-in blotches, and seams that are sharp for grass on
  earth and soft for grass into meadow.
- **Map and beyond: pigments in the field renderer.** At 18 pixels a tile and less, none of
  that is seen, and the field renderer already blends neighbouring pigments and draws
  straight diagonals. It needs two triangles a tile where the kit needs 18.
- The pigment, level and glaze of every cover are in `biomes.catalogue.json` under `covers`
  (a test checks that every swatch border shows exactly these):

| Cover | Pigment | Level (tiles) | Glaze |
| --- | --- | --- | --- |
| grass | `#8FA575` (the field's grass) | 0 | 0 |
| meadow | `#9FB278` | 0 | 0 |
| forest floor | `#64633F` | 0.006 | 0 |
| bare earth | `#9C7D5E` | -0.004 | 0 |
| river water | `#358794` | -0.075 | 1 |
| river bank | `#7C6C55` | -0.03 | 0.3 |
| sea shallows | `#68C0BA` | -0.05 | 1 |
| beach sand | `#E2C99F` | -0.006 | 0 |
| snow | `#E7EDF2` | 0.03 | 0 |
| packed snow | `#D0D1CC` | 0.014 | 0.1 |
| ice | `#AFD1DE` | 0.004 | 0.8 |
| frozen ground | `#877E6C` | 0.003 | 0 |

The field renderer was not changed.

### Acceptance, point by point

| Acceptance | Result |
| --- | --- |
| Every piece has a catalogue row and a kit-page view | Tests "every piece has a catalogue row..." and "every piece has a view on the kit page". |
| A reviewer names each cover and scatter kind from the unlabelled Mid sheet | For Gate 2: `*_covers_unlabelled.webp`, `*_scatter_unlabelled.webp`. Not judged by the executor. |
| The sample maps read as temperate and snow land, no tile seams at Mid | `temperate_map.webp`, `snow_map.webp`; the border test compares every border of every piece at every stop. The look is for Gate 2 and the owner. |
| Watch, Debug and the gallery unchanged; no kit in the production build; no module outside `src/kits/biomes/` names `biomes.glb` | Their tests pass untouched; test "the kit stays out of the scene and out of the production build". |
| Every pair in both directions and at the four corners; a lone tile; water next to snow | `*_edge_cases.webp`; test "the edge cases need every shape of every pair at every turn"; the snow sample has a river through snow. |
| Budgets | Test "every catalogue row is within the budgets...". |
| Determinism | Two scratch builds give the committed SHA-256; tests on the sample maps and the stress field. |

### Commands and results

Windows 11, Blender 5.2.5, Node and pnpm as in the README, locked dependencies.

| Command | Result |
| --- | --- |
| `python tools/blender/biomes/build.py --blender <blender> --out frontend/specimens/clay` | exit 0; SHA-256 `d77f806f8bbc341a4973850ac68984ca62a5a480e582b3ef9587533f37474b1e` |
| The same build into a scratch folder (`--out <scratch>`), run after it | exit 0; the same SHA-256; `biomes.record.json` and `biomes.catalogue.json` identical byte for byte |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings, all in generated files this task does not touch |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0; `dist/` has no kit page and no biomes file |
| `pnpm --dir frontend run test:schema` | exit 0; 17 and 3 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 202 tests, 202 pass, 0 fail, 0 skipped (12 are ART-05's) |
| `uv sync --directory backend --locked`, then `gen_types.py`, `gen_p3_inspection_types.py`, `gen_v2_inspection_types.py`, `git diff --exit-code` on the generated files | exit 0; no difference |
| `python frontend/tests/kit-biomes-capture.py --chrome <chrome> --out docs/tasks/post-p3.5/evidence/ART-05` (dev server on port 5211) | exit 0; 16 sheets and `report.json` |
| Backend lint, mypy, import-linter, pytest | `NOT_RUN`: the task changes no backend file and the card asks for the frontend and contract commands |

### Deviations

- **The folder name in the page, not in the modules.** `frontend/tests/library.test.mjs`
  (ART-03, read-only here) fails if a module under `frontend/src/` outside the gallery
  contains the word `specimens`, while plan §5 puts the kit files in
  `frontend/specimens/clay/`. The page names the folder in `kits-biomes.html`
  (`data-files`) and the modules read it from there. Accepted at the checkpoint; FE-06
  owns that test.
- **Map copies of scatter are far under their budget** (see "Stress page"), and Mid copies
  keep at most 60 percent of the sculpt, so that the three stops of a small piece differ.
- **The Map stop of the kit page is 56 tiles tall**, about the present island's far stop,
  so far meshes are judged at the size a map shows them. The sheets also enlarge it four
  times. The stress page adds the stop Field (the whole field).
- **The sample layout avoids what the kit cannot draw.** There is no piece for three
  covers at one corner or for a pair the kit does not list. The layout keeps a ring of
  bank round river water and of sand round the sea, and a tile of grass (or snow) between
  the other covers. Open question 3.
- **Ground detail is soft.** A sheet of vertex pigments at 400 triangles a tile cannot
  hold a mark smaller than about a seventh of a tile; single flowers, pebbles and leaves
  are scatter.
- **Determinism check**: run with the family's own `build.py --out <scratch>`, not the
  shared `tools/blender/build.py`, so other families are not rebuilt.
- **Stress numbers come from headless Chrome**, not a visible window; the frame time is
  the time between animation frames there.

### Open questions

1. Plan §3, scatter at Map: lower the budget from 150 to about 70 for a tree and 45 for
   other scatter? At 150 a forest view at the Map stop is over 400,000 triangles. The
   bare winter tree needs about 110 to keep its boughs; it is sparse (0.05 a tile).
2. What does the island budget of 400,000 cover: a view of the present island's size (56
   tiles tall), or a whole 256 x 256 map in view? The second needs covers as field
   pigments and is not reachable with one mesh a tile.
3. Three covers at one corner, and pairs the kit does not list (forest next to water,
   sand next to earth, ice next to frozen ground...). A map generator must either keep to
   the kit's twelve pairs with two covers a corner, as the sample layout does, or a later
   round adds pairs or a general piece. Which, is for the map generator's task.
4. Only runs at 45 degrees are straight. Shallower diagonals are straight pieces joined
   by soft S bends. Enough, or does a later round need 1:2 runs?
5. Covers as meshes or pigments: the proposal above is for the future viewer task.
6. The stress numbers are from one machine and its frame cap of about 164 a second; no
   slower adapter was measured.
7. `library.test.mjs` and the word `specimens`: ART-06 meets the same test; FE-06 will
   revisit it.

### Required fields

1. `base_commit` / `result_commit`: `fa5582d` / `78a3bf1` (kit, page, tests and evidence);
   this Handoff is the commit after it on `task/ART-05-landform-kit`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: yes, by the owner at the checkpoint (2026-12-09): diagonal runs of a
   cover border must read as straight diagonals. No file outside the allowed list changed.
4. `human_interventions`: 4. A change of model and "continue to the checkpoint"; the
   owner's checkpoint verdict with one change; a pause ordered through the coordinator;
   the order to resume.
5. `rework_rounds`: 1. The first edge set crossed every border squarely, so diagonal runs
   were rounded steps; the owner asked for straight diagonals at the checkpoint.
6. `verification`: see "Commands and results". Every command listed there exits 0; 202 frontend tests pass. `NOT_RUN`: backend lint, mypy,
   import-linter and pytest.
7. `open_questions`: the seven above; none blocks review.

## Gate 2 review (coordinator, 2026-12-09)

Reviewer: Claude Code coordinator session (wrote none of this task's code).
Reviewed `c6e89e7` in a detached worktree merged with `origin/main` `ad55b24`.

**Verdict: PASS**, with one look finding for the owner at Gate 3.

Commands, all exit 0:

| Command | Result |
|---|---|
| `uv sync --locked`, `pnpm install --frozen-lockfile` | exit 0 |
| `ruff check`, `ruff format --check`, `mypy src`, `lint-imports --no-cache` | exit 0 |
| `pytest --basetemp <new>` | 1,697 passed, 21 skipped |
| `pnpm lint` / `typecheck` / `build` / `test:schema` | exit 0; lint 0 errors, 5 warnings in generated files as on main |
| `pnpm run test` | 215 pass, 0 fail (main's tests plus this kit's 12) |
| Three type generators, then `git status` | clean |
| `tools/blender/build.py --specimens-out` twice into fresh folders | `biomes.glb` `d77f806f…474b1e` both times, equal to `frontend/specimens/clay/biomes.glb` |

What was checked:

- Library, not scene: only `src/kits/biomes/` reads the kit, the folder is named in
  `kits-biomes.html`, and `dist/` holds no kit file (test-backed).
- The diagonal fix: `temperate_map.webp` shows the river and the bank as straight 45-degree
  runs with soft bends at single steps; the coast follows a line.
- Naming from the unlabelled Mid sheets. Scatter, temperate and snow: every kind can be
  named (conifer, broadleaf, bush, tall grass, flowers, log, boulder, small rocks, reeds;
  snow-laden conifer, bare tree, snow-capped boulder, ice rocks, dry grass). Covers:
  forest floor, bare earth, river water, river bank, sea shallows, beach sand, ice and
  frozen ground can be named.
- **Finding (look, for the owner):** two pairs are hard to tell apart on the plain-table
  sheet at Mid: **grass** (`#8FA575`) and **meadow** (`#9FB278`), and **snow** (`#E7EDF2`)
  and **packed snow** (`#D0D1CC`). On the sample maps they read through context (seam and
  scatter), but alone they are borderline for acceptance item 2. The fix is a pigment change
  in `catalogue.py` and a rebuild; the owner decides whether it is needed.
- Budgets: every row is within plan §3 (test-backed); the stress page holds 400,000 at
  Close, Mid and Map in both landforms.

The owner decides at Gate 3: the look and the two-pair finding; proposal 1 (scatter Map
budget about 70 for a tree and 45 for other scatter), which changes plan §3; and open
questions 2 to 4.

Merge note: if FE-06 merges first, merge `main` with
`git -c merge.directoryRenames=false merge`, so `biomes.*` stays in
`frontend/specimens/clay/` and is not moved to `public/`.

## Rework after Gate 3 (executor, 2026-12-09)

The owner decided two things at Gate 3 on 2026-12-09, relayed by the coordinator. Where
this section and the Handoff above differ (pigments, SHA-256, the scatter budget at Map),
this section holds.

### 1. Grass and meadow, snow and packed snow told apart

Each pair had to be named from `*_covers_unlabelled.webp` at Mid, by day and at night.
Grass stays `#8FA575` (the field's grass); meadow and packed snow moved.

| Cover | Before | Now | Why it reads |
| --- | --- | --- | --- |
| meadow | `#9FB278`, level 0, glaze 0 | `#B9BE6B`, level 0, glaze 0 | A sunlit yellow-green, lighter than grass by day and still lighter at night; its blooms are stronger (white, yellow, pink). |
| packed snow | `#D0D1CC`, level 0.014, glaze 0.1 | `#A4A8A9`, level 0.008, glaze 0.1 | A cool grey, clearly darker than snow by day and at night, with darker trodden marks; it lies lower, so the step down from snow (0.03) shows at the seam. Neutral grey keeps it apart from ice (blue, glazed) and frozen ground (brown). |

A beige grey (`#BDB8AB`, `#A8A397`) was tried first and dropped: by day it read as sand or
soil. The looks around the two clays (`ground.py`: the kneaded lighter and darker tones,
bloom and trodden pigments) moved with them. Nothing else in the kit changed: scatter
meshes are the same triangle for triangle.

The cover table in "Covers as meshes or as field pigments" changes in these two rows only;
`biomes.catalogue.json` (`covers`) has the values, and the test that every swatch border
shows exactly its cover's clay passes.

### 2. Scatter budget at Map (proposal 1, accepted)

`docs/plans/asset-expansion-plan-v0.1.md` §3 (added to this task's allowed files for this
change only): scatter at Map is ≤ 45, a tree ≤ 70, the bare winter tree ≤ 110, with a note
that this is the owner's decision of 2026-12-09 and why.

- `catalogue.py`: `BUDGET` has the lines `scatter`, `tree`, `bare tree` and `ground`;
  `BUDGET_OF` names the kinds on the two tree lines (broadleaf, conifer, snow-laden conifer;
  bare winter tree). Every catalogue row names its line (`budget`).
- `build.py` refuses a piece over its own line. Largest Map copies: tree 61, bare winter
  tree 110, other scatter 43.
- `kit-biomes.test.mjs` has the four lines and which kind is on which written out, and
  checks every row against them.
- No mesh changed for this: the Map copies were already within the new limits.

### Result

- `biomes.glb`: 5,837,632 bytes, 177,173 triangles, SHA-256
  `2a38f6171f873c1fd6a38cdb07db023d66f5d6fbd13abdcb6daaf09ca17187b2`. A second build into
  a scratch folder gives the same SHA-256 and byte-identical record and catalogue.
- Evidence recaptured, all 16 sheets and `report.json` (covers, edge pieces, edge cases,
  maps, and the scatter and stress sheets, whose ground also changed).
- The stress page draws what it drew before (ground and scatter meshes have the same
  triangle counts): temperate 3,076,383 / 378,344 / 378,160 / 254,841 and snow 2,039,341 /
  234,731 / 182,982 / 130,803 at Field / Map / Mid / Close, at the same frame ticks.
- Merged `origin/main` (`ad55b24`) with `git -c merge.directoryRenames=false merge`: no
  conflict. `biomes.glb`, `biomes.record.json` and `biomes.catalogue.json` are in
  `frontend/specimens/clay/`; nothing of the kit is under `frontend/public/`, and `dist/`
  has no kit page and no biomes file.
- **FE-06 was not on `origin/main` yet** when this was done (its branch
  `origin/task/FE-06-watch-starter` was at `9629cd0`). A trial merge of this branch with
  that one (`git -c merge.directoryRenames=false merge-tree --write-tree`, nothing written
  to the branch) is clean and leaves the three `biomes.*` files in
  `frontend/specimens/clay/`. The checks below were not run on that trial merge.

### Commands and results

| Command | Result |
| --- | --- |
| `python tools/blender/biomes/build.py --blender <blender> --out frontend/specimens/clay` | exit 0; SHA-256 above |
| The same build with `--out <scratch>` | exit 0; the same SHA-256 |
| `python frontend/tests/kit-biomes-capture.py --chrome <chrome> --out docs/tasks/post-p3.5/evidence/ART-05` | exit 0; 16 sheets and `report.json` |
| `git -c merge.directoryRenames=false merge origin/main` | exit 0; no conflict |
| `pnpm --dir frontend install --frozen-lockfile`, `uv sync --directory backend --locked` | exit 0 |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings in generated files as on main |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0 |
| `pnpm --dir frontend run test:schema` | exit 0; 17, 3 and 4 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 215 tests, 215 pass, 0 fail, 0 skipped |
| `gen_types.py`, `gen_p3_inspection_types.py`, `gen_v2_inspection_types.py`, `git diff --exit-code` | exit 0; no difference |
| Backend lint, mypy, import-linter, pytest | `NOT_RUN`: no backend file changed |

Result commits: `beae200` (clays, budgets, plan §3, build), `da142e2` (evidence), `a5aba94`
(merge of `origin/main`); this section is the commit after them. Status:
`READY_FOR_REVIEW`. `rework_rounds` is now 2: the second is the owner's Gate 3 decision on
the two cover pairs.


## Gate 2 re-check after the Gate 3 rework (coordinator, 2026-12-09)

Reviewed `eda0620`: the rework (`beae200`, `da142e2`, `05a76c6`) merged with `origin/main`
`e632916` (FE-06 and ART-06 in) using `git -c merge.directoryRenames=false`. `biomes.*` and
`town.*` stay in `frontend/specimens/clay/`; nothing of either kit is under `public/`.

**Verdict: PASS.**

- Look: on the unlabelled Mid sheets, meadow (`#B9BE6B`, yellow-green) now stands apart
  from grass, and packed snow (`#A4A8A9`, grey) from snow, by day and at night. Every cover
  and scatter kind can be named.
- Plan §3 carries the owner's scatter Map budget (45; a tree 70; the bare winter tree 110),
  and the build and the test check it.

| Command | Result |
|---|---|
| `ruff check`, `ruff format --check`, `mypy src`, `lint-imports --no-cache` | exit 0 |
| `pytest --basetemp <new>` | 1,697 passed, 21 skipped |
| `pnpm lint` / `typecheck` / `build` / `test:schema` | exit 0 |
| `pnpm run test` | 262 pass, 0 fail |
| Three type generators, then `git status` | clean |
| `tools/blender/build.py` twice into fresh folders | every family equal in both builds and to the committed files; `biomes.glb` `2a38f617…7187b2` |

The owner's Gate 3 decisions are met; ready to merge.
