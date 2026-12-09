"""LR-02: one model resident in starter-v1 beside two scripted craft companions."""

import json
import sys
from datetime import UTC, datetime
from decimal import Decimal
from types import SimpleNamespace

import pytest

from living_island.agents.llm import provider as p3
from living_island.agents.v2.calls.contracts import digest, json_bytes
from living_island.agents.v2.calls.fake import FakeClock
from living_island.agents.v2.decision.caller import Caller
from living_island.contract.display_v3 import DisplayReplay
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness import starter_resident as lr
from living_island.sim.v2.scenarios.craft.route import MIA
from living_island.sim.v2.scenarios.craft.script import CraftScript
from living_island.world.v2 import protocol as wap
from v2.live_resident_evidence.test_predispatch_evidence import evidence

DAY = "2026-11-25"


@pytest.fixture(scope="module")
def case():
    return lr.StarterCase.load()


def release(case, ledger, max_cny):
    return json_bytes(
        {
            "approval": "synthetic LR-02 test release",
            "wire_evidence": "synthetic dated wire pin",
            "dispatch_on": DAY,
            "dispatch_from": f"{DAY}T00:00:00Z",
            "dispatch_until": f"{DAY}T01:00:00Z",
            "max_cny": max_cny,
            "preflight_sha256": digest(case.preflight("fixture")),
            "ledger_sha256": digest(ledger),
        }
    )


def test_blocked_or_finished_itinerary_waits():
    script = CraftScript({"positions": {"mia": MIA.index(next(s for s in MIA if s.items))}})
    view = wap.Perception.model_construct(actor_id="mia", tick=40, inventory=[])
    request = SimpleNamespace(delivery=SimpleNamespace(perception=view))
    # The itinerary's drop needs held vine. Mia holds none, so she waits in place.
    turn = script.choose(request)
    assert turn.action.kind == "intent" and turn.action.intent.action == "wait"
    assert script.positions["mia"] == MIA.index(next(s for s in MIA if s.items))
    script.positions["mia"] = len(MIA)
    assert script.choose(request).action.intent.action == "wait"


@pytest.mark.parametrize(
    ("hydration", "stamina", "verb"),
    [("good", "good", None), ("low", "good", "drink"), ("good", "critical", "sleep")],
)
def test_waiting_companion_drinks_or_sleeps(case, hydration, stamina, verb):
    profile = case.profiles["mia"]
    companion = lr.ScriptedCompanion(lr.script_policy_config(case.config), profile, 48)
    companion._state = companion._state.model_copy(update={"ordinal": len(MIA)})
    needs = [
        wap.NeedView.model_construct(need_id=name, band=band)
        for name, band in (("hydration", hydration), ("stamina", stamina))
    ]
    view = wap.Perception.model_construct(actor_id="mia", tick=90, inventory=[], needs=needs)
    delivery = SimpleNamespace(actor_id="mia", perception=view)
    request = SimpleNamespace(delivery=delivery, bind=lambda turn: turn)
    proposal = companion.propose(request, "run")
    intent = proposal.submission.action.intent
    assert (intent.action, intent.verb) == (("wait", None) if verb is None else ("act", verb))
    companion.commit(proposal)
    assert companion.checkpoint().ordinal == len(MIA)


def test_fake_pilot_records_replays_and_exports_display(tmp_path, monkeypatch, capsys):
    run = tmp_path / "pilot"

    def unreachable(*args):
        pytest.fail("offline command initialized HTTPS")

    monkeypatch.setattr(p3, "HTTPSByteTransport", unreachable)

    def execute(command, *extra):
        monkeypatch.setattr(sys, "argv", ["starter_resident", command, "--out", str(run), *extra])
        return lr.main()

    assert execute("run", "--through", "12") == 0
    assert json.loads(capsys.readouterr().out) == {"status": "paused", "tick": 12}
    assert execute("replay") == 0
    assert json.loads(capsys.readouterr().out)["provider_calls"] == 0
    files = []
    for name in ("one.json", "two.json"):
        assert execute("display", "--destination", str(tmp_path / name)) == 0
        files.append((tmp_path / name).read_bytes())
    capsys.readouterr()
    assert files[0] == files[1]
    replay = DisplayReplay.model_validate_json(files[0])
    assert replay.replay_schema_version == "display/0.3"
    assert [(r.id, r.control) for r in replay.residents] == [
        ("ella", "model"),
        ("mia", "script"),
        ("ryan", "script"),
    ]
    assert replay.self_reports and {r.resident_id for r in replay.self_reports} == {"ella"}
    spoken = [e for e in replay.events if e.type == "utterance_spoken"]
    assert spoken and {(e.actor_id, e.speech_origin) for e in spoken} == {("ella", "model")}
    assert any(row.archetype_id == "deposit" for row in replay.frames[0].entities)
    # Twelve ticks hold no sleep, so no consolidation or morning call to sample.
    with pytest.raises(SystemExit, match="1"):
        execute("provider-check")
    assert "lacks a sample of" in capsys.readouterr().err


def test_release_is_capped_at_cny_5(case):
    ledger = json_bytes(evidence(DAY, opening="0"))
    lr.PilotAuthority.load(release(case, ledger, "5"), ledger, case.preflight("fixture"))
    with pytest.raises(ValueError, match="LR-02 CNY 5 cap"):
        lr.PilotAuthority.load(release(case, ledger, "5.01"), ledger, case.preflight("fixture"))
    spent = json_bytes(evidence(DAY, opening="0.5"))
    with pytest.raises(ValueError, match="LR-02 CNY 5 cap"):
        lr.PilotAuthority.load(release(case, spent, "4.6"), spent, case.preflight("fixture"))


def test_run_stops_at_the_cap(case, tmp_path):
    ledger = json_bytes(evidence(DAY, opening="0"))
    # One decision attempt at most holds its full peak reserve; allow two first attempts.
    raw = release(case, ledger, "0.3")
    authority = lr.PilotAuthority.load(raw, ledger, case.preflight("fixture"))
    (tmp_path / "checkpoints").mkdir()
    (tmp_path / "release.json").write_bytes(raw)
    (tmp_path / "ledger-base.json").write_bytes(ledger)
    capture = m14.Capture.open(tmp_path, case)
    clock = FakeClock(datetime(2026, 11, 25, tzinfo=UTC))
    transport = case.offline_transport()
    result = capture.run(
        Caller(transport, clock, lambda _: None), through=48, resume=False, authority=authority
    )
    assert result.status == "incomplete" and result.reason == "budget_stop"
    assert result.refusal.reason == "pilot_cap"
    verified = m14.verify(capture)
    ledger_row = m14.publish_ledger(verified)
    held = ledger_row.settled_pico + ledger_row.reserve_pico
    assert 0 < held <= int(Decimal("0.3").scaleb(12))
    claims = [
        k for k in capture.audit.keys(0, capture.audit.cursor()) if k.endswith(".dispatch.json")
    ]
    assert sum(transport.counts.values()) == len(claims)
