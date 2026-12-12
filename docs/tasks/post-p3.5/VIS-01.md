# Task VIS-01 · World expansion, assets, pages and a bigger imagined world

## Brief

| Field | Assignment |
| --- | --- |
| Task ID / title | VIS-01 · World expansion, assets, pages and a bigger imagined world |
| Spec baseline | `69a9ea808356b145ef6e62a2cb7c25f71c58781e` on origin/main, after #108 |
| Goal | Give the owner a visual choice of replay improvements, new kits and a wild atlas chapter. Ground every new piece in the existing Blender pipeline and renderer. |
| Non-goals | No production implementation, new replay data, world rules, model calls, asset promotion or owner acceptance. Step 2 waits for selection. |
| Lane / depends on | A reads [display/0.3](../../spec/display-envelope-v0.3.md), the inherited 0.2 fields and optional verified inspection. B follows the [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md) §§2–3. |
| Allowed files | This card, [VIS-01-proposal.md](VIS-01-proposal.md) and `evidence/VIS-01/*.webp` in this folder. Exploratory sculpts remain in separate scratch worktrees. |
| Forbidden dependencies | No new production imports, external art, changes to frozen documents, generated files, shipped GLBs, paid runs, keys or retained captures. |
| Deliverables | Island bible, three bands of illustrated ideas, measured evidence and eight ordered cards, each with an allowlist, branch, decisions, tests, limits and captures. |
| Positive checks | Render every new piece in Blender from two angles at three distances. Capture the corresponding dev pages with the repository scripts. Trace page examples to recorded fields. |
| Negative and edge checks | No kit or private inspection content in Watch. No future speech, imputed recall or new simulation fact. Include the terminal tick, a source with zero uses and a Map silhouette at the limit. |
| Determinism | Rebuild each kit to a second scratch directory. Compare GLB, record and catalogue bytes and reconcile each piece against its exported indices. |
| Verification | Locked checks in [AGENTS.md](../../../AGENTS.md), the actual build, capture and measurement commands below, then path, link, size and staged diff checks. |
| Deferred decisions | Choose cards and settle the questions in the [selection table](VIS-01-proposal.md#eight-build-cards). The coordinator owns independent Gate 2. |

## Handoff

### What changed

[The selection sheet](VIS-01-proposal.md) presents four recorded-data page studies,
seven kit sculpts in three families and one assembled atlas spread. Eighteen WebPs
total 2,093,520 bytes. The largest is 388,202 bytes. The branch contains the two
English documents and those images only. No model calls, live dispatch, secret
reads, new dependencies, generated diffs or changes to the owner's main checkout.

The lead used `F:/p35-w1/vis01/Living_World`. Three high-effort GPT-6.3-Astra
explorers worked in separate checkouts at the same base. Their local, uncommitted
experiments are available to the coordinator on this machine. A fresh checkout of
this proposal contains the evidence only. The lead rendered the common plates,
composed the bay, read the replay and inspection sources, sampled the kit pages,
rebuilt each kit and checked the counts. No explorer performed Gate 2.

| Local scratch branch | Worktree under `F:/p35-w1/` | Scope |
| --- | --- | --- |
| `task/VIS-01C-coast-study` | `vis01-coast/Living_World` | lands sculpt modules and coast composition |
| `task/VIS-01Q-quay-study` | `vis01-quay/Living_World` | village street pieces and quay board |
| `task/VIS-01W-wild-study` | `vis01-wild/Living_World` | biomes ruin stones and sandbar board |

### Commands and results

All final commands below exited 0. Clear `DEEPSEEK_API_KEY` before work.
`LIVING_WORLD_TMP` was `F:/li-tmp`. Below, `S` means `F:/li-tmp/VIS-01`,
`B` means `E:/Tools/blender-5.2.5-windows-x64/blender.exe` and `C` means
`C:/Program Files/Google/Chrome/Application/chrome.exe`. These are local paths.
Scratch scripts are deliberately outside the deliverable.

**Final Blender 5.2.5 LTS exports.** In each scratch checkout, ran
`python tools/blender/<kit>/build.py --blender B --out <output>`. The lead
repeated those entries with `--out S/rebuild/<kit>`. All nine files matched
byte for byte, including each record and catalogue. No builder refused a piece
and no limit changed. Lands is a three-piece scratch catalogue. Village and biomes
retain other kit pieces, so the record totals are different in scope.

| Kit | Output below S | Record triangles | GLB SHA-256 |
| --- | --- | ---: | --- |
| lands | `coast/frontend/specimens/clay` | 7,742 | `00db16a218a7ae74465ddf50fb54eec54c20fe0ce22c96ab8f83d05e8e0f2cd1` |
| village | `quay/final` | 112,221 | `be848951f4a147563403e856a00b8de0a4b6c917b57e9785392dc0f1d4fc7de1` |
| biomes | `wild/frontend/specimens/clay` | 183,603 | `ca0d667a5574c8d50937fd102de3a03a887ab78ae6f60135b225c1344750a9d9` |

- `B --background --factory-startup --threads 5 --python-exit-code 1 --python S/bench.py -- <GLB> <node names>`
  ran for the three final files and the seven node names listed in the proposal.
  Cycles rendered 42 neutral-ground views plus seven details. The bench uses the
  exported vertex colours and reads Blender's imported `_GLAZE` semantic for
  roughness. Three.js exposes it as `_glaze`. The small surface treatment and
  studio lights are for inspection. Use the browser sheets to judge the live material.
- `B --background --factory-startup --threads 6 --python-exit-code 1 --python S/atlas.py -- <biomes.glb> <village.glb>`
  arranged existing kit instances and the seven sculpts. `S/bench/layout.json`
  records every transform and the three catalogue sums. The inspector checked
  each new indexed mesh against the catalogue. All freestanding copies have
  minimum Y = 0. The pool is a dual-grid ground swatch with a recessed centre.
- Locked offline pnpm installs supplied the scratch viewers. Vite served only
  loopback. Coast and court used private frontend copies under S. The village
  page used `S/quay/quay.mjs` to serve the final scratch GLB and catalogue.
  The capture scripts below ran from the corresponding scratch checkouts.

```text
python frontend/tests/kit-lands-capture.py --chrome C --url http://127.0.0.1:5311 --out S/coast/final --landforms coast --sheets map --stops Close Mid Map --quality 86
python frontend/tests/kit-village-capture.py --chrome C --url http://127.0.0.1:5312 --out S/quay/final/sheet --only quay --near 3.9 --quality 90
python frontend/tests/kit-village-capture.py --chrome C --url http://127.0.0.1:5312 --out S/quay/final --only quay --near 3.9 --quality 90 --near-only
python frontend/tests/kit-biomes-capture.py --chrome C --url http://127.0.0.1:5313 --landforms temperate --out S/wild/sheets --quality 78
python S/wild/detail.py
python S/sample.py
```

- The independent local sample of all three boards checked the served bytes
  against the GLB digests. `S/sample-results.json` holds all 18 frame samples.
  The [measurements](VIS-01-proposal.md#measurements-and-limits) include the
  larger shadow counts. The separate stock stress sweep varied under concurrent
  work. Its first Mid and Map readings were 55.25 and 40.16 fps. The repeat
  gave 163.93 at both stops. Neither contained the new stones. No density or
  performance recommendation uses those timings.
- `python S/watch.py` used the repository's `capture-watch.py` viewer against
  the production build. It opened the unchanged local LR-04 off display
  `81a8d93a0e0e4d49bf45c3e33e9c283b2bc299c2942b4caa4aa838b59f57bc28` and
  ACC-01 display `eb322c7b3afb5d556497f373d845efbde84572b709695784931d536cd59a8f62`.
  It captured five frames with no browser errors. The paper layouts use crops of
  those frames and source text. The off export stays at
  `F:/p35-w1/lr04/runs/lr04-five-off-display-1.json`.
- `python frontend/tests/capture-showcase.py --chrome C --replay <absolute showcase-day1.json> --inspection F:/p35-w1/acc01/runs/acc01-showcase-a --low-power --only budget,debug --repeat 3 --out S/baseline`
  passed in headless Chrome. The archive listed 89 decisions and opened
  `ella:t000044`. The lens study used the separately verified `ella:95`
  revision, the end-store index and the event for turn `ella:t000088`.
- `python S/boards.py atlas plates ui proof` (sections run in batches) composed
  the WebPs with bundled fonts. Inspected the contact sheet and the individual
  page studies. `python S/audit.py` checks all relative links and headings,
  exact allowed paths, eight distinct branches, 18 decodable WebPs, the 42
  render inputs, the measured tables, all 21 meshes, kit exclusion from
  `dist` and the three GLB pins. `git diff --check 69a9ea8` checks whitespace.

**Locked checks on the unchanged source tree.** The first offline uv attempt
lacked a cached wheel. Normal locked sync fetched the missing pinned packages
with `UV_CACHE_DIR=F:/uv-cache`.

| Check | Result |
| --- | --- |
| `uv sync --directory backend --locked` and `uv run --directory backend` with `ruff check .`, `ruff format --check .`, `mypy src`, `lint-imports --no-cache` | Passed. 373 files formatted, 224 source files typed, 14 import contracts kept |
| `uv run --directory backend python ../scripts/pytest_run.py --keep` | 1,751 passed, 21 skipped. Dedicated base retained at `F:/li-tmp/li-03df9c7a49b1` |
| `pnpm --dir frontend install --frozen-lockfile --offline`, `lint`, `typecheck`, `build`, `run test:schema`, `run test` | Passed. Five existing generated-code lint warnings and a build chunk-size warning. Schema checks 17 + 3 + 4. Tests 301/301 |
| `uv run --directory backend python ../scripts/<generator>.py` for `gen_types`, `gen_p3_inspection_types`, `gen_v2_inspection_types` then `git diff --exit-code` | Passed with no generated diff before adding the documents |

### Deviations

- No change to Step 1 scope. The seven sculpts are studies. The coast build
  isolated its three pieces for this comparison. A selected VIS-04 must retain
  the full desert and wetland catalogue. The composition is a Blender view,
  with live measurements for each individual kit board only.
- Previews were revised before handoff. The first bench read the wrong case
  for the imported glaze name. Ground checks led to adjustments to the kelp,
  rack and ruin copies. The first assembly lost turns on quaternion objects.
  The final assembly applies the intended rotations. The camera stop initially
  cleared follow, so the replay frames were taken again after selecting the stop.
- The existing `house_shop` has 12 fewer faces after Blender import than in
  the indexed file. The higher exported count is used. No production file was
  changed. No new piece failed its budget.
- No frozen rule was needed for a sketch. All hypothetical rule and pack
  choices remain questions in the proposal. No changes to `docs/spec/`.

### Open questions

Which cards should proceed? In particular, may the lens show a separately
dated end store, may the local replay offer an opt-in tour, and should the
atlas include the ruin chapter? The piece tables give a separate owner
question for each possible world interaction. Keep all kit content dev-only
unless a later production task is explicitly approved.

### Required fields

1. `base_commit` / `result_commit` — `69a9ea808356b145ef6e62a2cb7c25f71c58781e` /
   `c81629d980d2079d820096c9a757cf3826703b6f` (proposal, brief and evidence).
   The following commit appends this handoff only.
2. `status` — `READY_FOR_REVIEW` for VIS-01 Step 1. Independent Gate 2 stays with the coordinator.
3. `scope_changed` — No. The owner requested Step 1, then a stop for selection.
4. `human_interventions` — 0 further product decisions during execution.
5. `rework_rounds` — 0 external review rounds. Internal preview corrections are listed above.
6. `verification` — Final commands above passed. 1,751 backend tests passed, 21 skipped,
   301 frontend tests passed. `NOT_RUN` for PR CI, independent Gate 2, a live combined
   atlas benchmark, any paid run and Step 2.
7. `open_questions` — Owner selection, the four decisions in the table and per-piece
   prerequisites. No PR or merge in this task.

## Gate 2 review (Claude Opus, independent reviewer, 2026-12-12)

**Verdict: PASS.** Reviewed `3da80b6` (proposal at `c81629d`, Handoff on top) against
main `69a9ea8`. The reviewer did not write this work.

- Scope: 20 files, the two documents and 18 WebPs under `evidence/VIS-01/`; no whitespace
  errors.
- Links: all 7 relative links in the card and all 42 in the proposal resolve, anchors
  included; no evidence file is unreferenced.
- Evidence: 18 valid WebPs, 2,093,520 bytes in total, largest 388,202 bytes.
- Honesty: every possible world interaction is framed as an owner question. Spot checks
  match their sources: the sunring and tidedial counts, the quay ceilings against plan §3,
  the four LR-04 bookmarks and the 55 probing ticks against the LR-04 export, digests and
  root counts against LR-04, ACC-01 and FE-02.
- The Handoff has all seven required fields.

Nits (not blocking):
- `VIS-01.md` names no command or board for the stress-sweep timings it disclaims.
- The `result_commit` field names `c81629d`; the reviewed tip is `3da80b6` (explained in the text).
- `VIS-01-proposal.md`: "The tide never moves." describes the static study, not the world;
  read as "the study has no tide".
- The `m:ella:87` / store version 95 claim comes from a local ACC-01 archive and was not
  re-verified.
- The explorers were gpt-6.3-astra, which is the owner's executor choice since 2026-12-12.

Merged as a docs-only proposal. The owner's selection from it (VIS-04, VIS-07, then VIS-10
and VIS-11) was made outside this card; each of those has its own card and review.
