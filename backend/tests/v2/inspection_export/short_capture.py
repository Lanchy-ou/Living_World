"""Seal the compatibility frames and public settlements of an offline recording."""

from living_island.sim.v2.cli import build_world_setup
from living_island.sim.v2.harness.display import Display
from living_island.world.content import EffectiveConfig
from v2.resident_replay import replay_fixture


def observe(recording, kwargs):
    config = EffectiveConfig.model_validate(kwargs["compat"].config)
    display = Display(config, {kwargs["actor"]})
    display.frame(recording.session.world)
    advance = recording.advance

    def advance_display():
        result = advance()
        if result is not None:
            session = recording.session
            commit = session.runner.manifest.boundaries[-1]
            display.settlement(
                commit.event_lines,
                commit.submissions,
                session.records[-1:] if session.request else [],
            )
            display.frame(session.world)
        return result

    recording.advance = advance_display
    recording.display = display
    return recording


def start(directory):
    recording, kwargs, fake = replay_fixture.start(directory)
    return observe(recording, kwargs), kwargs, fake


def seal_capture(work, source, recording, kwargs, arm):
    from living_island.analysis.v2.export import FinishedRun, fingerprint
    from living_island.contract import inspection_v2 as ia

    tick = recording.session.world.tick
    replay = work / "replay.json"
    pack = kwargs["compat"].pack
    display = recording.display
    setup = build_world_setup(kwargs["compat"], display.config, pack_ids=pack.pack_ids)
    bundle = display.bundle(setup, kwargs["compat"].map_rows, kwargs["profiles"])
    replay.write_bytes(bundle.model_dump_json(by_alias=True).encode())
    seal = FinishedRun(
        status="finished",
        run_id=recording.session.world.run_id,
        arm=arm,
        pack_ids=[ia.PackPin(pack_id=pack.pack_id, sha256=pack.pack_hash)],
        residents=[
            ia.Resident(resident_id=actor, profile_id=row.profile_id)
            for actor, row in kwargs["profiles"].items()
        ],
        replay_sha256=fingerprint(replay),
        final_tick=tick,
        audit_sha256=fingerprint(source / "resident.sqlite"),
        packet_sha256=[
            fingerprint(source / "packets" / f"{n}.json")
            for n in range(len(list((source / "packets").glob("*.json"))))
        ],
        content_checks_sha256=None,
    )
    manifest = work / "manifest.json"
    manifest.write_text(seal.model_dump_json(), encoding="utf-8")
    return source, manifest, replay
