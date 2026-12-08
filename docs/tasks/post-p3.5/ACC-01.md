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

## Offline rehearsal (2026-12-08)

The rehearsal ran the case on HEAD without a provider, using the harness's synthetic
transport (every model answer is a schema-valid `wait`). Nothing was sent anywhere.

- **The case is unchanged from M14.** The preflight on `be0076e` matches the M14 preflight
  (`F:/p35-w1/ev06r3/runs/m14-ev06-ella-preflight.json`) field for field except
  `implementation_commit` and `live_directory`. Pack, compat config, map, setup, seed,
  profile hashes, prompt and schema hashes for all six call kinds, the pinned rehearsal and
  the reserve are identical. `backend/`, `content/` and `uv.lock` do not differ between
  `be0076e` and the card commit `2fc0390`.
- `run --through 144 --implementation be0076e --out ../runs/acc01/rehearsal` paused at tick
  144 in about one minute (exit 0).
- Offline `replay` reached tick 144 with zero provider calls and zero uncommitted attempts.
  World SHA-256 `b1ef66ad2601da0546b829d99911026bd543ec01c923d547694fa798e1d3e466`, store
  SHA-256 `6c2896fcd0a96042fa3b8311de70e694b6df70e34b9a05b4d4ce8dd8e7d4858b`.
- Two `export` runs into fresh directories gave the same replay (145 frames, ticks 0–144,
  476,365 bytes, SHA-256 `7860b6e3fffb1368cc3427d7ada78912ec43430999260134208c8ac37536c072`)
  and the same inspection index (`ef081b24b511335d64631b66f77222dc5104309b64f74dde24d0c8f227e6291c`),
  with 144 decision records each.
- The rehearsal replay loads in Watch on the dev server (port 5205, Chrome on the Intel
  adapter, 1600 x 1000). Seeking to ticks 0, 36, 72, 108, 143 and 144 drew each tick with no
  page or console error.

**Naming.** The harness pins the M14 names. The run id inside the replay and seal is
`m14-ev06-ella`, and the live output must be the preflight's one-time directory
`F:/p35-w1/acc01/runs/m14-ev06-ella/`. They do not block the run, so they stay. The
showcase exports will be `runs/acc01-showcase-a/` and `runs/acc01-showcase-b/`, with the
display replay at `runs/acc01-showcase-a-source/replay.json`.

## Owner release sheet (prepared 2026-12-08, not yet signed)

| Item | Value |
| --- | --- |
| Implementation commit | `be0076e3cf1567cddacf158956b88b78c8749874` (main after FE-04; the backend is byte-identical at the card commit) |
| Preflight SHA-256 | `8c8c39718d1e5bda74d52b87df47ffcca32556b89cd90e4e088354d2c49b487c` (`runs/acc01-showcase-preflight.json`, equal to `live_resident preflight --implementation be0076e`) |
| Case | M14: Ella on the model (explorer profile, schema 0.2, memory on), Ryan and Mia on `rule-based-v0`, `compat-v1`, seed 20261108, `run --live --through 144` |
| Provider, model alias, wire | `deepseek-responses`, alias `deepseek-flash`, counter model `DeepSeek-V4.1-Flash-1017`; DL-06 Responses wire, reasoning `none`, `max_output_tokens` 8,000, no streaming (unchanged; [M14 provider check](../p3.5/M14-provider-check.md)) |
| Tariff, re-checked 2026-12-08 | The [official price page](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/), read on 2026-12-08: `deepseek-flash` resolves to DeepSeek-V4.1-Flash-1017. CNY per million tokens, off-peak / peak: cache hit 0.02 / 0.04, cache miss 1 / 2, output 4 / 8. Peak is 09:00–12:00 and 14:00–18:00 Beijing on weekdays that are not public holidays. Unchanged since 2026-11-24, and equal to the harness's pinned rates. |
| Dispatch window | **Tuesday 2026-12-08, 19:00 inclusive to 24:00 exclusive Beijing** (11:00–16:00 UTC, `dispatch_on` 2026-12-08). Off-peak throughout. M14's whole 576-tick run took 20 minutes. |
| Day-1 calls and attempts | Pinned EV-05 rehearsal slots for day 1: 47 attempts, 551,104 counted input tokens, 376,000 output tokens held. M14 live day 1 (2026-11-26): 105 logical calls, 107 attempts, 4 invalid outputs. HEAD offline rehearsal (Ella waits every tick, the heaviest shape): 144 decision calls, input 11,590–57,208 tokens per call, 4,951,755 in all. |
| Central estimate | About CNY 0.2 off-peak. M14 live day 1 settled CNY 0.40553512 at peak rates, which are twice the off-peak rates. Live answers differ run to run. |
| Reserve and the CNY 5.00 cap | See below. The guard holds day-1 liability at or under **CNY 4.110208**. |
| Phase ledger | `runs/acc01-showcase-ledger.json`, SHA-256 `f65c92d011968ddc37384c422c0eecd77bf9682d69e2470a254ce1622848797c`. It is the sealed M14 evidence (`F:/p35-w1/ev06r3/runs/m14-ev06-ella/sanitized-evidence.json`) with the 576-tick run re-keyed `m14-ev06-ella-576` (as the tick-442 capture was before it) and one tariff row for 2026-12-08. Settled CNY 6.40381186, held CNY 0.133982, headroom CNY 13.46220614 under the harness's CNY 20 cap. |
| Release | `runs/acc01-showcase-release.json`, SHA-256 `ff16ad7dd090e3f80ae55409b4ad3913cfa5a75b24aea6f1c966029c944e939d`, `max_cny` 12.707836. The harness's authority loader accepts it with this preflight and ledger. |

**How the CNY 5.00 cap holds.** The harness was built for the four-day M14 run and cannot
take a smaller release without a code change: it refuses a release whose `max_cny` is
below the four-day rehearsal reserve, CNY 12.707836. The release therefore names CNY
12.707836. The day-one bound comes from the runtime guard, unchanged code:

- Before each attempt, the guard requires that settled cost, plus the peak-rate reserve of
  every unsettled attempt, plus this attempt's reserve, plus the reserve of every rehearsed
  slot not yet used from this game day onward, stays within CNY 12.707836.
- During day 1, days 2–4 keep their full reserve of CNY 8.597628. Day 1 can therefore
  commit at most CNY 4.110208, valued at peak uncached input and 8,000 output tokens
  per attempt. A refusal ends the run at the next safe stop (`budget_stop`).
- `--through 144` pauses the run at tick 144, and the window closes at 24:00 Beijing, so
  a later resume needs a new release.

So the paid step can cost at most CNY 4.110208, within the CNY 5.00 cap. The risk is a
`budget_stop` before tick 144 if Ella acts much more often than in M14. The ledger lets
the owner see it.

### Owner command (do not run before the coordinator relays the go-ahead)

Run this in a fresh PowerShell inside the window. The key goes into this process's
environment only. The block reads it from the owner's `.env` the same way as the M14
command, and removes it afterwards. If `DEEPSEEK_API_KEY` is already set in the session,
the block uses that value.

```powershell
Set-Location -LiteralPath 'F:\p35-w1\acc01' -ErrorAction Stop
$accStart = [DateTimeOffset]::Parse('2026-12-08T19:00:00+08:00')
$accEnd = [DateTimeOffset]::Parse('2026-12-09T00:00:00+08:00')
$accNow = [DateTimeOffset]::UtcNow
if ($accNow -lt $accStart -or $accNow -ge $accEnd) {
    throw 'Outside the signed ACC-01 window on 2026-12-08, 19:00-24:00 Beijing.'
}
$accReleaseHash = (Get-FileHash -LiteralPath 'runs/acc01-showcase-release.json' -ErrorAction Stop).Hash
if ($accReleaseHash -ine 'ff16ad7dd090e3f80ae55409b4ad3913cfa5a75b24aea6f1c966029c944e939d') {
    throw 'ACC-01 release differs from the verified authorization.'
}
$accLedgerHash = (Get-FileHash -LiteralPath 'runs/acc01-showcase-ledger.json' -ErrorAction Stop).Hash
if ($accLedgerHash -ine 'f65c92d011968ddc37384c422c0eecd77bf9682d69e2470a254ce1622848797c') {
    throw 'ACC-01 ledger differs from the verified authorization.'
}
try {
    if (-not $env:DEEPSEEK_API_KEY) {
        $accPattern = '^\s*(?:export\s+)?DEEPSEEK_API_KEY\s*=\s*(?:"(?<key>[^"]+)"|''(?<key>[^'']+)''|(?<key>[^#\s]+))(?:\s*#.*)?\s*$'
        $accKeyLine = Select-String -LiteralPath 'E:\桌面\Living_World\.env' `
            -Pattern $accPattern -ErrorAction Stop | Select-Object -Last 1
        if ($null -eq $accKeyLine) { throw 'DEEPSEEK_API_KEY is missing or invalid.' }
        $env:DEEPSEEK_API_KEY = $accKeyLine.Matches[0].Groups['key'].Value
    }
    uv run --offline --locked --no-env-file --no-sync --no-dev --directory backend `
        python -m living_island.sim.v2.harness.live_resident run --live --through 144 `
        --implementation be0076e3cf1567cddacf158956b88b78c8749874 `
        --release ../runs/acc01-showcase-release.json `
        --ledger ../runs/acc01-showcase-ledger.json --out ../runs/m14-ev06-ella
    if ($LASTEXITCODE -ne 0) { throw "ACC-01 exited with code $LASTEXITCODE." }
}
finally {
    Remove-Item -LiteralPath 'Env:\DEEPSEEK_API_KEY' -ErrorAction SilentlyContinue
    Remove-Variable -Name accKeyLine -ErrorAction SilentlyContinue
}
```

A normal finish prints `{"status":"paused","tick":144}` and exits 0. If the provider
refuses or rate-limits, or the process is interrupted, it can be resumed in the same
window. Replace the `uv run` line's arguments with
`run --live --resume --through 144 --out ../runs/m14-ev06-ella` (resume takes its release,
ledger and implementation from the capture). Never start a second fresh paid run without
the owner.

After the run, the executor works offline only: `replay`, two `export`s into fresh
directories, the replay SHA-256 comparison and the settled cost from the published ledger.
A different window or date needs a new tariff row, release and hashes. The executor
regenerates them in a few minutes.

## Watch default and superseded code (items 4 and 5)

Done before the paid run, while the owner's window was pending (coordinator relay,
2026-12-08). Commit `9be3db2`.

**Default.** `App.tsx` starts in Watch. Watch and Debug read the one `ReplayStore`, so the
switch keeps the loaded replay and tick. Shown in the browser
(`capture-showcase.py`, section `default`, on the rehearsal replay): the page opens with
`data-mode="Watch"` and `lang="zh-CN"`, and tick 96 stays tick 96 through
Watch → Debug → Watch with three residents in Debug's roster. A node test of the default
was tried and dropped: `App` cannot be rendered on the server, because its store hook has
no server snapshot, and changing the source for a test is outside this item.

The browser scripts that assumed Debug at load now switch to it first with a small
`open_debug(page)` helper, which works on a build of either default (`capture-watch.py`
privacy and the Debug before/after check, `capture-debug.py`, `capture-clay.py`).
`capture-watch.py` no longer clicks "Watch" on open. In `capture-debug.py`, Watch's Debug
button is now clicked by its zh name, 调试: Watch opens in zh (FE-04), so the English name
could not match.

**Removed, and how each was shown unreachable.**

| Removed | Why nothing reaches it |
| --- | --- |
| `p3/CharacterInspection.tsx`, `p3/CognitionSources.tsx`, `p3/DecisionInspection.tsx`, `p3/useShard.ts`, `p3/schemas.ts`, `p3/cognitionView.ts`, `p3/joins.ts` | An import walk from `main.tsx` (static, dynamic and CSS imports) reaches none of them. Their last importer, `App.tsx`, dropped them in `dad500f`, when the inspection router started accepting only `ia/0.1` archives. `cognitionView.ts` and the loader were reached only by `tests/p3-inspection.test.mjs`. |
| The P3 v1 loader in `p3/inspection.ts` (`createInspectionLoader`, `SHARD_LIMIT`, `VerifiedInspection`, `ReplayFileSource`) | Only the tests above used it. The file keeps `LocalInspectionFile`, which the replay load and the v2 import use. |
| `createInspectionImport` and `InspectionState` in `p3/loadState.ts` | Used only by one test in `p3-inspection-loading.test.mjs`. App uses the v2 `inspectionRouter`. |
| The idle, loading and ready branches of `InspectionNotice` | App renders the notice only when the v2 import state is `error`. It now takes the message. |
| `sameJson` in `p3/encoding.ts`; `padNumber` no longer exported | `sameJson` was used only by `joins.ts`. `padNumber` is used only inside `encoding.ts`. |
| 12 `p3-*` CSS rules in `styles/inspection.css` and the 650 px block in `styles/responsive.css` | Their classes appear in no `.ts`/`.tsx` file after the removal. A scan of every class selector in `src/**/*.css` against the source found these only. The other unmatched names are built at run time (`status-${kind}`, `bar-${name}`). |
| `tests/p3-inspection.test.mjs` (8 tests) and one test in `p3-inspection-loading.test.mjs` | They tested only the removed code. Unit tests: 178 on `be0076e`, 169 now, all passing. |

Kept on purpose:

- Debug's flat Canvas view, its sprites and welcome faces: D6 is the owner's call at Gate 3.
- The generated P3 types in `src/p3/generated/`: `scripts/gen_p3_inspection_types.py`
  writes them in contract CI and is outside this task's files. They are now imported by
  nothing. See the open questions.
- `public/clay/*`: all four files are loaded by Watch. The old pixel-art Watch had no
  assets of its own left; FE-04 had already removed its paths and the display-constant
  fallback.

## Measurement scripts, tried on the rehearsal replay

`frontend/tests/capture-showcase.py` runs CV-T09 and CV-T15 on a recorded replay
(`--replay`) and its inspection export (`--inspection`) against the production build. It
reuses `capture-watch.py`'s viewer, page checks and capture helpers. Sections:

- `default`
- `budget`, CV-T09: headed with `--headed`, three 6 s samples, display refresh measured.
  Samples throttled by a covered window are refused.
- `play`: 16 ticks/s from tick 0 to the last, then seeking through every tick.
- `captures`: both sizes, zh and en, a day tick with the most recent speech and a night
  tick with the most sleepers.
- `checks`: capture-watch's overlap, clipping, contrast and scroll checks, at every tick
  at Island and at Mid with follow.
- `privacy`: Watch pages before and after the archive is loaded in Debug, plus a scan
  for inspection identifiers.
- `debug`: one decision record opened.
- `determinism`.

Dry run on the rehearsal replay `7860b6e3…` (Ella waits every tick, so it shows no
speech). These numbers only show the scripts work. The verdict comes from the showcase
replay.

| Section | Result |
| --- | --- |
| default | Opens in Watch, zh; tick 96 kept through Watch → Debug → Watch |
| budget, Intel Iris Xe, headed | 360,814 triangles, 79 draw calls; 149.3, 143.2 and 139.7 fps at a 163.9 Hz refresh; ticks 0–96 shown in order |
| budget, NVIDIA RTX 3070, headed | 360,814 triangles, 79 draw calls; 162.5, 165.1 and 165.0 fps |
| play | 145 ticks in order in 8.9 s; 166 seeks |
| captures | Day tick 36, night tick 90 (two sleepers); 8 sheets |
| checks | 656 pages, no finding |
| privacy | 811 inspection files; 38 Watch pages unchanged; no identifier in Watch |
| debug | 144 decision records; `ella:t000072` opened |
| determinism | Same state after a reload and a seek away and back |
| console | No errors |

The first headed Intel attempt ran with the window covered, so Chrome gave it about one
frame a second. The script now brings the page to front, turns off Chrome's backgrounding of
covered windows (vsync still paces the frames), and refuses a sample under 30 Hz.

The existing checks also pass on the new default: `capture-watch.py --production
--low-power` (privacy, layout, busy, placement, recognition, interaction, determinism) and
`capture-debug.py --label after`. `capture-clay.py` was not run. It writes into FE-01's
committed evidence, and its references need the Intel adapter, which the script cannot
select. Its change is the same `open_debug` helper.

## Showcase run (2026-12-08)

**Who started it.** The owner approved the release on 2026-12-08 ("批准今晚跑") and then
authorized the coordinator to run the paid command ("你来做吧，授权给你"). The
coordinator ran the Owner command block above unchanged (saved with a UTF-8 BOM, run
with `powershell -File`) from 20:28 Beijing, inside the window. The executor never ran a
live command, never handled the key and made no provider call.

**Run.** The run ended normally with `{"status":"paused","tick":144}`, exit 0.

- Dispatches ran from 12:28:51 to 12:32:02 UTC (20:28–20:32 Beijing), all on 2026-12-08,
  off-peak.
- 89 logical calls and 93 attempts, all `decision`. Four attempts returned invalid output
  (`ella:t000001`, `t000011`, `t000016`, `t000030`, attempt 0 each), and each retry
  returned a valid answer, so there was no rule fallback.
- No recall, morning or consolidation call came due on day 1.
- Sent input bounds were 11,590–71,145 tokens. Usage: 1,446,909 input tokens (1,340,032
  cache hits, 106,877 misses) and 13,650 output tokens.

**Settled cost: CNY 0.18827764.** All 93 attempts settled, nothing is held, and no
attempt is unbounded. That is under the day-1 guard bound of CNY 4.110208 and the CNY 5.00
cap. In the phase ledger: settled CNY 6.59208950, held CNY 0.133982 (the original M14
hold), headroom CNY 13.27392850 under the harness's CNY 20 cap. The figures come from the
capture's own ledger bundle, projected offline, which is byte-identical to the export's
`sanitized-evidence.json` (`1372e4a2…`). A paused run does not write `ledger.md` into the
capture, so the executor rendered it to `runs/acc01-showcase-ledger.md`.

**Offline replay.** Reached tick 144 with zero provider calls and zero uncommitted
attempts. World SHA-256 `062a6900a4d8276836c9d16695af3ab34d26d446a5f8b6a84d22ef5a0556d3b7`,
store SHA-256 `d460fef7a1687eea06335fc1189183318d6b95b22606dc1d39aef6c5d923820b`.

**Determinism.** Two exports into fresh directories (`runs/acc01-showcase-a` and `-b`) give
byte-identical outputs:

| Artifact | SHA-256 (both exports) |
| --- | --- |
| `-source/replay.json`, the showcase replay (display/0.2, 145 frames, 565,259 bytes) | `eb322c7b3afb5d556497f373d845efbde84572b709695784931d536cd59a8f62` |
| `index.json` of the inspection archive (89 decisions, 721 files) | `dde4b5f38bc582429f80358e91511d2d29ea42033bfaf174e6ad53bd9a5f800b` |
| `-source/finished.json` | `1923f9a5d04396e16d0021143204320e257fff2eec2992ac8c577ef6a5697cc3` |
| `-source/capture.json` (raw audit through seq 2469, paused, 0 uncommitted attempts) | `0c4234df72546363c87d2b6b1626d167f665bcd8575516618ae9cc98366bf8b8` |

| Capture file under `runs/m14-ev06-ella/` | SHA-256 |
| --- | --- |
| `resident.sqlite` (raw audit) | `81d37add0d4bb25f25d27213bdbd6346831a7d0244a7c113650601b9bd50cdc2` |
| `checkpoints/144.json` | `e2c6e7b314f7f68b37e016ba9cf7271aec2812e3e0c273342b471c44d7f57688` |
| `preflight.json`, `release.json`, `ledger-base.json` | equal to the signed inputs: `8c8c3971…`, `ff16ad7d…`, `f65c92d0…` |

**What the day shows.** All three residents are alive at tick 144. Ella:

- explored from the spring, gathered fruit nine times, ate twice and drank three times;
- slept twice: ticks 62–84 (16:20–20:00) and from tick 131 (03:50) to the end;
- had eight failed actions: six `INVALID_TARGET`, one `OUT_OF_REACH`, one `PATH_BLOCKED`;
- left 84 self-reports (intention and reason) in the replay.

Mia and Ryan followed their rules and slept at night. **Nobody spoke on day 1**: the
replay has no `utterance_spoken` event, so Watch's dialogue stack and full record are
empty throughout.

## CV-T09 and CV-T15 on the showcase replay

Production build (`9be3db2` sources), `capture-showcase.py`, replay
`runs/acc01-showcase-a-source/replay.json`, SHA-256 `eb322c7b…8f62`. Reports:
[`cv-t09-iris-xe.json`](evidence/ACC-01/cv-t09-iris-xe.json),
[`cv-t09-nvidia.json`](evidence/ACC-01/cv-t09-nvidia.json),
[`cv-t15.json`](evidence/ACC-01/cv-t15.json).

**CV-T09: PASS on the Intel Iris Xe.** Chrome with `--force_low_power_gpu`, headed window,
1600 x 1000, DPR 1, Island, 16 ticks/s, three 6 s samples from tick 0. Each sample showed
ticks 0–96 in order.

| Adapter | Max triangles | Max draw calls | Frame rate per sample | Display refresh |
| --- | ---: | ---: | --- | --- |
| Intel Iris Xe (ANGLE D3D11) | 359,976 | 77 | 122.5, 129.0, 135.7 fps | 163.9 Hz (one sample 158.7) |
| NVIDIA RTX 3070 Laptop, reference (`--force_high_performance_gpu`) | 359,976 | 77 | 164.7, 165.0, 165.0 fps | 163.9 Hz |

The budget is at most 400,000 triangles and at least 60 fps. A first reference attempt
without a GPU flag ran on the Intel adapter too (129.5, 123.9, 136.9 fps): this evening
Chrome's default choice was Intel, though it was NVIDIA in the afternoon. The script now
has `--high-performance` to pin the discrete adapter.

**CV-T15: PASS.** Intel Iris Xe, headless, production build. No page or console error in
any section.

| Item | Result |
| --- | --- |
| Watch default | Opens in Watch, zh. Tick 96 kept through Watch → Debug → Watch, 3 residents in Debug |
| Playback | Ticks 0 to 144 at 16 ticks/s: all 145 shown in order, 8.9 s |
| Seeking | 166 seeks, backwards by 7 from 144, then every tick forwards; each tick drawn |
| Captures | 1600 x 1000 and 1280 x 800, zh and en, day (tick 36, 12:00) and night (tick 84, 20:00, all three asleep). Each sheet has Island with the dialogue stack, Mid following Ella, Ella's, Mia's and Ryan's cards, and the full record ([1600 en night](evidence/ACC-01/cv-t15-1600-en-night.webp), [1280 zh day](evidence/ACC-01/cv-t15-1280-zh-day.webp) and six more) |
| Overlap, clipping, contrast and scroll checks | 656 pages: every tick at Island and at Mid with follow in zh at both sizes, every 8th tick in en. No finding |
| Privacy (CV-T06) | Loading all 721 inspection files in Debug left all 36 sampled Watch pages unchanged (ticks, cards, record; zh and en). No turn, call, decision or period id and no prompt text in Watch |
| Debug | Inspection archive loaded; decision `ella:t000044` of 89 opened ([capture](evidence/ACC-01/acc01-debug-decision.webp)) |
| Determinism | The same scene and overlay state at tick 36 after a reload, and after seeking to 144 and back |
| Edge | The capture has no uncommitted attempts, so there is no tail. The last tick (144) passes the checks and shows recorded values only. The night capture shows sleeping residents |

The showcase has no speech, so the dialogue stack and the full record show their
empty states ("no records yet"). The stack and record with content stay covered by
FE-04's fixtures (`dialogue.json`, `busy`).

## Owner Gate 3 sheet

**Evidence.**

| Item | Result | Evidence |
| --- | --- | --- |
| CV-T09 | PASS on the Intel Iris Xe: 359,976 triangles (budget 400,000), 77 draw calls, 122.5 fps lowest (budget 60) in a headed window at 164 Hz. NVIDIA reference 164.7 fps | [CV-T09](#cv-t09-and-cv-t15-on-the-showcase-replay) |
| CV-T15 | PASS: the showcase replay plays 0–144 in order and seeks cleanly. Captures at both sizes, zh and en, day and night. Checks, privacy, Debug and determinism are clean | [CV-T15](#cv-t09-and-cv-t15-on-the-showcase-replay) |
| Cost | Settled CNY 0.18827764: 89 calls, 93 attempts, nothing held. Guard bound CNY 4.110208; task cap CNY 5.00 | [Showcase run](#showcase-run-2026-12-08) |
| Determinism | Two offline exports give the same replay `eb322c7b…8f62` and index `dde4b5f3…800b`. Offline replay used zero provider calls | [Showcase run](#showcase-run-2026-12-08) |
| Watch default and removals | Watch is the default; the unreachable P3 inspection views were removed, with proof | [Items 4 and 5](#watch-default-and-superseded-code-items-4-and-5) |

**Decisions for the owner.**

1. **D6: keep or retire the flat Canvas Debug view.** Now: Debug draws its map with the
   Canvas renderer. FE-05 built the resident panel, event drawer and inspection view
   around it. Watch needs WebGL 2; Debug does not.
   **Recommendation: keep it** as Debug's map. Retiring it means moving Debug onto the
   clay stage, which is new work with nothing to gain for inspection. Debug would also
   lose its view on machines without WebGL 2.
2. **Debug interface language (OQ-FE-04-1 item 1, FE-05).** Now: Debug is English only.
   The 中文/EN switch is in Watch, and the shared playback bar is English in Debug.
   **Recommendation: keep English only.** Debug shows recorded identifiers, prompts and
   records that are English anyway. Translating its labels would be a separate task
   across FE-05's inspection views. If the owner wants Debug in Chinese, that task can
   follow the Watch switch.
3. **The tick box in Watch's playback bar (OQ-FE-04-1 item 7).** Now: kept. It is the
   exact way to enter a tick. The capture scripts and these checks seek with it.
   **Recommendation: keep it.** It costs one small field, it is hidden below 1180 px, and
   without it the only exact seek is stepping.
4. **Commit the showcase replay as the bundled example?** Now: the "Example" button loads
   `tests/fixtures/display-v2/replay.json` (`p1_07_mechanics`, 7 frames, 21 KB), compiled
   into the bundle. The showcase replay is 565,259 bytes, 30,954 bytes gzipped, 145
   frames: one real day with the LLM resident and two rule residents, day and night,
   84 of Ella's self-reports, and no speech.
   **Recommendation: yes,** as `frontend/public/examples/showcase-day1.json`, fetched
   when the button is pressed rather than compiled in, so the bundle does not grow. Keep
   the small fixture for the tests. The lack of speech is the trade-off: the example
   would not show dialogue.

**Signature.** _Owner: accept or reject Gate 3 for the clay viewer plan, and answer
decisions 1–4._

## Handoff

### What changed

- **Items 1–3.** A one-day showcase run of the M14 case on HEAD was recorded with the
  live harness:
  - rehearsed offline first;
  - released by the owner against the release sheet above;
  - started by the coordinator on the owner's authorization;
  - replayed and exported twice offline.

  CV-T09 and CV-T15 were measured on it with the new `frontend/tests/capture-showcase.py`.
  The capture and exports are under `runs/` and are not committed. Their hashes are in
  this card.
- **Item 4.** `App.tsx` opens in Watch. Three browser scripts switch to Debug where they
  need it.
- **Item 5.** The P3 v1 inspection views, loader, joins, test-only helpers, their styles
  and their tests are removed. See the table of removals for each proof.
- **Item 6.** The Gate 3 sheet above.
- Evidence is in `docs/tasks/post-p3.5/evidence/ACC-01/`: two CV-T09 reports, the CV-T15
  report, 18 captures, 2.1 MB in all.

### Commands and results

- Harness, all from `backend/` with `uv run --offline --locked --no-env-file --no-sync --no-dev`:
  - `live_resident preflight --implementation be0076e` → `8c8c3971…`;
  - offline `run --through 144` rehearsal → paused at 144;
  - `replay` → 0 provider calls;
  - two `export`s → identical.
  - After the paid run: `replay --out ../runs/m14-ev06-ella` → tick 144, 0 provider
    calls, 0 uncommitted attempts. Two `export`s → identical hashes (see the run section).
- Settled cost: the capture's ledger bundle was projected with `v2_spend.project`
  (scratch script, offline) → CNY 0.18827764.
- `pnpm --dir frontend lint` → exit 0, 0 errors, 5 warnings, all in generated files the
  task did not touch. `typecheck` → exit 0. `build` → exit 0. `test:schema` → 17 + 3
  checks passed. `test` → 169 of 169 (178 on `be0076e`, minus the 9 tests of removed
  code).
- Contract: `gen_types.py`, `gen_p3_inspection_types.py`, `gen_v2_inspection_types.py`
  → no change in the generated files.
- Backend CI was not run, because no backend file changed
  (`git diff be0076e -- backend content` is empty).
- Browser checks:
  - `capture-watch.py --production --low-power` with sections privacy, layout, busy,
    placement, recognition, interaction and determinism → exit 0, no failure.
  - `capture-debug.py --label after` → exit 0.
  - `capture-showcase.py`, all sections, on the rehearsal and then the showcase
    replay → no failure.

### Deviations

- The release names `max_cny` CNY 12.707836, not CNY 5.00. The harness refuses a smaller
  release without a code change. Its runtime guard bounded day 1 at CNY 4.110208, which
  the owner approved with the sheet. Settled: CNY 0.18827764.
- The coordinator, not the owner, started the paid command, on the owner's explicit
  authorization. The executor ran no live command.
- The phase ledger re-keys the sealed M14 576-tick run as `m14-ev06-ella-576`, so the
  harness's pinned run id `m14-ev06-ella` was free for the showcase.
- The default flip is tested in the browser, not by a node test: `App` cannot be
  rendered on the server.
- `capture-clay.py` was not run. It writes into FE-01's committed evidence, and its
  references need the Intel adapter, which the script cannot select.
- `capture-debug.py` now clicks Watch's Debug button by its zh name. Before this change
  the script could not pass after FE-04, because Watch opens in zh.

### Open questions (for Gate 2 to enter; no spec file was edited)

1. The live harness requires `max_cny` of at least the four-day rehearsal reserve and
   charges every run to the P3.5 phase ledger (CNY 20 cap constant). A post-P3.5 run of
   any length has to be released this way. Should a later task give the harness a
   per-run horizon and a post-P3.5 ledger?
2. `frontend/src/p3/generated/`, `scripts/gen_p3_inspection_types.py` and the `gen:p3-types`
   package script now serve nothing in the app. Retiring them touches `scripts/` and
   contract CI, so it is outside this task.
3. Without a GPU flag, Chrome on this machine picks either adapter. Evidence scripts
   should always name one (`--low-power` or `--high-performance`).
4. The one-day showcase has no speech. A real run never exercised dialogue end to end in
   Watch.

### Required fields

1. `base_commit` / `result_commit`: `be0076e` (card `2fc0390`) / `e808dac` (evidence).
   This handoff is the commit after it on `task/ACC-01-showcase-acceptance`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no. The coordinator starting the paid command was authorized by the
   owner on 2026-12-08.
4. `human_interventions`: 2. The owner approved the release sheet ("批准今晚跑"). The
   owner authorized the coordinator to run the paid command ("你来做吧，授权给你").
5. `rework_rounds`: 0
6. `verification`: frontend lint (0 errors), typecheck, build, test:schema (20 checks)
   and test (169/169) all exit 0. Contract regeneration: no diff. Harness offline
   replay and two exports: identical, 0 provider calls. Browser: capture-watch (7
   sections), capture-debug `after` and capture-showcase (all sections) on the showcase
   replay: no failure. CV-T09 PASS (Iris Xe, headed). CV-T15 PASS. `NOT_RUN`: backend CI
   (no backend change), `capture-clay.py` (see Deviations).
7. `open_questions`: the four above.

## Gate 2 review (Claude Code, 2026-12-08)

Result: PASS. Reviewed `8772c39` against the card, frontend-design-v0.2 §3.3, §12 (CV-T09,
CV-T15) and §14 (D6), and the release sheet.

- Spend: the guard bound in the harness was read (`admit`: settled plus held plus this
  attempt plus every rehearsed slot left from this game day on must stay within
  `min(RESERVED, max_cny)`), so day 1 could not exceed CNY 4.110208. Settled CNY
  0.18827764, nothing held. The coordinator started the paid command on the owner's
  authorization ("你来做吧，授权给你"), verbatim from the card.
- CV-T09: the Iris Xe report (`cv-t09-iris-xe.json`) names the adapter, a headed window,
  the replay SHA-256 `eb322c7b…8f62`, 1600 x 1000 at DPR 1, Island, 16 ticks per second;
  three 6 s runs each show ticks 0–96 in order, at most 359,976 triangles and 77 draw
  calls, lowest 122.5 fps. PASS.
- CV-T15: captures at both sizes, zh and en, day and night look right (three sleepers at
  night, Ella's activity and carried items at Mid). PASS. The run has no speech (entered
  as OQ-ACC-01-1 item 4).
- Removals: the remaining `p3/` modules (`encoding.ts`, `inspection.ts` types,
  `InspectionImport.tsx`, `loadState.ts`) are still imported by `App.tsx` and
  `features/v2-inspection/`; what was removed has no importer. No backend, content or
  script change (`git diff be0076e 8772c39 -- backend content scripts` is empty).
- Independent checks on `8772c39`: frontend lint (0 errors, the five existing warnings in
  generated files), typecheck, build, schema smoke, tests 169 of 169, type regeneration
  clean.
- Open questions entered as OQ-ACC-01-1 in `docs/spec/open-questions.md`.

Status ACCEPTED for a pull request to `main`. Merge waits for the owner's Gate 3
signature and answers to decisions 1–4.

## Owner Gate 3 signature (2026-12-08)

The owner signed Gate 3 for the clay viewer plan on 2026-12-08, relayed by the
coordinator: "签字，4 项按建议" (signed; all four decisions as recommended).

1. **D6:** keep the flat Canvas Debug view as Debug's map.
2. **Debug interface language:** Debug stays English only.
3. **Tick box:** keep the tick box in Watch's playback bar.
4. **Bundled example:** the showcase replay becomes the bundled example, fetched on demand.

Decisions 1–3 keep the current code. Decision 4 is done on this branch:

- `frontend/public/examples/showcase-day1.json` is the showcase replay, byte-identical to
  the export (SHA-256 `eb322c7b3afb5d556497f373d845efbde84572b709695784931d536cd59a8f62`,
  565,259 bytes, LF only).
- `frontend/src/replay/loader.ts` no longer imports `tests/fixtures/display-v2/replay.json`.
  The example is fetched from `EXAMPLE_URL` (`<base>examples/showcase-day1.json`) only when
  the button is pressed, under the name "showcase-day1.json (recorded v2 example)". A
  non-OK response (the file missing or blocked) rejects with the HTTP status in the
  message rather than parsing the error body. The viewer shows the existing read error
  ("The browser could not read the selected replay file."), because `readReplayFile`
  replaces the thrown message. `p3/loadState.ts` accepts any file-like object with `name`
  and `arrayBuffer`. The fixture stays for the tests.
- `frontend/tests/bundled-example.test.mjs` (5 tests) checks the file and the bundle, and the
  fetch through the loader (below). Its first three tests do three things. It pins the
  file's SHA-256, checks that the file validates as display/0.2 with 145 frames and the
  residents ella, mia and ryan, and checks that only the loader names it, through
  `fetch(EXAMPLE_URL)`, with no import. It then checks that the build copies the file
  unchanged to `dist/examples/` and that no `dist/assets` JS or CSS file contains a
  marker string from the replay (Ella's first self-report reason). The dist test is
  skipped when there is no build. It runs in `pnpm run test` after `build`.
  Two more tests load `loader.ts` and `p3/loadState.ts` through Vite with a stubbed
  `fetch`. On a 404, `exampleFile.arrayBuffer()` rejects with `HTTP 404`, and opening the
  example requests `EXAMPLE_URL` once, loads nothing and reports one `file_read` error under
  the example's name. On a served file, the showcase replay loads with 145 frames. With
  the `response.ok` check removed, the 404 test fails (tried, then restored).
- `frontend/tests/capture-showcase.py` gains an `example` section, run on the production
  build with the Iris Xe. Before the click there were no requests for the file; the
  click made exactly one, and the last tick was 144. The showcase inspection archive
  loads in Debug against the example. The `default` section passed again: the app opens
  in Watch in zh-CN, and tick 96 holds across the switch. The report is
  [example.json](evidence/ACC-01/example.json).
- `frontend/tests/capture-clay.py` (FE-01's reference captures) now loads the p1_07
  fixture through the Replay file input. The example no longer shows the scene its
  references were taken from, and the file name in the bar now differs from the
  references. `frontend/tests/lib/watch-browser.mjs` (the manual DE-02 check) now opens
  Debug first and expects the new example name and "Tick 144". Neither script was
  rerun here.

Checks on the decision 4 tree:

- `pnpm --dir frontend lint`: 0 errors, the five existing warnings in generated files.
- `typecheck` and `build` pass.
- `test:schema` passes: 17 checks and 3 checks.
- `test` passes 174 of 174 (169 before, plus the 5 new tests).
- The three type generators followed by `git status` leave no generated diff.
