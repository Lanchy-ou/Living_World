# Task LIB-01: Keep the asset library's dev-only files out of the production build

Follow-up of ART-03 and ART-04 under the [asset library plan](../../plans/asset-library-plan-v0.1.md)
(rule "library is not scene", §2.1). It resolves OQ-ART-03-1 item 1 and OQ-ART-04-1
item 8 in `docs/spec/open-questions.md`.

## Brief

```text
Task ID / title: LIB-01 — Keep the asset library's dev-only files out of the production build
Spec baseline (commit SHA): 2a56388 (tip of task/ART-04-structures-poses, Gate 2 passed,
  not yet merged; this branch merges cleanly after it)
Executor: Claude Code session on Claude Opus 5.5 (tooling, plan §6.5).
Goal / non-goals:
  Goal: `library.glb`, `library.record.json`, `poses.glb` and `poses.record.json`
  (about 9.7 MB) sit in `frontend/public/clay/`, so `vite build` copies them to
  `dist/clay/` although only the dev-only specimen gallery (`frontend/specimens.html`,
  `frontend/src/specimens/**`) reads them. Move them to a folder the dev server serves
  but the build does not copy, and point every writer and reader at it.
  Non-goals: no change to any sculpt, catalogue row, GLB byte or record value; no change
  to `props.glb`, `residents.glb` or their records, which stay in `frontend/public/clay/`;
  no change to Watch, Debug or the production entry; no Vite multi-page build.
Lane / depends on: asset library tooling; ART-04 (adds `poses.glb`).
Allowed files / forbidden dependencies:
  Allowed: the four files (moved, bytes unchanged); `tools/blender/build.py`,
  `tools/blender/library/build.py`, `tools/blender/poses/build.py`,
  `tools/blender/README.md`; `frontend/src/specimens/gallery.ts`,
  `frontend/src/specimens/main.ts`, `frontend/src/specimens/sets.ts` (comments);
  `frontend/tests/asset-record.test.mjs`, `frontend/tests/library.test.mjs`,
  `frontend/tests/poses.test.mjs`; this card.
  Forbidden: `docs/spec/`, `docs/adr/`, `docs/product/`, generated files, any new
  runtime dependency.
Deliverables:
  1. The four files in `frontend/specimens/clay/`, byte-identical.
  2. `tools/blender/build.py` writes the library and poses families to
     `frontend/specimens/clay/` (option `--specimens-out`) and the others to
     `frontend/public/clay/` (option `--out`); the family scripts keep their `--out`.
  3. Gallery fetch paths under `specimens/clay/`; residents still from `clay/`.
  4. Tests read the new folder; a test pins that no library or poses file is in
     `frontend/public/`.
Acceptance (positive, negative, edge, determinism):
  Positive: `pnpm --dir frontend build` gives a `dist/` with no `library*` or `poses*`
  file; `/specimens.html` loads on the dev server and draws a library set and a pose set.
  Negative: a `library*` or `poses*` file put back under `frontend/public/` fails a test.
  Edge: CV-T20 still checks every clay GLB, in both folders, against its record.
  Determinism: two Blender builds through `tools/blender/build.py` give the committed
  SHA-256 of all four GLB files.
Verification commands: AGENTS.md frontend and contract commands; two Blender 5.2.5
  builds; a dev-server load of the gallery.
Open risks / deferred decisions: the open-question entries are not edited here
  (`docs/spec/` is outside this task); the reviewer or owner marks them resolved.
```

## Handoff

Executor: Claude Code session (Claude Opus 5.5), 2026-12-09. Worktree `F:\p35-w1\lib01`,
branch `task/LIB-01-dev-library-files`, based on `2a56388` (ART-04 tip). Not pushed; no PR.

### What changed

- `library.glb`, `library.record.json`, `poses.glb` and `poses.record.json` moved by
  `git mv` from `frontend/public/clay/` to `frontend/specimens/clay/`, bytes unchanged.
  Vite's dev server serves any file under the frontend root (the gallery already fetches
  `tests/fixtures/display-v2/dialogue.json` that way), so they are at
  `/specimens/clay/…`; `vite build` copies only `public/` and has the single entry
  `index.html`, so they no longer reach `dist/`. `vite.config.ts` is unchanged.
- `tools/blender/build.py`: the `library` and `poses` families (`SPECIMEN_FAMILIES`) write
  to `--specimens-out` (default `frontend/specimens/clay`); `props` and `residents` keep
  `--out` (default `frontend/public/clay`). The family scripts keep a required `--out`
  (a default would let `poses/build.py --only ella` overwrite the committed file with a
  subset); their docstrings say where the committed files live.
- `tools/blender/README.md`: the two output folders and options, and why the library and
  poses sit outside `public/`.
- Gallery: `gallery.ts` loads `specimens/clay/library.glb` and `specimens/clay/poses.glb`,
  and `clay/residents.glb` as before; `main.ts` fetches both records from
  `specimens/clay/`; comments in `sets.ts` follow.
- Tests: `asset-record.test.mjs` (CV-T20) checks every GLB against its record in both
  folders; `library.test.mjs` and `poses.test.mjs` read the new folder; new test
  `LIB-01 the production build copies no library or pose file: none is under public/`.

### Commands and results

| Command | Result |
|---|---|
| `pnpm --dir frontend install --frozen-lockfile` | exit 0 |
| `pnpm --dir frontend lint` / `typecheck` / `build` / `run test:schema` | exit 0 each |
| `pnpm --dir frontend run test` | exit 0; 190 tests, 190 pass |
| `dist/` after the build | `dist/clay/` holds `props.glb`, `props.record.json`, `residents.glb`, `residents.record.json`; `find dist -iname 'library*' -o -iname 'poses*'` finds nothing |
| Negative: a copy of `poses.record.json` put in `public/clay/`, then `node --test tests/library.test.mjs` | the LIB-01 test fails; copy removed |
| `uv sync --directory backend --locked`; the three `scripts/gen_*.py` | exit 0 each; `git status` shows no generated change |
| `python tools/blender/build.py --blender E:\Tools\blender-5.2.5-windows-x64\blender.exe --out <dir>/public --specimens-out <dir>/specimens`, twice | exit 0 both; each run writes props and residents to `public`, library and poses to `specimens`; both runs give the committed SHA-256: `props.glb` `e0a61606…ef42`, `residents.glb` `ed02be5a…0bce`, `library.glb` `b9efdf12…bf82`, `poses.glb` `01483e6c…8eda` |
| Dev server (`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5211 --strictPort`) | `/specimens/clay/library.glb` and `poses.glb` 200 `model/gltf-binary`, both records 200 `application/json`; `/specimens.html?set=deposits_full&level=Close` and `?set=poses_ella&level=Detail` draw their specimens, no console errors |

### Deviations

- None in scope. Not done: the backend checks (no backend file changed) and a push.
- The library and props builds write their records with CRLF on Windows
  (`write_text` without `newline`), so a fresh record differs from the committed one in
  line endings only; `.gitattributes` (`eol=lf`) normalises it. Pre-existing, untouched.
- `ruff check` on the three tool scripts (outside the CI ruff scope) reports import order
  and long lines that the old scripts already had; not changed here.

### Open questions

- OQ-ART-03-1 item 1 and OQ-ART-04-1 item 8 are resolved by this change but not edited
  (`docs/spec/` is outside the task). The reviewer or owner marks them.
- The branch is based on ART-04, which is not merged yet; merge ART-04 first, then this.

### Required fields

1. `base_commit` / `result_commit`: `2a56388` / `1728cbf` (work commit; this Handoff
   follows it).
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no.
4. `human_interventions`: 0.
5. `rework_rounds`: 0.
6. `verification`: frontend lint, typecheck, build, test:schema, test (190/190) exit 0;
   contract regeneration exit 0, no diff; two Blender builds exit 0 with the committed
   SHA-256 of all four GLBs; dev-server gallery check passed. `NOT_RUN`: backend ruff,
   mypy, import-linter, pytest (no backend change).
7. `open_questions`: mark OQ-ART-03-1 item 1 and OQ-ART-04-1 item 8 resolved; merge
   order ART-04 then LIB-01.

## Gate 2 review

Reviewer: Claude (coordinator), independent of the executor. Reviewed `1ca5b9a`
merged locally with `main` at `2b1fbfc` (after ART-04), in a separate worktree, on
2026-12-09.

**Verdict: PASS.**

| Check | Result |
|---|---|
| Locked installs, `lint`, `typecheck`, `build`, `test:schema` | exit 0 |
| `pnpm --dir frontend run test` after the build | 190 pass, 0 fail |
| The three type generators, then `git status` | no change |
| `tools/blender/build.py` twice, with `--out` and `--specimens-out` in fresh folders | identical SHA-256 for all four GLBs, equal to the committed files |
| `dist/` after the build | `dist/clay/` holds only `props.*` and `residents.*`; no `library*` or `poses*` file anywhere |

The change is a move plus path updates; the four files are byte-identical. The new
test fails if a library or pose file returns under `public/`. OQ-ART-03-1 item 1
and OQ-ART-04-1 item 8 are marked resolved in `docs/spec/open-questions.md`.
