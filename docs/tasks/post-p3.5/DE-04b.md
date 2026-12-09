# Task DE-04b: Export display/0.3 and bundle the scripted craft run

Second task of the [starter display plan](../../plans/starter-display-plan-v0.1.md). It
implements the [display/0.3 spec](../../spec/display-envelope-v0.3.md) (signed by the owner
on 2026-12-09) in the backend, the contract and Watch's loader, and ships the scripted M13
craft run as Watch's second bundled example. The owner started it on 2026-12-09
("Start both", with FE-06).

## Brief

```text
Task ID / title: DE-04b — Export display/0.3 and bundle the scripted craft run
Spec baseline (commit SHA): b2a8cce on task/DE-04a-display-envelope-v03 (main 6e4e36e plus
  the signed display/0.3 spec).
Executor: Claude Code session, Opus 5.5. Gate 2: Claude Code (coordinator). Production code:
  after Gate 2 the coordinator opens the PR; CI must pass before merge.
Goal: every new display export is display/0.3; Watch loads 0.2 and 0.3; the craft run is a
  second bundled example labelled as scripted.
Non-goals: drawing entities, poses or fire light in Watch (FE-06); world, WAP or IA changes;
  live model calls; re-exporting the bundled compat example (it stays 0.2).
Lane / depends on: post-P3.5 viewer, after DE-04a. Parallel with FE-06.
Allowed files / forbidden dependencies: see Allocation.
Deliverables: contract model and generated schema/types for 0.3; exporter; craft-run export
  command and the committed example; loader, validation and labels in Watch; tests; handoff.
Acceptance: see Acceptance.
Verification commands: all AGENTS.md backend, frontend and contract commands.
Open risks: OQ-DE-04-1 item 1 (fruit or the canteen inside a process) needs exporter
  handling the 0.2 snapshot lacks; the craft run may not reach it, so test it directly.
```

## Allocation

| Allowed paths | Deliverable |
| --- | --- |
| `backend/src/living_island/contract/display_v2.py` and a new `display_v3.py` if cleaner | The 0.3 model: `entities` rows (spec §2), `control` and `speech_origin` with `script` (§4), both versions' literals (§7). Keep the 0.2 model able to validate 0.2 files. |
| `backend/src/living_island/sim/v2/harness/{display,live_resident}.py` | Rows from `inspect_view(..., inspect=False)` and `sight_place` exactly as spec §1–§3; every new export writes 0.3. |
| `backend/src/living_island/sim/v2/scenarios/craft/**` | An offline command that runs the craft run and writes its 0.3 file deterministically, with `control = "script"` and no self-reports. |
| `scripts/gen_types.py`, `frontend/package.json`, `frontend/src/api/generated/display-v3.{ts,schema.json}` | Generated only by the generator. |
| `backend/tests/v2/display/**` | Rows, membership, descriptors, script labels, compat export = 0.2 plus version and empty lists (spec scope), OQ item 1 cases, determinism. |
| `frontend/public/examples/craft-scripted.json` (new) | The exported craft run, byte-identical to a fresh export (test). |
| `frontend/src/replay/**`, `frontend/src/controls/LoadControls.tsx` | Version gating, per-version schema and cross-field checks (spec §2 rules 1–5), refusal text (§7), the second example in the picker. |
| `frontend/src/panels/{ResidentPanel,Roster,Dialogue}.tsx`, `frontend/src/panels/{residentView,eventView}.ts`, `frontend/src/watch/{resident,dialogue}.ts`, `frontend/src/i18n/watch.ts` | Label script residents and `script` speech as scripted (zh and en), never as model. |
| `frontend/tests/*.mjs`, `frontend/tests/*.ts` touching the above, new `frontend/tests/fixtures/display-v3/**` | Positive, refusal and cross-field tests. |
| `docs/tasks/post-p3.5/DE-04b.md` | Handoff. |

FE-06 owns `frontend/src/render3d/**`, `frontend/src/panels/{InfoDrawer.tsx,drawerTabs.ts}`,
new entity panel files, `frontend/src/i18n/entities.ts`, `frontend/src/specimens/**`, the
clay files and `tools/blender/**`. Do not edit those, frozen specs or the IA export.

## Acceptance

1. A compat-v1 run exported now differs from its 0.2 export only in the version string and
   an empty `entities` on every frame (test against an existing 0.2 fixture's source).
2. The craft example has 127 frames, the rows spec §8 lists (ten deposits, the items, the
   campfire through burning and embers, the shelter site through its three progress words
   with `in` contents, the shelter), `control = "script"` for all three residents, no
   self-reports and no `llm_call_id`.
3. No row carries a component value, owner, lineage, creation tick or true value behind an
   apparent one (test on a deceptive vine).
4. Watch opens both bundled examples and any 0.2 file it opened before; each cross-field
   rule has a refusal test that keeps the previous replay and tick.
5. Two exports of the craft run are byte-identical; the committed file matches.
6. All AGENTS.md CI commands pass, and `git diff --exit-code` is clean after regenerating.

## Working rules

- Spec baseline: `docs/spec/display-envelope-v0.3.md`, signed by the owner on 2026-12-09
  with every OQ-DE-04-1 choice. Do not change it; a contradiction goes to the coordinator.
- FE-06 (Watch drawing) runs at the same time on another branch. The file split below keeps the two
  apart; if you need a file the other task owns, stop and ask the coordinator.
- Run the frontend tests after `pnpm --dir frontend build`: one ACC-01 test reads `dist/`
  when it exists. On Windows use a new `--basetemp` for each pytest run (AGENTS.md).
- Preview port 5214 for the dev server.
- Commit on `task/DE-04b-display-v03-export` and push after every working step (the owner's quota resets on
  2026-12-11; nothing on the branch is lost). Do not open a PR or merge.
- Append the Handoff with the seven required fields when done.

## Handoff

### What changed

- **Contract.** New `contract/display_v3.py`: `DisplayReplay` at `display/0.3`, `EntityRow`
  (spec §2: `id`, `kind`, `archetype_id`, `material_id`, `quantity`, `where`, `position`,
  `descriptors`), `control` and `speech_origin` with `script` (§4), and cross-field rules 1–5
  plus row order, descriptor order and the item-quantity rule. `display_v2.py` keeps its 0.2
  model; its checks moved into module functions (`check_projection`, `check_events`) over a
  read-only `Projection` protocol so both versions share them, and spoken rows share a
  `SpokenLine` base. The regenerated `display-v2.schema.json` is byte-identical. The shared
  speech check now also requires `script` exactly for script residents.
- **Exporter.** `harness/display.py` reads frames directly instead of the 0.2 `snapshot()`, so
  it can place fruit and the canteen inside a process (OQ-DE-04-1 item 1): those become `in`
  rows, and a canteen row leaves `ground_canteen` and every `canteen_servings` null. Rows come
  from `sight_place` (membership) and `inspect_view(..., inspect=False).descriptors`
  (sorted by `property_id`; `progress` is appended last by the engine). `Display` gains
  `script_residents`; script speakers get `speech_origin = "script"`; `bundle` writes
  `display/0.3` and accepts a `WorldSetup` or `WorldState` for the header IDs.
  `live_resident.py` types its replay as 0.3.
- **Craft export.** `python -m living_island.sim.v2.scenarios.craft.display --out <path>`
  re-drives the craft script from `opening()` in memory (packets in a temporary directory),
  with all three residents `script` and no decisions, so no self-reports. Committed as
  `frontend/public/examples/craft-scripted.json`: 127 frames, 667 public events,
  1,235,711 bytes, SHA-256 `f9a27bb915bb68719455cdc905bcdc8953edfed3e2a3af54000305eb1ef5af1b`.
  Ten deposits, all eleven item archetypes, campfire 17 frames (`burning`, then `embers`),
  shelter site 27 frames (`started`, `halfway`, `nearly_done`) with `in` contents, shelter 7
  frames (ticks 120–126), at most 20 rows a frame. No speech, no `llm_call_id`.
- **Generated.** `gen_types.py` and `frontend/package.json` also emit
  `display-v3.schema.json` and `display-v3.ts`.
- **Watch loader.** `validate.ts` gates on the version and compiles one schema per version;
  the unsupported text is now "… This viewer supports display/0.2 and display/0.3."
  `crossField.ts` adds the 0.3 entity rules and the script speech rule. `types.ts` gives one
  read-only type for both versions (0.2 frames have no `entities`) and `frameEntities()`
  for FE-06. `loader.ts` adds the craft example (fetched on demand) and `exampleAsFile`.
- **Picker and labels.** `LoadControls.tsx` adds a second button, "Scripted craft" /
  "脚本制作示例", through the existing `onFile` path (no change to `App.tsx` or
  `WatchShell.tsx`). Script residents read "Scripted resident" / "脚本居民"; an empty script
  line is a "Scripted template" / "脚本模板" in Watch and "Script template" in Debug.
- **Inspection (scope change).** `analysis/v2/export.py` reads the replay through a
  discriminated union of the 0.2 and 0.3 models; `features/v2-inspection/import.ts` accepts
  either version. Only the version check changed; the IA protocol, seal and every other check
  are unchanged.
- **Fixtures.** `frontend/tests/fixtures/display-v3/compat.json` is the compat example source
  exported at 0.3 (21,239 bytes). `frontend/tests/fixtures/display-v3/short-inspection.json.gz`
  (61,254 bytes, SHA-256
  `5b7eca8a362b87db350c087431ad7b8dd43f7e9504290f25abbd314d8d27d0c8`) is the 0.3 inspection
  golden. Provenance: written by a scratch script that calls
  `tests/v2/display/test_export.py::example_inputs(…, 1)` and `browser_inspection(…)`, the
  test's own path, and stores `{"files", "replay"}` with the same encoding as the 0.2 golden
  (sorted keys, UTF-8, gzip `mtime=0`; the recipe reproduces the 0.2 golden byte for byte).
  Against the 0.2 golden, its replay is the same file plus the version and empty rows, the
  file names are identical, and only `index.json` differs, in `replay_sha256` and
  `manifest_sha256` (the SQLite header, which the test already patches). The 0.2 golden
  `display-v2/short-inspection.json.gz` is unchanged and still imports.

### Commands and results

- `uv sync --directory backend --locked`; `pnpm --dir frontend install --frozen-lockfile`: exit 0.
- Backend: `ruff check .` clean; `ruff format --check .` 361 files formatted; `mypy src` no
  issues in 219 files; `lint-imports --no-cache` 14 kept, 0 broken; `pytest` (new
  `--basetemp` under `C:\Temp`, `core.longpaths` by command-scope config): 1697 passed, 21 skipped, exit 0.
- Frontend: `lint` 0 errors (5 warnings, all pre-existing in generated files); `typecheck`
  clean; `build` ok; `test:schema` 17 + 3 + 4 checks; `test` (after the build) 203 pass,
  0 fail.
- Contract: the three generators, then `git diff --exit-code`: clean.
- Browser check on the dev server (port 5214): "脚本制作示例" opens `craft-201486072`; Ella's
  card reads "脚本居民" (no "模型居民"); in English "Scripted resident"; "Example" still opens
  the showcase; no console errors.
- Two craft exports byte-identical and equal to the committed file (test).

### Acceptance

1. `test_example_reproduces` and `test_dialogue_fixture` check the 0.3 compat exports equal
   their 0.2 fixtures after removing the version change and empty rows, byte for byte, and
   the compat 0.3 export equals `display-v3/compat.json`.
2. `test_craft_run_rows_and_scripted_residents` and the frontend craft test.
3. `test_rows_carry_public_words_only_and_a_deceptive_vine_looks_strong` (vine true strength
   1 "weak", shown "strong"); `test_rows_are_exactly_what_a_resident_could_perceive` checks
   membership and descriptors against `sight_place` and `inspect_view` at six ticks.
4. `display-v3.test.mjs`: both examples and the 0.2 fixtures open; fourteen cross-field cases,
   each matched to its own message; a refused file keeps the loaded replay and tick 90.
5. `test_two_exports_are_byte_identical_and_match_the_committed_file`.
6. See Commands and results.

### Deviations

- Inspection files (scope change, approved by the coordinator; see Required fields).
- Test support outside the listed test paths: `backend/tests/v2/artifact_use/test_artifact_use.py`
  reads the replay with the 0.3 model (covered by the scope change), and
  `frontend/tests/lib/env.mjs` builds the shared validator with both schemas.
- The 0.2 inspection golden was kept, not overwritten: Watch's 0.2 inspection tests use it,
  and the coordinator required 0.2 fixtures to keep importing. The new 0.3 golden sits beside
  it, and the backend reproduction test now compares against the 0.3 golden.
- The second example loads through `onFile` with a File whose `arrayBuffer()` fetches on
  demand, because `App.tsx` and `WatchShell.tsx` are outside the allocation. A later task may
  give `onExample` an argument instead.
- Debug's resident line shows the raw control, so it reads `script`, as it reads `model` and
  `rule`.

### Open questions

None new. OQ-DE-04-1 item 1 is implemented and tested directly (the craft run does not
reach it).

### Required fields

1. `base_commit` / `result_commit`: `87f6d45` / the commit that adds this handoff on
   `task/DE-04b-display-v03-export` (see `git log`).
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: yes, approved by the coordinator (Claude Code) on 2026-12-09 to meet
   spec §7 (`analysis/v2/export.py`, `features/v2-inspection/import.ts` and their existing
   tests: accept `display/0.2` or `display/0.3`; regenerate the inspection golden through its
   test path).
4. `human_interventions`: 0.
5. `rework_rounds`: 0.
6. `verification`: every AGENTS.md backend, frontend and contract command, results above.
7. `open_questions`: none new.

## Gate 2 review (2026-12-09)

Reviewer: Claude Code (coordinating session; did not write the code). Verdict: **PASS**.

Ran in a detached review worktree at `afdb1e8` merged with `main` `51a4de4` (after #92, #93):

- Backend: `ruff check`, `ruff format --check`, `mypy src`, `lint-imports --no-cache` rc 0;
  `pytest` 1697 passed, 21 skipped (new `--basetemp`, `core.longpaths` by command scope).
- Frontend: lint 0 errors (5 warnings, all in pre-existing generated inspection files),
  typecheck, build, `test:schema` (17 + 3 + 4 checks), `test` 203 of 203.
- Contract: the three generators leave `git status` clean.
- Craft export run twice: both SHA-256 `f9a27bb9…af1b`, equal to the committed
  `frontend/public/examples/craft-scripted.json`.
- Scope: every changed path is in the Allocation or the coordinator-approved scope change
  (`analysis/v2/export.py`, `features/v2-inspection/import.ts`, their tests).
- Read against the signed spec: `harness/display.py::entity_row` uses `sight_place` and
  `inspect_view(..., inspect=False)`, drops trees and corpses, folds held or ground fruit and
  the canteen into their 0.2 members and makes them rows only inside a process (OQ-DE-04-1
  item 1); `crossField.ts::checkEntities` implements §2 rules 1–5; `script` speech is tied
  to `script` control both ways.

Nit, not blocking: `checkEntities` tests `x < 0 || y < 0` before `inMap`, which already
rules those out.
