import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { LEVEL_HEIGHT, terrainField } from "../src/render3d/field.ts";
import { makeFigures } from "../src/render3d/figures.ts";
import { residentPlacement } from "../src/render3d/placement.ts";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { addEvent, staticScene } from "./lib/env.mjs";

const read = path => readFileSync(new URL(path, import.meta.url));
const rows = read("../../content/worlds/default-island.map").toString().trim().split(/\r?\n/);
const relief = JSON.parse(read("../../content/worlds/spring-ridge.json"));
const ridge = terrainField(rows, relief.elevations);
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} vs ${b}`);

// Use the production geometry and anchors. The Node checks never draw the paint atlas.
globalThis.self = globalThis;
globalThis.createImageBitmap = async () => ({});
const { scene: library } = await new GLTFLoader().parseAsync(read("../public/clay/residents.glb").buffer, "");

function walk(field = ridge, broken = false) {
  const replay = staticScene(1);
  if (field.hasRelief) replay.terrain = { relief };
  const path = [33, 34, 35, 36, 37].map(x => ({ x, y: 32 }));
  replay.frames[0].residents[0].position = path[0];
  replay.frames[1].residents[0].position = path[broken ? 1 : 4];
  for (let i = 1; i < path.length; i++) {
    addEvent(replay, 1, "resident_moved", { from: path[i - 1], to: path[i], step_cost_units: 1 }, "ella");
  }
  const sample = createResidentModel(replay, residentPlacement(field));
  const figures = makeFigures({
    field, library, roster: [sample(0)[0]], clay: new THREE.MeshStandardMaterial(), apple: new THREE.SphereGeometry(.04),
  });
  const show = (fraction, reduced) => {
    const view = sample(1, fraction, reduced)[0];
    const changed = figures.apply([view]);
    return { ...figures.describe()[0], changed };
  };
  return { show, figures, clay: figures.root.getObjectByName("ella-clay") };
}

const original = library.getObjectByName("ella-clay").geometry.getAttribute("position");
function soles(mesh) {
  const points = [[], []];
  const vertices = mesh.geometry.getAttribute("position");
  for (let i = 0; i < original.count; i++) {
    if (original.getY(i) < .001) {
      points[Number(original.getX(i) > 0)].push(new THREE.Vector3().fromBufferAttribute(vertices, i).applyMatrix4(mesh.matrixWorld));
    }
  }
  return points;
}

test("the clay boots plant and alternate across the spring ridge, with slope-following contact shadows", () => {
  const { show, figures, clay } = walk();
  const shadow = figures.root.children[0].children.find(o => o.renderOrder === 1);
  const grid = shadow.geometry.getAttribute("position");
  const clearance = p => p.y - ridge.groundY(p.x, p.z);
  for (let i = 0; i <= 128; i++) {
    const f = show(i / 128);
    close(f.x, 33.5 + i / 32);
    close(f.z, 32.5);
    close(f.y, ridge.sample(f.x, f.z).y);
    assert.ok(!f.lying && f.lift >= 0 && f.lift <= .035);
    const [left, right] = soles(clay).map(sole => Math.min(...sole.map(clearance)));
    close(left, Math.max(0, -f.stride));
    close(right, Math.max(0, f.stride));
    for (let j = 0; j < grid.count; j++) {
      close(clearance(new THREE.Vector3().fromBufferAttribute(grid, j).applyMatrix4(shadow.matrixWorld)), .012);
    }
  }
  // The planted sole stays fixed while the root advances.
  show(.367);
  const planted = soles(clay)[1];
  show(.383);
  soles(clay)[1].forEach((v, i) => close(v.distanceTo(planted[i]), 0));
  assert.ok(show(.375).lean > 0 && show(.625).lean < 0);
  assert.ok(show(.34375).stride * show(.375).stride < 0);
  assert.ok(show(.34375).sway * show(.375).sway < 0);
  [0, 1, 4, 1, 0].forEach((level, i) => close(show(i / 4).y, level * LEVEL_HEIGHT));
  figures.dispose();
});

test("seeking restores the same pose, and resting or reduced motion keeps both boots planted", () => {
  const { show, figures, clay } = walk();
  const snapshot = show(.375), feet = soles(clay);
  assert.equal(show(.375).changed, false);
  for (const f of [show(.375, true), show(1), show(0)]) {
    for (const value of [f.lift, f.lean, f.sway, f.stride]) close(value, 0);
  }
  assert.deepEqual(show(.375), snapshot);
  assert.deepEqual(soles(clay), feet);
  assert.notEqual(clay.geometry.getAttribute("position"), original);
  const { scene } = figures.portrait(0, 0, false, 1, true);
  assert.equal(scene.getObjectByName("ella-clay").geometry.getAttribute("position"), original);
  figures.dispose();
});

test("a broken record slides without a stride, and historical maps keep the old bob and unmodified sculpt", () => {
  const slide = walk(ridge, true), flat = walk(terrainField(rows));
  const f = slide.show(.5);
  close(f.x, 34);
  close(f.lean, 0);
  close(f.stride, 0);
  const old = flat.show(.3125);
  close(old.y, 0);
  close(old.lift, .035);
  assert.equal(old.lean, undefined);
  assert.equal(flat.clay.geometry.getAttribute("position"), original);
  slide.figures.dispose();
  flat.figures.dispose();
});

test("only articulated vertices are uploaded, even after multiple strides outside the view", () => {
  const { show, figures, clay } = walk();
  show(.375);
  show(.625);
  const expected = [];
  for (let i = 0; i < original.count; i++) {
    if (original.getY(i) < .25 && original.getX(i) !== 0) expected.push(i);
  }
  for (const name of ["position", "normal"]) {
    const attribute = clay.geometry.getAttribute(name);
    assert.equal(attribute.usage, THREE.DynamicDrawUsage);
    assert.deepEqual(attribute.updateRanges.flatMap(({ start, count }) =>
      Array.from({ length: count / 3 }, (_, i) => start / 3 + i)), expected);
  }
  figures.dispose();
});
