"""LR-03 F1 and F2: change set 0.6 vocabulary verdicts, skill evidence and place witnesses."""

import json

from living_island.agents.v2.calls.contracts import LR03_WORDING, P35_WORDING, Contract
from living_island.agents.v2.calls.guard import Part, Ref
from living_island.agents.v2.context.delivery import FeedbackSource, FilteredDelivery
from living_island.agents.v2.context.prefix import FrozenPrefix
from living_island.memory.v2.store import MemoryStore
from living_island.sim.v2.harness.consolidation import PeriodCoordinator
from living_island.world.v2.protocol import EnabledVerb, Intent
from v2.consolidation.conftest import journal, sleeping
from v2.mechanical_memory.mechanical_skill_support import add_skill

STRIKE = EnabledVerb(id="strike", target_kinds=("entity",), params=())
WORDS = {"splits": "It splits into pieces.", "nothing_happens": "Nothing happens."}
DAMP = [
    {"property_id": "dry", "value": "damp"},
    {"property_id": "hardness", "value": "hard"},
]


def _view(identity, archetype, material, role=None):
    view = {
        "archetype_id": archetype,
        "material_id": material,
        "descriptors": DAMP,
    }
    if role is None:
        return view | {"id": identity, "kind": "entity"}
    return view | {"entity_id": identity, "quantity": 1, "role": role}


def _strike(packet, tick, intent_id, *, position=(38, 31), phenomena=("splits",)):
    """LR-02 tick 60: Ella strikes a held flint nodule with a held stone at (38,31)."""
    feedback = {
        "intent_id": intent_id,
        "status": "done",
        "failure_code": None,
        "stop_reason": None,
        "inspected": None,
        "start_target": _view("e:0ea1c0d16d02f272", "flint_nodule", "flint"),
        "items_used": [
            _view("e:0ea1c0d16d02f272", "flint_nodule", "flint", "target"),
            _view("e:60e7e2c7e6e8fe8d", "stone", "stone", "instrument"),
        ],
        "phenomena": list(phenomena),
    }
    report = dict(
        kind="action_ended", subject_id=intent_id, band=None, threshold_id=None, addressed=None
    )
    x, y = position
    return FilteredDelivery(
        packet(
            tick=tick,
            own_position={"x": x, "y": y},
            action_feedback=[feedback],
            reports=[report],
        ),
        {intent_id: FeedbackSource("strike", 0)},
    )


def _intent(intent_id):
    return Intent(
        actor_id="ella",
        turn_id=intent_id[:-2],
        intent_id=intent_id,
        action="act",
        verb="strike",
        target={"kind": "entity", "id": "e:0ea1c0d16d02f272"},
        instruments=[{"kind": "item", "id": "e:60e7e2c7e6e8fe8d"}],
        inputs=[],
        params={},
        reason=None,
    )


def _look(archetype, material):
    return {"archetype_id": archetype, "material_id": material, "descriptors": []}


KNAP = {
    "verb": "strike",
    "target": _look("flint_nodule", "flint"),
    "instruments": [_look("stone", "stone")],
    "inputs": [],
    "circumstances": None,
    "expected": ["splits"],
}


def test_f1_a_schema_valid_skill_counts_lr02_knap_feedback_as_matched(packet, audit):
    from living_island.agents.v2.context.day_log import DayLog
    from living_island.memory.v2.mechanical import MechanicalWriter
    from living_island.sim.v2.harness.agreement_facts import mechanical_delivery

    contract = Contract("consolidation_change_set", (STRIKE,), LR03_WORDING, tuple(WORDS))
    prose = dict(KNAP, expected=["flint splits"])  # LR-02 m:ella:137 wrote prose.

    def op(hypothesis):
        content = {"hypothesis": hypothesis, "status": "active"}
        return {"op": "add", "record": {"kind": "skill", "content": content}}

    assert not contract.off_vocabulary(op(KNAP)) and contract.off_vocabulary(op(prose))
    store = MemoryStore("ella")
    fitting, worded = add_skill(store, "active", KNAP), add_skill(store, "active", prose)
    writer = MechanicalWriter(store)
    log = DayLog("p:ella:1", audit, phenomena=WORDS, wording=LR03_WORDING)
    for tick in (60, 62):
        intent_id = f"ella:t{tick - 2:06d}:a"
        delivery = _strike(packet, tick, intent_id)
        writer.deliver(
            mechanical_delivery(delivery, log.deliver(delivery), {intent_id: _intent(intent_id)})
        )
    evidence = {
        record.id: record.content.evidence.model_dump(exclude_defaults=True)
        for record in store.snapshot.records()
    }
    assert evidence[fitting] == {"attempts": 2, "matched_expected": 2, "last_attempt_tick": 62}
    assert evidence[worded] == {"attempts": 2, "other_outcomes": 2, "last_attempt_tick": 62}


def test_f2_own_results_witness_their_place_from_day_log_0_2(packet, audit):
    from living_island.agents.v2.context.day_log import DayLog
    from living_island.memory.v2.provenance import PerceptionEntry, SentInput, bind_sources
    from living_island.memory.v2.records import Belief, Episodic, Observed

    remember = Episodic(participants=[], place={"x": 38, "y": 31})
    tree = Belief.model_validate(
        {"subject": {"kind": "place", "ref": "38,31"}, "stance": "stable", "topics": []}
    )
    errors = {}
    for wording in (P35_WORDING, LR03_WORDING):
        log = DayLog("p:ella:1", audit, phenomena=WORDS, wording=wording)
        (entry,) = log.deliver(_strike(packet, 60, "ella:t000058:a"))
        sent = SentInput(
            "ella",
            "call",
            entries=(
                PerceptionEntry(
                    owner_id="ella",
                    id=entry.id,
                    delivery_id=entry.delivery_id,
                    member_paths=entry.member_paths,
                    type="action_result",
                    about=frozenset(entry.about),
                ),
            ),
        )
        sources = [Observed(entry_id=entry.id)]
        errors[wording.day_log] = [
            bind_sources(sources, content, sent, {}, {}).provenance_error
            for content in (remember, tree)
        ]
    assert errors == {"day-log/0.1": [True, True], "day-log/0.2": [False, False]}


def _coordinator(files, wording):
    verbs = Part("prefix", Ref(kind="template", id="verbs", version=wording.prefix), "strike: Hit.")
    return PeriodCoordinator(
        MemoryStore("ella"),
        journal(files),
        FrozenPrefix("p:ella:1", (STRIKE,), (verbs,), (), None),
        phenomena=WORDS,
        wording=wording,
    )


def test_change_set_0_6_gives_an_off_vocabulary_skill_its_own_format_verdict(packet, fake_exchange):
    def skill(op_id, ref, hypothesis):
        record = {
            "kind": "skill",
            "gist": "Strike flint with a stone.",
            "content": {"hypothesis": hypothesis, "status": "active"},
            "sources": [{"kind": "observed", "entry_id": "d:p:ella:1:1"}],
            "confidence": 2,
        }
        return {"op": "add", "op_id": op_id, "ref": ref, "record": record}

    change_set = {
        "ops": [
            skill("ids", "new:1", KNAP),
            skill("prose", "new:2", dict(KNAP, expected=["flint splits"])),
            skill("verb", "new:3", dict(KNAP, verb="knap")),
        ]
    }
    verdicts = {}
    for wording in (P35_WORDING, LR03_WORDING):
        files = {}
        coordinator = _coordinator(files, wording)
        intent_id = "ella:t000058:a"
        coordinator.deliver(_strike(packet, 60, intent_id), intents={intent_id: _intent(intent_id)})
        delivery, intents = sleeping(packet)
        coordinator.deliver(delivery, intents=intents)
        flow = coordinator.workflow
        clock, transport = fake_exchange(['{"read":[]}', json.dumps(change_set)])
        while flow.state.stage != "ready":
            flow.advance(transport, clock)
        sent = json.loads(transport.dispatches[-1])
        schema = sent["text"]["format"]["schema"]["$defs"]["SkillHypothesis"]["properties"]
        assert ("enum" in schema["verb"]) == (wording is LR03_WORDING)
        result = coordinator.deliver(FilteredDelivery(packet(tick=136)))
        verdicts[wording.change_set] = {v.op_id: v.reason for v in result.record.verdicts}
    assert verdicts["0.5"] == {"ids": None, "prose": None, "verb": None}
    assert verdicts["0.6"] == {"ids": None, "prose": "format", "verb": "format"}
