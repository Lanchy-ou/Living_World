"""Record a rule-driven spring ridge walk and verify its journal before export."""

import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import mkdtemp

from living_island.agents.types import OwnProfile
from living_island.contract.replay import map_hash_of
from living_island.contract.terrain import TerrainReplay
from living_island.persistence.v2.journal import PacketJournal
from living_island.persistence.v2.manifest import RunManifest
from living_island.persistence.v2.replay import RuleStore, replay
from living_island.sim.v2 import cli
from living_island.sim.v2.compat import load_compat_pack
from living_island.sim.v2.compat.policy_config import script_policy_config
from living_island.sim.v2.compat.policy_host import PolicyHost, PolicySession
from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.scenarios import mountain
from living_island.temp_root import temp_root
from living_island.world.content import EffectiveConfig
from living_island.world.protocol import TERRAIN_BY_SYMBOL
from living_island.world.v2.engine import Relief, World, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot
from living_island.world.v2.rules import load_pack, load_vocabulary


def _opening(stamina: int | None) -> tuple[World, EffectiveConfig]:
    relief = Relief.model_validate_json(mountain.RIDGE.read_bytes())
    if stamina is not None:
        return mountain.opening(relief, stamina)

    vocabulary = load_vocabulary(cli.VOCABULARY)
    base = load_compat_pack(cli.ROOT / "content/worlds/default.toml", cli.PACK, vocabulary)
    config = EffectiveConfig.model_validate(base.config)
    pack = load_pack(cli.PACK.with_name("starter-v1"), vocabulary, bindings=base.bindings)
    setup = cli.build_world_setup(base, config, pack_ids=pack.pack_ids, relief=relief)
    return initialize(pack, setup), config


def export(directory: Path, ticks: int = 144, stamina: int | None = None) -> TerrainReplay:
    """Collect frames at committed boundaries and steps from those same public events."""
    world, config = _opening(stamina)
    snapshot = encode_snapshot(world)
    policy = script_policy_config(config)
    hosts = {
        r.id: PolicyHost(
            policy,
            OwnProfile(profile_id=r.profile_id, initial_goal=r.initial_goal),
            config.actions.sleep_ticks,
        )
        for r in config.residents
    }
    journal = PacketJournal(directory / "packets", world.run_id)
    session = PolicySession(world, hosts, journal)
    display = Display(config, ())
    display.frame(world)
    boundaries = session.runner.manifest.boundaries
    for _ in range(ticks):
        session.advance()
        boundary = boundaries[-1]
        display.settlement(boundary.event_lines, boundary.submissions, ())
        display.frame(world)

    pack = world.pack.source
    restored = replay(
        snapshot,
        RunManifest.capture(world.run_id, pack),
        pack,
        journal,
        RuleStore(directory),
        (b.for_replay() for b in boundaries),
    )
    closing = snapshot
    for step in restored:
        closing = step.snapshot
    if closing != encode_snapshot(world):
        raise ValueError("replayed world differs after the mountain run")

    # display/0.3 identifies only the LF-terminated rows. Keep the world's combined
    # hash on the wrapper and leave the simulation state untouched.
    state = world.state
    symbols = {terrain: symbol for symbol, terrain in TERRAIN_BY_SYMBOL.items()}
    rows = ["".join(symbols[tile] for tile in row) for row in state.static_map.rows]
    header = replace(state, map_hash=map_hash_of(rows))
    relief = state.static_map.relief
    assert relief is not None
    projection = display.bundle(header, rows, hosts)
    return TerrainReplay.model_validate(
        {
            "terrain_schema_version": "terrain/0.1",
            "map_hash": state.map_hash,
            "relief": relief.model_dump(mode="json"),
            "display": projection.model_dump(by_alias=True),
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--ticks", type=int, default=144)
    parser.add_argument(
        "--stamina", type=int, choices=(8500, 3500), help="stage thirst as in MT-01"
    )
    args = parser.parse_args()
    if args.ticks < 1:
        parser.error("--ticks must be positive")
    directory = Path(mkdtemp(prefix="mountain-display-", dir=temp_root()))
    recording = export(directory, args.ticks, args.stamina)
    args.out.write_bytes(recording.model_dump_json(by_alias=True).encode())
    print(f"{args.out} ({args.ticks} ticks, replay matched, journal at {directory})")


if __name__ == "__main__":
    main()
