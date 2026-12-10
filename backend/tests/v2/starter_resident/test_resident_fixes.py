"""LR-03: the offline case with the new wording and companions that forage when hungry."""

import json
import sys
from types import SimpleNamespace

import pytest

from living_island.agents.llm import provider as p3
from living_island.agents.v2.calls.contracts import LR03_WORDING, P35_WORDING, read_json
from living_island.sim.v2.compat.policy_host import PolicyHost, _Proposal
from living_island.sim.v2.harness import resident_fixes as lr03
from living_island.sim.v2.harness import starter_resident as lr02
from living_island.sim.v2.scenarios.craft.route import MIA
from living_island.world.v2 import protocol as wap


@pytest.fixture(scope="module")
def case():
    return lr03.ResidentFixCase.load()


def _request(satiety, hydration="good"):
    needs = [
        wap.NeedView.model_construct(need_id="satiety", band=satiety),
        wap.NeedView.model_construct(need_id="hydration", band=hydration),
    ]
    view = wap.Perception.model_construct(actor_id="mia", tick=90, inventory=[], needs=needs)
    delivery = SimpleNamespace(actor_id="mia", perception=view)
    return SimpleNamespace(delivery=delivery, bind=lambda turn: turn)


@pytest.mark.parametrize("satiety", ["low", "critical"])
def test_hungry_waiting_companion_takes_a_rule_turn_and_keeps_its_itinerary(
    case, monkeypatch, satiety
):
    policy = lr02.script_policy_config(case.config)
    calls = []

    def rule_turn(self, request, run_id, *, fallback=False):
        calls.append(run_id)
        decision = SimpleNamespace(
            trace=SimpleNamespace(record=SimpleNamespace(tick=90)), state=None
        )
        return _Proposal(request.bind("rule turn"), decision, None, ())

    monkeypatch.setattr(PolicyHost, "propose", rule_turn)
    forager = case.companion_host(policy, case.profiles["mia"], 48, None)
    assert isinstance(forager, lr03.ForagingCompanion)
    forager._state = forager._state.model_copy(update={"ordinal": len(MIA)})
    proposal = forager.propose(_request(satiety), "run")
    assert proposal.submission == "rule turn" and calls == ["run"]
    forager.commit(proposal)
    # The policy's commit ran (it records its decision tick); the itinerary did not move.
    state = forager.checkpoint()
    assert (state.ordinal, state.last_decision_tick) == (len(MIA), 90)

    # LR-02's companion keeps resting when hungry.
    scripted = lr02.ScriptedCompanion(policy, case.profiles["mia"], 48)
    scripted._state = scripted._state.model_copy(update={"ordinal": len(MIA)})
    intent = scripted.propose(_request(satiety), "run").submission.action.intent
    assert (intent.action, intent.verb) == ("act", "rest") and calls == ["run"]


@pytest.mark.parametrize(("hydration", "verb"), [("good", "rest"), ("low", "drink")])
def test_fed_waiting_companion_keeps_the_lr02_reflex(case, monkeypatch, hydration, verb):
    monkeypatch.setattr(PolicyHost, "propose", lambda *args, **kwargs: pytest.fail("rule turn"))
    forager = case.companion_host(
        lr02.script_policy_config(case.config), case.profiles["mia"], 48, None
    )
    forager._state = forager._state.model_copy(update={"ordinal": len(MIA)})
    proposal = forager.propose(_request("moderate", hydration), "run")
    intent = proposal.submission.action.intent
    assert (intent.action, intent.verb) == ("act", verb)
    forager.commit(proposal)
    assert forager.checkpoint().ordinal == len(MIA)


def test_lr03_case_pins_its_own_wording_and_has_no_paid_release(case):
    lr02_case = lr02.StarterCase.load()
    assert (lr02_case.wording, case.wording) == (P35_WORDING, LR03_WORDING)
    assert (case.run_id, case.horizon, case.task) == ("lr03-starter-ella", 5 * 144, "LR-03")
    assert case.setup.run_id == case.manifest.run_id == "lr03-starter-ella"
    preflight = read_json(case.preflight("fixture"))
    old = read_json(lr02_case.preflight("fixture"))
    assert preflight["wires"]["decision"]["prompt_version"] == "decision/0.5"
    assert old["wires"]["decision"]["prompt_version"] == "decision/0.4"
    assert preflight["wires"]["recall"] == old["wires"]["recall"]
    assert (preflight["through"], old["through"]) == (720, 432)
    with pytest.raises(ValueError, match="offline only"):
        case.authority(b"", b"", b"")


def test_lr03_fake_case_records_and_replays_without_a_provider(tmp_path, monkeypatch, capsys):
    run = tmp_path / "lr03"
    monkeypatch.setattr(p3, "HTTPSByteTransport", lambda *args: pytest.fail("HTTPS"))

    def execute(command, *extra):
        monkeypatch.setattr(sys, "argv", ["resident_fixes", command, "--out", str(run), *extra])
        return lr03.main()

    assert execute("run", "--through", "12") == 0
    assert json.loads(capsys.readouterr().out) == {"status": "paused", "tick": 12}
    assert execute("replay") == 0
    assert json.loads(capsys.readouterr().out)["provider_calls"] == 0
