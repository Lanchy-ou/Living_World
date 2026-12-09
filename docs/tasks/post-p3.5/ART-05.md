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
