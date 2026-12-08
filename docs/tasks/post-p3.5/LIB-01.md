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
