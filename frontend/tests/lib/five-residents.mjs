// Synthetic Watch scene for CH-03: the five named residents on one small map, authored from
// public display/0.2 rows only. It is test input, not simulation output, and passes the
// import boundary before use.
// Run `node tests/lib/five-residents.mjs <dir>` to write the day and night replay files.
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { mapHash } from "./builder.mjs";
import { addEvent, staticScene, validator } from "./env.mjs";

export const FIVE = ["ella", "mia", "ryan", "leo", "hana"];

const ROWS = [
  "~~~~~~~~~~~~~~",
  "~..,,,,,,,,..~",
  "~.,,,,,,,,,S.~",
  "~.,F,,,,,,,,.~",
  "~.,,,,,,,,C,.~",
  "~..,,,,,,,,..~",
  "~~~~~~~~~~~~~~",
];
const healthy = { alive: true, satiety: 9000, hydration: 8000, stamina: 7000, health: 10000,
  fruit_count: 0, canteen_servings: null, active_action: null };

/**
 * By tick: 0 the five stand in a row on the grass, facing the camera. 1 Leo is hungry and
 * carries two apples; Hana is tired and carries two apples and the canteen. 2 Leo is
 * thirsty, Hana hungry. 3 Leo and Hana sleep. 4 both are up again; Leo is tired, Hana
 * thirsty. 5 both die where they stand: remains, the dropped canteen and a pile of fruit.
 * With `night`, the same ticks fall after dark.
 */
export function fiveScene({ night = false } = {}) {
  const b = staticScene(5);
  b.run_id = night ? "ch03-five-night" : "ch03-five";
  b.clock = { ...b.clock, start_hour: night ? 22 : 10 };
  b.map = { ...b.map, width: ROWS[0].length, height: ROWS.length, rows: ROWS };
  b.map_hash = mapHash(ROWS);
  // The roster is declared in id order; the row on the map keeps the cast order.
  b.residents = [...FIVE].sort().map(id => ({ id, display_name: id[0].toUpperCase() + id.slice(1),
    control: id === "ryan" ? "model" : "rule" }));
  const first = FIVE.map((id, i) => ({ id, position: { x: 4 + i, y: 3 }, ...healthy }))
    .sort((a, c) => (a.id < c.id ? -1 : 1));
  b.frames = Array.from({ length: 6 }, (_, tick) => ({
    tick, residents: structuredClone(first), fruit_trees: [{ id: "fruit_01", position: { x: 3, y: 3 }, stock: 2 }],
    ground_fruit: [], ground_canteen: null, corpses: [], event_range: { first_index: 0, count: 0 },
  }));
  const hold = (tick, id, fields) => {
    for (const f of b.frames.slice(tick)) Object.assign(f.residents.find(r => r.id === id), structuredClone(fields));
  };
  const sleep = id => ({ intent_id: `${id}:t000003:a`, action_type: "sleep", tick_started: 3, remaining_ticks: null });
  hold(1, "leo", { satiety: 2000, fruit_count: 2 });
  hold(1, "hana", { stamina: 2000, fruit_count: 2, canteen_servings: 2 });
  hold(2, "leo", { satiety: 9000, hydration: 1000 });
  hold(2, "hana", { stamina: 7000, satiety: 2000 });
  hold(3, "leo", { hydration: 8000, active_action: sleep("leo") });
  hold(3, "hana", { satiety: 9000, active_action: sleep("hana") });
  hold(4, "leo", { active_action: null, stamina: 2000 });
  hold(4, "hana", { active_action: null, hydration: 1000 });
  for (const id of ["hana", "leo"]) {
    const position = b.frames[4].residents.find(r => r.id === id).position;
    addEvent(b, 5, "resident_died", { resident_id: id, position, cause: "health_zero" }, id);
    hold(5, id, { alive: false, health: 0, fruit_count: 0, canteen_servings: null });
    const last = b.frames[5];
    last.corpses.push({ id: "remains-" + id, resident_id: id, position });
    last.ground_fruit.push({ position, quantity: 2 });
    if (id === "hana") last.ground_canteen = { position, servings: 2 };
  }
  b.frames[5].ground_fruit.sort((a, c) => a.position.y - c.position.y || a.position.x - c.position.x);
  const result = validator.validateValue(b);
  if (!result.ok) throw new Error(result.error.rule + ": " + result.error.message);
  return b;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const out = process.argv[2];
  mkdirSync(out, { recursive: true });
  writeFileSync(join(out, "five.json"), JSON.stringify(fiveScene()));
  writeFileSync(join(out, "five-night.json"), JSON.stringify(fiveScene({ night: true })));
  console.log("five five-night");
}
