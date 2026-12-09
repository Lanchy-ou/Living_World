# Task ART-06: Town kit, round 1 (pre-industrial small town)

Second task of the [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md)
(accepted by the owner on 2026-12-09). It builds the first town kit for later town maps.
Runs beside ART-05 (landform kit), which owns disjoint files.

## Brief

```text
Task ID / title: ART-06 — Town kit, round 1: pre-industrial small town
Spec baseline (commit SHA): the tip of task/PLAN-asset-expansion that this branch starts
  from (main 5ece39d plus the expansion plan and the biomes/town specimen families).
Executor: Claude Code session on Claude Fable 5.2 (look work).
Goal / non-goals:
  Goal: a clay kit of building modules and street pieces for a pre-industrial small town
  (owner decision, plan §6.3): timber frame, stone walls, thatch and tile roofs. Seen on a
  dev-only kit page. Sources: asset-expansion-plan-v0.1 (all of it);
  asset-library-plan-v0.1 §2; frontend-design-v0.2 §3.2 and §3.3; tools/blender/README.md;
  the ART-02 clay material and light rig; ART-03 and ART-04 (the shelter) as models.
  1. Modules on the tile grid (one tile is one unit; residents are built to height 1.0, a
     doorway must admit one): wall straight, corner, end; wall with door, with window,
     with shutters; in two materials (stone, timber frame with plaster); a second-storey
     variant; roof pieces in thatch and in tile (ridge, slope, gable end, corner) for
     footprints from 2 x 2 to 4 x 3 tiles; chimney; steps; a lean-to.
  2. Assembled houses: three or four houses built only from the modules by a script that
     takes a footprint, storeys and material choices (seeded), for example a cottage, a
     two-storey town house, a workshop with lean-to, a small shop with an open front.
  3. Street pieces: well, wooden fence and gate, stone wall low, market stall, handcart,
     barrel and crate stacks, bench, lamp post (unlit by default), signpost, paved and
     dirt road tiles with their edges.
  4. Distance detail: Close, `_mid` and `_map` meshes for every module, house and street
     piece within the plan §3 budgets. Identical pieces share one mesh and one material;
     the catalogue says which are instancable.
  5. Files (plan §5): tools/blender/town/** builds `frontend/specimens/clay/town.glb`,
     `town.record.json` (the five standard fields only) and `town.catalogue.json` (one row
     per piece: node, group module/house/street, material, footprint in tiles, triangles
     per stop, instancable).
  6. Kit page: `frontend/kits-town.html` with `frontend/src/kits/town/**`: each module and
     piece alone at the three stops by day and night; each house; and a small street scene
     (about 12 x 12 tiles) assembled from the kit by a seeded layout, with residents from
     residents.glb for scale and one at a doorway.
  Non-goals: any Watch, Debug or specimen-gallery change; map legend, map generator or
  world changes; interiors; town residents or clothing; landform pieces (ART-05); lit
  lamps or night lighting changes (paint, do not light).
Lane / depends on: asset expansion, round 1. Parallel with ART-05.
Allowed files / forbidden dependencies:
  - tools/blender/town/** (new family; build.py already lists `town`).
  - frontend/specimens/clay/town.glb, town.record.json, town.catalogue.json (built by the
    scripts only).
  - frontend/kits-town.html, frontend/src/kits/town/**.
  - frontend/tests/kit-town.test.mjs and capture scripts beside it.
  - docs/tasks/post-p3.5/ART-06.md, docs/tasks/post-p3.5/evidence/ART-06/**.
  - Read-only: everything else. In particular do not edit frontend/src/render*/**,
    frontend/src/specimens/**, frontend/specimens.html, vite.config.ts,
    frontend/tests/asset-record.test.mjs, tools/blender/build.py, the library, poses,
    props or residents families, or any committed GLB outside this kit. Kit code may import
    the existing clay material, light rig and stage modules read-only, and the props clay
    kit (tools/blender/props/clay.py) and library helpers (tools/blender/library/kit.py).
  - No new dependencies. No third-party models, textures or generation services.
  - Do not edit docs/spec/, docs/adr/, docs/product/, docs/plans/ or
    docs/spec/open-questions.md; write gaps as open questions in the handoff.
Deliverables: the kit, its catalogue, the kit page and street scene, tests, evidence (webp),
  the handoff.
Acceptance (positive, negative, edge, determinism):
  - Positive: every piece has a catalogue row and a kit-page view; a reviewer names each
    house type and street piece from the Mid sheet without labels; the street scene reads
    as one small town in the island's clay style, not as a different game's look.
  - Negative: Watch, Debug and the specimen gallery are unchanged (their tests pass
    untouched); the production build contains no kit page and no town file; no module
    outside frontend/src/kits/town/ references town.glb (test).
  - Edge: modules meet without gaps at every corner type; a resident fits through each
    door; roofs close over every listed footprint; the Map meshes still read as houses.
  - Budgets: the test checks every catalogue row against plan §3.
  - Determinism: two builds give the committed SHA-256; the houses and the street scene are
    the same for the same seed.
Verification commands: AGENTS.md frontend and contract commands; two Blender builds and
  their SHA-256; the kit-page captures.
Open risks / deferred decisions:
  - Storey height and door size set the scale of every later town; state the numbers and
    why.
  - The style must stay the project's own clay look; do not copy any game's buildings.
```

## Working rules

- One mandatory checkpoint, early: when the stone and timber wall modules, one roof material and one assembled cottage have first builds and stand beside a resident, stop and report with kit-page captures
  (webp, Day and Night, Close, Mid and Map) and a list of what is left. The coordinator shows
  them to the owner and relays the verdict before the rest. The owner's quota resets on
  2026-12-11, so reach the checkpoint quickly and commit and push after every working step;
  nothing on the branch is lost at a reset.
- Blender: `E:\Tools\blender-5.2.5-windows-x64\blender.exe`. Chrome:
  `C:\Program Files\Google\Chrome\Application\chrome.exe` (`--force_low_power_gpu` selects
  the Intel Iris Xe).
- Preview port 5212 for the dev server (another kit task runs at the same time).
- Run the frontend tests after `pnpm --dir frontend build`: one ACC-01 test reads `dist/`
  when it exists.
- Build into scratch folders when checking determinism (`build.py --out <scratch>
  --specimens-out <scratch>`), so the check does not overwrite committed files.
- Commit on `task/ART-06-town-kit`; push; do not open a PR or merge.
- Append the Handoff with the seven required fields when done.

## Checkpoint (2026-12-09, executor)

Reached the mandatory checkpoint; waiting for the owner's verdict before the rest. This is
not the Handoff.

- Built: stone and timber wall modules (plain, door, window, corner, gable for a span of
  2 tiles), a thatch roof (slope, left and right gable ends, ridge, ridge end), an earth
  floor tile, and one cottage (3 x 2 tiles, stone and thatch, seed 61) assembled only from
  the modules by `tools/blender/town/houses.py`.
- Sheets (Day and Night at Close, Mid and Map): `evidence/ART-06/house_cottage.webp`,
  `modules_stone.webp`, `modules_timber.webp`, `modules_thatch.webp`.
- Measures (`tools/blender/town/catalogue.py`): a storey is 1.5 tiles from the ground to the
  wall plate; a doorway is 0.62 wide and 1.3125 high (seven of a storey's eight stone
  courses); walls are 0.14 thick and stand inside the footprint; every roof has a 45-degree
  pitch; thatch hangs 0.25 over the eave and 0.15 over the gable. A resident is 0.50 wide,
  0.32 deep and 1.00 tall.
- Triangles, Close / Mid / Map: cottage 9,688 / 2,846 / 238 (budget 12,000 / 3,000 / 400);
  largest module, the stone gable, 686 / 380 / 4 (budget 1,500 / 400 / 60). `town.glb` holds
  20,744 triangles in 746 KB. Three builds gave the same SHA-256 (`50085d90...8f31`).
- Checks run: `node --test tests/kit-town.test.mjs` (7 pass), `pnpm lint` (no errors),
  `pnpm typecheck`. Not yet run: the full frontend test suite after a build, the contract
  commands.
- Look at it: `pnpm --dir frontend exec vite --host 127.0.0.1 --port 5212 --strictPort`,
  then `/kits-town.html?set=house_cottage` (also `modules_stone`, `modules_timber`,
  `modules_thatch`; `&height=4` frames nearer than Close, `&piece=N` centres one piece).
- Left: shutters, wall end and second-storey variants; tile roof; roof corner (hip) pieces
  and the 3-tile span; chimney, steps, lean-to; three more houses; all street pieces; the
  seeded 12 x 12 street scene; smooth shading across the joint of two free-standing modules
  (a house is already welded); the remaining tests, evidence and the Handoff.
