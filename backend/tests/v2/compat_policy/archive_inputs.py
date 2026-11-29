"""Engine-free CR-011 inputs for the PR-03 scripted cases."""

from __future__ import annotations

import posixpath
import subprocess
import tomllib
from pathlib import Path

from living_island.sim.v2.compat.registry import REGISTRY, check_digest, materialize_fixture
from living_island.world.content import WorldContent, build_world_content


def _blob(repo: Path, ref: str, path: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=repo)


def load_registry(repo: Path) -> dict[str, tuple[bytes, bytes]]:
    """Read each pinned config and map blob, and apply the registered substitutions."""
    bound: dict[str, tuple[bytes, bytes]] = {}
    for name, entry in REGISTRY.items():
        if entry.substitution is not None:
            continue
        raw = _blob(repo, entry.ref, entry.path)
        check_digest(raw, entry.digest, f"{name} config blob")
        layout = tomllib.loads(raw.decode("utf-8"))["map"]["layout_file"]
        path = posixpath.normpath(posixpath.join(posixpath.dirname(entry.path), layout))
        map_raw = _blob(repo, entry.ref, path)
        check_digest(map_raw, entry.map_digest, f"{name} map blob")
        bound[name] = raw, map_raw
    production, island = bound["production"]
    for name, entry in REGISTRY.items():
        if entry.substitution is not None:
            bound[name] = materialize_fixture(production, name), island
    return bound


def effective(raw: bytes, map_raw: bytes, seed: int) -> WorldContent:
    """Build the v1 world content of a registered config under a case seed."""
    data = tomllib.loads(raw.decode("utf-8"))
    data["meta"]["seed"] = seed
    return build_world_content(data, map_raw)
