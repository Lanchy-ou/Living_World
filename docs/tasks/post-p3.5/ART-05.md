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
