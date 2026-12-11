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

### What changed

- New module `backend/src/living_island/temp_root.py`. `temp_root()` returns the
  directory in `LIVING_WORLD_TMP` when the variable is set, else
  `tempfile.gettempdir()`. It rejects a relative value (an empty value counts as
  relative) with a `ValueError` and creates a missing directory.
  `require_free_space(*paths)` is the one shared free-space check: below 20 GiB free on
  any drive that holds the given paths, it raises `SystemExit` with a message that
  names the drive (its mount point) and the free GiB. `heavy_lock_path(lock, *outputs)`
  runs that check on the root's drive and the outputs' drives, then returns the explicit
  `--lock` or `<root>/li-heavy.lock`. `remove_entry()` deletes a scratch file or folder
  and clears read-only flags (Git objects in test repositories) on Windows.
- `campaign.heavy_lock()` takes `heavy_lock_path(None)` by default, so the balance entry
  points check the root's drive and lock `<root>/li-heavy.lock`. The three harness entry
  points (`live_resident`, `multi_resident`, `five_residents provider-check`) now default
  `--lock` to `None`. Where they take the lock, they call
  `heavy_lock_path(args.lock, <out>)`, which checks the root's drive and the run's
  output drive before the lock file exists. The `--lock` flag stays.
- `backend/pyproject.toml`: the "world is pure" contract also forbids
  `living_island.temp_root` (the card says `world` must not import it). `world.v2`
  already forbids every `living_island.*` module.
- `scripts/pytest_run.py` makes `<root>/li-<12 hex>`, runs
  `python -m pytest --basetemp <base> [args]` and deletes the base when pytest
  ends, whether it passes, fails or gets Ctrl+C. It exits with pytest's code: 2 on
  Ctrl+C, pytest's own "interrupted" code. `--keep` keeps the base and prints its
  path. An explicit `--basetemp` gets exit 4 (pytest's usage-error code) before
  anything is created. If the base cannot be deleted, the script prints a warning that
  points to `clean_tmp.py` and still returns pytest's code.
- `scripts/clean_tmp.py [--dir DIR] [--days N] [--delete]` lists the `li-*` entries
  under the root (or `--dir`) that are older than `--days` (default 3, by the entry's
  own mtime), with their sizes. It never lists `li-heavy.lock`. It skips and names
  every registered worktree of this repository, from
  `git worktree list --porcelain`, and says to use `git worktree remove`. It deletes
  only with `--delete`, reports each entry it could not delete, prints the space freed
  and exits 0. A `--dir` that is not a folder is a usage error.
- Tests: `backend/tests/unit/test_temp_root.py` (9 tests) and
  `backend/tests/unit/test_tmp_scripts.py` (11 tests; 20 test functions, 23 cases).
- Docs: the `AGENTS.md` "Windows backend checks" section and its definition-of-done
  line, the `README.md` prerequisites, dated notes (2026-12-11, OPS-01) in
  `M12-orchestration.md` (§3 clean-up step, §4.1 Windows rules, §4.2 reviewer
  prompt) and in `M13-plan.md` (host lock), and the OPS-01 row in the post-P3.5 index.
  CI and its command list are unchanged.

### Commands and results

Run in `F:\p35-w1\ops01` with `DEEPSEEK_API_KEY` unset and `LIVING_WORLD_TMP=F:\li-tmp`
in the process only, plus the command-scope Git long-paths variables.

| Command | Exit | Result |
| --- | --- | --- |
| `uv sync --directory backend --locked` | 0 | |
| `uv run --directory backend ruff check .` | 0 | All checks passed |
| `uv run --directory backend ruff format --check .` | 0 | 373 files already formatted |
| `ruff check` and `ruff format --check` on the two new scripts | 0 | (outside the backend `ruff .` scope) |
| `uv run --directory backend mypy src` | 0 | no issues in 224 source files |
| `uv run --directory backend lint-imports --no-cache` | 0 | 14 kept, 0 broken |
| `uv run --directory backend python ../scripts/pytest_run.py` (on commit `7332474`) | 0 | 1751 passed, 21 skipped in 8:31 |
| `grep -rni "c:/temp\|c:\\temp" backend/src scripts` | 1 | no match |
| `uv run --directory backend python ../scripts/clean_tmp.py --dir C:\Temp` (list only) | 0 | 118 entries listed, nothing deleted |

Afterwards `F:\li-tmp` was empty: the base was deleted. I compared listings of
`C:\Temp` taken before and after: no new entry appeared there. Many entries
disappeared from `C:\Temp` during the session, including non-`li-*` files
(`lib01-*.log`, `tmp*`) that no code here touches. Someone else was cleaning that
folder at the same time. This task deleted nothing outside the worktree and
`F:\li-tmp`.

An earlier full run, on the uncommitted tree with `-p no:cacheprovider`, ended with
17 failed, 1724 passed, 21 skipped and 10 errors (exit 1). All 27 came from the
existing guard "commit executable source and input changes before running the matrix",
because `backend/src` had uncommitted edits. That run still deleted its base. After the
commit, the run in the table passed.

Frontend and contract checks: NOT_RUN. No file they read changed.

### Deviations

1. **Explicit path in `campaign.heavy_lock` skips the free-space check.** Only the
   default path (the one every entry point uses) runs it. The existing test
   `test_ct06_balance.py` calls `heavy_lock(tmp_path / ...)`. With the check there, it
   would depend on the real free space of the CI runner, and `ubuntu-latest` often has
   about 20 GiB free. That test file is outside the allowed files. The harness entry
   points run the check with an explicit `--lock` too.
2. **Balance runs check only the temp root's drive.** `balance/__main__.py` and
   `balance/development.py` call `heavy_lock()` without their output directory, and
   neither file is in the allowed list. Passing the output there is a two-line follow-up
   (see open questions).
3. **`SystemExit` for the space refusal.** The balance entry points have no error
   handler, so `SystemExit` is the one way all four give a clean message and exit 1.
   The harness handlers keep catching the relative-path `ValueError` as before.
4. The free-space check runs where the heavy lock is taken: live harness runs and
   balance runs. Offline harness runs never took the lock and are unchanged.
5. No test reaches the live harness lock sites, because a live run needs an owner
   release. `heavy_lock_path` is tested directly with a lock given and without one.

### Open questions

- OQ-OPS01-1 (not added to `docs/spec/open-questions.md`, which this card does not
  allow): should the balance entry points pass `--out` / `runs/m13` into
  `heavy_lock()`, so their output drive is checked too? That needs `__main__.py` and
  `development.py` in scope.
- `clean_tmp.py --days 3` is the card's assumption; the owner may change it.
- Scheduling `clean_tmp.py`, and setting `LIVING_WORLD_TMP` and `UV_CACHE_DIR` as user
  variables, is machine setup for the coordinator and the owner.

### Required fields

1. `base_commit` / `result_commit`: `66f9a19` (card at `962d15d`) / implementation
   `7332474`; the result commit is the Handoff commit that follows it on
   `task/OPS-01-temp-root`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no. Deviations 1–2 keep within the allowed files.
4. `human_interventions`: 0.
5. `rework_rounds`: 0. The first full-suite run failed only because the tree was not
   yet committed.
6. `verification`: see the table above. Ruff, format, mypy, import-linter and the full
   pytest suite through `scripts/pytest_run.py` all exit 0 (1751 passed, 21 skipped).
   Frontend and contract checks are `NOT_RUN`.
7. `open_questions`: OQ-OPS01-1 (balance output drive); `--days` default; machine setup.


## Gate 2 review (Claude Code, coordinator, 2026-12-11)

**Verdict: PASS.** Reviewed result commit `29b2f8c` (implementation `7332474`) against
the card. I did not write this work.

Checks, run in `F:\p35-w1\ops01` with `DEEPSEEK_API_KEY` unset, `LIVING_WORLD_TMP=F:\li-tmp`
in the process only, and command-scope Git long paths. `origin/main` is still `66f9a19`,
so no merge was needed.

| Command | Exit | Result |
| --- | --- | --- |
| `uv sync --directory backend --locked` | 0 | |
| `uv run --directory backend ruff check .` / `ruff format --check .` | 0 / 0 | all passed; 373 files formatted |
| `ruff check` / `ruff format --check` on `scripts/pytest_run.py`, `scripts/clean_tmp.py` | 0 / 0 | |
| `uv run --directory backend mypy src` | 0 | no issues in 224 source files |
| `uv run --directory backend lint-imports --no-cache` | 0 | 14 kept, 0 broken |
| `uv run --directory backend python ../scripts/pytest_run.py -q -p no:cacheprovider` | 0 | 1751 passed, 21 skipped in 8:03; `F:\li-tmp` empty afterwards; no new entry in `C:\Temp` |

Mutation checks (each applied in place, run against the two new test files, then
restored with `git checkout`):

| Mutation | Result |
| --- | --- |
| `pytest_run.py` never deletes its base | 4 failed |
| free-space comparison disabled in `temp_root.py` | 2 failed |
| `clean_tmp.py` no longer skips `li-heavy.lock` | 4 failed |
| `heavy_lock_path` default back to `C:/Temp/li-heavy.lock` | 2 failed |

Findings against the card:

- Goal items 1–5 are met. No `C:/Temp` literal is left in `backend/src` or `scripts/`.
  The diff lists only allowed files. Every new check has a test that reaches it.
- Tests that take the heavy lock elsewhere (`test_ct06_balance.py`) pass an explicit
  path, so the free-space check never reads the CI runner's real disk.
- Nit (accepted): `campaign.heavy_lock(path)` skips the space check for an explicit path,
  while the harness entry points check even with `--lock`. The reason in deviation 1
  holds; no entry point passes a path to `heavy_lock`.
- Nit (follow-up, OQ-OPS01-1): balance runs check only the temp root's drive. Passing
  their output folder needs `balance/__main__.py` and `balance/development.py`.
- Out of scope, pre-existing: `ruff check ../scripts` and `ruff format --check ../scripts`
  fail on `scripts/gen_v2_inspection_types.py` and one other generator script. CI runs
  Ruff only on `backend/`, so this does not affect CI.
- The executor saw entries disappear from `C:\Temp` during its run. That was the
  coordinator deleting the 2026-12-09 to 2026-12-11 test folders with the owner's OK.
- In this review commit I also corrected the stale DOC-01 row in the post-P3.5 index
  (merged as #107) and set the OPS-01 row.

Machine setup (setting `LIVING_WORLD_TMP` and `UV_CACHE_DIR` as user variables,
scheduling `clean_tmp.py`) is left to the owner, after merge.
