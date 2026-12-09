# DE-04a · Source inventory for display/0.3

Every new or changed field of the [display/0.3 envelope](../../spec/display-envelope-v0.3.md)
with the code it comes from, and whether a resident could perceive it. The baseline is
`606edf9` (branch `task/DE-04a-display-envelope-v03`). [DE-04a card](DE-04a.md)

Python module paths below are relative to `backend/src/living_island/`.
`items` denotes [world/v2/engine/items.py](../../../backend/src/living_island/world/v2/engine/items.py),
`state` denotes [world/v2/engine/state.py](../../../backend/src/living_island/world/v2/engine/state.py),
`observe` denotes [world/v2/engine/observe.py](../../../backend/src/living_island/world/v2/engine/observe.py),
`perception` denotes [world/v2/engine/perception.py](../../../backend/src/living_island/world/v2/engine/perception.py)
and `WAP` denotes [world/v2/protocol.py](../../../backend/src/living_island/world/v2/protocol.py).

## Entity rows (`frames[].entities[]`)

The exporter reads the world at each committed boundary, as
[`sim/v2/harness/display.py::display_frame`](../../../backend/src/living_island/sim/v2/harness/display.py)
does for 0.2 members. Rows iterate `state.WorldState.entities` in sorted key order, as
`items.entities_at` does.

| Field | Source (path and symbol) | Perceivable? |
| --- | --- | --- |
| Membership | `observe.sight_place(state, entity.place)` is not None (tile, held, or inside a process). `perception.sample_sight` admits exactly those places; `perception.inventory_view` gives the holder its held items. Owner decision on OQ-P3.5-EN-05: other containers expose only their own descriptors. Folding of `fruit`, `canteen` and `water` follows [`sim/equivalence/v2_extract.py::snapshot`](../../../backend/src/living_island/sim/equivalence/v2_extract.py). | Yes, by definition: a row exists only for an entity some resident at that tile perceives. |
| `id` | `state.Entity.entity_id`. Placed instances use their pack key: `world/v2/engine/tick.py::place_entities` (`state.entities[key] = Entity(key, …)`). Created entities: `world/v2/engine/ids.py::entity_candidate` (`"e:" + 16 hex`). | Yes: `WAP.EntityView.entity_id`, `WAP.ItemView.entity_id`. |
| `kind` | `pack.archetypes[entity.archetype_id].kind`, as in `perception.sample_sight`. Pack values: [`content/packs/starter-v1/archetypes.toml`](../../../content/packs/starter-v1/archetypes.toml) `kind`. | Yes: `WAP.EntityView.kind`. |
| `archetype_id` | `state.Entity.archetype_id` via `items.inspect_view` (`InspectView.archetype_id`). | Yes: `EntityView.archetype_id`, `ItemView.archetype_id`. |
| `material_id` | `state.Entity.material_id` via `items.inspect_view`. Deposit materials: [`content/packs/starter-v1/instances.toml`](../../../content/packs/starter-v1/instances.toml) `material`. | Yes: `EntityView.material_id` (true material, WAP spec §5.2). |
| `quantity` | `state.Entity.quantity` when the kind is `item`, else null, as in `perception.sample_sight` (`quantity=entity.quantity if kind == "item" else None`). | Yes: `EntityView.quantity`, `ItemView.quantity`. |
| `where` | `items.transfer_endpoint(entity.place)`, the same encoding as the 0.2 `item_transferred` endpoints ([`contract/display_v2.py::Endpoint`](../../../backend/src/living_island/contract/display_v2.py)). Place types: `state.OnTile`, `state.Held`, `state.Inside`. | Yes. A tile entity is seen on its tile. A held entity is in its holder's inventory. Process contents are seen at the process's tile. |
| `position` | `items.tile_of(state, entity.place)`. | Yes: `EntityView.position` for tile and process contents (`observe.sight_place`). For held items, the holder's public position. |
| `descriptors` | `items.inspect_view(state, pack, entity, inspect=False).descriptors`: visible properties from `items.true_values`, material and instance apparent values, `observe` counts through `items.observed_count` and the property tables, and the `progress` word from `items.progress_descriptor`. | Yes: the identical call fills `EntityView.descriptors` (`perception.sample_sight`) and `ItemView.descriptors` (`perception.inventory_view`). `on_inspect` and `on_use` properties are excluded there. |

### Descriptor values used in starter-v1

| Archetype | `observe` field → public name | Words | Source |
| --- | --- | --- | --- |
| `deposit` | `store.count` → `stock_amount` | `empty` (0), `a little` (≤3), `plenty` | [`content/vocabulary/vocab-0.1.toml`](../../../content/vocabulary/vocab-0.1.toml) property `stock_amount` |
| `clay_pot` | `container.count:water` → `water_amount` | `empty`, `one serving`, `two servings` | vocabulary property `water_amount` |
| `stone_axe` | `durability.left` → `wear_state` | `nearly broken` (≤2), `worn` (≤9), `sound` | vocabulary property `wear_state` |
| `campfire` | `fuel.ticks_left` → `fire_state` | `out` (0), `embers` (≤3), `burning` | vocabulary property `fire_state` |
| `shelter_site` | built-in `progress` | `started`, `halfway`, `nearly_done` | `items.progress_descriptor` |

Other visible properties (`hardness`, `strength`, `sharp`, `long`, `dry`) come from the
same vocabulary file and the materials in
[`content/packs/starter-v1/materials.toml`](../../../content/packs/starter-v1/materials.toml).

## Header and event changes

| Field | Source | Perceivable? |
| --- | --- | --- |
| `replay_schema_version = "display/0.3"` | New constant. 0.2: `contract/display_v2.py::DisplayReplay.replay_schema_version`, written by `sim/v2/harness/display.py::Display.bundle`. | Run metadata, not world state. |
| `residents[].control = "script"` | The craft run's driver: [`sim/v2/scenarios/runtime.py::scripted`](../../../backend/src/living_island/sim/v2/scenarios/runtime.py) binds each `ModelTurn` from [`sim/v2/scenarios/craft/script.py::CraftScript.choose`](../../../backend/src/living_island/sim/v2/scenarios/craft/script.py) through `TurnRequest.bind`, with no model call. 0.2 values: `contract/display_v2.py::Resident.control`. | Run metadata. It hides nothing; it stops script words being shown as model words. |
| `speech_origin = "script"` | Same driver. 0.2 rule: `Display.settlement` gives `rule` to residents outside `model_residents`. | The line itself is public in 0.2. Only its attribution changes. |
| No `self_reports` for script residents | `CraftScript` puts `step.label` into `IntentShape.reason` (`craft/script.py::turn`). 0.2 writes reports only for `decision.origin == "model"` (`Display.settlement`). | Excluded: the labels are the script's words, not a resident's. |

## Data the spec relies on but does not add

| Use | Existing public data | Source |
| --- | --- | --- |
| Pose verb | `frames[].residents[].active_action.action_type` (`intent.verb or intent.action`) | `display.py::display_frame` |
| Rule of a finished act | `act_settled.payload.rule_id`, joined by `intent_id` | `contract/display_v2.py::SettlementPayload`; the engine sets `intent_id` from the action (`world/v2/engine/events.py::EventWriter.emit`) |
| Contribution target | `action_started.target_id` (the intent's entity target) | `EventWriter.emit` (`target_id = action.intent.target.id`) |
| Drops into a process | `item_transferred` with an `in` endpoint | `items.transfer_endpoint` |
| Pose stances | `tools/blender/poses/catalogue.py::VERBS` | [poses catalogue](../../../tools/blender/poses/catalogue.py) |
| Library states | `tools/blender/library/catalogue.py::DEPOSIT_STATES`, `FIRE`, `SITE` | [library catalogue](../../../tools/blender/library/catalogue.py) |

Not carried, because no resident perceives it: raw component values (`store.count`,
`fuel.ticks_left`, `durability.wear`, `process.work_done`), `process_progressed` events,
contents of non-process containers, owners, lineage and creation ticks.

## Facts from the card, checked at 606edf9

| Card fact | Result |
| --- | --- |
| 0.2 exporter and model; typed members for trees, fruit piles, canteen; `control` is `Literal["model", "rule"]` | Confirmed: `contract/display_v2.py::Resident`, `contract/replay.py::DisplayFrame`, `sim/v2/harness/display.py`. |
| Live harness binds only `compat-v1` | Confirmed: `sim/v2/harness/live_resident.py` imports and calls `load_compat_pack`. |
| `starter-v1` overlays `compat-v1` | Confirmed: `sim/v2/scenarios/starter.py::load_starter_pack`; `pack.toml` has `extends = "compat-v1"`. |
| Public `observe` fields `stock_amount`, `water_amount`, `wear_state`, `fire_state`; deposit kinds are instances | Confirmed: archetypes and instances files above. All four properties are `visible`. |
| Craft run: `opening()`, `script.py`, `route.py`, three scripted residents, seed 201486072 | Confirmed. Also: run ID `craft-201486072`, final tick 126 (`craft/__main__.py::FINAL_TICK`). |
| ART-04 site stages and campfire states | Confirmed in `library/catalogue.py::SITE` and `FIRE`. |

## Craft run measurement

A scratch script (outside the repository, nothing committed under `runs/`) stepped the
craft run as `tests/v2/m13/craft/test_craft_witnesses.py::trace` does. At each boundary
it called `display_frame`, filtered events with `PUBLIC_FIELDS`, and built rows with the
functions above. It made no model calls. Results: 127 frames, 667 public events, at most
20 rows per frame, `llm_call_id` null on every event, 1,230,375 compact bytes for frames
plus events (26,201 gzipped), and 899,515 bytes for `entities` alone (465,486 with only
`observe` fields and `progress`). Every pose verb (`gather`, `strike`, `cut`, `combine`,
`build`, `light`) is the active action in at least one frame. No boundary finds a pot
inside the campfire.
