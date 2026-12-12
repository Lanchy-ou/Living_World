"""The terrain wrapper carries the same world, projection and steps as MT-01."""

import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest
from pydantic import ValidationError

from living_island.contract.display_v3 import DisplayReplay
from living_island.contract.terrain import MAX_SAFE_INTEGER, TerrainRelief, TerrainReplay
from living_island.sim.v2 import cli
from living_island.sim.v2.scenarios import mountain, mountain_display
from living_island.sim.v2.scenarios.starter import load_starter_pack
from living_island.world.v2.engine import Relief
from living_island.world.v2.rules import load_vocabulary


@pytest.fixture(scope="module")
def recording(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    directory = tmp_path_factory.mktemp("ridge")
    result = mountain_display.export(directory, ticks=2)
    assert [p.name for p in sorted((directory / "packets").iterdir())] == ["0.json", "1.json"]
    return result.model_dump_json(by_alias=True).encode()


def test_ordinary_opening_and_unchanged_display(recording: bytes, tmp_path: Path) -> None:
    run = TerrainReplay.model_validate_json(recording)
    scenario = load_starter_pack(
        cli.ROOT / "content/worlds/default.toml",
        cli.PACK.with_name("starter-v1"),
        load_vocabulary(cli.VOCABULARY),
        relief_path=mountain.RIDGE,
    )
    assert run.map_hash == scenario.setup.map_hash
    assert run.relief.model_dump() == json.loads(mountain.RIDGE.read_bytes())
    display = run.display
    assert display.map_hash == scenario.manifest.map_sha256
    assert display.config_hash == scenario.setup.config_hash
    assert display.run_id == scenario.setup.run_id
    assert [f.tick for f in display.frames] == [0, 1, 2]
    assert {(r.hydration, r.stamina) for r in display.frames[0].residents} == {(8000, 8500)}
    assert [(r.id, r.control) for r in display.residents] == [
        ("ella", "rule"),
        ("mia", "rule"),
        ("ryan", "rule"),
    ]
    assert display.self_reports == []
    assert all(e.llm_call_id is None for e in display.events)
    assert DisplayReplay.model_validate(json.loads(recording)["display"]) == display
    assert mountain_display.export(tmp_path, ticks=2).model_dump_json(by_alias=True).encode() == (
        recording
    )


@pytest.mark.parametrize("stamina", [8500, 3500])
def test_cli_preserves_every_step_of_the_mt01_walk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stamina: int
) -> None:
    walk = mountain.walk(
        tmp_path / "reference", Relief.model_validate_json(mountain.RIDGE.read_bytes()), stamina
    )
    out = tmp_path / "terrain.json"
    monkeypatch.setenv("LIVING_WORLD_TMP", str(tmp_path))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "mountain_display",
            "--out",
            str(out),
            "--ticks",
            str(walk.ticks),
            "--stamina",
            str(stamina),
        ],
    )
    mountain_display.main()
    run = TerrainReplay.model_validate_json(out.read_bytes())
    assert run.map_hash == walk.map_hash
    frames = run.display.frames
    assert frames[0].residents[0].hydration == 3000
    assert frames[0].residents[0].stamina == stamina
    assert frames[-1].residents[0].stamina == walk.stamina_after
    assert frames[-1].tick == walk.ticks
    steps = [
        e.payload
        for e in run.display.events
        if e.type == "resident_moved" and e.actor_id == mountain.ACTOR
    ]
    assert [s.from_.model_dump() for s in steps] == [p.model_dump() for p in walk.trail[:-1]]
    assert [s.to.model_dump() for s in steps] == [p.model_dump() for p in walk.trail[1:]]
    assert [run.relief.elevations[p.y][p.x] for p in walk.trail] == walk.elevations


@pytest.mark.parametrize("option,value", [("--ticks", "0"), ("--stamina", "4500")])
def test_cli_refuses_invalid_opening(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, option: str, value: str
) -> None:
    out = tmp_path / "rejected.json"
    monkeypatch.setattr(sys, "argv", ["mountain_display", "--out", str(out), option, value])
    with pytest.raises(SystemExit, match="2"):
        mountain_display.main()
    assert not out.exists()


def test_replay_must_match_the_closing_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = mountain_display.replay

    def divergent(*args, **kwargs):
        for step in original(*args, **kwargs):
            yield replace(step, snapshot=step.snapshot + b" ")

    monkeypatch.setattr(mountain_display, "replay", divergent)
    with pytest.raises(ValueError, match="replayed world differs"):
        mountain_display.export(tmp_path, ticks=1)


@pytest.mark.parametrize("change", ["height", "width", "level", "rate", "base", "version", "extra"])
def test_rejects_mismatched_layers_and_invalid_display(recording: bytes, change: str) -> None:
    raw = json.loads(recording)
    grid = raw["relief"]["elevations"]
    match change:
        case "height":
            grid.pop()
            error = "elevation dimensions"
        case "width":
            grid[1].pop()
            error = "elevation dimensions"
        case "level":
            grid[31][34] -= 1
            error = "base map and relief"
        case "rate":
            raw["relief"]["stamina_per_level"] += 1
            error = "base map and relief"
        case "base":
            raw["display"]["map_hash"] = raw["map_hash"]
            error = "differs from recorded rows"
        case "version":
            raw["display"]["replay_schema_version"] = "display/0.2"
            error = "display/0.3"
        case "extra":
            raw["steps"] = []
            error = "Extra inputs"
    with pytest.raises(ValidationError, match=error):
        TerrainReplay.model_validate(raw)


@pytest.mark.parametrize("level", [False, 1.25, "1", -(2**53), 2**53])
def test_elevation_is_a_signed_safe_integer(level: object) -> None:
    with pytest.raises(ValidationError, match="elevations"):
        TerrainRelief.model_validate({"elevations": [[level]], "stamina_per_level": 1})


@pytest.mark.parametrize("rate", [True, 0, 1.25, "1", 2**53])
def test_rate_is_a_positive_safe_integer(rate: object) -> None:
    with pytest.raises(ValidationError, match="stamina_per_level"):
        TerrainRelief.model_validate({"elevations": [[0]], "stamina_per_level": rate})


def test_safe_integer_limits_are_inclusive() -> None:
    TerrainRelief(
        elevations=[[-MAX_SAFE_INTEGER, 0, MAX_SAFE_INTEGER]], stamina_per_level=MAX_SAFE_INTEGER
    )
