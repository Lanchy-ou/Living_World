"""LR-03 wording: the new versions render the approved text, the P3.5 set stays as it was."""

import json
from pathlib import Path

import pytest

from living_island.agents.v2.calls.contracts import (
    INSTRUCTIONS,
    LR03_WORDING,
    P35_WORDING,
    ActStep,
    Contract,
    prompt_version_for,
    wording_for,
)
from living_island.world.v2.protocol import EnabledVerb, VerbParameter

STRIKE = EnabledVerb(id="strike", target_kinds=("entity",), params=())
SLEEP = EnabledVerb(
    id="sleep", target_kinds=(), params=(VerbParameter(name="duration_ticks", min=6, max=54),)
)


def _act(**intent):
    shape = {
        "action": "act",
        "verb": "strike",
        "target": {"kind": "entity", "id": "e:flint"},
        "instruments": [{"kind": "item", "id": "e:stone"}],
        "inputs": [],
        "params": {},
        "reason": "Flint may split",
    } | intent
    return {"step": "act", "action": {"kind": "intent", "intent": shape}, "utterance": None}


def test_published_versions_keep_their_instructions_and_schemas():
    for kind, text in INSTRUCTIONS.items():
        old = Contract(kind, (STRIKE,))
        assert old.instructions == text and old.prompt_version == prompt_version_for(kind)
        assert Contract(kind, (STRIKE,), P35_WORDING, ("splits",)).schema == old.schema
    assert prompt_version_for("decision") == "decision/0.4"
    assert prompt_version_for("consolidation_change_set") == "consolidation_change_set/0.5"


def test_lr03_versions_and_recorded_lookup():
    assert {
        kind: LR03_WORDING.prompt_version(kind)
        for kind in ("decision", "decision_after_recall", "consolidation_change_set")
    } == {
        "decision": "decision/0.5",
        "decision_after_recall": "decision_after_recall/0.5",
        "consolidation_change_set": "consolidation_change_set/0.6",
    }
    decision = Contract("decision", (STRIKE,), LR03_WORDING).instructions
    assert "Copy target ids exactly as shown under In sight or Carrying." in decision
    assert "If an action shows no effect, change something before repeating it." in decision
    assert decision.startswith(INSTRUCTIONS["decision"].split(" You may first")[0])
    assert (
        "phenomenon IDs" in Contract("consolidation_change_set", wording=LR03_WORDING).instructions
    )
    # Shared versions resolve to the P3.5 set, whose instructions are the same.
    assert wording_for("recall", "recall/0.2") is P35_WORDING
    assert wording_for("decision", "decision/0.5") is LR03_WORDING
    with pytest.raises(ValueError, match="unknown prompt version"):
        wording_for("decision", "decision/0.9")


def test_change_set_0_6_schema_lists_enabled_verbs_and_phenomena():
    contract = Contract(
        "consolidation_change_set", (STRIKE, SLEEP), LR03_WORDING, ("splits", "smokes")
    )
    hypothesis = json.loads(contract.schema)["$defs"]["SkillHypothesis"]["properties"]
    assert hypothesis["verb"]["enum"] == ["sleep", "strike"]
    assert hypothesis["expected"]["items"]["enum"] == ["smokes", "splits"]

    def skill(verb, expected):
        hypothesis = {"verb": verb, "expected": expected, "target": None}
        content = {"hypothesis": hypothesis, "status": "active"}
        return {"op": "add", "record": {"kind": "skill", "content": content}}

    assert not contract.off_vocabulary(skill("strike", ["splits"]))
    assert contract.off_vocabulary(skill("strike", ["flint splits"]))
    assert contract.off_vocabulary(skill("knap", ["splits"]))
    assert contract.off_vocabulary(skill("strike", "splits"))
    # Other operations, and the 0.5 contract, keep MF's own verdicts.
    assert not contract.off_vocabulary({"op": "add", "record": {"kind": "episodic"}})
    assert not Contract("consolidation_change_set").off_vocabulary(skill("knap", ["x"]))


def test_prefix_0_2_adds_kernel_actions_and_pins_the_set(audit):
    from living_island.agents.v2.calls.guard import Call
    from living_island.agents.v2.context.prefix import (
        KERNEL_ACTIONS,
        ResidentIdentity,
        VerbDescription,
        open_prefix,
    )
    from living_island.agents.v2.context.state import CurrentState
    from living_island.memory.v2.profiles import SelectedProfile
    from living_island.memory.v2.store import MemoryStore

    profile = SelectedProfile.load(
        Path(__file__).parents[1] / "memory_store" / "fixtures" / "synthetic_min.json"
    )
    store = MemoryStore("ella")

    def opened(wording):
        return open_prefix(
            call=Call(call_id="c", period_id="p:ella:1", resident_id="ella", tick=0),
            identity=ResidentIdentity("Ella", profile),
            verbs=(VerbDescription(STRIKE, "Hit something with a held tool."),),
            traits=profile.document.traits,
            view=store.snapshot.resident(memory_on=True),
            store_version=store.snapshot.version,
            memory_on=True,
            waking=CurrentState((), 0),
            journal=audit,
            select=lambda _: None,
            wording=wording,
        )

    old, new = opened(P35_WORDING), opened(LR03_WORDING)
    assert old.fixed[0].text == "strike: Hit something with a held tool."
    assert old.wording is P35_WORDING and new.wording is LR03_WORDING
    assert new.fixed[0].source.version == "prefix/0.2"
    lines = new.fixed[0].text.splitlines()
    assert lines[: len(KERNEL_ACTIONS)] == list(KERNEL_ACTIONS)
    assert lines[-1] == "strike: Hit something with a held tool."
    assert {line.split(":")[0] for line in lines[1:8]} == {
        "move_to",
        "pick_up",
        "drop",
        "give",
        "inspect",
        "contribute",
        "wait",
    }


def _view(packet):
    return packet(
        tick=5,
        own_position={"x": 3, "y": 3},
        inventory=[
            {
                "entity_id": "e:fruit",
                "archetype_id": "fruit",
                "material_id": None,
                "descriptors": [],
                "quantity": 2,
            },
            {
                "entity_id": "e:stone",
                "archetype_id": "stone",
                "material_id": "stone",
                "descriptors": [],
                "quantity": 1,
            },
        ],
        visible_entities=[
            {
                "entity_id": "fruit_04",
                "kind": "feature",
                "archetype_id": "fruit_tree",
                "material_id": None,
                "descriptors": [{"property_id": "fruit_amount", "value": "few"}],
                "position": {"x": 4, "y": 3},
                "quantity": None,
                "observable_signs": [],
            },
            {
                "entity_id": "e:grass",
                "kind": "item",
                "archetype_id": "grass_tuft",
                "material_id": "grass",
                "descriptors": [],
                "position": {"x": 3, "y": 3},
                "quantity": 1,
                "observable_signs": [],
            },
            {
                "entity_id": "e:vine",
                "kind": "item",
                "archetype_id": "vine",
                "material_id": "vine",
                "descriptors": [],
                "position": {"x": 5, "y": 1},
                "quantity": 1,
                "observable_signs": [],
            },
        ],
        explored_static_tiles=[
            {"position": {"x": x, "y": y}, "terrain": terrain}
            for (x, y), terrain in {
                (3, 3): "grass",
                (4, 3): "fruit_tree",
                (5, 3): "spring",
                (3, 4): "cave",
                (4, 4): "damp_moss",
                (5, 4): "fruit_tree",
            }.items()
        ],
    )


def test_state_0_2_names_ids_first_with_distance_and_counts_carried_things(packet):
    from living_island.agents.v2.context.state import render_current_state

    view = _view(packet)

    def texts(wording):
        state = render_current_state(
            view, reasons=("start",), time_of_day="morning", wording=wording
        )
        return {part.source.id.rsplit("/", 1)[1]: part for part in state.parts}

    old, new = texts(P35_WORDING), texts(LR03_WORDING)
    assert old["sight"].text.splitlines()[-1] == (
        "feature fruit_04 (fruit_tree, fruit_amount few) at (4,3)"
    )
    # WAP orders visible entities by id.
    assert new["sight"].text.splitlines() == [
        "In sight: e:grass: item (grass_tuft, grass) at (3,3), here, quantity 1",
        "e:vine: item (vine, vine) at (5,1), 4 steps away, quantity 1",
        "fruit_04: feature (fruit_tree, fruit_amount few) at (4,3), next to you",
    ]
    assert old["inventory"].text.startswith("Carrying: e:fruit (fruit), quantity 2")
    assert new["inventory"].text.splitlines() == [
        "Carrying 3 things:",
        "e:fruit (fruit), quantity 2",
        "e:stone (stone, stone), quantity 1",
    ]
    assert {old[k].source.version for k in ("sight", "inventory", "body")} == {"state/0.1"}
    assert {new[k].source.version for k in ("sight", "inventory", "body")} == {"state/0.2"}
    assert (old["map"].source.version, new["map"].source.version) == (
        "state-map/0.3",
        "state-map/0.4",
    )
    assert "Explored fruit tree tiles" not in old["map"].text
    assert new["map"].text.splitlines()[-3:] == [
        "Explored fruit tree tiles: (4,3), (5,4)",
        "Explored cave tiles: (3,4)",
        "Explored damp moss tiles: (4,4)",
    ]
    assert old["map"].text == new["map"].text.rsplit("\nExplored fruit tree tiles", 1)[0]


def test_day_log_0_2_compacts_own_response_and_locates_own_perceptions(packet, audit):
    from living_island.agents.v2.context.day_log import DayLog
    from living_island.agents.v2.context.delivery import FeedbackSource, FilteredDelivery
    from living_island.world.v2.protocol import BoundaryDelivery
    from v2.working_context.test_day_log import _feedback, _report

    intent = "ella:t000004:a"
    target = {
        "kind": "entity",
        "id": "fruit_04",
        "archetype_id": "fruit_tree",
        "material_id": None,
        "descriptors": [],
    }
    delivered = _view(packet).model_dump(mode="json")
    delivered["perception"] |= {
        "action_feedback": [_feedback(intent, start_target=target, phenomena=["picks_fruit"])],
        "inventory": [],
    }
    delivered["reports"] = [
        _report("action_ended", intent),
        _report("need_band_changed", "satiety", band="low"),
    ]
    raw = json.dumps(
        _act(reason="Fruit is close")
        | {
            "intention": {"set": "Eat, then drink."},
            "utterance": {
                "addressee_id": None,
                "speech_act": "statement",
                "text": "Hello!",
                "terms": None,
                "in_reply_to": None,
            },
            "mute": ["body"],
            "cite": ["d:p:ella:1:1"],
        }
    )
    output = ActStep.model_validate(json.loads(raw))
    words = {"picks_fruit": "A fruit comes off."}
    logs = {}
    for wording in (P35_WORDING, LR03_WORDING):
        log = DayLog("p:ella:1", audit, phenomena=words, wording=wording)
        delivery = FilteredDelivery(
            BoundaryDelivery.model_validate(delivered), {intent: FeedbackSource("gather", 0)}
        )
        entries = {entry.type: entry for entry in log.deliver(delivery)}
        entries["own_response"] = log.response(5, "ella:t000005", raw, output)
        logs[wording.day_log] = entries
    old, new = logs["day-log/0.1"], logs["day-log/0.2"]
    assert old["own_response"].text == raw
    assert new["own_response"].text == (
        "You chose: strike e:flint with e:stone. Reason: Fruit is close. "
        'Intention: set "Eat, then drink.". You said to everyone: "Hello!"'
    )
    assert old["action_result"].text == (
        "Your gather ended: done at fruit_04 fruit_tree. A fruit comes off."
    )
    assert new["action_result"].text == (
        "Your gather ended: done at fruit_04 fruit_tree at 4,3. A fruit comes off. (you at 3,3)"
    )
    assert {"place:4,3", "place:3,3"} <= set(new["action_result"].about)
    assert not any(key.startswith("place:") for key in old["action_result"].about)
    assert new["action_result"].member_paths[-2:] == (
        "perception.visible_entities[2]",
        "perception.own_position",
    )
    assert new["body_change"].text == "You feel satiety: low. (you at 3,3)"
    assert new["body_change"].about == ("need:satiety", "place:3,3")
    assert old["body_change"].about == ("need:satiety",)
    # Sightings already show their own place and stay as they were.
    assert new["observation"].text == old["observation"].text


@pytest.mark.parametrize(
    ("turn", "words"),
    [
        (
            {"action": {"kind": "continue"}, "intention": {"clear": True}},
            "You chose: continue the running action. Intention: cleared.",
        ),
        (
            _act(
                action="pick_up",
                verb=None,
                target={"kind": "tile", "position": {"x": 2, "y": 7}},
                instruments=[],
                params={"archetype_id": "fruit", "quantity": 1},
                reason=None,
            ),
            "You chose: pick_up (2,7), archetype_id fruit, quantity 1.",
        ),
        (
            _act(
                action="give",
                verb=None,
                target={"kind": "resident", "id": "mia"},
                instruments=[],
                params={"item": {"kind": "held", "archetype_id": "fruit"}, "quantity": 1},
                reason="She is hungry!",
            ),
            "You chose: give mia, item held fruit, quantity 1. Reason: She is hungry!",
        ),
        (
            _act(
                verb="sleep",
                target=None,
                instruments=[],
                inputs=[{"item": {"kind": "item", "id": "e:mat"}, "quantity": 1}],
                params={"duration_ticks": 12},
                reason=None,
            ),
            "You chose: sleep using 1 × e:mat, duration_ticks 12.",
        ),
    ],
)
def test_compact_response_words(turn, words):
    from living_island.agents.v2.context.day_log import compact_response

    base = {"step": "act", "utterance": None, "intention": None, "mute": [], "cite": []}
    assert compact_response(ActStep.model_validate(base | turn)) == words
