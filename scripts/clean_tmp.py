"""List, and with --delete remove, old ``li-*`` scratch entries under the temp root.

Run from the repo root:
    uv run --directory backend python ../scripts/clean_tmp.py [--dir DIR] [--days N] [--delete]

The root is ``LIVING_WORLD_TMP`` or the system temp folder (``living_island.temp_root``);
``--dir`` names another folder, such as the old fixed scratch folder on C:. Only entries
named ``li-*`` and older than ``--days`` (default 3) are listed. Without ``--delete``
nothing is removed.
The heavy lock ``li-heavy.lock`` is never touched. A folder that is a registered worktree
of this repository is skipped: remove it with ``git worktree remove``. Entries that cannot
be deleted are reported and do not stop the clean-up.
"""

import argparse
import os
import subprocess
import time
from pathlib import Path

from living_island.temp_root import LOCK_NAME, remove_entry, temp_root

REPO_ROOT = Path(__file__).resolve().parent.parent


def _key(path: Path) -> str:
    return os.path.normcase(os.path.realpath(path))


def worktrees() -> set[str]:
    listing = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "worktree", "list", "--porcelain"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return {_key(Path(line[9:])) for line in listing.splitlines() if line.startswith("worktree ")}


def size(path: Path) -> int:
    if not path.exists():
        return 0
    if path.is_file() or path.is_symlink():
        return path.lstat().st_size
    total = 0
    for parent, _dirs, files in os.walk(path):
        total += sum(os.lstat(os.path.join(parent, name)).st_size for name in files)
    return total


def gib(count: int) -> str:
    return f"{count / 2**30:8.2f} GiB"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, help="folder to clean instead of the temp root")
    parser.add_argument("--days", type=float, default=3.0, help="minimum age in days")
    parser.add_argument("--delete", action="store_true", help="delete the listed entries")
    args = parser.parse_args(argv)
    root: Path = args.dir if args.dir is not None else temp_root()
    if not root.is_dir():
        parser.error(f"{root} is not a folder")
    cutoff = time.time() - args.days * 86400
    old = sorted(
        entry
        for entry in root.iterdir()
        if entry.name.startswith("li-")
        and entry.name != LOCK_NAME
        and entry.lstat().st_mtime < cutoff
    )
    registered = worktrees()
    print(f"li-* entries under {root} older than {args.days:g} days:")
    candidates: list[tuple[Path, int]] = []
    for entry in old:
        if _key(entry) in registered:
            print(f"  skipped (registered worktree; use git worktree remove): {entry}")
            continue
        candidates.append((entry, size(entry)))
        print(f"  {gib(candidates[-1][1])}  {entry}")
    total = sum(count for _, count in candidates)
    print(f"{len(candidates)} entries, {gib(total).strip()}")
    if not args.delete:
        if candidates:
            print("Nothing deleted; pass --delete to remove them.")
        return 0
    freed = 0
    failed = 0
    for entry, count in candidates:
        try:
            remove_entry(entry)
        except OSError as exc:
            failed += 1
            print(f"  could not delete {entry}: {exc}")
        freed += count - size(entry)
    print(f"Freed {gib(freed).strip()} ({freed} bytes); {failed} entries could not be deleted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
