# Task MT-02S: Spec amendment text for CR-MT-02 (terrain in Watch)

MT-02 (`task/MT-02-watch-relief`) adds an opt-in `terrain/0.1` file that Watch accepts
and draws with relief. Gate 2 (Claude Opus, 2026-12-12) found that this is a spec
change: it widens the frozen version list in `display-envelope-v0.3.md` §7 and
contradicts `frontend-design-v0.2.md` §2.1 ("The island top is flat (maps have no
heights)") and §4.1 ("a deterministic function of `map.rows`"). Under the
source-of-truth order the spec must say what the code does before MT-02 can merge.
This task writes that amendment as a proposal the owner signs. It changes no code.

## Brief

```text
Task ID / title: MT-02S — Spec amendment text for CR-MT-02
Spec baseline (commit SHA): 714ef33 (MT-02 6de9b89 merged with main ab579db).
Executor: Codex CLI, gpt-6.3-astra, effort high. No sub-agents.
Gate 2: Claude Opus (re-checks MT-02 and this amendment together). Gate 3: the owner
  signs the amended spec text.
Goal:
  1. Read CR-MT-02 (end of docs/spec/open-questions.md), the MT-02 card and Handoff,
     and the MT-02 code (`git diff 193887f..6de9b89`): the terrain schema and export
     (backend display terrain module and tests), frontend/src/replay/validate.ts,
     loader.ts, render3d/relief.ts, surface.ts, residents/slope.ts, camera.ts,
     PlaybackBar.tsx, WatchShell.tsx.
  2. Amend the passages MT-02 contradicts:
     - docs/spec/display-envelope-v0.3.md §7 (Versions): Watch also reads the opt-in
       terrain/0.1 file that encloses an unchanged display/0.3 projection; state the
       refusal behaviour the code implements for a bad terrain file.
     - docs/spec/frontend-design-v0.2.md §2.1 and §4.1: flat stays the rule for files
       without relief; with a validated terrain/0.1 file the ground follows the recorded
       integer elevations at the display scale of 0.42 tile units per level
       (provisional), feet, props, shadows and an explicitly followed camera follow the
       ground, and Debug stays a tile view.
     - Any other spec line the MT-02 code contradicts (find them: e.g. the guided
       "Follow Ella uphill" example opening in Close with follow on, playback advancing
       at most once per animation frame in terrain Watch, the frontend-design opening
       rules in §3.1). Smallest text that states what the code does.
     Mark each amended block "Amended by CR-MT-02 (2026-12-12), pending owner
     signature". Behaviour for files without relief must read exactly as before.
  3. Mark CR-MT-02 in open-questions.md "Spec text drafted in MT-02S; awaiting owner
     signature" (status line only; do not mark it resolved).
  4. Handoff in this card: a table of every amended section with old and new
     sentence(s) and the file:line in MT-02 code that each new sentence traces to, plus
     every place you checked and left unchanged, with the reason.
Non-goals: no code or test change, no change to other CRs, no new rule or number beyond
  what MT-02's code and CR-MT-02 already state. If they disagree, list it as an open
  question; do not pick.
Allowed files: docs/spec/display-envelope-v0.3.md, docs/spec/frontend-design-v0.2.md,
  and only if the code contradicts them other docs/spec/*.md files (say why);
  docs/spec/open-questions.md (CR-MT-02 status line only); this card.
Acceptance:
  - Every amended sentence traces to MT-02 code or CR-MT-02 (file:line in the table).
  - Behaviour for files without relief reads exactly as before.
  - Frontend `pnpm --dir frontend run test:schema` and backend pytest still pass
    (confirm nothing parses the spec files).
Open risks / deferred decisions:
  - Environment: remove DEEPSEEK_API_KEY first; never read .env; no live or paid call.
    LIVING_WORLD_TMP is F:\li-tmp, UV_CACHE_DIR is F:\uv-cache.
  - A parallel task is fixing MT-02 code in another worktree. Touch no code, no
    frontend or backend file, no other branch or worktree. Commit on
    task/MT-02S-spec-amendment and push it. No PR, no merge.
```

## Handoff

### What changed

MT-02S proposes six amendments for the owner's signature. The terrain file
wraps the existing projection. The two plain display formats keep their
version messages, flat ground, camera opening and playback timer.

The table quotes the changed sentences. A dash means an addition. The
common pending-signature marker and unchanged text are omitted. Old text
and line references use `714ef33`. The cited implementation matches MT-02
at `6de9b89`. Source paths are relative to `frontend/src/` or
`backend/src/living_island/`. CR references are in `docs/spec/`.

| Section | Old | Proposed | Source |
| --- | --- | --- | --- |
| Display envelope 0.3 §7, export | Exporters write `"display/0.3"` for every new export. | Exporters write `"display/0.3"` for every new display projection. | `sim/v2/scenarios/mountain_display.py:80–95`, `contract/terrain.py:21–25`, `api/generated/terrain-v1.schema.json:614–620` |
| §7, wrapper | — | Watch also reads an opt-in file with `terrain_schema_version` set to `"terrain/0.1"`. Its `display` member is an unchanged `display/0.3` projection, including the hash of the map rows joined by LF with a final LF. | `replay/loader.ts:11–16`, `sim/v2/scenarios/mountain_display.py:80–95`, `replay/crossField.ts:65–67`, `open-questions.md:1827–1830` |
| §7, relief | — | Its `relief` holds a map-sized grid of signed safe integers (`elevations`) and a positive safe integer (`stamina_per_level`). The outer `map_hash` is the engine's SHA-256 of a compact JSON object with sorted keys, where `base` is `display.map_hash` and `relief` contains both the grid and the rate. | `contract/terrain.py:12–35`, `sim/v2/scenarios/mountain_display.py:89–95`, `replay/crossField.ts:68–75` |
| §7, schema | — | If the top-level `terrain_schema_version` member is present, Watch checks the whole file against the terrain schema before checking the display and relief together. An unsupported terrain version or other schema failure reports "The file is not a valid ReplayBundle (…)" with the first error. | `replay/validate.ts:36–44,53–73`, `api/generated/terrain-v1.schema.json:2745–2771`, `frontend/tests/terrain-import.test.mjs:35–47` |
| §7, failed checks | — | Once the schema passes, a grid size mismatch reports a `relief` cross-field error and a mismatch in either hash reports a `map_hash` cross-field error. Watch shows the error and refuses the whole file. | `replay/crossField.ts:65–76,396–417`, `replay/validate.ts:71–73`, `replay/loadCoordinator.ts:9–18`, `App.tsx:51–65`, `shell/WatchShell.tsx:134–140` |
| §7, plain versions | Refusal messages: | Without `terrain_schema_version`, the replay version refusal messages are unchanged: | `replay/validate.ts:37–51`, `replay/loader.ts:11–16` |
| Frontend design 0.2 §2.1 | The island top is flat (maps have no heights); the bank at the shoreline is the only relief. | Without relief data the island top is flat and the bank at the shoreline is the only relief. With `terrain/0.1`, Watch draws recorded heights (§4.1). | `render3d/stage.ts:40–42`, `render3d/field.ts:39–43,118–120`, `render3d/relief.ts:14–27,38–43` |
| §3.1, opening | — | Only **Follow Ella uphill** opens in Close with the camera following Ella. Imports open at Island with follow off, even for the same file. | `i18n/watch.ts:129–130`, `App.tsx:51–56,165–167`, `shell/WatchShell.tsx:58–65`, `render3d/camera.ts:14–16,50–64`, `frontend/tests/terrain-import.test.mjs:77–91`, `open-questions.md:1832–1835` |
| §4, input | Watch reads one portable `display/0.2` file (DE-01 D2): the compatibility island's recorded physical projection (D5), public events and dated self-reports. Field names and semantics follow `display-envelope-v0.2.md`. | Watch reads one portable file (DE-01 D2) with the recorded physical projection (D5), public events and dated self-reports. It accepts `display/0.2`, `display/0.3` or the opt-in `terrain/0.1` wrapper around `display/0.3`. Field names and semantics follow `display-envelope-v0.2.md` as amended by `display-envelope-v0.3.md` (§7 for versions and refusals). | `replay/loader.ts:11–16`, `replay/validate.ts:34–73`, `api/generated/terrain-v1.schema.json:614–620,736–750,2745–2771`, `open-questions.md:1827–1831` |
| §4.1, inputs | The island picture is a deterministic function of `map.rows`. | Without relief the island picture is a deterministic function of `map.rows`. With a validated `terrain/0.1` file, Watch also uses `relief.elevations`. | `render3d/stage.ts:40–42`, `render3d/field.ts:42–47,118–130`, `replay/validate.ts:64–73` |
| §4.1, surface | — | At each land tile centre the ground height is the recorded integer level times 0.42 tile units (provisional display scale). Watch interpolates between centres and fades the relief at the bank, ignoring sea elevations. | `render3d/relief.ts:1–2,13–40`, `render3d/surface.ts:5–18`, `contract/terrain.py:12–18`, `open-questions.md:1832–1833` |
| §4.1, placement | — | On slopes, props and residents' contact shadows follow the ground. When the observer enables follow, the camera targets the ground height at the resident's position. | `render3d/props.ts:72,102,134–141`, `render3d/field.ts:123–130`, `render3d/residents/slope.ts:66–83`, `render3d/watch.ts:120–121`, `render3d/camera.ts:26–28,118–126` |
| §4.1, feet | — | Watch fits each boot to the surface for standing and walking figures. It animates strides only along chained recorded moves with reduced motion off. Work and lying poses keep their original shapes at ground height. | `render3d/figures.ts:174–175,234–244`, `render3d/residents/index.ts:38–49,139–144,180–197`, `render3d/residents/slope.ts:74–89,101–131` |
| §4.1, Debug | — | Debug keeps the flat tile view. | `App.tsx:162–171,187–188`, `render/MapCanvas.tsx:39–41`, `open-questions.md:1830–1831` |
| §5.1, playback | — | During `terrain/0.1` playback, Watch advances at most one recorded tick per animation frame. If another tick is already due, it schedules the next tick one interval from that frame. Debug and plain display files keep their interval timer. | `controls/PlaybackBar.tsx:24–40`, `replay/clock.ts:29–40`, `replay/store.ts:142–145`, `frontend/tests/terrain-import.test.mjs:93–107` |
| CR-MT-02 status | — | **Spec text drafted in MT-02S; awaiting owner signature** | `open-questions.md:1822–1835`, `docs/tasks/post-p3.5/MT-02S.md:40–41` (goal 3) |

### Checked and left unchanged

| Place checked | Reason |
| --- | --- |
| Display envelope 0.2, scope and version, header and frames, public events, self-reports, publication and inspection | The 0.3 scope table already assigns version handling to §7. The row digest still identifies the inner map. The wrapper adds no public event, report or inspection input. |
| Display envelope 0.3, scope, §§1–6 and §8 | The schema embeds the same projection. Membership, descriptors, scripted control, processes, poses and craft example still describe that projection. |
| Display envelope 0.3 §7, plain messages and preserved replay and tick | The version gate retains the exact messages, including the two-version text for unknown replay versions. Only a successful load replaces the replay. Malformed JSON still fails before version detection. |
| Frontend design 0.2, opening, §§1, 2.2, 3.1 camera controls, 3.2–3.3 | DE-02 remains the base contract, qualified in §4. Read-only display, designs, portraits, stops, release on pan, zoom or selection, lens, assets and budgets still apply. The guided action opts into follow separately from selection. |
| §§4.1–4.6, remaining scene rules | The legend, tile classes, scatter seed, landmarks and drawn offsets still come from rows. Heights change placement on the surface. Stocks, holdings, slide or jump on a broken chain, bob limit, shared tiles, speech and daylight retain their existing rules. |
| §§5.1–5.6, remaining interface rules | Tick order, speeds, seek, marks, panels, cues, dialogue and optional inspection are unchanged. Debug already has the tile grid. The new example is a load action. |
| §§6–11 | The button has both languages. Compact header styling is below the supported sizes. No new inferred fact or game logic. Reduced motion suppresses the stride while keeping ground contact. |
| §§12–15 | CV-T01 still checks display refusals and retention. CV-T02, T04, T09, T17 and T18 still cover tile classes, motion, playback, selection and flat Debug. The historical change set, owner decisions and limits need no new disposition. |
| Frontend design 0.1 §§3–4, 6 and 8, P1 replay §§2 and 4, interface contract §5a | Frontend design 0.2 §13 and the display envelopes supersede the old rendering and wire rules for v2. P1 §4.2 still specifies the same controls, tick units and speeds. |
| World engine §§2, 4, 6 and 9, world rules §§4–5, world–agent protocol §4.2, starter content §5.8, evaluation replay and inspection references | The outer identity matches the engine. Watch uses the elevation layer for display. Charging, routing, visibility, the base map, agent inputs and inspection binding stay with their existing owners. |
| Open questions, CR-MT-01 and CR-MT-02 body | The earlier decision and the full direction, provisional scale and remaining choices are intact. |

### Commands and results

Ran offline with `DEEPSEEK_API_KEY` unset, `LIVING_WORLD_TMP=F:\li-tmp` and
`UV_CACHE_DIR=F:\uv-cache`. No `.env` access, live run or paid model call.
Git trust and long paths were set only for these commands.

| Command | Exit | Result |
| --- | ---: | --- |
| `git diff 193887f..6de9b89` by path, `git grep` and numbered file reads | 0 | Compared the contract, export, loader, scene, camera, playback and tests with CR-MT-02. |
| `uv sync --directory backend --locked --offline` | 0 | Installed locked dependencies. |
| `pnpm --dir frontend install --offline --frozen-lockfile` | 0 | Reused locked dependencies from cache. |
| `pnpm --dir frontend run test:schema` | 0 | 24 checks passed across the legacy and two display schemas. |
| `node --test frontend/tests/terrain-import.test.mjs frontend/tests/relief-ground.test.mjs frontend/tests/relief-walk.test.mjs` | 0 | 12 passed, including terrain validation, openings, playback and ground contact. |
| `node --input-type=module -` with the replay validator, source loader and store | 0 | Ten in-memory refusals kept the same loaded state at tick 1. Covered invalid versions, grid, rate, hashes and malformed JSON. |
| `uv run --directory backend --locked --offline python ../scripts/pytest_run.py --keep -p no:cacheprovider -q --tb=short` | 0 | 1,828 passed, 21 archived P3 evidence checks skipped in 506.23 s (`backend/tests/p3/test_provider.py:685–690,721–722`). Kept `F:\li-tmp\li-ab7626fc1b04`. |
| Python comparison against `git show`, `git diff --check 313b24c` and `git diff --quiet 313b24c -- backend frontend` | 0 | Four allowed files, six pending markers, one status line, 16 matching rows and 75 valid source ranges. Removing the quoted changes restores the original wording. No code diff. |

### Deviations

The acceptance suites do not parse any amended spec. The backend reads a
different spec in `backend/tests/v2/m13/pack/test_starter.py:124–143`.
Outside those suites, `frontend/tests/smooth-audit.py:103–105` copies
frontend design lines 107–129 and the CV-T09 row. The earlier paragraphs
were rewrapped to preserve that range. Both excerpts match the baseline.

Initial sandbox attempts could not lock the uv and pnpm caches (exits 2
and 1) or the worktree index (`git add`, exit 128). Authorized retries
exited 0. Git needed command-scoped trust for this checkout. Used
`git grep` because `rg` was unavailable.

### Open questions

No conflict found between CR-MT-02 and MT-02 at the pinned revision.
Production relief selection and tuning remain open. The display scale
is provisional. Independent review of the combined changes and the
owner's signature are pending.

### Required fields

1. `base_commit` / `result_commit` — `313b24c6cc5ba47f2ee257066dcf531350cee2ba` (card on `714ef33`) / `6b8180765e2527142549f9f338d521f31174c25e` (spec proposal before this handoff).
2. `status` — READY_FOR_REVIEW.
3. `scope_changed` — No. Documentation only.
4. `human_interventions` — 0 during execution.
5. `rework_rounds` — 0 review rounds.
6. `verification` — Gate 1 results above. Gate 2 and Gate 3 NOT_RUN. No live evaluation.
7. `open_questions` — Production selection and tuning as above. No unresolved drafting discrepancy.

## Gate 2 (Claude Opus, 2026-12-12)

Reviewed together with the MT-02 Gate 2 follow-up at `7f0997e` (MT-02 `cd783e4`
merged into this branch). Verdict: **PASS**, no blocking items.

- B1 fixed: the five kit and map preview pages draw again in headless Chrome; the
  camera reads the elevation range only for relief files; no partial-field cast is left.
- N1: flat files draw exactly as before. Six Watch frames (Example and Scripted craft,
  Island, Mid, Close) at `ab579db` and `7f0997e` differ by 0 scene pixels; only the new
  toolbar button differs.
- Mutations: camera guard removed, once-per-frame clock for every file, relief shader
  for every file, plus the six from the first round, all caught.
- Spec text: every amended sentence matches the code; no new rules or numbers; wording
  for files without relief reads as before. Twelve traceability rows spot-checked.
- Checks: backend 1,828 passed, 21 skipped; ruff, format, mypy, lint-imports (14 kept);
  frontend lint, typecheck, build, test:schema, test 350/350; contract generators clean.

Coordinator follow-ups on the nits:
- The traceability table pins `6de9b89`. The MT-02 fix later moved the §5.1 playback
  logic from `PlaybackBar.tsx:24-40` to `frontend/src/replay/clock.ts:44-58`, and
  `render3d/camera.ts` lines shifted by about three.
- Added one clause to frontend design §4.1 (feet bullet): on a slope a walking figure
  also leans with the grade and sways slightly, within the §4.3 bob limit. The reviewer
  found this motion in the code but not in the spec text.
- `PlaybackBar` restarting its timer when a new file loads is harmless; no change.

Gate 3 (owner signature on CR-MT-02) is pending.

## Gate 3 (owner, 2026-12-12)

The owner signed the CR-MT-02 spec text from MT-02S on 2026-12-12 and approved merging
MT-02 with it. The amendment markers in `display-envelope-v0.3.md` and
`frontend-design-v0.2.md` now read "signed by the owner 2026-12-12", and the CR-MT-02
status line in `docs/spec/open-questions.md` is updated. No other spec text changed.
