// Synthetic Watch scenes for FE-04, authored from public display/0.2 rows only. They are
// test input, not simulation output: each one passes the import boundary before use.
// Run `node tests/lib/watch-scenes.mjs <dir>` to write them as replay files for a browser.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { mapHash } from "./builder.mjs";
import { addEvent, staticScene, validator } from "./env.mjs";

function checked(replay) {
  const result = validator.validateValue(replay);
  if (!result.ok) throw new Error(result.error.rule + ": " + result.error.message);
  return replay;
}

const resident = (id, x, y, extra = {}) => ({
  id, position: { x, y }, alive: true, satiety: 9000, hydration: 8000, stamina: 7000, health: 10000,
  fruit_count: 0, canteen_servings: null, active_action: null, ...extra,
});
const doing = (id, type, tick) => ({ intent_id: `${id}:t${String(tick).padStart(6, "0")}:a`, action_type: type,
  tick_started: tick, remaining_ticks: null });

/** A blank run on its own map: every frame repeats `first` until a test edits it. */
function blank(runId, ticks, rows, roster, first, trees) {
  const b = staticScene(ticks);
  b.run_id = runId;
  b.map = { ...b.map, width: rows[0].length, height: rows.length, rows };
  b.map_hash = mapHash(rows);
  b.residents = roster;
  b.frames = Array.from({ length: ticks + 1 }, (_, tick) => ({
    tick, residents: structuredClone(first).sort((a, c) => (a.id < c.id ? -1 : 1)), fruit_trees: structuredClone(trees), ground_fruit: [],
    ground_canteen: null, corpses: [], event_range: { first_index: 0, count: 0 },
  }));
  return b;
}
/** Set fields of one resident from `tick` to the last frame. */
function hold(b, tick, id, fields) {
  for (const f of b.frames.slice(tick)) Object.assign(f.residents.find(r => r.id === id), structuredClone(fields));
}
function say(b, tick, speaker, addressee, act, text, { terms = null, replyTo = null, origin, hearers = [] } = {}) {
  const control = b.residents.find(r => r.id === speaker).control;
  const line = addEvent(b, tick, "utterance_spoken",
    { addressee_id: addressee, speech_act: act, text, terms, in_reply_to: replyTo, utterance_id: "" }, speaker,
    { target_id: addressee, speech_origin: origin ?? (control === "rule" ? "rule" : "model"),
      caused_by_event_ids: replyTo === null ? [] : [replyTo] });
  line.payload.utterance_id = line.event_id;
  for (const listener of hearers) addEvent(b, tick, "utterance_heard",
    { utterance_id: line.event_id, listener_id: listener }, listener,
    { target_id: speaker, caused_by_event_ids: [line.event_id] });
  return line.event_id;
}
function agree(b, tick, proposal, acceptance, acceptor, proposer, terms) {
  const e = addEvent(b, tick, "agreement_accepted",
    { agreement_id: "", proposal_id: proposal, acceptance_id: acceptance, terms }, acceptor,
    { target_id: proposer, caused_by_event_ids: [proposal, acceptance] });
  e.payload.agreement_id = e.event_id;
}
const give = (b, tick, from, to, item, archetype, quantity) => addEvent(b, tick, "item_transferred",
  { item_id: item, archetype_id: archetype, quantity, from: { kind: "held", id: from }, to: { kind: "held", id: to },
    via: "give", owner_before: from, owner_after: to }, from, { target_id: item });
function walk(b, tick, id, ...tiles) {
  let from = b.frames[tick - 1].residents.find(r => r.id === id).position;
  for (const [x, y] of tiles) {
    const to = { x, y };
    addEvent(b, tick, "resident_moved", { from, to, step_cost_units: 1 }, id);
    from = to;
  }
  hold(b, tick, id, { position: from });
}
const canteenTerms = (promisor, promisee) => ({ promisor_id: promisor, promisee_id: promisee,
  what: { kind: "give_item", item: { archetype_id: "canteen", quantity: 1 } }, due_tick: null });

const NAMED = [
  { id: "ella", display_name: "Ella", control: "rule" },
  { id: "mia", display_name: "Mia", control: "rule" },
  { id: "ryan", display_name: "Ryan", control: "model" },
];

/**
 * CV-T04, CV-T04a, CV-T04b and D7 in one short run. By tick:
 * 0 everyone at rest on grass. 1 Ella on the tree tile, Ryan on the cave tile, Noor on the
 * spring tile, Mia steps to the edge of the woods. 2 Ryan sleeps on the cave tile and Ella
 * shares it; Mia walks one tile into the woods. 3 Mia one tile on; Ella carries 2 fruit;
 * Ryan's canteen is empty. 4 Mia two tiles in one tick; Ella carries 3. 5 Mia leaves the
 * woods; Ryan gives the canteen to Noor. 6 Noor dies: remains, a dropped canteen and a
 * pile of 3 fruit on the tile. 7 Ella and Mia share the spring tile.
 * Noor is not a named design: the neutral figure with a generated accent and the letter N.
 */
export function placementScene() {
  const rows = [
    "~~~~~~~~~~~~~~~~",
    "~..,,,,WWW,,,..~",
    "~.,F,,,WWW,,S,.~",
    "~.,,,,,WWW,,,,.~",
    "~.,C,,,,,,,,M,.~",
    "~.,,,,,^,,,,,,.~",
    "~..,,,,,,,,,,..~",
    "~~~~~~~~~~~~~~~~",
  ];
  const roster = [NAMED[0], NAMED[1], { id: "noor", display_name: "Noor", control: "rule" }, NAMED[2]];
  const first = [resident("ella", 2, 3), resident("mia", 5, 2), resident("ryan", 10, 5, { canteen_servings: 2 }),
    resident("noor", 13, 5)];
  const b = blank("fe04-placement", 7, rows, roster, first, [{ id: "fruit_01", position: { x: 3, y: 2 }, stock: 3 }]);
  hold(b, 1, "ella", { position: { x: 3, y: 2 }, active_action: doing("ella", "gather", 1) });
  hold(b, 1, "ryan", { position: { x: 3, y: 4 } });
  hold(b, 1, "noor", { position: { x: 12, y: 2 }, active_action: doing("noor", "drink", 1) });
  walk(b, 1, "mia", [6, 2]);
  hold(b, 2, "ryan", { active_action: doing("ryan", "sleep", 2) });
  hold(b, 2, "ella", { position: { x: 3, y: 4 }, active_action: null });
  walk(b, 2, "mia", [7, 2]);
  walk(b, 3, "mia", [8, 2]);
  hold(b, 3, "ella", { fruit_count: 2 });
  hold(b, 3, "ryan", { canteen_servings: 0 });
  walk(b, 4, "mia", [9, 2], [10, 2]);
  hold(b, 4, "ella", { fruit_count: 3 });
  walk(b, 5, "mia", [11, 3]);
  hold(b, 5, "ryan", { active_action: null, position: { x: 11, y: 2 }, canteen_servings: null });
  hold(b, 5, "noor", { canteen_servings: 0, fruit_count: 3, active_action: null });
  give(b, 5, "ryan", "noor", "canteen_01", "canteen", 1);
  const grave = { x: 12, y: 2 };
  addEvent(b, 6, "resident_died", { resident_id: "noor", position: grave, cause: "health_zero" }, "noor");
  hold(b, 6, "noor", { alive: false, health: 0, fruit_count: 0, canteen_servings: null });
  hold(b, 6, "ryan", { position: { x: 10, y: 4 } });
  for (const f of b.frames.slice(6)) {
    f.corpses = [{ id: "remains-noor", resident_id: "noor", position: grave }];
    f.ground_canteen = { position: grave, servings: 0 };
    f.ground_fruit = [{ position: grave, quantity: 3 }];
  }
  hold(b, 7, "ella", { position: { x: 12, y: 2 } });
  hold(b, 7, "mia", { position: { x: 12, y: 2 } });
  return checked(b);
}

const LINES = [
  "泉水边的苹果熟了，我们一起去摘吧，摘完再分给大家。",
  "I can carry the canteen if you take the fruit back to the cave before dark.",
  "好，那我先去泉水那边等你。",
  "Wait for me by the moss. I will bring two apples.",
  "今晚谁守夜？我可以先睡一会儿再换班。",
];

/**
 * CV-T07: a busy window built from public events only. Five residents (three named, two
 * neutral) stand within a 3 x 2 block of tiles beside the spring for ticks 1 to 12. Every
 * tick one or two of them speak (long verbatim lines in zh and en, template lines, an
 * act-only line), all the others hear it, two step to a neighbouring tile, and their
 * needs and loads change, so up to five bubbles and tags are up at once. One proposal is
 * accepted (an agreement) and followed by a delivery.
 */
export function busyScene() {
  const rows = [
    "~~~~~~~~~~~~~~~~~~~~",
    "~..,,,,,,,,,,,,,,..~",
    "~.,,,,,,,,,,,,,,,,.~",
    "~.,,WW,,,,,,,,^,,,.~",
    "~.,,WW,,,,S,,,,,,,.~",
    "~.,,,,,,,,,,,,,,,,.~",
    "~.,,,,,,,,,,,,F,,,.~",
    "~.,,C,,,,,,,,,,,,,.~",
    "~.,,,,,,,,,,,,,,,,.~",
    "~..,,,,,,,,,,,,,,..~",
    "~~~~~~~~~~~~~~~~~~~~",
  ];
  const roster = [NAMED[0], NAMED[1], { id: "noor", display_name: "Noor", control: "rule" }, NAMED[2],
    { id: "tao", display_name: "Tao", control: "model" }];
  const first = [resident("ella", 9, 5), resident("mia", 10, 5), resident("ryan", 11, 5, { canteen_servings: 1 }),
    resident("noor", 9, 6), resident("tao", 11, 6)];
  const ticks = 13;
  const b = blank("fe04-busy", ticks, rows, roster, first, [{ id: "fruit_01", position: { x: 14, y: 6 }, stock: 2 }]);
  const ids = roster.map(r => r.id);
  const others = id => ids.filter(other => other !== id);
  const spots = [[9, 5], [10, 5], [11, 5], [9, 6], [10, 6], [11, 6]];
  let proposal, acceptance;
  for (let t = 1; t <= 12; t++) {
    // Two residents change places with a free neighbouring spot, by recorded moves.
    const taken = new Set(b.frames[t - 1].residents.map(r => r.position.x + "," + r.position.y));
    for (const id of [ids[t % 5], ids[(t + 2) % 5]]) {
      const at = b.frames[t - 1].residents.find(r => r.id === id).position;
      const free = spots.find(([x, y]) => !taken.has(x + "," + y) && Math.max(Math.abs(x - at.x), Math.abs(y - at.y)) === 1);
      if (!free) continue;
      taken.delete(at.x + "," + at.y);
      taken.add(free.join());
      walk(b, t, id, free);
    }
    const speaker = ids[(t - 1) % 5], next = ids[t % 5];
    const model = roster.find(r => r.id === speaker).control === "model";
    if (t === 3) {
      proposal = say(b, t, "ella", "ryan", "propose", "", { terms: canteenTerms("ryan", "ella"), hearers: others("ella") });
    } else if (t === 4) {
      acceptance = say(b, t, "ryan", "ella", "accept", "好。", { replyTo: proposal, hearers: others("ryan") });
      agree(b, t, proposal, acceptance, "ryan", "ella", canteenTerms("ryan", "ella"));
    } else if (t === 5) {
      give(b, t, "ryan", "ella", "canteen_01", "canteen", 1);
      hold(b, t, "ryan", { canteen_servings: null });
      hold(b, t, "ella", { canteen_servings: 1 });
      say(b, t, "tao", null, "statement", LINES[4], { hearers: others("tao") });
    } else if (t === 8) {
      // A model resident's line without words: the record shows its act alone.
      say(b, t, "tao", null, "statement", "", { hearers: others("tao") });
    } else {
      say(b, t, speaker, next, "statement", model ? LINES[t % LINES.length] : "", { hearers: others(speaker) });
    }
    if (t % 2 === 0) say(b, t, next, speaker, "statement",
      roster.find(r => r.id === next).control === "model" ? LINES[(t + 2) % LINES.length] : "", { hearers: others(next) });
  }
  hold(b, 2, "mia", { hydration: 2500, fruit_count: 2, active_action: doing("mia", "eat", 2) });
  hold(b, 4, "noor", { satiety: 2000, stamina: 1500, active_action: doing("noor", "rest", 4) });
  hold(b, 6, "tao", { hydration: 900, fruit_count: 4, active_action: doing("tao", "drink", 6) });
  hold(b, 7, "ella", { stamina: 2500, active_action: doing("ella", "wait", 7) });
  b.self_reports = [];
  return checked(b);
}

/**
 * CV-T08 in the card: a 12-tick run in which Ryan's needs take the values just above, at
 * and just below each recorded threshold in turn (ticks 1 to 9), then two low needs at
 * once (10), then health at zero with every need healthy (11): health is never low.
 */
export function needsScene() {
  const b = staticScene(11);
  b.run_id = "fe04-needs";
  const { urgent_satiety_below: s, urgent_hydration_below: h, urgent_stamina_below: st } = b.need_thresholds;
  const healthy = { satiety: 9000, hydration: 9000, stamina: 9000, health: 10000 };
  for (const f of b.frames) for (const r of f.residents) Object.assign(r, healthy, { active_action: null });
  const cases = [];
  for (const [key, bound] of [["satiety", s], ["hydration", h], ["stamina", st]])
    for (const delta of [1, 0, -1]) cases.push({ ...healthy, [key]: bound + delta });
  cases.push({ ...healthy, satiety: s - 1, stamina: st });
  cases.push({ ...healthy, health: 0 });
  cases.forEach((values, i) => Object.assign(b.frames[i + 1].residents[2], values));
  return checked(b);
}

/** DE-02's dialogue fixture with its clock moved so that the same ticks fall at night. */
export function nightScene() {
  const b = JSON.parse(readFileSync(new URL("../fixtures/display-v2/dialogue.json", import.meta.url), "utf8"));
  b.clock = { ...b.clock, start_hour: 22 };
  return checked(b);
}

export const scenes = { placement: placementScene, busy: busyScene, needs: needsScene, night: nightScene };

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const out = process.argv[2];
  mkdirSync(out, { recursive: true });
  for (const [name, build] of Object.entries(scenes)) writeFileSync(join(out, name + ".json"), JSON.stringify(build()));
  console.log(Object.keys(scenes).join(" "));
}
