"""LR-04: five model residents in starter-v1, memory on and off, under one total cap."""

import json
import sys
import tomllib
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from living_island.agents.llm import provider as p3
from living_island.agents.v2.calls.contracts import LR03_WORDING, digest, json_bytes, read_json
from living_island.agents.v2.calls.fake import FakeClock
from living_island.agents.v2.calls.journal import Journal
from living_island.agents.v2.decision.caller import Caller
from living_island.contract.display_v3 import DisplayReplay
from living_island.persistence.v2.audit import AuditReader, AuditWriter
from living_island.sim.v2.cli import ROOT
from living_island.sim.v2.harness import five_residents as lr04
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness import multi_resident as party
from living_island.world.content import EffectiveConfig
from v2.live_resident_evidence.test_predispatch_evidence import evidence

DAY = "2026-11-25"
RESIDENTS = ("ella", "iris", "mia", "noah", "ryan")


@pytest.fixture(scope="module")
def arms():
    on = lr04.PilotArm.load("on")
    return on, on.other()


def release(case, ledger, max_cny, preflight=None):
    return json_bytes(
        {
            "approval": "synthetic LR-04 test release",
            "wire_evidence": "synthetic dated wire pin",
            "dispatch_on": DAY,
            "dispatch_from": f"{DAY}T00:00:00Z",
            "dispatch_until": f"{DAY}T01:00:00Z",
            "max_cny": max_cny,
            "preflight_sha256": digest(preflight or case.preflight("fixture")),
            "ledger_sha256": digest(ledger),
        }
    )


def test_roster_keeps_the_island_and_adds_two_residents(arms):
    on, off = arms
    default = tomllib.loads((ROOT / "content/worlds/default.toml").read_text("utf-8"))
    old = {row["id"]: row for row in default["residents"]}
    rows = {row.id: row for row in on.config.residents}
    assert sorted(rows) == sorted(RESIDENTS)
    for actor in old:
        assert (rows[actor].name, rows[actor].profile_id, rows[actor].initial_goal) == (
            old[actor]["name"],
            old[actor]["profile_id"],
            old[actor]["initial_goal"],
        )
    assert (rows["noah"].profile_id, rows["iris"].profile_id) == ("maker", "bold")
    # The island apart from residents is the registered default config.
    island = EffectiveConfig.model_validate(on.base.config)
    assert on.config.model_dump(exclude={"residents"}) == island.model_dump(exclude={"residents"})
    assert {r.id: (r.position.x, r.position.y) for r in on.setup.residents} == {
        actor: tuple(row.position) for actor, row in rows.items()
    }
    # Both arms: one preflight, same opening world apart from the run ID, memory differs.
    assert on.preflight("fixture") == off.preflight("fixture")
    pins = read_json(on.preflight("fixture"))["arms"]
    assert (pins["on"]["memory_on"], pins["off"]["memory_on"]) == (True, False)
    assert pins["on"]["live_directory"] != pins["off"]["live_directory"]
    assert on.setup.model_copy(update={"run_id": "x"}) == off.setup.model_copy(
        update={"run_id": "x"}
    )
    assert on.wording is LR03_WORDING


def test_fake_arms_record_replay_and_export_display(tmp_path, monkeypatch, capsys):
    def unreachable(*args):
        pytest.fail("offline command initialized HTTPS")

    monkeypatch.setattr(p3, "HTTPSByteTransport", unreachable)

    def execute(command, arm, out, *extra):
        argv = ["five_residents", command, "--arm", arm, "--out", str(out), *extra]
        monkeypatch.setattr(sys, "argv", argv)
        return lr04.entry()

    for arm in lr04.ARMS:
        out = tmp_path / arm
        assert execute("run", arm, out, "--through", "8") == 0
        assert json.loads(capsys.readouterr().out) == {"status": "paused", "tick": 8}
        assert execute("run", arm, out, "--resume", "--through", "16") == 0
        capsys.readouterr()
        assert execute("replay", arm, out) == 0
        replayed = json.loads(capsys.readouterr().out)
        assert replayed["provider_calls"] == 0 and sorted(replayed["store_sha256"]) == sorted(
            RESIDENTS
        )
        files = []
        for name in ("one.json", "two.json"):
            assert execute("display", arm, out, "--destination", str(tmp_path / arm / name)) == 0
            files.append((tmp_path / arm / name).read_bytes())
        capsys.readouterr()
        assert files[0] == files[1]
        replay = DisplayReplay.model_validate_json(files[0])
        assert replay.replay_schema_version == "display/0.3"
        assert [(r.id, r.control) for r in replay.residents] == [(a, "model") for a in RESIDENTS]
        assert {r.resident_id for r in replay.self_reports} == set(RESIDENTS)
        spoken = [e for e in replay.events if e.type == "utterance_spoken"]
        assert {(e.actor_id, e.speech_origin) for e in spoken} == {(a, "model") for a in RESIDENTS}
        assert len(replay.frames) == 17


def test_release_caps_both_arms_and_the_check_at_cny_20(arms):
    on, off = arms
    assert (lr04.HORIZON, lr04.CAP_PICO) == (288, 20 * 10**12)
    ledger = json_bytes(evidence(DAY, opening="0"))
    lr04.PartyAuthority.load(release(on, ledger, "20"), ledger, on.preflight("fixture"))
    with pytest.raises(ValueError, match="LR-04 cap for both arms and the check"):
        lr04.PartyAuthority.load(release(on, ledger, "20.01"), ledger, on.preflight("fixture"))
    spent = json_bytes(evidence(DAY, opening="0.5"))
    with pytest.raises(ValueError, match="LR-04 cap for both arms and the check"):
        lr04.PartyAuthority.load(release(on, spent, "19.6"), spent, on.preflight("fixture"))
    with pytest.raises(ValueError, match="preflight and ledger pins"):
        other = json_bytes(evidence(DAY, opening="0.1"))
        lr04.PartyAuthority.load(release(off, ledger, "20"), other, off.preflight("fixture"))


def test_second_arm_stops_on_the_first_arms_spend(arms, tmp_path):
    on, off = (replace(case, runs=tmp_path) for case in arms)
    ledger = json_bytes(evidence(DAY, opening="0"))
    # A first decision attempt holds about CNY 0.1 at its peak worst case.
    raw = release(on, ledger, "0.4")
    clock = FakeClock(datetime(2026, 11, 25, tzinfo=UTC))
    outcomes = []
    for case in (on, off):
        authority = lr04.PartyAuthority.load(raw, ledger, case.preflight("fixture"))
        directory = case.live_directory
        (directory / "checkpoints").mkdir(parents=True)
        (directory / "release.json").write_bytes(raw)
        (directory / "ledger-base.json").write_bytes(ledger)
        capture = party.PartyCapture.open(directory, case)
        transport = case.offline_transport()
        result = capture.run(
            Caller(transport, clock, lambda _: None), through=24, resume=False, authority=authority
        )
        assert result.status == "incomplete" and result.reason == "budget_stop"
        assert result.refusal.reason == "pilot_cap"
        ledger_row = party.publish_ledger(party.verify(capture))
        claims = [
            k for k in capture.audit.keys(0, capture.audit.cursor()) if k.endswith(".dispatch.json")
        ]
        assert sum(transport.counts.values()) == len(claims)
        outcomes.append((ledger_row.settled_pico + ledger_row.reserve_pico, len(claims)))
    (first, first_claims), (second, second_claims) = outcomes
    cap = int(Decimal("0.4").scaleb(12))
    assert 0 < first <= cap and first + second <= cap
    # The first arm spent most of the cap, so the second arm admits fewer attempts.
    assert second_claims < first_claims


@pytest.fixture(scope="module")
def samples(arms, tmp_path_factory):
    """A fake memory-on capture long enough to hold every call kind."""
    case = replace(arms[0], runs=tmp_path_factory.mktemp("lr04-runs"))
    directory = case.runs / "fake-on"
    (directory / "checkpoints").mkdir(parents=True)
    preflight = case.preflight(m14.implementation("HEAD", check_sources=False))
    (directory / "preflight.json").write_bytes(preflight)
    capture = party.PartyCapture.open(directory, case)
    caller = Caller(case.offline_transport(), FakeClock(), lambda _: None)
    capture.run(caller, through=60, resume=False, authority=None)
    return case, directory, preflight


class Rejecting:
    """The fake provider, except that it refuses the change-set schema."""

    def __init__(self, inner):
        self.inner = inner

    def exchange(self, body, timeout_ms):
        if json.loads(body)["text"]["format"]["name"] == "consolidation_change_set":
            return p3.TransportResponse(400, b'{"error": {"message": "bad schema"}}', True)
        return self.inner.exchange(body, timeout_ms)


def test_provider_check_spend_counts_against_the_arms(samples):
    case, directory, preflight = samples
    ledger = json_bytes(evidence(DAY, opening="0"))
    raw = release(case, ledger, "20", preflight)
    authority = lr04.PartyAuthority.load(raw, ledger, preflight)
    clock = FakeClock(datetime(2026, 11, 25, tzinfo=UTC))
    transport = case.offline_transport()
    report = lr04.provider_check(
        case,
        directory,
        case.check_directory,
        Caller(transport, clock, lambda _: None),
        (authority, raw, ledger),
    )
    assert report["passed"] and report["budget_stop"] is None and report["mode"] == "paid"
    assert {kind: row["prompt_version"] for kind, row in report["by_kind"].items()} == {
        "decision": "decision/0.5",
        "decision_after_recall": "decision_after_recall/0.5",
        "recall": "recall/0.2",
        "morning": "morning/0.3",
        "consolidation_selection": "consolidation_selection/0.5",
        "consolidation_change_set": "consolidation_change_set/0.6",
    }
    assert sum(transport.counts.values()) == 6
    # The fake reports no usage, so each attempt keeps its worst-case hold. An arm's
    # budget reads the check's capture and counts those holds against the same cap.
    assert case.audits(case.live_directory) == (case.check_directory / "resident.sqlite",)
    writer = AuditWriter(case.runs / "arm-audit.sqlite")
    budget = case.budget(authority, AuditReader(writer.path), Journal(writer.keep, writer.create))
    assert len(budget.sibling) == 6 and report["reserve_pico_cny"] == sum(
        row.held_pico_cny for row in budget.sibling
    )
    with pytest.raises(ValueError, match="LR-04 cap"):
        evidence_after = (case.check_directory / "sanitized-evidence.json").read_bytes()
        lr04.PartyAuthority.load(
            release(case, evidence_after, "20", preflight), evidence_after, preflight
        )


def test_provider_check_fails_when_a_wire_is_rejected(samples, tmp_path, monkeypatch, capsys):
    case, directory, _ = samples
    fake = lr04.PilotArm.offline_transport
    monkeypatch.setattr(lr04.PilotArm, "offline_transport", lambda self: Rejecting(fake(self)))
    monkeypatch.setattr(lr04.PilotArm, "load", classmethod(lambda cls, arm: case))
    out = tmp_path / "check"
    argv = ["five_residents", "provider-check", "--samples", str(directory), "--out", str(out)]
    monkeypatch.setattr(sys, "argv", argv)
    assert lr04.entry() == 1
    report = json.loads(capsys.readouterr().out)
    assert report["passed"] is False
    assert report["by_kind"]["consolidation_change_set"]["parsed"] is False
    assert report["by_kind"]["consolidation_change_set"]["statuses"] == [400]
    assert all(
        row["parsed"]
        for kind, row in report["by_kind"].items()
        if kind != "consolidation_change_set"
    )
