import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";

const assetDir = new URL("../public/clay/", import.meta.url);
const records = JSON.parse(readFileSync(new URL("residents.record.json", assetDir)));

test("CV-T20: resident record matches the committed GLB and its rendered triangle counts", () => {
  assert.equal(records.length, 1);
  const [record] = records;
  assert.deepEqual(Object.keys(record).sort(), ["file", "licence", "script", "sha256", "triangles"]);
  assert.equal(record.file, "residents.glb");
  assert.equal(record.licence, "project original");
  assert.ok(existsSync(new URL("../../" + record.script, import.meta.url)));
  const bytes = readFileSync(new URL(record.file, assetDir));
  assert.equal(createHash("sha256").update(bytes).digest("hex"), record.sha256);
  const gltf = JSON.parse(bytes.toString("utf8", 20, 20 + bytes.readUInt32LE(12)));
  const nodes = gltf.nodes;
  const roots = gltf.scenes[gltf.scene].nodes.map(i => nodes[i]);
  assert.deepEqual(roots.map(r => r.name).sort(), ["ella", "hana", "leo", "mia", "neutral", "ryan"]);
  const meshTriangles = gltf.meshes.map(mesh => {
    let total = 0;
    for (const prim of mesh.primitives) {
      assert.equal(prim.mode ?? 4, 4);
      total += gltf.accessors[prim.indices].count / 3;
    }
    return total;
  });
  assert.ok(Number.isSafeInteger(record.triangles));
  assert.equal(record.triangles, meshTriangles.reduce((sum, count) => sum + count, 0));
  for (const root of roots) {
    const family = new Map();
    let triangles = 0;
    function visit(node) {
      family.set(node.name, node);
      if (node.mesh !== undefined) triangles += meshTriangles[node.mesh];
      for (const i of node.children ?? []) visit(nodes[i]);
    }
    visit(root);
    assert.ok(triangles > 0 && triangles <= 15_000, `${root.name}: ${triangles} triangles`);
    const part = suffix => family.get(root.name + "-" + suffix);
    assert.ok(part("head") && part("apples-hand"));
    assert.deepEqual(part("canteen-hand").children.map(i => nodes[i]), [part("canteen")]);
    assert.ok(part("canteen").mesh !== undefined);
    assert.ok(part(root.name === "neutral" ? "shirt" : "face").mesh !== undefined);
  }
  assert.equal(gltf.images.length, 5);
  assert.ok(gltf.images.every(image => image.bufferView !== undefined));
});
