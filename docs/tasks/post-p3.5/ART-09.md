# Task ART-09: Town kit, round 2 (bridges, workshops and a market)

Second town round of the [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md).
On 2026-12-10 the owner asked for more asset-library work running in parallel, which opens
the later rounds the plan §4 kept waiting. It runs beside [ART-08](ART-08.md) (landform
round 2), which owns other files.

Round 1 ([ART-06](ART-06.md), [ART-07](ART-07.md)) built the pre-industrial town kit in
`tools/blender/town/`. The generated map demo ([MAP-01](MAP-01.md)) reads its exact output,
and it has no bridge (MAP-01 open question 2: towns never sit on both sides of a river).
So this round is a new specimen family, `village`, and leaves the town family and its files
byte for byte as they are.

## Brief

```text
Task ID / title: ART-09 — Town kit, round 2: bridges, workshops and a market
Spec baseline (commit SHA): 4d03632 (main after FE-07, #102).
Executor: Claude Code session on Claude Fable 5.2 (look work).
  Gate 2: Claude Code (coordinator). Gate 3: the owner looks at the sheets.
Goal: more pieces for the same pre-industrial small town, in the same style, tile grid,
  budgets and file shape as ART-06, seen on a dev-only kit page. The new buildings reuse
  the round 1 modules (walls, roofs, `roofPlan`, `shellPlan`) where they fit; new modules
  only where a building needs them.
  Sources: asset-expansion-plan-v0.1 (all of it, §3 budgets); ART-06's and ART-07's cards,
  Handoffs and kit (tools/blender/town/**, frontend/src/kits/town/**), which this kit
  imports read-only; MAP-01's Handoff (open question 2); frontend-design-v0.2 §3.2, §3.3;
  tools/blender/README.md.
  1. Crossings: a timber footbridge and a stone arch bridge, each spanning 1, 2 and 3 tiles
     of river water with abutments on the banks, wide enough for a resident (1.0 tall) to
     walk across, plus a ford (stepping stones) for one tile. They sit on ART-05's river
     water and bank covers at the kit's ground level.
  2. Workshops and trades: a smithy (open forge, anvil, quench trough, chimney), a
     carpenter's shed (sawhorse, timber stack), a watermill (wheel on the river side) and
     a barn; each a whole assembled building whose footprint is a whole number of tiles
     from 2 x 2 to 4 x 3, doorways admitting a resident.
  3. An inn: two storeys, a hanging sign (no lettering), benches outside.
  4. A market set beyond round 1's stall and handcart: a covered market hall (open sides,
     about 3 x 2), a produce stall with crates of goods, a water trough, a notice board
     (blank), and a small square's centrepiece (a stone cross or a plain fountain basin).
  5. Distance detail: Close, `_mid` and `_map` meshes for every piece within plan §3
     (module, assembled house, street piece rows); identical pieces share one mesh and one
     material; the catalogue says which are instancable.
  6. Files: `tools/blender/village/**` builds `frontend/specimens/clay/village.glb`,
     `village.record.json` (the five standard fields only) and `village.catalogue.json`
     with ART-06's row shape (group module/house/street, material, footprint, doors,
     triangles per stop, instancable), plus a `crossing` group for bridges and ford with
     their span. `tools/blender/build.py` already lists `village` as a specimen family
     (the card commit).
  7. Kit page: `frontend/kits-village.html` with `frontend/src/kits/village/**`: each piece
     alone at the three stops by day and night; a 16 x 12 scene from a seeded layout with
     a river crossed by both bridges and the ford, the smithy and mill by the water, the
     inn and the market hall on a square, round 1 houses around them, residents from
     residents.glb for scale and one crossing a bridge.
Non-goals: any change to `tools/blender/town/**` or `frontend/specimens/clay/town.*` (they
  must stay byte-identical); interiors; lettering; lit lamps; Watch, Debug, the gallery,
  render3d, the MAP-01 page and its tests; world, content, backend; landform pieces
  (ART-08); animals, carts that move, boats.
Allowed files:
  - `tools/blender/village/**`;
  - `frontend/specimens/clay/village.{glb,record.json,catalogue.json}` (built only);
  - `frontend/kits-village.html`, `frontend/src/kits/village/**`;
  - `frontend/tests/kit-village.test.mjs` and capture scripts beside it;
  - `frontend/tests/kit-town.test.mjs`: only a one-line exemption for `src/kits/village/`
    in its check of who reads the town kit, if the village page imports town kit code
    (as MAP-01 did);
  - `docs/tasks/post-p3.5/ART-09.md`, new `docs/tasks/post-p3.5/evidence/ART-09/**`.
  Read-only: everything else. ART-08 edits `tools/blender/lands/**`,
  `frontend/src/kits/lands/**` and `kit-biomes.test.mjs` at the same time.
  No new dependencies; no third-party models, textures or generation services.
Acceptance:
  1. Every piece has a catalogue row and a kit-page view; a reviewer names each building
     and piece from the Mid sheet without labels; the scene reads as one town with round 1.
  2. A resident walks a bridge deck and stands in every doorway without clipping (sheet).
  3. Budgets: the test checks every catalogue row against plan §3.
  4. Negative: `town.glb` and every other committed GLB are unchanged; the production
     build has no village page or file; no module outside `src/kits/village/` names the
     village files (test).
  5. Determinism: two Blender 5.2.5 builds give the committed SHA-256; record and catalogue
     match the build.
  6. Day and Night sheets at Close, Mid and Map under `evidence/ART-09/`.
  7. All AGENTS.md frontend checks pass; backend and contract untouched.
Verification: `tools/blender/village/build.py` twice into fresh directories with
  `E:\Tools\blender-5.2.5-windows-x64\blender.exe`; the frontend commands of AGENTS.md.
```

## Working rules

- Commit on `task/ART-09-village-kit` and push after every working step. Do not open a PR
  or merge.
- Checkpoint: after the first Mid sheet of the two bridges and one workshop, tell the
  coordinator, who shows it to the owner. Stop there until the reply.
- Never hand-edit generated files; rebuild them. Code, comments and docs in English.
- When done, append a Handoff with the seven required fields, and tell the coordinator.

## Checkpoint 1 (2026-12-10): bridges, ford and smithy

Sheets: `evidence/ART-09/crossings_s1.webp`, `crossings_s2.webp`, `crossings_s3.webp` and
`house_smithy.webp` (Close, Mid and Map, by day and at night; Map also enlarged four times).
Made with `python frontend/tests/kit-village-capture.py --chrome <Chrome> --out
docs/tasks/post-p3.5/evidence/ART-09 --only crossings_s1 crossings_s2 crossings_s3 house_smithy`
against `pnpm --dir frontend exec vite --host 127.0.0.1 --port 5231 --strictPort`.

- Crossings: a timber footbridge (plank ramps, handrails, trestles between water tiles) and
  a stone arch bridge (one segmental arch per water tile, cutwaters between them, parapets,
  the road rising over each bank tile), at spans 1, 2 and 3, on ART-05's river water and
  bank covers. A resident stands on each deck.
- Ford: seven stepping stones over one water tile (catalogue only so far; its sheet comes
  with the street pieces).
- Smithy: a 3 x 2 stone, tile-roofed shop with an open bay and a door to the front, and a
  one-tile forge yard at its right gable: an open forge in the foot of a tall chimney stack,
  coals painted glowing, bellows, an anvil on a block and a quench trough. Footprint 4 x 2.
- Budgets hold (Close / Mid / Map triangles): `crossing_timber_s3` 2026 / 606 / 88,
  `crossing_stone_s3` 5424 / 1627 / 130, `ford` 1024 / 380 / 14, `house_smithy`
  9594 / 2840 / 158.
- Assumption to confirm (open question for the Handoff): assembled crossings are held to
  plan §3's house line (12000 / 3000 / 400) and the ford to the street line
  (1500 / 400 / 60); each catalogue row names its `budget`.
- Known to fix after the checkpoint: the anvil reads as a pot at Mid; the roof's verge
  pokes past the forge stack; the stone bridge's Map form is a plain slab with notches.
