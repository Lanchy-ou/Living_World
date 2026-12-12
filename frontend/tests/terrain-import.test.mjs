import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { playbackBeat, startPlaybackClock } from "../src/replay/clock.ts";
import { createReplayWithSource } from "../src/p3/loadState.ts";
import { example, schema, schemaV3 } from "./lib/env.mjs";
import { createReplayValidator } from "../src/replay/validate.ts";
import { terrainField, LEVEL_HEIGHT } from "../src/render3d/field.ts";
import { MapCamera } from "../src/render3d/camera.ts";

const load = path => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const validator = createReplayValidator({ "display/0.2": schema, "display/0.3": schemaV3 },
  load("../src/api/generated/terrain-v1.schema.json"));
const ridge = load("../public/examples/spring-ridge.json");

test("the mountain example keeps the original display and binds a separate relief map", () => {
  const file = structuredClone(ridge);
  const { stamina_per_level, elevations } = file.relief;
  file.relief = { stamina_per_level, elevations };
  const result = validator.validateText(JSON.stringify(file));
  assert.equal(result.ok, true);
  const { terrain, ...display } = result.bundle;
  assert.deepEqual(display, ridge.display);
  assert.deepEqual(terrain.relief, ridge.relief);
  assert.equal(terrain.map_hash, ridge.map_hash);
  assert.notEqual(display.map_hash, terrain.map_hash);
  assert.deepEqual(validator.validateValue(file), result);
  assert.deepEqual(file, ridge);
  for (const plain of [example(), ridge.display]) {
    assert.deepEqual(validator.validateValue(plain), { ok: true, bundle: plain });
    assert.equal("terrain" in plain, false);
  }
});

test("terrain import rejects invalid shapes and changes to either hashed layer", () => {
  const reject = (change, kind, rule) => {
    const file = structuredClone(ridge);
    change(file);
    const result = validator.validateValue(file);
    assert.equal(result.ok, false);
    assert.equal(result.error.kind, kind);
    if (rule) assert.equal(result.error.rule, rule);
  };
  reject(f => f.terrain_schema_version = "terrain/9", "schema");
  reject(f => f.relief.stamina_per_level = 0, "schema");
  reject(f => f.relief.elevations[31][35] = 0.5, "schema");
  reject(f => f.relief.elevations[31][35] = 2 ** 53, "schema");
  reject(f => f.relief.elevations.pop(), "cross_field", "relief");
  reject(f => f.relief.elevations[1].pop(), "cross_field", "relief");
  reject(f => f.relief.elevations[31][35]++, "cross_field", "map_hash");
  reject(f => f.relief.stamina_per_level++, "cross_field", "map_hash");
  reject(f => f.map_hash = f.display.map_hash, "cross_field", "map_hash");
  reject(f => f.display.map_hash = f.map_hash, "cross_field", "map_hash");
});

test("follow keeps Ella's actual contact point at screen centre up and down the ridge", () => {
  const field = terrainField(ridge.display.map.rows, ridge.relief.elevations);
  const rig = new MapCamera(field);
  rig.resize(1600, 1000);
  rig.stop("Close");
  rig.followId = "ella";
  for (const x of [33.5, 34.6, 35.5, 36.148, 38.5]) {
    rig.follow("ella", { x, z: 31.5 });
    const y = field.groundY(x, 31.5);
    assert.equal(rig.target.y, y);
    if (x === 35.5) assert.equal(y, 4 * LEVEL_HEIGHT);
    const pixel = rig.project(x, y, 31.5);
    assert.ok(pixel.inside && Math.abs(pixel.x - 800) < 1e-8 && Math.abs(pixel.y - 500) < 1e-8);
  }
  assert.equal(rig.target.y, 0);
  rig.pan(30, 10);
  assert.equal(rig.followId, null);
  rig.stop("Island");
  for (const { x, z } of field.land) assert.ok(rig.project(x, field.groundY(x, z), z).inside);
});

test("opening the guided example is distinguishable from importing the same bytes and filename", async () => {
  const bytes = new TextEncoder().encode(JSON.stringify(ridge)).buffer;
  const guided = { name: "spring-ridge.json", arrayBuffer: async () => bytes };
  const picked = { ...guided };
  const seen = [];
  const load = createReplayWithSource(validator.validateText, (_, name, buffer, source) => {
    assert.equal(name, guided.name);
    assert.equal(buffer, bytes);
    seen.push(source === guided);
  }, error => assert.fail(error.message));
  await load.file(guided);
  await load.file(picked);
  await Promise.all([load.file(guided), load.file(picked)]);
  assert.deepEqual(seen, [true, false, false]);
});

for (const [file, bundle] of [
  ["display/0.2", example()], ["display/0.3", ridge.display], ["terrain/0.1", validator.validateValue(ridge).bundle],
]) for (const mode of ["debug", "watch"]) {
  const byFrame = file === "terrain/0.1" && mode === "watch";
  test(`${mode} plays ${file} using ${byFrame ? "animation frames" : "an interval"}`, () => {
    const calls = [];
    let fire, ticks = 0;
    const scheduler = {
      performance: { now: () => 0 },
      requestAnimationFrame(callback) { fire = callback; return calls.push("frame"); },
      cancelAnimationFrame(id) { calls.push(["cancel", id]); },
      setInterval(callback, ms) { fire = callback; return calls.push(["interval", ms]); },
      clearInterval(id) { calls.push(["clear", id]); },
    };
    const stop = startPlaybackClock(scheduler, mode, bundle, 4, () => ticks++);
    fire(250);
    stop();
    assert.equal(ticks, 1);
    assert.deepEqual(calls, byFrame
      ? ["frame", "frame", ["cancel", 2]]
      : [["interval", 250], ["clear", 1]]);
  });
}

test("mountain playback preserves the selected cadence without skipping a walk after a blocked paint", () => {
  const due = playbackBeat(0, 16);
  assert.equal(due(60), false);
  assert.equal(due(68), true);
  assert.equal(due(125), true);
  assert.equal(due(400), true);
  assert.equal(due(401), false);
  assert.equal(due(462.5), true);
  for (const speed of [1, 2, 4, 8, 16]) {
    const beat = playbackBeat(0, speed);
    let ticks = 0;
    for (let frame = 0; frame <= 360; frame++) if (beat(frame * 1000 / 60)) ticks++;
    assert.equal(ticks, speed * 6);
  }
});
