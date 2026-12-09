// Shared test setup: the generated schema, a validator and fixture readers.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createReplayValidator } from "../../src/replay/validate.ts";

const here = (rel) => fileURLToPath(new URL(rel, import.meta.url));

export const SCHEMA_PATH = here("../../src/api/generated/display-v2.schema.json");
export const SCHEMA_V3_PATH = here("../../src/api/generated/display-v3.schema.json");
export const HANDMADE_DIR = here("../fixtures/handmade/");
export const SHARED_DIR = here("../../../backend/tests/fixtures/replay/");

export const schema = JSON.parse(readFileSync(SCHEMA_PATH, "utf-8"));
export const schemaV3 = JSON.parse(readFileSync(SCHEMA_V3_PATH, "utf-8"));
export const validator = createReplayValidator({ "display/0.2": schema, "display/0.3": schemaV3 });

export const readText = (path) => readFileSync(path, "utf-8");

export const exampleText = readText(here("../fixtures/display-v2/replay.json"));

export function example() {
  return checked(JSON.parse(exampleText));
}

function checked(value) {
  const result = validator.validateValue(value);
  if (!result.ok) throw new Error(result.error.message);
  return result.bundle;
}

export function staticScene(ticks) {
  const b = JSON.parse(exampleText);
  b.self_reports = [];
  b.events = [];
  b.frames = Array.from({length: ticks + 1}, (_, tick) => ({...structuredClone(b.frames[0]), tick}));
  return b;
}

export function addEvent(b, tick, type, payload, actor_id, extra = {}) {
  const seq = b.frames[tick].event_range.count + 1;
  const event_id = b.run_id + ":" + String(tick).padStart(10, "0") + ":" + String(seq).padStart(6, "0");
  const event = {event_id, tick, seq_in_tick: seq, type, actor_id, target_id: null, intent_id: null,
    llm_call_id: null, caused_by_event_ids: [], payload, ...extra};
  b.events.push(event);
  b.frames[tick].event_range.count++;
  for (const f of b.frames.slice(tick + 1)) f.event_range.first_index++;
  return event;
}

export function failedScene() {
  const b = staticScene(4);
  addEvent(b, 2, "action_failed", {action: "act", verb: "gather", failure_code: "ITEM_TAKEN"}, "ryan");
  return checked(b);
}

/** Long v2 input for playback, range and scaling checks. */
export function generateLongBundle(ticks) {
  const b = staticScene(ticks);
  for (let t = 1; t <= ticks; t++) {
    const from = b.frames[t - 1].residents[0].position;
    const to = {x: 2 + t % 2, y: 2};
    b.frames[t].residents[0].position = to;
    addEvent(b, t, "resident_moved", {from, to, step_cost_units: 1}, "ella");
  }
  return b;
}

export function deathScene() {
  const b = staticScene(7);
  const position = {x: 8, y: 3};
  addEvent(b, 3, "resident_died", {resident_id: "mia", position, cause: "health_zero"}, "mia");
  for (const f of b.frames.slice(3)) {
    Object.assign(f.residents[1], {alive: false, position});
    f.corpses = [{id: "remains-mia", resident_id: "mia", position}];
    if (f.tick < 7) {
      f.ground_canteen = {position, servings: 0};
      f.ground_fruit = [{position, quantity: 2}];
      f.residents[2].canteen_servings = null;
    } else Object.assign(f.residents[2], {fruit_count: 2, canteen_servings: 0});
  }
  return checked(b);
}

export function allDeadScene() {
  const b = staticScene(0);
  const f = b.frames[0];
  for (const r of f.residents) {
    r.alive = false;
    f.corpses.push({id: "remains-" + r.id, resident_id: r.id, position: r.position});
  }
  return checked(b);
}
