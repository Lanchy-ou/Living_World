"""Offline spring-ridge comparison with genuine rule-policy turns and world replay."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import mkdtemp

from living_island.agents.types import OwnProfile
from living_island.persistence.v2.journal import PacketJournal
from living_island.persistence.v2.manifest import RunManifest
from living_island.persistence.v2.replay import RuleStore, replay
from living_island.sim.v2 import cli
from living_island.sim.v2.compat import load_compat_pack
from living_island.sim.v2.compat.policy_config import script_policy_config
from living_island.sim.v2.compat.policy_host import PolicyHost, PolicySession
from living_island.temp_root import temp_root
from living_island.world.content import EffectiveConfig, config_hash
from living_island.world.v2 import protocol as p
from living_island.world.v2.engine import Relief, World, initialize
from living_island.world.v2.engine.snapshot import encode_snapshot
from living_island.world.v2.rules import load_pack, load_vocabulary

RIDGE = cli.ROOT / "content/worlds/spring-ridge.json"
ACTOR = "ella"


@dataclass(frozen=True)
class Walk:
    target: p.Coord
    trail: list[p.Coord]
    elevations: list[int]
    ticks: int
    stamina_before: int
    stamina_after: int
    map_hash: str


def opening(relief: Relief, stamina: int) -> tuple[World, EffectiveConfig]:
    """Stage thirst to trigger the ordinary water-seeking policy in both arms."""
    vocabulary = load_vocabulary(cli.VOCABULARY)
    base = load_compat_pack(cli.ROOT / "content/worlds/default.toml", cli.PACK, vocabulary)
    needs = {"initial_hydration": 3000, "initial_stamina": stamina}
    cfg = EffectiveConfig.model_validate(
        {**base.config, "needs": {**base.config["needs"], **needs}}
    )
    pack = load_pack(
        cli.PACK.with_name("starter-v1"), vocabulary, bindings={**base.bindings, **needs}
    )
    setup = cli.build_world_setup(base, cfg, pack_ids=pack.pack_ids, relief=relief)
    setup = setup.model_copy(
        update={
            "config_hash": config_hash(cfg),
            "run_id": f"spring-ridge-{stamina}-{setup.map_hash}",
        }
    )
    return initialize(pack, setup), cfg


def walk(directory: Path, relief: Relief, stamina: int) -> Walk:
    """Record the first journey. No target, path or exploration is supplied to a resident."""
    world, cfg = opening(relief, stamina)
    snapshot = encode_snapshot(world)
    policy = script_policy_config(cfg)
    hosts = {
        r.id: PolicyHost(
            policy,
            OwnProfile(profile_id=r.profile_id, initial_goal=r.initial_goal),
            cfg.actions.sleep_ticks,
        )
        for r in cfg.residents
    }
    journal = PacketJournal(directory / "packets", world.run_id)
    session = PolicySession(world, hosts, journal)
    trail = [world.state.residents[ACTOR].position]
    before = world.state.needs[ACTOR]["stamina"]
    while True:
        result = session.advance()
        assert result is not None
        trail.extend(
            p.Coord.model_validate(event.payload["to"])
            for event in result.events
            if event.actor_id == ACTOR and event.type == "resident_moved"
        )
        if any(action.actor_id == ACTOR for action in result.actions):
            break

    boundaries = session.runner.manifest.boundaries
    first = next(t.action for t in boundaries[0].submissions if t.actor_id == ACTOR)
    assert isinstance(first, p.IntentAction) and isinstance(first.intent.target, p.TileTarget)
    pack = world.pack.source
    restored = replay(
        snapshot,
        RunManifest.capture(world.run_id, pack),
        pack,
        journal,
        RuleStore(directory),
        (b.for_replay() for b in boundaries),
    )
    if list(restored)[-1].snapshot != encode_snapshot(world):
        raise ValueError("replayed world differs after the walk")
    return Walk(
        first.intent.target.position,
        trail,
        [relief.elevations[pos.y][pos.x] for pos in trail],
        world.tick,
        before,
        world.state.needs[ACTOR]["stamina"],
        world.state.map_hash,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relief", type=Path, default=RIDGE)
    args = parser.parse_args()
    relief = Relief.model_validate_json(args.relief.read_bytes())
    directory = Path(mkdtemp(prefix="spring-ridge-", dir=temp_root()))
    for stamina in (8500, 3500):
        result = walk(directory / str(stamina), relief, stamina)
        print(
            json.dumps(
                {
                    "target": result.target.model_dump(),
                    "trail": [
                        (pt.x, pt.y, z)
                        for pt, z in zip(result.trail, result.elevations, strict=True)
                    ],
                    "ticks": result.ticks,
                    "stamina_before": result.stamina_before,
                    "stamina_after": result.stamina_after,
                    "stamina_spent": result.stamina_before - result.stamina_after,
                    "map_hash": result.map_hash,
                    "replay": "matched",
                }
            )
        )


if __name__ == "__main__":
    main()
