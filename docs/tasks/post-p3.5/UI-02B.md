# Task UI-02B: UI study "Tabletop cards" (C + D)

[UI-02A](UI-02A.md) studies a second direction on the same screens and data. The owner
will compare the two image for image. See [ART-01](ART-01.md) for why: UI-01 came out as
a generic default, so each study is tied to concrete visual references and concrete
material rules.

## Brief

```text
Task ID / title: UI-02B — UI study "Tabletop cards": board-game cards and tokens over a
  quiet, map-native watch view
Spec baseline (commit SHA): tip of task/ART-01-wave3-base
Goal / non-goals:
  Goal: a browsable study of three viewer screens in which the default watch view is
  almost free of panels (small outlined icons and tags float on the island) and every
  detail opens as a designed board-game card: resident cards, request cards, agreement
  cards and delivery tokens, with one strict icon system. It must look nothing like
  UI-01's generic cream web page.
  Non-goals: 3D work (map plates are captured images); production code; backend or
  contract changes; new resident art.
Lane / depends on: viewer UI, wave 3 (see ART-01).
Executor: Codex CLI, gpt-6.2 astra, reasoning effort high. Gate 2: Claude Code.
Allowed files:
  demos/visual-demos/ui-cards/**
  demos/visual-demos/src/demos/ui-cards/**
  docs/tasks/post-p3.5/UI-02B.md (Handoff only)
  docs/tasks/post-p3.5/evidence/UI-02B/**
  Read-only: everything else, including ui-study/ (UI-01) and style-slice-clay/.

References (look, do not copy):
  F:/p35-w1/ui-refs/cards/ — Wingspan (card anatomy, icon-and-number rows, a mat that
  holds cards), Cozy Grove (cream boxes with a coloured name tab, item grids), Kainga
  (parchment technology cards), Dorfromantik and Bad North (near-empty map with small
  white outlined icons), Mini Motorways (strict flat symbols), Disco Elysium (a tall
  reading column).
  These are other studios' screenshots: never copy, trace or commit them, and never put
  them in the page. Draw every card frame, icon and pattern yourself (CSS, SVG, canvas).
  Also read docs/tasks/post-p3.5/art-references.md, including the UI references section.

Material rules for this direction:
  - Watch by default: the island fills the stage; only letter tags, small outlined state
    icons (action, low need, carrying) and speech bubbles float on it, plus a thin time
    bar. Everything else is one click away.
  - Cards are the unit of detail. Each card type has its own fixed anatomy: title band,
    portrait or icon window, icon-and-number rows, rule text area, footer. Card types:
    resident, LLM speech, rule template (with its structured terms laid out like a card's
    rule text), agreement (both parties and the terms), delivery token or receipt, and a
    debug-only failed-speech card.
  - Dialogue is a vertical stack of cards, chronological, newest at the bottom.
  - One icon set for needs (satiety, hydration, stamina, health), items (apple, canteen),
    actions and entry types. Icons must read at 16 px and in greyscale; colour is only a
    second cue. Each resident has a card colour taken from their shirt.
  - Chinese text: use only fonts installed on this machine (for example Microsoft YaHei,
    DengXian, KaiTi). Record the choices and suggest bundlable open-licence fonts for
    production in DESIGN.md (no downloads now).

Screens (one route each, shared clock, selection and language):
  1. Watch: full-stage island plate with floating cues, roster as small cards, the card
     stack column, time bar with playback, watch/debug and zh/EN controls.
  2. Resident card for each of the three residents.
  3. Dialogue record for the pair thread Ella and Mia.

Data rules (owner decisions; see DE-01 and ART-01):
  - Use the shared fixture (src/shared/scenario.ts) for values and times.
  - Group dialogue as a pair thread (participants and listeners), not a named place or
    session. Deliveries are independent transfer marks; do not claim a delivery fulfils
    a promise.
  - The fixture's draft (kind "draft") must not appear in Watch. Debug may show it only
    as "speech the system recorded as failed"; label it so.
  - Rule-resident lines: a labelled template line plus a structured request card.
  - The card expression is derived from needs by a rule you state in DESIGN.md and label
    "based on needs" on screen; it is never the resident's own feeling.
  - Self-reported intention and reason are labelled as the resident's own words.

Map plates: run the style-slice-clay page from this worktree on a spare port, hide its
  controls in the capture script (DOM only, no edits to its files), and capture clean
  full, mid and close plates at 14:05 into ui-cards/assets/. Portraits: capture from the
  residents-clay page in the same way.

Deliverables:
  1. The study at /ui-cards/ (dev port 5197) at 1600 x 1000 and 1280 x 800.
  2. ui-cards/DESIGN.md: rationale; tokens (colours, type roles for Chinese and Latin,
     spacing, card anatomy); the icon set with names; component inventory; a table that
     maps each reference image to the component it informed and what was deliberately
     not taken; the needs-to-expression rule; the dialogue entry table (type, visual
     treatment, data field).
  3. A capture script and captures of every screen at both sizes in both languages plus
     a greyscale dialogue capture and an icon sheet at 16 px, in
     docs/tasks/post-p3.5/evidence/UI-02B/.
  4. A self-critique section: compare your captures with the references and with UI-01,
     list concrete problems, fix them, record what changed.

Acceptance:
  Positive: all screens at both sizes and languages without overlap or clipped text; the
    island fills the stage and the default watch view has no persistent side panels other
    than the dialogue column and time bar; dialogue chronological everywhere; card types
    distinguishable in greyscale; body text contrast at least 4.5:1; Chinese body text at
    least 15 px.
  Negative: no reference image or traced shape in the repository or page; no console or
    page errors except a missing favicon; no external requests or web fonts; diff only in
    allowed paths.
  Determinism: no Math.random.

Verification commands:
  pnpm --dir demos/visual-demos install --frozen-lockfile --offline
  pnpm --dir demos/visual-demos exec tsc -p ui-cards/tsconfig.json --noEmit
  pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5197 --strictPort, then the capture script
  git diff --stat <base>..HEAD
```

## Handoff

### What changed

The [study](../../../demos/visual-demos/ui-cards/) opens at `/ui-cards/`. Watch places the current speaker, action and inventory cues on the island. Selecting a resident opens a portrait card with their four need values. The pair record keeps requests, quoted replies, agreements and independent transfer receipts in time order. Nearby speech and the debug-only failed line have separate cards.

The [design notes](../../../demos/visual-demos/ui-cards/DESIGN.md) document the portrait rule, material and type choices, all 13 private image references and the revisions made after comparing the captures with those references and UI-01. The [evidence directory](evidence/UI-02B/) contains the reproducible capture script and 23 images.

### Commands and results

- `pnpm.cmd --dir demos/visual-demos install --frozen-lockfile --offline` passed. All 33 packages came from the local store, with zero downloads.
- `pnpm.cmd --dir demos/visual-demos exec tsc -p ui-cards/tsconfig.json --noEmit` passed.
- `pnpm.cmd --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5197 --strictPort` served both source studies and UI-02B. `python docs/tasks/post-p3.5/evidence/UI-02B/capture.py --plates` captured full, mid and close plates at 14:05, measured labelled head positions, and captured five portrait windows from the resident study.
- `python docs/tasks/post-p3.5/evidence/UI-02B/capture.py` passed in local Chrome. Watch and all three resident cards were captured at 14:05, and the pair record at 14:20, in Chinese and English at both 1600 × 1000 and 1280 × 800. Extra captures cover greyscale dialogue, the failed-speech Debug card and the icon sheet at 16 px.
- The script exercised playback, seeking, scale controls, earlier history, navigation, language and Debug. The recorded order, clock, public/failed visibility, document bounds, detail clearance and complete pair-stack fit passed. Visible text samples met 4.5:1 against the rendered colour surface, and Chinese text samples were at least 15 px. The browser reported zero page or console errors and zero external requests. The server exited cleanly after the checks.
- `git diff --check 228d92a..HEAD` and `git diff --stat 228d92a..HEAD` passed on the result commit. The 43 implementation and evidence files are within the allowed paths. The follow-up commit records this handoff.

### Deviations

None. Windows used the pnpm command shim because the PowerShell script shim was disabled.

### Open questions

None for Gate 1. Claude Code owns Gate 2. The owner’s comparison with UI-02A follows separately.

### Required fields

1. `base_commit` / `result_commit` — `228d92ae19c6deb4f0451b333ec3c644f0ecde90` / `da64753a3b0b345015fb3672dfd70cced146b197`.
2. `status` — READY_FOR_REVIEW.
3. `scope_changed` — no.
4. `human_interventions` — no design or data decisions requested during execution.
5. `rework_rounds` — three executor polish passes covering card hierarchy, small-viewport fit and contrast. Zero Gate 2 rounds.
6. `verification` — task-card Gate 1 passed on port 5197. Production backend, frontend and contract suites were outside this study’s verification commands.
7. `open_questions` — none for this study.

## Gate 2 review (Claude Code, 2026-11-30)

Result: PASS. Status ACCEPTED as a direction study for the owner's comparison.

Checked independently:
- Scope: `git diff --name-only 228d92a da64753` stays in the allowed paths.
- Reference safety: no committed image matches any file in `F:/p35-w1/ui-refs/`; the
  page and sources reference no reference path or remote URL; icons are drawn here.
- `tsc -p ui-cards/tsconfig.json --noEmit` exits 0; no `Math.random`.
- Watch, the three resident cards, the dialogue stack, the debug dialogue, the greyscale
  dialogue and the 16 px icon sheet were inspected. The direction is clearly distinct
  from UI-01. The island fills the stage; the default watch view carries only tags,
  small state icons, bubbles, the card stack and the time bar; card types differ in
  anatomy and survive greyscale; dialogue is chronological; the draft stays out of
  Watch; the needs-based expression is labelled.

Notes for the owner's choice and for SPEC-01:
- Detail screens switch to a dark, blurred backdrop while Watch is light; the jump in
  tone between views needs a decision.
- Floating cues crowd when residents stand close (E and M at 14:05); production needs a
  collision rule for tags and icons.
- The resident card reads strongly as a game character card; the owner should judge
  whether that suits an observation tool.
- Microsoft YaHei, KaiTi and the Latin serif are system stand-ins; production needs
  bundlable, licensed faces.
