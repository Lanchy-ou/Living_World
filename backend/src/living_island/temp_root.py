"""One root for scratch folders and the host-wide heavy-run lock (OPS-01).

The root is the absolute directory in ``LIVING_WORLD_TMP`` when that variable is set,
else ``tempfile.gettempdir()``. Pytest bases (``scripts/pytest_run.py``), the clean-up
script (``scripts/clean_tmp.py``) and the heavy lock all live under it. ``world`` must
not import this module.
"""

import math
import os
import shutil
import stat
import tempfile
from collections.abc import Callable
from pathlib import Path

ENV = "LIVING_WORLD_TMP"
LOCK_NAME = "li-heavy.lock"
MIN_FREE_BYTES = 20 * 2**30
"""Free space a heavy run needs on each drive it writes to (owner, 2026-12-09)."""


def temp_root() -> Path:
    """Return the scratch root, creating ``LIVING_WORLD_TMP`` when it is missing."""
    raw = os.environ.get(ENV)
    if raw is None:
        return Path(tempfile.gettempdir())
    root = Path(raw)
    if not root.is_absolute():
        raise ValueError(f"{ENV} must be an absolute path, got {raw!r}")
    root.mkdir(parents=True, exist_ok=True)
    return root


def _mount(path: Path) -> Path:
    """Return the mount point (on Windows, the drive) that holds ``path``."""
    probe = path.absolute()
    while not probe.exists():
        probe = probe.parent
    probe = probe.resolve()
    while not os.path.ismount(probe):
        probe = probe.parent
    return probe


def require_free_space(*paths: Path) -> None:
    """Exit with a message naming the drive when any drive holding ``paths`` is low."""
    for mount in dict.fromkeys(_mount(p) for p in paths):
        free = shutil.disk_usage(mount).free
        if free < MIN_FREE_BYTES:
            raise SystemExit(
                f"Heavy run refused: drive {mount} has {math.floor(free / 2**30 * 10) / 10:.1f} "
                f"GiB free; "
                f"heavy runs need at least {MIN_FREE_BYTES // 2**30} GiB. "
                "Free space or set LIVING_WORLD_TMP and --out to a drive with room."
            )


def heavy_lock_path(lock: Path | None, *outputs: Path) -> Path:
    """Check free space on the root's and outputs' drives, then return the lock path.

    ``lock`` is an explicit ``--lock``; without one the lock is ``<root>/li-heavy.lock``.
    """
    root = temp_root()
    require_free_space(root, *outputs)
    return root / LOCK_NAME if lock is None else lock


def _writable_retry(func: Callable[..., object], path: str, _exc: BaseException) -> None:
    # Windows refuses to delete read-only files, such as Git objects in test repositories.
    os.chmod(path, stat.S_IWRITE)
    func(path)


def remove_entry(path: Path) -> None:
    """Delete a scratch file or folder, clearing read-only flags on the way."""
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path, onexc=_writable_retry)
    else:
        path.unlink()
