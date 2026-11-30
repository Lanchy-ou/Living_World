import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { mapHash } from "./lib/builder.mjs";
import { addEvent, deathScene, example, staticScene, validator } from "./lib/env.mjs";

const plain = {
  tileCenter: ({ x, y }) => ({ x: x + .5, z: y + .5 }),
  landmark: () => null,
  cameraYaw: 28 * Math.PI / 180,
};
const at = (sample, id) => sample.find(r => r.id === id);
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} vs ${b}`);
const digest = value => createHash("sha256").update(JSON.stringify(value)).digest("hex");

function admitted(input) {
  const result = validator.validateValue(input);
  assert.ok(result.ok, result.error?.message);
  return result.bundle;
}
function move(bundle, tick, from, to) {
  addEvent(bundle, tick, "resident_moved", { from, to, step_cost_units: 1 }, "ella");
}
function speak(bundle, tick, addressee) {
  const e = addEvent(bundle, tick, "utterance_spoken", { speech_act: "statement", addressee_id: addressee,
    terms: null, in_reply_to: null, text: "Hello" }, "ella", { speech_origin: "rule", target_id: addressee });
  e.payload.utterance_id = e.event_id;
  return e.event_id;
}

test("CV-T04: recorded round trip through woods, changing facing and moving footprint", () => {
  const b = staticScene(2);
  b.map.rows[3] = "~.CW.......~";
  b.map_hash = mapHash(b.map.rows);
  const start = { x: 2, y: 2 }, corner = { x: 3, y: 2 }, woods = { x: 3, y: 3 };
  for (const [from, to] of [[start, corner], [corner, corner], [corner, woods], [woods, corner], [corner, start]]) {
    move(b, 1, from, to);
  }
  const model = createResidentModel(admitted(b), plain);
  const pose = (t, f, reduced = false) => at(model(t, f, reduced), "ella");
  assert.deepEqual(pose(0).position, plain.tileCenter(start));
  const walking = pose(1, .3125);
  assert.equal(walking.pose, "walking");
  assert.deepEqual(walking.tile, start);
  assert.deepEqual(walking.position, { x: 3.5, z: 2.75 });
  assert.deepEqual(walking.footprint, { ...walking.position, radius: .28 });
  assert.equal(walking.yaw, 0);
  close(walking.bob, .035);
  assert.deepEqual(pose(1, .3125, true), { ...walking, bob: 0 });
  assert.deepEqual(pose(1, .5).position, plain.tileCenter(woods));
  assert.equal(pose(1).pose, "upright");
  close(pose(2, .4).yaw, -Math.PI / 2);
  assert.equal(pose(2, .4).bob, 0);
});

test("CV-T04: broken adjacent route slides directly, incomplete distant route jumps and keeps facing", () => {
  const b = staticScene(3);
  b.frames[1].residents[0].position = { x: 3, y: 3 };
  for (const f of b.frames.slice(2)) f.residents[0].position = { x: 8, y: 3 };
  move(b, 1, { x: 8, y: 3 }, { x: 3, y: 3 });
  move(b, 2, { x: 3, y: 3 }, { x: 4, y: 3 });
  const model = createResidentModel(admitted(b), plain);
  const slide = at(model(1, .5), "ella");
  assert.deepEqual(slide.position, { x: 3, z: 3 });
  assert.equal(slide.pose, "walking");
  close(slide.yaw, Math.PI / 4);
  const jumped = at(model(2, 0), "ella");
  assert.deepEqual(jumped.position, { x: 8.5, z: 3.5 });
  assert.equal(jumped.pose, "upright");
  close(at(model(3), "ella").yaw, Math.PI / 2);
});

test("CV-T04/b: landmark sleeper lies along the edge, sharing offsets persist into movement", () => {
  const b = staticScene(1);
  const tile = { x: 3, y: 2 };
  b.frames[0].residents[0].position = tile;
  for (const f of b.frames) Object.assign(f.residents[1], { position: tile, active_action: {
    action_type: "sleep", intent_id: "rest", tick_started: 0, remaining_ticks: 2,
  } });
  const stand = { x: 3.5, z: 2.85 };
  const placement = { ...plain, landmark: p => p.x === 3 && p.y === 2
    ? { stand, sleeperYaw: Math.PI / 2, halfSpan: .25 } : null };
  const before = digest(b);
  const model = createResidentModel(admitted(b), placement);
  const pair = model(0);
  assert.deepEqual(at(pair, "ella").position, { x: 3.25, z: 2.85 });
  const sleeper = at(pair, "mia");
  assert.equal(sleeper.pose, "sleeping");
  assert.deepEqual(sleeper.position, { x: 3.75, z: 2.85 });
  close(sleeper.yaw, Math.PI / 2);
  assert.deepEqual(sleeper.footprint, { ...sleeper.position, radius: .75 });
  assert.deepEqual(at(model(1, 0), "ella").position, at(pair, "ella").position);
  assert.deepEqual(at(model(1, .5), "mia").position, stand);
  assert.deepEqual(at(model(1, .5), "mia").tile, tile);
  assert.equal(digest(b), before);
});

test("CV-T04b: corpse on its frame tile shares space with a living resident and recorded drops", () => {
  const b = structuredClone(deathScene());
  const f = b.frames[3];
  const tile = f.corpses[0].position;
  f.residents[0].position = tile;
  f.residents[1].position = { x: 1, y: 1 }; // Draw the remains at their own coordinates.
  const model = createResidentModel(admitted(b), plain);
  const rows = model(3, .2);
  const corpse = at(rows, "mia"), living = at(rows, "ella");
  assert.deepEqual(corpse.tile, tile);
  assert.deepEqual(corpse.position, { x: 8.78, z: 3.5 });
  assert.deepEqual(living.position, { x: 8.22, z: 3.5 });
  assert.equal(corpse.tag, "M ×");
  assert.equal(corpse.corpseId, f.corpses[0].id);
  assert.equal(corpse.greyed, true);
  assert.equal(corpse.pose, "dead");
  assert.equal(corpse.bob, 0);
  assert.equal(living.tag, "E");
  assert.deepEqual(f.ground_canteen, { position: tile, servings: 0 });
  assert.deepEqual(f.ground_fruit, [{ position: tile, quantity: 2 }]);
});

test("CV-T04a: hand apples and the empty canteen switch on the recorded frame", () => {
  const b = staticScene(2);
  const counts = [0, 2, 3];
  for (const f of b.frames) {
    Object.assign(f.residents[0], { fruit_count: counts[f.tick], canteen_servings: f.tick === 2 ? 0 : null });
    f.residents[2].canteen_servings = f.tick === 2 ? null : f.tick === 1 ? 0 : 1;
  }
  const model = createResidentModel(admitted(b), plain);
  for (const f of b.frames) {
    for (const fraction of [0, .9]) {
      const rows = model(f.tick, fraction);
      assert.equal(at(rows, "ella").handApples, [0, 2, 2][f.tick]);
      assert.deepEqual(rows.map(r => r.canteenServings), f.residents.map(r => r.canteen_servings));
    }
  }
});

test("social turns use this tick's last directed cue, include only recorded listeners and expire", () => {
  const b = staticScene(3);
  const first = speak(b, 1, "mia");
  const second = speak(b, 1, "ryan"); // Addressed but unheard.
  assert.notEqual(first, second);
  const broadcast = speak(b, 2, null);
  addEvent(b, 2, "utterance_heard", { utterance_id: broadcast, listener_id: "mia" }, "mia", { target_id: "ella" });
  b.frames[1].residents[0].active_action = { action_type: "sleep", intent_id: "sleep", tick_started: 1, remaining_ticks: 2 };
  const model = createResidentModel(admitted(b), plain);
  const angle = heading => plain.cameraYaw +
    .55 * Math.atan2(Math.sin(heading - plain.cameraYaw), Math.cos(heading - plain.cameraYaw));
  const one = model(1, .4), two = model(2);
  close(at(one, "ella").yaw, angle(Math.atan2(1, 2)));
  assert.equal(at(one, "ella").pose, "sleeping");
  assert.equal(at(one, "ella").bubbleId, second);
  assert.equal(at(one, "mia").yaw, 0);
  assert.equal(at(one, "ryan").yaw, 0);
  assert.equal(at(two, "ella").yaw, 0);
  close(at(two, "mia").yaw, angle(-Math.PI/2));
  assert.equal(at(two, "ryan").yaw, 0);
  assert.ok(model(3).every(row => row.yaw === 0));
});

test("bundled replay: decision, failed speech, emission and inclusive three-tick afterglow", () => {
  const b = example();
  const model = createResidentModel(b, plain);
  const spoken = b.events.find(e => e.type === "utterance_spoken");
  assert.equal(b.self_reports[0].tick, 0);
  assert.equal(spoken.tick, 1);
  for (const tick of [0, 1, 4, 5, 6, 1, 0]) {
    assert.equal(at(model(tick), "ryan").bubbleId, tick >= 1 && tick <= 4 ? spoken.payload.utterance_id : null);
  }
  const failed = staticScene(1);
  addEvent(failed, 1, "action_failed", { action: "act", verb: "say", failure_code: "OUT_OF_HEARING" }, "ella");
  assert.ok(createResidentModel(admitted(failed), plain)(1).every(r => r.bubbleId === null));
});

test("DE-02 dialogue: latest public line per speaker, replay-only inventory and seek determinism", () => {
  const b = admitted(JSON.parse(readFileSync(new URL("./fixtures/display-v2/dialogue.json", import.meta.url))));
  const model = createResidentModel(b, plain);
  const snapshots = [];
  for (const frame of b.frames) {
    const rows = model(frame.tick, .37);
    for (const row of rows) {
      const line = b.events.filter(e => e.tick <= frame.tick && frame.tick - e.tick <= 3 &&
        e.type === "utterance_spoken" && e.actor_id === row.id).at(-1);
      assert.equal(row.bubbleId, line?.payload.utterance_id ?? null);
      assert.equal(row.canteenServings, frame.residents.find(r => r.id === row.id).canteen_servings);
    }
    snapshots.push(digest(rows));
  }
  const fresh = createResidentModel(structuredClone(b), plain);
  for (const tick of [5, 0, 3, 1, 4, 2]) {
    assert.equal(digest(fresh(tick, .37)), snapshots[tick]);
    assert.equal(digest(model(tick, .37)), snapshots[tick]);
  }
});

test("D7: unknown identities have independent neutral shirt accents and distinct non-colour tags", () => {
  const b = staticScene(0);
  for (const id of ["a", "b", "c"]) {
    b.residents.unshift({ id, display_name: id === "c" ? "7" : "7 E", control: "rule" });
    b.frames[0].residents.unshift({ ...b.frames[0].residents[0], id });
  }
  for (const list of [b.residents, b.frames[0].residents]) list.sort((a, b) => a.id.localeCompare(b.id));
  const rows = createResidentModel(admitted(b), plain)(0);
  assert.deepEqual(rows.map(r => r.design.asset), ["neutral", "neutral", "neutral", "ella", "mia", "ryan"]);
  assert.equal(at(rows, "ella").tag, "E");
  assert.equal(new Set(rows.map(r => r.tag)).size, rows.length);
  assert.equal(new Set(rows.map(r => r.design.accent)).size, rows.length);
  assert.equal(new Set(rows.slice(0, 4).map(r => r.position.x)).size, 4);
});
