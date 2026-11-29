"""Extract projections from the frozen v1 coordinator and engine."""

from collections.abc import Callable, Iterable
from functools import partial

from living_island.agents.rule_based import RuleBasedPolicy
from living_island.agents.runtime import Runtime
from living_island.agents.types import (
    DecisionRecord,
    OwnProfile,
    ResidentRuntimeState,
    RuleParams,
    RuleStateV0_1,
)
from living_island.contract.save import AgentStateSection, DeliveryCursor, SavePackage
from living_island.sim.boundary import BoundaryLoop
from living_island.sim.runner import _runtime_roster
from living_island.sim.v2.compat.policy_config import script_policy_config
from living_island.sim.v2.compat.script_cases import FixturePolicy, ScriptCase, all_cases
from living_island.world.content import WorldContent
from living_island.world.engine import Engine
from living_island.world.facts import (
    ActionFailedPayload,
    ActionInterruptedPayload,
    ActionStartedPayload,
    ActionSucceededPayload,
    UtteranceSpokenPayload,
)
from living_island.world.ports import WorldTickCommit, create_engine
from living_island.world.protocol import DeferredDecisionTriggers

from .projection import (
    Canteen,
    Corpse,
    Decision,
    Frame,
    GroundFruit,
    Intent,
    Outcome,
    Position,
    RequestTerms,
    Resident,
    Tree,
    Utterance,
    Values,
)


def _position(value: object) -> Position:
    return Position.model_validate(value, from_attributes=True)


class V1Extractor:
    """Join terminal events to their starts and actual v1 decisions."""

    def __init__(self) -> None:
        self.frames: list[Frame] = []
        self._starts: dict[str, int] = {}

    def append(
        self, commit: WorldTickCommit, decisions: list[DecisionRecord] | None = None
    ) -> None:
        world = commit.snapshot
        canteen = world.unique_canteen
        utterances: list[Utterance] = []
        outcomes: list[Outcome] = []
        for active in world.active_actions:
            self._starts[active.intent.intent_id] = active.tick_started
        for event in commit.events:
            payload = event.payload
            if isinstance(payload, ActionStartedPayload):
                assert event.intent_id is not None
                # Events are allocated for the ending boundary of the interval.
                self._starts[event.intent_id] = event.tick - 1
            elif isinstance(payload, UtteranceSpokenPayload):
                assert event.actor_id is not None
                utterances.append(
                    Utterance(
                        tick=event.tick,
                        speaker=event.actor_id,
                        addressee=payload.addressee_id,
                        act=payload.speech_act,
                        text=payload.text,
                        request=(
                            RequestTerms.model_validate(payload.request, from_attributes=True)
                            if payload.request
                            else None
                        ),
                    )
                )
            elif isinstance(
                payload, (ActionSucceededPayload, ActionFailedPayload, ActionInterruptedPayload)
            ):
                assert event.actor_id is not None and event.intent_id is not None
                if isinstance(payload, ActionSucceededPayload):
                    status, code = "success", None
                elif isinstance(payload, ActionFailedPayload):
                    status, code = "failure", payload.failure_code
                else:
                    status, code = "interrupted", payload.reason
                outcomes.append(
                    Outcome.model_validate(
                        dict(
                            actor_id=event.actor_id,
                            intent_id=event.intent_id,
                            tick_started=self._starts.pop(event.intent_id),
                            tick_finished=event.tick,
                            status=status,
                            code=code,
                        )
                    )
                )
        self.frames.append(
            Frame(
                tick=world.tick,
                residents=[
                    Resident(
                        id=r.id,
                        position=_position(r.position),
                        alive=r.alive,
                        satiety=r.satiety,
                        hydration=r.hydration,
                        stamina=r.stamina,
                        health=r.health,
                        fruit_count=r.fruit_count,
                        canteen_id=canteen.id if r.id == canteen.holder_id else None,
                        canteen_servings=canteen.servings if r.id == canteen.holder_id else None,
                    )
                    for r in world.residents
                ],
                trees=[Tree(id=t.id, stock=t.stock) for t in world.fruit_nodes],
                ground_fruit=[
                    GroundFruit(position=_position(p.position), quantity=p.quantity)
                    for p in world.ground_fruit
                ],
                canteen=Canteen(
                    id=canteen.id,
                    holder_id=canteen.holder_id,
                    ground_position=(
                        _position(canteen.ground_position) if canteen.ground_position else None
                    ),
                    servings=canteen.servings,
                ),
                corpses=[Corpse.model_validate(c.model_dump()) for c in world.corpses],
                utterances=utterances,
                outcomes=outcomes,
                decisions=decision_projection(decisions or []),
            )
        )

    def finish(self) -> list[Frame]:
        next_tick: dict[str, int] = {}
        for frame in reversed(self.frames):
            for decision in frame.decisions:
                next_tick[decision.actor_id] = frame.tick
            for outcome in frame.outcomes:
                outcome.next_decision_tick = next_tick.get(outcome.actor_id)
        return self.frames


def decision_projection(records: list[DecisionRecord]) -> list[Decision]:
    return [
        Decision(
            actor_id=record.actor_id,
            triggers=list(record.triggers),
            intents=[
                Intent(
                    action_type=intent.action_type,
                    target=intent.target.model_dump(mode="json") if intent.target else None,
                    parameters=intent.parameters.model_dump(mode="json"),
                )
                for intent in record.plan.intents
            ],
        )
        for record in records
    ]


def run_matrix_case(content: WorldContent, ticks: int, params: RuleParams) -> list[Frame]:
    loop = BoundaryLoop(
        create_engine(content, None),
        _runtime_roster(content, "rule-based-v0", None, None, rule_params=params),
    )
    extractor = V1Extractor()
    commit = loop.boundary
    for _ in range(ticks):
        following, decisions = loop.advance()
        extractor.append(commit, decisions)
        commit = following
    extractor.append(commit)
    return extractor.finish()


# Scripted fixture driver. Setup seeds a boundary state under an admitted
# config. The v1 engine and coordinator own all subsequent transitions.


def run_case(case: ScriptCase, content: WorldContent) -> tuple[list[Frame], list[Values]]:
    engine = Engine(content, None, ())
    if case.setup:
        case.setup(engine._state, content.config)
    if case.start:
        opening = engine.initial_commit()
        history = list(opening.events)
        state = opening.snapshot
        state.tick = case.start - 1
        state.next_event_seq_in_tick = 0
        if case.reset_footprint:
            for footprint in state.explored_tiles_by_resident:
                footprint.tile_indices = []
        engine = Engine(content, state, history)
        engine.begin_tick()
        initial = engine.advance_tick()
        history.extend(initial.events)
        saved = bootstrap_save(initial, content)
        loop = BoundaryLoop(engine, _runtimes(case, content, saved), saved)
    else:
        loop = BoundaryLoop(engine, _runtimes(case, content, None))
        initial = loop.boundary
        history = list(initial.events)
    extractor = V1Extractor()
    evidence: list[Values] = []
    commit = initial
    for _ in range(case.ticks + 1):
        saved = loop.checkpoint()
        if commit.snapshot.tick == case.restore_after:
            restored = SavePackage.model_validate_json(saved.model_dump_json())
            loop = BoundaryLoop(
                create_engine(content, restored.world, history),
                _runtimes(case, content, restored),
                restored,
            )
        following, decisions = loop.advance()
        extractor.append(commit, decisions)
        evidence.append(
            {
                "tick": commit.snapshot.tick,
                "restored": commit.snapshot.tick == case.restore_after,
                "deliveries": [
                    packet.model_dump(mode="json") for packet in commit.pending_deliveries
                ],
                "active_actions": [a.model_dump(mode="json") for a in saved.world.active_actions],
                "queued_plans": [
                    plan.model_dump(mode="json") for plan in saved.agent_state.queued_plans
                ],
                "deferred": [
                    entry.model_dump(mode="json")
                    for entry in saved.agent_state.deferred_decision_triggers
                ],
                "receipts": [
                    entry.model_dump(mode="json")
                    for entry in saved.world.exposure_receipts_by_resident
                ],
                "explored": [
                    entry.model_dump(mode="json")
                    for entry in saved.world.explored_tiles_by_resident
                ],
                "policy_states": {
                    state.actor_id: state.policy_state for state in saved.agent_state.runtime_states
                },
                "rng": saved.world.resolution_rng_state_uint32,
                "events": [event.model_dump(mode="json") for event in commit.events],
                "decision_records": [record.model_dump(mode="json") for record in decisions],
            }
        )
        history.extend(following.events)
        commit = following
    return extractor.finish(), evidence


def _runtimes(case: ScriptCase, content: WorldContent, saved: SavePackage | None) -> list[Runtime]:
    cfg = content.config
    overrides = {(actor, tick + case.start): plan for (actor, tick), plan in case.plans.items()}
    policy_config = script_policy_config(cfg)
    states = {r.actor_id: r for r in saved.agent_state.runtime_states} if saved else {}
    result = []
    for actor in cfg.residents:
        restored = states.get(actor.id)
        policy_state = RuleStateV0_1.model_validate(restored.policy_state) if restored else None
        policy = FixturePolicy(policy_config, policy_state, overrides, case.observed)
        result.append(
            Runtime(
                actor.id,
                policy_config,
                OwnProfile(profile_id=actor.profile_id, initial_goal=actor.initial_goal),
                policy,
                restored,
            )
        )
    return result


def bootstrap_save(commit: WorldTickCommit, content: WorldContent) -> SavePackage:
    """Seed a late clock boundary for daylight and regrowth cases."""
    cfg = content.config
    policy_config = script_policy_config(cfg)
    actors = sorted(actor.id for actor in cfg.residents)
    tick = commit.snapshot.tick
    return SavePackage(
        save_schema_version="0.1",
        world=commit.snapshot,
        agent_state=AgentStateSection(
            profiles=[],
            goal_states=[],
            personal_memories=[],
            relationships=[],
            queued_plans=[],
            deferred_decision_triggers=[
                DeferredDecisionTriggers(actor_id=actor, reasons=["PLAN_FINISHED"])
                for actor in actors
            ],
            delivered_perception_ticks=[
                DeliveryCursor(actor_id=actor, last_observed_tick=tick - 1) for actor in actors
            ],
            runtime_states=[
                ResidentRuntimeState(
                    actor_id=actor,
                    policy_config=policy_config,
                    next_decision_ordinal=0,
                    policy_state=RuleBasedPolicy(policy_config).export_state(),
                    latest_perception_tick=tick - 1,
                )
                for actor in actors
            ],
        ),
        event_cursor=commit.snapshot.event_log_cursor,
        llm_record_cursor=0,
        decision_record_cursor=0,
        pending_perception_deliveries=commit.pending_deliveries,
        canonical_config_hash=content.config_hash,
        canonical_map_hash=content.map_hash,
    )


def scripted_projections(
    mechanics: WorldContent,
) -> Iterable[tuple[str, str, int, Callable[[WorldContent], tuple[list[Frame], list[Values]]]]]:
    for case in all_cases(mechanics):
        yield case.name, case.config, case.seed, partial(run_case, case)
