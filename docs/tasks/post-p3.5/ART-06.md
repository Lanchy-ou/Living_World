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

## Handoff

### Checkpoint verdict

The owner looked at the checkpoint sheets on 2026-12-09 and gave **PASS**: the scale (a
storey of 1.5 tiles, a doorway 0.62 wide and 1.3125 high, 45-degree roofs) and the look of
the stone and thatch cottage are accepted. The coordinator passed the verdict on with the
instruction to carry on through the rest of the card. Nothing accepted at the checkpoint
was changed afterwards: the cottage keeps its plan and seed (61). Its Close count rose
from 9,688 to 9,848 triangles because the stone gable now follows the stone courses.

### What changed

**The kit (`tools/blender/town/`, a new family).** `tools/blender/build.py` already lists
`town` among the dev-only families and runs every `*/build.py`; it needed no change.

- `catalogue.py` (pure data, no Blender): the measures, the budgets, and one entry for every
  piece. `rows()` writes the catalogue rows.
- `shapes.py`: shared forms (grids, beams, boxes, board panels) that repeat every tile, so
  two modules side by side meet in shape and pigment.
- `walls.py`: stone and timber-frame walls. `roofs.py`: thatch and tile roofs. `parts.py`:
  floor, chimney, steps, lean-to. `street.py`: the street pieces. Each has a far form for
  the Map copy.
- `houses.py` (pure Python): `plan(spec)` turns a house's entry (footprint, wall materials
  per storey, roof, seed, extras) into module placements and its doors, with a seeded RNG.
- `sculpt.py` builds every node in Blender; `build.py` runs it in Blender and writes
  `town.glb`, `town.record.json` and `town.catalogue.json`, and refuses a piece over budget.

**68 pieces: 45 modules, 4 houses, 19 street pieces.** Each has a Close mesh, `_mid` and
`_map`. `town.glb` is 2,985,516 bytes with 82,441 triangles; one material; one mesh per
node, so every row is `instancable`.

| Group | Pieces |
|---|---|
| Walls, per material (`stone`, `timber`) | `wall_<m>` (straight), `_door`, `_window`, `_shutters`, `_upper`, `_upper_window` (second storey), `_corner`, `_end`, `_gable_s2`, `_gable_s3`; and `wall_timber_open` (open shop front with counter and awning) |
| Roofs, per material (`thatch`, `tile`) and span (2 or 3 tiles deep) | `roof_<r>_slope_s<n>`, `_gable_s<n>_l` and `_r` (gable ends), `_corner_s<n>` (hip corner), and `roof_<r>_ridge`, `_ridge_end` |
| Parts | `floor_earth`, `chimney_stone`, `steps_stone`, `lean_to` |
| Houses | `house_cottage` (3 x 2, stone, thatch, chimney), `house_townhouse` (3 x 2, two storeys: stone below and timber above, tile, chimney, steps), `house_workshop` (4 x 3, timber, thatch, lean-to with firewood), `house_shop` (2 x 2, timber, hipped tile roof, open front, side door) |
| Street | `well`, `stall`, `handcart`, `barrels`, `crates`, `bench`, `lamp_post` (unlit), `signpost`, `fence`, `fence_gate`, `fence_post`, `wall_low`, `wall_low_pier`, `road_paved`, `road_paved_edge`, `road_paved_corner`, `road_dirt`, `road_dirt_edge`, `road_dirt_corner` |

**Measures and why** (all in `catalogue.py`; a resident is 0.50 wide and 1.00 tall):

- Storey 1.5 tiles to the wall plate: eight stone courses of 0.1875, so a resident stands
  inside with headroom and a two-storey house (3.0 plus roof) stays readable at Mid.
- Doorway 0.62 x 1.3125: seven of the eight courses, 0.12 wider than a resident. The steps
  raise a door by 0.06 and still leave 1.25.
- Walls 0.14 thick, standing inside the footprint; the outer face is on the tile edge.
- Every roof has a 45-degree pitch, so a roof's height is half its span and the same slope
  section serves every depth. Thatch: 0.28 thick, 0.25 over the eave, 0.15 over the gable.
  Tile: 0.09 thick, 0.18 over the eave, 0.08 over the gable.
- A module stands by one rule, named in its row's `stands`: `edge` (on a tile edge, front
  toward -Y at turn 0), `corner`, `end` (on the wall's middle, turned 180 for a left end),
  `plate` (on the wall plate), `roof` (with `mount`, the height against the plate), `door`,
  `tile`. Turns are 0, 90, 180, 270. A placement `[node, x, y, z, turn]` maps to three.js as
  `position (x, z, -y)`, `rotation.y = turn`.
- Rows carry what a scene needs and no more: `height` (walls), `opening` (door and shop
  front), `mount` (roof pieces, chimney), and for a house `storeys`, `seed`, `roof`,
  `modules` (its placements) and `doors`. The kit page holds no geometry constants.

**Triangles, Close / Mid / Map.** Budgets: module and street 1,500 / 400 / 60; house
12,000 / 3,000 / 400.

| Piece | Close | Mid | Map |
|---|---|---|---|
| Largest module at Close: `roof_tile_corner_s3` | 1,328 | 379 | 6 |
| Largest module at Mid: `wall_stone_gable_s3` | 776 | 380 | 1 |
| `house_cottage` | 9,848 | 2,845 | 130 |
| `house_townhouse` | 11,202 | 2,832 | 260 |
| `house_workshop` | 9,788 | 2,846 | 260 |
| `house_shop` | 4,894 | 1,457 | 130 |
| Largest street piece: `handcart` | 884 | 379 | 16 |

Every row's counts are in `town.catalogue.json` and are checked by the test. Mid copies are
made by Decimate to 95 % of the budget at most; Map copies are hand-built far forms.

**Kit page (`frontend/kits-town.html`, `frontend/src/kits/town/`).** A dev-only page on the
Watch stage (`openStage`), on a flat grass field. `kits-town.html` names the files folder
(`data-files`), so no module under `src/` names the dev-only folder.

- `sets.ts`: 32 sets. `walls_<m>_1..3`, `roofs_<r>_1..3`, `parts`, `street_1..6` show each
  piece alone beside a resident; `house_<name>` shows each house with a resident on its
  doorstep and one beside it; `footprints_<roof>_1..4` show bare shells with a roof over
  each listed footprint (2 x 2, 3 x 2, 4 x 2, 3 x 3, 4 x 3 gabled; 2 x 2, 4 x 2, 3 x 3
  hipped) in both roof materials; `street_scene` is the seeded scene.
- `assembly.ts`: `roofPlan` and `shellPlan`, the same roof rule as `houses.py`; a test holds
  the two together.
- `street.ts`: `streetScene(rows, seed)`, a 12 x 12 scene from a mulberry32 seed (default
  9): three houses along a paved street and one turned to face a paved square, a dirt lane
  and a dirt path, road edges and corners on the open sides, a low wall with piers along
  the square's south side, a fenced garden with a gate, the well, two stalls, bench, lamp post,
  signpost, barrels, crates, handcart, and five residents: one on a doorstep, one at a
  stall, one at the well, one on the street, one on the lane.
- `scene.ts`, `main.ts`: queries `set`, `level` (`Close`, `Mid`, `Island` for Map), `hour`,
  `height` (frame height in tiles), `piece` (centre one piece), `at=x,y` (centre a point),
  `bare=1` (no controls).

**Tests (`frontend/tests/kit-town.test.mjs`, 13 tests).** They read the GLB's triangles and
cast rays through placed modules:

- record (five fields, SHA-256, triangle total), one row per mesh node and the reverse;
  every piece the card lists is present; budgets for every row at three stops; one
  material, one primitive per node;
- a resident fits every doorway (also on the steps), and the doorway is really open;
- any two wall modules of a material meet without a gap at their joint (ground and upper
  storey, both orders);
- walls close round every corner at each of the four turns, in both materials, for a bare
  shell and for all four houses, including the storey on a storey;
- roofs close over every listed footprint, in both materials, gabled and hipped, by rays
  from above (more than 2,000 per roof, denser on the joints), and the gable walls close
  the ends up to the roof;
- the kit page's roof rule equals each house's roof placements; a house holds modules only;
- each house's door node is on its footprint edge and equals the row's `doors`; the Map
  copy keeps the house's box and has a roof over it;
- the kit page shows every row; the street scene is equal for the same seed, differs
  between seeds, holds every house and street piece, stays on its tiles, and has a
  resident on a doorstep;
- negative: only `src/kits/town/` names the kit's files, no kit module names the dev-only
  folder, `index.html` and `vite.config.ts` do not mention the page, and `dist/` holds no
  town or kit file.

**Evidence (`docs/tasks/post-p3.5/evidence/ART-06/`).** One sheet per set, 32 sheets, each
with Day and Night at Close, Mid and Map (Map also enlarged four times). The street scene's
sheet has Close frames at the doorstep resident (day and night) and at the middle. The three
checkpoint sheets `modules_stone`, `modules_timber`, `modules_thatch` are replaced by the
`walls_*` and `roofs_*` sheets. Capture script: `frontend/tests/kit-town-capture.py`.

Look at it: `pnpm --dir frontend exec vite --host 127.0.0.1 --port 5212 --strictPort`, then
`/kits-town.html?set=street_scene&level=Mid`.

### Commands and results

| Command | Result |
|---|---|
| `python tools/blender/town/build.py --blender <Blender 5.2.5> --out <scratch>`, twice | exit 0 both; the two `town.glb` files and both JSON files are equal, and equal to the committed files |
| SHA-256 `town.glb` | `7572860388df53cda36728e9cde419a5820ac03c02a3be4c18250940ec95864b` |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings, all in generated files this task did not touch |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0 |
| `pnpm --dir frontend run test:schema` | exit 0; 17 and 3 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 203 tests, 203 pass (13 of them this kit's) |
| The three `gen_*_types.py` scripts, then `git diff --exit-code` | exit 0; no difference |
| `python frontend/tests/kit-town-capture.py --chrome <Chrome> --out docs/tasks/post-p3.5/evidence/ART-06` | exit 0; 32 sheets, no page error |
| `uv run --directory backend ruff check .`, `ruff format --check .`, `mypy src`, `lint-imports --no-cache` | exit 0 each (358 files formatted, 217 source files, 14 contracts kept) |
| `uv run --directory backend pytest --basetemp <new>` | exit 0; 1,675 passed, 21 skipped |

Watch, Debug and the specimen gallery are untouched: their tests are part of the 203 and no
file of theirs changed. Every changed file is inside the card's allowed list.

### Deviations

- A hipped roof needs a ridge of 0 tiles (a square footprint) or of 2 tiles and more. The
  ridge end closes one end only, so a ridge of exactly one tile (3 x 2, 4 x 3 hipped) has
  no piece. Gabled roofs cover all five listed footprints in both materials; hipped roofs
  cover 2 x 2, 4 x 2 and 3 x 3. `roofPlan` refuses the other two. Open question 1.
- The roof "corner" of the card is built as a hip corner. A roof over an L-shaped plan
  (a valley) is not in the kit: every listed footprint is a rectangle.
- The second-storey variant is two pieces per material, plain and with a window. There is
  no upper door or upper shutters.
- A door leaf stands ajar inside its doorway; there is no closed-door variant.
- The lean-to is lower than a storey (1.28 at the wall, 0.98 at the posts), so it reads as
  a shed and a resident (1.00) stands under its high side only.
- Free-standing modules are not welded to each other (a house is). Their sections repeat,
  so shape, pigment and shading meet; the baked shade is per module, and may differ faintly
  at a joint of two free-standing modules.
- Extra pieces beyond the card's list, needed to close a run: `fence_post`,
  `wall_low_pier`, `road_*_corner`, `floor_earth`.
- Mid copies are decimated, not hand-built. Thatch loses its even flutes at Mid and looks
  dented from near; at the Mid stop's own distance it reads as thatch.

### Open questions

1. Hipped roofs over 3 x 2 and 4 x 3 need a one-tile ridge closed at both ends. Add that
   piece in round 2, or leave those footprints gabled only?
2. Which scene task places houses, and from what data? The kit gives placements and doors
   in the catalogue, but no spec says which display-envelope field puts a house on a tile.
   The kit page is the only reader until that is decided.
3. Should a house's interior ever show? A house is a closed shell with an earth floor and a
   dark inside behind doors and windows; no furniture, no roof-off view.
4. The lamp post is unlit by the plan's rule ("paint, do not light"). If a lit night look is
   wanted later, it is a painted glow on a second node, as the campfire has.
5. Is the lean-to's height right as a shed, or should it be a full storey for a resident to
   work under?
6. `tools/blender/README.md` does not describe the `town` family. It is outside this card's
   allowed files.
7. The branch is based on `fa5582d`; `main` has moved since. It needs a merge of `main`
   before review.

### Required fields

1. `base_commit` / `result_commit`: `fa5582d` / `8540e06` for the work; the commit that
   adds this Handoff follows it on `task/ART-06-town-kit`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no. The checkpoint's scale was accepted by the owner on 2026-12-09
   without change.
4. `human_interventions`: 4. The coordinator pointed out that kit modules must not name the
   dev-only folder (fixed in `1a0ab80`); the owner gave the checkpoint verdict; the
   coordinator paused the task on the owner's instruction and later resumed it.
5. `rework_rounds`: 0 after review (no Gate 2 yet). Before it: the folder name moved to the
   page; and the new ray tests found the open shop front had no sill at its joint with a
   plain wall, which was added.
6. `verification`: see "Commands and results". `NOT_RUN`: naming the pieces from unlabelled
   sheets by a reviewer; a second machine's build.
7. `open_questions`: the seven above. 1 and 5 are for the owner; 2 to 4 for the scene and
   spec work; 6 and 7 for the coordinator.

## Gate 2 review (coordinator, 2026-12-09)

Reviewer: Claude Code coordinator session (wrote none of this task's code).
Reviewed `d12a163` in a detached worktree merged with `origin/main` `ad55b24` (this answers
open question 7: the merge is clean).

**Verdict: PASS.**

Commands, all exit 0:

| Command | Result |
|---|---|
| `uv sync --locked`, `pnpm install --frozen-lockfile` | exit 0 |
| `ruff check`, `ruff format --check`, `mypy src`, `lint-imports --no-cache` | exit 0 |
| `pytest --basetemp <new>` | 1,697 passed, 21 skipped |
| `pnpm lint` / `typecheck` / `build` / `test:schema` | exit 0; lint 0 errors, 5 warnings in generated files as on main |
| `pnpm run test` | 216 pass, 0 fail (main's tests plus this kit's 13) |
| Three type generators, then `git status` | clean |
| `tools/blender/build.py --specimens-out` twice into fresh folders | `town.glb` `75728603…5864b` both times, equal to `frontend/specimens/clay/town.glb` |

What was checked:

- Library, not scene: only `src/kits/town/` reads the kit, the folder is named in
  `kits-town.html`, and `dist/` holds no kit file (test-backed). The page reuses
  `render3d/stage.ts`, `field.ts`, `material.ts` and `description.ts` read-only; FE-06
  keeps every export it uses (`openStage`, `YAW`, `figureMaterial`, `Distance`).
- Naming without labels (the handoff's `NOT_RUN` item): on `street_scene.webp` at Mid and
  Close, each house type (stone cottage with thatch, two-storey townhouse, timber workshop,
  hipped-roof shop) and each street piece (well, stalls, handcart, barrels, crates, bench,
  lamp post, signpost, fence and gate, low wall, paved and dirt roads) can be named.
- Scale: a resident fits every doorway at Close (`house_townhouse.webp`), as accepted at the
  checkpoint; the Map copies keep each house's outline and roof colour.
- The ray tests close walls at every corner and turn, and roofs over every listed footprint.

The owner decides at Gate 3: the look, and open questions 1 (one-tile hip ridge) and 5
(lean-to height). Open question 6 (`tools/blender/README.md` lacks the `town` family) is a
small docs follow-up outside this card.

Merge note: if FE-06 merges first, merge `main` with
`git -c merge.directoryRenames=false merge`, so `town.*` stays in
`frontend/specimens/clay/` and is not moved to `public/`.

## Gate 3 (owner, 2026-12-09)

The owner looked at `street_scene.webp` and `house_townhouse.webp` and signed the look:
**PASS**. Open questions 1 (a one-tile hip ridge for 3 x 2 and 4 x 3 hipped roofs) and 5
(the lean-to's height) are left for a later round; those footprints stay gabled only.
