# V2 display envelope 0.3

Status: accepted (owner, Gate 3, 2026-12-09, "Sign as proposed"), task DE-04a, with every
OQ-DE-04-1 choice as written. It follows the accepted
[starter display plan](../plans/starter-display-plan-v0.1.md). Choices the code does not
settle are marked "Choice" and listed in
[OQ-DE-04-1](open-questions.md#oq-de-04-1-display03-choices).

## Scope and relation to 0.2

A `display/0.3` file is a [`display/0.2`](display-envelope-v0.2.md) file with two
changes: frames carry pack entities in one generic `entities` list, and a resident may be
driven by a script. Every rule of the 0.2 specification holds for 0.3 unless this file
replaces it. This file replaces these parts of 0.2:

| 0.2 section | What 0.3 changes |
| --- | --- |
| Scope and version | The version string, the versions Watch reads and the refusal text (§7). |
| Header and frames, `residents` row | `control` gains `script` (§4). |
| Header and frames, frame contents | Each frame adds `entities` (§1–§3). |
| Public events, spoken rows | `speech_origin` gains `script` (§4). |
| Dated self-reports | Script residents supply no rows (§4). |

0.3 adds no event type and changes no event payload. The WAP and IA protocols keep their
own versions. Task DE-04b adds the executable field definitions and a generated
standalone JSON Schema beside the 0.2 ones. Until it lands, this text is the definition.
The [source inventory](../tasks/post-p3.5/DE-04a-inventory.md) cites the code for every
new field.

A `compat-v1` run exported as 0.3 differs from its 0.2 export only in the version string
and an empty `entities` list on every frame. Nothing in a `compat-v1` world becomes a row
(§1), and its residents are `model` or `rule`, as before.

## 1. Membership

Each world entity that a resident could perceive appears in exactly one frame member.

| Thing | Member |
| --- | --- |
| Resident | `residents`, as in 0.2. |
| Corpse (an entity without an archetype) | `corpses`, as in 0.2. |
| `fruit_tree` | `fruit_trees`, as in 0.2. |
| `fruit` held by a resident or on a tile | The holder's `fruit_count`, or `ground_fruit` by tile, as in 0.2. |
| The `canteen` held by a resident or on a tile | The holder's `canteen_servings`, or `ground_canteen`, as in 0.2. |
| `water` inside the canteen or a clay pot | No row. It shows as the canteen's servings (0.2) or as the pot row's `water_amount` descriptor. The packs create water only there (`compat_fill_canteen`, `fill_pot`). |
| Every other entity a resident could perceive | One row in `entities`. |

"A resident could perceive" follows the engine's sight rule
(`world/v2/engine/observe.py::sight_place`, owner decision on OQ-P3.5-EN-05). An entity
is perceivable when it lies on a tile, is held by a resident (its holder perceives it in
inventory), or lies inside a process entity (a process is an open workspace). An entity
inside any other container is not perceivable, and it has no row. In `starter-v1` this
means an unfired pot inside a campfire, and water inside the canteen or a pot, which
shows through its container instead.

**Choice (OQ-DE-04-1 item 1).** Fruit and the canteen stay in their 0.2 members only
while held or on a tile. Inside a process entity, for example a shelter site, they become
rows, because 0.2 has no member for them there. While the canteen is a row,
`ground_canteen` is null and every resident's `canteen_servings` is null.

A `compat-v1` world has no archetype outside the 0.2 members, and its only container
(the canteen) holds only water. So every `compat-v1` frame has an empty `entities` list.
In `starter-v1`, rows carry the deposits (`deposit` features), the items made or gathered
(`stone`, `flint_nodule`, `sharp_flake`, `branch`, `vine`, `grass_tuft`, `cord`,
`clay_lump`, `unfired_pot`, `clay_pot`, `stone_axe`, `rotten_fruit`), the `campfire` and
`shelter` structures, and the `shelter_site` process.

## 2. Entity rows

`frames[].entities` is a required array. It may be empty. Rows are ordered by `id` in
ascending code-point order, and an `id` appears at most once per frame.

| Member | Type | Meaning |
| --- | --- | --- |
| `id` | string | The entity ID. A placed instance keeps its pack instance ID (for example `flint_scatter_01`). The engine gives an entity made during the run an ID of the form `e:` and 16 lowercase hex digits. There is no separate instance member. |
| `kind` | `item`, `structure`, `process` or `feature` | The archetype's kind, as in the WAP `EntityView.kind`. |
| `archetype_id` | string | The archetype. A deposit's kind (clay bank, flint scatter and so on) is not an archetype. It follows from `archetype_id = "deposit"` and `material_id`. |
| `material_id` | string or null | The entity's material, as in `EntityView.material_id`. Perception always shows the true material (WAP §5.2). Null where the archetype has no material, for example the campfire, shelter site and shelter. |
| `quantity` | positive integer or null | Units in this stack. Not null exactly when `kind` is `item`, as in `EntityView.quantity`. |
| `where` | object `{kind, id}` | The entity's place, in the 0.2 transfer endpoint encoding. `tile` with `id` `"x,y"`; `held` with the resident ID; `in` with the containing entity's ID. A row never has `store`. |
| `position` | `{x, y}` | The tile the entity is on: the tile itself, the holder's position, or the container's position. |
| `descriptors` | array of `{property_id, value}` | Public state (§3), ordered by `property_id`, each `property_id` at most once. May be empty. |

Cross-field rules, checked at load as 0.2 checks its members:

1. A row `id` differs from every resident, tree and corpse ID in the file.
2. An `id` keeps the same `kind`, `archetype_id` and `material_id` in every frame in
   which it appears.
3. `archetype_id` is never `fruit_tree`. A `fruit` or `canteen` row has
   `where.kind = "in"`.
4. `position` lies on the map. For `tile`, `where.id` is `position` written as `"x,y"`.
   For `held`, `where.id` is a roster resident and `position` is that resident's
   position in the same frame. For `in`, `where.id` is the `id` of a `process` row in the
   same frame, and `position` is that row's position.
5. While a `canteen` row exists, `ground_canteen` and every `canteen_servings` are null.

Rows say nothing about ownership, lineage, creation tick or component values. Those are
not part of perception.

## 3. Public state

`descriptors` is copied, not derived. It is the list the engine builds for a resident
that sees the entity without inspecting it:
`world/v2/engine/items.py::inspect_view(state, pack, entity, inspect=False).descriptors`.
The same function fills `EntityView.descriptors` for sight and `ItemView.descriptors` for
a holder's inventory. So each value is a descriptor word, never a raw component value.

The list holds:

- the archetype's `observe` fields under their public names, as words from the property's
  descriptor table (`stock_amount`, `water_amount`, `wear_state`, `fire_state`);
- the built-in `progress` word of a process entity (`started`, `halfway`, `nearly_done`,
  by thirds of `work_required`);
- every other `visible` property, with its apparent value where the material or instance
  declares one (WAP §5.2). An instance that looks stronger than it is shows the word for
  how it looks.

`on_inspect` and `on_use` properties never appear. Watch shows these words and nothing
else about an entity's state. A row shows no prompt, memory, unadopted output, true value
behind an apparent one, or component value a resident at that tile could not perceive.

**Choice (OQ-DE-04-1 item 2).** The plan's outline named only the `observe` fields. This
spec copies the whole visible list, because it is exactly what a resident sees, and so
needs no second definition of "public". It also lets the inspector show how a deceptive
vine looks. The cost is size (§8). Keeping only `observe` fields and `progress` is a
filter that DE-04b could apply without changing any other rule.

What the library's states need, and what the words give:

| Library state (ART-03, ART-04) | Public words | What FE-06 draws |
| --- | --- | --- |
| Campfire `burning`, `embers`, `out` | `fire_state`: `burning` (4 or more ticks of fuel), `embers` (1–3), `out` (0) | The same three states. The thresholds are the library's. `fire_goes_out` consumes a campfire at zero fuel, so `out` is rare. |
| Campfire with a pot (`_pot` variants) | None. The pot inside is not perceivable (§1). | The campfire without a pot. In the craft run, no frame has a pot in the fire. |
| Deposit `full`, `partial`, `empty` (by `store.count` against capacity) | `stock_amount`: `plenty` (4 or more), `a little` (1–3), `empty` (0) | **Choice (OQ-DE-04-1 item 3):** `plenty` as full, `a little` as partial, `empty` as empty. Capacity is not perceivable. |
| Axe wear | `wear_state`: `sound`, `worn`, `nearly broken` | The library has one axe. The word is for the inspector. |
| Clay pot water | `water_amount`: `empty`, `one serving`, `two servings` | The library has one pot. The word is for the inspector. |

## 4. Scripted control

A script resident is driven by a deterministic program through the model-turn path: the
program builds each `ModelTurn`, and the harness binds it with no model call. The craft
run's three residents are script residents.

- `residents[].control` is `model`, `rule` or `script`. Watch labels a script resident as
  scripted. It never presents a script resident as a model resident, nor its turns as
  model output.
- A line spoken by a script resident carries `speech_origin = "script"`. `script` appears
  exactly for script residents' lines, as `rule` does for rule residents. A model
  resident's lines stay `model` or `fallback`.
- Script residents supply no `self_reports` rows. The craft script writes a label such as
  "hand harvest" into each intent's `reason`. Those words are the script's, so they stay
  out of the file. Only `model` residents have reports, as in 0.2.
- Events keep their recorded `llm_call_id`. The craft run records none.

**Choice (OQ-DE-04-1 item 4).** A third `control` value, rather than a run-level driver
field, keeps the label where 0.2 already puts it. It also allows a later run that mixes
scripted and model residents.

## 5. Processes and the shelter build

The shelter build appears through existing members and rows. No new member is needed.

- `mark_shelter_site` (verb `build`) creates a `shelter_site` row (`kind` `process`) on
  the target tile. Its `progress` word shows the work done: `started` for 0–7 of 24 work
  ticks, `halfway` for 8–15 and `nearly_done` for 16–23.
- Materials dropped into the site are rows with `where.kind = "in"` and the site's ID.
  The 0.2 `item_transferred` rows record each drop with an `in` endpoint.
- A contributor has `active_action.action_type = "contribute"`. Its `action_started`
  row, joined by `intent_id`, has the site's ID as `target_id`.
- `finish_shelter` consumes the site and creates a `shelter` row on the same tile.

The raw work count is not carried. A resident perceives only the `progress` word, and the
engine's `process_progressed` event is not a public row.

ART-04 drew four site stages: marked (no contents, 0 work), stocked (contents, 0 work),
worked (1–15) and nearly done (16–23). Public data gives `nearly_done` exactly. It
cannot tell 0 work from 1–7 work. **Choice (OQ-DE-04-1 item 5):** FE-06 draws

| `progress` | Contents rows | Stage drawn |
| --- | --- | --- |
| `nearly_done` | any | nearly done |
| `halfway` | any | worked |
| `started` | at least one | stocked |
| `started` | none | marked |

So the worked stage shows from 8 work ticks rather than from 1.

## 6. Poses

The 0.2 frame already gives FE-06 the verb. `active_action.action_type` is the intent's
verb for an `act` action and the action name otherwise (for example `contribute`). The
`action_started` and `act_settled` rows carry `verb` too. Every stance in
`tools/blender/poses/catalogue.py` can be chosen from the verb:

| Stance | Verbs | Rules |
| --- | --- | --- |
| `gather` | `gather` | `gather_deposit` (and `compat_gather_fruit` for fruit trees) |
| `strike` | `strike`, and `cut` (shared stance, OQ-ART-04-1 item 6) | `knap_flake`; `cut_wood_with_axe` |
| `combine` | `combine` | `twist_cord`, `make_stone_axe`, `bind_snaps`, `shape_pot` |
| `build` | `build` | `mark_shelter_site` |
| `light` | `light` | `light_fire`, `feed_fire` |

In the craft run each of these verbs is the active action in at least one frame.

What the verb does not tell apart while the action runs:

- **The rule within `combine` and `light`.** The catalogue's held items differ by rule
  (cord for `twist_cord`, axe for `make_stone_axe`, branch for `light_fire`). The rule
  becomes public only in the `act_settled` row at settlement, joined by `intent_id`.
- **Sleep in a shelter and ordinary sleep** (`sleep_in_shelter`, which allows a
  distance of 0 or 1, against `compat_sleep` and `compat_sleep_cave`) are told apart the
  same way. In the craft run Ella sleeps on the tile next to the shelter, not on its tile.
- **A tree and a deposit for `gather`** are told apart by the `action_started` row's
  `target_id`.

**Choice (OQ-DE-04-1 item 6).** The file is a finished recording, so FE-06 may look ahead
to the `act_settled` row with the same `intent_id` to pick a rule's held item or the
shelter sleep. Otherwise it draws the stance with empty hands. The envelope adds no
member for this.

`contribute` has no stance in the poses catalogue (OQ-DE-04-1 item 7). FE-06 chooses
between the `build` stance and the standing figure.

## 7. Versions

**Amended by CR-MT-02 (2026-12-12), signed by the owner 2026-12-12**

Exporters write `"display/0.3"` for every new display projection. Watch reads `"display/0.2"` and
`"display/0.3"`. Each version is checked against its own schema and its own cross-field
rules. A 0.2 file has no `entities` member, and its residents are `model` or `rule`. The
bundled `compat-v1` example stays a 0.2 file.

Watch also reads an opt-in file with `terrain_schema_version` set to `"terrain/0.1"`.
Its `display` member is an unchanged `display/0.3` projection, including the hash of
the map rows joined by LF with a final LF. Its `relief` holds a map-sized grid of
signed safe integers (`elevations`) and a positive safe integer (`stamina_per_level`).
The outer `map_hash` is the engine's SHA-256 of a compact JSON object with sorted
keys, where `base` is `display.map_hash` and `relief` contains both the grid and the rate.

If the top-level `terrain_schema_version` member is present, Watch checks the whole
file against the terrain schema before checking the display and relief together.
An unsupported terrain version or other schema failure reports
"The file is not a valid ReplayBundle (…)" with the first error. Once the schema
passes, a grid size mismatch reports a `relief` cross-field error and a mismatch in
either hash reports a `map_hash` cross-field error. Watch shows the error and
refuses the whole file.

Without `terrain_schema_version`, the replay version refusal messages are unchanged:

- A missing or non-string version still reports "Missing or invalid replay version."
- Version `"0.1"` still reports "This replay uses the retired 0.1 display format. Open it
  in the archived viewer. For a v2 run, use a new v2 display export."
- Any other string reports "Unsupported replay version ‘…’. This viewer supports
  display/0.2 and display/0.3." The second sentence replaces "This viewer supports
  display/0.2."

A refusal still preserves the previously loaded replay and tick.

## 8. The craft run at 0.3

The scripted M13 craft run (`sim/v2/scenarios/craft/`, seed 201486072, run ID
`craft-201486072`) records ticks 0 to 126 (`FINAL_TICK`), so its file has 127 frames.
A scratch projection with the existing frame and event code, plus rows as defined here,
measured:

| Part | Compact UTF-8 bytes |
| --- | --- |
| 0.2 frame members | 139,217 |
| Public events (667 rows) | 190,226 |
| `entities` (at most 20 rows per frame) | 899,515 |
| Header (as the showcase) | about 5,000 |
| **Total** | **about 1.23 MB; about 26 KB gzipped** |

`self_reports` is empty and there is no speech. Keeping only `observe` fields and
`progress` (OQ-DE-04-1 item 2) would cut `entities` to 465,486 bytes, about 0.80 MB in
all. `showcase-day1.json` is 565,259 bytes (31 KB gzipped). No spec sets a byte budget
for examples, and Watch fetches an example only when it is picked. So the craft file fits
as the second bundled example at about 2.2 times the showcase's size, and smaller than it
gzipped.

The rows include all ten deposits, every item archetype of the run, a campfire
burning then in embers (17 frames), a shelter site through all three progress words
(27 frames), with its contents as `in` rows, and the finished shelter (7 frames). The run
has no rotten fruit and no `fire_state` `out`.
