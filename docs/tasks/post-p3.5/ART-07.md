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
