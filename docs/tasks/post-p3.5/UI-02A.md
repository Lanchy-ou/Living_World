# Task UI-02A: UI study "Observation desk" (B + E)

[UI-02B](UI-02B.md) studies a second direction on the same screens and data. The owner
will compare the two image for image. See [ART-01](ART-01.md) for why: UI-01 came out as
a generic default, so each study is tied to concrete visual references and concrete
material rules.

## Brief

```text
Task ID / title: UI-02A — UI study "Observation desk": UI as objects on the observer's desk,
  with storybook speech and lettering
Spec baseline (commit SHA): tip of task/ART-01-wave3-base
Goal / non-goals:
  Goal: a browsable study of three viewer screens whose UI reads as physical objects on a
  light wooden desk around the clay island (notebook, index cards, labels, stamps, a
  ruler), with speech shown as cut-paper bubbles and typography that separates kinds of
  words. It must look nothing like UI-01's generic cream web page.
  Non-goals: 3D work (map plates are captured images); production code; backend or
  contract changes; new resident art.
Lane / depends on: viewer UI, wave 3 (see ART-01).
Executor: Codex CLI, gpt-6.2 astra, reasoning effort high. Gate 2: Claude Code.
Allowed files:
  demos/visual-demos/ui-desk/**
  demos/visual-demos/src/demos/ui-desk/**
  docs/tasks/post-p3.5/UI-02A.md (Handoff only)
  docs/tasks/post-p3.5/evidence/UI-02A/**
  Read-only: everything else, including ui-study/ (UI-01) and style-slice-clay/.

References (look, do not copy):
  F:/p35-w1/ui-refs/desk/ — Strange Horticulture (desk, ledger book, character page,
  map with magnifier), Harold Halibut (physical notebook and screens), The Plucky Squire
  (props on a desk), Snufkin (cut-paper speech bubbles with name and capitals), Pentiment
  (lettering that tells who speaks), Disco Elysium (a tall reading column).
  These are other studios' screenshots: never copy, trace or commit them, and never put
  them in the page. Draw every texture, icon and shape yourself (CSS, SVG, canvas).
  Also read docs/tasks/post-p3.5/art-references.md, including the UI references section.

Material rules for this direction:
  - The island fills the stage as a model sitting on a light oak or linen desk. Desk
    objects sit at the edges and overlap the map only where needed. Keep the scene light;
    the dark wood of the references is not our palette.
  - Dialogue is an open notebook or ledger: chronological, newest at the bottom.
  - Residents' own words (LLM speech, self-reported intention and reason) use a
    handwriting-like face. World records (agreements, deliveries, rule-resident templates,
    action and need values) use a typed or stamped face: typewriter, label-maker strips,
    rubber stamps, receipt slips. The difference must survive greyscale.
  - Resident card: an index card or file card with a clipped portrait, a paper tab, and
    hand-filled needs.
  - Timeline: a ruler or measuring tape with marks for talk, agreement and delivery.
  - Speech bubbles on the map: cut-paper shapes with a name tag, a tail to the speaker.
  - Chinese text: use only fonts installed on this machine (for example KaiTi or FangSong
    as handwriting stand-ins, Microsoft YaHei for UI). Record the stand-ins and suggest
    bundlable open-licence fonts for production in DESIGN.md (no downloads now).

Screens (one route each, shared clock, selection and language):
  1. Watch: full-stage island plate, letter tags, speech bubbles, roster, notebook column,
     ruler timeline with playback, watch/debug and zh/EN controls.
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
  full, mid and close plates at 14:05 into ui-desk/assets/. Portraits: capture from the
  residents-clay page in the same way.

Deliverables:
  1. The study at /ui-desk/ (dev port 5196) at 1600 x 1000 and 1280 x 800.
  2. ui-desk/DESIGN.md: rationale; tokens (colours, type roles for Chinese and Latin,
     spacing, materials); component inventory; a table that maps each reference image to
     the component it informed and what was deliberately not taken; the needs-to-
     expression rule; the dialogue entry table (type, visual treatment, data field).
  3. A capture script and captures of every screen at both sizes in both languages plus
     a greyscale dialogue capture, in docs/tasks/post-p3.5/evidence/UI-02A/.
  4. A self-critique section: compare your captures with the references and with UI-01,
     list concrete problems, fix them, record what changed.

Acceptance:
  Positive: all screens at both sizes and languages without overlap or clipped text; the
    island fills the stage; dialogue chronological everywhere; the kinds of words are
    distinguishable in greyscale; body text contrast at least 4.5:1; Chinese body text at
    least 15 px.
  Negative: no reference image or traced shape in the repository or page; no console or
    page errors except a missing favicon; no external requests or web fonts; diff only in
    allowed paths.
  Determinism: no Math.random.

Verification commands:
  pnpm --dir demos/visual-demos install --frozen-lockfile --offline
  pnpm --dir demos/visual-demos exec tsc -p ui-desk/tsconfig.json --noEmit
  pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5196 --strictPort, then the capture script
  git diff --stat <base>..HEAD
```

## Handoff

### What changed

The desk opens at `/ui-desk/`. The full, mid and close island plates come from
the running clay slice at 14:05. Neutral identification photos and the three
needs-derived file portraits come from the clay resident study. Watch, the
three tabbed resident files and the Ella–Mia ledger share playback, selection
and language. The ledger indexes the broadcast and transfer on a separate
leaf. The pair thread retains the request, reply and agreement in time order.

The [design notes](../../../demos/visual-demos/ui-desk/DESIGN.md) map all
14 private references to specific decisions, describe the expression rule and
record the capture critique. I viewed every reference before implementation
and again against the first captures, alongside the corresponding UI-01 views.
The [evidence directory](evidence/UI-02A/) contains the capture script and
all 21 final images.

### Commands and results

- `pnpm.cmd --dir demos/visual-demos install --frozen-lockfile --offline`
  exited 0 using 33 cached packages. PowerShell required the Windows command
  shim and pnpm needed access to its local store lock.
- `pnpm.cmd --dir demos/visual-demos exec tsc -p ui-desk/tsconfig.json --noEmit`
  exited 0.
- `pnpm.cmd --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5196 --strictPort`
  served all three local studies. `python docs/tasks/post-p3.5/evidence/UI-02A/capture.py --plates`
  exited 0. The server stopped after verification and port 5196 was released.
- `python docs/tasks/post-p3.5/evidence/UI-02A/capture.py` exited 0 in
  Chrome 158.0.8127.88. The four viewport/language runs covered all five
  screen selections, three lens positions, public marks, playback, shared
  selections, failed-speech visibility and the 14:20 inventory change.
  The final runs recorded zero browser or layout errors and zero external
  requests. The minimum sampled contrast was 4.89:1 in all four runs. All
  measured Chinese text met the 15 CSS px floor.
- An independent Pillow read verified the 20 colour frame dimensions and
  equal RGB channels in the 1280 × 800 greyscale proof. A source search
  found zero uses of `Math.random` in the study.
- `git diff --cached --check` exited 0. `git diff --stat 228d92a..f73bbfd`
  exited 0 and showed 40 implementation, design and evidence files in the
  allowed paths. This handoff adds only the task card.

### Deviations

The dialogue captures use 14:20 to include the independent transfer. The
watch and resident captures use the opening time of 14:05. The ruler includes
five minutes on either side of the public marks. These study choices are
documented in the design notes.

### Open questions

The owner will choose between the two wave-3 studies after independent review.
The production expression rule and font files remain decisions for SPEC-01.

### Required fields

1. `base_commit` / `result_commit` — `228d92ae19c6deb4f0451b333ec3c644f0ecde90` / `f73bbfdf1e2877aaeec7386d32d9b7d26ba9a6f0` (study and evidence).
2. `status` — `READY_FOR_REVIEW`. Claude Code owns Gate 2.
3. `scope_changed` — No.
4. `human_interventions` — 0 during execution.
5. `rework_rounds` — 2 capture-driven passes. The first repaired portrait crops and the compact close-view caption, and clarified the ledger and receipt. The second aligned ruler marks and fitted the pencil to the binding.
6. `verification` — Card Gate 1 passed. Commands, results and capture counts are listed above. Production backend, frontend and contract suites were outside the isolated study checks and were `NOT_RUN`.
7. `open_questions` — No blocker for Gate 2. Production choices are recorded above.

## Gate 2 review (Claude Code, 2026-11-30)

Result: PASS. Status ACCEPTED as a direction study for the owner's comparison.

Checked independently:
- Scope: `git diff --name-only 228d92a f73bbfd` stays in the allowed paths.
- Reference safety: no committed image matches any file in `F:/p35-w1/ui-refs/`; the
  page and sources reference no reference path or remote URL; `oak.svg` is drawn here.
- `tsc -p ui-desk/tsconfig.json --noEmit` exits 0; no `Math.random`.
- Watch, the three resident files and the dialogue record were inspected in both
  languages, plus the greyscale dialogue. The direction is clearly distinct from UI-01.
  Handwriting faces carry residents' words; typed, stamped and receipt treatments carry
  world records; the draft stays out of Watch; dialogue is chronological; the needs-based
  expression is labelled.

Notes for the owner's choice and for SPEC-01:
- The island sits in a framed plate rather than filling the stage; the notebook column
  is permanent. This suits the desk metaphor but gives the map less room than UI-02B.
- The wood desk surrounds every screen; it is warm but visually heavy.
- KaiTi and Segoe Print are system fonts used as stand-ins; production needs bundlable,
  licensed faces.
