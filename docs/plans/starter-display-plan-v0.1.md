# Starter display plan v0.1 (DE-04, FE-06)

Status: accepted by the owner on 2026-12-09 (all four decisions in §5 as recommended).
Proposed by Claude Code the same day, at the owner's request ("Plan DE-04/FE-06"). Nothing here changes a frozen spec; DE-04 proposes a spec
change that needs the owner's Gate 3 signature.

Progress (2026-12-11): complete. DE-04a (#93, Gate 3 signed 2026-12-09), DE-04b (#94) and
FE-06 (#95, Gate 3 signed 2026-12-09) are merged. LR-02, the "later" row of §3, ran after
the owner started it on 2026-12-09 and is merged (#98); LR-03 (#100) and LR-04 (#105)
followed under the owner's direction of 2026-12-10. See the
[post-P3.5 card index](../tasks/post-p3.5/README.md).

## 1. Goal

Let Watch show a `starter-v1` run: deposits, ground items, the campfire, the shelter site
and shelter, and residents in their work poses. The clay library for all of these is on
`main` (ART-03, ART-04, CH-03; see the [asset library plan](asset-library-plan-v0.1.md)).
Under rule 2.1 of that plan, the library enters the Watch scene only when the recorded data
carries the matching thing. Today no display file can carry it.

## 2. What exists today

1. **The display envelope is compat-shaped.** `display/0.2`
   ([spec](../spec/display-envelope-v0.2.md),
   [exporter](../../backend/src/living_island/sim/v2/harness/display.py)) has typed frame
   members for fruit trees, fruit piles and the one canteen. It has no member for any other
   entity, state field or process.
2. **The live LLM harness runs only `compat-v1`.** `live_resident.py` binds the
   compatibility pack (`load_compat_pack`). No code runs a model resident in `starter-v1`.
3. **Rule residents do not craft.** The `starter-v1` rule-based week (M13) uses the
   `rule-based-v0/base/visible` policy, which eats, drinks and rests. It never uses a
   starter verb, so a recording of it would show deposits but no crafting, fire or shelter.
4. **The scripted craft run uses almost every starter verb.** The M13 craft scenario
   (`sim/v2/scenarios/craft/`) drives Ella, Mia and Ryan with scripted turns in
   `starter-v1`: gather, knap, twist cord, make an axe, cut wood, light a fire, shape, bake,
   fill and drink from a pot, mark a shelter site, contribute work and sleep in the
   shelter. It is deterministic and costs nothing.

So "a `starter-v1` run worth showing" (asset plan §5) does not exist yet. A model-driven
one needs new harness work and paid runs, which is the M15 preparation the owner has
deferred.

## 3. Proposed tasks

| Order | Task | Scope | Executor | Gate 3 |
| --- | --- | --- | --- | --- |
| 1 | DE-04a | Spec: `display/0.3` envelope that carries pack entities (§4.1) | Opus 5.5 | Owner signs the spec |
| 2 | DE-04b | Exporter, contract model, generated schema and types; export the scripted craft run as a committed fixture | Opus 5.5 | No |
| 3 | FE-06 | Watch draws `display/0.3` entities from the library, residents in work poses, fire light at night | Fable 5.2 | Owner signs the look |
| later | LR-02 | Run a model resident in `starter-v1` (harness binding, then a paid pilot) | Opus 5.5 | Owner approves the spend |

DE-04b and FE-06 touch disjoint files (backend and contract against `frontend/src`), so
FE-06 can start as soon as DE-04a is signed, working from the fixture once DE-04b lands.
LR-02 is listed only to show where a living run would come from; it is not proposed now.

## 4. Design outline

### 4.1 DE-04a: the envelope

Each frame gains one generic `entities` list instead of a typed member per archetype.
A row carries:

- `id`, `archetype_id` and, for a placed instance such as a deposit, its `instance_id`
  (the deposit kind, for example `flint_scatter_01`, is an instance, not an archetype);
- `where`: one of `tile` (position), `held` (resident ID) or `inside` (container ID),
  matching the WAP transfer endpoints;
- `observed`: the archetype's `observe` fields from the pack, under their public names
  (`stock_amount`, `water_amount`, `wear_state`, `fire_state`), copied, not derived. These
  are what a resident standing there can perceive, so Watch shows nothing a resident
  could not see.

Processes (the shelter build) appear as rows with their recorded work ticks and stage.
The viewer maps `archetype_id` and `observed` fields to a library mesh through the existing
catalogue. An archetype it has no mesh for is drawn as a neutral marker, as frontend
design D7 does for an unknown resident: never hidden and never guessed.

The `act_settled` event already carries `verb`; together with the active action it is
enough to choose a work pose. No new event type is needed.

Fruit trees, fruit piles and the canteen keep their typed members, so a compat run
exports the same frames as before apart from the version string and an empty
`entities` list.

### 4.2 DE-04b: exporter and fixture

The exporter reads public entity state from the world snapshot through the protocol
boundary, as it does for trees today. The craft run is exported once into
`frontend/public/examples/` (or a test fixture folder; see decision 3) with its SHA-256
in a test, so both the backend and the viewer test against the same bytes.

### 4.3 FE-06: Watch

- Load `library.glb` and `poses.glb` only when the open file has a non-empty `entities`
  list. A compat file downloads nothing new.
- Draw each entity at its tile with its state mesh; held items in hand as CH-01 does for
  fruit and the canteen.
- While a resident's active action has a starter verb, swap to that verb's pose figure.
- Fire light at night (OQ-ART-04-1, left to FE-06).
- Inspector rows for entities use the copied `observed` fields and the pack's display names.

This reverses LIB-01 for the two files: they move back under `public/clay/` because the
production viewer now uses them. The LIB-01 test is changed to say they are loaded
lazily, not that they are absent.

## 5. Owner decisions (2026-12-09)

The owner chose the recommended option for each.

1. **Which run comes first.** Recommended: export the scripted craft run now (free,
   deterministic, shows nearly every asset). Alternative: build LR-02 first and wait for a
   model-driven run.
2. **Envelope shape.** Recommended: one generic `entities` list (§4.1), so later packs add
   archetypes without a schema change. Alternative: typed members per archetype, like
   trees today.
3. **Old `display/0.2` files.** Recommended: the viewer keeps reading `0.2` and reads
   `0.3`; the bundled compat example stays as it is. Alternative: `0.3` only, and
   re-export the bundled example (needs the retained M14 run data).
4. **Where the craft fixture lives.** Recommended: bundled as a second example in Watch's
   picker, labelled "scripted craft demo, no model". Alternative: test fixture only, not
   offered in the picker.

## 6. Cost and time

DE-04a, DE-04b and FE-06 need no model calls. Each passes Gate 1 and Gate 2 as usual.
LR-02, if the owner later approves it, is the first step with a running cost (about
CNY 0.54 per resident-day measured in M14).
