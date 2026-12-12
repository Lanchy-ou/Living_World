import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const replay = JSON.parse(readFileSync(new URL("../public/examples/craft-scripted.json", import.meta.url)));
const rows = replay.map.rows;
// node --test isolates this file. Provide a query before loading the renderer.
globalThis.location = new URL("http://localhost/?rq-ground&rq-scatter&rq-forest&rq-economy&rq-light");
const { terrainField } = await import("../src/render3d/field.ts");
const { groundStudy } = await import("../src/render3d/groundStudy.ts");
const { study } = await import("../src/render3d/study.ts");
const { quality } = await import("../src/render3d/quality.ts");

test("RQ-01 the standard switches do not enable the high passes", () => {
  assert.equal(study.ao || study.focus || study.air || study.smaa || study.finish, false);
  assert.ok(study.ground && study.scatter && study.forest && study.economy && study.light);
  assert.equal(quality.ratio(1), 1);
  assert.equal(quality.shadow.size, 1024);
});

test("RQ-01 mixed stands and grouped scatter keep the terrain and glades", () => {
  const field = terrainField(rows);
  assert.deepEqual(terrainField([...rows]).scatter, field.scatter);
  let pairs = 0;
  const grass = new Set();
  for (const { x, z, kind } of field.scatter) {
    const i = Math.floor(x), j = Math.floor(z);
    const tree = /^(conifer|broadleaf)/.test(kind);
    assert.doesNotMatch(kind, /^(broadleaf_b|broadleaf_small_a|bush_c|log_)/);
    assert.ok(!"~SCF".includes(rows[j][i]));
    if (tree) assert.equal(rows[j][i], "W");
    if (rows[j][i] === ",") {
      if (grass.has(j * field.width + i)) pairs++;
      grass.add(j * field.width + i);
    }
    for (const { centre } of field.landmarks) {
      assert.ok(Math.hypot(centre.x - x, centre.z - z) >= (tree ? 1.6 : 0.8));
    }
  }
  assert.ok(pairs > 0);
  rows.forEach((row, z) => [...row].forEach((tile, x) => {
    assert.equal(field.sample(x + 0.5, z + 0.5).symbol, tile);
  }));
});

test("RQ-01 pigment is map seeded and a deposit stain uses only this frame", () => {
  const { seed } = terrainField(rows);
  const first = groundStudy(rows, seed), again = groundStudy(rows, seed);
  const bytes = first.texture.image.data;
  const before = bytes.slice();
  assert.deepEqual(again.texture.image.data, before);
  first.update(replay.frames[0]);
  const stained = bytes.slice();
  assert.notDeepEqual(stained, before);
  assert.ok(bytes.every((value, i) => i % 4 === 3 || value === before[i]));
  first.update({ entities: [] });
  assert.deepEqual(bytes, before);
  first.update(replay.frames[0]);
  assert.deepEqual(bytes, stained);
  first.texture.dispose();
  again.texture.dispose();
});
