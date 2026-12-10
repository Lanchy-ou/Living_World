# Task ART-07: Town kit follow-ups and the Blender README

Small follow-up to [ART-06](ART-06.md) (town kit) and [ART-05](ART-05.md) (landform kit).
The owner passed ART-06 on 2026-12-09 and left two items for the next round; the owner
started this round on 2026-12-10. The README item is a gap the coordinator found in review.
ART-05's open question 3 (three covers at one corner) belongs to the map generator and is
not in this task.

## Brief

```text
Task ID / title: ART-07 — Town kit follow-ups and the Blender README
Spec baseline (commit SHA): 34e83fa (main after #98).
Executor: Claude Code session on Claude Fable 5.2 (look work).
  Gate 2: Claude Code (coordinator). Gate 3: the owner looks at the new sheets.
Goal:
  1. One-tile hip ridge. A hipped roof whose ridge is exactly one tile long (3 x 2 and
     4 x 3 footprints) has no piece today; `roofPlan` refuses those two (ART-06 open
     question 1). Add the piece(s) so hipped roofs cover all five listed footprints in
     thatch and tile, at Close, Mid and Map.
  2. Lean-to height. The lean-to stands 1.28 at the wall and 0.98 at the posts, so a
     resident (1.00 tall) fits under its high side only. Raise it so a resident stands
     under the whole roof, still clearly lower than a storey, and keep it fitting the
     workshop house.
  3. `tools/blender/README.md`: it still says no specimen family is built yet. Add the
     `biomes` and `town` families (entry points, outputs under
     `frontend/specimens/clay/`, kit pages `kits-biomes.html` and `kits-town.html`, and
     the merge note that kits stay dev-only).
Non-goals: new modules or houses beyond what goals 1 and 2 need; the map generator;
  the biomes kit; frontend Watch changes.
Allowed files: `tools/blender/town/**`, `tools/blender/README.md`,
  `frontend/specimens/clay/town.{glb,record.json,catalogue.json}`, `frontend/src/kits/town/**`,
  `frontend/kits-town.html`, `frontend/tests/kit-town.test.mjs`,
  `docs/tasks/post-p3.5/ART-07.md`, new `docs/tasks/post-p3.5/evidence/ART-07/**`.
Acceptance:
  1. `roofPlan` accepts hipped 3 x 2 and 4 x 3 in both materials; the kit page shows them.
  2. A resident stands under the whole lean-to roof; the workshop house still assembles.
  3. Triangle limits of asset-expansion-plan-v0.1 §3 hold for every new or changed piece.
  4. Two Blender 5.2.5 builds give the same SHA-256 for `town.glb`; record and catalogue
     match the build.
  5. Day and Night sheets at Close, Mid and Map for the new roofs and the lean-to under
     `evidence/ART-07/`.
  6. All AGENTS.md frontend checks pass (the backend and contract are untouched).
Verification: `tools/blender/build.py --blender E:\Tools\blender-5.2.5-windows-x64\blender.exe`
  twice into fresh directories; the frontend commands of AGENTS.md.
```

## Working rules

- Commit on `task/ART-07-kit-followups` and push after every working step. Do not open a
  PR or merge.
- Never hand-edit generated files; rebuild them.
- Code, comments and docs in English.
- When done, append a Handoff with the seven required fields, and tell the coordinator.

## Handoff

### What changed

All inside the card's allowed files. Work commits on `task/ART-07-kit-followups`:
`d51beb7` (roofs, lean-to, rebuilt kit, tests), `34d83e6` (README), `7de915e` (lean-to set
and sheets).

**1. One-tile hip ridge.** New module `roof_<r>_ridge_single` (part "roof ridge, single
tile") in thatch and tile: one tile of ridge closed at both ends, the `+X` end of
`ridge_end` and its mirror at `-X` (a ridge section at -0.5 equals the one at 0.5, so the
two ends are the same shape). `roofs.ridge(material, ends)` now takes 0, 1 or 2 ends, and
`far_ridge` likewise for the Map copy. The roof rule in `houses.py` and `roofPlan` in
`frontend/src/kits/town/assembly.ts` place it when a hipped ridge is one tile long
(`w - d == 1`) and no longer refuse those footprints, so hipped roofs cover all five listed
footprints (2 x 2, 3 x 2, 4 x 2, 3 x 3, 4 x 3) in both materials. The four houses do not
change (none has a one-tile hipped ridge); their placements and counts are as before.

| Piece | Close | Mid | Map |
|---|---|---|---|
| `roof_thatch_ridge_single` | 280 | 168 | 4 |
| `roof_tile_ridge_single` | 304 | 182 | 4 |
| `lean_to` (changed, same counts as before) | 522 | 312 | 14 |
| `house_workshop` (with the new lean-to) | 9,788 | 2,846 | 260 |

Budgets (plan §3): module 1,500 / 400 / 60, house 12,000 / 3,000 / 400. All hold.

**2. Lean-to.** `LEAN_TO` in `parts.py` goes from 1.28 at the wall and 0.98 at the eave
to **1.36 and 1.16** (a 10-degree board roof). Measured on the GLB:

- The lowest thing over a resident's head anywhere under the roof (the front beam and
  rafters, between the braces at the posts) is at **1.074**; the tallest resident is
  1.008, so 0.066 to spare. The old lean-to had 0.909 there (fails the new test).
- Its top at the wall is 1.396, 0.10 below the 1.5 wall plate, so it still reads as a shed
  lower than a storey.
- On the workshop, the gable roof's edge stays at least **0.069** above the lean-to
  everywhere they overlap (the tight spot is the back corner, under the eave of the gable).
- The Map copy's posts now reach its roof (they stopped 0.05 short before).

**3. `tools/blender/README.md`.** The first paragraph no longer says no specimen family is
built. A new section "Kits of the asset expansion" says the two kits were merged on
2026-12-09 as dev-only and stay dev-only (files in `frontend/specimens/clay/`, not copied by
the production build, read only by their own `frontend/src/kits/<kit>/` folder, pages not
linked from `index.html` or `vite.config.ts`, a test per kit checks this), the shared
conventions, and one subsection each for `biomes` and `town`: entry points, outputs, kit
pages `kits-biomes.html` and `kits-town.html` with their queries, tests and capture scripts.
The biomes subsection points to `tools/blender/biomes/README.md` for the dual grid.

**Kit page.** `sets.ts`: the footprint sheets now show gabled and hipped roofs over all
five footprints (`footprints_<roof>_1..5`; `_4` is 3 x 2 and 4 x 2 hipped, `_5` is 3 x 3 and
4 x 3 hipped). A new set `lean_to` shows the lean-to against two tiles of timber wall with
two residents standing under its front beam and one beside it. `roof_<r>_ridge_single`
falls onto its own sheet `roofs_<r>_4` by the existing line-filling rule.

**Tests (`frontend/tests/kit-town.test.mjs`, 14 tests, was 13).**

- The card's list includes `ridge_single`; the roof ray test now runs over hipped 3 x 2
  and 4 x 3 too (rays from above, more than 2,000 per roof, denser on the joints); the
  `roofPlan` test checks a one-tile hipped ridge is exactly one `ridge_single`, in place
  of the old "refuses 3 x 2 hipped".
- New "ART-07 a resident stands under the whole lean-to...": rays up through the lean-to
  between the braces, from the wall to the eave, each meets the roof and nothing lower
  than the tallest resident of `residents.glb` plus 0.04; the lean-to's top is below a
  storey less 0.08; on the workshop, every ray through the lean-to that meets the roof
  meets the roof at least 0.01 above the lean-to.

**Evidence (`docs/tasks/post-p3.5/evidence/ART-07/`).** Nine sheets, each with Day and Night
at Close, Mid and Map (Map also enlarged four times) and a nearer day row (4.6 tiles high,
kit page only): `footprints_thatch_4`, `footprints_thatch_5`, `footprints_tile_4`,
`footprints_tile_5` (the new hipped roofs beside the others), `roofs_thatch_4`,
`roofs_tile_4` (the single ridge alone), `lean_to` (residents under it), `parts` (the
lean-to among the parts), `house_workshop` (the lean-to on its house).

### Commands and results

| Command | Result |
|---|---|
| `python tools/blender/build.py --blender E:\Tools\blender-5.2.5-windows-x64\blender.exe --out <fresh>/public --specimens-out <fresh>/specimens`, twice into fresh folders | exit 0 both |
| SHA-256 `town.glb`, both builds and the committed file | `46eb724622da850824749c332e9a0eb05067577cef25fc5cf1b536466c39d0c7` all three; 3,017,176 bytes, 83,383 triangles, 70 rows |
| `town.record.json`, `town.catalogue.json` | byte-equal across both builds and the committed working copy |
| Other families from the same builds | every GLB equal to the committed one (`props`, `residents`, `library`, `poses`, `biomes`); their JSON files equal after newline normalisation |
| `pnpm --dir frontend install --frozen-lockfile` | exit 0 |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings in generated files, as on main |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0 |
| `pnpm --dir frontend run test:schema` | exit 0; 17, 3 and 4 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 263 tests, 263 pass (14 of them this kit's) |
| `python frontend/tests/kit-town-capture.py --chrome <Chrome> --url http://127.0.0.1:5217 --out docs/tasks/post-p3.5/evidence/ART-07 --only <9 sets> --near 4.6` | exit 0; 9 sheets |

The backend and contract are untouched, so their checks were not run (card acceptance 6).

### Deviations

- The lean-to was raised by 0.08 at the wall and 0.18 at the eave, not made a full storey:
  1.36 leaves a resident 0.066 of headroom and the gable roof 0.069 of clearance over it on
  the workshop. A higher lean-to would meet the edge of the workshop's gable roof unless
  the house plan moved it; that was out of scope.
- Added the `lean_to` set to the kit page so a sheet shows residents standing under it;
  the card did not ask for a new set, only for the sheets.
- The footprint sheets were re-cut (`footprints_<roof>_3` and `_4` hold different pairs, `_5`
  is new), so ART-06's footprint sheets no longer match the page's current sets of the same
  name. ART-06's evidence is left as it was.
- The far lean-to's posts were lengthened to meet its roof (a small fix inside the changed
  piece).

### Open questions

1. Is 1.36 at the wall "clearly lower than a storey" for the owner, or should the lean-to
   be lower and a little steeper (headroom then comes only near the wall)? The sheet
   `lean_to.webp` and `house_workshop.webp` show the present one.
2. ART-05 open question 3 (three covers at one corner) stays with the map generator, as the
   card says.

### Required fields

1. `base_commit` / `result_commit`: `34e83fa` (card `2b2f33d`) / `7de915e` for the work; the
   commit that adds this Handoff follows it on `task/ART-07-kit-followups`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no.
4. `human_interventions`: 0 during the work (the coordinator's brief started it).
5. `rework_rounds`: 0.
6. `verification`: see "Commands and results". `NOT_RUN`: backend and contract checks
   (untouched), a second machine's build, the owner's look (Gate 3).
7. `open_questions`: the two above; 1 is for the owner.

## Gate 2 review

Reviewer: Claude Code (coordinator), 2026-12-10. The reviewer wrote this card, not the code.

**Verdict: PASS.**

In a separate worktree at `4254725` (main `34e83fa` plus this branch; every changed file is
inside the card's allowed list):

- Frontend: install 0; lint 0 errors (5 earlier warnings); typecheck 0; build 0;
  `test:schema` 17 + 3 + 4 passed; `test` 263 passed, 0 failed.
- Contract: the three generators exit 0 and the tree stays clean.
- Blender 5.2.5, two builds into fresh folders: `town.glb`
  `46eb7246…d0c7` in both and in the committed file; `biomes.glb` and the four public
  families unchanged.
- Sheets: hipped 3 x 2 and 4 x 2 / 3 x 3 and 4 x 3 close cleanly with the single ridge;
  two residents stand under the raised lean-to, which still reads lower than a storey and
  sits under the workshop's eave.

No findings. The lean-to height question (open question 1) goes to the owner at Gate 3.

## Gate 3

The owner looked at the lean-to, workshop and hipped-roof sheets and signed ART-07 on
2026-12-10 ("签收，合并": signed, merge), keeping the lean-to at 1.36 / 1.16 (open
question 1 closed).
