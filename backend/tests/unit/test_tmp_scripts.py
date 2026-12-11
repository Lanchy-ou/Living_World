"""OPS-01: ``scripts/pytest_run.py`` and ``scripts/clean_tmp.py``."""

import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path
from types import ModuleType

import pytest

from living_island import temp_root as tr

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
DAY = 86400


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ops01_{name}", SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_pytest(tmp_path: Path, body: str, *extra: str) -> tuple[subprocess.CompletedProcess, Path]:
    root = tmp_path / "root"
    work = tmp_path / "work"
    work.mkdir()
    test = work / "test_throwaway.py"
    test.write_text(
        "def test_throwaway(tmp_path):\n"
        "    (tmp_path / 'scratch').write_text('x')\n"
        f"    assert {body}\n",
        encoding="utf-8",
    )
    env = {**os.environ, tr.ENV: str(root)}
    done = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "pytest_run.py"),
            *extra,
            str(test),
            "-q",
            "-p",
            "no:cacheprovider",
        ],
        cwd=work,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return done, root


@pytest.mark.parametrize(("body", "code"), [("True", 0), ("False", 1)])
def test_pytest_run_deletes_its_base_and_passes_the_exit_code(tmp_path, body, code):
    done, root = run_pytest(tmp_path, body)
    assert done.returncode == code, done.stdout + done.stderr
    assert list(root.iterdir()) == []


def test_pytest_run_keeps_the_base_on_request(tmp_path):
    done, root = run_pytest(tmp_path, "True", "--keep")
    assert done.returncode == 0, done.stdout + done.stderr
    [base] = root.iterdir()
    assert base.name.startswith("li-") and len(base.name) == 15
    assert f"kept {base}" in done.stdout
    assert any(base.rglob("scratch"))


@pytest.mark.parametrize("args", [["--basetemp", "x"], ["--basetemp=x"]])
def test_pytest_run_refuses_an_explicit_basetemp(tmp_path, monkeypatch, capsys, args):
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    assert load("pytest_run").main(["-q", *args]) == 4
    assert "do not pass --basetemp" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_pytest_run_deletes_the_base_on_ctrl_c(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    script = load("pytest_run")

    def interrupted(command: list[str]) -> int:
        assert Path(command[command.index("--basetemp") + 1]).is_dir()
        raise KeyboardInterrupt

    monkeypatch.setattr(script.subprocess, "call", interrupted)
    assert script.main([]) == 2
    assert "interrupted" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_pytest_run_reports_a_base_it_cannot_delete(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    script = load("pytest_run")
    monkeypatch.setattr(script.subprocess, "call", lambda command: 3)

    def busy(path: Path) -> None:
        raise PermissionError("in use")

    monkeypatch.setattr(script, "remove_entry", busy)
    assert script.main([]) == 3
    assert "could not delete" in capsys.readouterr().err


def make_tree(root: Path) -> dict[str, Path]:
    old = time.time() - 5 * DAY
    entries = {
        "old_dir": root / "li-0123456789ab",
        "old_log": root / "li-run.log",
        "new_dir": root / "li-fresh",
        "lock": root / tr.LOCK_NAME,
        "other": root / "keep-me",
        "worktree": root / "li-p35",
    }
    (entries["old_dir"] / "pytest-of-x").mkdir(parents=True)
    readonly = entries["old_dir"] / "pytest-of-x" / "object"
    readonly.write_bytes(b"x" * 1000)
    readonly.chmod(0o444)
    entries["old_log"].write_bytes(b"y" * 500)
    entries["new_dir"].mkdir()
    entries["lock"].write_text("lock", encoding="utf-8")
    entries["other"].mkdir()
    entries["worktree"].mkdir()
    for name, path in entries.items():
        if name != "new_dir":
            os.utime(path, (old, old))
    return entries


@pytest.fixture
def clean(tmp_path, monkeypatch):
    script = load("clean_tmp")
    entries = make_tree(tmp_path)
    monkeypatch.setattr(script, "worktrees", lambda: {script._key(entries["worktree"])})
    return script, entries


def test_clean_tmp_lists_without_deleting(tmp_path, capsys, clean):
    clean, entries = clean
    assert clean.main(["--dir", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert all(path.exists() for path in entries.values())
    assert str(entries["old_dir"]) in out and str(entries["old_log"]) in out
    assert str(entries["new_dir"]) not in out and str(entries["other"]) not in out
    assert tr.LOCK_NAME not in out
    assert f"use git worktree remove): {entries['worktree']}" in out
    assert "2 entries" in out and "Nothing deleted" in out


def test_clean_tmp_deletes_only_old_li_entries(tmp_path, monkeypatch, capsys, clean):
    clean, entries = clean
    monkeypatch.setenv(tr.ENV, str(tmp_path))
    assert clean.main(["--delete"]) == 0
    out = capsys.readouterr().out
    assert not entries["old_dir"].exists() and not entries["old_log"].exists()
    for name in ("new_dir", "lock", "other", "worktree"):
        assert entries[name].exists(), name
    assert "Freed 0.00 GiB (1500 bytes); 0 entries could not be deleted" in out


def test_clean_tmp_days_sets_the_age(tmp_path, clean):
    clean, entries = clean
    assert clean.main(["--dir", str(tmp_path), "--days", "6", "--delete"]) == 0
    assert entries["old_dir"].exists() and entries["old_log"].exists()
    assert clean.main(["--dir", str(tmp_path), "--days", "0", "--delete"]) == 0
    assert not entries["new_dir"].exists()
    assert entries["lock"].exists() and entries["worktree"].exists()


def test_clean_tmp_reports_entries_it_cannot_delete(tmp_path, monkeypatch, capsys, clean):
    clean, entries = clean
    real = clean.remove_entry

    def remove(path: Path) -> None:
        if path == entries["old_dir"]:
            raise PermissionError("in use")
        real(path)

    monkeypatch.setattr(clean, "remove_entry", remove)
    assert clean.main(["--dir", str(tmp_path), "--delete"]) == 0
    out = capsys.readouterr().out
    assert f"could not delete {entries['old_dir']}" in out
    assert not entries["old_log"].exists()
    assert "Freed 0.00 GiB (500 bytes); 1 entries could not be deleted" in out


def test_clean_tmp_finds_this_repository_worktree():
    script = load("clean_tmp")
    assert script._key(script.REPO_ROOT) in script.worktrees()


def test_clean_tmp_rejects_a_missing_folder(tmp_path, capsys):
    with pytest.raises(SystemExit) as stopped:
        load("clean_tmp").main(["--dir", str(tmp_path / "missing")])
    assert stopped.value.code == 2
    assert "is not a folder" in capsys.readouterr().err
