# Task INT-01: Integrated viewer demo

The art and UI directions are chosen (see [ART-01](ART-01.md)). INT-01 joins them into one
running page: the live clay island from ENV-01, the clay residents from CH-01, and the
UI-02B card interface with UI-02A's typography and the chosen font set, all driven by
the fixture's timeline. It is the last demo before production code, and it answers
whether the pieces work together in motion and at a usable frame rate.

## Brief

```text
Task ID / title: INT-01 — Integrated viewer demo (clay island + clay residents + card UI)
Spec baseline (commit SHA): tip of task/ART-01-wave3-base
Goal / non-goals:
  Goal: one interactive page where the island, residents and UI are live together:
  residents move, act, speak and exchange items over the fixture day; the camera pans
  and zooms; bubbles, tags, cues, cards and the dialogue stack follow the clock; day and
  night follow daylight(t). It must stay readable and fast.
  Non-goals: production code under frontend/ or backend/; the v2 display envelope (DE-02
  owns it); new art (reuse ENV-01 and CH-01 assets); skeletal animation.
Lane / depends on: viewer, wave 4 (see ART-01); depends on ENV-01, CH-01, UI-02B, UI-02A.
Executor: Codex CLI, gpt-6.2 astra, reasoning effort high. Gate 2: Claude Code.
Allowed files:
  demos/visual-demos/viewer-int/**
  demos/visual-demos/src/demos/viewer-int/**
  demos/visual-demos/package.json and demos/visual-demos/pnpm-lock.yaml (font packages only)
  docs/tasks/post-p3.5/INT-01.md (Handoff only)
  docs/tasks/post-p3.5/evidence/INT-01/**
  Read-only: everything else. Copy code and assets you need from style-slice-clay,
  residents-clay and ui-cards into viewer-int and adapt them there; do not import across
  study folders and do not edit them.

Fonts (owner decision, font set ③; the only downloads allowed in this task):
  Add exactly these packages to demos/visual-demos with pnpm, then rebuild the lockfile:
    cn-fontsource-xiaolai-sc-regular   Xiaolai SC     residents' own words (zh)
    @fontsource/shantell-sans          Shantell Sans  residents' own words (Latin)
    @fontsource/noto-serif-sc          Noto Serif SC  world records and headings (zh)
    @fontsource/courier-prime          Courier Prime  world records, times, numbers (Latin)
    @fontsource/noto-sans-sc           Noto Sans SC   interface (zh)
    @fontsource/nunito                 Nunito         interface (Latin)
    @fontsource/fraunces               Fraunces       headings (Latin)
  All are SIL OFL 1.1. Load only the weights you use; keep the sliced unicode-range files
  so the browser loads only the glyphs it needs. Ship the fonts with the page (no CDN, no
  network). Record each package version, weight list and total font bytes in DESIGN.md.
  If a package is unavailable or not OFL, stop and report; do not substitute.

What to build:
  1. Scene: the ENV-01 island and lighting, including the day, dusk and night palettes.
     Replace the SL-02 residents with the CH-01 residents (residents-clay.glb) and their
     face paint strips.
  2. Motion from the fixture: positions from poseAt(id, t); walking residents move between
     tiles with a small bob; heading follows poseAt; social poses turn partly towards the
     camera as in SL-01; sleeping residents lie down; carried apples and the canteen are
     visible where SL-01/ENV-01 showed them; fruit trees show treeStock(id, t); ground
     apples follow the fixture. No world logic in the page: it only reads the fixture.
  3. Watch view (UI-02B base): the island fills the stage; letter tags, small outlined
     state icons and speech bubbles float above residents; the roster as small cards; the
     dialogue card stack; the time bar with marks and playback (1x, 4x, 16x minutes per
     second, step, scrub over the whole day 00:00 to 24:00).
  4. A collision rule for tags, icons and bubbles so they never overlap each other or
     cover a resident's head when residents stand close (Ella and Mia at 14:05). Document
     the rule.
  5. Typography from UI-02A applied to the card system with the font roles above: speech
     and self-reports in the handwritten faces; templates, requests, agreements, deliveries,
     times and values in the printed or typed faces with stamp and receipt treatments.
  6. Resident card and dialogue record as in UI-02B, but on a light backdrop that matches
     Watch (owner default, ART-01), with the card styling softened towards an observation
     file while keeping the card anatomy. The expression on the card follows the
     needs rule in ui-cards/DESIGN.md and is labelled "based on needs".
  7. Debug mode: resident IDs, tile coordinates, the terrain grid overlay, and the fixture's
     draft shown only as "speech the system recorded as failed".

Data rules (owner decisions; see DE-01 and ART-01): pair threads, no named places or
  sessions; deliveries are independent transfer marks; the draft never appears in Watch;
  rule residents show a labelled template line plus a structured request card; self-reports
  are labelled as the resident's own words; dialogue is chronological everywhere.

Deliverables:
  1. The page at /viewer-int/ (dev port 5198), at 1600 x 1000 and 1280 x 800, zh and en.
  2. viewer-int/DESIGN.md: what was taken from each study and what changed, the collision
     rule, the motion rules, font packages and bytes, and a self-critique after capture.
  3. A capture script and evidence in docs/tasks/post-p3.5/evidence/INT-01/: Watch at
     08:00, 14:05, 14:20, 19:30 and 22:00 at the full and mid distances; the close view at
     14:05; the resident card for all three; the dialogue record; debug at 14:10; a short
     sequence of frames (for example every 10 minutes from 13:30 to 14:30) showing motion
     and the 14:20 delivery; measurements.json.

Acceptance:
  Positive: everything above renders at both sizes and languages; residents never stand
    in sea or inside trees and rocks at any minute of the day (scripted check over all
    1,440 minutes against terrainAt and the scatter); tags, icons and bubbles never overlap
    (scripted check at every minute from 13:30 to 14:30); inventory and tree stock match
    the fixture before and after 14:20; the draft never appears in Watch; full-view frame
    rate at least 60 fps at 1600 x 1000 on this machine's integrated GPU while playing at
    16x, with draw calls and triangles recorded.
  Negative: no console or page errors except a missing favicon; no network requests beyond
    the local dev server (fonts included); diff only in allowed paths; no reference images
    from F:/p35-w1/ui-refs in the repository or page.
  Determinism: no Math.random; the same minute always renders the same state.

Verification commands:
  pnpm --dir demos/visual-demos install --frozen-lockfile   (after your lockfile update)
  pnpm --dir demos/visual-demos exec tsc -p viewer-int/tsconfig.json --noEmit
  pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5198 --strictPort, then the capture script
  git diff --stat <base>..HEAD
```

## Handoff

### What changed

The [integrated viewer](../../../demos/visual-demos/viewer-int/) runs the ENV-01 island and CH-01 residents underneath the observation cards. One fixture clock drives pose, light, fruit stock, carried items, speech, agreement and delivery. Mid and close follow Ella until a manual camera move. The roster opens the light resident files, and the chronological pile opens the pair record. Debug exposes the grid, coordinates, IDs and the recorded speech failure.

The [design notes](../../../demos/visual-demos/viewer-int/DESIGN.md) describe label placement, motion, the seven font packages and the visual revisions. [Evidence](evidence/INT-01/) includes 64 size/language captures, seven ten-minute sequence frames, three sheets taken during continuous playback and the GPU measurements.

### Commands and results

- Installed the existing 33 locked dependencies offline. Added exactly the seven named OFL packages with pnpm. `pnpm.cmd --dir demos/visual-demos install --frozen-lockfile --offline --store-dir F:/.pnpm-store` passed on the updated lockfile.
- `pnpm.cmd --dir demos/visual-demos exec tsc -p viewer-int/tsconfig.json --noEmit` passed.
- `pnpm.cmd --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5198 --strictPort` served the viewer. `python demos/visual-demos/viewer-int/capture.py` exited 0 in Chrome 158.0.8127.88. Both viewport sizes and both languages passed at full, mid and close. Continuous 4× capture covered the reply, delivery and departure at each distance.
- The full-day check covered all 4,320 resident-minutes against sea and 197 rendered obstacle footprints. The smallest spare clearance beyond the resident envelope was 0.0207 tile. The 732 layout checks covered every minute from 13:30 through 14:30 in twelve view configurations. Each kept all three pins visible and their contents clear of each other and all three heads.
- Inventory and tree-stock boundary checks passed, including 14:19 and 14:20. Watch excluded failed speech and Debug showed it from 14:10. Pan, wheel zoom, step, scrub and restart passed. Revisiting 14:05, 14:20 and 19:30 from other light and inventory states produced identical screenshots. The browser recorded zero page errors, console errors, failed HTTP responses or external requests.
- At 1600 × 1000, DPR 1, full view and 16×, the Intel Iris Xe rendered **133.28 fps** (800 frames in 6.003 s). The final frame used 48 draw calls and 316,125 triangles including the lens pass. [Measurements](evidence/INT-01/measurements.json)
- `git diff --check 10808b0..HEAD` and `git diff --stat 10808b0..HEAD` passed on the result commit. Its 101 changed paths are within the card's allowlist. This follow-up commit records the handoff.

### Deviations

None from the card. The first fruit tree sits toward one corner of its fixture tile so its full crown clears Ella's morning path. The CH-01 model already contains Ella's flask. The capture uses that sculpt and checks the recorded fill state on the card.

### Open questions

None for Gate 1. The owner reserved the light detail backdrop and softer file styling for confirmation in SPEC-01.

### Required fields

1. `base_commit` / `result_commit` — `10808b0959cc1367ad494524dbb21fe9435e2897` / `3bbf44780b89ca5a3c5999187418ec5f7d7e80e7`.
2. `status` — READY_FOR_REVIEW. Gate 2 belongs to Claude Code.
3. `scope_changed` — no.
4. `human_interventions` — no design or fixture decisions requested during execution.
5. `rework_rounds` — three executor passes covered the backdrop, flask and orchard clearance, the capture's connection to the mounted camera, and repeatable shadows on a revisit. Zero Gate 2 rounds.
6. `verification` — task-card Gate 1 passed, including the all-day terrain check, cue sweep, capture matrix, determinism and integrated-GPU playback budget.
7. `open_questions` — none for INT-01. SPEC-01 retains the two visual defaults above.

## Gate 2 review (Claude Code, 2026-11-30)

Result: PASS. Status ACCEPTED as the integration reference for SPEC-01 and the production
port.

Checked independently:
- Scope: `git diff --name-only 10808b0 3bbf447` stays in the allowed paths; package.json
  adds exactly the seven named OFL font packages and nothing else.
- `tsc -p viewer-int/tsconfig.json --noEmit` exits 0; no `Math.random`; fonts are imported
  from the installed packages (no CDN URLs); no committed image matches any file in
  `F:/p35-w1/ui-refs/`.
- Watch at mid distance, the pair record and Ella's card were inspected. The island fills
  the stage; the cues stay clear of each other at 14:05; the record is chronological with
  distinct template, LLM, agreement and transfer cards; the light backdrop is applied;
  residents' words use the handwritten faces and records the printed faces; the expression
  is labelled "based on needs".
- The recorded measurements (133 fps, 316,125 triangles at 1600 × 1000 on Iris Xe while
  playing at 16x) meet spec §3.3. Runtime checks rely on the recorded capture run.

Notes for SPEC-01:
- The resident card still reads as a game card; its final styling is owner decision D2.
- The "low" mark and the worried expression use the display constant 30; the final
  meaning of "low" is owner decision D4.
