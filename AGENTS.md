# AGENTS.md

Single instruction file for all coding agents (Claude Code, Codex, others). `CLAUDE.md`
only points here. The repository is the only shared context between agents.

## Project

Living Island is a self-running 2D island simulation with LLM-driven residents. A
deterministic world engine owns all state; residents (rule-based or LLM) only propose
intents; the frontend only displays state and sends commands.

- Product document: `docs/product/living-island-v0.1-design.md` (read the "[Claude note]"
  blocks too; notes marked "Confirmed" override the original text).
- Specs: `docs/spec/` (`world-rules-v0.1.md`, `interface-contract-v0.1.md`,
  `balance-notes-v0.1.md`, `agent-interface-v0.1.md`, `p1-replay-frontend-v0.1.md`,
  `rule-policy-v0.1.md`, `p2-experiments-v0.1.md`, `frontend-design-v0.1.md`,
  `frontend-design-v0.2.md`, `display-envelope-v0.2.md`, `display-envelope-v0.3.md`,
  `open-questions.md`).
- Implementation plans: `docs/plans/` (P1, P2, P3, P3.5, clay viewer, asset library,
  starter display and asset expansion plans: tasks, milestones and change requests).
- Decisions: `docs/adr/`. Task briefs and handoffs: `docs/tasks/<phase>/` (e.g. `docs/tasks/p1/`).

## Current phase and entry points

P3 is closed as a delivered foundation under the owner decision of 2026-11-16.
Long proof and full live evaluation are explicitly deferred, not passed.
Read [P3 closeout and P3.5 handoff](docs/tasks/p3/P3-closeout.md) before starting
new work; do not silently restart deferred trials or merge parked candidates.

- [P3 implementation plan](docs/plans/p3-implementation-plan-v0.1.md)
- P3 specifications for [resident experience](docs/spec/resident-experience-v0.1.md),
  [resident cognition](docs/spec/resident-cognition-v0.1.md),
  [LLM decisions and recovery](docs/spec/llm-decision-v0.1.md), and
  [evaluation and inspection](docs/spec/p3-evaluation-v0.1.md)
- [M9 acceptance and evidence](docs/tasks/p3/M9-evidence.md)

P3.5 design (M11) is complete. The owner accepted ADRs 0007–0014 on
2026-11-17, after approving the protocol change request CR-009
(`docs/spec/open-questions.md`). The
[world–agent protocol spec](docs/spec/world-agent-protocol-v0.1.md) was frozen
on 2026-11-17, and amended by the approved CR-010 and CR-011. The other seven
P3.5 specs were frozen on 2026-11-19 (task P3.5-SP-01). The P3 specs stay in
force for v1 runs; each P3.5 spec states which P3 parts it replaces for new work.

P3.5 is closed after the owner signed M12, M13 and M14. The M15 multi-resident
acceptance runs are deferred, not passed. The post-P3.5 cleanup
[CL-01](docs/tasks/post-p3.5/CL-01.md) removed the v1 engine, its launchers and
the P3 v1 runtime from `main`; v1 and P3 v1 runs live only at the `v1-archive`
tag (`4d02d31`). Read the
[P3.5 closeout](docs/tasks/p3.5/P3.5-closeout.md) before starting new work.
The [P3.5 retrospective](docs/tasks/p3.5/P3.5-retrospective.md) records lessons
and a recommended next direction. On 2026-12-10 the owner chose to follow it in
order: fix the resident findings offline (LR-03), run a small paid
multi-resident pilot (LR-04), then size M15 from the pilot's costs.

- [P3.5 plan](docs/plans/p3.5-implementation-plan-v0.1.md) (system index,
  milestones M11–M15, acceptance runs, deferred P3 work)
- [P3.5 design review brief](docs/tasks/p3.5/P3.5-00-review-brief.md)
- P3.5 specifications for [rule representation](docs/spec/rule-representation-v0.1.md),
  the [world engine](docs/spec/world-engine-v0.1.md),
  [starter content](docs/spec/starter-content-v0.1.md),
  the [memory model](docs/spec/memory-model-v0.1.md),
  [memory formation](docs/spec/memory-formation-v0.1.md),
  the [decision loop](docs/spec/decision-loop-v0.1.md) and
  [evaluation](docs/spec/evaluation-v0.1.md), with the
  [owner decision sheet](docs/tasks/p3.5/P3.5-SP-01-decisions.md)

Post-P3.5 work runs in the cards of `docs/tasks/post-p3.5/`. The
[post-P3.5 card index](docs/tasks/post-p3.5/README.md) lists each card with its
status and merge. The work of every card there is merged, except QX-01's study
code, which stays on its branch as the report's reference.

- **Clay viewer.** The clay diorama viewer replaces the pixel-art viewer for v2
  runs. On 2026-11-30 the owner signed the
  [v2 display envelope](docs/spec/display-envelope-v0.2.md) (DE-02) and the
  [clay viewer specification](docs/spec/frontend-design-v0.2.md) with
  [ADR 0015](docs/adr/0015-frontend-rendering-v2.md) (SPEC-01). The tasks of the
  [clay viewer plan](docs/plans/clay-viewer-plan-v0.1.md) are merged, and the
  owner signed its Gate 3 at ACC-01 on 2026-12-08. The
  [starter display plan](docs/plans/starter-display-plan-v0.1.md) added the
  [`display/0.3` envelope](docs/spec/display-envelope-v0.3.md) (DE-04a, signed
  2026-12-09) and Watch drawing `starter-v1` entities and work poses (FE-06).
  The art and UI studies live in `demos/visual-demos/`.
- **Assets.** The [asset library plan](docs/plans/asset-library-plan-v0.1.md)
  built the clay library of the `starter-v1` pack and two new residents, Leo and
  Hana. The [asset expansion plan](docs/plans/asset-expansion-plan-v0.1.md) built
  two landform kits and two town kits (ART-05 to ART-09) and a generated large
  map demo (MAP-01), all dev-only. Watch's island draws its scatter from a
  production file built from the first landform kit (FE-07); no other kit
  reaches Watch. See [`tools/blender/README.md`](tools/blender/README.md).
- **Residents.** LR-02 ran one model resident in `starter-v1` (paid pilot,
  CNY 0.89). LR-03 fixed the resident findings of M14 and LR-02 offline. LR-04
  ran five model residents for two game days per arm, memory on and memory off,
  for CNY 4.83 of a CNY 20 cap. The memory-off arm stopped at tick 222 when a
  resident died of thirst; too few period boundaries formed to show a memory
  difference, and 15.6% of decision outputs were invalid. The owner signed LR-04
  on 2026-12-11 and accepted its findings (OQ-LR04-1 in
  `docs/spec/open-questions.md`) as the input to M15 sizing.
- **Render tiers.** QX-01 compared render quality on an integrated GPU and an
  RTX 3070. On 2026-12-11 the owner chose two tiers (standard for integrated
  GPUs, high for the RTX 3070), no ambient occlusion in the first high tier, and
  kept the 400,000-triangle limit. A later task builds the tiers.

Next step: size M15 from OQ-LR04-1 (step 3 of the direction). The owner decides
whether to run it.

## Source of truth order

When documents disagree: `docs/spec/` > `docs/adr/` > `docs/product/` > code.
If code disagrees with the spec, the code is wrong (or the spec needs a task to change it).

## Core principles

1. **The world is the source of truth.** Agents only propose intents; the world validates
   and resolves them. No LLM output may change world state directly.
2. **Perception is not omniscience.** Agents only receive a `Perception` built by the
   world; they never see full world state.
3. **The narrative never invents facts.** Narrative code is read-only over the event log.
4. **Memory is not objective history.** The event log (engine-owned) is separate from
   subjective character memory.
5. **Reproducibility.** Seeded RNG everywhere; every LLM call is recorded (input, prompt
   version, model, raw output, parsed result, latency, tokens) so runs replay without
   new model calls.
6. **No game logic in the frontend.** It displays and sends commands only.

## Module boundaries

Python package `living_island` (`backend/src/living_island/`). Enforced by import-linter
(`backend/pyproject.toml`) in CI:

- `world` imports no other `living_island` subpackage, and no `anthropic`, `openai`,
  `httpx`, `requests`, `fastapi`. It builds `Perception` (the perception boundary) and holds
  `world/protocol.py` (`Perception`, `ActionPlan`, `ActionIntent`, `ActionResult`).
- `agents` and `memory` may use `world` only through `living_island.world.protocol`
  and `living_island.world.v2.protocol`. The top-level `agents/__init__.py` and
  `memory/__init__.py` must not import from `world`; submodules, including subpackages
  such as `agents/llm/` and `agents/v2/`, may import only those two protocol modules.
- The whole `events` package (not just `events.narrative`) must not import `sim` or
  `persistence`.
- `agents` never modify world state; `sim` is the only coordinator that connects them.
- `contract` holds the pydantic models shared with the frontend.
- `frontend/src/api/generated/` is generated from `contract`; never hand-edit it.

## Commands

Run from the repo root on Windows, macOS or Linux. Use the tool versions in
[README.md](README.md#prerequisites) and install the locked dependencies.

```sh
# Locked setup shared by the relevant CI jobs
uv sync --directory backend --locked
pnpm --dir frontend install --frozen-lockfile

# Backend CI
uv run --directory backend ruff check .
uv run --directory backend ruff format --check .
uv run --directory backend mypy src
uv run --directory backend lint-imports --no-cache
uv run --directory backend pytest

# Frontend CI
pnpm --dir frontend lint
pnpm --dir frontend typecheck
pnpm --dir frontend build
pnpm --dir frontend run test:schema
pnpm --dir frontend run test

# Contract CI
uv run --directory backend python ../scripts/gen_types.py
uv run --directory backend python ../scripts/gen_p3_inspection_types.py
uv run --directory backend python ../scripts/gen_v2_inspection_types.py
git diff --exit-code
```

For the backend checks, use a checkout with the pinned historical commits
available. The [CI workflow](.github/workflows/ci.yml) fetches full history for
that job. For local viewer development, run `pnpm --dir frontend dev`.

### Windows backend checks

Use `git config --local core.longpaths true` from the repository root when deep
test paths require it. Some backend tests run Git in child processes, for example
to read the pinned historical blobs. If those need the same setting, use Git's
command-scope configuration in a fresh PowerShell session so child Git processes
inherit it.
Set `LIVING_WORLD_TMP` to a short folder on a drive with room, for example
`F:\li-tmp`; without it, scratch goes to the system temp folder. Pytest bases and
the heavy-run lock `li-heavy.lock` live there. Heavy runs refuse to start when
that drive, or a resident harness run's output drive, has less than 20 GiB free.
Run pytest through `scripts/pytest_run.py`: it makes a fresh `li-<id>` base
there, passes it as `--basetemp`, and deletes it when pytest ends (`--keep` keeps
it). Do not pass `--basetemp` yourself. Now and then, run `scripts/clean_tmp.py`
to list `li-*` leftovers older than three days, and add `--delete` to remove
them. Put `UV_CACHE_DIR` on the same drive as the worktrees: uv hardlinks
packages only within one drive, and otherwise copies them into every
`backend\.venv`.

```powershell
# Optional command-scope configuration for the test repositories
$env:GIT_CONFIG_COUNT = '1'
$env:GIT_CONFIG_KEY_0 = 'core.longpaths'
$env:GIT_CONFIG_VALUE_0 = 'true'

$env:LIVING_WORLD_TMP = 'F:\li-tmp'
$env:UV_CACHE_DIR = 'F:\uv-cache'
uv run --directory backend python ../scripts/pytest_run.py
uv run --directory backend python ../scripts/clean_tmp.py
```

## Workflow rules

- One task = one branch `task/<id>-<slug>`. Stay within the task's scope.
- Do not edit `docs/spec/`, `docs/product/` or `docs/adr/` unless the task says so.
- If the spec is missing or ambiguous: do NOT invent rules or numbers. Add an entry to
  `docs/spec/open-questions.md`, make the smallest reversible assumption, and flag it in
  your handoff notes.
- Never hand-edit generated files. Never commit `runs/` contents or secrets (`.env`).
- Every world-rule change ships with tests; invariant tests (`backend/tests/v2/engine/`
  and `backend/tests/v2/m13/conservation/`) must stay green.
- Code, comments and docs are written in English.
- Validate once, at the boundary (owner decision, 2026-11-20). Check data where it
  enters: a file, a wire message, a model response, or another package's public
  function. Turn it into typed data there. Inside, trust those types and earlier
  checks. Add no re-validation, `isinstance` checks or fallbacks for states they
  already rule out, and no compatibility shims for code that has not shipped. A
  check for a real, reachable case ships with a test that reaches it. Gate 2
  reviewers flag checks that no input can trigger.
- Scripts must be cross-platform: Python scripts or `package.json` scripts only.
- When done, append a "Handoff" section to `docs/tasks/<phase>/<id>.md`: what changed, commands
  run and their results, deviations, open questions, **plus** the seven required
  fields (plan §6).
- Every task passes Gate 1 (executor checks) and Gate 2 (independent reviewer). The project
  owner signs Gate 3 at the milestones listed in the relevant implementation plan §4.
- There is no fixed limit on active workers (owner decision, 2026-11-11). Each task has
  its own branch and an isolated worktree. Tasks running at the same time must not edit
  the same files. A reviewer never reviews work it helped write.
- A spec contradiction goes through the change-request steps (plan §7). Downstream agents
  never edit frozen contracts.
- Task cards follow `docs/tasks/_template.md`.

## Definition of done

Pass the commands above locally with locked dependencies. The jobs in the
[CI workflow](.github/workflows/ci.yml) map to these checks.

- `backend` installs with `uv sync --directory backend --locked`, then runs Ruff
  lint and format checks, mypy, import-linter, and pytest. Locally, run pytest
  through `scripts/pytest_run.py` as shown above.
- `frontend` installs with `pnpm --dir frontend install --frozen-lockfile`, then
  runs lint, typecheck, build, `pnpm --dir frontend run test:schema`, and
  `pnpm --dir frontend run test`.
- `contract` installs both locked dependency sets, regenerates types, and
  verifies that `git diff --exit-code` is clean.
