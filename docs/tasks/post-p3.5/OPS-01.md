# Task OPS-01: Configurable temp root and cleanup for tests and heavy runs

Tests and heavy runs put their scratch folders under a hard-coded `C:\Temp` and never
delete them. On the owner's machine the C: drive is about 150 GB, and system and software
already use more than 50 GB. Between 2026-11-21 and 2026-11-30, 250 folders and logs
built up there, about 17 GB in all. Most were `li-*` pytest bases of 0.7–1 GB each.
`li-p35` alone was about 4 GB, with several copies of `backend\.venv`. Free space on C:
dropped below 10 GB several times. The owner cleaned it by hand on 2026-12-09, from
10.9 GB free to 24.4 GB free. By 2026-12-11 it had dropped again to 14.1 GB free: in
those three days 57 new entries (4.5 GB) built up in `C:\Temp`, from Gate 2 and executor
pytest runs.

Changing the system `TEMP` does not help, because the path is hard-coded:

- `AGENTS.md` ("Windows backend checks") tells every pytest run to make a new
  `--basetemp` under `C:\Temp\li-<id>`. Nothing deletes it afterwards.
- `backend/src/living_island/sim/v2/scenarios/balance/campaign.py` (`heavy_lock`) uses
  `Path("C:/Temp")` on Windows.
- `live_resident.py`, `multi_resident.py` and `five_residents.py` in
  `backend/src/living_island/sim/v2/harness/` default `--lock` to
  `C:/Temp/li-heavy.lock`.
- `docs/tasks/p3.5/M12-orchestration.md` puts pytest bases and scratch worktrees under
  `C:\Temp`; `docs/tasks/p3.5/M13-plan.md` puts the host lock there.

Separately, the uv cache is at `C:\Users\ASUS\AppData\Local\uv\cache` while the
worktrees are on F:. uv can only hardlink packages within one drive, so it falls back to
copying, and every worktree's `backend\.venv` is a full copy.

## Brief

```text
Task ID / title: OPS-01 — Configurable temp root and cleanup for tests and heavy runs
Spec baseline (commit SHA): 66f9a19 (main after DOC-01, #107).
Executor: Claude Code session. Gate 2: Claude Code (coordinator). Gate 3: the owner.
Goal:
  1. One temp root. Add one small helper that returns the root for scratch folders and
     the heavy lock: the absolute directory in the environment variable
     `LIVING_WORLD_TMP` if it is set, else `tempfile.gettempdir()`, on every platform.
     Read the variable once, where it enters (validate at the boundary): reject a
     relative path with a clear error, and create the directory if it is missing. Put
     the helper where `sim` and the scripts can both use it without breaking an
     import-linter contract (for example a top-level `living_island` module); `world`
     must not import it.
  2. Heavy lock. `heavy_lock` in `campaign.py` and the `--lock` defaults of the three
     harness entry points use `<root>/li-heavy.lock` from the helper. The `--lock` flag
     stays. Before taking the lock, refuse to start if the drive that holds the root, or
     the drive of the run's output directory, has less than 20 GiB free (the owner's
     number from the 2026-12-09 note). Exit with a clear message that names the drive
     and the free space. One shared check, not four copies.
  3. Whoever creates a pytest base deletes it. A new cross-platform script
     `scripts/pytest_run.py`, run as
     `uv run --directory backend python ../scripts/pytest_run.py [pytest args]`. It
     makes a fresh `<root>/li-<12 hex>` folder, runs pytest with `--basetemp` set to
     it and the given arguments, deletes the folder when pytest ends (pass or fail,
     and on Ctrl+C), and exits with pytest's exit code. `--keep` keeps the folder and
     prints its path. It refuses an explicit `--basetemp` in the arguments.
  4. Safety-net cleanup. A new script `scripts/clean_tmp.py`. It lists the `li-*`
     entries under the root, or under a `--dir` given on the command line (so the old
     `C:\Temp` can be cleaned too), older than `--days` (default 3), with their sizes.
     It deletes them only with `--delete`. It never touches `li-heavy.lock`. It skips
     any folder that is a registered worktree of this repository (it prints these and
     says to use `git worktree remove`). It reports entries it could not delete
     without failing on them, and prints the space freed.
  5. Docs.
     - `AGENTS.md` "Windows backend checks" and `README.md` (where it gives setup or
       test commands): set `LIVING_WORLD_TMP` to a short folder on a drive with room;
       run pytest through `scripts/pytest_run.py`; run `scripts/clean_tmp.py` now and
       then; put `UV_CACHE_DIR` on the same drive as the worktrees so uv can hardlink
       (one line on why). Keep the long-paths advice. Update the CI command list in
       `AGENTS.md` only if CI itself changes (it should not).
     - `docs/tasks/p3.5/M12-orchestration.md` (§4.1 Windows rules, the clean-up step
       and the reviewer prompt) and `docs/tasks/p3.5/M13-plan.md` (host lock): add a
       short dated note (2026-12-11, OPS-01) that pytest bases, scratch worktrees and
       the heavy lock now live under the temp root, and that scratch worktrees are
       removed with `git worktree remove`. Do not rewrite the rules or any run record.
Non-goals: no change to `docs/spec/`, `docs/adr/`, `docs/product/`, the frontend,
  generated files or CI. No change to run records (`M12-equivalence-report.md`,
  `M13-balance.md`, `M14-fake-workload.md`, `M14-gate3.md` and other handoffs): their
  commands pass `--lock` explicitly and stay as history. No change to how any test or
  run computes its results. Do not delete anything in `C:\Temp` or elsewhere on the
  machine, and do not set any user or system environment variable; the coordinator
  does that with the owner afterwards.
Lane / depends on: tooling; none.
Allowed files:
  backend/src/living_island/<new helper module>.py
  backend/src/living_island/sim/v2/scenarios/balance/campaign.py
  backend/src/living_island/sim/v2/harness/live_resident.py
  backend/src/living_island/sim/v2/harness/multi_resident.py
  backend/src/living_island/sim/v2/harness/five_residents.py
  backend/pyproject.toml (only if an import-linter contract must name the new module)
  new tests under backend/tests/ for the helper, the lock check and both scripts
  scripts/pytest_run.py (new), scripts/clean_tmp.py (new)
  AGENTS.md, README.md
  docs/tasks/p3.5/M12-orchestration.md, docs/tasks/p3.5/M13-plan.md
  docs/tasks/post-p3.5/OPS-01.md (Handoff only)
  docs/tasks/post-p3.5/README.md (add the OPS-01 row)
Deliverables: the code, scripts, tests and doc edits above, and a Handoff on this card.
Acceptance:
  - Positive: with `LIVING_WORLD_TMP` set, the helper, the heavy lock and
    `pytest_run.py` all use it; without it they use `tempfile.gettempdir()`. No
    `C:/Temp` or `C:\Temp` literal is left in `backend/src` or `scripts/`.
  - `pytest_run.py` deletes its base after a passing run and after a failing run (test
    both, for example with a tiny throwaway test file under the test's own tmp_path),
    keeps it with `--keep`, and passes pytest's exit code through.
  - `clean_tmp.py` lists without deleting by default; with `--delete` removes only
    `li-*` entries older than `--days`; never removes `li-heavy.lock` or a registered
    worktree. Test these on a temporary tree (set file times with `os.utime`).
  - Negative: a relative `LIVING_WORLD_TMP` is rejected; the heavy lock refuses below
    20 GiB free (reach it by monkeypatching `shutil.disk_usage`, no real disk filling)
    and leaves no lock file behind; an existing lock still makes the second taker fail
    as today.
  - Every new check ships with a test that reaches it; no checks for states the types
    already rule out.
  - `git diff --name-only origin/main...HEAD` lists only allowed files.
Verification commands (set `LIVING_WORLD_TMP` in your own process to a short folder on
  F:, for example `F:\li-tmp`, and run pytest through the new script):
  uv sync --directory backend --locked
  uv run --directory backend ruff check .
  uv run --directory backend ruff format --check .
  uv run --directory backend mypy src
  uv run --directory backend lint-imports --no-cache
  uv run --directory backend python ../scripts/pytest_run.py
  Confirm afterwards that the base folder is gone and that nothing new appeared in
  `C:\Temp`. Frontend and contract checks are NOT_RUN unless a file they read changes.
Open risks / deferred decisions:
  - The executor shell inherits `DEEPSEEK_API_KEY`. Run `unset DEEPSEEK_API_KEY` (or
    the PowerShell equivalent) first. Never read or print `.env`. No live or paid run.
  - The owner's main checkout (E:\桌面\Living_World) is behind main and has untracked
    files. Work only in this worktree.
  - Default `--days 3` for `clean_tmp.py` is an assumption; the owner may change it.
  - Scheduling `clean_tmp.py` (for example a Windows scheduled task) is machine setup,
    not repo work; the coordinator offers it to the owner afterwards.
```

## Handoff
