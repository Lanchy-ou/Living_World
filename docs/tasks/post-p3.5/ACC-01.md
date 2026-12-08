# Task ACC-01: Showcase run and viewer acceptance

Wave 3 of the [clay viewer plan](../../plans/clay-viewer-plan-v0.1.md). It closes the plan:
a real v2 showcase run is recorded, played end to end in Watch, and measured. Then the owner
signs Gate 3 for the viewer.

**Owner decision, 2026-12-08:** a paid showcase run of **one game day** (144 ticks) is
approved. The central estimate is CNY 0.3–0.6, with about CNY 4.1 reserved at peak rates.
The hard cap for this task is **CNY 5.00** in total, reserve included.

## Brief

```text
Task ID / title: ACC-01 — Showcase run and viewer acceptance
Spec baseline (commit SHA): be0076e (main after FE-04, PR #83)
Executor: Claude Code session on Claude Opus 5.5 (coordinator choice, 2026-12-08).
Goal / non-goals:
  Goal: close the clay viewer plan with frontend-design-v0.2 §12 CV-T09 and CV-T15, the
  default flipped to Watch, superseded viewer code removed, and a Gate 3 sheet for the
  owner. Sources: frontend-design-v0.2 §3.3, §5.1, §12, §14 (D6), §15;
  display-envelope-v0.2; clay-viewer-plan-v0.1 §3 and §4; the M14 run procedure in
  docs/tasks/p3.5/M14-gate3.md and M14-provider-check.md;
  open-questions OQ-FE-05-1, OQ-ART-02-1, OQ-FE-04-1.

  1. Showcase run (CV-T15 input). Record one game day of the existing M14 case on HEAD:
     Ella on the LLM (schema 0.2 explorer, memory on), Ryan and Mia on rule-based-v0, the
     production compat-v1 content, seed 20261108, through tick 144. Use the live resident
     harness (`living_island.sim.v2.harness.live_resident`): preflight on the
     implementation commit, `run --live --through 144`, then offline `replay` and
     `export` into fresh directories. The export's `-source/replay.json` is the
     display/0.2 showcase replay; the export directory is its inspection archive.
     - Rehearse first without a provider (`run` without `--live`, through 144, in a
       scratch directory) and confirm that the offline replay and export work on HEAD and
       that the replay loads in Watch.
     - Write the owner release sheet in this card before any paid call: implementation
       commit, preflight SHA-256, provider, model alias and wire pins, the tariff
       re-checked on the official DeepSeek price page on the day of dispatch, the day-1
       call and attempt bound from the rehearsal, the reserve, the CNY 5.00 cap and the
       UTC dispatch window. The owner fills and signs the release and ledger inputs the
       harness reads.
     - The owner starts the paid command in their own PowerShell with
       DEEPSEEK_API_KEY in that process's environment. Write that command in the card.
       Never read, print, store or ask for the key; never put it in a file, a log or a
       command line.
     - After the run: offline replay with zero provider calls, export twice into fresh
       directories and compare the replay bytes and SHA-256 (determinism), and record the
       settled cost from the ledger.
  2. CV-T09. Production build, Chrome on the Intel Iris Xe (`--force_low_power_gpu`),
     1600 x 1000, DPR 1, Island stop, playing the showcase replay at 16 ticks per second,
     sampled over 6 s; playback visits every recorded tick in the sampled span. Record
     the largest triangle count and draw calls, and the frame rate in a visible
     (headed) window held to the display's refresh, not only headless. Pass: at most
     400,000 triangles and at least 60 fps. Name the replay by its SHA-256. Repeat the
     measurement on the default (NVIDIA) adapter for reference.
  3. CV-T15. Load the showcase replay in Watch from the production build and play it
     from tick 0 to the last tick at 16x, then seek through it. Capture at both supported
     sizes (1600 x 1000 and 1280 x 800), in zh and en, by day and at night: Island, Mid
     with follow, a resident card for each of the three residents, the dialogue stack
     and the full record. Load the inspection archive in Debug and open one decision
     record. Run the existing browser checks (`capture-watch.py` sections privacy,
     layout, busy-style overlap checks where they apply) against the showcase replay.
  4. Default to Watch. The app opens in Watch (today `App.tsx` starts in "Debug", per
     FE-01). The switch keeps the loaded replay and tick.
  5. Superseded code. Remove viewer code that nothing reaches after item 4 (for example
     pixel-art Watch paths, display-constant remnants, dead CSS and assets that only the
     old Watch used), each removal named in the handoff with how you showed it was
     unreachable (imports, tests, build). Keep Debug's flat Canvas view: D6 is decided
     again by the owner at Gate 3 (item 6), and FE-05 built Debug on it.
  6. Gate 3 sheet. Add an "Owner Gate 3 sheet" section to this card with the evidence
     table (CV-T09, CV-T15, cost, determinism) and these decisions for the owner, each
     with the current state and a recommendation:
     - D6: keep the flat Canvas Debug view, or retire it.
     - OQ-FE-04-1 item 1 / FE-05: Debug interface language (English only, or follows
       the 中文/EN switch).
     - OQ-FE-04-1 item 7: keep or remove the tick box in Watch's playback bar.
     - Whether the showcase replay is committed as the bundled example (state its size).
  Non-goals: new viewer features; simulation, decision, prompt or content changes; a
  second paid run; converting the old M14 capture; changing frozen specs or ADRs; the
  Debug language change itself (it waits for the owner's answer).
Lane / depends on: post-P3.5 clay viewer, wave 3. Depends on FE-04 and FE-05 (merged).
Allowed files / forbidden dependencies:
  - frontend/src/** and frontend/tests/** for items 4 and 5 and the checks of items 2–3.
  - frontend/public/** only to remove assets the old Watch alone used, or to add the
    showcase replay if the owner decides so at Gate 3 (not before).
  - docs/tasks/post-p3.5/ACC-01.md and docs/tasks/post-p3.5/evidence/ACC-01/**.
  - runs/** for the capture and exports (ignored; never committed).
  - No backend source, prompt, content or lockfile change. If the harness cannot record
    the one-day case on HEAD without a code change, stop and report what blocks it.
  - Do not edit docs/spec/, docs/adr/, docs/product/ or docs/spec/open-questions.md.
    Write spec gaps as open questions in the handoff; Gate 2 enters them.
  - No new dependencies.
Deliverables: the showcase capture and exports under runs/ (not committed) with their
  hashes in the card; CV-T09 and CV-T15 evidence; the default flip and removals with
  tests; the release sheet, the Gate 3 sheet and the handoff.
Acceptance (positive, negative, edge, determinism):
  - Positive: CV-T09 passes on the Iris Xe; CV-T15 plays every tick in order with no
    console error; Watch is the default; all checks below pass.
  - Negative: total spend stays at or under CNY 5.00, with the ledger showing it; no
    provider call happens outside the owner's paid command; Watch never shows inspection
    data (the privacy check stays green on the showcase replay).
  - Edge: the last tick and an uncommitted tail, if any, show nothing invented; a night
    capture shows sleeping residents.
  - Determinism: two offline exports give the same replay SHA-256; reloading the
    showcase replay gives the same scene state.
Verification commands: AGENTS.md frontend and contract commands; the backend commands
  too if any backend file changes (none should); the harness commands above; the
  browser checks named in items 2 and 3.
Open risks / deferred decisions:
  - The harness pins M14 names (run id `m14-ev06-ella`, the one-time live directory).
    Keep them unless they block the run; say in the handoff how the replay is named.
  - DeepSeek prices or the model alias may have changed since 2026-11-24. If the tariff
    makes the day exceed the CNY 5.00 cap, stop before dispatch and report.
  - The provider may refuse or rate-limit. Resume with the harness's `--resume`; never
    start a second fresh paid run without the owner.
```

## Working rules

- One mandatory stop: after the offline rehearsal and the release sheet, before any paid
  call. Report the rehearsal result, the sheet and the exact paid command, then wait.
  The coordinator relays the owner's go-ahead.
- Preview port 5205 for any dev server.
- Use a fresh `--basetemp` for any pytest run on Windows (AGENTS.md).
- Commit on `task/ACC-01-showcase-acceptance`; push; do not open a PR or merge.
- Append the Handoff with the seven required fields when done.
