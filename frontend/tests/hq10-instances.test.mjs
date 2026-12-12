import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { MapCamera } from "../src/render3d/camera.ts";
import { describeFrame } from "../src/render3d/description.ts";
import { makeEntityLayer } from "../src/render3d/entities.ts";
import { libraryCatalogue } from "../src/render3d/entityRows.ts";
import { terrainField } from "../src/render3d/field.ts";
import { CASTERS, makePropBatches } from "../src/render3d/instances.ts";
import { clayMaterial } from "../src/render3d/material.ts";
import { makeProps } from "../src/render3d/props.ts";
import { standIn } from "./fixtures/fe06/standin.mjs";

const clay = new URL("../public/clay/", import.meta.url);
function frustum(centre, half) {
  const camera = new THREE.OrthographicCamera(-half, half, half, -half, 0.1, 300);
  camera.position.set(centre, 0, 100);
  camera.updateMatrixWorld();
  return new THREE.Frustum().setFromProjectionMatrix(
    new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
}
const whole = frustum(0, 100);

function transforms(draw, view = whole) {
  if (!draw.intersectsFrustum(view)) return [];
  return Array.from({ length: draw.count }, (_, i) => {
    const matrix = new THREE.Matrix4();
    draw.getMatrixAt(i, matrix);
    return matrix.toArray();
  });
}

test("a primitive groups by geometry and material, respecting nesting and hidden copies", () => {
  const layer = new THREE.Group(), batches = makePropBatches(layer, true);
  const shape = new THREE.BoxGeometry(), material = new THREE.MeshBasicMaterial();
  const parent = new THREE.Group();
  parent.rotation.y = Math.PI / 2;
  parent.position.x = 6;
  const first = new THREE.Mesh(shape, material), second = first.clone();
  second.position.z = 2;
  const hidden = first.clone();
  hidden.visible = false;
  parent.add(first, second, hidden);
  batches.source.add(parent, new THREE.Mesh(shape, material.clone()), new THREE.Mesh(shape.clone(), material));
  batches.sync();
  assert.equal(layer.children.length, 6);
  for (const caster of [false, true]) {
    const draws = layer.children.filter(draw => draw.castShadow === caster);
    assert.equal(draws.length, 3);
    assert.ok(draws.every(draw => draw.receiveShadow !== caster && draw.layers.isEnabled(CASTERS) === caster));
    const shared = draws.find(draw => draw.material === material && draw.geometry === shape);
    assert.deepEqual(transforms(shared).map(matrix => matrix[12]), [6, 8]);
  }
  batches.dispose();
  assert.equal(layer.children.length, 0);
});

test("offscreen shadow casters survive and moving the camera refreshes only changed lists", () => {
  const root = new THREE.Group(), batches = makePropBatches(root, true);
  const a = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshBasicMaterial()), b = a.clone();
  b.position.x = 5;
  batches.source.add(a, b);
  batches.sync();
  const [colour, shadow] = root.children;
  assert.deepEqual(transforms(colour, frustum(0, 1)).map(m => m[12]), [0]);
  assert.deepEqual(transforms(shadow).map(m => m[12]), [0, 5]);
  const version = colour.instanceMatrix.version;
  transforms(colour, frustum(0, 1));
  assert.equal(colour.instanceMatrix.version, version);
  assert.deepEqual(transforms(colour, frustum(5, 1)).map(m => m[12]), [5]);
  assert.equal(colour.instanceMatrix.version, version + 1);
  assert.deepEqual(transforms(colour, frustum(15, 1)), []);
  assert.equal(shadow.count, 2);
  b.position.x = 7;
  batches.sync();
  assert.deepEqual(transforms(shadow).map(m => m[12]), [0, 7]);
  batches.dispose();
});

test("stock-only changes, pile removal and camera stops dress both fruit passes", () => {
  const field = terrainField(["F"]), library = standIn(new URL("props.glb", clay));
  const replay = JSON.parse(readFileSync(new URL("../public/examples/showcase-day1.json", import.meta.url)));
  const frame = replay.frames[0];
  frame.fruit_trees = [{ id: "test", position: { x: 0, y: 0 }, stock: 1 }];
  frame.ground_fruit = [];
  frame.ground_canteen = null;
  const restore = globalThis.document;
  globalThis.document = { createElement: () => ({ setAttribute() {}, remove() {} }) };
  try {
    const props = makeProps(library.scene, library.scene, field, frame, new THREE.MeshBasicMaterial(),
      { append() {} }, { fruit: String, canteen: String, stock: String }, true);
    const update = () => props.update(describeFrame(frame, replay.clock));
    const fruit = name => props.root.children.filter(draw => draw.geometry === library.meshOf(name));
    const counts = name => fruit(name).map(draw => transforms(draw).length);
    update();
    assert.deepEqual(counts("apple_map"), [1, 1]);
    let disposed = 0;
    for (const draw of fruit("apple_map")) draw.addEventListener("dispose", () => disposed++);
    frame.fruit_trees[0].stock = 4;
    update();
    assert.equal(disposed, 2);
    assert.deepEqual(counts("apple_map"), [4, 4]);
    frame.ground_fruit = [{ position: { x: 0, y: 0 }, quantity: 2 }];
    update();
    const camera = new MapCamera(field);
    camera.resize(1600, 924);
    camera.stop("Mid");
    props.setView(camera);
    assert.deepEqual(counts("apple_map"), []);
    assert.deepEqual(counts("apple"), [6, 6]);
    frame.ground_fruit = [];
    frame.fruit_trees[0].stock = 0;
    update();
    assert.deepEqual(counts("apple"), []);
    props.dispose();
  } finally {
    globalThis.document = restore;
  }
});

test("recorded sites, structures and stacks retain their transforms, ids and boxes at every LOD", () => {
  const replay = JSON.parse(readFileSync(new URL("./fixtures/fe06/hand.json", import.meta.url)));
  const rows = JSON.parse(readFileSync(new URL("library.record.json", clay)))[0].specimens;
  const setup = { field: terrainField(replay.map.rows), library: standIn(new URL("library.glb", clay)).scene,
    catalogue: libraryCatalogue(rows), clay: clayMaterial() };
  const plain = makeEntityLayer(setup), packed = makeEntityLayer({ ...setup, instancing: true });
  for (const tick of [0, 9, 1]) {
    const entities = replay.frames[tick].entities;
    assert.equal(plain.update(entities, .75), packed.update(entities, .75));
    for (const level of ["Island", "Mid", "Close", "Island"]) {
      assert.equal(plain.setLevel(level), packed.setLevel(level));
      assert.deepEqual(packed.describe(), plain.describe());
      assert.deepEqual(packed.boxes(), plain.boxes());
      plain.root.updateMatrixWorld(true);
      // Library meshes have stable names. Each layer creates its own unnamed marker geometry.
      const key = (mesh, matrix) => JSON.stringify([mesh.geometry.name, matrix]);
      const expected = plain.root.children.filter(node => node.isMesh)
        .map(mesh => key(mesh, Array.from(new Float32Array(mesh.matrixWorld.elements)))).sort();
      for (const caster of [false, true]) {
        const draws = packed.root.children.filter(node => node.isInstancedMesh && node.castShadow === caster);
        assert.ok(draws.length < expected.length);
        assert.deepEqual(draws.flatMap(draw => transforms(draw).map(m => key(draw, m))).sort(), expected);
      }
    }
  }
  packed.dispose();
  plain.dispose();
  setup.clay.dispose();
});
