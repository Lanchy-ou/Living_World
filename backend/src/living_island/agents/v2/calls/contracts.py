"""Pinned instructions and model-output boundary for the six call kinds."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from hashlib import sha256
from typing import Annotated, Any, Literal, Self

from pydantic import BeforeValidator, Field, StrictBool, TypeAdapter, model_validator

from living_island.agents.llm.provider import _object_pairs, _reject_constant
from living_island.world.v2.protocol import (
    EnabledVerb,
    ModelTurn,
    model_turn_schema,
    validate_turn_shape,
)

from .changes import ChangeSetOutput, ChangeSetSchema, Output

type CallKind = Literal[
    "decision",
    "decision_after_recall",
    "recall",
    "morning",
    "consolidation_selection",
    "consolidation_change_set",
]
DECISION = (
    "Choose an action or continue a running action. You may speak alongside it. "
    "Mute notifications only when starting an action. Eat, drink and sleep when in need. "
    "Longer uninterrupted sleep can restore more stamina. "
    "Follow your curiosity. Words you hear may be wrong. Cite the memories and day entries "
    "your choice relies on. In the cite array, copy only their exact displayed m: or d: IDs. "
    "For a day entry, copy the ID between the opening bracket and the first |. "
    "Use [] if you relied on none."
)
CONSOLIDATE = (
    "Remember resources, promises, who said what, beliefs, attempts, results and changed "
    "impressions. Routine steps may fade. Distinguish stable knowledge, dated observations "
    "and guesses. Lower trust only for claims contradicted at the time described. Describe "
    "skill hypotheses by appearances and use a told source for taught methods. Aim for "
    "about five to fifteen episodic memories."
)
JSON_ONLY = (
    " Reply with only the JSON object that matches the response schema, "
    "with no other text before or after it."
)
EPISODIC_ADD_EXAMPLE = (
    '{"op":"add","op_id":"remember_mia","ref":"new:1","record":{"kind":"episodic",'
    '"gist":"I saw Mia nearby.","about_tick":{"from":20,"to":20},'
    '"content":{"participants":["mia"],"place":null},'
    '"sources":[{"kind":"observed","entry_id":"d:p:ella:1:12"}],"confidence":3}}'
)
INSTRUCTIONS: dict[CallKind, str] = {
    "decision": DECISION + " You may first ask to recall a memory." + JSON_ONLY,
    "decision_after_recall": DECISION + " You have recalled once. Act now." + JSON_ONLY,
    "recall": "Choose up to five memory IDs from the index that answer the query." + JSON_ONLY,
    "morning": "Choose up to twenty memory IDs to carry into this waking period." + JSON_ONLY,
    "consolidation_selection": CONSOLIDATE
    + " Choose up to sixty exact IDs from the index to read in full. Select any existing record "
    "you plan to edit. Intentions are read-only context. Use the observed witness keys to "
    "identify entries you could cite in the change set." + JSON_ONLY,
    "consolidation_change_set": CONSOLIDATE
    + " Propose memory changes in application order with unique op_id values. Use new:<n> "
    "refs such as new:1 for adds and merges. Later operations may cite an earlier accepted "
    "ref. Write a single-line gist of at most 160 characters and use the schema's content "
    "fields for episodic, belief or skill additions. Merge only episodic or belief records. "
    "Copy the displayed Change-set call ID into every inferred source. Use IDs from this "
    "request. Every observed source must share a displayed observed witness key with the "
    "record: participant or place for an episode, the named subject for a belief, or the verb "
    "or a look's archetype or material for a skill. A general belief has no subject key; use "
    "inferred or told evidence. An own response or own speech feedback cannot witness a "
    "change-set record. A drink result tagged only with the verb and phenomenon cannot "
    "witness a place claim; find a perception with the matching place key. A need key alone "
    "does not witness a skill's verb. "
    "Omit an edit if you lack an eligible source. The episode count is a target. "
    "Existing records need a full sent body to be edited. "
    "Intentions are read-only. Social updates can change gist, text, impression and trust "
    "(trust by at most one step). Skill updates can change gist, text and status. In either case "
    "omit add_sources and about_tick entirely, even when empty. Use trait for personality "
    "changes, one supported step within bounds per trait. Example episodic add for a sent "
    "tick-20 entry with witness key resident:mia (use IDs and ticks from your own input): "
    + EPISODIC_ADD_EXAMPLE
    + "."
    + JSON_ONLY,
}


# LR-03 (owner, 2026-12-10). Decision 0.5 adds the id-copy line and the
# no-effect cue. Change set 0.6 adds the skill paragraph.
DECISION_0_5 = (
    DECISION + " Copy target ids exactly as shown under In sight or Carrying. "
    "If an action shows no effect, change something before repeating it."
)
SKILL_0_6 = (
    " For a skill, use an enabled verb and list as expected only phenomenon IDs, such as "
    "the phenomenon: witness keys of the results you saw. A null target means acting with no "
    "target at all. Only attempts that end done count as practice, so describe what to do "
    "and what follows, not a failure."
)
LR03_INSTRUCTIONS: dict[CallKind, str] = {
    **INSTRUCTIONS,
    "decision": DECISION_0_5 + " You may first ask to recall a memory." + JSON_ONLY,
    "decision_after_recall": DECISION_0_5 + " You have recalled once. Act now." + JSON_ONLY,
    "consolidation_change_set": INSTRUCTIONS["consolidation_change_set"].removesuffix(JSON_ONLY)
    + SKILL_0_6
    + JSON_ONLY,
}


@dataclass(frozen=True)
class Wording:
    """One case's pinned prompt and template versions. A case never mixes two sets.

    The opened prefix records its set in the version of its verbs part, so a
    restored or replayed period finds the same wording without a new saved field.
    """

    decision: str
    change_set: str
    prefix: str
    state: str
    state_map: str
    day_log: str

    @property
    def instructions(self) -> dict[CallKind, str]:
        return LR03_INSTRUCTIONS if self == LR03_WORDING else INSTRUCTIONS

    def prompt_version(self, kind: CallKind) -> str:
        if kind == "consolidation_change_set":
            return f"{kind}/{self.change_set}"
        if kind == "consolidation_selection":
            return f"{kind}/0.5"
        if kind in ("decision", "decision_after_recall"):
            return f"{kind}/{self.decision}"
        version = "0.2" if kind == "recall" else "0.3"
        return f"{kind}/{version}"


P35_WORDING = Wording("0.4", "0.5", "prefix/0.1", "state/0.1", "state-map/0.3", "day-log/0.1")
LR03_WORDING = Wording("0.5", "0.6", "prefix/0.2", "state/0.2", "state-map/0.4", "day-log/0.2")
WORDINGS = (P35_WORDING, LR03_WORDING)


def prompt_version_for(kind: CallKind, wording: Wording = P35_WORDING) -> str:
    return wording.prompt_version(kind)


def wording_for(kind: CallKind, prompt_version: str) -> Wording:
    """The set a recorded call used. Shared versions name the same instructions and schema."""
    for wording in WORDINGS:
        if wording.prompt_version(kind) == prompt_version:
            return wording
    raise ValueError(f"unknown prompt version {prompt_version!r}")


def wording_of_prefix(version: str | None) -> Wording:
    return LR03_WORDING if version == LR03_WORDING.prefix else P35_WORDING


def json_bytes(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def read_json(raw: bytes | str) -> Any:
    # Ambiguous duplicate fields or non-scalar Unicode cannot be recorded canonically.
    value = json.loads(raw, object_pairs_hook=_object_pairs, parse_constant=_reject_constant)
    json_bytes(value)
    return value


class RecallStep(Output):
    step: Literal["recall"]
    query: Annotated[str, Field(max_length=200)]


class SetIntention(Output):
    set: Annotated[str, Field(max_length=500)]


class ClearIntention(Output):
    clear: Annotated[Literal[True], BeforeValidator(TypeAdapter(StrictBool).validate_python)]


class ActStep(ModelTurn):
    step: Literal["act"]
    intention: SetIntention | ClearIntention | None
    mute: list[Literal["body", "direct_speech", "nearby_speech", "discovery", "progress"]]
    cite: Annotated[list[str], Field(max_length=10)]

    @model_validator(mode="after")
    def check_agent_fields(self) -> Self:
        if self.action.kind == "continue" and self.mute:
            raise ValueError("only a new intent may mute notifications")
        if self.utterance is not None and len(self.utterance.text) > 500:
            raise ValueError("utterance exceeds 500 characters")
        if self.action.kind == "intent" and len(self.action.intent.reason or "") > 300:
            raise ValueError("intent reason exceeds 300 characters")
        return self


class MemoryIDs(Output):
    ids: list[str]


class MorningIDs(MemoryIDs):
    ids: Annotated[list[str], Field(max_length=20)]


class Selection(Output):
    read: list[str]


type Parsed = RecallStep | ActStep | MemoryIDs | Selection | ChangeSetOutput


def _decision_schema(kind: CallKind, verbs: tuple[EnabledVerb, ...]) -> dict[str, Any]:
    act = ActStep.model_json_schema()
    world = model_turn_schema(verbs)
    # Keep the world generator's reachable definitions. Only intention is a
    # harness-owned nested object; generic JsonValue from IntentShape is unused.
    extras = act.pop("$defs")
    defs = {
        **world["$defs"],
        "SetIntention": extras["SetIntention"],
        "ClearIntention": extras["ClearIntention"],
    }
    act["properties"].update(world["properties"])
    for variant in defs["Utterance"]["oneOf"]:
        variant["properties"]["text"]["maxLength"] = 500
    for variant in defs["IntentShape"]["oneOf"]:
        variant["properties"]["reason"]["maxLength"] = 300
    if kind == "decision_after_recall":
        return {"$defs": defs, **act}
    return {"$defs": defs, "type": "object", "oneOf": [act, RecallStep.model_json_schema()]}


def check_schema(schema: dict[str, Any]) -> None:
    """Offline regex preflight, including M9's retained DeepSeek HTTP 400 vector."""

    def visit(value: object) -> None:
        if isinstance(value, dict):
            if "pattern" in value and isinstance(value["pattern"], str):
                pattern = value["pattern"]
                re.compile(pattern)
                # The provider compiles scalar-value regexes. Python alone accepts
                # the surrogate range in the historical rejected schema.
                if re.search(r"\\u[dD][89a-fA-F][0-9a-fA-F]{2}|[\ud800-\udfff]", pattern):
                    raise ValueError("provider schema regex contains a surrogate")
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(schema)


def _vocabulary_schema(
    schema: dict[str, Any], verbs: tuple[EnabledVerb, ...], phenomena: tuple[str, ...]
) -> dict[str, Any]:
    """Change set 0.6: a skill names an enabled verb and expects phenomenon IDs (MM §3.4)."""
    hypothesis = schema["$defs"]["SkillHypothesis"]["properties"]
    hypothesis["verb"]["enum"] = sorted(verb.id for verb in verbs)
    hypothesis["expected"]["items"]["enum"] = sorted(phenomena)
    return schema


@dataclass(frozen=True)
class Contract:
    kind: CallKind
    verbs: tuple[EnabledVerb, ...] = ()
    wording: Wording = P35_WORDING
    # Vocabulary phenomenon IDs. Only the 0.6 change-set contract reads them.
    phenomena: tuple[str, ...] = ()
    schema: bytes = field(init=False)

    @property
    def instructions(self) -> str:
        return self.wording.instructions[self.kind]

    @property
    def prompt_version(self) -> str:
        return self.wording.prompt_version(self.kind)

    @property
    def checks_vocabulary(self) -> bool:
        return self.kind == "consolidation_change_set" and self.wording.change_set == "0.6"

    def off_vocabulary(self, operation: object) -> bool:
        """True for a 0.6 skill addition whose verb or expected outcome the schema forbids.

        The change set reaches MF operation by operation (MF §3.5). The caller gives
        such an operation its own format verdict, so its siblings still stage.
        """
        # The operation is still raw JSON here. MF owns every other format check.
        if not self.checks_vocabulary or not isinstance(operation, dict):
            return False
        record = operation.get("record")
        if operation.get("op") not in ("add", "merge") or not isinstance(record, dict):
            return False
        content = record.get("content")
        if record.get("kind") != "skill" or not isinstance(content, dict):
            return False
        hypothesis = content.get("hypothesis")
        if not isinstance(hypothesis, dict):
            return False
        expected = hypothesis.get("expected")
        return (
            hypothesis.get("verb") not in {verb.id for verb in self.verbs}
            or not isinstance(expected, list)
            or any(item not in self.phenomena for item in expected)
        )

    def __post_init__(self) -> None:
        kind = self.kind
        if kind in ("decision", "decision_after_recall"):
            schema = _decision_schema(kind, self.verbs)
        elif self.checks_vocabulary:
            schema = _vocabulary_schema(
                ChangeSetSchema.model_json_schema(), self.verbs, self.phenomena
            )
        elif kind == "consolidation_change_set":
            schema = ChangeSetSchema.model_json_schema()
        elif kind == "consolidation_selection":
            schema = Selection.model_json_schema()
            schema["properties"]["read"]["maxItems"] = 60
        elif kind == "morning":
            schema = MorningIDs.model_json_schema()
        else:
            schema = MemoryIDs.model_json_schema()
            schema["properties"]["ids"]["maxItems"] = 5
        check_schema(schema)
        object.__setattr__(self, "schema", json_bytes(schema))

    def parse(self, raw: str, *, has_running_action: bool) -> Parsed:
        value = read_json(raw)
        if self.kind in ("decision", "decision_after_recall"):
            if isinstance(value, dict):
                for key in ("turn_id", "actor_id", "observed_tick", "schema_version"):
                    value.pop(key, None)
                if self.kind == "decision" and value.get("step") == "recall":
                    return RecallStep.model_validate(value)
                action = value.get("action")
                if isinstance(action, dict) and isinstance(intent := action.get("intent"), dict):
                    for key in ("actor_id", "turn_id", "intent_id"):
                        intent.pop(key, None)
            # The protocol constructs exactly the model class passed here. Its
            # constrained type variable widens subclasses to ModelTurn in mypy.
            return validate_turn_shape(  # type: ignore[return-value]
                ActStep, value, enabled_verbs=self.verbs, has_running_action=has_running_action
            )
        if self.kind == "consolidation_change_set":
            return ChangeSetOutput.model_validate(value)
        if self.kind == "consolidation_selection":
            return Selection.model_validate(value)
        if self.kind == "morning":
            return MorningIDs.model_validate(value)
        # Return all typed IDs to the assembler. It records and ignores surplus
        # or ineligible choices against the immutable sent index (MF §3.2, DL §6.3).
        return MemoryIDs.model_validate(value)
