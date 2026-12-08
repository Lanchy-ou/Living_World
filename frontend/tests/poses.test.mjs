import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const clay = new URL("../specimens/clay/", import.meta.url);
const [record] = JSON.parse(readFileSync(new URL("poses.record.json", clay)));
const data = readFileSync(new URL("poses.glb", clay));
const gltf = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
const nodes = new Map(gltf.nodes.map(node => [node.name, node]));
const library = JSON.parse(readFileSync(new URL("library.record.json", clay)))[0].specimens;
const meshTriangles = gltf.meshes.map(mesh => mesh.primitives.reduce((sum, prim) =>
  sum + gltf.accessors[prim.indices].count / 3, 0));
const children = node => (node.children ?? []).map(i => gltf.nodes[i]);
const family = root => [root, ...children(root).flatMap(family)];

// starter-content-v0.1 §2.2 and §5.5: the verbs whose doing the standing figure cannot show.
const verbs = ["gather", "strike", "combine", "build", "light"];
// What each verb's figure carries besides its head anchor (tools/blender/residents/README.md).
const anchors = { gather: ["canteen-hand"], strike: ["tool-hand", "work-hand"], combine: ["work-hand"],
  build: ["work-hand"], light: ["tool-hand"] };

test("ART-04 the pose record matches the committed GLB", () => {
  assert.equal(record.file, "poses.glb");
  assert.equal(createHash("sha256").update(data).digest("hex"), record.sha256);
  // The task's line for the whole file: all six figures in five stances stay under 8 MB.
  assert.ok(data.length < 8_000_000, `poses.glb is ${data.length} bytes`);
  assert.equal(record.triangles, meshTriangles.reduce((sum, count) => sum + count, 0));
  const roots = gltf.scenes[gltf.scene].nodes.map(i => gltf.nodes[i].name);
  assert.deepEqual(roots.sort(), record.figures.map(row => row.node).sort());
  for (const row of record.figures) {
    assert.equal(row.node, `${row.figure}-${row.verb}`);
    assert.equal(row.file, record.file);
    assert.equal(row.script, record.script);
    assert.equal(row.licence, "project original");
  }
});

test("ART-04 every figure in the file has the five verb poses, within the resident budget", () => {
  const figures = [...new Set(record.figures.map(row => row.figure))];
  assert.ok(figures.length > 0);
  for (const figure of figures) {
    assert.deepEqual(record.figures.filter(row => row.figure === figure).map(row => row.verb), verbs);
  }
  for (const row of record.figures) {
    const parts = family(nodes.get(row.node));
    const triangles = parts.reduce((sum, node) => sum + (node.mesh === undefined ? 0 : meshTriangles[node.mesh]), 0);
    assert.equal(row.triangles, triangles, row.node);
    assert.ok(triangles <= 15_000, `${row.node}: ${triangles} triangles`);
  }
});

test("ART-04 a posed figure keeps the node contract: body, head, face and the hands its verb needs", () => {
  for (const row of record.figures) {
    const root = nodes.get(row.node), part = suffix => nodes.get(`${row.node}-${suffix}`);
    const under = new Set(family(root).map(node => node.name));
    assert.equal(root.translation, undefined, row.node);
    assert.ok(part("clay").mesh !== undefined && part("head-clay").mesh !== undefined, row.node);
    assert.ok(part(row.figure === "neutral" ? "shirt" : "face").mesh !== undefined, row.node);
    assert.deepEqual(row.anchors, ["head", ...anchors[row.verb]].map(suffix => `${row.node}-${suffix}`));
    for (const anchor of row.anchors) assert.ok(under.has(anchor) && nodes.get(anchor).mesh === undefined, anchor);
    // The flask hangs from the canteen hand, and only where the pose keeps that hand free.
    assert.equal(under.has(`${row.node}-canteen`), row.verb === "gather", row.node);
    if (row.verb === "gather") assert.deepEqual(children(part("canteen-hand")).map(node => node.name), [`${row.node}-canteen`]);
    // Each held item has a hold node under its hand anchor and names a ground item of the library.
    for (const hold of row.holds) {
      assert.ok(children(nodes.get(hold.anchor)).some(node => node.name === hold.node), hold.node);
      assert.equal(hold.file, "library.glb");
      assert.ok(row.rules.includes(hold.rule), hold.node);
      assert.ok(library.some(item => item.node === hold.mesh && item.state === "ground"), hold.mesh);
    }
    // The figure stands on the ground: the lowest point of its clay is at height 0 (Y is up).
    assert.equal(part("clay").translation, undefined, row.node);
    const low = Math.min(...gltf.meshes[part("clay").mesh].primitives.map(prim =>
      gltf.accessors[prim.attributes.POSITION].min[1]));
    assert.ok(Math.abs(low) < 1e-4, `${row.node} stands at ${low}`);
  }
});

test("ART-04 the poses of one figure share its head, its face and its curls", () => {
  const figures = [...new Set(record.figures.map(row => row.figure))];
  assert.equal(gltf.images.length, figures.filter(figure => figure !== "neutral").length);
  for (const figure of figures) {
    const poses = record.figures.filter(row => row.figure === figure);
    const shared = { neutral: ["head-clay"], ryan: ["head-clay", "face", "curls"] }[figure] ?? ["head-clay", "face"];
    for (const suffix of shared) {
      const parts = poses.map(row => nodes.get(`${row.node}-${suffix}`));
      assert.equal(new Set(parts.map(node => node.mesh)).size, 1, `${figure} ${suffix}`);
      // Each pose puts the shared mesh where its own head is.
      for (const node of parts) assert.ok(node.translation !== undefined, node.name);
    }
    // The body is a mesh of its own in every pose.
    assert.equal(new Set(poses.map(row => nodes.get(`${row.node}-clay`).mesh)).size, poses.length, figure);
  }
});
