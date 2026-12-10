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
