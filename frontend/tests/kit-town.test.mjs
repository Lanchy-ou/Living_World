import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { kitSets } from "../src/kits/town/sets.ts";

const frontend = new URL("../", import.meta.url);
const read = path => readFileSync(new URL(path, frontend));
const rows = JSON.parse(read("specimens/clay/town.catalogue.json"));
const [record] = JSON.parse(read("specimens/clay/town.record.json"));
function parse(data) {
  const gltf = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
  return { gltf, nodes: new Map(gltf.nodes.map(node => [node.name, node])) };
}
const { gltf, nodes } = parse(read("specimens/clay/town.glb"));
const primitives = name => gltf.meshes[nodes.get(name).mesh].primitives;
const triangles = name => primitives(name).reduce((sum, prim) => sum + gltf.accessors[prim.indices].count / 3, 0);
/** The box of a mesh node from its position accessors: [min, max] in glTF axes (Y up). */
function box(source, name) {
  const all = source.gltf.meshes[source.nodes.get(name).mesh].primitives
    .map(prim => source.gltf.accessors[prim.attributes.POSITION]);
  return [0, 1, 2].map(axis => [Math.min(...all.map(a => a.min[axis])), Math.max(...all.map(a => a.max[axis]))]);
}

// asset-expansion-plan-v0.1 §3: Close, Mid and Map triangles per piece.
const budget = { module: [1500, 400, 60], house: [12000, 3000, 400], street: [1500, 400, 60] };
const stops = [["close", ""], ["mid", "_mid"], ["map", "_map"]];

test("ART-06 the record keeps the five standard fields and the catalogue has one row per piece", () => {
  assert.deepEqual(Object.keys(record).sort(), ["file", "licence", "script", "sha256", "triangles"]);
  assert.equal(record.file, "town.glb");
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  // Every mesh of the file is a catalogue piece at one of its three stops, and the reverse.
  const meshes = gltf.nodes.filter(node => "mesh" in node).map(node => node.name).sort();
  assert.deepEqual(meshes, rows.flatMap(row => stops.map(([, suffix]) => row.node + suffix)).sort());
  assert.equal(record.triangles, gltf.meshes.reduce((sum, mesh) =>
    sum + mesh.primitives.reduce((part, prim) => part + gltf.accessors[prim.indices].count / 3, 0), 0));
  for (const row of rows) {
    assert.ok(["module", "house", "street"].includes(row.group), row.node);
    assert.ok(row.material.length > 0 && row.part.length > 0, row.node);
    assert.equal(row.footprint.length, 2, row.node);
    assert.equal(typeof row.instancable, "boolean", row.node);
  }
});

test("ART-06 every piece keeps the plan's budget at Close, Mid and Map", () => {
  for (const row of rows) {
    stops.forEach(([stop, suffix], i) => {
      assert.equal(row.triangles[stop], triangles(row.node + suffix), `${row.node} ${stop}`);
      assert.ok(row.triangles[stop] <= budget[row.group][i], `${row.node} ${stop}: ${row.triangles[stop]}`);
    });
    assert.ok(row.triangles.map <= row.triangles.mid && row.triangles.mid <= row.triangles.close, row.node);
  }
});

test("ART-06 identical pieces share one mesh and one material", () => {
  assert.equal(gltf.materials.length, 1);
  for (const row of rows) for (const [, suffix] of stops) assert.equal(primitives(row.node + suffix).length, 1);
});

test("ART-06 a resident fits through every doorway and stands under a storey", () => {
  const residents = parse(read("public/clay/residents.glb"));
  const bodies = [...residents.nodes.keys()].filter(name => name.endsWith("-clay"));
  assert.ok(bodies.length >= 5);
  const width = Math.max(...bodies.map(name => { const [x] = box(residents, name); return x[1] - x[0]; }));
  const height = Math.max(...bodies.map(name => box(residents, name)[1][1]));
  const doors = rows.filter(row => row.opening);
  assert.deepEqual(doors.map(row => row.node), ["wall_stone_door", "wall_timber_door"]);
  for (const row of doors) {
    assert.ok(row.opening[0] > width && row.opening[1] > height, row.node);
    assert.ok(row.opening[1] < row.height, row.node);
  }
  // A wall is one tile long and one storey high, whatever its material.
  for (const row of rows.filter(row => row.stands === "edge")) {
    const [x, y] = box({ gltf, nodes }, row.node);
    assert.ok(x[0] >= -0.56 && x[1] <= 0.5 + 1e-6, row.node);
    assert.ok(Math.abs(y[1] - row.height) < 1e-3, row.node);
  }
});

test("ART-06 each house has a doorway node on its footprint's edge", () => {
  for (const row of rows.filter(row => row.group === "house")) {
    const door = nodes.get(row.node + "_door_0");
    assert.ok(door, row.node);
    const [x, , z] = door.translation;
    assert.ok(Math.abs(x) <= row.footprint[0] / 2 && Math.abs(Math.abs(z) - row.footprint[1] / 2) < 1e-6, row.node);
  }
});

test("ART-06 the kit page shows every catalogue row", () => {
  const sets = kitSets(rows);
  const shown = new Set(sets.flatMap(set => set.pieces.flatMap(piece => "node" in piece ? [piece.node] : [])));
  assert.deepEqual([...shown].sort(), rows.map(row => row.node).sort());
});

test("ART-06 only the kit page reads the town kit, and the production build leaves it out", () => {
  const sources = [];
  const walk = dir => {
    for (const entry of readdirSync(new URL(dir, frontend), { withFileTypes: true })) {
      if (entry.isDirectory()) walk(`${dir}${entry.name}/`);
      else sources.push(dir + entry.name);
    }
  };
  walk("src/");
  const users = sources.filter(path => /town\.(glb|catalogue|record)|kits\/town/.test(read(path).toString()));
  assert.ok(users.length > 0);
  for (const path of users) assert.ok(path.startsWith("src/kits/town/"), path);
  assert.ok(!read("index.html").toString().includes("kits"));
  assert.ok(!existsSync(new URL("public/clay/town.glb", frontend)));
  if (existsSync(new URL("dist/", frontend))) {
    const built = readdirSync(new URL("dist/", frontend), { recursive: true }).map(String);
    assert.deepEqual(built.filter(name => /town|kits/.test(name)), []);
  }
});
