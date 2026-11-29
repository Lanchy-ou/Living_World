"""CL-01: the v1 engine, its launchers and the P3 v1 runtime are gone from main.

The ``v1-archive`` tag keeps them. EV-07 first cut the live v2 path off these
modules; CL-01 removed them (OQ-P3.5-EV07-1).
"""

import importlib
import importlib.util
import subprocess
import sys

import pytest

REMOVED = (
    "living_island.__main__",
    "living_island.analysis.manifest",
    "living_island.analysis.p3",
    *(
        f"living_island.persistence.{name}"
        for name in (
            "characters",
            "checkpoints",
            "content",
            "logs",
            "p3",
            "p3_allocation",
            "p3_inspection",
            "replay",
            "resume",
            "scripts",
            "trace",
        )
    ),
    *(f"living_island.sim.{name}" for name in ("boundary", "cli", "p3", "ports", "runner")),
    "living_island.sim.equivalence.v1_extract",
    *(
        f"living_island.world.{name}"
        for name in (
            "actions",
            "canteen",
            "death",
            "dialogue",
            "engine",
            "interrupts",
            "movement",
            "observation",
            "pathfinding",
            "perception",
            "physiology",
            "ports",
            "receipts",
            "resources",
            "results",
            "rng",
            "rulefacts",
        )
    ),
)


@pytest.mark.parametrize("name", REMOVED)
def test_removed_v1_module_is_absent(name: str) -> None:
    assert importlib.util.find_spec(name) is None
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module(name)


@pytest.mark.parametrize(
    "entry",
    [
        "living_island.sim.v2.cli",
        "living_island.sim.v2.harness.live_resident",
        "living_island.sim.v2.harness.provider_check",
    ],
)
def test_v2_entry_point_still_launches(entry: str) -> None:
    # A fresh interpreter, as `python -m <entry> --help` would run it.
    result = subprocess.run([sys.executable, "-m", entry, "--help"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
