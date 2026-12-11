# Clay viewer implementation plan v0.1

Status: proposed by Claude Code on 2026-11-30 after the owner's Gate 3 signatures on
`display-envelope-v0.2.md` (DE-02) and `frontend-design-v0.2.md` with ADR 0015 (SPEC-01).
The owner asked for few, heavy tasks, since the executor is `gpt-6.2-astra`.

Progress (2026-12-11): complete. Every task in §3 is merged: LAND-01 (#76), DE-03 (#77),
FE-03 (#78), FE-01 (#79), FE-02 (#80), FE-05 (#81), FE-04 (#83) and ACC-01 (#86), with
ART-02 (#82), which the owner inserted before wave 2 on 2026-12-07. The owner signed Gate 3
for this plan at ACC-01 on 2026-12-08, with D6 and the three other ACC-01 decisions as
recommended. Later viewer work follows the
[starter display plan](starter-display-plan-v0.1.md) and the
[asset expansion plan](asset-expansion-plan-v0.1.md); see the
[post-P3.5 card index](../tasks/post-p3.5/README.md).

## 1. Goal

Replace the pixel-art viewer for v2 runs with the clay diorama viewer specified in
[frontend-design-v0.2.md](../spec/frontend-design-v0.2.md) and
[ADR 0015](../adr/0015-frontend-rendering-v2.md). The viewer reads `display/0.2`
([display-envelope-v0.2.md](../spec/display-envelope-v0.2.md)). The specification's
acceptance checks CV-T01 to CV-T20 (§12) define done.

The art and UI studies (SL-01 to INT-01, `docs/tasks/post-p3.5/`) are references, not
production code. `demos/visual-demos/` keeps them runnable. Production code lives in
`frontend/` and `tools/blender/`.

## 2. Working mode

- Executors: Codex CLI, `gpt-6.2-astra`, reasoning effort high, one worktree per task.
- Gate 2: Claude Code, which writes no production code in these tasks.
- Gate 3: the owner signs the viewer at the end of wave 3. The owner also approves each pull
  request to `main`.
- Tasks that run at the same time own disjoint files. Each card lists its files. A task that
  needs a file another running task owns stops and reports instead of editing it.
- In wave 1 only FE-01 changes `frontend/package.json` and the lockfile, and only FE-01
  changes `frontend/src/App.tsx`, `frontend/src/main.tsx` and `frontend/src/App.css`.
- Wave 1 tasks that need something another wave 1 task builds take it as a typed parameter
  and test it with a stub. Wave 2 joins them.

## 3. Waves

| Wave | Task | Scope | Checks |
|---|---|---|---|
| 0 | LAND-01 | Land the signed specification, ADR, study cards and demos on `main` | owner review |
| 0 | DE-03 | Need thresholds in the `display/0.2` header | DE-03 card |
| 1 | FE-01 | Viewer core and island scene: dependencies, shell with Watch and Debug, CSS split, fonts, terrain field, props assets, Three.js scene, cameras, lighting, lens, fruit trees and ground items | CV-T02, CV-T03, CV-T12, CV-T13, CV-T14, CV-T18 (lens), CV-T20 (props), budget dry run |
| 1 | FE-02 | Clay residents: resident assets and the pure resident model (pose, motion, carried items, shared tiles, social turn, sleep and death, bubble choice) | CV-T04, CV-T04a, CV-T04b (logic), CV-T20 (residents), D7 |
| 1 | FE-03 | Watch models, theme and languages: dialogue record, own words, resident card and §8 rules, seek-bar marks, cue layout, zh and en, theme tokens | CV-T05, CV-T05a, CV-T06 (models), CV-T07 (layout), CV-T08 |
| 2 | FE-04 | Watch integration: residents in the scene, pins and bubbles, playback bar, resident card, dialogue record, detail views, language switch, reduced motion | CV-T10, CV-T11, CV-T16, CV-T17, CV-T18 (rest), CV-T09 dry run |
| 2 | FE-05 | Debug mode: flat Canvas view, event list and filters, raw JSON, resources, legend, diagnostics, inspection joins | CV-T06 (Debug), CV-T18 (flat view), CV-T19 |
| 3 | ACC-01 | Budget on a named recorded replay, a real v2 showcase run end to end, D6 decided again, the default flipped to Watch, superseded code removed | CV-T09, CV-T15, owner Gate 3 |

DE-03 runs beside wave 1. It owns `frontend/src/replay/**`, so wave 1 reads replay types and
never edits them. FE-03 takes need thresholds as a parameter; FE-04 wires DE-03's field.

Wave 2 cards are written when wave 1 is accepted, so file ownership follows what wave 1
actually lands.

## 4. Costs and decisions still open

- ACC-01 needs a real v2 showcase run with one LLM resident and rule residents. Its model
  cost is estimated and approved by the owner before the run.
- Expression art exists for Ella, Mia and Ryan only (spec §15). Other residents use the D7
  neutral figure.
- D6 (keep the flat Canvas view) is decided again after CV-T15 passes.
