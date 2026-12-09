"""Project public speech settlements, including replies during a running action."""

from dataclasses import replace

from living_island.agents.v2.calls.contracts import ActStep
from living_island.sim.v2.harness.display import Display
from living_island.sim.v2.harness.live_resident import Case
from living_island.world.v2 import protocol as wap
from living_island.world.v2.engine import initialize
from v2.display.test_export import EXAMPLE, as_display_v2
from v2.inspection_export.short_capture import start

DIALOGUE = EXAMPLE.with_name("dialogue.json")


def conversation(work):
    # Use the real loop's record shape with scripted acts and fallback dispositions.
    recording, _, _ = start(work / "seed")
    assert recording.advance()
    template = recording.session.records[-1]
    case = Case.load()
    tile = case.setup.residents[0].position
    setup = case.setup.model_copy(
        update={
            "run_id": "dialogue-fixture",
            "residents": tuple(
                r.model_copy(
                    update={"position": wap.Coord(x=tile.x + int(r.id == "ryan"), y=tile.y)}
                )
                for r in case.setup.residents
            ),
        }
    )
    world = initialize(case.bound.pack, setup)
    timing = world.pack.timing
    world.pack = replace(
        world.pack, timing=replace(timing, durations={**timing.durations, "wait": 3})
    )
    display = Display(case.config, {"ryan"})
    display.frame(world)
    canteen = case.config.canteen.unique_item_id
    terms = dict(
        promisor_id="ryan",
        promisee_id="ella",
        due_tick=None,
        what=dict(kind="give_item", item=dict(archetype_id="canteen", quantity=1)),
    )

    def speech(act, to, text="", *, reply=None):
        return dict(
            speech_act=act,
            addressee_id=to,
            text=text,
            in_reply_to=reply,
            terms=terms if act == "propose" else None,
        )

    def turn(actor, utterance=None, action="wait", reason=None):
        turn_id = f"{actor}:t{world.state.turn_ordinals[actor]:06d}"
        intent = dict(
            action=action,
            verb=None,
            target=None,
            instruments=[],
            inputs=[],
            params={},
            reason=reason,
            actor_id=actor,
            turn_id=turn_id,
            intent_id=turn_id + ":a",
        )
        if action == "give":
            intent.update(
                target=dict(kind="resident", id="ella"),
                params=dict(item=dict(kind="item", id=canteen), quantity=1),
            )
        return wap.TurnSubmission.model_validate(
            dict(
                schema_version="wap/0.1",
                actor_id=actor,
                turn_id=turn_id,
                observed_tick=world.tick,
                action=dict(kind="continue")
                if action == "continue"
                else dict(kind="intent", intent=intent),
                utterance=utterance,
            )
        )

    def settle(*turns, origin="model", intention=None):
        decisions = []
        for sub in turns:
            if sub.actor_id != "ryan":
                continue
            action = sub.action.model_dump()
            if sub.action.kind == "intent":
                for key in ("actor_id", "turn_id", "intent_id"):
                    del action["intent"][key]
            output = ActStep.model_validate(
                dict(
                    step="act",
                    action=action,
                    utterance=sub.utterance,
                    cite=["private-fragment-id"],
                    mute=[],
                    intention=intention,
                )
            )
            decisions.append(
                template.model_copy(
                    update=dict(
                        submission=sub,
                        tick=world.tick,
                        turn_id=sub.turn_id,
                        origin=origin,
                        call_ids=(sub.turn_id + ":decision",),
                        output=output if origin == "model" else None,
                    )
                )
            )
        result = world.step(
            turns,
            acknowledged={a: p.delivery_id for a, p in world.state.pending_deliveries.items()},
        )
        display.settlement(b"".join(map(wap.encode_event_line, result.events)), turns, decisions)
        display.frame(world)
        return result.events

    first = settle(
        turn("ella", speech("propose", "ryan")),
        turn("ryan", speech("statement", None), "wait", reason="The bottle is here."),
        intention={"set": "Fetch water."},
    )
    proposal = next(
        e.event_id for e in first if e.type == "utterance_spoken" and e.actor_id == "ella"
    )
    assert (
        len(
            [
                e
                for e in first
                if e.type == "utterance_heard" and e.payload["utterance_id"] == proposal
            ]
        )
        == 2
    )
    accepted = settle(
        turn("ryan", speech("accept", "ella", "好。", reply=proposal), "continue"),
        intention={"clear": True},
    )
    assert (
        next(e for e in accepted if e.type == "agreement_accepted").payload["proposal_id"]
        == proposal
    )
    assert next(e for e in accepted if e.type == "utterance_spoken").intent_id is None
    assert display.frames[-1].residents[-1].canteen_servings is not None
    settle(turn("ryan", action="give"))
    assert display.frames[-1].residents[-1].canteen_servings is None
    assert display.frames[-1].residents[0].canteen_servings is not None
    other = settle(turn("ella", speech("propose", "ryan", "Another request")))
    second = next(e.event_id for e in other if e.type == "utterance_spoken")
    settle(turn("ryan", speech("refuse", "ella", reply=second)), origin="fallback")
    return display.bundle(setup, case.bound.map_rows, case.profiles)


def test_dialogue_fixture(tmp_path):
    replay = conversation(tmp_path)
    data = replay.model_dump_json(by_alias=True).encode()
    assert as_display_v2(data) == DIALOGUE.read_bytes()
    assert b"private-fragment-id" not in data
    assert len(replay.self_reports) == 2
    assert [
        e.speech_origin
        for e in replay.events
        if e.type == "utterance_spoken" and e.actor_id == "ryan"
    ] == ["model", "model", "fallback"]
