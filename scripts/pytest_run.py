"""Run pytest in a fresh base under the temp root and delete the base afterwards.

Run from the repo root:
    uv run --directory backend python ../scripts/pytest_run.py [--keep] [pytest args]

The base is ``<root>/li-<12 hex>``, where the root is ``LIVING_WORLD_TMP`` or the system
temp folder (``living_island.temp_root``). It is deleted when pytest ends, whether the
tests pass, fail or are interrupted with Ctrl+C. ``--keep`` keeps it and prints its path.
The script exits with pytest's exit code.
"""

import secrets
import subprocess
import sys

from living_island.temp_root import remove_entry, temp_root

USAGE_ERROR = 4
"""Pytest's own exit code for a command-line usage error."""
INTERRUPTED = 2
"""Pytest's own exit code for a run interrupted by the user."""


def main(argv: list[str]) -> int:
    keep = "--keep" in argv
    args = [a for a in argv if a != "--keep"]
    if any(a == "--basetemp" or a.startswith("--basetemp=") for a in args):
        print("pytest_run: do not pass --basetemp; the script makes its own", file=sys.stderr)
        return USAGE_ERROR
    base = temp_root() / f"li-{secrets.token_hex(6)}"
    base.mkdir()
    code = INTERRUPTED
    try:
        code = subprocess.call([sys.executable, "-m", "pytest", "--basetemp", str(base), *args])
    except KeyboardInterrupt:
        print("pytest_run: interrupted", file=sys.stderr)
    finally:
        if keep:
            print(f"pytest_run: kept {base}")
        else:
            try:
                remove_entry(base)
            except OSError as exc:
                print(
                    f"pytest_run: could not delete {base}: {exc}; run scripts/clean_tmp.py later",
                    file=sys.stderr,
                )
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
