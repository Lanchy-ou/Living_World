"""OPS-01: the temp root, the shared free-space check and the heavy lock."""

import tempfile
from collections import namedtuple
from pathlib import Path

import pytest

from living_island import temp_root as tr
from living_island.sim.v2.scenarios.balance.campaign import heavy_lock

Usage = namedtuple("Usage", "total used free")


def free_space(monkeypatch: pytest.MonkeyPatch, free: int) -> list[Path]:
    seen: list[Path] = []

    def usage(path: Path) -> Usage:
        seen.append(Path(path))
        return Usage(10 * free, 9 * free, free)

    monkeypatch.setattr(tr.shutil, "disk_usage", usage)
    return seen


def test_root_is_the_variable_and_is_created(tmp_path, monkeypatch):
    root = tmp_path / "scratch" / "root"
    monkeypatch.setenv(tr.ENV, str(root))
    assert tr.temp_root() == root
    assert root.is_dir()


def test_root_falls_back_to_the_system_temp_folder(monkeypatch):
    monkeypatch.delenv(tr.ENV, raising=False)
    assert tr.temp_root() == Path(tempfile.gettempdir())


@pytest.mark.parametrize("raw", ["scratch", ""])
def test_relative_root_is_rejected(monkeypatch, raw):
    monkeypatch.setenv(tr.ENV, raw)
    with pytest.raises(ValueError, match="absolute path"):
        tr.temp_root()


def test_heavy_lock_defaults_to_the_root(tmp_path, monkeypatch):
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    seen = free_space(monkeypatch, tr.MIN_FREE_BYTES)
    with heavy_lock():
        assert (tmp_path / tr.LOCK_NAME).is_file()
    assert not (tmp_path / tr.LOCK_NAME).exists()
    assert seen


def test_heavy_lock_refuses_low_space_and_leaves_no_lock(tmp_path, monkeypatch):
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    free_space(monkeypatch, tr.MIN_FREE_BYTES - 1)
    with pytest.raises(SystemExit) as refused, heavy_lock():
        pytest.fail("heavy run admitted below the free-space minimum")
    message = str(refused.value)
    assert "Heavy run refused" in message and "19.9 GiB free" in message
    assert str(tr._mount(tmp_path)) in message
    assert not (tmp_path / tr.LOCK_NAME).exists()


def test_existing_lock_still_refuses_the_second_taker(tmp_path, monkeypatch):
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    free_space(monkeypatch, tr.MIN_FREE_BYTES)
    with pytest.raises(FileExistsError), heavy_lock(), heavy_lock():
        pytest.fail("concurrent heavy run admitted")
    assert not (tmp_path / tr.LOCK_NAME).exists()


def test_harness_lock_checks_root_and_output_drives(tmp_path, monkeypatch):
    monkeypatch.setenv(tr.ENV, str(tmp_path / "root"))
    seen = free_space(monkeypatch, tr.MIN_FREE_BYTES)
    out = tmp_path / "runs" / "not-yet-created"
    assert tr.heavy_lock_path(None, out) == tmp_path / "root" / tr.LOCK_NAME
    explicit = tmp_path / "elsewhere.lock"
    assert tr.heavy_lock_path(explicit, out) == explicit
    # Root and output share the test drive, so each call checks that drive once.
    assert seen == [tr._mount(tmp_path)] * 2


def test_low_output_drive_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv(tr.ENV, str(tmp_path / "root"))
    out_drive = tr._mount(tmp_path)

    def usage(path: Path) -> Usage:
        free = tr.MIN_FREE_BYTES - 2**30 if Path(path) == out_drive else tr.MIN_FREE_BYTES
        return Usage(0, 0, free)

    monkeypatch.setattr(tr.shutil, "disk_usage", usage)
    with pytest.raises(SystemExit, match=r"has 19\.0 GiB free"):
        tr.heavy_lock_path(None, tmp_path / "out")


def test_remove_entry_clears_read_only_files(tmp_path):
    folder = tmp_path / "li-folder"
    (folder / "deep").mkdir(parents=True)
    locked = folder / "deep" / "object"
    locked.write_bytes(b"x")
    locked.chmod(0o444)
    tr.remove_entry(folder)
    log = tmp_path / "li-run.log"
    log.write_text("log", encoding="utf-8")
    tr.remove_entry(log)
    assert list(tmp_path.iterdir()) == []
