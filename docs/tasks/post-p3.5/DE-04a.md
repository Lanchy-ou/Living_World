# Task DE-04a: Specify the display/0.3 envelope for pack entities

**Owner decisions recorded on 2026-12-09.** The owner accepted the
[starter display plan](../../plans/starter-display-plan-v0.1.md) with all four §5
decisions as recommended: the scripted M13 craft run is the first `starter-v1`
recording; each frame carries one generic `entities` list; Watch keeps reading
`display/0.2`; the craft run ships as a second bundled example labelled as scripted.
The owner started this task the same day ("Start DE-04a").

## Brief

```text
Task ID / title: DE-04a — Specify the display/0.3 envelope for pack entities
Spec baseline (commit SHA): 930120b on task/PLAN-starter-display (main 5ece39d plus the
  accepted starter display plan).
Executor: Claude Code session, Opus 5.5 (asset library plan §6 item 5: Opus for
  catalogue and tooling). Gate 2: Claude Code (the coordinating session). Gate 3: the
  owner signs the spec.
Goal: a new spec docs/spec/display-envelope-v0.3.md that lets a display file carry every
  starter-v1 thing Watch must draw (deposits, ground and held items, campfire, shelter
  site and shelter), with their public state, so that DE-04b can implement the exporter
  and FE-06 the viewer without inventing field meanings.
Non-goals: any code, schema, generator or fixture change (DE-04b); any viewer change
  (FE-06); running a model resident in starter-v1 (LR-02); changing world rules, the
  WAP or IA protocols, or display-envelope-v0.2.md.
Lane / depends on: post-P3.5 viewer. Depends on the accepted plan. Blocks DE-04b and
  FE-06.
Allowed files / forbidden dependencies: see Allocation.
Deliverables: the v0.3 spec, a short source inventory (as DE-01-proposal.md was for
  v0.2) proving each field from code, open-question entries for anything the code does
  not settle, and the handoff.
Acceptance: see Acceptance.
Verification commands: see Verification.
Open risks / deferred decisions: listed under Questions the spec must answer.
```

## Allocation

| Allowed paths | Deliverable |
| --- | --- |
| `docs/spec/display-envelope-v0.3.md` (new) | The `display/0.3` wire format. Write it as a delta on v0.2: state that every v0.2 rule holds unless this file replaces it, then specify only what changes. |
| `docs/tasks/post-p3.5/DE-04a-inventory.md` (new) | Source inventory: for each new field, the engine, pack or exporter code it comes from (path and symbol), and whether a resident could perceive it. |
| `docs/spec/open-questions.md` | Append `OQ-DE-04-1` (one entry, numbered items) only if something stays undecided. Append at the end of the file. |
| `docs/tasks/post-p3.5/DE-04a.md` | Handoff. |

Read anything; edit nothing else. In particular do not edit `display-envelope-v0.2.md`,
`frontend-design-v0.2.md`, any other spec, ADR, code or test.

## Facts already established (verify, do not trust blindly)

- `display/0.2` and its exporter: `docs/spec/display-envelope-v0.2.md`,
  `backend/src/living_island/contract/display_v2.py`,
  `backend/src/living_island/sim/v2/harness/display.py`. Frames have typed members for
  fruit trees, fruit piles and the one canteen. `residents[].control` is
  `Literal["model", "rule"]`.
- The live LLM harness (`sim/v2/harness/live_resident.py`) binds only `compat-v1`.
- `starter-v1` is an overlay on the `compat-v1` base (`sim/v2/scenarios/starter.py`).
  Its archetypes (`content/packs/starter-v1/archetypes.toml`) declare public `observe`
  fields: `stock_amount`, `water_amount`, `wear_state`, `fire_state`. Deposit kinds are
  instances (`instances.toml`), not archetypes.
- The craft run: `sim/v2/scenarios/craft/` (`opening()`, `script.py`, `route.py`),
  three residents driven by scripted `ModelTurn`s in `starter-v1`, seed 201486072.
- The library catalogue the viewer will map to: `tools/blender/library/catalogue.py` and
  `tools/blender/poses/catalogue.py` (ART-03, ART-04). ART-04 drew the shelter site in
  four stages by work ticks (marked, stocked, worked 1–15, nearly done 16–23) and the
  campfire as burning, embers and out.

## Questions the spec must answer

Answer each from code. Where the code does not settle it, make the smallest reversible
choice, say so in the spec, and add it to `OQ-DE-04-1`.

1. **Membership.** Which world things go into `entities`, and which stay in the v0.2
   typed members (trees, fruit piles, canteen, residents, corpses)? Every world thing
   appears in exactly one member. Say what a `compat-v1` export contains (expected: an
   empty list) and what `starter-v1` adds.
2. **Row fields.** Entity ID, archetype ID, instance ID where placed, location (tile,
   held by resident, inside a container, in a store; match the v0.2 endpoint kinds),
   and public state. Define ordering and uniqueness.
3. **Public state.** Is it exactly the pack's `observe` values as a resident would
   perceive them (bands or descriptors), or raw component values? The plan says copy,
   not derive, and Watch shows nothing a resident could not see. If a value the
   library needs (for example the campfire's burning/embers/out, or an axe's wear)
   is only available raw, say how it is exposed without breaking that rule.
4. **Processes.** How the shelter build appears: its process entity, recorded work
   ticks, contributors, and whether ART-04's four site stages can be chosen from public
   data. If not, say what FE-06 may draw instead.
5. **Scripted control.** The craft run's residents are driven by a script through the
   model turn path. Watch must not present them as model residents or present scripted
   words as model words. Define how the header labels them (for example a third
   `control` value, or a run-level `driver` field) and what `speech_origin` and
   `self_reports` contain for them.
6. **Poses.** Confirm that the active action and the public events give FE-06 the verb
   it needs to pick a work pose, for every verb in the poses catalogue. Name any verb
   that cannot be told apart.
7. **Version handling.** Exporters write `display/0.3` for all new exports; Watch reads
   `0.2` and `0.3`. Restate the refusal messages that change, and keep the `0.1`
   message.
8. **Size.** Estimate the craft run's file size and frame count at `0.3`, and say
   whether it fits as a bundled example beside `showcase-day1.json`.

## Acceptance

1. The spec defines every new member with type, nullability, ordering and meaning,
   and states which v0.2 sections it replaces.
2. Each of the eight questions has an answer in the spec or an `OQ-DE-04-1` item.
3. Every field in the inventory cites the code it comes from. No field is invented.
4. Nothing in Watch can reveal private state: prompts, memories, unadopted output, or
   any world value a resident at that tile could not perceive. The spec says so for
   each new field.
5. A `compat-v1` run exported as `0.3` differs from its `0.2` export only in the
   version string and the new member(s); the spec states this.
6. English, plain style, matching v0.2's register. No code changes.

## Verification

```sh
git diff --check main...HEAD
git diff --stat main...HEAD   # only the allocated paths
```

Check every relative link in the new files resolves. No CI command is required for a
docs-only change, but the branch must not break CI.

## Handoff

Append below: what changed, commands and results, deviations, open questions, and the
seven required fields (see `docs/tasks/_template.md`).
