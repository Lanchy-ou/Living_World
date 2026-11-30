# DE-01 · What a v2 replay can show

**For owner decision.** Give Watch a standalone `replay.json` identified by
`replay_schema_version = "display/0.2"`. Keep the existing, optional
`ia/0.1` inspection directory for Debug. A viewer can then show exactly what
happened at a tick, whose words it is quoting, and who heard them. Opening the
island should require neither private call transcripts nor a running backend.

The source baseline is `c0dfc1ff879575828a617b3c8eb9501d0dda3a4c`.
At that revision `display()` publishes physical frames and one synthetic
`0.1` initialization event. The same run already has a much richer event log.
The proposal concerns the M14 live-resident export and its offline equivalents.
The five-view study supplies the presentation requirements. Its scenario is
illustrative data. [DE-01 brief](DE-01.md) · [UI-01](UI-01.md) ·
[Retirement decision](../../spec/open-questions.md#oq-p35-ev07-1-scope-of-the-v1-retirement)

## Inventory at the base commit

Python module paths below are relative to `backend/src/living_island/`.
`state` denotes [world/v2/engine/state.py](../../../backend/src/living_island/world/v2/engine/state.py).
`WAP` denotes [world/v2/protocol.py](../../../backend/src/living_island/world/v2/protocol.py).
`IA` denotes [contract/inspection_v2.py](../../../backend/src/living_island/contract/inspection_v2.py).

### Map, roster and resident card

The live path reads `sim/equivalence/v2_extract.py::snapshot(world, canteen_id)`
into the records in `sim/equivalence/projection.py`.
`sim/v2/harness/live_resident.py::display_frame` maps those to
`contract/replay.py::DisplayFrame`. These are objective observations of the
committed world. The roster labels and clock settings are run metadata.
The map rows come from `sim/v2/compat/config.py::BoundCompatPack.map_rows`.
The config record types are `world/content.py::EffectiveConfig` and its
`MapConfig`, `TimeConfig`, `NeedsConfig`, `CanteenConfig` and
`WorldSection.fruit_trees` (`FruitTreeConfig`).
[Physical projection](../../../backend/src/living_island/sim/equivalence/v2_extract.py) ·
[Display writer](../../../backend/src/living_island/sim/v2/harness/live_resident.py)

| Viewer value | Exact input and projection | Display meaning |
| --- | --- | --- |
| Map and time | Live `Case.setup` (`world/v2/engine/validate.py::WorldSetup.world_id,config_hash,map_hash,run_id`), `Case.bound.map_rows`, `Case.config.map.width,height`, `world/protocol.py::TERRAIN_BY_SYMBOL`. `Case.config.time` supplies `ReplayClock.tick_minutes,start_hour,day_start_hour,day_end_hour`. `state.WorldState.tick` → `DisplayFrame.tick`. | Static terrain and civil time at the selected frame. |
| Roster and controller | `live_resident.display` builds `ReplayResident.id,display_name` from the sorted keys of `Case.profiles` and `actor.title()`. `Case.preflight` writes `profiles[actor].control` as `model` or `rule`. | Label the configured controller. For a particular model resident's turn, inspect `IA.DecisionRecord.origin` for fallback. |
| Position and life | `state.WorldState.residents[actor]`, `state.Resident.position,alive` → `ResidentFrame.id,position.{x,y},alive`. | Tile and alive flag at this tick. Roster letters are presentation labels. |
| Four needs | `state.WorldState.needs[actor]` entries `satiety,hydration,stamina,health` → same fields on `ResidentFrame`. `Case.config.needs.min_value,max_value` → `ConditionBounds`. | Use recorded values and bounds. A bar or animation conveys no diagnosis or emotional state. |
| Current action | `state.WorldState.active_actions[actor]` when present. `state.ActiveAction.intent.intent_id`, `.intent.verb` or `.intent.action`, `.tick_started`, `.due_tick` → `ActiveActionDisplay.intent_id,action_type,tick_started,remaining_ticks`. | Remaining ticks are due tick minus frame tick, null for open duration. An absent action stays null, including after a one-tick completion. |
| Carried items | `state.Entity.archetype_id,quantity,place`, `state.Held.holder_id`; `snapshot` sums held fruit. For `Case.config.canteen.unique_item_id` it sums water with `state.Inside.container_id` equal to that canteen ID. → `ResidentFrame.fruit_count,canteen_servings`. | Null servings means no canteen in hand. Zero means carrying an empty one. This projection covers the compatibility island's fruit and unique canteen. |
| Tree stock | `state.Entity.entity_id,components["store"]["count"]` for `archetype_id == "fruit_tree"` → projection `Tree.id,stock`. `Case.config.world.fruit_trees[].id,position` supplies the tile keyed by tree ID. | `FruitTreeFrame.id,position,stock`. A picked tree remains at its recorded tile. |
| Ground items and corpses | Fruit on `state.OnTile.position`, summed by tile from `Entity.quantity` → `GroundFruitFrame.position,quantity`. Projection `Canteen.ground_position,servings` → nullable `GroundCanteenFrame`. `Entity.entity_id,corpse_resident_id,place.position` for remains → `CorpseFrame.id,resident_id,position`. | Ground stock, canteen and remains come from the selected frame even if a transfer event is also on screen. |

### Speech, promises and delivery

The durable source is `sim/v2/harness/checkpoint.py::Recording.advance`. Its
`Boundary.events` is a journal blob reference to the ordered WAP event lines
from the settlement. `Boundary.submissions` holds the submitted turns.
`analysis/v2/export.py::export` decodes those lines into `WAP.WorldEvent`
and writes `IA.Attempts.events,submissions` for inspection.
[Boundary writer](../../../backend/src/living_island/sim/v2/harness/checkpoint.py) ·
[Inspection export](../../../backend/src/living_island/analysis/v2/export.py)

| Viewer value | Exact source | Interpretation |
| --- | --- | --- |
| Public line and speaker | `world/v2/engine/speech.py::settle_utterance` emits `WorldEvent.type == "utterance_spoken"`, `.event_id,.tick,.actor_id` and `.payload.{utterance_id,addressee_id,speech_act,text,terms,in_reply_to}`. Content comes from `WAP.Utterance`. | Emission is objective. The speaker's words are attributed claims. Null addressee is a broadcast. Preserve authored text verbatim across languages. |
| Empty rule speech | `agents/rule_based/policy.py::_item_talk` sets `text=""`. `sim/v2/compat/adapters.py::_utterance` carries it into `WAP.Utterance.text` and maps a request to `speech_act="propose"`. The emitted line is the public source. | Keep the empty string. Label the localized rendering “Rule template” and show act and terms outside quotation marks. Preserve nonempty text where supplied. Empty text alone cannot identify the controller. |
| Who heard each line | Same emitter, `utterance_heard.payload.utterance_id,listener_id`, one event per actual listener. Packet corroboration is `WAP.BoundaryDelivery.perception.heard_utterances[]` (`HeardUtterance.utterance_id,speaker_id,heard_at_tick`). | Objective delivery. Join on utterance ID. An addressed resident can miss the line. Zero hearings yields an empty listener list. A hearing adds no extra talk mark. |
| Quoted reply | `WAP.Utterance.in_reply_to` on emitted `accept` or `refuse` points to the earlier proposal's `utterance_spoken.payload.utterance_id` (its event ID). | Resolve the exact line, including an empty-text template and its terms. Never select the nearest speaker or request by time. |
| Request or trade card | `WAP.Terms.promisor_id,promisee_id,due_tick,what`. `GiveItemTerm.item` is `ExactItemSpec.item_id` or `KindItemSpec.archetype_id,quantity`. `ReturnItemTerm.item_id`, `BeAtTerm.position` and `ContributeTerm.process_id,work_ticks` are the other branches of `what.kind`. | The objective record establishes which terms were proposed. Show direction from the roles. The compatibility request puts the addressee in the promisor role. One proposal carries one obligation. A second leg or an exchange price requires its own evidence. |
| Agreement | `speech.settle_utterance`, `agreement_accepted.payload.{agreement_id,proposal_id,acceptance_id,terms}`, `WorldEvent.tick`. | A promise exists at acceptance. Link both public lines. Acceptance changes no inventory. Refusal produces a reply without an agreement. |
| Physical transfer | `world/v2/engine/items.py::transfer,transfer_endpoint` and `world/v2/engine/physiology.py::_die` emit `item_transferred.payload.{item_id,archetype_id,quantity,from,to,via,owner_before,owner_after}`. Endpoints have `kind,id` (held, tile, in, store). | Objective physical movement. A resident delivery mark requires `via="give"` with held-to-held endpoints. Read giver and receiver from the endpoints. A pickup or drop, including a death drop, gets its own description. The target ID can be the item. No agreement ID is recorded on the transfer. |
| Dialogue grouping and place | Speaker, addressee, tick and hearing IDs above. `state.DialogueSession.pair_ids,turn_count,last_utterance_tick,cooldown_until_tick` is engine bookkeeping for addressed pairs. Frame coordinates identify tiles. | A pair heading, first/last line time and union of recorded listeners are display summaries. A broadcast stands alone. A named location or a persistent session ID needs an additional source (D4). |

### Self-report and observer-only material

`sim/v2/harness/loop.py` records the adopted output in `DecisionRecord`.
`Boundary.decision` refers to that journal record. The inspection version is
`IA.DecisionInspection.record`. A turn is keyed by run, resident and turn ID.
It is observed at decision tick *t*. Its utterance, if emitted, belongs to
settlement at *t+1*. These timestamps must survive scrubbing.

| Viewer value | Exact source | Visibility and attribution |
| --- | --- | --- |
| Self-reported intention | `IA.DecisionRecord.output` is `agents/v2/calls/contracts.py::ActStep\|None`. `ActStep.intention` is `SetIntention.set`, `ClearIntention.clear` or null. Use `record.origin == "model"` and its committed submission. | Watch, labelled “Resident's own words” with report tick. Set gives the exact text, clear ends it, null issues no update. A dated last report is safe to show across ticks. Do not claim it is the current private memory state after a period reset. |
| Self-reported reason | Same adopted `ActStep.action`. Only the `kind="intent"` branch has `WAP.ModelIntentAction.intent` with `WAP.IntentShape.reason` (nullable). | Watch, quoted for that decision only. A continue turn can set an intention but has no intent reason. No report is available from a rule turn or an unadopted output. `DecisionRecord.reasons` holds turn triggers and `fallback.reason` explains a controller fallback. Neither supplies the resident's words. |
| Attempts to speak | `WAP.TurnSubmission.utterance` on `Boundary.submissions` and `WAP.Perception.last_utterance_feedback` inside the speaker's next `BoundaryDelivery`. `UtteranceFeedback.failure_code` with null `utterance_id` confirms failure. | The proposed wording is resident output, and rejection is an objective outcome. If enabled, Debug may pair the committed submission at *t* with that resident's feedback at *t+1*. Missing feedback is unknown. A private addressed message is not a WAP speech mode. |
| Other private material | `IA.CallInspection.attempts[]` (`IA.Attempt.parsed_output,raw_output_base64,terminal`), `agents/v2/calls/provider.py::Terminal.reasoning_ref` when supplied. `CallInspection.outcome` distinguishes failed or abandoned calls. | Observer data. Raw or rejected output, prompts and reasoning never supply a speech bubble, a self-report reason or a draft transcript. There is no record of words silently composed and withheld by choice. |
| Cited memories | `ActStep.cite` is the model's claimed list. `IA.DecisionRecord.valid_cites,invalid_cites,cited_parts`; `IA.Citation.id,act_call_id,sent_part_sha256,revision` identify a sent fragment. `IA.CallInspection.adopted_citations` contains `agents/v2/recall/attribution.py::ActCitations` with attempt number and `SentFragment.memory_revision` when applicable. | Debug only. Match the hash to `IA.StoredPart.sha256,text` and the call's sent manifest. Distinguish a day entry from a memory revision and show an invalid ID as unresolved. Citation is subjective attribution. A dispatch use count or a retrieved memory alone does not establish a citation. |

## Proposed wire format and joins

| Member of `replay.json` | Contents |
| --- | --- |
| `replay_schema_version` | Literal `"display/0.2"`. WAP and IA keep their own version namespaces. |
| `run_id,world_id,config_hash,map_hash,clock,condition_bounds,map,residents` | Same physical header sources as above. Add `residents[].control` from the recorded controller assignment. |
| `frames[]` | Reuse the physical fields above for every committed tick including the opening and final frames. `event_range.{first_index,count}` slices the public event array by event tick. Compute the ranges after projection. |
| `events[]` | Closed union of the public event types below. Each row copies `WorldEvent.event_id,tick,seq_in_tick,type,actor_id,target_id,intent_id,llm_call_id,caused_by_event_ids` and the listed payload keys only. Its event ID is the reference into the run's WAP log. |
| `self_reports[]` | One row per adopted model turn with a set, clear or supplied reason. Copy `DecisionRecord.resident_id,tick,turn_id`, the adopted act's `call_id`, `ActStep.intention` and the nullable intent `reason`. Order by (tick, resident ID, turn ID). This array supplies the card, outside the public event timeline. |

The proposed event union uses these payloads. Their producers are indexed in
[engine/events.py, EVENT_FIELDS](../../../backend/src/living_island/world/v2/engine/events.py).

| Type | Payload copied to Watch |
| --- | --- |
| `utterance_spoken`, `utterance_heard`, `agreement_accepted`, `item_transferred` | The exact respective payloads in the speech and delivery inventory above. |
| `resident_moved` | `from,to,step_cost_units` for the recorded path into a frame. |
| `action_started`, `action_succeeded` | Started has `action,verb,turn_id,duration_ticks`. Succeeded has `action`. A specific verb can be looked up by intent ID in the start row. |
| `action_failed`, `action_stopped` | Failed has `action,verb,failure_code`. Stopped has `action,verb,by,reason`. Use the recorded status for the action chip. |
| `act_settled` | `verb,rule_id,kind,at,failed_check,phenomena` from `engine/tick.py`'s settlement event. Use the recorded settlement kind for a generic act that completed within one tick. |
| `resident_died`, `corpse_created` | Death has `resident_id,position,cause`. Remains have `corpse_id,resident_id,position`. |

Give the spoken row a display-only `speech_origin` beside its payload.
In the emitting boundary, match the speaker to its single
`Boundary.submissions[].actor_id,turn_id,utterance`. For the configured
model resident take the matching `DecisionRecord.origin` (model or fallback).
For a rule-controlled speaker use `Case.preflight`'s rule assignment.
This allows the template label to remain correct during fallback even when
Watch has no inspection files. Keep model-authored empty text empty.

1. **World references.** Preserve strict WAP (tick, seq_in_tick) order and
   original IDs, including gaps left by filtering. A causal ID can refer to a
   WAP event available only in Debug. A spoken reply, hearing or acceptance
   must resolve its speech refs within Watch. No synthetic initialization event
   is required. A restored world has empty `World.initial_events`
   (`world/v2/engine/snapshot.py::restore_snapshot`), while frame zero exists.
2. **Call references.** `engine/events.py::EventWriter.emit` defaults
   `llm_call_id` to null, including for speech. Preserve it. For a self-report
   the adopted act is the final stage recorded by `harness/loop.py`:
   `record.call_ids[-1]` when the adopted model output is an act. Resolve
   through `IA.InspectionIndex.calls[].call_id` and check the decision or
   decision-after-recall kind, resident, turn and adoption. Debug can trace a
   world action through `DecisionRecord.submission.action.intent.intent_id`
   and `DecisionInspection.outcome_event_ids`. For speech alongside continue,
   use the original submission and the speaker's feedback utterance ID when
   available. A null intent or missing join stays unresolved. Rule turns and
   model fallback turns acquire no adopted model attribution by proximity.
3. **Publication.** Collect frames and boundary records during
   `live_resident.verify` / `harness/replay.py::replay_resident`. Only a
   committed boundary contributes settlements or adopted Watch reports. A
   terminal uncommitted row has no world transition. Include the verified final
   frame once. Preserve packet, event-byte, world and store checks. Serialize
   deterministic UTF-8 bytes, seal their SHA-256 in
   `analysis/v2/export.py::FinishedRun.replay_sha256`, then export IA. This
   direction avoids a circular digest. The importer matches exact replay
   bytes, run ID, final tick and roster and validates the selected shards.
   Watch alone never reads the journal, calls a model or requires IA.

### Size for 432 ticks

Budget uncompressed UTF-8 bytes. With three residents and six trees on the
default 64 × 64 map (`content/worlds/default.toml`), 432 transitions produce
433 frames. Compact serialization of the seven three-resident, one-tree
frames in `backend/tests/fixtures/replay/mechanics.replay.json` is 697–872
bytes per frame. Allowing for five more tree rows, longer IDs, actions and
ground stacks, **about 0.45–0.65 MB** for frames is a planning estimate.
The map and header add roughly 5–10 kB.

For an illustrative event mix of 1,000–3,000 selected WAP rows averaging
300–500 bytes, add 0.30–1.50 MB. At 200–500 bytes per report, up to 330 model
reports in the retained example would add up to about 0.17 MB. This gives a
**rough 0.8–2.3 MB Watch file** for that mix. These are sensitivity assumptions,
not measured event rates or file limits. Measure exact bytes, counts and
longest strings on a repeatable offline export during DE-02.

Debug size depends heavily on call contents. The recorded three-day run had
331 decisions, 343 attempts and 2,092 referenced shards. A budgeting example
at a mean 100 kB per referenced shard would be about 209 MB before the index.
For an actual directory use index bytes plus the sum of distinct numbered
parts' `IA.FilePart.size`. The 8 MiB part and 32 MiB index limits apply to IA,
not to the entire directory. No retained capture was opened for this estimate.
[M14 three-day measurements](../p3.5/M14-gate3.md#replacement-evidence-and-owner-walkthrough) ·
[Evaluation §1](../../spec/evaluation-v0.1.md#1-the-inspection-artifact)

## Version handling and implementation boundary

The picker, drop target and built-in example must enter the same validator.
Parse JSON, read the top-level version, then validate the supported schema
and joins. Suggested refusal text:

- `"0.1"` → “This replay uses the retired 0.1 display format. Open it in
  the archived viewer. For a v2 run, use a new v2 display export.” That value
  occurs on both v1 replays and earlier v2 exports. The version alone cannot
  identify the engine.
- Another string → “Unsupported replay version ‘…’. This viewer supports
  display/0.2.” Missing or non-string → “Missing or invalid replay version.”
  Malformed JSON keeps the parse error. A version-only edit must still fail
  schema or reference validation. A failed import preserves the loaded run.

Keep historical fixture bytes and the archived viewer at `v1-archive`.
Use the handmade `move-and-gather.json`, the P1 mechanics replay and old-format
v2 export as refusal witnesses. Move the **active** sample and positive tests
to independently exported v2 data. Port the invalid and edge cases so they
actually reach v2 payload, map, ordering and range checks after the version
gate. Preserve archive-specific schema and P3 tests against isolated legacy
types. A v1 inspection index cannot enable a legacy replay route.

| Change surface in DE-02 | Work |
| --- | --- |
| `sim/v2/harness/live_resident.py`, new `sim/v2/harness/display.py` | Project verified inputs and seal new outputs in fresh destinations. Preserve capture/implementation pins, the recorded decision loop and all source evidence. |
| New `contract/display_v2.py`; `analysis/v2/export.py` | Closed display DTOs and discriminated payloads. Reuse frame DTOs and WAP terms where their meanings match. Read the new replay for the IA seal and joins. Keep the v1 DTO available to historical consumers. |
| `scripts/gen_types.py`, `frontend/package.json`, new `frontend/src/api/generated/display-v2.{schema.json,ts}` | Generate an additional standalone schema and types. Leave the historical combined and replay outputs reproducible. Both inspection generators and their outputs keep their own schemas. Run all three generators. |
| `frontend/src/replay/{loader,validate,crossField,types,store,loadCoordinator}.ts`, `App.tsx` | Gate by version at load, bind to generated v2 types, validate event ranges, coordinates and typed refs, preserve exact bytes for inspection. The public event sequence may skip WAP sequence numbers. |
| `frontend/src/panels/{eventView,activityView,residentView}.ts`, `render/motion.ts`, `features/v2-inspection/import.ts`, `p3/{inspection,joins,loadState}.ts` | Adapt active summaries, motion, resident selection and IA navigation. Isolate P3 types and archive-only paths. A viewer only labels, formats, indexes and seeks. No new world or dialogue rules. |
| Backend display/inspection tests and frontend schema, loading, viewer, render, store and inspection tests | Update live and fake exporters and active inspection fixture builders that currently use `mechanics.replay.json`. Exercise source attribution and real file loads. Detailed allocation and commands are in [DE-02](DE-02.md). |

No import-linter exemption is needed. Sim coordinates the read from the
verified world and journal. Contract declares wire types. Analysis consumes
sealed public records and never imports sim, engine internals or persistence.
Agents and memory cannot read this observer view. Existing inspection output
remains optional and private to the observer.

## Owner decisions

1. **Version and migration.** Adopt **`display/0.2` for new exports** or
   choose a different distinct literal before generation. Recommend the named
   version and archive routing above. For earlier v2 captures, use fresh
   exports only where their source verification is supported. A historical
   sealed-source converter would be a separate allocation. The paid M14
   implementation/preflight guard checks source identity even on an export.
2. **Files.** Choose **one portable Watch file with optional existing IA
   directory** or a combined file containing private inspector data.
   Recommend separate artifacts so sharing the map does not share requests,
   memory or raw returns. The owner already placed citations exclusively in Debug.
3. **Unsent material.** Omit an unsent section altogether, or **show only
   feedback-confirmed failed speech in an explicitly selected Debug view**.
   Recommend the latter using existing IA records, adding zero private fields
   to Watch. A freely authored, withheld draft needs a new recording decision.
4. **Session and delivery labels.** Choose **pair threads, separate broadcasts
   and independent transfer marks**, or commission persistent session IDs,
   named places and/or evaluated fulfillment links. Recommend the former.
   Show the first/last public line ticks and actual listeners. A pair thread
   can span several engine sessions. “Gave two fruit” requires a transfer.
   “Kept this promise” would require a distinct evidence-backed evaluation.
5. **Physical scope.** Ship **the compatibility island's recorded physical
   frame projection** first or expand to arbitrary starter-pack item instances,
   stores and containers. Recommend the former for DE-02. Mood sheets and
   portraits are art assets. No authoritative mood selector exists for their
   use as statements about a resident.

The data gaps behind D3–D5 are recorded in
[OQ-DE-01-1](../../spec/open-questions.md#oq-de-01-1-production-sources-for-the-viewer-study).
Approval of the display choices allocates DE-02. Any new world or resident
recording semantics need their own task and the frozen-contract change process.
