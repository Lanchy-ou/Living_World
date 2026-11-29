"""Engine-free PR-03 script cases: starting conditions, intent templates and policy.

The cases were first driven by the retired v1 engine. Their setup still seeds the
v1 ``WorldState`` data shape, built here by ``opening_state`` without any engine.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass

from pydantic import JsonValue

from living_island.agents.policies._plans import WAIT, make_plan
from living_island.agents.rule_based import RuleBasedPolicy
from living_island.agents.types import (
    DecisionRequest,
    IntentTemplate,
    IssuedIntent,
    OkOutcome,
    PolicyConfig,
    RuleStateV0_1,
    TargetKey,
)
from living_island.world.content import EffectiveConfig, WorldContent
from living_island.world.protocol import (
    ActionIntent,
    ActionType,
    Coord,
    EmptyParameters,
    EntityTarget,
    ResidentTarget,
    TalkParameters,
    TileTarget,
)
from living_island.world.state import (
    ActiveAction,
    CueState,
    DialogueSessionState,
    ExploredTiles,
    ExposureReceipts,
    FruitNodeState,
    GroundFruitPile,
    ResidentPhysicalState,
    RuleOverrides,
    UniqueCanteenState,
    WorldState,
)

Values = dict[str, JsonValue]


def _coord(pair: list[int]) -> Coord:
    return Coord(x=pair[0], y=pair[1])


def opening_state(content: WorldContent) -> WorldState:
    """Build the v1 opening physical state, as the retired engine initialized it."""
    config = content.config
    residents = sorted(config.residents, key=lambda resident: resident.id)
    return WorldState(
        schema_version=config.meta.schema_version,
        world_id=config.meta.world_id,
        run_id=config.meta.run_id,
        tick=0,
        config_hash=content.config_hash,
        map_hash=content.map_hash,
        static_map_ref=config.map.layout_file,
        residents=[
            ResidentPhysicalState(
                id=resident.id,
                position=_coord(resident.position),
                alive=True,
                satiety=config.needs.initial_satiety,
                hydration=config.needs.initial_hydration,
                stamina=config.needs.initial_stamina,
                health=config.needs.initial_health,
                fruit_count=0,
            )
            for resident in residents
        ],
        fruit_nodes=[
            FruitNodeState(
                id=tree.id,
                position=_coord(tree.position),
                stock=config.fruit.initial_stock_per_tree,
                regrow_phase_offset_ticks=tree.regrow_phase_offset_ticks,
            )
            for tree in sorted(config.world.fruit_trees, key=lambda tree: tree.id)
        ],
        cave=_coord(config.world.initial_cave),
        spring=_coord(config.world.spring),
        cues=[
            CueState(id=cue.id, kind=cue.kind, position=_coord(cue.position))
            for cue in sorted(config.world.cues, key=lambda cue: cue.id)
        ],
        ground_fruit=[],
        lifetime_fruit_regrown=0,
        lifetime_fruit_consumed=0,
        unique_canteen=UniqueCanteenState(
            id=config.canteen.unique_item_id,
            holder_id=config.canteen.initial_owner_id,
            ground_position=None,
            servings=config.canteen.initial_servings,
        ),
        corpses=[],
        dialogue_sessions=[],
        active_actions=[],
        explored_tiles_by_resident=[
            ExploredTiles(resident_id=resident.id, tile_indices=[]) for resident in residents
        ],
        exposure_receipts_by_resident=[
            ExposureReceipts(resident_id=resident.id, entities=[], cue_detail_seen=[])
            for resident in residents
        ],
        resolution_rng_state_uint32=config.meta.seed,
        next_event_seq_in_tick=0,
        event_log_cursor=0,
        rule_overrides=RuleOverrides(),
    )


@dataclass(frozen=True)
class ScriptCase:
    name: str
    plans: Mapping[tuple[str, int], tuple[IntentTemplate, ...]]
    ticks: int = 2
    config: str = "mechanics"
    seed: int = 20261108
    setup: Callable[[WorldState, EffectiveConfig], None] | None = None
    observed: str = "ella"
    start: int = 0
    restore_after: int | None = None
    reset_footprint: bool = False


class FixturePolicy(RuleBasedPolicy):
    """Supply scripted plans while keeping v1 feedback and subsequent policy decisions."""

    def __init__(
        self,
        config: PolicyConfig,
        state: RuleStateV0_1 | None,
        overrides: dict[tuple[str, int], tuple[IntentTemplate, ...]],
        observed: str,
    ):
        super().__init__(config, state)
        self._overrides = overrides
        self._observed = observed

    def decide(self, request: DecisionRequest) -> OkOutcome:
        decision = super().decide(request)
        scripted = self._overrides.get((request.actor_id, request.tick))
        if scripted is None:
            if request.actor_id == self._observed:
                return decision
            scripted = (WAIT,)
        plans = []
        for template in scripted:
            params = template.parameters
            if isinstance(params, TalkParameters) and params.in_reply_to == "fixture-heard-request":
                heard = next(
                    utterance
                    for utterance in request.context.perception.heard_utterances
                    if utterance.speech_act == "request"
                    and utterance.addressee_id == request.actor_id
                )
                template = template.model_copy(
                    update={
                        "parameters": params.model_copy(update={"in_reply_to": heard.utterance_id})
                    }
                )
            plans.append(template)
        plan = make_plan(request, plans)
        assert self._pending is not None
        refs = []
        for intent in plan.intents:
            target: TargetKey | None = intent.target
            if intent.action_type == "gather":
                node = next(
                    (
                        entity
                        for entity in request.context.perception.visible_entities
                        if isinstance(target, EntityTarget) and entity.entity_id == target.id
                    ),
                    None,
                )
                target = TileTarget(kind="tile", position=node.position) if node else None
            refs.append(
                IssuedIntent(
                    intent_id=intent.intent_id, action_type=intent.action_type, target=target
                )
            )
        self._pending = self._pending.model_copy(update={"issued_intents": refs})
        return decision.model_copy(update={"plan": plan})


def coordinate(xy: tuple[int, int]) -> Coord:
    return Coord(x=xy[0], y=xy[1])


def target(kind: str, id_or_position: str | tuple[int, int]) -> Values:
    if isinstance(id_or_position, str):
        return {"kind": kind, "id": id_or_position}
    return {"kind": "tile", "position": {"x": id_or_position[0], "y": id_or_position[1]}}


def action(
    kind: ActionType, towards: Values | None = None, **parameters: JsonValue
) -> IntentTemplate:
    return IntentTemplate.model_validate(
        {"action_type": kind, "target": towards, "parameters": parameters, "reason": None}
    )


def move(x: int, y: int) -> IntentTemplate:
    return action("move_to", target("tile", (x, y)))


def give(actor: str, kind: str = "fruit", quantity: int = 1) -> IntentTemplate:
    return action("give", target("resident", actor), item_type=kind, quantity=quantity)


def talk(actor: str, act: str = "statement", **parameters: JsonValue) -> IntentTemplate:
    return action("talk", target("resident", actor), speech_act=act, text="Fruit?", **parameters)


def seeded(
    *,
    positions: dict[str, tuple[int, int]] | None = None,
    needs: dict[str, dict[str, int]] | None = None,
    fruit: dict[str, int] | None = None,
    stock: tuple[int, ...] = (),
    ground: tuple[tuple[int, int, int], ...] = (),
    servings: int | None = None,
    holder: str = "ryan",
    turns: int = 0,
    known_route: bool = False,
) -> Callable[[WorldState, EffectiveConfig], None]:
    def apply(world: WorldState, config: EffectiveConfig) -> None:
        for actor in world.residents:
            values = (needs or {}).get(actor.id, {})
            actor.satiety = values.get("satiety", 7500)
            actor.hydration = values.get("hydration", 8000)
            actor.stamina = values.get("stamina", 8500)
            actor.health = values.get("health", 10000)
            actor.fruit_count = (fruit or {}).get(actor.id, 0)
            if positions and actor.id in positions:
                actor.position = coordinate(positions[actor.id])
        for index, count in enumerate(stock):
            world.fruit_nodes[index].stock = count
        world.ground_fruit = [
            GroundFruitPile(position=Coord(x=x, y=y), quantity=count) for x, y, count in ground
        ]
        world.unique_canteen.holder_id = holder
        if servings is not None:
            world.unique_canteen.servings = servings
        if turns:
            world.dialogue_sessions = [
                DialogueSessionState(
                    pair_ids=["ella", "ryan"],
                    turn_count=turns,
                    last_utterance_tick=0,
                    cooldown_until_tick=0,
                )
            ]
        if known_route:
            # A prior visit along the small mechanics map's open east-west route.

            world.explored_tiles_by_resident[0].tile_indices = list(
                range(config.map.width * config.map.height)
            )

    return apply


ADJACENT = {"ella": (2, 3), "ryan": (3, 3)}
ROUTE = {"ella": (1, 4), "ryan": (8, 4), "mia": (2, 4)}
TREE = target("entity", "fruit_01")
CANTEEN = target("entity", "canteen_01")


def urgent_cases(config: EffectiveConfig) -> Iterable[ScriptCase]:
    for need, cutoff in (
        ("satiety", config.agents.urgent_satiety_below),
        ("hydration", config.agents.urgent_hydration_below),
        ("stamina", config.agents.urgent_stamina_below),
    ):
        for asleep in (False, True):
            action_type: ActionType = (
                "sleep" if asleep else ("wait" if need == "stamina" else "rest")
            )
            state = "asleep" if asleep else "awake"
            suffix = "control" if need == "stamina" and asleep else "crossing"
            yield ScriptCase(
                f"wap23-{need}-{state}-{suffix}",
                {("ella", 0): (action(action_type), WAIT)},
                setup=seeded(positions=ADJACENT, needs={"ella": {need: cutoff + 1}}),
            )
    yield ScriptCase(
        "wap23-priority-urgent-speech-sight",
        {("ella", 0): (move(10, 4), WAIT), ("ryan", 0): (talk("ella"),)},
        setup=seeded(
            positions={**ROUTE, "mia": (10, 4)},
            needs={"ella": {"satiety": 3001}},
        ),
    )


def speech_cases(content: WorldContent) -> Iterable[ScriptCase]:

    request = talk("ryan", "request", request={"item_type": "fruit", "quantity": 1})
    for name in ("first-reply", "dialogue-limit", "out-of-hearing", "invalid-reply"):
        reply = talk(
            "ella",
            "accept",
            in_reply_to="absent-v1-request" if name == "invalid-reply" else "fixture-heard-request",
        )
        plans = {("ella", 0): (request,), ("ryan", 0): (WAIT,), ("ryan", 1): (reply, give("ella"))}
        if name == "out-of-hearing":
            plans = {
                ("ella", 0): (WAIT,),
                ("ryan", 0): (
                    talk("ella", "request", request={"item_type": "fruit", "quantity": 1}),
                ),
                ("ella", 1): (
                    reply.model_copy(update={"target": ResidentTarget(kind="resident", id="ryan")}),
                    give("ryan"),
                ),
                ("ryan", 1): (move(4, 3),),
            }
        yield ScriptCase(
            f"wap23-reply-{name}",
            plans,
            ticks=4,
            setup=seeded(
                positions=ADJACENT,
                fruit={"ella": 1, "ryan": 1},
                turns=content.config.social.max_dialogue_turns - 1
                if name == "dialogue-limit"
                else 0,
            ),
            observed="ella" if name == "out-of-hearing" else "ryan",
        )

    for who, mover in (("ella", "ryan"), ("ryan", "ella")):
        yield ScriptCase(
            f"wap29-{who}-speaker-enters-hearing",
            {(who, 0): (talk(mover), WAIT), (mover, 0): (move(3, 3),)},
            setup=seeded(positions={who: (2, 3), mover: (4, 3), "mia": (4, 2)}),
            observed=who,
        )
    yield ScriptCase(
        "wap29-leaves-before-emission",
        {("ella", 0): (talk("ryan"), WAIT), ("ryan", 0): (move(4, 3),)},
        setup=seeded(positions=ADJACENT),
    )
    yield ScriptCase(
        "wap29-in-hearing-at-both-checks",
        {("ella", 0): (talk("ryan"), WAIT)},
        setup=seeded(positions=ADJACENT),
    )
    yield ScriptCase(
        "wap23-wap29-two-talks-last-slot-with-wait",
        {("ella", 0): (talk("ryan"), WAIT), ("ryan", 0): (talk("ella"), WAIT)},
        setup=seeded(positions=ADJACENT, turns=content.config.social.max_dialogue_turns - 1),
    )


def transfer_cases() -> Iterable[ScriptCase]:
    long_give = {("ella", 0): (give("ryan"), WAIT), ("ryan", 0): (move(35, 32),)}
    distant = {"ella": (33, 32), "ryan": (34, 32), "mia": (33, 33)}
    for name, config, returns in (
        ("completion-away", "give-3", False),
        ("completion-returned", "give-3", True),
        ("one-tick-control", "production", False),
    ):
        plans = dict(long_give)
        if returns:
            plans[("ryan", 1)] = (move(34, 32),)
        yield ScriptCase(
            f"wap27-{name}",
            plans,
            ticks=4,
            config=config,
            setup=seeded(positions=distant, fruit={"ella": 1}),
        )
    for giver, recipient in (("ella", "ryan"), ("ryan", "ella")):
        yield ScriptCase(
            f"wap27-{recipient}-recipient-start-order",
            {(giver, 0): (give(recipient), WAIT), (recipient, 0): (move(34, 32),)},
            ticks=4,
            config="give-3",
            observed=giver,
            setup=seeded(
                positions={giver: (33, 32), recipient: (35, 32), "mia": (33, 33)},
                fruit={giver: 1},
            ),
        )
    for kind, quantity, count, positions, label in (
        ("fruit", 1, 1, {"ella": (2, 3), "ryan": (2, 3)}, "same-tile"),
        ("fruit", 2, 2, ADJACENT, "fruit-by-kind"),
        ("fruit", 2, 1, ADJACENT, "too-few-items"),
        ("canteen", 1, 0, ADJACENT, "canteen-by-kind"),
    ):
        yield ScriptCase(
            f"wap23-give-{label}",
            {("ella", 0): (give("ryan", kind, quantity), WAIT)},
            setup=seeded(positions=positions, fruit={"ella": count}, holder="ella"),
        )
    pick = action("pick_up", target("tile", (3, 3)), item_type="fruit", quantity=1)
    yield ScriptCase(
        "wap23-pickup-contested-last-fruit",
        {("ella", 0): (pick, WAIT), ("ryan", 0): (pick, WAIT)},
        setup=seeded(positions=ADJACENT, ground=((3, 3, 1),)),
    )


def physical_cases() -> Iterable[ScriptCase]:
    adjacent_tree = {"ella": (2, 2), "ryan": (3, 3), "mia": (5, 2)}
    gather = action("gather", TREE)
    for name, stock, stamina, fruit, contested in (
        ("empty-at-start", 0, 8500, 0, False),
        ("last-fruit-contested", 1, 8500, 0, True),
        ("no-stamina", 1, 0, 0, False),
        ("no-room", 1, 8500, 10, False),
    ):
        plans = {("ella", 0): (gather, WAIT)}
        if contested:
            plans[("ryan", 0)] = (gather, WAIT)
        yield ScriptCase(
            f"wap23-gather-{name}",
            plans,
            ticks=3,
            setup=seeded(
                positions=adjacent_tree,
                stock=(stock,),
                fruit={"ella": fruit},
                needs={"ella": {"stamina": stamina}},
            ),
        )
    for name, xy in (("unknown", (1, 4)), ("known-adjacent", (9, 1))):
        yield ScriptCase(
            f"wap28-spring-{name}",
            {("ella", 0): (action("drink", source="spring"), WAIT)},
            setup=seeded(positions={"ella": xy}, needs={"ella": {"hydration": 5500}}),
        )
    yield ScriptCase(
        "wap23-fill-target-tree",
        {("ella", 0): (action("fill_canteen", TREE), WAIT)},
        setup=seeded(positions={"ella": (9, 1)}, holder="ella", servings=0),
    )
    yield ScriptCase(
        "wap23-fill-target-canteen",
        {("ella", 0): (action("fill_canteen", CANTEEN), WAIT)},
        setup=seeded(positions={"ella": (9, 1)}, holder="ella", servings=0),
    )
    for name, first in (("unfinished", action("sleep")), ("after-completion", WAIT)):
        yield ScriptCase(
            f"wap23-death-{name}",
            {("ella", 0): (first, WAIT)},
            setup=seeded(needs={"ella": {"hydration": 0, "health": 1}}),
        )
    yield ScriptCase(
        "wap30-interruption-long-successor",
        {("ella", 0): (move(10, 4), WAIT), ("ella", 1): (action("sleep"), WAIT)},
        ticks=4,
        setup=seeded(positions=ROUTE, needs={"ella": {"stamina": 2501}}),
    )
    for kind, first, positions in (
        ("move", move(10, 4), ROUTE),
        ("gather", gather, adjacent_tree),
    ):
        yield ScriptCase(
            f"wap23-wap33-en23-{kind}-exhaustion",
            {
                ("ella", 0): (first, WAIT),
                ("ella", 1): (action("rest"), WAIT),
                ("mia", 0): (action("sleep"),),
                ("ryan", 0): (WAIT,),
                ("ryan", 1): (WAIT,),
            },
            setup=seeded(positions=positions, needs={"ella": {"stamina": 1}}),
        )
    yield ScriptCase(
        "wap33-exhaustion-and-death",
        {("ella", 0): (move(10, 4), WAIT)},
        setup=seeded(
            positions=ROUTE,
            needs={"ella": {"stamina": 1, "hydration": 0, "health": 1}},
        ),
    )
    yield ScriptCase("wap33-path-blocked-then-death", {}, setup=seed_blocked)


def seed_blocked(world: WorldState, cfg: EffectiveConfig) -> None:
    seeded(needs={"ella": {"hydration": 0, "health": 1}})(world, cfg)
    world.active_actions = [
        ActiveAction(
            intent=ActionIntent(
                actor_id="ella",
                intent_id="fixture-blocked-route",
                plan_id="fixture",
                action_type="move_to",
                target=TileTarget(kind="tile", position=Coord(x=2, y=0)),
                parameters=EmptyParameters(),
                reason=None,
            ),
            tick_started=0,
            elapsed_ticks=0,
            remaining_ticks=None,
            route=[Coord(x=2, y=1), Coord(x=2, y=0)],
            route_cursor=1,
            pending_failure_code=None,
        )
    ]


def sleep_and_sight_cases() -> Iterable[ScriptCase]:
    for name, duration, hydration in (("natural", 48, 8000), ("early", 1, 3001)):
        yield ScriptCase(
            f"wap23-wap32-{name}-wake-no-speech",
            {("ella", 0): (action("sleep"), WAIT), ("ryan", duration - 1): (talk("ella"),)},
            ticks=duration + 1,
            setup=seeded(positions=ADJACENT, needs={"ella": {"hydration": hydration}}),
        )
    yield ScriptCase(
        "wap23-wap32-daylight-footprint",
        {("ella", 0): (action("sleep"), WAIT)},
        start=143,
        reset_footprint=True,
        ticks=2,
        config="production",
        setup=seeded(positions={"ella": (33, 32)}),
    )
    yield ScriptCase(
        "wap23-wap32-wap35-corpse-restore-before-wake",
        {("ella", 0): (action("sleep"), WAIT), ("ella", 3): (talk("mia"), give("mia"))},
        ticks=5,
        restore_after=1,
        setup=seeded(
            positions={**ADJACENT, "mia": (5, 3)},
            needs={"ella": {"hydration": 3201}, "ryan": {"hydration": 0, "health": 1}},
        ),
    )
    for kind in ("fruit", "canteen"):
        yield ScriptCase(
            f"wap35-first-held-{kind}-during-move",
            {("ella", 0): (move(10, 4), WAIT), ("ryan", 0): (give("ella", kind),)},
            ticks=4,
            setup=seeded(positions=ROUTE, fruit={"ryan": 1}, known_route=True),
        )
    yield ScriptCase(
        "wap35-near-cue-upgrade",
        {("ella", 0): (move(3, 2), WAIT)},
        setup=seeded(positions={"ella": (1, 2)}),
    )
    pick = action("pick_up", target("tile", (3, 3)), item_type="fruit", quantity=1)
    yield ScriptCase(
        "wap35-known-ground-fruit-quantity-reduced",
        {("ella", 0): (WAIT,), ("ryan", 0): (pick,)},
        setup=seeded(positions=ADJACENT, ground=((3, 3, 2),)),
    )
    yield ScriptCase(
        "wap35-ground-fruit-merged-on-death",
        {("ella", 0): (WAIT,), ("ryan", 0): (WAIT,)},
        setup=seeded(
            positions=ADJACENT,
            ground=((3, 3, 2),),
            fruit={"ryan": 1},
            holder="mia",
            needs={"ryan": {"hydration": 0, "health": 1}},
        ),
    )
    yield ScriptCase(
        "wap35-nested-water-no-novelty",
        {("ella", 0): (action("drink", source="canteen"),)},
        setup=seeded(positions=ADJACENT, holder="ella", servings=2),
    )


def config_cases() -> Iterable[ScriptCase]:
    yield ScriptCase(
        "wap23-ct15-refused-profiles",
        {("ella", 0): (WAIT,)},
        config="production",
    )
    for config in ("regrowth-2", "regrowth-0"):
        yield ScriptCase(
            f"ct15-ct17-{config}",
            {("ella", 0): (WAIT,), ("ella", 1): (WAIT,), ("ella", 23): (WAIT,)},
            ticks=25,
            start=143,
            config=config,
            setup=seeded(stock=(3, 4)),
            observed="",
        )
    yield ScriptCase(
        "ct17-one-tick-gather",
        {("ella", 0): (action("gather", TREE), WAIT)},
        config="gather-1",
        setup=seeded(positions={"ella": (16, 35)}, stock=(1,)),
    )
    for servings in (0, 1, 2):
        yield ScriptCase(
            f"ct17-canteen-{servings}-servings",
            {("ella", 0): (WAIT,)},
            config="production",
            setup=seeded(holder="ella", servings=servings),
        )


def all_cases(mechanics: WorldContent) -> tuple[ScriptCase, ...]:
    """Every PR-03 script case, in the archived generation order."""
    return (
        *urgent_cases(mechanics.config),
        *speech_cases(mechanics),
        *transfer_cases(),
        *physical_cases(),
        *sleep_and_sight_cases(),
        *config_cases(),
    )
