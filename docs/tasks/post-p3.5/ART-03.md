# Task ART-03: Asset library — catalogue, gallery, deposits and items

First task of the [asset library plan](../../plans/asset-library-plan-v0.1.md) (accepted by
the owner on 2026-12-08). It builds the library's catalogue and specimen gallery, and the
Tier A deposits and items of the frozen starter pack.

## Brief

```text
Task ID / title: ART-03 — Asset library: catalogue, gallery, deposits and items
Spec baseline (commit SHA): be0076e (main after FE-04)
Executor: Claude Code session on Claude Fable 5.2 (coordinator choice, 2026-12-08).
Goal / non-goals:
  Goal: a clay library of the starter-v1 deposits and items, with a catalogue and a
  gallery to review them, in the look of the present island. Sources:
  asset-library-plan-v0.1 §2–§4; starter-content-v0.1 §5.3, §5.4, §5.8, §5.9;
  frontend-design-v0.2 §2.1, §3.2, §3.3; tools/blender/README.md; ART-02's handoff for
  the clay kit and material.
  1. Catalogue. `frontend/public/clay/library.record.json`: one row per specimen with the
     world id it stands for (pack, archetype or instance kind, state), the GLB file, the
     node name, the script, triangle count at each distance copy and the licence (project
     original). The file's SHA-256 is recorded as the present records do, and a test
     checks the committed GLB against it (extend the asset record test).
  2. Library family. `tools/blender/library/` (registered with `tools/blender/build.py`
     like props and residents) builds `frontend/public/clay/library.glb`, a specimen
     library in tile units, Y up, origins at ground contact, `_glaze` attribute as in
     props, with `_mid` and `_map` copies where the scatter rules ask for them. Reuse the
     props clay kit (`props/clay.py`) rather than copying it. Two builds give the same
     SHA-256.
  3. Deposits: the 6 kinds of starter-content §5.8 (clay bank, grass patch, stone
     outcrop, flint scatter, deadwood, vine tangle), each in three states: full, partly
     gathered, empty. Grass and deadwood regrow, so their empty state must read as
     "will come back" (stubble, a fallen trunk), not as gone. Each reads as what it holds
     at Mid, without a label, and stays apart from the present rocks, tufts and woods
     scatter (a stone outcrop is not a rock_a).
  4. Items: the 12 of starter-content §5.4 (stone, flint nodule, sharp flake, branch,
     vine, grass tuft, cord — grass and vine told apart —, clay lump, unfired pot, clay
     pot, stone axe, rotten fruit). Each has a ground specimen and a small ground pile
     (up to three, as `ground_pile`), and is shown carried at a resident's hand anchor
     (`<asset>-apples-hand` in residents.glb) in the gallery. Unfired and fired pot,
     rotten and fresh fruit, grass and vine cord must be told apart in greyscale.
  5. Gallery. A page not linked from the app, `frontend/specimens.html` with code under
     `frontend/src/specimens/**`, served by the dev server. It uses the production stage
     clay material and lighting (`render3d/material.ts`, the stage light rig), and shows
     each catalogue row alone at the Island, Mid and Close stops, by day and at night,
     with its states side by side, on a plain ground tile and beside the existing props
     for scale (a fruit tree, a rock, a resident). The production build must not include
     it.
  6. Library is not scene (plan §2.1). Watch never loads `library.glb`: no module under
     `frontend/src/` outside `specimens/` references it, pinned by a test.
  7. Budgets (plan §2.5): an item at most 1,500 triangles at Close, a deposit at most
     6,000; `_map` copies simplified like the present scatter. Record the numbers.
  Non-goals: structures and new poses (ART-04); residents (CH-02/CH-03); any change to
  the Watch scene, props.glb, residents.glb or their scripts; display envelope or
  replay changes; Tier C studies.
Lane / depends on: asset library, wave 1. Runs beside ACC-01 (disjoint files) and later
  CH-02.
Allowed files / forbidden dependencies:
  - tools/blender/library/**, tools/blender/build.py (registration only),
    tools/blender/README.md (a Library section).
  - frontend/public/clay/library.glb and library.record.json (built by the script only).
  - frontend/specimens.html, frontend/src/specimens/**.
  - frontend/tests/asset-record.test.mjs (extend), new frontend/tests/library*.test.mjs
    and capture scripts.
  - docs/tasks/post-p3.5/ART-03.md, docs/tasks/post-p3.5/evidence/ART-03/**.
  - Read-only: everything else, including frontend/src/render3d/** (import from it, do
    not edit it) and frontend/vite.config.ts. If the gallery cannot be kept out of the
    production build without editing a read-only file, stop and report.
  - No new dependencies. No third-party models, textures or generation services.
  - Do not edit docs/spec/, docs/adr/, docs/product/ or docs/spec/open-questions.md;
    write spec gaps as open questions in the handoff.
Deliverables: the library family, GLB and catalogue; the gallery; tests; evidence sheets
  (webp) of every specimen and state from the gallery; the handoff.
Acceptance (positive, negative, edge, determinism):
  - Positive: every deposit and item of §3 and §4 has its catalogue row and gallery
    view; each is named by a reviewer from the Mid sheet without labels.
  - Negative: Watch and Debug are unchanged (their tests pass untouched; the production
    build has no specimen page and does not fetch library.glb).
  - Edge: the empty states; the smallest items (sharp flake, cord) at Island read as a
    simple mark, not noise; a carried pot or axe does not cross the resident's body.
  - Determinism: two builds give the committed SHA-256; the catalogue test passes.
Verification commands: AGENTS.md frontend and contract commands; two Blender builds and
  their SHA-256; the gallery captures.
Open risks / deferred decisions:
  - The starter spec says what each thing is, not how it looks. Where a look choice
    implies a rule (for example a pot that looks able to hold more than one serving),
    choose the plainer form and write it down as an open question.
  - Fruit and rotten fruit share the apple shape language of props; rotten fruit must
    not change the present apple.
```

## Working rules

- One mandatory checkpoint: when the six deposits (full state) and six of the items have
  first sheets, stop and report with the gallery sheets. The coordinator shows them to the
  owner and relays the verdict before the rest.
- Blender: `E:\Tools\blender-5.2.5-windows-x64\blender.exe`. Chrome:
  `C:\Program Files\Google\Chrome\Application\chrome.exe` (it defaults to the NVIDIA
  adapter; `--force_low_power_gpu` selects the Intel Iris Xe).
- Preview port 5206 for the dev server.
- Commit on `task/ART-03-asset-library`; push; do not open a PR or merge.
- Append the Handoff with the seven required fields when done.

## Checkpoint (2026-12-08)

Stopped here for the owner's verdict, as the working rules require. This section is the
record of that stop: its numbers and looks are those of the checkpoint build (`6ff6a1e`).
The Handoff below has the verdict and the final state.

First sheets exist for every specimen, not only the twelve the checkpoint asks for: the six
deposits in all three states and the thirteen item specimens (ground, pile, carried). They
are in [evidence/ART-03](evidence/ART-03/), made by `frontend/tests/library-capture.py` from
the gallery on the Intel Iris Xe adapter at 1600 x 1000.

- Start with [deposits_full](evidence/ART-03/deposits_full.webp) and
  [items_ground](evidence/ART-03/items_ground.webp). Both have no labels, so they can be
  used for the naming check. Left to right: clay bank, grass patch, stone outcrop, flint
  scatter, deadwood, vine tangle; and stone, flint nodule, sharp flake, branch, vine, grass
  tuft, grass cord, vine cord, clay lump, unfired pot, clay pot, stone axe, rotten fruit.
- One sheet per deposit kind (`deposit_<kind>`: full, partial, empty beside the fruit tree,
  a rock and a resident) and per item (`item_<specimen>`: ground, pile of three, carried
  seen from the front and from the side).
- `pair_cord`, `pair_pot` and `pair_fruit` with their greyscale copies, and `apart_stone`
  and `apart_plants`, which stand the library beside the present rocks, tufts and woods
  scatter.
- Each sheet has Close, Mid and Island rows by day and by night, and a `Detail` row. Detail
  is a gallery-only close-up: an item is about 30 pixels wide at the Close stop.

Measured on this build (SHA-256 `9069d22b...`, the same from two builds): 76,574 triangles
in the file; the largest deposit at Close is the full flint scatter with 4,982 (budget
6,000) and the largest item is the grass cord with 1,096 (budget 1,500).
`evidence/ART-03/report.json` holds the hand check: no point of a carried pot, stone, lump,
flake, cord, tuft or fruit lies inside the resident's body; the branch, vine and axe have 6
to 16 points inside the closed hand, none farther than 0.05 tile from the hand anchor.

Look choices that touch a rule, for the owner to confirm or change:

1. Cord has two specimens, a pale grass cord and a dark vine cord, because a cord takes
   its material from its fibre (starter-content §5.4). The look does not show which is
   stronger.
2. The pot is small and plain, sized for one serving, and has no state with water in it.
3. The stone axe has no wear state.
4. The grass has no seed heads, so that it does not read as food. The empty grass patch
   shows stubble with green shoots, and the empty deadwood keeps its log with a few twigs,
   to say "will come back". The empty clay bank is a dry cracked pan with no water.
5. The rotten fruit is the weakest piece so far: a slumped brown apple with mould spots.

Two points outside the look:

- `library.glb` is in `frontend/public/clay/`, the path this card fixes, so a production
  build copies it to `dist/clay/` although no production module fetches it. The build has
  no specimen page. Keeping the file out of `dist/` needs another folder or a change to
  `vite.config.ts`, which this task may not edit.
- The gallery reads the island outline from `tests/fixtures/display-v2/dialogue.json`
  through the dev server, so that its Island stop is the real one.

## Handoff

### Checkpoint verdict

The owner looked at the checkpoint sheets on 2026-12-08 and answered "continue with the five
changes". Everything else in the sheets was accepted, and `library.glb` stays where this card
puts it.

| Change asked for | What was done |
|---|---|
| 1. Clay bank reads as an orange blob | It is a low bank of turf in the grass pigment. One face is cut into it and shows the red-brown clay under a band of dark soil, with three dug lumps at its foot. Partly gathered, the cut is wider and goes deeper into a lower bank, with one lump. Empty, it is a dry, cracked pale hollow inside a low turf rim. |
| 2. Flint scatter reads as a cookie | The chalk disc is gone. Eight nodules lie half buried in four small chalk patches of different sizes, with grass between them. A taken nodule leaves a grey socket and a few chalk crumbs. |
| 3. No hard plates | The sand disc of the grass patch is gone: each sheaf stands in a little bare earth. Bare ground under the clay bank, the grass and the flint is made by one helper (`kit.soft`): towards its rim it takes the grass pigment and then slips under the ground at a shallow angle along a broken line, so it has no rim and no step. The stone outcrop, the deadwood and the vine tangle never had a base sheet. |
| 4. Rotten fruit | It has the form of the props apple (the same ball, the dark cap in the top dimple, the stem and a leaf), a little slumped and leaning, dark brown with a trace of dull red on one cheek, a withered leaf and four mould spots. `props.glb` is unchanged (same SHA-256). |
| 5. Pots | The unfired pot has the pigment of the clay lump, no glaze, a wall that wanders and a lip that is not level. The fired pot is terracotta orange, smooth, with a darker rim and two scorch marks. In greyscale the fired pot is clearly lighter (`pair_pot-grey`). |

### What changed

**Library family (`tools/blender/library/`).** `catalogue.py` lists the world ids of the
pack and builds the catalogue rows. `kit.py` adds ground sheets, the soft bare-ground patch,
turned vessels, blades, twisted cord and merging to the props clay kit, which it imports from
`props/clay.py`. `deposits.py` and `items.py` hold the sculpts. `sculpt.py` is the Blender
entry and `build.py` the host: it writes `library.glb`, counts the triangles of every node,
refuses a piece over budget and writes `library.record.json`. `tools/blender/build.py` needed
no change: it already runs every `*/build.py`.

**Assets.** `frontend/public/clay/library.glb` (2.5 MB, 88,704 triangles, 80 meshes) and
`library.record.json`, which holds the file's SHA-256, script, triangles and licence like the
other records, and the catalogue under `specimens`: 57 rows.

- 18 deposit rows: 6 kinds x full, partial, empty. Each row has the kind, what it holds, its
  material, its instances and terrain from starter-content §5.8, whether it regrows, the
  state and the store condition it stands for, and triangles at Close, Mid and Island.
- 39 item rows: 13 specimens x ground, pile, carried. Cord has two specimens (grass and
  vine), so the 12 archetypes give 13 specimens. A pile row names the item's mesh and three
  slot transforms; a carried row names the mesh and the hand anchor `<asset>-apples-hand`.

**Gallery.** `frontend/specimens.html` with `frontend/src/specimens/` (`main.ts`,
`gallery.ts`, `sets.ts`, `plot.ts`). It opens the production stage (`openStage`) on a
synthetic bundle, so the clay material, the light rig, the camera stops and the lens are the
production ones. The ground is the island outline with all land as grass (a woods strip for
the two woods deposits). 28 sets: one per deposit kind (three states beside a fruit tree, a
rock and a resident), one per item (ground, pile, carried from the front and the side),
`deposits_full`, `deposits_partial`, `deposits_empty`, `items_ground`, three pair sets and two
sets beside the present rocks and plants. Each set opens at Island, Mid or Close, by day or
at night, and `piece=N` frames one row alone. A fourth level, Detail, is gallery only.

**Tests and tools.** `frontend/tests/library.test.mjs` (5 tests): the catalogue covers the
pack; every row matches the committed GLB and the budgets; every mesh stands on the ground
with the glaze attribute and inside its tile; only the gallery reads the library and the
build configuration names no second entry; the gallery shows every row.
`frontend/tests/asset-record.test.mjs` accepts the catalogue key on the library record and
checks its SHA-256 like the others. `frontend/tests/library-capture.py` makes the sheets.
`tools/blender/README.md` has a Library section.

### Evidence

[evidence/ART-03](evidence/ART-03/) holds 35 sheets and `report.json`, captured from the
final build with headless Chrome on the Intel Iris Xe adapter at 1600 x 1000.

- [deposits_full](evidence/ART-03/deposits_full.webp),
  [deposits_partial](evidence/ART-03/deposits_partial.webp),
  [deposits_empty](evidence/ART-03/deposits_empty.webp) and
  [items_ground](evidence/ART-03/items_ground.webp) carry no labels, for the naming check.
  Order: clay bank, grass patch, stone outcrop, flint scatter, deadwood, vine tangle; and
  stone, flint nodule, sharp flake, branch, vine, grass tuft, grass cord, vine cord, clay
  lump, unfired pot, clay pot, stone axe, rotten fruit.
- `deposit_<kind>.webp` (6) and `item_<specimen>.webp` (13).
- `pair_cord`, `pair_pot`, `pair_fruit`, `apart_stone`, `apart_plants`, each with a
  `-grey` copy; `deposits_full-grey` and `items_ground-grey`.

Every sheet has Close, Mid and Island rows by day and at night (Island also enlarged four
times) and a Detail row.

### Acceptance results

- **Positive.** The catalogue test finds a row for each of the 6 deposit kinds in 3 states
  and each of the 12 item archetypes, and the gallery test finds every row in a set. The
  naming check from the Mid sheet is the reviewer's: the unlabelled sheets are listed above.
- **Negative.** No file outside this card's allowed list changed. The untouched Watch and
  Debug tests pass (183 tests in all). `pnpm --dir frontend build` gives `dist/` with one
  page, `index.html`; no built script or page names `library.glb` or the specimen page.
- **Edge.** The empty states are in `deposits_empty`. At Island the smallest items are a
  single mark a few pixels wide (`items_ground`, Island rows). A carried pot has no point
  inside the resident's body; the axe has 16 of 434 points inside the closed hand, none
  farther than 0.041 tile from the hand anchor (`report.json`; branch 16 of 204 within 0.051,
  vine 6 of 490 within 0.021, every other item 0).
- **Determinism.** Two builds of the library gave
  `21266ee56328578c3383783ab44e538912440aa01232475fc277c408c3415ffe`, the committed value. A
  run of `tools/blender/build.py` for all families gave the committed hashes of `props.glb`
  (`e0a61606...`) and `residents.glb` (`b49d7e26...`) too.
- **Budgets.** Triangles per piece; the build refuses a piece over budget.

| Deposit | Close | Mid | Island |
|---|---|---|---|
| `deposit_clay_bank_full` | 2,978 | 1,340 | 416 |
| `deposit_clay_bank_partial` | 2,484 | 1,116 | 346 |
| `deposit_clay_bank_empty` | 2,236 | 1,006 | 312 |
| `deposit_grass_patch_full` | 4,076 | 1,834 | 570 |
| `deposit_grass_patch_partial` | 3,524 | 1,584 | 492 |
| `deposit_grass_patch_empty` | 3,478 | 1,564 | 486 |
| `deposit_stone_outcrop_full` | 3,156 | 1,419 | 441 |
| `deposit_stone_outcrop_partial` | 1,960 | 882 | 273 |
| `deposit_stone_outcrop_empty` | 1,210 | 544 | 169 |
| `deposit_flint_scatter_full` | 5,730 | 2,578 | 801 |
| `deposit_flint_scatter_partial` | 3,526 | 1,586 | 492 |
| `deposit_flint_scatter_empty` | 1,992 | 896 | 278 |
| `deposit_deadwood_full` | 2,968 | 1,334 | 414 |
| `deposit_deadwood_partial` | 1,400 | 630 | 196 |
| `deposit_deadwood_empty` | 814 | 366 | 111 |
| `deposit_vine_tangle_full` | 4,460 | 2,007 | 604 |
| `deposit_vine_tangle_partial` | 2,754 | 1,239 | 372 |
| `deposit_vine_tangle_empty` | 664 | 298 | 92 |

| Item | Close and Mid | Island |
|---|---|---|
| `item_stone` | 248 | 74 |
| `item_flint_nodule` | 516 | 154 |
| `item_sharp_flake` | 212 | 62 |
| `item_branch` | 392 | 116 |
| `item_vine` | 956 | 286 |
| `item_grass_tuft` | 598 | 178 |
| `item_cord_grass` | 1,096 | 324 |
| `item_cord_vine` | 792 | 236 |
| `item_clay_lump` | 248 | 74 |
| `item_unfired_pot` | 636 | 190 |
| `item_clay_pot` | 636 | 190 |
| `item_stone_axe` | 856 | 256 |
| `item_rotten_fruit` | 678 | 202 |

The largest deposit, the full flint scatter, is 270 triangles under its budget of 6,000. The
library is not in the scene, so no frame time was measured.

### Commands and results

| Command | Result |
|---|---|
| `python tools/blender/library/build.py --blender <Blender 5.2.5> --out <dir>` twice | exit 0, same SHA-256 as the committed file |
| `python tools/blender/build.py --blender <Blender 5.2.5> --out <dir>` | exit 0, the three committed hashes |
| `pnpm --dir frontend lint` | exit 0 (5 warnings in generated files, as on `main`) |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0 |
| `pnpm --dir frontend run test:schema` | exit 0, 20 checks |
| `pnpm --dir frontend run test` | exit 0, 183 tests pass |
| `gen_types.py`, `gen_p3_inspection_types.py`, `gen_v2_inspection_types.py`, then `git status` | no generated file changed |
| `python frontend/tests/library-capture.py --chrome <Chrome> --out docs/tasks/post-p3.5/evidence/ART-03 --grey ...` | exit 0, no page error, 28 sets |
| Backend commands (ruff, mypy, import-linter, pytest) | NOT_RUN: no backend file changed |

### Deviations

1. **Thirteen item specimens for twelve archetypes.** Cord has a grass and a vine specimen,
   because the card asks for the two to be told apart.
2. **Items have no `_mid` copy.** They follow the apple of the props: drawn in full at Mid,
   with a `_map` copy. Deposits have both copies.
3. **A gallery-only Detail level.** An item is about 30 pixels wide at the Close stop, too
   small to judge a sculpt. Detail moves the production camera closer; it changes nothing
   else and is labelled as gallery only on every sheet.
4. **The gallery reads a test fixture.** It takes the island outline from
   `tests/fixtures/display-v2/dialogue.json` through the dev server, so that its Island stop
   is the real one. The ART-02 harness does the same.
5. **The grass pigment is copied.** `GRASS` in `library/kit.py` repeats the grass cover
   pigment of `frontend/src/render3d/field.ts`, which this task may not edit and Python
   cannot import. The README says to change them together.
6. **Change 1, partial state.** The verdict says "a deeper, smaller cut". I read it as: the
   cut goes deeper and the bank left is smaller. If the cut itself should be smaller, it is
   one line in `deposits.clay_bank`.
7. **`tools/blender/build.py` is not edited.** It finds the new family by itself.

### Open questions

1. **`library.glb` in the production build.** The file is in `frontend/public/clay/`, as
   this card fixes, so `vite build` copies it and its record (2.5 MB) to `dist/clay/`. No
   production module fetches it and the build has no specimen page. Keeping it out of
   `dist/` needs another folder or a change to `vite.config.ts`; the owner chose to leave it
   for now.
2. **Looks that touch a rule** (the plainer form was chosen each time; the owner accepted
   the sheets): two cord specimens whose look does not show which is stronger; a small plain
   pot for one serving with no state holding water; no wear state of the stone axe; grass
   without seed heads; empty grass as stubble with green shoots and empty deadwood as the
   log with twigs; an empty clay bank with no water in it.
3. **Bare ground assumes grass.** The clay bank, the grass patch and the flint scatter blend
   into the grass pigment. All their instances stand on grass in starter-content §5.8. A
   later pack that puts one on another cover needs another edge pigment.
4. **Carried size.** Carried items are shown at 0.6 to 0.62 of their ground size, as FE-04
   shows carried apples. Whether Watch shows carried items at all, and at what size, is for
   the task that brings the library into the scene.
5. **Catalogue fields.** `instances`, `terrain`, `regrows` and `when` repeat
   starter-content §5.8 and §5.6 by hand in `catalogue.py`; nothing reads the pack file. The
   frontend test pins which kind holds which archetype.
6. **Naming check.** "Each is named by a reviewer from the Mid sheet without labels" is for
   Gate 2; the executor cannot do it for its own work.

### Required fields

1. `base_commit` / `result_commit`: `be0076e` (card commit `ce629aa`) / `61fb62f`, plus the
   commit that adds this Handoff.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no.
4. `human_interventions`: 3. The coordinator restarted the first turn to switch the model;
   the owner paused and resumed the work once; the owner gave the checkpoint verdict with
   five changes.
5. `rework_rounds`: 1, after the checkpoint. Root causes: the first sculpts put deposits on
   base sheets with a crisp rim, painted the whole clay bank in the clay pigment, and let
   the rotten fruit and the unfired pot drift from the apple and from the clay lump.
6. `verification`: see Commands and results. Library build twice and the full family build:
   exit 0, committed hashes. Frontend lint, typecheck, build: exit 0. `test:schema`: 20
   checks. `test`: 183 pass, 0 fail. Contract regeneration: no diff. Capture: exit 0.
   `NOT_RUN`: backend ruff, mypy, import-linter and pytest (no backend change); frame-time
   measurement (the library is not in the scene).
7. `open_questions`: 6, listed above; none blocks review.

## Gate 2 review

Reviewer: Claude (coordinator), independent of the executor. Reviewed `bee8c77`
in a separate worktree on 2026-12-08.

**Verdict: PASS.**

Independent checks, with locked dependencies:

| Check | Result |
|---|---|
| `pnpm --dir frontend install --frozen-lockfile`, `uv sync --directory backend --locked` | exit 0 |
| `pnpm --dir frontend lint` | exit 0, 0 errors (5 warnings in generated files, present on `main`) |
| `pnpm --dir frontend typecheck`, `build`, `run test:schema` | exit 0 |
| `pnpm --dir frontend run test` | exit 0, 183 pass |
| The three type generators, then `git diff` | no change |
| `python tools/blender/build.py --blender <Blender 5.2.5> --out <dir>`, twice | exit 0; `library.glb` `21266ee5...`, `props.glb` and `residents.glb` equal to the committed files in both builds |
| `library.record.json` from both builds | equal to the committed file except line endings (the builder writes CRLF on Windows, as the props family does; `.gitattributes` stores LF) |
| `dist/` after the build | no script or page names `library.glb` or the specimen page |

Scope: every changed file is in the card's allowed list. `asset-record.test.mjs`
is extended only to accept the library's `specimens` field. No render3d,
vite config, spec or Watch/Debug file changed.

Look: the final sheets carry out the five checkpoint changes. The clay bank is a
turf bank with a cut clay face and dug lumps; the flint is nodules half buried
in small chalk patches; the deposits have no hard base plates; the rotten fruit
is the props apple slumped, brown and spotted; the unfired pot is matte clay and
the fired pot lighter terracotta, also in greyscale. Naming from the Mid sheet
without labels: all six deposits in all three states are named. Items are named
at Close; at Mid the small stone items and the grass tuft and grass cord are
told apart by colour and outline only (open question 6 below).

Open questions entered in `docs/spec/open-questions.md` as OQ-ART-03-1, items
1 to 5 from the handoff and item 6 from this review. Deviations 1 to 7 are
accepted.
