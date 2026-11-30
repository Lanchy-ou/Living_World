# V2 display envelope

Status: accepted (owner, Gate 3, 2026-11-30), task DE-02. Task DE-03 amends the header in place
to carry the run's need thresholds, under owner decision D4 of `frontend-design-v0.2.md` §8.3.

## Scope and version

A Watch file is one UTF-8 JSON object with `replay_schema_version` equal to
`"display/0.2"`. It represents the compatibility island over a verified,
committed prefix. For new v2 runs this replaces the replay bundle, public
event union and Watch loading, reference and presentation rules in
[the interface contract](interface-contract-v0.1.md) and
[the P1 replay frontend specification](p1-replay-frontend-v0.1.md).
It retains their physical frame, clock, map and condition DTOs. The WAP
and IA protocols have independent versions. The executable field definitions
and generated standalone JSON Schema are
[DisplayReplay](../../backend/src/living_island/contract/display_v2.py) and
[display-v2.schema.json](../../frontend/src/api/generated/display-v2.schema.json).

The picker, drop target and bundled example parse the same file format.
Malformed JSON reports a parse error. A missing or non-string version reports
“Missing or invalid replay version.” Version `"0.1"` reports “This replay
uses the retired 0.1 display format. Open it in the archived viewer. For a
v2 run, use a new v2 display export.” This applies to both historical v1
and earlier v2 exports. Other strings report the unsupported and supported
versions. A recognized version must still pass schema and reference validation.
A refusal preserves the previously loaded replay and tick.

## Header and frames

| Member | Meaning |
| --- | --- |
| `run_id`, `world_id`, `config_hash`, `map_hash` | Verified setup identifiers and SHA-256 pins. The map digest covers its rows joined by LF, including a final LF. |
| `clock`, `condition_bounds`, `map` | Recorded clock, need bounds and map dimensions, rows and terrain legend. Coordinates use zero-based x and y. |
| `need_thresholds` | Required object containing `urgent_satiety_below`, `urgent_hydration_below` and `urgent_stamina_below` from the run's `EffectiveConfig.agents`. Each is an integer within the inclusive `condition_bounds`, in the same units as the resident's need. A need is low at or below its recorded threshold. Health has no threshold. |
| `residents` | Sorted unique roster. Each row carries `id`, `display_name` and configured `control` (`model` or `rule`). A model resident can fall back on a particular turn. |
| `frames` | Consecutive snapshots from tick zero through the verified final tick inclusive. Each resident has position, alive state, satiety, hydration, stamina, health, held fruit, nullable canteen servings and nullable active action. Zero servings identifies a held empty canteen. A null value means the resident does not hold it. |
| Frame contents | Tree IDs, positions and stocks, fruit piles by tile, nullable ground canteen with servings, and corpse IDs, resident IDs and positions. The active action carries intent ID, action type, start tick and nullable remaining ticks. |
| `frames[].event_range` | Zero-based `first_index,count` into `events`. Ranges partition the array in order by settlement tick. A frame can have zero events, including a static opening frame. |

## Public events

Rows copy WAP `event_id,tick,seq_in_tick,type,actor_id,target_id,intent_id,llm_call_id,caused_by_event_ids`.
Nullable identifiers retain their recorded values. IDs have the WAP run prefix,
ten-digit tick and six-digit sequence separated by colons. Rows are strictly
ordered by tick and original sequence. Filtering can leave gaps. A cause may
refer to a WAP event excluded from Watch. A public cause precedes its effect.

| Type | Payload fields |
| --- | --- |
| `utterance_spoken` | `utterance_id,addressee_id,speech_act,text,terms,in_reply_to` |
| `utterance_heard` | `utterance_id,listener_id` |
| `agreement_accepted` | `agreement_id,proposal_id,acceptance_id,terms` |
| `item_transferred` | `item_id,archetype_id,quantity,from,to,via,owner_before,owner_after` |
| `resident_moved` | `from,to,step_cost_units` |
| `action_started` | `action,verb,turn_id,duration_ticks` |
| `action_succeeded` | `action` |
| `action_failed` | `action,verb,failure_code` |
| `action_stopped` | `action,verb,by,reason` |
| `act_settled` | `verb,rule_id,kind,at,failed_check,phenomena` |
| `resident_died` | `resident_id,position,cause` |
| `corpse_created` | `corpse_id,resident_id,position` |

A spoken row also carries `speech_origin` beside the payload. The emitting
submission and configured controller establish rule authorship or the model
resident's recorded model/fallback disposition. Preserve original text,
including an empty string. Label an empty rule or fallback line as a rule
template. Render act and terms outside the quote. Each hearing joins the
same-tick spoken ID to its actual listener. A line can have zero listeners.
Pair threads summarize addressed lines, first/last line ticks and recorded
listeners. Broadcasts have a null addressee and stand separately.

An accept or refuse quotes its earlier proposal by `in_reply_to`. Direction
comes from the WAP terms' `promisor_id,promisee_id`, with nullable `due_tick`.
The `what` variants are `give_item` (an exact item ID or an archetype and
quantity), `return_item` (item ID), `be_at` (position) and `contribute`
(process ID and work ticks). An agreement identifies its proposal, accepting
line and the same obligation. A delivery mark requires one recorded
`item_transferred` with `via="give"` and two `held` endpoints. Endpoints
carry `kind,id`; other kinds are `tile,in,store`. Read giver and receiver
from those endpoints. A transfer has no recorded agreement ID.

## Dated self-reports

`self_reports` is ordered by `tick,resident_id,turn_id`. One row records a
committed adopted model act with an intention update or supplied intent reason.
It carries that decision's `tick,resident_id,turn_id`, the final adopted act
`call_id`, `intention` and nullable `reason`. Preserve the exact author's
words. A set updates the dated intention, a clear ends it and null supplies no
update. Show a reason at its decision tick. A continue turn may update an
intention and has no intent reason. Rule turns, fallback explanations and
unadopted outputs supply no rows. A decision observed at tick *t* can generate
a public utterance only upon emission at settlement *t+1*.

## Publication and optional inspection

Verification checks the recorded packets, settlement bytes, world and store.
Only committed boundaries contribute reports and settlements. The replay
contains the final physical frame exactly once. The producer serializes
deterministic compact UTF-8 JSON, hashes those exact bytes and binds the
inspection seal to the digest. An uncommitted terminal attempt contributes
no public rows.

Watch works from the replay alone. Debug accepts an optional IA directory
bound to the exact replay SHA-256, run ID, final tick and roster. Import
checks the index and numbered parts. Reading a shard verifies its digests.
A report's adopted act resolves by call ID, resident, turn, decision tick,
kind and outcome. A cited fragment resolves to the adopted attempt's sent
manifest and the stored part with the same content hash. Citation is an
attribution by the resident. A Debug request for failed speech uses the
committed submission and the same speaker's feedback one boundary later
with a failure code and null utterance ID. Missing evidence leaves the join
unresolved. Prompts, memory fragments, rejected outputs, attempted speech
and terminal records are private inspection material. Watch has no field
for withheld drafts, private messages, evaluated fulfillment or mood.
