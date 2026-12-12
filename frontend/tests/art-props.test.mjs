import assert from "node:assert/strict";
import { test } from "node:test";
import * as THREE from "three";
import { terrainField } from "../src/render3d/field.ts";
import { MapCamera } from "../src/render3d/camera.ts";
import { clayMaterial, figureMaterial, groundMaterial } from "../src/render3d/material.ts";
import { makeProps } from "../src/render3d/props.ts";
import { buildWater } from "../src/render3d/surface.ts";
import { messages } from "../src/i18n/watch.ts";

const { groundFruit, groundCanteen, treeStock } = messages.en;
const labels = { fruit: groundFruit, canteen: groundCanteen, stock: treeStock };

test("ART-02 props follow the camera: one level per stop, and only the scatter in view below Island", () => {
  const field = terrainField(Array(40).fill("W".repeat(60)));
  const library = new THREE.Group(), material = new THREE.MeshBasicMaterial();
  const kinds = [...new Set(field.scatter.map(item => item.kind))];
  // One kind has no Mid copy, like a landmark: it is drawn in full there.
  for (const kind of kinds) for (const suffix of kind === kinds[0] ? ["", "_map"] : ["", "_mid", "_map"]) {
    const source = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1, 0.4), material);
    source.name = kind + suffix;
    library.add(source);
  }
  const shape = name => library.getObjectByName(name).geometry;
  const props = makeProps(library, library, field, { fruit_trees: [] }, material, {}, labels);
  const batches = kinds.map(kind => props.root.children.find(mesh => mesh.geometry === shape(kind + "_map")));
  const total = batches.map(batch => batch.count);
  assert.equal(total.reduce((sum, n) => sum + n), field.scatter.length);

  const rig = new MapCamera(field);
  rig.resize(1600, 1000);
  assert.equal(props.setView(rig), true);
  assert.equal(props.setView(rig), false);
  batches.forEach((batch, i) => {
    assert.equal(batch.geometry, shape(kinds[i] + "_map"));
    assert.equal(batch.count, total[i]);
  });

  rig.stop("Mid");
  rig.followId = "probe";
  rig.follow("probe", { x: 30, z: 20 });
  assert.equal(props.setView(rig), true);
  batches.forEach((batch, i) => {
    assert.equal(batch.geometry, shape(kinds[i] + (i ? "_mid" : "")));
    assert.ok(batch.count <= total[i]);
  });
  const mid = batches.map(batch => batch.count);
  // The woods mix many kinds (FE-07); a rare one may have no piece in this frame.
  const sum = counts => counts.reduce((a, b) => a + b);
  assert.ok(sum(mid) > 0 && sum(mid) < sum(total));
  // Every instance the frame shows is drawn: project each scatter point and compare.
  const drawn = new Set();
  const matrix = new THREE.Matrix4(), at = new THREE.Vector3();
  for (const batch of batches) for (let i = 0; i < batch.count; i++) {
    batch.getMatrixAt(i, matrix);
    at.setFromMatrixPosition(matrix);
    drawn.add(at.x.toFixed(4) + "," + at.z.toFixed(4));
  }
  for (const item of field.scatter) {
    if (!rig.project(item.x, 0, item.z).inside) continue;
    assert.ok(drawn.has(Math.fround(item.x).toFixed(4) + "," + Math.fround(item.z).toFixed(4)));
  }

  rig.stop("Close");
  assert.equal(props.setView(rig), true);
  batches.forEach((batch, i) => {
    assert.equal(batch.geometry, shape(kinds[i]));
    assert.ok(batch.count <= mid[i]);
  });
  assert.ok(sum(batches.map(batch => batch.count)) < sum(mid));
  // A displayed body still hides the scatter it covers, inside the view.
  batches[0].getMatrixAt(0, matrix);
  at.setFromMatrixPosition(matrix);
  const before = batches[0].count;
  assert.equal(props.fadeScatter([new THREE.Box3().setFromCenterAndSize(at, new THREE.Vector3(0.3, 3, 0.3))]), true);
  assert.ok(batches[0].count < before);
  assert.equal(props.fadeScatter([]), true);
  assert.equal(batches[0].count, before);

  props.setDistance(true);
  batches.forEach((batch, i) => assert.equal(batch.count, total[i]));
  props.dispose();
});

test("ART-02 the sea depth field is level with the bank near land and grows offshore", () => {
  const sea = "~".repeat(12), land = "~~~......~~~";
  const field = terrainField([sea, sea, sea, land, land, land, land, land, land, sea, sea, sea]);
  const clay = clayMaterial();
  const water = buildWater(field, clay.userData.look);
  const { data, width, height } = water.texture.image;
  assert.equal(data.length, width * height * 2);
  const texel = (x, z) => (Math.floor((z + 8) * 4) * width + Math.floor((x + 8) * 4)) * 2;
  assert.equal(data[texel(6, 6)], 0);
  assert.equal(data[texel(6, 6) + 1], 0);
  assert.equal(data[texel(0.5, 6)], 255);
  const offshore = [10, 12, 14, 18].map(x => data[texel(x, 6) + 1]);
  assert.deepEqual(offshore, [...offshore].sort((a, b) => a - b));
  assert.ok(offshore[0] > 0 && offshore[3] === 255);
  assert.equal(water.mesh.material.uniforms.stamp.value, clay.userData.look.stamp);
  water.texture.dispose(); water.mesh.geometry.dispose(); water.mesh.material.dispose();
  clay.dispose();
});

test("ART-02 the ground and figure materials share the look of the stage's clay", () => {
  const pigments = Array(7).fill([1, 1, 1]);
  const clay = clayMaterial(), sheet = groundMaterial(clay, pigments, false), figure = figureMaterial(clay);
  const ridge = groundMaterial(clay, pigments, true);
  assert.ok(!("CLAY_RELIEF" in sheet.defines));
  assert.ok("CLAY_RELIEF" in ridge.defines);
  assert.equal(sheet.userData.look, clay.userData.look);
  assert.equal(figure.userData.look, clay.userData.look);
  assert.equal(new Set([clay, sheet, figure].map(m => m.customProgramCacheKey())).size, 3);
  for (const key of ["stamp", "sky", "graze", "dents", "prints"]) assert.ok(key in clay.userData.look);
  ridge.dispose(); sheet.dispose(); figure.dispose(); clay.dispose();
});
