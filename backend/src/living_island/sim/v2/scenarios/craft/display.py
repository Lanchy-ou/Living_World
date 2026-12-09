"""Export the scripted craft run as a display/0.3 Watch file, offline and deterministically.

The run is re-driven from its opening by the craft script. No model is called. Each
resident is labelled `script`, so the file carries no self-reports (display-envelope-v0.3 §4).

    uv run --directory backend python -m living_island.sim.v2.scenarios.craft.display \\
        --out ../frontend/public/examples/craft-scripted.json
"""

import argparse
import tempfile
from pathlib import Path

from living_island.contract.display_v3 import DisplayReplay
from living_island.persistence.v2.journal import PacketJournal
from living_island.sim.v2 import cli
from living_island.sim.v2.compat import BoundCompatPack, load_compat_pack
from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.scenarios.runtime import scripted
from living_island.world.content import EffectiveConfig
from living_island.world.v2.rules import load_vocabulary

from . import SEED, opening
from .__main__ import FINAL_TICK
from .route import START
from .script import CraftScript


def base_pack() -> BoundCompatPack:
    """The starter pack's compat-v1 base, which holds the run's effective config and map."""
    return load_compat_pack(
        cli.ROOT / "content/worlds/default.toml",
        cli.PACK,
        load_vocabulary(cli.VOCABULARY),
        map_path=cli.ROOT / "content/worlds/default-island.map",
        seed=SEED,
    )


def export() -> DisplayReplay:
    world, _, _ = opening()
    base = base_pack()
    display = Display(EffectiveConfig.model_validate(base.config), (), START)
    with tempfile.TemporaryDirectory() as scratch:
        session = scripted(CraftScript)(
            world, PacketJournal(Path(scratch) / "packets", world.run_id), None
        )
        display.frame(world)
        while world.tick < FINAL_TICK:
            if session.advance() is None:
                raise ValueError(f"craft script stopped at tick {world.tick}")
            boundary = session.runner.manifest.boundaries.pop()
            display.settlement(boundary.event_lines, boundary.submissions, ())
            display.frame(world)
    return display.bundle(world.state, base.map_rows, START)


def export_bytes() -> bytes:
    return export().model_dump_json(by_alias=True).encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    path = parser.parse_args().out
    path.write_bytes(export_bytes())
    print(path)
