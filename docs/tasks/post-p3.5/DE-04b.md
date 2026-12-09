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
