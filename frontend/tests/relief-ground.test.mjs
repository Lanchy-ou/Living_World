import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { LEVEL_HEIGHT, terrainField } from "../src/render3d/field.ts";
import { relief } from "../src/render3d/relief.ts";
import { buildGround, buildWater } from "../src/render3d/surface.ts";

const world = name => readFileSync(new URL("../../content/worlds/" + name, import.meta.url), "utf8");
const rows = world("default-island.map").trim().split(/\r?\n/);
const { elevations } = JSON.parse(world("spring-ridge.json"));

test("Spring Ridge keeps every logged centre and grounds points on every rendered triangle", t => {
  const field = terrainField(rows, elevations);
  assert.equal(field.minY, 0);
  assert.equal(field.maxY, 5 * LEVEL_HEIGHT);
  const ground = buildGround(field, new THREE.MeshBasicMaterial());
  const { attributes: { position }, index } = ground.geometry;
  t.diagnostic(index.count / 3 + " terrain triangles");
  rows.forEach((row, j) => [...row].forEach((symbol, i) => {
    const sample = field.sample(i + 0.5, j + 0.5);
    assert.equal(sample.symbol, symbol);
    assert.equal(sample.y, symbol === "~" ? -1.09 : elevations[j][i] * LEVEL_HEIGHT);
  }));

  // Test off-lattice points on both diagonals and the fans between coarse and fine cells.
  let maxError = 0;
  for (let i = 0; i < index.count; i += 3) {
    const a = index.getX(i), b = index.getX(i + 1), c = index.getX(i + 2);
    const blend = axis => .23 * position.getComponent(a, axis)
      + .32 * position.getComponent(b, axis) + .45 * position.getComponent(c, axis);
    maxError = Math.max(maxError, Math.abs(field.groundY(blend(0), blend(2)) - blend(1)));
  }
  t.diagnostic("Maximum ground error in tiles: " + maxError);
  assert.ok(maxError < 2e-7);

  // Ella's steep ascent and descent by the spring. Raycast the mesh independently.
  const ray = new THREE.Raycaster(new THREE.Vector3(), new THREE.Vector3(0, -1, 0));
  for (const sign of [-1, 1]) {
    let previous = field.maxY;
    for (let step = 0; step <= 20; step++) {
      const x = 35.5 + sign * step / 10, z = 32.5;
      const { y } = field.sample(x, z);
      assert.ok(y <= previous);
      previous = y;
      ray.ray.origin.set(x, 5, z);
      const [hit] = ray.intersectObject(ground);
      assert.ok(Math.abs(hit.point.y - y) < 2e-7);
      const n = field.normal(x, z);
      assert.ok(n.y > 0 && Math.abs(Math.hypot(n.x, n.y, n.z) - 1) < 1e-12);
      if (step === 5) assert.ok(n.x * sign > 0.8);
    }
    assert.equal(previous, 0);
  }
  ground.geometry.dispose();
  ground.material.dispose();
});

test("Hermite profiles join with a continuous slope and stay inside their four recorded heights", () => {
  const levels = [[-3, 1, 5, 9], [-2, 2, 3, 3], [-4, 1, 0, -7], [5, 3, 1, -1]];
  const { lift } = relief(Array(4).fill(",,,,"), levels);
  for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) {
    const corners = levels.slice(j, j + 2).flatMap(row => row.slice(i, i + 2));
    for (let a = 0; a <= 16; a++) for (let b = 0; b <= 16; b++) {
      const y = lift(i + .5 + a / 16, j + .5 + b / 16, 0);
      assert.ok(y >= Math.min(...corners) * LEVEL_HEIGHT && y <= Math.max(...corners) * LEVEL_HEIGHT);
    }
  }
  for (const at of [1.5, 2.5]) for (let p = .5; p <= 3.5; p += .0625) {
    for (const f of [x => lift(x, p, 0), z => lift(p, z, 0)]) {
      const d = 1e-6;
      assert.ok(Math.abs((f(at + d) - f(at)) / d - (f(at) - f(at - d)) / d) < 0.0001);
    }
  }
  assert.ok(lift(1.51, .5, 0) - lift(1.49, .5, 0) > .03, "no step on a continuous climb");
});

test("Sea levels cannot lift the bed, signed inland clay stays dry and flat maps keep their sheet", () => {
  const map = ["~~~~~", "~,,,~", "~,,,~", "~,,,~", "~~~~~"];
  const values = map.map(row => [...row].map(symbol => symbol === "~" ? 91 : 0));
  const flat = terrainField(map), zero = terrainField(map, values);
  assert.equal(zero.hasRelief, false);
  assert.deepEqual(zero.sheet().indices, flat.sheet().indices);
  assert.deepEqual(zero.sheet().position, flat.sheet().position);
  values[2][2] = -4;
  values[1][1] = 3;
  const field = terrainField(map, values);
  assert.equal(field.hasRelief, true);
  assert.equal(field.minY, -4 * LEVEL_HEIGHT);
  assert.equal(field.maxY, 3 * LEVEL_HEIGHT);
  assert.deepEqual(field.scatter, flat.scatter);
  assert.equal(field.sample(0.5, 1.5).y, -1.09);
  assert.equal(field.sample(1.5, 1.5).y, 3 * LEVEL_HEIGHT);
  const low = field.sample(2.5, 2.5);
  assert.equal(low.y, -4 * LEVEL_HEIGHT);
  assert.equal(low.sea, 0);
  const water = buildWater(field, { stamp: new THREE.Texture(), sky: { value: new THREE.Color() } });
  assert.match(water.mesh.material.fragmentShader, /if \(f\.r < \.45\) discard/);
  water.texture.dispose();
  water.mesh.material.uniforms.stamp.value.dispose();
  water.mesh.geometry.dispose();
  water.mesh.material.dispose();
});
