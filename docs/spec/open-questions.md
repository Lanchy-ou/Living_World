# Open Questions

Add an entry whenever the spec is missing or ambiguous. Do not invent rules or numbers:
record the question, make the smallest reversible assumption, and flag it in your handoff.

## CR-006: P305-U3 Unicode schema compatibility (approved 2026-11-13)

Current rule: cognition pins `p3-actions/0.1`; the provider must send its schema
unchanged. The first registered live smoke rejected the schema's surrogate-range
regex. P3-04 cannot repair the shared schema by rewriting its outgoing wire.

Owner disposition: explicitly approved the central U3 offline repair scope on
2026-11-13. P3-02 owns `p3-actions/0.2`, using the proposed all-ASCII scalar regex
while preserving proposal DTOs, Unicode/length semantics and existing actions.
Apply the marked amendments in resident-cognition and llm-decision. P3-04 then
verifies exact request/counter mapping against the reviewed dependency.

Options considered: (1) equivalent shared-schema version, (2) adapter-local rewrite,
(3) remove provider constraints. Adopt option 1; options 2/3 would hide schema
identity changes or weaken the agreed contract. Scope includes the necessary
version/pin fixtures and independent review, not unrelated fixes such as P305-U1.

Compatibility: original 0.1 artifacts and registrations stay immutable and replay
under exact original source pins. New 0.2 code may fail closed on old versions;
no silent conversion or mixed-version heuristic is allowed. World, P1/P2 and
resident behavior rules remain unchanged. Full-string and exhaustive scalar tests
are prerequisites; offline compatibility is not a successful hosted trial.

Authorization excludes main publication, new live trials, allocation changes and
additional budget. P305-U3 remains open until the approved offline repair and
independent review complete; M9 still needs a separately authorized successful
replacement trial. See [U3 record](../tasks/p3/P305-U3.md).

## CR-007: P305-R1 linked replacement smoke authorization (approved 2026-11-13)

Current rule: each of six M8 slots binds once. The original smoke slot is issued
and complete. The owner approved development and independent offline review of
one explicitly linked replacement. Alternatives of resetting the original slot,
adding an independent grant or borrowing another slot were rejected.

The evaluation/persistence implementation may add one separately recorded
authorization for `p3-smoke-u3-r1.s1292387875`. It retains the original approval,
binding, completed allocation and settled debits, and pins the replacement's
immutable registration hash and caps. Under the same repository-wide enrollment
lock, durably bind the exact candidate before creating its authority, then mark
issuance before live use. Repeat, concurrent or crash-retried operations may
complete only that exact initialization. Missing or corrupt durable authorization
or issued allocation refuses live access. A separate guard beside the original
pilot approval detects combined loss inside the authority root. Run/resume, fake
and replay cannot issue
an authorization. No old registration, receipt, replay or ledger is rewritten.

The old case charged 14 attempts, 340192 input tokens, 28672 output tokens and
909760 micro-CNY. The replacement caps are 34 attempts, 1114112 input tokens,
69632 output tokens and 2785280 micro-CNY. Check component-wise old debits plus
new caps against the original smoke slot. Other slots retain their caps, and
the total ceiling remains 150000000 micro-CNY. Provider-reported overruns retain
their existing failure and accounting semantics.

Approval covers implementation and offline review. The final source and
registration hashes and caps require separate explicit owner approval before
creating the real authorization or dispatching. Historical V-05 remains FAIL.
See the [task card](../tasks/p3/P305-R1.md).

## CR-008: P305-R2 counter 0.4 smoke authorization (approved development)

The owner approved offline implementation and review of one further linked
smoke after the original and CR-007 trials closed. It uses counter 0.4, the
original seed and 24-tick horizon, and only Ella as primary LLM. The separate
authorization binds the exact new registration and completed CR-007 allocation,
whose authorization in turn binds the original allocation. Keep all prior
registrations, records, guards, receipts and ledgers intact.

The cumulative smoke attempt ceiling is 50, including the 16 already charged.
The new case may reserve at most 34 attempts and 3000000 micro-CNY. Keep
the original aggregate smoke input, output and money envelopes. Cap the new
case at 1114112 input tokens (34 times B-05) and 69275 output tokens (98304
minus the two prior settled output charges of 28672 and 357). Per-request
B-05 remains 32768. Other pilot allocations and the 150000000 micro-CNY
ceiling remain in force.

Use the existing exclusive enrollment lock and separate authorization and
guard files for this exact case. Reuse only the same interrupted initialization.
Refuse lost, changed or unsettled history, conflicting registrations, and
consumed allocations. The owner must separately approve the final code and
registration hashes and caps before creating real authorization or using
credentials and dispatch. See [P305-R2](../tasks/p3/P305-R2.md).

## CR-009: P3.5 world–agent protocol, v2 lane (approved 2026-11-17)

Status: **approved by the owner on 2026-11-17: option A.** Source:
[ADR 0007](../adr/0007-world-agent-protocol.md) D8 and the
[P3.5 plan](../plans/p3.5-implementation-plan-v0.1.md) §7. The design passed
independent review ([P3.5-00 review](../tasks/p3.5/P3.5-00-review.md), rounds
1, 2 and 4). The owner decides this CR before ADR 0007 is accepted; the
successor spec `world-agent-protocol-v0.1.md` is written and frozen after both.

**Current rule.** The v0.1 protocol is frozen (interface-contract header):

- Actions: 11 `ActionType` values, one target kind and one parameter model each
  (IC §2.4, `ACTION_SHAPES` in `world/protocol.py`), 17 failure codes (IC §4),
  and legality and effects in engine code (WR §4.2).
- Plans: one decision returns an `ActionPlan` of 1..`max_plan_actions` intents,
  which the runtime executes without asking again (AG-02, AI §3.2).
- Interrupts: the world interrupts a running action for an urgent need, direct
  speech or a new sighting, and deferred triggers request a replan at the next
  idle boundary (WR §4.3, §4.4; IC §2.2, §2.5 `InterruptionReason` and
  `DecisionTrigger`; AG-03).
- Speech: `talk` is an action lasting `talk_ticks`, with four speech acts; a
  `request` carries only an item request (IC §2.4, §2.5; WR §4.2).
- Ownership: no theft (WR §4.2).
- Perception: fixed fields for two resources and one tool (IC §2.2).

**Requested rule.** A new versioned v2 lane, as CR-005 added the P3 lane. The
v0.1 specs stay unchanged as the v1 record. Per ADR 0007:

1. Actions: kernel actions `move_to`, `give`, `pick_up`, `drop`, `wait`,
   `inspect` and `contribute`, plus one generic `act` (verb, target,
   instruments, inputs, closed parameters per verb) resolved against a content
   rule library. `gather`, `eat`, `drink`, `fill_canteen`, `rest` and `sleep`
   become rules; the resident chooses its sleep length within world bounds
   (D2).
2. Turns: one action or `continue` per turn, plus an optional utterance; no
   world-side plan queue. Intentions, mute lists and memory citations stay on
   the agent side and never reach the world (D7; ADR 0013 D2, D3).
3. Interrupts: none from the world. Only hard stops end an action (death,
   fainting, exhaustion, missing inputs or target, blocked path). Speech,
   sightings, need bands and progress are notifications that offer a turn.
   Each rule declares `on_interrupt` (D6).
4. Feedback: kernel precondition failures keep failure codes. `act` returns
   observed phenomena only, including a near-miss phenomenon. The objective log
   records `rule_id` or `attempt_unmatched`, which residents never receive
   (D5).
5. Perception: property descriptors with declared observability (`visible`,
   `on_inspect`, `on_use`) and apparent values; process entities with coarse
   progress; other residents' attempts within perception range; and
   `explored_static_tiles`, kept as world-delivered static map data (D4, D6,
   D10).
6. Speech: an utterance that any turn may carry, keeping hearing range,
   dialogue sessions, the turn cap and reply checks. Agreements carry
   structured terms from a closed, checkable set and need explicit acceptance;
   they are recorded as objective facts and never enforced (D10).
7. Ownership is recorded but restricts nothing (ADR 0008 D6).
8. The model-facing schema is generated from the protocol version, the verb
   vocabulary and the reference kinds only, and is sent once (D7).
9. Migration (D8):
   - A v1 compatibility pack expresses the 11 v1 actions on the v2 kernel.
     Equivalence is checked on a projection for a fixed seed set, against v1
     projections committed as fixtures.
   - The rule-based policy runs through a perception adapter and an intent
     adapter, and reproduces the v1 interrupts on its own side.
   - The last v1 commit is tagged. v1 runs replay from that tag only, and the
     v2 code base keeps no v1 engine. Unknown versions are refused, with no
     implicit migration.

Scope: this CR covers the world–agent protocol and the world rules it changes
directly (WR §4.2–§4.4). The other successor specs of plan §2 supersede their
v0.1 specs for new work when each is accepted; they change no world-facing
contract beyond this CR.

**Impact.**

- Code: a new v2 protocol and engine in `world`; adapters and the new decision
  loop in `agents`; turn scheduling in `sim`; new contract models and
  regenerated frontend types; new save, replay and event versions; the viewer
  renders v2 events and process entities. The module boundaries of AGENTS.md
  are unchanged.
- Tests: v2 gets its own invariant tests. Once the v1 engine is removed, the v1
  tests and the P1/P2 reference hashes run only at the archive tag; the
  committed projections keep the equivalence check running.
- Runs: the P3 lane depends on the v1 protocol, so it leaves the current code
  base together with the v1 engine. After that, P1–P3 runs replay only from the
  tag. Deferred P3 work keeps its disposition (plan §10); nothing is restarted.

**Options.**

- **A (recommended): a v2 lane without the v1 engine**, as above. One engine to
  maintain; history stays verifiable through the tag and the committed
  projections.
- **B: a v2 lane that keeps the v1 engine beside it.** Old runs replay on the
  current code, but two engines and two event catalogs must be maintained and
  tested, and every shared change puts the frozen hashes at risk.
- **C: amend v0.1 in place.** Rejected: it rewrites frozen specs, breaks the
  recorded replays of P1–P3, and still makes every new material a protocol
  change, which the design exists to avoid.

**Left to the spec, not decided here:** the exact DTOs; the verb, property and
phenomenon vocabularies; the event catalog; hard-stop priorities; sleep-length
bounds; agreement terms (ADR 0007 Q1–Q13); the equivalence projection and seed
set (Q9); when the v1 engine is removed, which the M12 task cards set and never
before the projections are committed; and whether the viewer keeps loading v1
replay bundles.

**Approval covers** the v2 lane under option A and writing
`world-agent-protocol-v0.1.md`. It does not freeze any v2 shape (the spec does,
after Gate 2), does not authorize live model calls or budget, and does not
remove v1 code before the M12 conditions are met.

**Recommendation:** approve option A.

**Owner disposition (2026-11-17):** option A approved, within the approval
scope above. ADR 0007 may now be accepted; `world-agent-protocol-v0.1.md` is
written and frozen after that.

## WAP-23: sleeping stamina control (approved 2026-11-19)

The owner approved the P3.5-PR-03 fixture clarification. v1 sleep raises
stamina and applies no stamina decay, so a downward stamina crossing while
asleep cannot occur. Keep an awake stamina crossing that emits
`URGENT_NEED`. Use a sleeping control that raises stamina and emits no
trigger. Keep within-band awake and asleep crossing fixtures for both
satiety and hydration. This disposition applies to the v1 fixture
assertions under the existing CR-011 registry.

## CR-011: compatibility profiles, legacy triggers and apparent action views (approved 2026-11-18)

Status: **approved by the owner on 2026-11-18 (A, B and C)** for SP-01 Rework 2.
The [world report](../tasks/p3.5/P3.5-SP-01-review-world.md) R2-B01–B03/B10
and [resident report](../tasks/p3.5/P3.5-SP-01-review-agent.md) R2-B02/B04/B12
supply the counterexamples. Amend the frozen [protocol](world-agent-protocol-v0.1.md)
in place. Keep CR-010 annotations and the existing version (no v2 artifacts).

| Clause | Previous contract and failure | Approved amendment and affected consumers |
|---|---|---|
| A | §11.2 admitted parameter ranges. A valid unlisted v1 canteen with 3999 servings exceeds the pack's bound and its descriptor cannot encode the count. | Limit equivalence to the enumerated, hash-pinned default, P2 inputs and committed fixtures in starter content §4.7. Preserve the P2 seed matrix and both §11.3 scripted-intent exceptions. |
| B | §11.2 passed entity novelty through and allowed only the bridge to join speech. A moving recipient's first held fruit can interrupt a v2 policy alone. | Both policy modes derive v1 novelty and deferred triggers from the authorized v1 projection, with checkpointed receipts, queue and cursor. Visible mode privately joins its own speech and action feedback. |
| C | §5.4 lacked a common sample clock, a self-target and a receipt witness after merge. Terminal feedback lacked a safe non-item target look. | Freeze apparent use and target looks at start, filter each phase for the watcher at delivery, and show successful received portions to the observing recipient. Memory reads only the delivered projection. |

**Options and recommendation.** For A, keeping an open v1 parameter
range would require pack-specific descriptor generation and bounds for that
range. For B, passing v2 novelty through loses v1 identity and queue timing.
For C, sampling every field at settlement loses consumed or merged inputs;
reading private transfer events in memory crosses the perception boundary.
The owner selected the pinned registry, independent legacy projection and
start-look/delivery-visibility design in the table above.

Impact: protocol §§4.1, 5.1, 5.4, 11.2–11.3 and WAP-34–37. M12 implements
the fixtures. Round 3 checks these amendments and resulting consistency.

## CR-010: protocol amendments from the P3.5-SP-01 review (approved 2026-11-18)

Status: **approved by the owner on 2026-11-18: A1 and B1; C is part of the
approved compatibility alignment.** Source: the P3.5-SP-01 Gate 2 reviews
([world track](../tasks/p3.5/P3.5-SP-01-review-world.md) B01, B03, B14;
[resident track](../tasks/p3.5/P3.5-SP-01-review-agent.md) B11, B13). The
amendments are applied in place to the frozen
[world–agent protocol](world-agent-protocol-v0.1.md), marked `[CR-010]`, as
CR-005 amended the P3 specs. No v2 code, run or replay exists yet. The round-2
Gate 2 of P3.5-SP-01 checks the amended text.

**A. Sight while asleep in the compatibility pack.**

- *Current rule.* §5.1: while not awake, the senses are off, in every pack.
- *Problem.* v1 builds every living resident's sight at every boundary, asleep
  or not, and suppresses only hearing (`world-rules-v0.1.md` §5.4 step 6,
  `world/observation.py`). Example: Ella sleeps next to Ryan, who dies. In v1
  she gets a receipt and a `NEW_SIGHT` for the corpse while asleep; with the
  senses off she sees it only on waking, so the rule policy gets a different
  trigger set and can later act on different receipts and explored tiles. The
  compatibility pack then cannot reproduce v1 (§11.3). Sleeps are frequent in
  the P2 matrix.
- *Options.* **A1 (recommended):** a pack flag `sight_while_asleep`, set only by
  the compatibility pack; hearing and observed actions stay off, and the
  starter pack keeps the senses off. A2: a third domain exception in §11.3;
  rejected, because the P2 matrix reaches it often and the equivalence check
  would fail broadly. A3: the bridge keeps a private v1 sight shadow; rejected,
  because the bridge would read world state beyond the policy's own results.

**B. Items in use are visible to the actor and to watchers.**

- *Current rule.* §5.4: `visible_items` shows only items in the watcher's
  `visible_entities` or own inventory. Another resident's held items are never
  there, so the items used by a held-item `act` are never seen. Observations
  carry no phase. An actor's own feedback does not list the stacks a by-kind
  choice took.
- *Problem.* A watcher of a vine cord snapping sees "combine, snaps" with no
  cord, so watching cannot teach the difference between vine and grass,
  contrary to ADR 0007 D10 ("the visible items used"). Skill evidence cannot
  tell which looks a by-kind input used across stacks, and a watcher cannot
  tell a start from a settlement of one intent.
- *Options.* **B1 (recommended):** an `ItemUse` view (apparent view, role,
  quantity) in `running_action.items` and `ActionFeedback.items_used` for the
  actor, and in `ObservedAction.visible_items` with a `phase` for watchers,
  at the same range as items on the ground. B2: the same, but only at close
  range; learning by watching becomes rarer. B3: no change; watching cannot
  teach materials.

**C. When a hard stop is found (clarification).**

- *Current rule.* §4.4: when several stops apply at one boundary, the first in
  the priority list is reported.
- *Problem.* v1 settles a blocked step during progress and finds exhaustion
  after the tick's physiology (world-track B01). Read literally, "one
  boundary" could let a later death in the same tick replace a blocked step,
  which v1 never does.
- *Rule.* The priority applies among stops found at the same check. A stop
  found during progress (`PATH_BLOCKED`, or `EXHAUSTED` when an action would
  progress with no stamina) ends the action there. The others are found
  together after the tick's physiology: `DEATH`, `FAINTED`, `EXHAUSTED` of an
  unfinished action whose stamina reached zero, `TARGET_GONE` and `WOKEN`.
  This changes no v1-visible outcome; it is the wording the approved
  compatibility alignment needs.

**Impact.** Spec text only: WAP §4.1, §4.4, §5.1, §5.3, §5.4, §9 and tests
WAP-01, 04, 08, 14, 23 and the new WAP-31 to WAP-33. The world-engine,
memory-formation, decision-loop and evaluation specs use the new fields. No
artifact exists under `wap/0.1`, so the schema version is unchanged.

**Approval covers** these three amendments only.

**Owner disposition (2026-11-18):** "All as recommended" on the P3.5-SP-01
fix plan, whose points 1 and 2 are A1 and B1. C is the wording needed by the
approved v1 alignment of the compatibility pack; the owner confirms it with
the freeze of the P3.5 specs.

## Question register

| ID | Date | Raised in task | Question | Assumption made | Status |
|---|---|---|---|---|---|
| OQ-001 | 2026-11-08 | P0-01 | The product doc names a module `interface` (player interaction, saving, observation, debugging) but the P0-01 structure has no such package; its responsibilities are spread over `sim`, `persistence` and `contract`. Is a separate `interface`/API package wanted later (FastAPI)? | None; no `interface` package created. | open |
| OQ-002 | 2026-11-08 | P0-01a | Memory import-linter contract has `unmatched_ignore_imports_alerting = "none"` because no memory module imports `world.protocol` yet. | Keep `none`; switch to `error` when the first memory module imports `world.protocol`. | open |
| OQ-003 | 2026-11-08 | P0-02 | Content-validation and engine tests listed in world rules §8 are P1 work. | None; only a minimal content test (`test_default_content.py`) is added in P0-02. | closed (P1 delivered the §8 tests; M4, 2026-11-09) |
| OQ-004 | 2026-11-09 | P1-01a | World Rules §1.2 says cue coordinates must match "the respective symbols" but only `M` maps to a cue. Are other cue kinds allowed? | `CueConfig.kind` accepts only `damp_moss`, and exactly one cue must sit on the single `M`. | accepted (owner, M1, 2026-11-09) |
| OQ-005 | 2026-11-09 | P1-01a | "Need-band cutoffs are four strictly increasing interior values" (World Rules §1.1): is the upper bound strict? | Require `min_value < a < b < c < d < max_value`. | accepted (owner, M1, 2026-11-09) |
| OQ-006 | 2026-11-09 | P1-01a | The `.map` grammar says LF line endings but not whether the last row needs one; the map hash includes a final LF. | Every row, including the last, must end in LF (the default map does). | accepted (owner, M1, 2026-11-09) |
| OQ-007 | 2026-11-09 | P1-01a | Several fields have no declared range (goal `priority`; social counters). | Unspecified counters are nonnegative; `priority` is any integer. (Rework 1: the payload `action_type`/`failure_code` narrowing was removed; they are `string` per IC §3.2.) | accepted (owner, M1, 2026-11-09) |
| OQ-008 | 2026-11-09 | P1-01a | AI §6 requires one pending packet per living actor but does not say whether `runtime_states` covers dead residents too. | `runtime_states` holds exactly one entry per world resident (alive or dead), in `actor_id` order; pending packets cover living actors only. | accepted (owner, M1, 2026-11-09) |
| CR-001 | 2026-11-09 | P1-01a (G2-06) | Change request (plan §7): does IC §4 "invalid parameter shape → bounded failure" conflict with `ActionIntent` rejecting malformed shapes at construction (AI §3.1 layer 1)? | Owner-approved option A: IC §4 covers well-formed DTOs with invalid values (bounded world failure); malformed shapes cannot be constructed and are `INVALID_PLAN` in agents. Clarification added to IC §4, marked `[A1]`. | closed |
| OQ-009 | 2026-11-09 | P1-01b | Replay-frontend §4.4 lists five resident-reference payload fields (`resident_id`, `from_id`, `to_id`, `listener_id`, `addressee_id`) but `god_intervention_recorded.recipient_id` is also a resident reference, and `actor_id`/`target_id` are not classified. | Validators require `actor_id` (when non-null), the five listed fields and `recipient_id` to be declared residents; `target_id` is not checked (it may name a tree, pile or canteen). P1-08's resident filter should include `recipient_id`. | accepted (owner, 2026-11-09) |
| OQ-010 | 2026-11-09 | P1-01b | Replay-frontend §2.2 says only "a single UTF-8 JSON file"; the byte format of `replay.json` (key order, whitespace, trailing LF) is not fixed, yet fixtures need one. | Shared fixtures use IC §6.3 canonical encoding plus exactly one final LF. The validators do not depend on key order or whitespace; P1-07 may choose the exporter format. | accepted (owner, 2026-11-09) |
| OQ-011 | 2026-11-09 | P1-01b | §2.3 lists the cross-field rules but not a few checks the models need. | Added only checks that restate existing rules: clock bounds (World Rules §1.1: `tick_minutes` divides 1440, `day_start_hour < day_end_hour`); `config_hash`/`map_hash` are SHA-256 hex (IC §6.3); payload `tree_id` resolves to a declared tree; `utterance_spoken.utterance_id` equals its event ID and `in_reply_to`/`utterance_heard` cite an earlier `utterance_spoken` (a `request` for replies; IC §3.2, World Rules §4.2); coordinates inside event payloads are inside the map. | accepted (owner, 2026-11-09) |
| OQ-012 | 2026-11-09 | P1-01b | IC §3.1 says `world_initialized` is the first event at tick 0 and its payload repeats `config_hash`/`map_hash`; §2.3 did not require the bundle validator to check either. | Decided by the owner (P1-01b rework 1): the first event must be `world_initialized` at tick 0 and its `config_hash`/`map_hash` must equal the bundle's. Implemented in `ReplayBundle._check_initialization_event`. | closed |
| OQ-013 | 2026-11-09 | P1-01b | JSON numbers carry no int/float type in the browser: Ajv2020 accepts `1.0` as `integer`, while the backend's strict models refuse it. | Accepted limitation. Fixture `schema__float_where_integer` uses `1.5`, which both refuse. P1-08 should not claim to detect `1.0`. | accepted (owner, 2026-11-09) |
| OQ-014 | 2026-11-09 | P1-02 | The frozen observation ports carried neither the static map nor the config, yet LOS, costs, radii and descriptor thresholds need both. How should the port bodies get content? | Resolved by CR-002(a): `begin_observation_tick(state, completed_tick, content)`; the accumulator keeps a private deep copy and `observe_step` / `finish_observation_tick` read content only from it. The earlier global registry is deleted. | closed (CR-002) |
| OQ-015 | 2026-11-09 | P1-02 | World Rules §4.1 lists cues among visible entities while Interface Contract §2.2 also gives them `environmental_cues` with a detail level. Which array carries a cue? | Both. A cue in sight is an ordinary `cue` entity in `visible_entities` (signs `[]`, band and quantity null), or in `transient_sightings` when seen only at an intermediate step; `environmental_cues` keeps the highest detail seen. A cue is exposed only if its tile is visible (radius + LOS); it is `near` when also within `cue_detail_radius_tiles`, else `distant` (generic text, `direction=null`). (Reverses the first P1-02 assumption, per Gate 2 G2-04.) | accepted (owner, 2026-11-09, P1-09) |
| OQ-016 | 2026-11-09 | P1-02 | Interface Contract §2.2 says a ground canteen "appears as `canteen`" but does not give its `entity_id`. | `entity_type="canteen"` with `entity_id` equal to the unique item ID (`canteen_01`); a carried canteen appears only in its holder's `own_inventory`. | accepted |
| OQ-017 | 2026-11-09 | P1-02 | Interface Contract §2.1 counts own identity/inventory as receipt exposure "(including a newly received canteen)" but gives no receipt shape or position, and does not say whether it is a NEW_SIGHT. | At every boundary each living actor gets a receipt for itself (`resident`, own tile) and, if carrying it, the canteen (`canteen`, own tile). The first exposure of an inventory canteen ID against the tick-start baseline (e.g. received by `give`) is a NEW_SIGHT; tick zero is suppressed and self is never counted. (Reverses the first P1-02 assumption, per Gate 2 G2-05.) | accepted (owner, 2026-11-09, P1-09) |
| OQ-018 | 2026-11-09 | P1-02 | World Rules §4.2 makes a `move_to` target outside "known passable or one frontier tile" an `INVALID_TARGET`, while §5.3 gives `PATH_BLOCKED` for an impassable target. What does the pure path search return? | `find_path` is pure and follows WR §5.3: an unexplored frontier target (adjacent to an already explored passable tile; the start is not implicitly explored) is always routed with grass cost whatever its real terrain, and its passability and actual cost are decided at execution (P1-04); a known (explored) impassable target is `PATH_BLOCKED`; a target neither explored nor an adjacent frontier, or unreachable, is `NO_PATH`. Mapping to `INVALID_TARGET` and the start-time eligibility check belong to P1-04. | closed (superseded by OQ-041, owner 2026-11-09) |
| CR-002 | 2026-11-09 | P1-02 (G2-02, G2-06) | Change request (plan §7): (a) the observation ports have no content argument; (b) WR §1.1 requires ID uniqueness only per domain, so a resident and a tree can share an ID and the entity namespace breaks. | Owner-approved: (a) `begin_observation_tick(state, completed_tick, content: WorldContent)`, accumulator keeps a deep copy, registry deleted, plan §2.1 updated `[CR-002]`; (b) `EffectiveConfig` rejects any ID shared across resident, fruit tree, cue and canteen IDs, and any ID starting with `ground_fruit@` or `corpse@`; one line added to WR §1.1 `[CR-002]`. | closed |
| OQ-019 | 2026-11-09 | P1-03 | IC §3.1 gives every event `actor_id` and `target_id` but the catalog (§3.2) does not say which fact type fills which. The rule functions return facts without IDs and must still name them. | Rule facts carry `actor_id` = the resident concerned and `target_id` = the thing affected: `fruit_regrew` actor null, target tree ID; `condition_updated` and `stamina_action_cost_applied` actor resident, target null; `canteen_filled` actor holder, target canteen ID; `resident_died` actor resident, target null; `corpse_created` actor resident, target corpse ID; `item_dropped` actor resident, target `ground_fruit@x,y` or the canteen ID. P1-04 passes these straight to `append_fact` and may override them by change request. | accepted (Gate 2 / owner, P1-03 rework 1) |
| OQ-020 | 2026-11-09 | P1-03 | WR §3 says a sleeping resident "above both configured recovery thresholds" recovers health, but the parameters are named `health_recovery_min_satiety` and `health_recovery_min_hydration`, which could mean at-or-above. | Follow the WR text: strictly above, checked on the values after metabolism. | accepted (Gate 2 / owner, P1-03 rework 1) |
| OQ-021 | 2026-11-09 | P1-03 | `stamina_action_cost_applied.amount` and `condition_updated` emission rules are not stated: is `amount` the configured cost or the clamped amount actually deducted, is a zero cost emitted, and is `condition_updated` emitted when nothing changed? | Owner decision (P1-03 rework 1): `amount` is the actual deduction after clamping, taking awake decay first, then the movement cost, then the gather cost, each clamped at the minimum; an actual deduction of 0 emits no fact. `condition_updated` is emitted once per resident per tick (values before phase 2 versus after phase 5) only when some value changed. Cost facts precede the combined condition fact. | closed |
| OQ-022 | 2026-11-09 | P1-03 | WR §4.3 has an unfinished action emit `action_interrupted(reason=DEATH)` on death, while IC §3.2 orders the death facts `resident_died`, `corpse_created`, `item_dropped`. Where does the interrupt fact go relative to them? | `apply_death` emits only the three death facts and returns the cancelled `ActiveAction` so P1-04 can build the `ActionResult` and interrupt fact; their position in the sequence is P1-04's decision, to be recorded on the P1-04 card before the event order is wired. | closed: placement confirmed by owner in P1-04 (phase 5, after the death facts, caused by resident_died) |
| OQ-023 | 2026-11-09 | P1-08 | The generated schema types `payload` as an `anyOf` of the 25 payload models, so a payload shaped for another event type passes the schema; the backend refuses it in `WorldEvent`, but there is no shared invalid fixture for it. | The viewer checks each payload against the generated `<Type>Payload` definition named by the event type (kind `event_payload`), reusing the same schema. Covered by a viewer-local test only. Suggest adding a shared `event_payload__type_mismatch` fixture through a change request (plan §7). Adding that shared fixture is deferred to P1-07, which owns export/import parity. | closed (P1-07 shared fixture) |
| OQ-024 | 2026-11-09 | P1-08 | Shared fixture `condition_bounds__min_value_float` (`min_value: 0.0`) must be refused by the backend but `JSON.parse` cannot distinguish `0.0` from `0` (OQ-013). FE-T12 asks every shared invalid fixture to be refused by the browser. | The browser accepts that one fixture, and a test asserts and documents this; all other shared invalid fixtures are refused. The viewer does not claim to detect integral decimals. Owner decision: accepted as a browser limitation under OQ-013; FE-T12 parity exempts integral-decimal fixtures only, via one explicit exemption list. | accepted (owner, 2026-11-09) |
| OQ-025 | 2026-11-09 | P1-08 | The spec gives no values for display-only constants. | Chosen locally and kept out of data and rules: terrain and object colours, an 8-colour resident palette, resident letters A.. by declared index, night overlay alpha 0.38, 2x2-style grid for sprites sharing a tile, and the event list rendering a 150-row window around the current tick. | accepted (owner, 2026-11-09) |
| OQ-026 | 2026-11-09 | P1-05 | AI §6 permits output directories with no run artifacts, but does not name every artifact or specify whether unrelated entries may coexist. | Accept a missing or empty output directory. Refuse existing entries and paths inside the source directory to protect source bytes and mtimes. | accepted (owner, 2026-11-09) |
| OQ-027 | 2026-11-09 | P1-05 | AI §4.2 and §6 specify policy-input hashes but do not name a retained script file or locate an external source trace on resume. | Use `script.json` for the retained script. The caller supplies the recorded-policy trace directory explicitly. Paths serve as locators and the saved hashes determine identity. | accepted (owner, 2026-11-09) |
| OQ-028 | 2026-11-09 | P1-05 | AI §6 records the origin run ID and cursors without a directory locator. How should a continuation used as a later resume source resolve its ancestor event history? | Let the caller supply the ancestor prefix in emission order. Verify the prefix with the source segment up to the saved event cursor. Defer discovery and wiring to P1-06. | accepted (owner, 2026-11-09) |
| CR-003 | 2026-11-09 | P1-04 (G2-01, OQ-040) | Change request (plan §7): `create_engine` receives only WorldState, so after restore it cannot prove historical event IDs or recover pre-checkpoint request utterances; a reply to such a request diverges from an uninterrupted run (WR §8.7, AI-08). | Owner-approved option A: `create_engine(content, restored_world, history=())` takes the verified event prefix; required on restore (length = `event_log_cursor`, same run_id), used read-only to rebuild the event-ID and request indexes; WorldState and contract unchanged. Plan §2.1 updated `[CR-003]`. Implemented in P1-04 rework 1; sim wiring in P1-06. | approved |
| OQ-040 | 2026-11-09 | P1-04 | Change request: create_engine receives only WorldState, whose cursors cannot prove that a historical event ID exists or recover a request's speaker, addressee and speech act. Exact historical replies and causal validation after restore require evidence. | CR-003 supplies the verified event prefix on restore to rebuild event and request indexes. | resolved by CR-003 |
| OQ-041 | 2026-11-09 | P1-04 | OQ-018 leaves move_to failure mapping to this task. | Non-frontier unexplored and out-of-bounds targets fail INVALID_TARGET. Explored impassable targets fail PATH_BLOCKED at start. An eligible frontier target is probed during execution and can fail PATH_BLOCKED there. A disconnected eligible target fails NO_PATH. Moving to the actor's own tile succeeds with zero steps. | accepted (owner, 2026-11-09) |
| OQ-042 | 2026-11-09 | P1-04 | The init fact names an initial snapshot hash but gives no point in initialization for hashing. | Hash the canonical committed tick-zero WorldState including seeded visibility and event cursors. | accepted (owner, 2026-11-09) |
| OQ-043 | 2026-11-09 | P1-04 | WR does not explicitly say what giving to oneself means, or how a submitted action from a dead resident can take invalid_attempt_ticks without physically acting. | Reject self-give as INVALID_TARGET. A submitted DEAD attempt can carry its countdown, with no physical activity, inventory access, packet or decision. Sim only submits for living residents. | accepted (owner, 2026-11-09) |
| OQ-044 | 2026-11-09 | P1-04 | WR leaves talk-to-self and envelope linkage for heard/reply events unstated. INVALID_SPEECH_ACT exists in the catalog, while the frozen DTO rejects invalid acts and act-specific field shapes. | Reject self-talk as INVALID_TARGET because sessions require distinct residents. A heard fact names the listener as actor and the speaker as target, and cites the spoken event. Replies cite the verified request. Invalid act shapes stay at the DTO boundary per CR-001. | accepted (owner, 2026-11-09) |
| OQ-045 | 2026-11-09 | P1-04 | The frozen engine receives individual intents, but only sim knows whether a plan has more intents or when a delivered trigger has been acknowledged. The interrupt table does not cover timed actions other than move_to, gather, rest and sleep. | The engine publishes every current physical trigger in canonical order, including those on an ongoing action. Sim owns PLAN_FINISHED, tick-zero planning and deferred-trigger queues. Other timed actions and invalid-at-start countdowns retain observations without soft interruption. Death still cancels unfinished attempts. | accepted (owner, 2026-11-09) |
| OQ-046 | 2026-11-09 | P1-04 | The frozen commit has no ActionResult field, and ActiveAction does not carry historical effect deltas or event IDs across a restore. IC gives no state_delta path or visible_effects vocabulary. | Build one internal result per terminal intent with direct effects and associated event IDs from the terminal interval, retaining the original start tick. Publish only filtered feedback through the frozen packet. Prior effects remain available as their original objective facts. An owner-approved contract change is needed if consumers need full historical results. | accepted (owner, 2026-11-09) |
| OQ-047 | 2026-11-09 | P1-06 | With no CLI ancestor flag and no path in the frozen resume origin, how does a continuation locate its source when resumed again? | A separate local resume-parent.json points to the source directory and checkpoint, relative to the output when possible. Treat paths as locators only. Verify the origin's checkpoint hash, inputs, and event/decision prefixes at each hop. Keep related run paths available. | accepted (owner, 2026-11-09) |
| OQ-048 | 2026-11-09 | P1-06 | How should a continuation-only output indicate completion when the trace manifest describes full tick-zero logs? | Publish the staged continuation only after writing its final checkpoint. Write decision-trace.json for full runs and full re-executions, which are valid RecordedPolicy sources. | accepted (owner, 2026-11-09) |
| OQ-049 | 2026-11-09 | P1-06 (Gate 2 owner note) | A CLI `--seed` override changes the effective config hash but keeps the configured `meta.run_id`, so runs with different seeds share one run ID. Should the run ID reflect the seed? | P1 keeps the configured run_id; runs are told apart by config_hash. Revisit when run naming matters (P2 or later). | deferred (owner, 2026-11-09) |
| OQ-050 | 2026-11-09 | P1-07 | Replay-frontend §2.4 points resumed runs to re-execution for a full bundle. How should a continuation that extends past its source trace provide a full re-execution input? | Keep the P1-06 input rules. Export during re-execution of a full tick-zero trace. A continuation-only directory has a final checkpoint and suffix logs per OQ-048, so it cannot be passed directly as a re-execution source. | accepted (owner, 2026-11-09) |
| OQ-051 | 2026-11-09 | P1-09 | What measured replay size or viewer load time should trigger a warning? | Keep current behavior. Record the P1 measurements and leave the threshold and warning for a later owner-approved task. | deferred |
| OQ-052 | 2026-11-09 | P1-09 (Gate 2 R-01) | Replay export checks only the last spool frame against the final checkpoint; an edited intermediate frame is still exported. Should export verify more frames? | Keep P1 behavior: frames are projected from committed state at capture, and the A09 integration test compares every frame. Revisit verification of frames at retained checkpoint ticks in P2. | deferred (owner, 2026-11-09) |
| OQ-053 | 2026-11-09 | P1-09 (Gate 2 R-02) | The default-world integration test takes about 129-168 s, roughly three quarters of the backend suite. Is that CI cost acceptable? | Accepted for P1. In P2 consider moving long runs to a separate (for example nightly) job, through a task that may change the CI workflow and pytest configuration. | accepted (owner, 2026-11-09) |
| OQ-054 | 2026-11-10 | P2-00 | The rule policy needs a back-off duration for failed targets; no spec gives one. | `rule_params.failed_target_retry_ticks = 36` (6 game hours). It is a policy parameter, not a world value, and part of the policy-config identity, so a change is a separate variant tuned on development seeds only (rule-policy §8). | accepted (owner, M5) |
| OQ-055 | 2026-11-10 | P2-00 | `EnvironmentalCue.direction` is a free string (IC §2.2, `world/content.py:201`); no direction vocabulary is frozen. | The rule policy recognizes exactly `north`, `east`, `south`, `west`; any other string is stored but treated as no direction (rule-policy §7.1). | accepted (owner, M5) |
| OQ-056 | 2026-11-10 | P2-00 | Must cue impressions seen at non-decision boundaries persist, which would need an ingest hook (plan §1.2)? Gate 2 G2-04 showed a valid content variant where a near/east cue seen during rest never reaches a decision. | Owner decision (P2-00 rework 1): decision-only capture. A cue seen only at a non-decision boundary is intentionally not retained; no ingest hook; CR-004 not extended. The S5 contrast is scoped to directions captured at decisions. Test vectors DV-10 (loss, asserted) and DV-11 (capture) in rule-policy §10. | decided (owner, 2026-11-10) |
| OQ-057 | 2026-11-10 | P2-00 | The plan's dedicated-water-trip clause "no completed gather, give or pick-up since the last useful non-water action" is circular as written; a visit whose only completion is the arrival `move_to` would also pass a literal all-completions test (G2-06). | A water-only visit needs ≥ 1 completed drink or fill and no completed action other than drink, fill or `move_to` (moves are travel). Its travel leg is ticks `p+1 .. a−1`, where `a` is the visit's first frame and `p` the last frame of the previous visit, or `p = −1` with no previous visit, so the first leg starts at tick 0. A water-only visit is dedicated iff no gather, give or pick_up completed in its leg (p2-experiments §3.1, EV-01). | accepted (owner, M5) |
| OQ-058 | 2026-11-10 | P2-00 | S3 needs one declared scarcity factor and value. | `fruit.regrow_ticks = 288` (from 144), a TOML-only change that halves regrowth supply below steady demand (BN §1). No map change. | accepted (owner, M5) |
| OQ-059 | 2026-11-10 | P2-00 | S1 needs concrete spawns within initial sight of the spring. | ella (33,32), ryan (34,32), mia (35,32), grass, consecutive like the default; each sees the spring (38,30) at tick 0 (checked with `world/space.py:129`). No other change. | accepted (owner, M5) |
| OQ-060 | 2026-11-10 | P2-00 | Rule-policy run time is unmeasured, so the matrix size (7 development runs per seed) is unknown in cost. | 20 development seeds. If P2-02's measured time makes the matrix impractical, the owner may approve a shorter prefix of the registered development list through this OQ before P2-04; the acceptance list stays 20 (PD-05). | accepted (owner, M5) |
| OQ-061 | 2026-11-10 | P2-00 | BN §5 item 3 asks for a predeclared practical canteen-benefit threshold; PD-03 says a small benefit does not block P2. | No threshold; the S4 report is descriptive with the plan §1.3 confounds stated. | accepted (owner, M5) |
| OQ-062 | 2026-11-10 | P2-00 | Canteen capacity is not in Perception; valid content allows 0 to capacity initial servings and capacity 0 (G2-03). | Add `canteen_capacity` to rule `policy_state` (the one field beyond plan §1.2's list), learned by a bounded fill probe: success or `ALREADY_FULL` fixes it, other failures back the canteen off for one retry window (rule-policy §6.1, DV-04..06). No content is excluded. | accepted (owner, M5) |
| OQ-063 | 2026-11-10 | P2-00 | WR §1.1 defines adjacency as distance ≤ 1 "including same-tile for item access", but the engine requires distance exactly 1 for gather, spring drink, fill and give (`world/actions.py:68`, `:84`, `:97`, `:106`) and allows 0 or 1 for pick_up (`:119`). | No world change in P2. The rule policy uses the engine's reach (exactly 1, pick_up ≤ 1). Whether WR wording or code should change is a later change request. | accepted for P2 (owner, M5); spec/code reach mismatch to be resolved by a later change request |
| CR-004 | 2026-11-10 | P2-00 | Change request (plan §7): the rule policy needs a policy ID, a `policy_state` validator, rule parameters with canonical identity, CLI wiring and verified-provenance restore validation. Detail in the "CR-004" section below. | Decided rules: (i) add `rule-based-v0`; (ii) `RuleStateV0_1` validator; (iii) optional `PolicyConfig.rule_params`, omitted when null, fixed CLI combinations, `rule_lineage` restore rules RJ-1..RJ-8; (iv) no ingest hook (OQ-056). No generated file changes. | approved (owner, M5, 2026-11-10) |
| OQ-064 | 2026-11-10 | P2-00 (G2-12, G2-R2-01) | `failed_targets` needs a size bound, and the P2-02 no-repeat check needs deadlines that are never released early. | Failure entries (IC §4 codes from feedback) are never deleted before `retry_after_tick` and never evicted. They are bounded by `failed_target_retry_ticks` by construction: one per decision, one decision per tick. Local entries (`OBSERVED_EMPTY`, `REFUSED`, `REQUESTED`) are capped at 64, with eviction by smallest `retry_after_tick` then canonical key; this is an approved early release outside the P2-02 check. P2-02 reports the maximum local size per development run. `cue_impressions` is capped at 1, because valid content has exactly one cue (`world/content.py:377-378`). | accepted (owner, M5) |
| OQ-065 | 2026-11-10 | P2-00 (G2-06) | The canteen transfer-then-drink metric needs a window. | One game day, `W = 1440 / time.tick_minutes` (144 at the default), from the retained config; the recipient's canteen drink must be strictly after the give, within `end(y)`, with no intervening give by the recipient (p2-experiments §5, EV-11). | accepted (owner, M5) |
| OQ-066 | 2026-11-10 | P2-00 (G2-07, G2-R2-06) | BN §5 item 5's supply shortfall needs evidence separating supply from access. | Death categories use the final deprived run `R`. Water deprivation after any spring drink is `post_access_dehydration`. A food-only `R` is `food_supply_shortfall` iff the food ledger (Σ tree stocks + Σ ground fruit + Σ fruit carried by all residents, the WR §8.2 terms without consumption) is 0 at every frame of `R`; otherwise it is `food_access_shortfall` (p2-experiments §5, EV-04/05). | accepted (owner, M5) |
| OQ-067 | 2026-11-10 | P2-00 (G2-08) | The behavioral-variation diagnostic needs a canonical signature. | Signature = discovery order, discovery ticks, early frontier `move_to` targets (ticks ≤ 144, frontier status from the actor's `exploration_updated` prefix) and survival; modal ties to the smallest canonical JSON (p2-experiments §3.2). Diagnostic only. | accepted (owner, M5) |
| OQ-068 | 2026-11-10 | P2-00 (G2-05) | How does an invalid case affect a paired S4/S5 round? | The round's technical verdict is FAIL unless all 40 cases are valid; the descriptive summary uses only pairs with both arms valid and reports `pairs_used` and dropped seeds. | accepted (owner, M5) |
| OQ-069 | 2026-11-10 | P2-00 (G2-R2-05) | Paired S4/S5 reports need a run-level scalar and, where meaningful, a favorable direction for every compared metric. | Use the scalar table in p2-experiments §5. `deaths`, `ticks_deprived`, `ticks_deprived_water` (OQ-072), `dedicated_water_trips`, `water_only_visits` and the capped discovery and drink times are lower-is-better; `all_alive`, `gathers_completed`, `discovered` and `access_drank` (OQ-072) are higher-is-better. Transfers, drinks, fills, movement, cap waste, slot incidents and censoring counts are descriptive: signed difference only, no favoring count. Null times are capped at `T+1`. | accepted (owner, M5) |
| OQ-070 | 2026-11-10 | P2-00 (G2-R3-01) | Keying failure back-off by target alone blocks unrelated actions, and the refuse exception in DV-02 broke the no-repeat guarantee. | Owner decision: failure back-off is keyed by `(action kind, target)`. A failed give to `b` blocks only gives to `b` until expiry, and a talk refuse to `b` stays allowed. The same key and matching rule apply in rule-policy §5/§7.1, the P2-02 no-repeat check and the A1 metric (p2-experiments §3.2). DV-02a/b, EV-18. | decided (owner) |
| OQ-071 | 2026-11-10 | P2-00 (G2-R3-01) | With action-kind keys, the policy-local codes `REFUSED` and `REQUESTED` need a kind. | They use the policy-local kind `request`, which matches only `talk` intents with `speech_act="request"`. They therefore block only R6b to that resident, not R1 replies or R10 deliveries. `OBSERVED_EMPTY` uses `(gather, tree tile)`. Reversible: a wider block is a later rule change. | accepted (owner, M5) |
| OQ-072 | 2026-11-10 | P2-00 (G2-R3-03) | The S5 pair report needs a water-only deprivation scalar, a comparison of the full `water_access` split, and an output for zero valid pairs. | Add `ticks_deprived_water` (lower is better), `access_drank` (higher is better), the descriptive `access_found_not_drunk`/`access_not_found` counts, and a 3×3 base-by-treatment transition table over matched residents. With `pairs_used = 0`, median/min/max are `null`, counts are 0, and the table is all zeros; fields are never omitted. An even-count median is the mean of the two middle values. EV-19. | accepted (owner, M5) |
| OQ-073 | 2026-11-10 | P2-00 (G2-R3-04) | Revision labels must identify S1, S3 and the S4 decay-120 fixture, as well as staged candidates, before P2-04. | One file per (scenario, label): `content/scenarios/<scenario_id>/<label>.toml`, committed once and never modified. A fixture's pin is its only commit. S2 `orig` is pinned to `04fde8b`, and S2 `m6` to the commit named in the M6 sign-off. P2-02 commits S1 and S3 `orig`; P2-04 commits S4 `orig` and the `cand<n>` candidates on its own branch. The tool refuses a case whose file has more than one commit or whose config hash differs from the pin's (p2-experiments §6). | accepted (owner, M5) |
| OQ-074 | 2026-11-10 | P2-00 (G2-R4-01), for P2-02 | Does action-kind matching (rule-policy §2) govern plan blocking only, with the explicit approach exclusions in R8b and R9 (rule-policy §5 check table) retained? A `(pick_up, tile)` key does not match a `move_to` intent, yet the R9 row excludes the approach move to that tile; the wording "a failure entry blocks only its own action" can be read as also governing eligibility. | Yes. Action-kind matching governs plan blocking only. The R8b and R9 approach exclusions stay: `(gather, tree tile)` removes that tree from R8b's known-tree test, and `(pick_up, tile)` excludes that canteen tile from R9, including its move branch. P2-02 describes approach eligibility separately from key matching and adds a test with a backed-off visible ground canteen two tiles away (no `move_to` toward it before expiry). | accepted (owner, M5) |
| OQ-075 | 2026-11-10 | P2-03 | §3.2 A2 says "record `o-1` of `r` contains `gather X`" but a plan can hold several gathers, and "each record is counted once". Which tree is cited for a record that qualifies for more than one? | One A2 instance per qualifying record: the first `gather` intent in plan order whose tree has stock 0 in `F[t]` and is not targeted by `D`; its depletion event is cited. | accepted (owner, 2026-11-10) |
| OQ-076 | 2026-11-10 | P2-03 | §5 lists `given_count`/`given_qty` and `received_count`/`received_qty` as run scalars "summed over residents" but §3.1 defines them per item type. Is the run scalar a total over item types? | The run scalar is the total over both item types (fruit and canteen); the per-item-type breakdown stays in the per-resident records. No new metric is added. | accepted (owner, 2026-11-10) |
| OQ-077 | 2026-11-10 | P2-03 | The card asks for one end-to-end `p1-random` and one `p1-scripted` case plus a rerun, but a 1008-tick P1 run takes about 76 s (measured on the P1-03 workstation). Do the default-CI tests run the full 1008-tick cases? | No. The pytest cases run the same batch and rerun commands for 12 ticks in a throwaway git repository (a few seconds each; the new test files add about 22 s in total); the 1008-tick cases run through `scripts/p2_experiments.py` and are recorded in the P2-03 handoff. No marker or pytest setting is added. | accepted (owner, 2026-11-10) |
| OQ-078 | 2026-11-10 | P2-03 (G2-R1-03, G2-R2-01) | §4 gates an S4/S5 round on "all of its 40 cases", but `report` has no round argument. Which seed set is the round's? | Always the development list (§1, §2): S4/S5 belong to the development matrix and the acceptance list is held out for S2 `m6`/base in P2-05. The gate needs all 20 development seeds in both arms, valid; a complete set of acceptance-seed pairs is technical FAIL for S4/S5 (every development case missing). No new threshold or metric. Reviewer-proposed; kept open for the owner. | accepted (owner, 2026-11-10) |
| OQ-079 | 2026-11-11 | P2-F1 | The replay carries a fruit tree's `stock` but not its maximum (P1 replay spec §2.2: configuration values are not repeated). How should a tree show how full it is? | The viewer shows the exact stock as a number and draws `min(stock, 8)` fruit in the canopy; it shows no "full" or "empty" ratio and does not guess a maximum. No contract change in P2. A later replay version could carry the maximum if a ratio is wanted. | accepted for P2 (owner, MF, 2026-11-11; P2-F1 acceptance record) |
| OQ-080 | 2026-11-11 | P2-F1 | The replay carries only `id` and `display_name` per resident, with no appearance. How is a resident's look chosen? | By its index in `bundle.residents` (ID-sorted): hair shape, hair colour, shirt colour and letter cycle over fixed lists. Names and IDs are never matched. Looks repeat in a large run (letters from the 27th resident, the whole sprite from the 121st). A later phase with character profiles (P3 or P4) could carry an appearance key in the replay. | accepted for P2 (owner, MF, 2026-11-11; P2-F1 acceptance record) |
| OQ-081 | 2026-11-11 | P2-F1 | Need bands and urgent thresholds are world configuration and are not in the replay. Should the resident panel mark a low or critical condition? | No. The panel shows the recorded value, a bar scaled by `condition_bounds` and the change from the previous tick, with no low or critical mark, because a threshold in the frontend would be a rule (AGENTS.md principle 6). A later replay version could carry the bands. | accepted for P2 (owner, MF, 2026-11-11; P2-F1 acceptance record) |

## CR-004 (approved (owner, M5, 2026-11-10); P2-00, rework 1)

Approved by the owner at M5 on 2026-11-10; the spec text is applied in `agent-interface-v0.1.md`, marked `[CR-004]`. Applies after M5 approval only. The spec text is applied by P2-00 deliverable 5, the code by
P2-01. Code references are on `04fde8b`, relative to `backend/src/living_island/`. Every item
is one decided rule; the owner's M5 choices are listed at the end.

**(i) Policy ID.** `PolicyId` is `Literal["random-v0","scripted-v0","recorded-v0"]`
(`agents/types.py:35`, AI §2.5).
- **Rule:** add `"rule-based-v0"`.
  - `create_runtime` gains its case (`agents/runtime.py:223-252`), taking neither a script
    nor records.
  - The CLI choice list (`sim/cli.py:38`) gains `rule-based`.
- `DecisionRecord.policy_id` is a free string (`agents/types.py:135`); the record schema is
  unchanged.
- *Rejected:* reusing an existing ID with a flag, because record provenance would become
  ambiguous.

**(ii) `policy_state` validator.** `ResidentRuntimeState._policy_state` accepts only `{}` or
scripted `{cursor}` (`agents/types.py:292-302`).
- **Rule:** for `rule-based-v0`, validate `policy_state` as `RuleStateV0_1` with every check of
  rule-policy §7.2, items 1–8. That includes the reference cross-checks:
  - one plan ID of this actor, with ordinal below `next_decision_ordinal`;
  - indices `0..n-1`;
  - length ≤ `max_plan_actions`;
  - each action's target kind per rule-policy §7.1.
- Random and recorded keep `{}`; scripted keeps `{cursor}`.

**(iii) Rule parameters, CLI and identity.**
- **Model.** Add `PolicyConfig.rule_params: RuleParams | null` (rule-policy §8).
  - It is non-null iff `policy_id == "rule-based-v0"`, checked in `_identities`
    (`agents/types.py:235-241`).
  - It is **omitted from serialization when null**, in the `TalkParameters` style
    (`world/protocol.py:261-294`). P1 `PolicyConfig` JSON, checkpoints and their bytes are
    unchanged.
  - A P1 save without the key validates. An explicit `"rule_params": null` is refused, as
    are unknown keys.
  - `rule_params_version` must be `"0.1"`.
  - All `RuleParams` fields are required; the integer fields must be ≥ 1.
- **CLI (`run`).** Every other combination exits 1 with a message:
  - `--policy random`, with no `--script` and no rule flags;
  - `--policy scripted --script <file>`, with no rule flags;
  - `--policy rule-based`, with no `--script`, and either:
    - zero or more of `--rule-canteen enabled|restricted` and `--rule-cue enabled|ignored`
      (each at most once; omitted switches are `enabled`, numeric fields take the defaults
      2 and 36); or
    - `--rule-params <file>` alone, with no switch flags. The file is parsed strictly as one
      `RuleParams` object.
  - `resume` and `reexecute` have no policy flags. They take the policy from the checkpoint
    (`sim/runner.py:68-79`) or use `recorded-v0`.
- **Roster path.** The CLI builds one `RuleParams` value and passes it to
  `run(..., rule_params=...)`. `_fresh_run` then passes it to `_runtime_roster`, which puts it
  into the one `PolicyConfig` shared by all residents (`sim/runner.py:47-67`). No other path
  sets it.
- **Identity.** The SHA-256 of the canonical tick-zero `PolicyConfig` (IC §6.3), recorded as
  `policy_config_sha256` in the P2 manifest (p2-experiments §6). The retained copy is the
  run's `checkpoint-0000000000.json`, which every fresh run writes (`sim/runner.py:154-158`).
- **Source identity on restore, from verified provenance.**
  - **Today:** `_prefix` walks the continuation ancestry through `resume-origin.json` and
    `resume-parent.json` (`persistence/resume.py:177-227`). It compares each parent
    checkpoint's policy configs with the requested save (`:168-174`, `:201`), and at the root
    compares the save only if `checkpoint-0000000000.json` exists (`:205-208`). The verified
    decision prefix is joined across all hops (`:120-158`).
  - **Rule lineage.** Define `rule_lineage` as true iff any of the following holds:
    1. a runtime in the requested save has `policy_id = rule-based-v0`;
    2. a runtime in any decoded ancestor checkpoint has it;
    3. a record in the verified joined decision prefix has `policy_id` or
       `effective_policy_id` equal to `rule-based-v0`. Point 3 also catches a substituted
       non-rule runtime, and a re-executed rule run whose records keep the rule provenance.
  - When `rule_lineage` is true:
    1. The root `checkpoint-0000000000.json` is **required**, and it must be an actual
       tick-zero root bound to the root's verified event prefix (RJ-4).
    2. Every saved `PolicyConfig` must equal the root tick-zero `PolicyConfig` for the same
       actor, `rule_params` included.
    3. For every actor whose root policy is not `recorded-v0`, every prefix record of that
       actor must have `policy_id` equal to the root policy ID. Recorded runs keep their
       source provenance (AI §4.3) and are exempt.
  - When `rule_lineage` is false (all P1 runs), behavior is exactly today's; P1 saves and
    runs stay compatible.
- **Restore rejections** (each a startup refusal, never a substitution):

| ID | Refusal |
|---|---|
| RJ-1 | `rule_params` present for a non-rule policy, absent for `rule-based-v0`, or explicitly `null` |
| RJ-2 | wrong `rule_params_version`, a missing, unknown or out-of-range field |
| RJ-3 | `policy_state` fails rule-policy §7.2, including the reference cross-checks |
| RJ-4 | `rule_lineage` true and the root `checkpoint-0000000000.json` is missing, undecodable against the root's retained content, or not an actual tick-zero root: `world.tick ≠ 0`, `decision_record_cursor ≠ 0`, `event_cursor` ≠ the number of tick-0 events in the verified root event prefix, or SHA-256 of its canonical world ≠ that prefix's `world_initialized.initial_snapshot_hash` (`world/engine.py:242-259`) |
| RJ-5 | `rule_lineage` true and a saved `PolicyConfig` differs from the root tick-zero `PolicyConfig` |
| RJ-6 | an ancestor checkpoint's `PolicyConfig` differs from the save (existing, `persistence/resume.py:201`) |
| RJ-7 | `rule_lineage` true and a non-recorded actor's prefix record has a different `policy_id` |
| RJ-8 | seed, plan limit or grid bounds differ from the retained config (existing, `persistence/checkpoints.py:76-87`) |

- **Compatibility:**
  - P1 random, scripted and recorded configs, saves, traces and the M4 reference hashes at
    `6d90824` are unchanged.
  - Events, decisions and the world hash never contain `PolicyConfig`.
  - Re-execution of a rule run uses `recorded-v0` without `rule_params`.
- *Rejected:* a separate `policy.json` (it would duplicate `PolicyConfig`), and CLI flags
  for each numeric field.

**(iv) Ingest hook.** None.
- The owner decided decision-only cue capture (rule-policy §7.4, OQ-056). `Runtime.ingest`
  and the request hash are unchanged.
- P2-01 generalizes only the internal commit hook (`agents/runtime.py:191-193`, scripted-only
  today) so it installs the rule policy's pending state. This is not a frozen contract.

**Generated files.** None change.
- `gen_types.py` exports `contract.__all__ = ["SnapshotMeta"]` and the `ReplayBundle` schema
  (`scripts/gen_types.py:28-46`, `contract/__init__.py:12-14`).
- The generated frontend mentions policies only as `fallback_policy_id`.
- P2-01 runs generation and `git diff --exit-code`.

**Spec text to apply after M5** (marked `[CR-004]`), in `agent-interface-v0.1.md`:
- §2.2: add `rule-based-v0` to the `policy_id` examples.
- §2.5:
  - `policy_id: "random-v0"|"scripted-v0"|"recorded-v0"|"rule-based-v0"`;
  - add `rule_params?: RuleParams`: present iff rule-based, absent otherwise, see
    `rule-policy-v0.1.md` §8;
  - add the `rule_lineage` restore rules RJ-1 to RJ-8 above by reference.
- §4: add "§4.4 `RuleBasedPolicy` (`rule-based-v0`): specified in `rule-policy-v0.1.md`."
- §6: change the `policy_state` comment to "`{}` for random/recorded; `{cursor}` for scripted;
  `RuleStateV0_1` for rule-based (rule-policy §7)".

`interface-contract-v0.1.md` needs no change (§2.4a delegates these schemas). ADR 0004
records the decision.

**For the owner at M5:**
- CR-004 as written;
- OQ-054, OQ-055, OQ-057 to OQ-069 and OQ-071 to OQ-073 dispositions;
- OQ-056 and OQ-070 are already decided by the owner.

For each choice there is one recommendation: accept the stated assumption.

## P3 foundation proposal questions (2026-11-11)

These entries belong to P3-00. They do not amend the existing normative contracts.

| ID | Date | Raised in task | Question | Assumption made | Status |
| --- | --- | --- | --- | --- | --- |
| CR-005 | 2026-11-11 | P3-00 | Agent Interface section 0.2 and Interface Contract section 2.3 defer memory/retrieval to P4/P6. Should P3 now include bounded resident experience, deterministic retrieval, a current commitment and recorded cognitive updates to support the owner's extensible foundation? | Recommendation: move this minimum working slice into P3; keep long-term consolidation, forgetting, reflection, relationship/emotion rules and dreams later. This task only drafts a proposal; no contract/code changes. Exact amendments are P3-01 deliverables after scope approval. | approved (owner, 2026-11-11): option A |
| OQ-082 | 2026-11-11 | P3-00 | What are the exact experience/context bounds, ordering and overflow rules, confidence representation, call/retry/time/token limits, budget accounting and live evaluation pass lines? | No numbers assumed. P3-01 proposes a concrete bounded profile, input identities, interrupted-call treatment and evaluation plan before dependent implementation or calls. Use deterministic fake-provider fixtures first. | resolved; M8 approved 2026-11-12 |
| OQ-083 | 2026-11-11 | P3-00 | How does the frozen, stateful P2 rule policy resume after periods of LLM control, retain valid own-intent references and return control without losing resident experience? | Keep shared experience separate from each policy's private state. Do not treat the rule policy as stateless or change its frozen baseline silently. P3-01 must choose and test an explicit adapter/lifecycle. | resolved; M8 approved 2026-11-12 |
| OQ-084 | 2026-11-11 | P3-00 | What goal autonomy belongs in the first resident foundation? | Proposed minimum: configured long-term direction and one current commitment, with bounded model-proposed short-term goal changes. No autonomous rewriting of stable personality, no long-term goal scheduler. Exact transitions and evidence-backed completion are specified in P3-01. | resolved; M8 approved 2026-11-12 |

### CR-005 impact, options and recommendation

- Existing rule: real memory/retrieval is deferred to P4; P1/P2 context uses empty
  recalled episodes and beliefs. The owner's new priority calls for a reusable
  memory/environment/social foundation, but does not settle exact schemas or limits.
- Option A (recommended): deliver a small working experience store, deterministic
  retrieval, goal continuity and cognitive replay in P3. Keep future psychological
  rules separate. P3-01 defines state ownership, schemas, bounds and compatibility.
- Option B: keep memory entirely in P4 and provide only ports in P3. This reduces
  P3 scope but leaves the central extension boundary untested with real state.
- Affected contracts: Agent Interface phase/state/decision/fallback sections;
  Interface Contract DecisionContext, call log and save fields; agent configuration
  and decision-record schemas; import constraints if new memory DTOs require them.
  Physical rules and current action/perception contracts are not changed by this proposal.
- Compatibility requirement: existing P1/P2 serialized behavior remains explicit;
  new state/call versions are validated, and unknown versions refused. P3-01 selects
  the concrete compatibility or migration approach.
- Next step after the owner's scope decision: P3-01 prepares exact normative amendments
  and numerical choices for review and the proposed M8 sign-off. Approval of scope
  alone does not freeze schemas or authorize unbudgeted live model experiments.
- Implementation may not rely on this draft as a replacement for approved specs.


## P3-01 decision proposals (2026-11-12)

Baseline: `9bd45082002e87172312484a53c4787020bd584d`. The existing CR-005 option A
scope approval is unchanged. The owner approved the exact amendments and resolutions
at M8 on 2026-11-12, then replaced the provider/budget with DeepSeek/CNY150.
OQ-082..084 are resolved by the four accepted P3 specifications and
[decision sheet](../tasks/p3/M8-decisions.md). All new IDs follow OQ-084.

| ID | Date | Raised in task | Question | Proposed disposition / recommendation | Status |
| --- | --- | --- | --- | --- | --- |
| OQ-085 | 2026-11-12 | P3-01 | Where do identity/personality values come from when content/characters has no profiles? | Add the three exact versioned ProfileDocument inputs in resident-cognition section 1; retain configured actor name and initial_goal, and hash the resolved source. P1/P2 do not load them. | resolved; M8 approved 2026-11-12 |
| OQ-086 | 2026-11-12 | P3-01 | Can the recipient certify a named giver fulfilled a promise from its inventory change? | No. Keep Perception unchanged; use unverifiable receiving commitments. Only a successful own give verdict joined to its owned intent certifies that own giving goal. A giver receipt would need a separate CR and is not required in P3. | resolved; M8 approved 2026-11-12 |
| OQ-087 | 2026-11-12 | P3-01 | Which provider/model/settings should the first live adapter use? | DeepSeek Responses with deepseek-flash, reasoning effort none, structured JSON and no tools. Preserve alias/version evidence; verify availability, mapping and peak CNY pricing before live registration. Owner ceiling CNY150 supersedes USD112; see M8 record. | resolved; M8 approved 2026-11-12 |
| OQ-088 | 2026-11-12 | P3-01 | How are credentials supplied without entering content, prompts, logs or Git? | Use one ignored local .env, loaded by the outer launcher; inject the secret only into the selected adapter. Reject missing/ambiguous configuration before dispatch. No cloud key provisioning, environment dump or secret in retained inputs. | resolved; M8 approved 2026-11-12 |
| OQ-089 | 2026-11-12 | P3-01 | Are the product's P3 character panel and debug view included? | Include them in P3-07 using a separately versioned read-only inspection artifact, joined to unchanged replay identity. Alternative is explicit owner-approved deferral; no silent deferral. | resolved; M8 approved 2026-11-12 |
| OQ-090 | 2026-11-12 | P3-01 | What happens to spend and decisions after an uncertain or partial-tail provider call, including repeated/concurrent checkpoint restores? | Adopt llm-decision section 4.2/7: one durable allocation per registration/case, exclusive continuation ownership, pre-dispatch reservation and conservative offline recovery without silent redispatch. Ordinary clean current-head continuation reuses the original grant without renewed approval; new/changed allocations need a new authorized registration. A checkpoint or replay never recreates capacity. | resolved; M8 approved 2026-11-12; G2-R1-01 clarified |

<a id="cr-005-exact-amendments-for-m8-not-applied"></a>

### CR-005 exact amendments for M8 (applied 2026-11-12)

This is the continuation of the CR-005 entry above. Current-code evidence is at the
baseline: legacy DecisionContext and NeedBand memory fields are in
`backend/src/living_island/agents/types.py:86`, `:100`; runtime ingestion and commit
are at `backend/src/living_island/agents/runtime.py:96`, `:172`; save cursors and
pre-ingestion checks are at `backend/src/living_island/contract/save.py:52`, `:98`.
The existing fallback fact uses four reasons (`backend/src/living_island/world/facts.py:242`)
and the existing append port allocates events (`backend/src/living_island/world/ports.py:196`).
No world/event/Perception/action/replay field or rule is changed by this CR.

**Application status.** Applied in the owner-authorized M8 documentation freeze
after Gate 2 PASS at 659e1212 and owner approval on 2026-11-12. The exact blocks
below are retained as the approved change record; see M8-decisions.md and P3-02.md
for the application SHA and superseding DeepSeek/CNY150 allocation.

**Historical application gate.** After outside-team Gate 2 and the owner's M8 selection, apply
exactly the text blocks below in an owner-authorized documentation commit, mark them
`[CR-005]`, update the four P3 spec/plan headers to the accepted status and record the
accepted SHA in P3-02. Keep this proposed text as the decision record. Do not apply
it during P3-01. If M8 chooses another option, revise this entry and recheck dependent
schemas before freezing; implementers do not fill in omitted rules.

#### AI-1: Agent Interface section 0.1, AG-01 row replacement

```text
| AG-01 | Versioned resident-local DecisionContext for each policy lane | P1/P2 retain their existing empty-memory DecisionContext. P3 policies receive DecisionContextP3, assembled in agents from the delivered Perception and that resident's own identity, goals and experience. No context is shared between residents. The P3 frozen-rule adapter maps only the allowed own inputs to the unchanged P2 context. |
```

#### AI-2: Agent Interface section 0.2, P3 and P4/P6 bullets replacement

```text
- **P3 [CR-005]:** LLMPolicy, bounded resident experience captured at every delivered
  boundary, deterministic retrieval, one current short-term commitment and recorded
  cognitive updates. Includes provider adapter, structured output, budget, timeout,
  bounded retry, stateful rule fallback, model-call records and recorded re-execution.
  Simulated time stays frozen while a decision is pending. The P3 character panel and
  developer debug view consume a separate read-only inspection artifact.
- **P4/P6:** consolidation, psychological forgetting, reflection, long-term belief and
  relationship rules, emotions, dreams and cognitive tools. P3 names extension ports
  and their owners only; bounded working-buffer eviction is not a forgetting model.
```

In section 0.3 replace the memory row with:

```text
| memory (small P3 foundation; richer systems later) | Resident-local bounded experience, provenance and deterministic retrieval | import agents, sim, persistence or contract; inject unobserved facts; settle actions or perform IO |
```

#### AI-3: Agent Interface section 2.1, ingestion clarification replacement

Replace the opening ingestion text, from "**`ingest`** is called" through
"in P4 also memory).", with:

```text
**`ingest`** is called once per pending packet before any decision at that boundary,
in ascending actor_id order. It updates the runtime's private state: in P1/P2,
the latest Perception and decision bookkeeping; in the opt-in P3 lane, experience
ingestion and goal-evidence reduction under resident-experience-v0.1.md and
resident-cognition-v0.1.md. P1/P2 rule cue capture remains decision-only under
OQ-056; P3 does not reinterpret the frozen rule policy's private state.
```

Also replace the DecisionError bullet in section 2.2 with:

```text
- **`DecisionError` (legacy P1/P2):** `INVALID_CONTEXT`, `INVALID_PLAN`,
  `SCRIPT_EXHAUSTED`, `REPLAY_DIVERGED`. P3 uses a separate DecisionErrorP3 in
  section 2.6; it does not widen this legacy serialized enum. Policy errors are
  never world failure_code values.
```

#### AI-4: Agent Interface new section 2.6 after section 2.5

```text
### 2.6 [CR-005] Opt-in P3 lane

P1/P2 interfaces, PolicyId values, version 0.1 serialization and reference hashes
remain unchanged. P3 uses the closed, explicitly versioned DecisionRequestP3,
DecisionContextP3, P3PolicyConfig, ResidentRuntimeStateP3 and DecisionRecordP3
specified by the P3 package. Their registry is p3-implementation-plan-v0.1.md
section 1; their owning definitions, validation and ordering are normative:

- resident-experience-v0.1.md owns experience, source references, retained own intents,
  retrieval/profile binding, DecisionContextP3, ProviderProjection and inclusion
  manifests recording the actual selected strategy;
- resident-cognition-v0.1.md owns identity/prompt inputs, GoalChange/GoalState and
  completion evidence, model-facing action descriptions and DecisionProposal;
- llm-decision-v0.1.md owns CognitiveDelta, permitted operations, the provider port,
  private policy state, decision transaction, call/budget records, durable case
  allocation ownership and recovery.

The P3 primary policy is llm-v0 for registered llm_actor_ids and rule-based-v0 for
other configured actors. Every actor uses P3 envelopes; deliberate rule-only decisions
are successful rule decisions, not LLM errors or fallback substitutions. recorded-p3-v0
is a no-call execution transport preserving recorded configuration/provenance. The new
LLM/replay IDs do not widen the legacy PolicyId union. Unknown versions are refused without implicit migration.
The P3 error vocabulary is INVALID_CONTEXT, INVALID_PLAN, INVALID_DELTA, PARSE_ERROR,
TIMEOUT, BUDGET, PROVIDER_ERROR and REPLAY_DIVERGED; the last stops before commit.
Detailed classification is owned by llm-decision-v0.1.md.

Resident cognitive state is distinct from policy-private rule/LLM bookkeeping and
from coordinator-owned spend. Ingestion and goal evidence stage and publish together;
failed decisions cannot undo ingestion. An accepted plan and CognitiveDelta commit
as one decision, with the matching ordinal, record, references and private-state
changes. Cognitive updates never write world state. Only delivered own feedback
can establish the physical completion allowed by the goal specification.
```

#### AI-5: Agent Interface section 3.3, P3 bullet replacement

```text
- **P3 [CR-005]:** Use the bounded classification, retry and stateful frozen-rule
  adapter lifecycle in llm-decision-v0.1.md. The next eligible decision may attempt
  the LLM only when the recorded authorization/budget permits. Valid world failures
  are feedback, not provider errors. The existing agent_fallback_used event uses
  only its frozen reason vocabulary, with detailed P3 failures in the decision log.
  A typed fallback failure uses the existing wait substitute; programming exceptions
  and replay divergence stop. No rejected attempt partially changes cognition.
```

Replace the entire section 3.4 paragraph, from "If adopted in P3" through
"This needs its own P3 review.", with:

```text
Parallel model calls are deferred beyond P3. P3 calls and commits actors serially
in canonical actor order. Any future parallel implementation requires a separate
review preserving the same boundary inputs and deterministic commit order.
```

#### AI-6: Agent Interface sections 5 and 6, append scoped P3 clauses

Append to section 5:

```text
**[CR-005] P3 records.** The version 0.1 shapes and files above are unchanged.
P3 uses DecisionRecordP3 version 0.2 and the distinct context, dispatch and terminal
call records in llm-decision-v0.1.md. That specification owns all log names, links,
request/projection/state identities, attempt ordering, usage and committed cursors.
Record exact inputs, available raw responses, parsed results/errors and versions;
missing usage is unknown. Diagnostics are not unrecorded sources of simulation state.
```

Append to section 6:

```text
**[CR-005] P3 save and replay.** SavePackageP3 version 0.2 composes the unchanged
world/pending-delivery DTOs with ResidentRuntimeStateP3 and verified P3 log prefixes.
The sole checkpoint phase remains post-commit and pre-ingestion, including tick zero.
llm-decision-v0.1.md owns snapshot composition, durable commit publication, partial
tails, uncertain-call spend, continuation, version refusal and equality targets.
Its case allocation authority, separate from checkpoints, owns remaining live
capacity across all continuations. Ordinary current-head continuation retains its
original authorization; repeated/concurrent restores cannot duplicate that grant.
Recorded re-execution applies recorded accepted cognitive deltas/plans and deterministic
ingestion and the pinned retrieval strategy; it makes zero model, embedding, summary
or reflection calls and never acquires or changes a live allocation. Independent
live runs, including live continuations, are not promised identical outcomes.
```

#### IC-1: Interface Contract section 2.3, final paragraph replacement and P3 addition

Replace the paragraph beginning "This object does not imply" with:

```text
This object does not imply that world stores memory. The version 0.1 empty-memory
context and its provisional RecalledEpisode/Belief fields remain unchanged for
P1/P2. They are not repurposed for P3, including the old confidence_band:NeedBand.

**[CR-005] P3 context.** Bounded working experience, deterministic retrieval and one
current commitment are authorized in P3. DecisionContextP3 version 0.2 and the
provider-only projection/inclusion manifest are defined solely by
resident-experience-v0.1.md. The full delivered Perception remains unchanged;
explicit provider projection is not a new Perception or extra knowledge. Strategy
identities are explicit: configuration, retained ContextProfile and
manifest must identify the actual algorithm, including a source-verified fake-only
alternative on recorded replay. Unknown or mismatched bindings are refused. Confidence
has its own proposed P3 representation, never physiological NeedBand. Goal/state
semantics are in resident-cognition-v0.1.md; only accepted CognitiveDelta operations
from llm-decision-v0.1.md can change decision-owned cognition. Consolidation,
psychological forgetting, reflection, relationships, emotions and dreams stay later.
```

#### IC-2: Interface Contract section 5, append P3 format clause

```text
**[CR-005] P3 format dispatch.** SavePackage and DecisionRecord version 0.1 retain
all legacy fields and bytes. The earlier LLMCallRecord sketch is not the P3 wire
format. P3 instead uses SavePackageP3/DecisionRecordP3 version 0.2 and version 0.1
P3 context/dispatch/terminal-call logs, defined by llm-decision-v0.1.md. That owner
specifies exact types, nullability, input/attempt links, committed prefix counts,
conservative budget reservations, interrupted calls and partial-tail recovery.
CaseAllocationP3 owns live spending across all output directories for one registered
case; snapshot allocation_entries/run_budget are immutable replay evidence, not an
authority from which remaining allowance can be reissued.
Runtime cognitive state is stored once within its resident runtime; legacy
placeholder arrays are not a second mutable source. Persistence alone writes the
files. A published checkpoint identifies complete durable prefixes; an uncommitted
provider response never becomes an accepted decision merely because bytes exist.
ReplayBundle and section 5a are unchanged. Inspection exports for P3 are separate,
read-only developer artifacts and must never be supplied to residents.
```

#### IC-3: Interface Contract section 6.3, append P3 equality clause

```text
**[CR-005] P3 equality.** In addition to the unchanged world/event comparison,
recorded P3 execution verifies decision records, full-context/projection identities,
accepted cognitive deltas, resident cognitive/private state and committed logical
cursors under llm-decision-v0.1.md. Preserve recorded usage/accounting inputs when
re-executing; do not derive a new choice from wall-clock latency or rerun a provider.
Raw diagnostic timing and separate live-run responses are not equality promises.
```

#### Impact and recommendation

Apply the exact amendment blocks after M8 and implement only the versioned P3 lane.
No generated replay type changes, world rules, Perception/actions or P2 policy changes
are authorized. Required code work is listed in P3-02..07; implementation checks must
preserve the P1/P2 reference hashes in plan section 3.2. Refuse unsupported versions
rather than guessing migrations. Recommendation: approve this scoped amendment and
the decision sheet's recommended options; keep OQ-063 outside this task.

## OQ-P3.5-RR-01: Pack encoding and proof defaults

The frozen rule representation and starter content specs leave the following
loader details open. The implementation uses reversible defaults pending owner
confirmation.

- **File representation.** Use whole-value quoted `${name}` placeholders with a
  caller-provided typed binding table, and sibling directories for `extends`.
  Use ID-keyed manifest source tables (also accept an array of ID-bearing
  source rows), `timing.attempt_ticks` for attempts, and component-keyed
  instance `state` tables. Use hyphenated pack IDs for the explicitly named
  `compat-v1`, `starter-v1` and `engine-test`; retain the rule representation
  ID grammar for members. Further engine-only physiology, timing and limit
  keys remain opaque canonical data until those contracts name their fields.
- **Pack hash envelope.** Hash the composed, bound and normalized object with
  ID-keyed entry tables, retaining ordered condition, slot, effect and
  comparison lists. Include the local compatibility code file when present
  and exclude extension directives already applied to entries.
- **Numeric forms.** Use the next integer after the preceding count cutoff
  for the final open-ended descriptor and zero reach for a targetless verb.
  The final count descriptor has the spec's unbounded semantics. A
  non-stackable whole-entity debit has the known constant quantity one, so
  the starter `axe_breaks` output can be compared with its debit.
- **Reference and proof scope.** Follow the explicitly listed operation
  sources for `consume` and `move`. Runtime-only facts such as a resident
  holder ID are checked when the world is initialized. The unreachable report
  certifies stationary-sleeper terrain checks with a start implication and a
  completion invariant. Other checks are omitted when either proof is unknown.

- **Disabled periodic rules.** Drop the disabled rule's placement offsets
  during composition. This keeps inherited placements usable without adding an
  instance replacement mechanism.
- **Diagnostic precedence.** An unsourced branch with credits above debits
  reports `CONSERVATION`. A named source with a missing or insufficient
  declaration reports `UNDECLARED_SOURCE`. A declaration that disagrees
  with the `conservation` mode reports `BAD_SHAPE`.
- **Legacy registration in a shared Python process.** The frozen v1
  registration validator examines the active `living_island` module inventory,
  including modules imported during pytest collection. Import the new loader
  during v2 test execution so the legacy checks run against the v1 inventory.
  Downstream v2 suites need the same separation while the v1 registration
  lane remains active.

## OQ-P3.5-CT-02: Compatibility rule templates

Starter content §1 names the pack files, and §4.7 requires the compatibility
pack to omit the regrowth rule when the admitted v1 config has zero growth.
RR-01 has no conditional entry within a pack's rule array. The compatibility
pack keeps its verb rules in `rule-templates.toml` and the periodic rule in
`rule-regrowth.toml`. Both files use `[[rule]]` so tools can discover every
authored rule ID.

The pack loads only through `load_compat_pack`. After it admits the v1
configuration, the loader reads the verb templates and includes the
regrowth template only for positive growth. It fills `rules.toml` with that
whole typed `rule` array using the confirmed OQ-P3.5-RR-01 whole-value
placeholder format. The zero-growth binding also omits the corresponding
source and phase offsets. The recommendation is to keep this layout as
a compatibility pack encoding choice.

## OQ-P3.5-CT-01: Synthetic world setup encoding

Starter content §7 gives engine-test a map and two residents. The RR-01 pack
format has no manifest fields for either. Until the v2 world initialization
interface is available, the fixture keeps `layout.map` and a separate
`world.toml` with `map.layout_file` and two `residents` rows (ID and
zero-based tile position). This is test setup for the engine tasks. The pack
loader reads the rule files through the RR-01 boundary.

## OQ-P3.5-CT-01-EN-22: Shared terrain and archetype spelling

The protocol and rule validator declare the terrain `fruit_tree`. The
compatibility pack uses the same spelling for an archetype. EN-22 treats
the two terrain declaration literals as terrain references and scans every
other occurrence as a possible recipe ID. The scan test records the narrow
exception until the owner confirms how to handle shared spellings.

## OQ-P3.5-EN-01: Engine initialization input and core encoding

EN-01 adopts CT-01's `world.toml` and `layout.map` for the test world.
The fixture translates those files to the engine's typed `WorldSetup`
boundary. The caller supplies decoded static terrain, its movement costs,
the clock, resident and cue placements, run identity, input hashes, and
the base-first list of pack IDs. RR-01's composed `Pack` carries the leaf
and immediate parent IDs. The caller supplies the complete chain when
there are more layers. The engine requires kernel timings, inventory
capacity, and limits in the validated pack. The test extension supplies
them for the CT-01 pack.

WAP §9 names the transfer endpoints as `{kind,id}` without a tile ID
format. The core uses engine place kinds and zero-based `"x,y"` for a
tile ID. Until EN-07 defines the durable snapshot encoding, the
`world_initialized` event hashes the canonical tick-zero core state.
Equal initial stacks emit their named placement events, then merge into
the lowest content ID at that place before cap checks.

## CR-P3.5-EN-01: Footprint flags in v0.1 packs

Rejected by the owner (2026-11-20); engine §6 stays; the refusal goes to P3.5-RR-02.

- Current rule. Engine §6 requires static-terrain movement and sight and
  says the loader refuses footprint flags set to true. The merged RR-01
  loader and required CT-01 fixture admit such a flag.
- Requested rule. Confirm whether the flags are inert stored data or must
  be false during v0.1 pack admission. In either case, movement and sight
  keep reading static terrain.
- Impact and options. Enforcing the frozen admission rule requires an RR
  validator correction and a CT-01 fixture adjustment. Accepting inert
  flags preserves the merged fixtures and requires an owner-approved
  correction to the engine contract. The engine core preserves the
  validated component state and does not interpret footprint flags.
- Recommendation. Accept the flags as inert stored data for v0.1. Keep
  footprint-based movement and sight outside this task.

## OQ-P3.5-RR-02: Footprint flag refusal code

World engine §6 requires the v0.1 loader to refuse footprint flags set to
`true`. RR-02 uses `OUT_OF_RANGE` at the individual flag's path because the
only allowed boolean value is `false` (rule representation §7). The
diagnostic code is pending owner confirmation.

## OQ-P3.5-EN-04: Required physiology settings per enabled need

Which `[physiology]` keys must a pack supply for each enabled need? Engine
§9.2–§9.3 names the pack values. The P3.5-EN-04 Gate 2 owner decision approved
validating the following requirements at engine initialization on 2026-11-21.

| Enabled need | Required keys |
| --- | --- |
| `satiety` | `satiety_awake_decay_per_tick`, `satiety_asleep_decay_per_tick`, `health_recovery_min_satiety` |
| `hydration` | `hydration_awake_decay_per_tick`, `hydration_asleep_decay_per_tick`, `health_recovery_min_hydration` |
| `stamina` | `stamina_awake_decay_per_tick`, `stamina_move_extra_cost_per_tick` |
| `health` | `health_loss_per_tick_if_deprived`, `health_recovery_sleep_per_tick` |
| `mental_fatigue` | `awake_per_tick`, `per_utterance_heard`, `per_first_sighting`, `recovery_per_tick_asleep`, `faint_ticks` |

All listed values are integers. Rates, costs, and coefficients are nonnegative.
`faint_ticks` is at least one. Carry this requirement into the next revision
of the pack specification.

## OQ-P3.5-EN-06: Speech deadline and term-reference checks

Protocol §7.2 requires a deadline later than the current tick, and §7.1
repeats the check at emission. The wording does not specify whether
"current tick" stays at the opening boundary for both checks. EN-06 checks
against boundary t at start and against the utterance's event tick t+1 at
emission. A proposal due at t+1 passes the start deadline check and is
refused at emission. An otherwise valid reply leaves the recorded deadline
alone.

For give-by-kind terms, the exposure list in §7.2 names entity IDs and
positions but does not say whether the speaker must have seen an instance
of the named archetype. EN-06 requires a declared archetype and uses live
holding or exposure receipts for exact IDs. It does not test possession
by the promisor or whether the promised performance remains possible.
The owner confirmed both interpretations on 2026-11-21.

## OQ-P3.5-EN-03: World rule application with no effect event

Engine §8 and EN-11 require silence when a full store receives no
regrowth. Rule representation §3.4.1 describes zero quantities as
no-ops for individual effects. Should an eligible world rule that has no
effect events in another case, such as a state assignment to the current
value, still emit `world_rule_applied`?

The owner confirmed on 2026-11-21 that a branch with no effect events
records no `world_rule_applied`.

## OQ-P3.5-EN-05: Visible contents and progress at settlement

Protocol §5.4 requires respecting container visibility without specifying
which contents are visible. EN-05 treats a process as an open workspace.
Its contents can be seen at their captured place when the workspace is in
sight. Other containers and stores expose only their own descriptors.
Items inside an inventory container do not appear in the resident's inventory.

Protocol §5.3 and rule representation §2.2 call for a progress report when
the word changes during the tick. EN-05 compares words across work, starting
from zero elapsed work for a new action. It reports the final change even
when the action or process settles before delivery. Removing the running
view itself does not generate a report.

Owner decision (2026-11-23): confirmed as written.

## CR-P3.5-EN-05: Reachable packets for WAP-19 report order

Status: approved by the owner (2026-11-23), as recommended.

- Current rule. WAP-19 requires one packet containing addressed and
  overheard speech, a cue upgrade, a progress step and a wake, among its
  other reports. Protocol §5.1 and engine §9.6 suppress hearing during the
  tick that ends a sleep, and unconsciousness also suppresses hearing.
- Requested rule. Accept exact ordered arrays from reachable packets. Use
  an awake packet for action feedback, band and threshold changes, both
  speech cases, first exposure, a cue upgrade, watched actions and a progress
  step. Use a wake packet for waking order.
  Preserve the section 5.3 order and the silence of the final sleep tick.
- Impact and options. This changes the acceptance setup only. Making the
  combined packet possible would require changing what a resident can hear
  at a wake boundary, which would change runtime behavior.
- Recommendation. Adopt the reachable packet setups. EN-05 exercises those
  cases through the regular boundary and leaves the frozen wording intact.

## OQ-P3.5-EN-07: Run content pins and packet prefix encoding

Engine §§2 and 13 name the logical checkpoint contents but leave the v2 run
package layout open. EN-07 records one immutable packet batch per observed
tick in a run-local journal. The atomic checkpoint names a contiguous prefix
ending just before its pending boundary and carries the sim-owned checkpoint
as opaque JSON. The world snapshot retains rule additions in admission order
so verification can reproduce the library visible to each approval.

The loader supplies the actual base-first ancestry to the manifest and world
snapshot. Each ancestor pin hashes the canonical bound composition through
that layer before the next overlay is merged. The leaf pin remains its
existing normalized effective-content hash. The loader validates the full
leaf with its overlays, so a prefix can be pinned even when it fails
standalone validation. Confirm this encoding for the coordinator's run
package.

Owner decision (2026-11-23): confirmed as written.

## OQ-P3.5-PR-05: Read access to the frozen boundary

Should the engine expose pending deliveries and resident turn ordinals
through a dedicated read API? Phase A reads those fields from the current
`World.state` in the runner. It derives turn eligibility from packets and
leaves acknowledgements and binding to `World.step`. Phase B will verify
this handoff with EN-05's real packets and EN-07's replay.

At the pinned revision, the engine checks acknowledgement IDs separately
and does not require a pending packet per submission. The runner submits
only for delivered packets. Phase B should confirm binding after EN-05 merges.


Phase B verified the integration with EN-05's real packets. The runner
uses EN-07's detached pending-packet accessor and reads turn ordinals from
`World.state` for scheduling. It also reads the initial vocabulary and
rule-library hash pins for the manifest. The `World.step` boundary validates
submissions and acknowledgement IDs as separate inputs. The runner schedules
turns from the packet batch and journals it before delivery. The read-only
ordinal access remains provisionally accepted.

Owner decision (2026-11-23): confirmed as written.

## CR-P3.5-PR-06: A private trigger for an externally scheduled fallback

Status: approved by the owner (2026-11-23), as recommended.

- Current rule: protocol §11.2 enqueues `PLAN_FINISHED` only for a successful
  legacy action with no queued intent. Decision loop §8.3 can invoke the
  fallback on a native turn with neither a legacy action nor a deferred
  legacy trigger. The frozen v1 decision request requires at least one
  trigger after tick zero.
- Requested rule: permit a scheduling-only `PLAN_FINISHED` in the private v1
  request when a native turn invokes the fallback with an empty legacy
  queue and no deferred trigger. The marker does not enter packet or
  boundary triggers. The frozen rule-based planner does not read it.
- Impact: lets the fallback start on a native turn and leaves standalone
  equivalence and model input unchanged.
- Options: use the existing private marker, amend the frozen v1 request,
  or defer fallback on these native turns.
- Recommendation and provisional implementation: use the private marker.

## OQ-P3.5-PR-06: Mapping speech outside the v1 shapes

Decision loop §8.3 asks sim to suppress a fallback talk, wait for its public
completion and apply a private failed-talk back-off without choosing a v1
failure code. PR-06 provisionally uses `INVALID_SPEECH_ACT`, an existing
failed-talk back-off cell. A native broadcast has no addressee and a native
proposal may lack v1 request terms. The private projection preserves the
literal heard statement, using the empty addressee for broadcasts and
treating nonrepresentable terms as a statement. It generates a reply trigger
only for a representable addressed request. A v1 request has no deadline,
so a native proposal with `due_tick` keeps its text and addressee as a
statement, without `REPLY_REQUIRED`. Confirm these mappings before M14.

Owner decision (2026-11-23): confirmed as written.

## CR-P3.5-PR-06-B3: Private typed feedback input for the frozen planner

Status: approved by the owner (2026-11-23), as recommended.

- Current rule — WAP §11.2 confines bridge feedback to private policy state
  and decision records and excludes every `Perception`. The frozen v1 rule
  planner reads feedback only at
  `request.context.perception.last_action_feedback`.
- Requested rule — permit sim's legacy adapter to supply feedback solely in
  that slot of an isolated typed v1 planner request. The adapter owns the
  copy for the synchronous planner call and drops it afterwards. The
  ordinary v1 runtime ingests a clean physical projection. The v2 world
  packet, replay journal, model and memory callbacks, day log and recall
  receive no copy of the private planner input.
- Impact — the frozen planner applies the archived back-off without a v1
  edit. V2 continues to journal the original boundary packet. The frozen
  runtime's request hash identifies its clean request, while the planner
  receives the temporary adapter overlay.
- Options — allow the private typed carrier, alter the frozen planner API
  to accept separate feedback, or disable translated back-off.
- Recommendation and provisional implementation — use the scoped typed
  carrier. The separate request-only marker CR keeps `PLAN_FINISHED` in the
  private decision request, with `native_fallback` provenance in the sim
  decision trace and no synthetic marker in the ingested delivery.

## OQ-P3.5-M13-1: Tuning ranges and fixed starter test vectors

The owner approved D5 on 2026-11-23. Starter content §9.3 permits changes to fatigue,
regrowth, fire fuel and wear, while §5.9 and CT-08/CT-09 give exact example
lifetimes, periods, cut counts and fatigue values. Which evidence should count
if a candidate within the tuning range passes §9 only after changing one of
those numbers?

Use the published values for the initial candidate and run the fixed vectors
on the qualified hash. Keep tuning within §9.3 and preserve those vectors.
If the two requirements diverge, retain both candidate hashes and both sets of
results. If that exception arises, the owner must decide whether to keep the
fixed expectations or authorize distinct reference and tuned-candidate
expectations through the phase plan §7 process.
Until then a changed numeric outcome cannot close the affected test. An
out-of-range change always requires a change request. Tracked by M13 D5.

Owner decision (2026-11-25, at the M13 Gate 3 signature). The exception
arose. The development round with `awake_per_tick = 50` failed only the
faint tolerance, at 1.87 faints per resident-week. The owner chose the
tuned candidate `awake_per_tick = 30`, which is within the §9.3 ±50% range.
That candidate passed the held-out round with 0.85 faints per
resident-week. The owner authorizes distinct reference and tuned-candidate
expectations:

- The published CT-09 vectors stay as the reference: day fatigue 6,400
  and 200 silent awake ticks to faint.
- The qualified `starter-v1` is accepted with its tuned observations:
  4,480 and 334.

The 36-tick faint and the 7,200-point recovery over 48 asleep ticks are
unchanged. Both hashes and both result sets are retained in the
[M13 Gate 3 report](../tasks/p3.5/M13-gate3.md#owner-dispositions).

## OQ-P3.5-M13-2: Recipe-ID scan when starter names also name engine concepts

The owner approved D7 on 2026-11-23. EN-22 excludes recipe-specific engine code.
OQ-P3.5-CT-01-EN-22 covers the existing `fruit_tree` terrain declarations.
Loading the real starter pack adds the material `grass` (also a terrain),
archetype `shelter` (also a component), and item `branch` (also used to name
a settlement branch). The current lexical scan in
`backend/tests/v2/pack/test_recipe_free.py` cannot distinguish these uses.
Which occurrences can the scanner accept while still detecting a starter
recipe lookup in `world/v2`?

CT-03 implements D7 by distinguishing the existing generic source contexts and
retaining detection elsewhere, including a planted recipe reference with the
same spelling on the same line. Keep the real starter names, the disjoint
synthetic pack and EN-22's prohibition. A blanket exempt-name list would
hide actual recipe dependencies. If a source occurrence really does implement
content-specific behavior, correct it through the engine defect procedure.

## OQ-P3.5-M14-1: Schema 0.2 resident profiles beside the frozen profiles

Memory model §3.7 names three schema 0.2 trait vectors and assigns two more
profiles to M14. How should 0.2 files coexist with the 0.1 inputs of the
frozen P3 reader, and who supplies the remaining profiles? The options were
a versioned directory with explicit schema, ID and hash pins, or a separate
migration of the old paths and their historical consumers.

Owner decision (2026-11-23, M14 D6). Put schema 0.2 profiles in
`content/characters/v2/` beside the existing 0.1 inputs. MM-01 uses the
exact explorer, cautious and cooperative vectors from §3.7 and may finish
with synthetic fixture profiles for the two additional residents. The owner
will provide their names and five trait values each before P3.5-EV-05. If
they arrive after MM-01, EV-05 lands those two files for its rehearsal.

Owner decision (2026-11-24). The owner delegated both profiles and the
rehearsal size to Claude Code ("EV-05你来定"). Claude Code chose the
following, and EV-05 lands the two files in `content/characters/v2/`:

| Resident | Profile ID | curiosity | caution | sociability | trustfulness | diligence | Values |
|---|---|---:|---:|---:|---:|---:|---|
| Noah | `maker` | 2 | 2 | 1 | 2 | 4 | Finish what you start. Keep tools in working order. Prepare materials before they are needed. |
| Iris | `bold` | 3 | 0 | 3 | 4 | 1 | Act first and adjust afterwards. Trust what others say. Share what you have. |

The two profiles widen the spread of the three §3.7 vectors: `maker` is
the most diligent and least sociable, and `bold` is the least cautious and
most trusting. The EV-05 cost-sizing rehearsal is confirmed as proposed:
one separate case, Ella, memory on, one seed, three fake game days.

## OQ-P3.5-M14-2: Evidence sufficient for the paid provider check and horizon

ADR 0007 D7 and decision loop §8.1 require single-copy schema acceptance and
a parse comparison with P3. They leave sample size and comparison method to
the live check. Phase plan §4 calls for several game days without a fixed
duration. The options were a small fixed sample across the six call kinds or
a larger sample declared before the check, and a multi-day horizon sized
from the measured calls and the one-resident fake rehearsal.

Owner decision (2026-11-23, M14 D7 and D2). Send one prepared request of each
of the six call kinds in the provider check, with each request's schema once
in its structured-output field. All six must be accepted and parsed before
paid step 2. Report first-pass decision parsing against the final M9 smoke
(22/22), with per-kind attempts, outcomes, denominators and the sample's
limits. Target three complete calendar game days (432 ticks). Size the run
from the measured costs under the CNY 20 total P3.5 cap. If fewer than three
days fit, hold the run and ask the owner. Both paid steps require signed M12.

Owner decision (2026-11-25, EV-06 sizing). The provider check passed on the
recheck with JSON-only prompts at version 0.2. The two live checks settled
CNY 0.05343482, leaving CNY 19.94656518. DL-06 found that zero whole days
fit when every logical call reserves all its permitted retries (13 attempts
for the decision-loop kinds, 4 for the consolidation kinds). That gives
CNY 57.41 off-peak and CNY 114.82 at peak for three days. The rehearsal
dispatched 109 attempts for 106 calls. EV-06 therefore sizes its three
days on the rehearsed per-day attempt counts. Each attempt assumes zero
cache hits, the greatest counted input and 8,000 output tokens at the peak
tariff, a total of CNY 9.480838.

A runtime stop guard keeps the cap absolute. Before each dispatch,
including retries, the operator compares settled spend plus that attempt's
worst-case charge at the peak tariff against the remaining phase budget. If
the attempt does not fit, no new request is sent and the run ends at the
next safe stop. The guard also stops the run if any day's measured attempts
or inputs exceed the rehearsal bounds by enough to break the reserved
total.

**Owner amendment (2026-11-25, after the fixed-packet probe).** Set the full
M14 horizon to four game days, 576 ticks, to allow more time for a qualifying
sleep or faint to end a waking period. Keep the approved sleep cue. Reserve
the rehearsed four-day attempt counts at the peak tariff with the existing
runtime stop guard. Use a 576-tick rehearsal when needed for sizing. Hold
the release if the reserve exceeds the remaining CNY 20 phase balance
after CNY 2.37075930 settled and the CNY 0.133982 hold.

**Owner decision (2026-11-25, after the four-day run).** The capture passes
the originally agreed three-day horizon of 432 ticks. The four-day
extension assumed a faint that `compat-v1` cannot produce. Ella's death at
tick 442 is a committed world outcome. Use this capture as the M14 live
evidence, subject to offline verification.

**Owner decision (2026-11-26, after the fresh 576-tick run).** Use the
completed capture in `F:/p35-w1/ev06r3/runs/m14-ev06-ella/` in place of
the tick-442 capture as the M14 live evidence. Retain the tick-442,
tick-432 and tick-185 captures and both consolidation probes as evidence.

## OQ-P3.5-PR-07: Run scope of the M12 equivalence matrix

Protocol §11.3 (CR-011) requires M12 to check that no run of the P2 matrix
reaches a declared exception.
P2 §1 lists 7 development arms × 20 seeds and 20 acceptance seeds, and
OQ-060 lets the owner approve a shorter prefix of the development list. A
full run of the 160 cases, twice, took about 18 hours on the shared host.

Owner decisions (2026-11-23):

1. First narrowing: the 20 acceptance seeds, plus the development matrix as
   P2-04 ran it under OQ-060 (the first six registered development seeds,
   all seven arms). The determinism rerun covers the 20 acceptance seeds.
2. Second narrowing, under OQ-060: the 20 acceptance seeds, the four
   completed S1 orig base cases, and the other six development arms on the
   first two registered development seeds (`2195683955`, `937154673`):
   36 cases. The determinism rerun covers the first four acceptance seeds in
   registration order.
3. The full backend suite for P3.5 cards runs on GitHub CI only. Executors
   run the static checks and their cards' test folders locally.

Result: all 36 cases matched at every boundary, the four repeats were
identical, and no run reached a WAP-26 exception
([M12 equivalence report](../tasks/p3.5/M12-equivalence-report.md)).

## OQ-P3.5-M14-3: Sleep duration and recovery cues

In the EV-06 replacement, Ella chose one six-tick
nap after repeated blocked paths. It completed normally and raised her
stamina from 560 to 1640. At 253 of the 301 subsequent delivered boundaries
from tick 131 through 431, her stamina was low or critical. She chose rest
27 times and never chose another sleep. The only waking period stayed open.
[Read-only diagnosis](../tasks/p3.5/P3.5-EV-06.md#offline-diagnosis-after-gate-2)

The frozen `sleep` description gives the 6–54 tick choice and describes
what the body does. The compatibility rules fix gain per tick and early
waking. The decision-loop system instructions may name innate drives. The
memory spec sets K at 36 consecutive ticks. A recovery claim in the sleep
description would amend the neutral wording requirement. A new gain,
wake threshold, forced duration or smaller K would change a rule.
[Starter content §§2.2, 4.1 and 4.3](starter-content-v0.1.md#22-verb-descriptions) ·
[Decision loop §4.1](decision-loop-v0.1.md#41-parts-and-order) ·
[Engine §§9.4–9.5](world-engine-v0.1.md#94-waking) ·
[Protocol §6.3](world-agent-protocol-v0.1.md#63-sleep-and-waking) ·
[Memory formation §2](memory-formation-v0.1.md#2-the-waking-period-boundary)

1. Keep the fixed wording and observe sleep choice under a short decision
   probe with a grounded route to water and known low stamina.
2. Approve a scoped wording experiment for the new evaluation condition.
   A possible cue is “Longer uninterrupted sleep can restore more stamina.”
   Keep the duration choice, gain rules, urgent wakes and K at their
   existing values. The cue names a tradeoff and leaves timing to the model.
3. Change gains, waking rules or K. This changes the measured behavior or
   which naps count as a waking-period boundary, and requires new baselines.

**Owner decision (2026-11-25).** Option 2 approved. Add a truthful,
qualitative sleep recovery cue, such as “Longer uninterrupted sleep can
restore more stamina.” Keep the 6–54 tick duration choice, gain rules,
urgent wakes and K = 36.

## OQ-P3.5-M14-4: Reading explored terrain and water approaches

The EV-06 replacement's sent grid correctly showed
`W woods`, `~ sea`, `^ rock` and `S spring`. Ella treated woods as water,
misread target coordinates, and repeated moves to impassable terrain already
visible in her packet. World events recorded 43 start failures as
`PATH_BLOCKED`. The first failed drink was from three tiles away, and a
later drink at the same spring succeeded from an adjacent tile.
[Read-only diagnosis](../tasks/p3.5/P3.5-EV-06.md#offline-diagnosis-after-gate-2)

DL §4.4 fixes the explored-only character grid. WAP §4.2 and the engine
inherit v1 target checks and movement. Starter content §2.2 already says to
drink from an adjacent spring or something held. Explicit movement advice in
the system instructions would require a scope decision under DL §4.1. An
automatic retarget, repeat-block suppression in the world, or a change to
spring distance or terrain passability would change a rule.
[Decision loop §4.4](decision-loop-v0.1.md#44-the-current-state) ·
[Protocol §4.2](world-agent-protocol-v0.1.md#42-failure-codes) ·
[Engine §4.2](world-engine-v0.1.md#42-one-tick-of-progress) ·
[v1 World rules §5.3](world-rules-v0.1.md#53-pathfinding-and-movement-budget) ·
[Starter content §§2.2 and 4.3](starter-content-v0.1.md#22-verb-descriptions)

1. Keep the grid and movement rules as the control. Probe a known shore
   with a previously blocked target and a spring approach.
2. Test clearer coordinate aids and the delivered terrain names alongside
   the same grid. Measure impassable targets and correct adjacent approaches
   on those packets. Use only coordinates and terrain Ella received.
3. Approve explicit movement guidance or revise movement, retry or drink
   behavior through a change request. This changes the policy condition or
   compatibility contract and requires separate verification.

**Owner decision (2026-11-25).** Option 2 approved. Add presentation-only
map aids, such as full terrain names and coordinates alongside the existing
grid and an unambiguous woods legend. Use only coordinates and terrain Ella
received. Keep movement, target checks and drink rules unchanged.

**Owner follow-up (2026-11-25, after the fixed-packet probe).** Restate the
existing drink description in the explored spring line. Say to drink from
a tile next to a spring. Add no passability statement for other terrain and
keep the rules unchanged.

## OQ-P3.5-EV07-1: Scope of the v1 retirement

The EV-07 round-1 inventory traced four dependencies on the v1 engine at
`9a50100`. [EV-07 inventory](../tasks/p3.5/P3.5-EV-07.md#blocking-dependencies-and-order-of-work)

1. The live EV-06 runner imports the policy configuration from the v1
   extractor, which loads `world/engine.py` and `sim/runner.py`.
2. The signed M13 calibration fixtures construct the v1 `Engine` to
   build their opening worlds. The card keeps M13 files unchanged byte
   for byte.
3. The PR-06 and PR-07 tests construct the old engine for their inputs.
4. The v2 live export still writes the v1 display replay version, so the
   viewer cannot refuse v1 replays without a new v2 display envelope.

Claude Code offered three scopes:

- **A.** Cut the live path off v1. Keep the engine for M13 setup and the
  archived-projection tests. Defer the display envelope.
- **B.** Remove v1 entirely, including an engine-free M13 setup and
  re-verification.
- **C.** Defer the whole card.

**Owner decision (2026-11-26).** The owner gave the work to Claude Code
under its recommendation, option A.

Done in EV-07:

- The live v2 runner takes the policy configuration from an engine-free
  module.
- An import contract forbids the live v2 packages from reaching
  `world/engine.py`, `sim/runner.py`, `sim/cli.py`, `sim/p3.py` or the
  v1 extractor.
- A launch test proves the v2 entry points load none of them.

Deferred to a post-P3.5 cleanup:

- an engine-free M13 opening setup, with re-verification;
- engine-free inputs for the PR-06 and PR-07 tests;
- a v2 display envelope, with the viewer refusing v1 and unknown replay
  versions;
- removal of the v1 engine, launchers, scripts, viewer paths and their
  historical tests.

The `v1-archive` tag (`4d02d31`) keeps v1 replay and viewing reproducible.

**Owner decisions for the cleanup (2026-11-28).** The owner started the
post-P3.5 cleanup as [CL-01](../tasks/post-p3.5/CL-01.md) under three decisions:

- **D1.** Remove the engine only. The replay format, `contract/`, the generated
  types and the frontend stay unchanged, and the v2 display envelope stays
  deferred.
- **D2.** Remove the P3 v1 runtime too. The `v1-archive` tag keeps it.
- **D3.** Approve the deletions once, by manifest, instead of file by file.

The owner had Claude Code execute the card (2026-11-29) and approved its removal
manifest on 2026-11-29.

**Result (CL-01).**

- The M13 opening setup and the PR-06 and PR-07 test inputs are engine-free.
  All 58 script-case openings and 59 calibration openings keep their exact
  digests.
- The 122 files in the approved manifest were removed: the v1 engine,
  simulation, persistence and launchers, the P3 v1 runtime, the P2 and P3
  scripts, and their tests and fixture data. The owner added
  `scripts/measure_p1.py` to the manifest after Gate 2 round 1.
- The remaining deferred item is the v2 display envelope, with the viewer
  refusing v1 replays.

## OQ-DE-01-1: Production sources for the viewer study

**Open for the owner.** UI-01's illustrative dialogue includes a withheld
draft, a named session place and a delivery shown alongside an agreement.
At `c0dfc1f`, WAP records a submitted utterance, its emission or failure
feedback, its listeners and any accepted proposal. Its transfer payload records
the item and endpoints. It provides no authored-but-withheld draft, persistent
session ID, named conversation place or agreement ID on a transfer. The four
structured term kinds each express one obligation. The compatibility display
frames cover fruit and the unique canteen. The expression sheet supplies art
without a recorded emotional state.

Should production show only those recorded values, or does the owner want
additional evidence collected? DE-01 recommends pair headings, dated public
lines, independent transfer marks and optional observer-only failed speech.
It recommends keeping generic inventory, a mood selector, bilateral trade
terms and new private logging outside DE-02. Any extension to frozen world or
agent semantics needs a separate decision. [DE-01 choices D3–D5](../tasks/post-p3.5/DE-01-proposal.md#owner-decisions)

## OQ-FE-05-1: Debug assumptions for inspection, transfers and failures

**Entered at FE-05 Gate 2 (2026-12-07).** FE-05 made these smallest reversible
assumptions where frontend-design-v0.2 and display-envelope-v0.2 are silent.
None changes recorded data.

1. **Corrupted shard.** Import checks the index and the part names and sizes;
   shard digests are checked when a shard is read (DE-02). A size-changing
   corruption is refused at import and Debug shows "No inspection loaded". A
   same-size corruption imports, and only the affected record or join reports
   the digest mismatch, as unresolved. Verifying every shard digest at import
   would make both cases refuse.
2. **Null feedback after a committed utterance.** WAP §7.1 delivers the
   speaker's feedback at *t+1*, so a null `last_utterance_feedback` there
   contradicts the record. The failed-speech join shows it as unresolved.
3. **Death drop.** §5.4 names the death drop without a field test. A `drop`
   whose `caused_by_event_ids` include the holder's `resident_died` row is a
   death drop; any other drop is an ordinary drop.
4. **Failures filter.** §5.5 lists only `action_failed` and `action_stopped`. A
   non-applied `act_settled` row is excluded from the filter and keeps its
   failed check in the Code column.
5. **Failed-speech placement.** §5.4 says "Debug only" without a place. The
   cards live in the inspection view (all joins, and per packet), not in the
   public dialogue list.

Debug interface language stays English until ACC-01 asks the owner (FE-05
card, open risks).

## OQ-ART-02-1: Look assumptions from the component quality pass

**Entered at ART-02 Gate 2 (2026-12-08).** ART-02 made these smallest
reversible assumptions where frontend-design-v0.2 is silent. None changes
recorded data or world rules.

1. **Thumb prints "at Close only".** Print ridges on props fade in between 75
   and 120 px per tile (Mid is 53 to 67 px, Close 123 to 154 px at the two
   supported sizes). The ground takes no prints.
2. **Budgets at Mid and Close.** §3.3 sets a triangle budget for Island only.
   Mid and Close are kept in the same range (measured at or below 275,000).
3. **Water between ticks.** The sea and the spring move only with the
   recorded tick, so the same tick and camera give the same frame (CV-T13).
4. **Asset size.** `props.glb` grew from 1.20 MB to about 1.4 MB (distance
   copies and the glaze attribute). The spec has no transfer budget for assets.
5. **Decoration inside landmarks.** Reeds and lily pads in the spring and a few
   grass blades on the cave are decoration of the landmark, not resources.

Follow-ups for the placement rules (not changed by ART-02): on the
`dialogue.json` fixture the placement hash yields no `tuft_flower_w`, and a
coast prop can sit half over the bank.

## OQ-FE-04-1: Watch integration assumptions

**Entered at FE-04 Gate 2 (2026-12-08).** FE-04 made these smallest reversible
assumptions where frontend-design-v0.2 and display-envelope-v0.2 are silent.
None changes recorded data. Items 1 and 7 go to the owner at ACC-01.

1. **Debug language (§5.1).** Debug stays English; the 中文/EN switch is
   shown in Watch only, and the shared playback bar is English in Debug.
2. **Dead resident's card (§5.3).** The portrait in expression cell 0, greyed,
   "Dead" in place of the expression caption, and the last recorded values.
3. **Bubble length (§4.5).** A bubble shows the recorded words in full (no
   ellipsis, since clipped text is not allowed); a template line shows its
   template text; an act-only line shows only its header.
4. **Record time (§5.4).** Day and clock time, with the tick as the title; the
   thread list gives ticks.
5. **Item names in terms and deliveries.** The recorded archetype id (for
   example "canteen") in both languages, in the mono face. Only the frame's
   fruit and canteen have translated names.
6. **Refusal notice.** The validator's English message under a translated
   heading.
7. **Tick box on the bar (§5.1).** Kept in Watch, as the exact way to enter a
   tick; remove it if Watch should show time only.
8. **Roster portraits.** Expression cell 0, like the map figures; the
   need-based expression shows in the resident card only.
9. **Quantity badges (§5.2).** A badge is lifted up to 96 px to clear heads
   and other badges, and is hidden while it would lie under a panel. §5.2
   gives the rule for pins only.
10. **Mid on small maps.** FE-01's camera stops are fixed heights, so on the
    64 x 64 fixture residents at Mid are about 50 px tall at 1600 px; they are
    told apart by shirt colour and letter.
11. **Need thresholds.** A need cell writes the threshold as "≤ 3000" with
    "Recorded threshold" as its title; the sentence under the grid states the
    three values.
12. **Selection opens the card.** Selecting a resident on the map or the roster
    opens the resident card; follow is a separate toggle on the roster card,
    and following from the Island stop moves to Mid first.

Known small defects, not changed by FE-04: at 1280 px the inspection state
chip in Debug's top bar cuts the last status chip earlier than before
("Cant…"); three occupants on one landmark tile stand 0.19 tile apart under
the specified `halfSpan`.

## OQ-ACC-01-1: Showcase run and acceptance follow-ups

**Entered at ACC-01 Gate 2 (2026-12-08).** Raised by ACC-01; none blocks the clay
viewer. None changes recorded data.

1. **Live harness for post-P3.5 runs.** The live resident harness requires a release
   `max_cny` of at least the four-day rehearsal reserve and charges every run to the
   P3.5 phase ledger (CNY 20 cap constant). The one-day showcase was released that way,
   with the runtime guard bounding day 1 at CNY 4.110208 (settled CNY 0.18827764). A
   later task could give the harness a per-run horizon and a post-P3.5 ledger.
2. **P3 inspection type generation.** After ACC-01 removed the P3 v1 inspection views,
   `frontend/src/p3/generated/`, `scripts/gen_p3_inspection_types.py` and the
   `gen:p3-types` script serve nothing in the app. Retiring them touches `scripts/` and
   contract CI.
3. **GPU adapter in evidence scripts.** Chrome on the reference machine picks either
   adapter when no flag is given. Evidence scripts should always name one
   (`--force_low_power_gpu` for the Iris Xe reference).
4. **No speech in the showcase.** The one-day showcase has no utterance, so real-run
   dialogue has not been shown end to end in Watch. Fixtures cover dialogue (FE-04).

## OQ-ART-03-1: Asset library assumptions

**Entered at ART-03 Gate 2 (2026-12-08).** ART-03 made these smallest
reversible assumptions where frontend-design-v0.2 and starter-content-v0.1 are
silent. None changes recorded data or world rules; the owner accepted the
sheets.

1. **`library.glb` in the production build.** The file sits in
   `frontend/public/clay/`, so `vite build` copies it and its record (2.5 MB)
   to `dist/clay/`. No production module fetches it and the build has no
   specimen page. The owner chose to leave it there for now. **Resolved by
   LIB-01 (2026-12-09):** the library files moved to `frontend/specimens/clay/`,
   outside `public/`, so the build no longer copies them.
2. **Looks that touch a rule.** The plainer form was chosen each time: two cord
   specimens whose look does not show which is stronger; a small plain pot for
   one serving with no state holding water; no wear state of the stone axe;
   grass without seed heads; empty grass as stubble with shoots and empty
   deadwood as the bare log; an empty clay bank with no water in it.
3. **Bare ground assumes grass.** The clay bank, grass patch and flint scatter
   blend into the grass pigment, as every starter-v1 instance stands on grass
   (starter-content §5.8). A pack that puts one on another cover needs another
   edge pigment. The pigment is copied from `render3d/field.ts` into
   `tools/blender/library/kit.py`; the two must change together.
4. **Carried size.** Carried items are 0.6 to 0.62 of their ground size, as
   FE-04 shows carried apples. Whether Watch shows carried items at all is for
   the task that brings the library into the scene.
5. **Catalogue fields by hand.** `instances`, `terrain`, `regrows` and `when`
   repeat starter-content §5.8 and §5.6 in `catalogue.py`; nothing reads the
   pack file.
6. **Items at Mid.** Items are drawn in full at Mid with a `_map` copy for
   Island, as the props apple. At Mid an item is about 10 px wide: the stone,
   the flint nodule and the sharp flake, and the grass tuft and the grass cord,
   are told apart by colour and outline only. The scene task should check them
   at the size Watch uses.

## OQ-CH-03-1: Leo and Hana follow-ups

**Entered at CH-03 Gate 2 (2026-12-08).** None changes recorded data or world
rules.

1. **Leo's interface accent.** Under the Watch tile rule (white text on the
   accent mixed 80% with `#16292d`), the sheet's mustard `#C4932F` gives 3.79:1.
   Leo's interface accent is `#ae8229` (4.63:1); his clay shirt stays
   `#C4932F`, as Ryan's interface accent already differs from his shirt.
   Decided by the coordinator; reported to the owner.
2. **Leo's face at Close by night** reads only just: the eyes show, the mouth is
   faint. The night light is outside CH-03.
3. **Happy expression unused.** Both strips paint it, but the Watch expression
   rule yields only calm, hungry, tired and worried.
4. **Stale comment.** `frontend/src/render3d/figures.ts` names the roots as
   `ella`, `mia`, `ryan` and `neutral` in a comment; the code needs no change.

## OQ-ART-04-1: Structures and pose follow-ups

**Entered at ART-04 Gate 2 (2026-12-08).** None changes recorded data or world
rules. The owner settled the checkpoint questions "all as recommended".

1. **Shelter site bands.** The library shows marked (no contents, `work_done`
   0), stocked (contents, `work_done` 0), worked (1 to 15) and nearly done (16
   to 23) of `work_required` 24; stocked shows the full material set whatever
   the contents. Accepted by the owner; the display envelope or scene task has
   to carry or derive the band.
2. **Third sleeper.** One or two residents lie under the shelter roof; three
   overlap in the present lying pose. `sleep_in_shelter` allows distance 0 to 1,
   so where a third lies is for the scene task.
3. **Fire light at night.** Flames and glow are painted clay and dim with the
   stage light. Whether a burning fire gets a real warm light is for the scene
   task (FE-06).
4. **Shelter wider than its tile.** Posts 1.2 tiles apart, roof 1.34 tiles
   wide, so it reaches into the neighbouring tiles. The scene task decides what
   may stand there.
5. **Posts in line from the map camera.** In the worked stage each back post
   stands behind a front post; left as the owner saw it.
6. **`cut` shares the `strike` stance** (raised axe). A stance of its own would
   add about 0.9 MB.
7. **Facing of a posed figure.** Some stances hide the raised hand or the post
   from some directions; the scene task chooses the turn.
8. **Library files in the production build.** `library.glb` and `poses.glb`
   (9.7 MB together) are copied to `dist/clay/` although nothing in the
   production build fetches them. Keeping them out needs a folder move or a
   `vite.config.ts` change (see OQ-ART-03-1 item 1). **Resolved by LIB-01
   (2026-12-09)**, as OQ-ART-03-1 item 1.
9. **Verbs without a stance or held item of their own.** `combine` stands for
   every combine rule and `light` for lighting and feeding a fire;
   `bind_snaps`, `shape_pot` and `feed_fire` have no held item in the record.

## OQ-DE-04-1: display/0.3 choices

**Entered at DE-04a (2026-12-09). Accepted by the owner with the spec at Gate 3 the same
day ("Sign as proposed"): every choice below stands.** The code does not settle these. The
[display/0.3 spec](display-envelope-v0.3.md) makes the smallest reversible choice for
each, and the owner's Gate 3 signature on that spec accepts them unless the owner says
otherwise. None changes world rules, the WAP or IA protocols, or `display/0.2`.

1. **Fruit and the canteen inside a process.** They stay in their 0.2 members while held
   or on a tile, and become `entities` rows when inside a shelter site (spec §1). The 0.2
   exporter does not handle these places: `snapshot` skips fruit inside a container and
   cannot place the canteen there. DE-04b must handle both.
2. **Which descriptors a row carries.** Choice: the whole visible list that perception
   gives (spec §3), about 1.23 MB for the craft run. Alternative: only `observe` fields
   and `progress`, about 0.80 MB. The plan's outline named only the `observe` fields.
3. **Deposit look.** Choice: `plenty` draws the full deposit, `a little` the partial one
   and `empty` the empty one. The library's states compare the count with capacity,
   which no resident perceives. In the craft run every deposit stays `plenty`.
4. **Scripted control.** Choice: a third `control` value `script`, with
   `speech_origin = "script"` and no self-reports (spec §4). Alternative: a run-level
   driver field.
5. **Shelter site stage.** Choice: `nearly_done` draws nearly done, `halfway` draws
   worked, and `started` draws stocked with contents or marked without (spec §5). The
   worked stage then shows from 8 work ticks instead of 1 (OQ-ART-04-1 item 1).
6. **The rule of a running act.** Choice: FE-06 may look ahead to the `act_settled` row
   with the same `intent_id` to pick a rule's held item (`combine`, `light`) or the
   shelter sleep. Otherwise it draws the stance with empty hands (spec §6).
7. **`contribute` has no stance** in the poses catalogue. For FE-06: the `build` stance
   or the standing figure.

## OQ-LR03-1: Resident findings before the multi-resident pilot

**Entered at the LR-03 checkpoint (2026-12-10). Decided by the owner the same day:
CR-LR03-A and CR-LR03-B approved, CR-LR03-C not approved.** The
[LR-03 checkpoint report](../tasks/post-p3.5/LR-03.md#checkpoint-report) diagnoses six
findings from the M14 and LR-02 captures. Most fixes are new prompt or rendering versions
inside the existing specs. The three requests below would change frozen text and need the
owner's signature. None changes world rules, the packs, the WAP or the frozen memory
model.

### CR-LR03-A: Compact own responses in the day log

Status: approved by the owner (2026-12-10), option 1. Applied to decision-loop §4.3 as
`day-log/0.2`.

- Current rule. Decision-loop §4.3 writes an `own_response` entry as "The response exactly
  as returned".
- Requested rule. Write it with a pinned template:
  - the action and its target, with the reason;
  - the intention change;
  - any spoken words, with the addressee.
  Leave out empty fields, `mute` and `cite`. The exact adopted output stays in the call
  record and the decision record (decision-loop §10), so replay and inspection keep it.
- Impact. In M14 and LR-02, own responses were 71% and 53% of the largest decision
  request (about 290 counted tokens each). The template is expected to cut the largest
  request by about 30%, and the cache-miss tokens per turn as well. The M14 and LR-02
  cases keep the verbatim template, so their captures replay unchanged.
- Options. (1) Adopt the compact template for new cases. (2) Keep the verbatim entry and
  measure growth in LR-04.
- Recommendation. Option 1.

### CR-LR03-B: Own entries show where they happened

Status: approved by the owner (2026-12-10), option 1. Applied to decision-loop §4.3 as
`day-log/0.2`.

- Current rule.
  - Decision-loop §4.3 templates for `action_result`, `body_change`, `sleep`, `progress`
    and `inspection` show no position, except a tile target.
  - The witness keys take `place:x,y` only from tile positions an entry shows.
  - An own "I did X at Y" episode or place belief therefore fails `provenance` (memory
    formation §3.5) unless every source is a sighting of that tile. That happened to 11
    of 14 ops in M14's consolidation and 6 of 12 in LR-02's.
- Requested rule.
  - These entries add "(you at x,y)" from the same packet's `own_position`.
  - An action result on an entity also shows that entity's position when the same packet
    shows the entity in sight.
  - The existing key rule then adds the `place:` keys. Everything shown comes from the
    resident's own packet.
- Impact.
  - In the two captures, 9 of the 17 provenance drops would have passed, including both
    fruit-tree records. The other 8 name places the resident was not at.
  - Adds about six counted tokens per entry.
  - The M14 and LR-02 cases keep the current templates.
- Options. (1) Adopt for new cases. (2) Keep dropping, and report drop counts by reason.
- Recommendation. Option 1.

### CR-LR03-C: Prune non-binding observed sources (optional)

Status: not approved by the owner (2026-12-10). Memory formation §3.5 keeps the drop
rule; LR-03 and LR-04 report consolidation verdict counts by reason instead.

- Current rule. Memory formation §3.5: every `observed` source of an op must witness the
  record's subject, or the op is dropped for `provenance`.
- Requested rule. Drop only the sources that do not bind. Keep the op if at least one
  observed source binds, or if it has another eligible source. The verdict records the
  pruned source IDs.
- Impact. On top of CR-LR03-B, about 13 of the 17 drops would have passed. A kept record
  then rests on fewer sources than the model cited.
- Options. (1) Adopt with CR-LR03-B. (2) Decide after LR-04 measures CR-LR03-B alone.
- Recommendation. Option 2.

## OQ-LR03-2: Food supply for five residents

**Entered at LR-03 (2026-12-10) for M15 planning; owner to decide. Content, not LR-03.**

`content/worlds/default.toml`, used by starter-v1 over its compat-v1 base, gives six
fruit trees. Each holds one fruit at the start and regrows one per 144 ticks (at most
five). A fruit restores 2,000 satiety, and satiety falls by 25 a tick (3,600 a game day).
So one resident needs about 1.8 fruit a day, while the island yields about 6 a day once
the opening stock is eaten.

- Three residents need about 5.4 a day, which fits.
- Five residents need about 9 a day. A five-resident run longer than about two days
  starves someone, however well the residents search. Satiety starts at 7,500, so a
  one-day run (LR-04) is not affected.

Options for M15: (1) keep the supply, and treat scarcity as part of the condition;
(2) a content change, for example more trees, a shorter regrowth or a second food
source, with new baselines; (3) fewer residents per world in the M15 matrix.
No recommendation yet; LR-04 measures fruit eaten per resident-day.

## OQ-LR04-1: Findings from the five-resident pilot for M15

**Entered at LR-04 (2026-12-10) for M15 planning; owner to decide. Not LR-04 scope.**

The LR-04 paid pilot ran five model residents in starter-v1 for two game days per arm,
with memory on and memory off ([LR-04](../tasks/post-p3.5/LR-04.md#paid-pilot-results)).
It settled CNY 4.83 in total. Four findings bear on M15 (§4.1 of the P3.5 plan) more
than cost does:

1. **Period boundaries are rare.** A period ends after 36 consecutive unconscious ticks
   (memory formation §2). In 10 memory-on resident-days there were three boundaries:
   two committed consolidations, both Noah's, and one abandoned when Mia was woken. No
   resident ever asked for a recall. A 7-day matrix may show no memory difference only
   because memory rarely forms.
   - Options: (1) keep K = 36 and report the diagnosis, as §4.1 allows; (2) make
     residents more likely to sleep through the night, in the decision context or
     content; (3) revisit what ends a period (spec change).
2. **A run stops at the first death.** The harness ends a run with `resident_died`, as
   M14 did for one resident. In LR-04, Mia died of thirst at tick 222 in the memory-off
   arm. With food scarce (OQ-LR03-2) and water hard to find, a 7-day five-resident run
   is likely to end early.
   - Options: (1) keep stopping, and count early ends; (2) continue with the survivors
     and record the death as an event (a harness change, with replay and display
     support for a dead resident mid-run).
3. **Invalid decision outputs:** 15.6% of decision attempts (329 of 2,109). The largest
   group is a bare `"action": "continue"` (111). Retries recovered most; 69 turns fell
   back to the rule policy.
   - Option: a wording or schema change in the decision prompt, after LR-03's version
     set.
4. **Navigation by single-tile probing.** Mia spent 55 ticks probing east against a rock
   ridge without going around it.
   - Option: show reachable far targets or a route hint in the decision context.

Also for M15: use `leo` (profile `bold`) and `hana` (profile `maker`), whose clay figures
CH-02 and CH-03 built, in place of LR-04's `iris` and `noah`.

## CR-MT-01: Mountain travel on an elevation layer

**Approved; spec text drafted in MT-01S and signed by the owner 2026-12-12**

2026-12-12. The owner requested mountain travel, resident choice between a climb
and a detour, and slope-dependent stamina. This change is scoped to opt-in v2
worlds. The base island and the WAP 0.1 wire shapes stay frozen.

- Current rule. World rules §4.2 and §5, world engine §4 and §9 and WAP §4 use
  explored-tile Dijkstra, terrain entry units and one movement charge per
  moving tick. No elevation is bound to the map.
- Requested rule. Bind a rectangular integer elevation field to the static map.
  Each entered uphill edge consumes its positive elevation difference times a
  map-supplied stamina rate in phase 5, in addition to the normal moving tick.
  Level and downhill edges never refund stamina. Keep cardinal steps, rock,
  water, frontier, visibility and the phase 6 exhaustion boundary unchanged.
- Impact. The overlay must contribute to map identity, snapshot and replay.
  Only the resident's own explored surface and perceived needs can guide route
  choice. There is no model call or viewer inference. The sample rate is a
  tunable content value. Old runs must reproduce their original bytes.
- Options. A resident can favor short paths while fit and economical paths when
  tired, or always minimize expected walking stamina. A separate route command
  would require a new protocol and a migration for every consumer.
- Recommendation. Use the existing stamina bands and an automatic resident
  navigator for move_to. Compare actual climbing charges and ordinary movement
  ticks when conserving energy. Keep the wire target and old map costs intact.
- Owner disposition (2026-12-12). Approved short routes when fit, and whole-trip
  comparison when tired with a detour only for a strict stamina saving. MT-01
  applies this at the start of each walk. Low and critical use the economical
  route. Moderate, good and strong keep the existing path. An unknown frontier
  is priced as level grass until the physical attempt. The demonstration rate
  of 40 per uphill level is provisional. Normal move_to costs and the original
  snapshot encoding remain in force without an elevation layer.

### CR-MT-02. Display recorded elevation in Watch (2026-12-12)

**Approved; spec text drafted in MT-02S and signed by the owner 2026-12-12**
- Owner direction. After MT-01, show the actual mountain surface in 3D and let
  walkers climb and descend along their recorded steps. The flat projection
  in frontend-design-v0.2 sections 2.1 and 4.1 predates the elevation layer.
- Decision for this task. Keep the two existing display formats and their LF
  row hashes intact. An opt-in terrain/0.1 file encloses an unchanged 0.3
  projection, the actual elevation and rate data, and the engine's combined
  map hash. Validate them together before Watch opens the scene. Debug
  continues to display the tile grid. No new intent, cost or agent input.
- Provisional presentation. Each level rises 0.42 tile units. This is a
  reversible display scale. Only the explicit Follow Ella uphill action opens
  in Close with follow enabled. Imported files retain the Island opening
  under section 3.1. Production relief selection and tuning are open.
