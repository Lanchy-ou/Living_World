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
