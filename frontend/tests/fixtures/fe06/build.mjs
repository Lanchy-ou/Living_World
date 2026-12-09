// FE-06 hand fixture: a small display/0.3 file written by hand from display-envelope-v0.3
// §2 to §6. It is test input, NOT simulation output: no world rule made these rows, and a
// deposit does not empty or a fire burn down in it. It exists so that Watch can draw every
// library state before DE-04b's exporter and craft example land.
//
// Regenerate: `node tests/fixtures/fe06/build.mjs` (from frontend/). A test fails if the
// committed file drifts.
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = rel => fileURLToPath(new URL(rel, import.meta.url));
/** The island, clock bounds and thresholds are those of the bundled example. */
const base = JSON.parse(readFileSync(here("../../../public/examples/showcase-day1.json"), "utf8"));

const RUN = "fe06-hand";
/** Tick 0 is 12:00 and a tick is an hour: ticks 0 to 8 are day, 9 to 17 are night. */
const clock = { ...base.clock, tick_minutes: 60, start_hour: 12 };
export const PLATES = 9;
const LAST = 2 * PLATES;
const words = (...pairs) => pairs.map(([property_id, value]) => ({ property_id, value }))
  .sort((a, b) => (a.property_id < b.property_id ? -1 : 1));
/** The camp was laid out four rows further south, where the woods hid it from the camera. */
export const NORTH = 4;
const onTile = (x, south) => {
  const y = south - NORTH;
  return { where: { kind: "tile", id: `${x},${y}` }, position: { x, y } };
};

// Material words a resident sees (content/vocabulary/vocab-0.1.toml; vine and grass look
// other than they are, WAP §5.2).
const looks = {
  stone: [["hardness", "hard"], ["strength", "strong"]], flint: [["hardness", "hard"], ["strength", "sturdy"]],
  vine: [["strength", "strong"]], grass: [["dry", "dry"], ["strength", "weak"]], wood: [["hardness", "firm"], ["strength", "sturdy"]],
  clay: [["hardness", "soft"], ["strength", "weak"]], fired_clay: [["hardness", "firm"], ["strength", "sturdy"]], rotten_fruit: [],
};

/** Rows that never change. */
const fixed = [];
// Every deposit kind in the three looks of OQ-DE-04-1 item 3, one tile apart.
const kinds = [["clay_bank", "clay"], ["grass_patch", "grass"], ["stone_outcrop", "stone"], ["flint_scatter", "flint"],
  ["deadwood", "wood"], ["vine_tangle", "vine"]];
[["plenty", 37], ["a little", 39], ["empty", 41]].forEach(([stock, y], state) => kinds.forEach(([kind, material], i) => {
  fixed.push({ id: `${kind}_h${state + 1}`, kind: "feature", archetype_id: "deposit", material_id: material, quantity: null,
    ...onTile(28 + 2 * i, y), descriptors: words(["stock_amount", stock], ...looks[material]) });
}));
// Every item specimen on the ground, some as stacks and two tiles with two stacks.
const item = (id, archetype, material, quantity, place, extra = []) => ({ id: "e:" + id.padStart(16, "0"), kind: "item",
  archetype_id: archetype, material_id: material, quantity, ...place,
  descriptors: words(...(looks[material] ?? []), ...extra) });
fixed.push(
  item("a1", "stone", "stone", 1, onTile(40, 37)), item("a2", "flint_nodule", "flint", 1, onTile(40, 37)),
  item("a3", "sharp_flake", "flint", 2, onTile(41, 37), [["sharp", "sharp"]]),
  item("a4", "branch", "wood", 5, onTile(42, 37), [["long", "long"], ["dry", "dry"]]),
  item("a5", "vine", "vine", 1, onTile(43, 37), [["long", "long"]]), item("a6", "grass_tuft", "grass", 3, onTile(43, 37)),
  item("a7", "cord", "grass", 1, onTile(44, 37), [["long", "long"]]), item("a8", "cord", "vine", 1, onTile(44, 37), [["long", "long"]]),
  item("a9", "clay_lump", "clay", 2, onTile(45, 37)), item("b1", "unfired_pot", "clay", 1, onTile(45, 37)),
  item("b2", "clay_pot", "fired_clay", 1, onTile(46, 37), [["water_amount", "one serving"]]),
  item("b3", "stone_axe", "flint", 1, onTile(46, 37), [["sharp", "sharp"], ["wear_state", "worn"]]),
  item("b4", "rotten_fruit", "rotten_fruit", 2, onTile(47, 37)),
  // A branch dropped beside a deposit, and two rows the library has no sculpt for.
  item("b5", "branch", "wood", 1, onTile(36, 39), [["long", "short"], ["dry", "dry"]]),
  item("b6", "woven_basket", "grass", 1, onTile(47, 37)),
  { id: "signal_cairn_h1", kind: "structure", archetype_id: "signal_cairn", material_id: "stone", quantity: null,
    ...onTile(47, 39), descriptors: [] },
);
// The three fire words, the three progress words (one site empty, three stocked), the shelter.
const structure = (id, kind, archetype, x, y, ...pairs) => ({ id, kind, archetype_id: archetype, material_id: null,
  quantity: null, ...onTile(x, y), descriptors: words(...pairs) });
fixed.push(
  structure("e:00000000000000c1", "structure", "campfire", 41, 39, ["fire_state", "burning"]),
  structure("e:00000000000000c2", "structure", "campfire", 43, 39, ["fire_state", "embers"]),
  structure("e:00000000000000c3", "structure", "campfire", 45, 39, ["fire_state", "out"]),
  structure("e:00000000000000d1", "process", "shelter_site", 40, 41, ["progress", "started"]),
  structure("e:00000000000000d2", "process", "shelter_site", 42, 41, ["progress", "started"]),
  structure("e:00000000000000d3", "process", "shelter_site", 44, 41, ["progress", "halfway"]),
  structure("e:00000000000000d4", "process", "shelter_site", 46, 41, ["progress", "nearly_done"]),
  structure("e:00000000000000d5", "structure", "shelter", 48, 41),
);
// What lies in the three stocked sites: rows with an `in` place and the site's tile.
[["d2", 42], ["d3", 44], ["d4", 46]].forEach(([site, x], i) => {
  const inside = { where: { kind: "in", id: "e:00000000000000" + site }, position: { x, y: 41 - NORTH } };
  fixed.push(item(`f${i}1`, "branch", "wood", 4, inside, [["long", "long"], ["dry", "dry"]]),
    item(`f${i}2`, "grass_tuft", "grass", 6, inside), item(`f${i}3`, "cord", "grass", 2, inside, [["long", "long"]]));
});

const resident = (id, x, y, action = null) => ({ id, position: { x, y }, alive: true, satiety: 7400, hydration: 7800,
  stamina: 6900, health: 10000, fruit_count: 0, canteen_servings: null, active_action: action });
/** What a resident holds in every frame: one row each, and a second one for Mia from plate 4. */
const held = (id, resident_id, archetype, material, quantity, extra = []) =>
  item(id, archetype, material, quantity, { where: { kind: "held", id: resident_id } }, extra);

/**
 * One plate per tick, the same nine by day and by night. Each act lasts one tick: it
 * starts in its plate's tick (`action_started`, with the target where the verb has one)
 * and settles in the next (`act_settled`, with the rule). `contribute` settles no rule.
 */
export const plates = [
  { ella: [41, 38], mia: [43, 38], ryan: [45, 38] },
  { ella: [37, 37, "gather", "gather_deposit", "vine_tangle_h1"], mia: [41, 38, "light", "feed_fire", "e:00000000000000c1"],
    ryan: [47, 40, "build", "mark_shelter_site", null] },
  { ella: [37, 37, "cut", "cut_wood_with_axe", "deadwood_h1"], mia: [43, 39, "light", "feed_fire", "e:00000000000000c2"],
    ryan: [44, 40, "contribute", null, "e:00000000000000d3"] },
  { ella: [39, 38, "strike", "knap_flake", null], mia: [42, 38, "light", "light_fire", "e:00000000000000a4"],
    ryan: [46, 41, "contribute", null, "e:00000000000000d4"] },
  { ella: [39, 38, "combine", "twist_cord", null], mia: [30, 38, "gather", "gather_deposit", "grass_patch_h1"],
    ryan: [45, 41, "contribute", null, "e:00000000000000d4"] },
  { ella: [39, 38, "combine", "make_stone_axe", null], mia: [43, 38, "combine", "shape_pot", null],
    ryan: [48, 41, "sleep", "sleep_in_shelter", null] },
  { ella: [32, 38, "gather", "gather_deposit", "stone_outcrop_h1"], mia: [34, 37, "gather", "gather_deposit", "flint_scatter_h1"],
    ryan: [49, 41, "sleep", "sleep_in_shelter", null] },
  { ella: [41, 39, "strike", null, null], mia: [44, 38], ryan: [42, 41] },
  // All three sleep in the shelter: Ella from the tile west of it, Mia from the one north.
  { ella: [47, 41, "sleep", "sleep_in_shelter", null], mia: [48, 40, "sleep", "sleep_in_shelter", null],
    ryan: [48, 41, "sleep", "sleep_in_shelter", null] },
];

const events = [], frames = [];
for (let tick = 0; tick <= LAST; tick++) {
  const first = events.length, plate = plates[tick % PLATES], before = plates[(tick + PLATES - 1) % PLATES];
  const emit = (type, actor, intent, target, payload) => events.push({
    event_id: `${RUN}:${String(tick).padStart(10, "0")}:${String(events.length - first).padStart(6, "0")}`,
    tick, seq_in_tick: events.length - first, actor_id: actor, target_id: target, intent_id: intent, llm_call_id: null,
    caused_by_event_ids: [], type, payload,
  });
  const intent = (id, at) => `${id}:t${String(at).padStart(6, "0")}:a`;
  const residents = [];
  for (const id of ["ella", "mia", "ryan"]) {
    const [x, south, verb, , target] = plate[id], y = south - NORTH;
    // The act of the tick before settles now, under its rule.
    const [, , earlier, rule] = tick > 0 ? before[id] : [];
    if (earlier && rule) emit("act_settled", id, intent(id, tick - 1), null,
      { rule_id: rule, kind: "applied", at: "completion", failed_check: null, verb: earlier, phenomena: [] });
    if (verb) emit("action_started", id, intent(id, tick), target ?? null, verb === "contribute"
      ? { action: "contribute", verb: null, turn_id: `${id}:t${String(tick).padStart(6, "0")}`, duration_ticks: 1 }
      : { action: "act", verb, turn_id: `${id}:t${String(tick).padStart(6, "0")}`, duration_ticks: 1 });
    residents.push(resident(id, x, y, verb
      ? { intent_id: intent(id, tick), action_type: verb, tick_started: tick, remaining_ticks: 1 } : null));
  }
  const at = id => ({ position: residents.find(r => r.id === id).position });
  const rows = [...fixed,
    { ...held("9001", "ella", "stone_axe", "flint", 1, [["sharp", "sharp"], ["wear_state", "sound"]]), ...at("ella") },
    { ...held("9002", "mia", "clay_pot", "fired_clay", 1, [["water_amount", "two servings"]]), ...at("mia") },
    { ...held("9003", "ryan", "branch", "wood", 3, [["long", "long"], ["dry", "dry"]]), ...at("ryan") },
    // From the fourth plate Mia also holds a cord: the newer row is the one her hand shows.
    ...(tick % PLATES >= 4 ? [{ ...held("9004", "mia", "cord", "grass", 1, [["long", "long"]]), ...at("mia") }] : []),
  ].sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
  frames.push({ tick, residents, fruit_trees: structuredClone(base.frames[0].fruit_trees), ground_fruit: [],
    ground_canteen: null, corpses: [], entities: rows, event_range: { first_index: first, count: events.length - first } });
}

const replay = {
  ...base, replay_schema_version: "display/0.3", run_id: RUN, clock,
  residents: base.residents.map(r => ({ ...r, control: "script" })), frames, events, self_reports: [],
};
/** The bytes of `hand.json`. */
export const text = JSON.stringify(replay) + "\n";
if (resolve(process.argv[1]) === here("build.mjs")) writeFileSync(here("hand.json"), text);
