// Browser validation: schema + every cross-field rule, same verdicts as the backend.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { test } from "node:test";
import { sha256Hex } from "../src/replay/canon.ts";
import {
  generateLongBundle,
  schema,
  validator,
  example,
  exampleText,
  staticScene,
  readText,
  HANDMADE_DIR,
  SHARED_DIR,
} from "./lib/env.mjs";

test("sha256Hex matches node:crypto, including multi-block and non-ASCII input", () => {
  for (const text of [
    "",
    "abc",
    "a".repeat(55),
    "a".repeat(56),
    "a".repeat(64),
    "map\n".repeat(200),
    "艾拉米娅\n",
  ]) {
    assert.equal(sha256Hex(text), createHash("sha256").update(text, "utf8").digest("hex"), text.slice(0, 8));
  }
});

test("file, version and schema errors are distinct", () => {
  assert.equal(schema.title, "DisplayReplay");
  assert.equal(validator.validateText("{").error.kind, "broken_json");
  for (const v of [undefined, null, 42]) {
    assert.equal(
      validator.validateValue({ replay_schema_version: v }).error.message,
      "Missing or invalid replay version.",
    );
  }
  for (const raw of [
    readText(HANDMADE_DIR + "move-and-gather.json"),
    readText(SHARED_DIR + "mechanics.replay.json"),
    readText(new URL("./fixtures/display-v2/retired-v2.json", import.meta.url)),
  ]) {
    const old = JSON.parse(raw);
    assert.match(validator.validateValue(old).error.message, /retired 0\.1 display format/);
    old.replay_schema_version = "display/0.2";
    assert.equal(validator.validateValue(old).error.kind, "schema");
  }
  assert.equal(
    validator.validateValue({ replay_schema_version: "9.1" }).error.message,
    "Unsupported replay version ‘9.1’. This viewer supports display/0.2 and display/0.3.",
  );
  assert.ok(validator.validateText(exampleText).ok);
  assert.ok(validator.validateValue(staticScene(0)).ok);
  assert.ok(validator.validateValue(generateLongBundle(1008)).ok);
});

test("Watch reads the recorded need thresholds, including both condition bounds", () => {
  const b = example();
  b.condition_bounds.max_value = 12000;
  const thresholds = {
    urgent_satiety_below: b.condition_bounds.min_value,
    urgent_hydration_below: b.condition_bounds.max_value,
    urgent_stamina_below: 137,
  };
  b.need_thresholds = thresholds;
  assert.deepEqual(validator.validateValue(b).bundle.need_thresholds, thresholds);
  for (const name of Object.keys(thresholds)) {
    for (const value of [-1, b.condition_bounds.max_value + 1]) {
      const invalid = { ...b, need_thresholds: { ...thresholds, [name]: value } };
      const result = validator.validateValue(invalid);
      assert.match(result.error.message, /need_thresholds/);
      assert.ok(result.error.message.includes(name));
    }
  }
  delete b.need_thresholds;
  assert.match(validator.validateValue(b).error.message, /required property 'need_thresholds'/);
});

const invalid = {
  frame_ticks: (b) => {
    b.frames[2].tick = 3;
  },
  event_range: (b) => {
    b.frames[1].event_range.count++;
  },
  event_order: (b) => {
    b.events[2] = structuredClone(b.events[1]);
  },
  event_id: (b) => {
    b.events[1].event_id += "x";
  },
  coords: (b) => {
    b.events[1].payload.to.x = b.map.width;
  },
  conditions: (b) => {
    b.frames[1].residents[0].health = b.condition_bounds.max_value + 1;
  },
  trees: (b) => {
    b.frames[1].fruit_trees = [];
  },
  clock: (b) => {
    b.clock.tick_minutes = 7;
  },
  map: (b) => {
    b.map.width++;
  },
  map_hash: (b) => {
    b.map_hash = "a".repeat(64);
  },
  legend: (b) => {
    b.map.terrain_legend.reverse();
  },
  residents: (b) => {
    b.residents.reverse();
  },
  frame_sort: (b) => {
    b.frames[0].residents.reverse();
  },
  frame_residents: (b) => {
    b.frames[1].residents.pop();
  },
  entity_refs: (b) => {
    b.events[0].actor_id = "foreign";
  },
  self_reports: (b) => {
    b.self_reports.push(b.self_reports[0]);
  },
  causal_refs: (b) => {
    b.events[0].caused_by_event_ids = [b.events[0].event_id];
  },
};
for (const [rule, change] of Object.entries(invalid)) {
  test("display rejects " + rule, () => {
    const b = example();
    change(b);
    const copy = structuredClone(b);
    assert.equal(validator.validateValue(b).error.rule, rule);
    assert.deepEqual(copy, b);
  });
}
test("event payload is closed and discriminated, sparse sequences retain WAP identities", () => {
  const b = example();
  b.events[0].caused_by_event_ids = [b.run_id + ":0000000000:000000"];
  assert.ok(validator.validateValue(b).ok);
  for (const cause of ["foreign:0000000000:000000", b.run_id + ":0000000099:000001"]) {
    b.events[0].caused_by_event_ids = [cause];
    assert.equal(validator.validateValue(b).error.rule, "causal_refs");
  }
  b.events[0].type = "resident_moved";
  assert.equal(validator.validateValue(b).error.kind, "schema");
  const extra = example();
  extra.events[0].payload.private = "secret";
  assert.equal(validator.validateValue(extra).error.kind, "schema");
});
