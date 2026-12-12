import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { test } from "node:test";
import * as THREE from "three";
import { example } from "./lib/env.mjs";
import { terrainField } from "../src/render3d/field.ts";
import { buildGround } from "../src/render3d/surface.ts";
import { daylight, describeFrame, lensStrength, motionClock } from "../src/render3d/description.ts";
import { MapCamera, portraitCamera } from "../src/render3d/camera.ts";
import { makeProps } from "../src/render3d/props.ts";
import { messages } from "../src/i18n/watch.ts";

const { groundFruit, groundCanteen, treeStock } = messages.en;
const labels = { fruit: groundFruit, canteen: groundCanteen, stock: treeStock };

const replay = example();
const rows = ["W~F.S", "~W^,C", "M~.MW"];
for (const map of [rows, replay.map.rows, ["C"], ["~"]]) {
  test("CV-T02 drawn centre pigments and bank on " + map.join("/"), () => {
    const field = terrainField(map);
    const ground = buildGround(field, new THREE.MeshBasicMaterial());
    const pos = ground.geometry.attributes.position, rgb = ground.geometry.attributes.color;
    let centres = 0;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i);
      if (x % 1 !== 0.5 || z % 1 !== 0.5 || x >= field.width || z >= field.height) continue;
      const sample = field.sample(x,z);
      assert.equal(sample.symbol, map[Math.floor(z)][Math.floor(x)]);
      assert.deepEqual([rgb.getX(i), rgb.getY(i), rgb.getZ(i)], sample.rgb.map(Math.fround));
      assert.ok(pos.getY(i) === Math.fround(sample.symbol === "~" ? -1.09 : 0));
      centres++;
    }
    assert.equal(centres, field.height * field.width);
    ground.geometry.dispose();
    ground.material.dispose();
  });
}

test("a flat kit lattice needs no elevation bounds to frame its Mid preview", () => {
  const focus = { x: 8, z: 8 };
  const land = [{ x: 0, z: 0 }, focus, { x: 16, z: 16 }];
  const rig = new MapCamera({ land, width: 16, height: 16, hasRelief: false });
  rig.resize(960, 600);
  rig.stop("Mid");
  rig.focus(focus);
  const { position, far } = rig.camera;
  const distance = position.distanceTo(rig.target);
  assert.ok(Number.isFinite(distance) && distance > 0);
  assert.ok(Number.isFinite(far) && far > distance);
  assert.ok(position.toArray().every(Number.isFinite));
  assert.ok(rig.project(focus.x, 0, focus.z).inside);
});

test("CV-T13 map alone determines scatter, landmarks and smooth coastline", () => {
  const field = terrainField(rows), repeat = terrainField([...rows]);
  assert.deepEqual(field.scatter, repeat.scatter);
  assert.deepEqual(field.landmarks, repeat.landmarks);
  assert.ok(field.sample(1, 0.5).sea > 0 && field.sample(1, 0.5).sea < 1);
  for (const {centre, stand, sleeperLine} of field.landmarks) {
    assert.ok(stand.z > centre.z && stand.z === centre.z + 0.5);
    assert.ok(sleeperLine.every(p => p.z === stand.z && Math.abs(p.x - centre.x) < 0.5));
  }
  function hash(map, tick) {
    const f = terrainField(map), rig = new MapCamera(f);
    rig.resize(1600, 900); rig.stop("Mid");
    return createHash("sha256").update(JSON.stringify([map, f.scatter, f.landmarks,
      rig.target, rig.height, describeFrame(replay.frames[tick], replay.clock)])).digest("hex");
  }
  assert.equal(hash(rows, 0), hash([...rows], 0));
  assert.notEqual(hash(rows, 0), hash(rows, 1));
});

test("CV-T03 rendered stock, piles and empty canteen use exact quantities; tree mesh persists", () => {
  const library = new THREE.Group(), labelNodes = new Set();
  function mesh(name, parent = library) {
    const node = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.3, 0.2));
    node.name = name; parent.add(node); return node;
  }
  const tree = mesh("tree_fruit");
  for (let i = 0; i < 8; i++) mesh("apple_" + i, tree);
  mesh("canteen"); mesh("apple");
  for (let i = 0; i < 3; i++) mesh("pile_slot_" + i);
  const frame = structuredClone(replay.frames[0]);
  frame.fruit_trees[0].position = {x:0,y:0};
  frame.ground_canteen = {position: {x:0,y:0}, servings: 0};
  frame.ground_fruit = [{position: {x:0,y:0}, quantity: 7}];
  const overlay = {append: node => labelNodes.add(node)};
  const old = globalThis.document;
  globalThis.document = {createElement: () => ({ style: {}, setAttribute() {},
    remove() { labelNodes.delete(this); } })};
  try {
    const props = makeProps(library, library, terrainField(["F"]), frame, new THREE.MeshBasicMaterial(), overlay, labels);
    const model = props.root.getObjectByName("tree_fruit");
    for (const stock of [0, 8, 9, 0]) {
      frame.fruit_trees[0].stock = stock;
      props.update(describeFrame(frame, replay.clock));
      assert.equal(props.root.getObjectByName("tree_fruit"), model);
      assert.equal(model.children.filter(a => a.visible).length, Math.min(stock, 8));
      assert.deepEqual([...labelNodes].map(node => node.textContent), [String(stock), "Fruit × 7", "Canteen · 0"]);
      assert.equal(props.root.children.filter(a => a.name === "apple").length, 3);
      assert.ok(props.root.getObjectByName("canteen"));
    }
    props.dispose();
  } finally { globalThis.document = old; }
});

test("light follows the recorded interval across midnight; only movement uses the clock fraction", () => {
  const clock = {start_hour: 0, tick_minutes: 30, day_start_hour: 0, day_end_hour: 18};
  for (const [tick, expected] of [[0,1],[35,1],[36,1],[37,0.5],[38,0],[46,0],[47,0.5]]) {
    assert.equal(daylight(tick, clock), expected);
  }
  assert.deepEqual(motionClock(10, 25, 16, true), {tick:10, fraction:0.4});
  assert.deepEqual(motionClock(10, 25, 16, false), {tick:10, fraction:1});
});

test("CV-T18 lens and cameras follow display settings, cursor anchor and pan bounds", () => {
  for (const level of ["Island","Mid","Close"]) {
    assert.equal(lensStrength("Watch", level, false) > 0, level !== "Island");
    assert.equal(lensStrength("Watch", level, true), 0);
    assert.equal(lensStrength("Debug", level, false), 0);
    assert.equal(lensStrength("Portrait", level, false), 0);
  }
  const rig = new MapCamera(terrainField(Array(30).fill(",".repeat(40))));
  rig.resize(1600,900);
  rig.stop("Mid");
  const anchor = rig.project(22,0,15);
  rig.followId = "mia";
  rig.zoom(1.2, anchor.x, anchor.y);
  assert.equal(rig.followId, null);
  const after = rig.project(22,0,15);
  assert.ok(Math.hypot(after.x-anchor.x, after.y-anchor.y) < 1e-8);
  rig.pan(1e5,1e5);
  assert.ok(rig.target.x >= 0 && rig.target.x <= 40 && rig.target.z >= 0 && rig.target.z <= 30);
  assert.ok(portraitCamera(1, new THREE.Vector3(), 1).isPerspectiveCamera);
});

test("scatter uses both asset levels, fades on a displayed pose, then restores its transform", () => {
  const field = terrainField(["WWWWW"]);
  const library = new THREE.Group(), material = new THREE.MeshBasicMaterial();
  for (const kind of new Set(field.scatter.map(item => item.kind))) {
    for (const suffix of ["", "_map"]) {
      const source = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1, 0.4), material);
      source.name = kind + suffix;
      library.add(source);
    }
  }
  const props = makeProps(library, library, field, {fruit_trees: []}, material, {}, labels);
  const item = field.scatter[0];
  const batch = props.root.children.find(mesh => mesh.geometry === library.getObjectByName(item.kind + "_map").geometry);
  const count = batch.count, original = batch.instanceMatrix.array.slice();
  props.setDistance(false);
  assert.equal(batch.geometry, library.getObjectByName(item.kind).geometry);
  const pose = new THREE.Box3().setFromCenterAndSize(
    new THREE.Vector3(item.x, 0.2, item.z), new THREE.Vector3(0.3, 0.5, 0.65));
  assert.equal(props.fadeScatter([pose]), true);
  assert.ok(batch.count < count);
  assert.equal(props.fadeScatter([]), true);
  assert.equal(batch.count, count);
  assert.deepEqual(batch.instanceMatrix.array, original);
  props.dispose();
});
