# Clay viewer implementation plan v0.1

Status: proposed by Claude Code on 2026-11-30 after the owner's Gate 3 signatures on
`display-envelope-v0.2.md` (DE-02) and `frontend-design-v0.2.md` with ADR 0015 (SPEC-01).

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
- Gate 3: the owner signs the viewer at the end of wave 3 (§3). The owner also approves
  each pull request to `main`.
- Tasks that run at the same time own disjoint files. Each card lists its files. A task that
  needs a file another running task owns stops and reports instead of editing it.
- `frontend/package.json` and `frontend/pnpm-lock.yaml` belong to FE-00 in wave 1. No other
  task adds a dependency without a card that says so.

## 3. Waves

| Wave | Task | Scope | Depends on | Checks |
|---|---|---|---|---|
| 0 | LAND-01 | Land the signed specification, ADR, study cards and demos on `main` | owner signatures | review of the diff |
| 0 | DE-03 | Need thresholds in the `display/0.2` header | PR #75 | DE-03 card |
| 1 | FE-00 | App shell with Watch and Debug modes, dependencies, CSS split, tokens, fonts | LAND-01 | CV-T12, CV-T14, no visual change to the current viewer |
| 1 | ASSET-01 | Production Blender scripts, GLB props and residents, asset record | LAND-01 | CV-T20, resident budget, D7 neutral figure |
| 1 | FE-01 | Terrain field: a pure, deterministic function of `map.rows` | LAND-01 | CV-T02, CV-T13 (terrain part) |
| 2 | FE-02 | Three.js scene: terrain mesh, landmarks, fruit trees, ground items, cameras, lighting, time of day, lens | FE-00, ASSET-01, FE-01 | CV-T03, CV-T13, CV-T18 (lens), budget dry run |
| 2 | FE-03 | Residents: pose, motion, carried items, shared tiles, social turn, sleep and death | FE-02 interfaces | CV-T04, CV-T04a, CV-T04b |
| 2 | FE-04 | Watch interface: layout, playback bar and marks, cues, resident card, dialogue record, §8 rules, languages | FE-00, DE-03 | CV-T05, CV-T05a, CV-T06, CV-T07, CV-T08, CV-T10, CV-T11, CV-T16, CV-T17 |
| 2 | FE-05 | Debug mode: flat Canvas view, event list and filters, raw JSON, resources, diagnostics, IA joins | FE-00 | CV-T06 (Debug), CV-T18 (flat view), CV-T19 |
| 3 | ACC-01 | Budget on a named recorded replay, a real v2 showcase run end to end, D6 decided again, superseded code removed | wave 2 | CV-T09, CV-T15, owner Gate 3 |

Wave 2 cards are written when wave 1 is accepted, so file ownership follows the layout
FE-00 actually lands. FE-03 starts once FE-02 has merged its scene interfaces, or runs
beside it on an agreed interface file that FE-02 owns.

## 4. Costs and decisions still open

- ACC-01 needs a real v2 showcase run with one LLM resident and rule residents. Its model
  cost is estimated and approved by the owner before the run.
- Expression art exists for Ella, Mia and Ryan only (spec §15). Other residents use the D7
  neutral figure.
- D6 (keep the flat Canvas view) is decided again after CV-T15 passes.
