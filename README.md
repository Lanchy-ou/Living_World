# Living Island

Living Island runs a deterministic 2D island world. Residents propose actions through a
policy interface, and the world validates and resolves them. The offline viewer loads
exported replays for inspection. The v1 engine, its CLI and the P3 v1 runtime were removed
from `main` in CL-01; the `v1-archive` tag keeps them (see
[v1 and P3 v1 runs](#v1-and-p3-v1-runs)). M4 signed off P1 on 2026-11-09. The
M6 configuration passed P2's technical acceptance on all 20 held-out seeds, with all
three residents alive at tick 1,008 in every run. The owner viewed the replay
through tick 1,008 and signed off M7 on 2026-11-11. P2 is complete.

- [Product design](docs/product/living-island-v0.1-design.md)
- [Specifications](docs/spec/)
- [Architecture decisions](docs/adr/)
- [P1 integration and acceptance](docs/tasks/p1/P1-09.md)
- [P2 comparison experiments](docs/tasks/p2/P2-04-report.md)
- [P2 acceptance and M7 evidence](docs/tasks/p2/P2-05.md)
- [Development checks](AGENTS.md)

## Current phase and entry points

P3 is closed as a delivered resident-agent foundation under the owner's
2026-11-16 scope decision. P3-06 offline isolation/interaction proofs and P3-07
reporting, character inspection and decision-debug features are included.
Long-duration proof, new live multi-resident evaluation and full original M10
acceptance are deferred, not passed. See the [closeout and P3.5 handoff](docs/tasks/p3/P3-closeout.md)
for retained evidence, unmerged follow-ups and known limits.

- [P3 implementation plan](docs/plans/p3-implementation-plan-v0.1.md)
- P3 specifications for [resident experience](docs/spec/resident-experience-v0.1.md),
  [resident cognition](docs/spec/resident-cognition-v0.1.md),
  [LLM decisions and recovery](docs/spec/llm-decision-v0.1.md), and
  [evaluation and inspection](docs/spec/p3-evaluation-v0.1.md)
- [M9 acceptance and evidence](docs/tasks/p3/M9-evidence.md)

P3.5 is closed after the owner signed M12, M13 and M14 (2026-11-23 to
2026-11-26). The v2 engine matches the v1 archive on the approved seed set,
the starter world runs, and one live LLM resident completed four game days
with consolidation and replay. The M15 multi-resident acceptance runs are
deferred, not passed. The post-P3.5 cleanup
[CL-01](docs/tasks/post-p3.5/CL-01.md) removed v1 from `main`. See the
[P3.5 closeout](docs/tasks/p3.5/P3.5-closeout.md), the
[card index](docs/tasks/p3.5/P3.5-card-index.md) and the
[retrospective and next direction](docs/tasks/p3.5/P3.5-retrospective.md). On
2026-12-10 the owner chose that direction, in order: fix the resident findings
offline, run a small paid multi-resident pilot, then size M15.

- [P3.5 implementation plan](docs/plans/p3.5-implementation-plan-v0.1.md)
- [M12 equivalence report](docs/tasks/p3.5/M12-equivalence-report.md),
  [M13 Gate 3](docs/tasks/p3.5/M13-gate3.md) and
  [M14 Gate 3](docs/tasks/p3.5/M14-gate3.md)

After P3.5, a clay diorama viewer replaced the pixel-art viewer for v2 runs.
The owner signed its specification and the v2 display envelope on 2026-11-30,
and the viewer's Gate 3 on 2026-12-08. Watch now also draws `starter-v1`
entities and work poses from the `display/0.3` envelope. The clay asset library
covers the `starter-v1` pack and two new residents, Leo and Hana. Two landform
kits, two town kits and a generated large map demo are built as dev-only pages;
Watch's island takes its scatter from the first landform kit. On the resident
side, LR-02 ran one model resident in `starter-v1`, and LR-03 fixed the
resident findings offline. LR-04 ran five model residents for two game days per
arm, memory on and off, for CNY 4.83: too few period boundaries formed to show
a memory difference, one resident died of thirst in the memory-off arm, and
15.6% of decision outputs were invalid. The owner accepted those findings
(OQ-LR04-1) as the input to M15 sizing, which is the next step. QX-01 compared
render quality on two GPUs; the owner chose a standard and a high render tier
for a later task.

- [Post-P3.5 card index](docs/tasks/post-p3.5/README.md) (every card, its
  status and its merge)
- [Clay viewer plan](docs/plans/clay-viewer-plan-v0.1.md),
  [asset library plan](docs/plans/asset-library-plan-v0.1.md),
  [starter display plan](docs/plans/starter-display-plan-v0.1.md) and
  [asset expansion plan](docs/plans/asset-expansion-plan-v0.1.md)
- [Clay viewer specification](docs/spec/frontend-design-v0.2.md),
  [`display/0.2`](docs/spec/display-envelope-v0.2.md) and
  [`display/0.3`](docs/spec/display-envelope-v0.3.md) envelopes
- [LR-04 pilot and M15 sizing](docs/tasks/post-p3.5/LR-04.md) and the
  [QX-01 render quality report](docs/tasks/post-p3.5/QX-01-report.md)

## Prerequisites

Use Python 3.13 with [uv](https://docs.astral.sh/uv/), Node.js 24, and pnpm 10.34.9.
Run the commands from the repository root.

```sh
uv sync --directory backend --locked
pnpm --dir frontend install --frozen-lockfile
```

Scratch folders and the heavy-run lock go under the folder in `LIVING_WORLD_TMP`, or the
system temp folder when it is unset; point it at a short folder on a drive with room. Run
the backend tests through the wrapper, which deletes its pytest base when the run ends,
and list old `li-*` leftovers now and then (add `--delete` to remove them):

```sh
uv run --directory backend python ../scripts/pytest_run.py
uv run --directory backend python ../scripts/clean_tmp.py
```

Set `UV_CACHE_DIR` to a folder on the same drive as the checkout, so uv can hardlink
packages into `backend/.venv` instead of copying them.

## v1 and P3 v1 runs

The v1 engine, its `python -m living_island run/resume/reexecute` CLI, the P2 and P3
experiment scripts and the P3 v1 runtime live only at the `v1-archive` tag
(`4d02d31`). To run them, for example the P1 walkthrough, the rule-based demo, the P2
acceptance batch or the P3 offline inspection, make a separate checkout and follow the
README there:

```sh
git worktree add --detach <fresh-archive-path> v1-archive
```

For P3 comparisons and fallback, the frozen `rule-based-v0` baseline is
`a22360d0ef4c39f08c887d463c7576022873c605`, with the M6 content pin
`7c13d78ffd7d89006f6008c8a09f37ae97c253db`. The rule policy itself stays on `main` for
the v2 `compat-v1` world.

## Inspect the replay

```sh
pnpm --dir frontend dev --host 127.0.0.1 --port 5177 --strictPort
```

Open [the local viewer](http://127.0.0.1:5177/), choose **Open replay…** and pick a
`replay.json`, or drop the file on the page. The viewer shows the island
as pixel art drawn from the replay (design: `docs/spec/frontend-design-v0.1.md`).

- Drag to pan; scroll, pinch or use the `−` / `+` buttons to zoom; **View entire island**
  shows the whole map again.
- Press play, or enter 1008 in the tick field (shown in windows wider than 1180 px), or use
  the last-tick button. Speeds are 1 to 16 ticks per second.
- Click a resident (on the map or in the list at the top left) to open its panel with the
  recorded action, conditions and inventory. This does not move the camera or pause playback.
- **Events**, **Resources** and **Legend** open the detail drawer. Use the event filters to
  inspect failures and select an event to jump to its tick and see its raw JSON.

## P3 inspection viewer

The P3 schemas and types are generated separately:

```sh
uv run --directory backend python ../scripts/gen_p3_inspection_types.py
```

Committed local browser examples are listed in
`backend/tests/fixtures/p3/evaluation/ui-manifest.json` and `ui-edge-manifest.json`.
Each identifies its replay, complete inspection-file set, per-file hashes and
retained source archive. They are synthetic offline fixtures, not real-model trial
results. Existing P1/P2 replay imports require no inspection files.

Load the exported replay in the viewer, choose **Open inspection…**, then select
all JSON files in the corresponding inspection directory together: `index.json`,
the trace and registration, and every decision/sample shard. After verification,
select a resident and seek to a tick to inspect identity, goals, recent experience
and linked evidence. **Decision debug** shows the committed decision's delivered
context, provider projection, retrieval manifest, attempts, errors and usage.

The panels label the resident, selected tick and last observed cognition. A tick
without a new decision keeps the last committed decision visible; stopped or
older cognition is marked explicitly. Source links navigate to the recorded
decision or event. Missing usage and cost remain **Unknown**. Imported speech and
other text display literally. Legacy replays remain usable without inspection
files.
