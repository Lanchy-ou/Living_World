// FE-07: the island in Watch drawn with the landform kit's temperate scatter (island.glb).
import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { terrainField } from "../src/render3d/field.ts";

const frontend = new URL("../", import.meta.url);
const read = path => readFileSync(new URL(path, frontend));
const maps = ["public/examples/showcase-day1.json", "public/examples/craft-scripted.json"]
  .map(path => JSON.parse(read(path)).map.rows);
// Wide bands of every terrain, so every kind and variant gets placed.
const bands = ["~".repeat(40), ...[".", ",", "W", "^", "M", ","].flatMap(symbol =>
  Array.from({ length: 6 }, () => "~" + symbol.repeat(38) + "~")), "." + "~".repeat(38) + ".", "~".repeat(40)];
const study = ["~~~~~~~~~~~~", "~..,,,WWW..~", "~.,F,WWWW,.~", "~.,,WWWWWW.~", "~.^^,,S,M,.~", "~.^^,C,,MM.~", "~~~~~~~~~~~~"];

function glbNodes(path) {
  const data = read(path);
  const length = data.readUInt32LE(12);
  const gltf = JSON.parse(data.subarray(20, 20 + length).toString("utf8"));
  const triangles = gltf.meshes.map(mesh => mesh.primitives.reduce((sum, prim) => sum + gltf.accessors[prim.indices].count / 3, 0));
  return new Map(gltf.nodes.filter(node => "mesh" in node).map(node => [node.name, triangles[node.mesh]]));
}
const island = glbNodes("public/clay/island.glb");
/** Plan §3 of the asset expansion: scatter triangles at Close / Mid / Map, trees apart. */
const budget = kind => ({ close: 3000, mid: 800, map: /^(broadleaf|conifer)/.test(kind) ? 70 : 45 });

test("FE-07 every scatter kind Watch places is a kit piece in island.glb at all three stops, within budget", () => {
  const kinds = new Set([...maps, bands].flatMap(rows => terrainField(rows).scatter.map(piece => piece.kind)));
  for (const kind of kinds) {
    for (const [stop, suffix] of [["close", ""], ["mid", "_mid"], ["map", "_map"]]) {
      assert.ok(island.has(kind + suffix), kind + suffix);
      assert.ok(island.get(kind + suffix) <= budget(kind)[stop], `${kind}${suffix}: ${island.get(kind + suffix)}`);
    }
  }
  // The file holds only what Watch places, and every piece of it can be placed.
  const pieces = [...island.keys()].filter(name => !/_(mid|map)$/.test(name));
  assert.deepEqual(new Set(pieces), kinds);
});

test("FE-07 the old scatter, fallen wood and the fruit-tree-like pieces are gone from the Watch path", () => {
  const old = /^(tree_round|tree_pine|rock_|pebble|tuft|moss_clump|coast_)/;
  // Light yellow-green crowns near the fruit tree's (ART-05 kit) and fallen logs (could read
  // as deadwood, a resource; owner, 2026-12-10).
  const unwanted = /^(broadleaf_b|broadleaf_small_a|bush_c|log_)/;
  for (const rows of [...maps, study, bands]) {
    for (const { kind } of terrainField(rows).scatter) {
      assert.ok(!old.test(kind) && !unwanted.test(kind), kind);
    }
  }
  for (const name of island.keys()) assert.ok(!old.test(name) && !unwanted.test(name), name);
  const stage = read("src/render3d/stage.ts").toString();
  assert.match(stage, /clay\/island\.glb/);
});

test("FE-07 the same map always gives the same scatter, and a different map a different one", () => {
  for (const rows of [...maps, study]) {
    assert.deepEqual(terrainField(rows).scatter, terrainField([...rows]).scatter);
  }
  const moved = [...study];
  moved[1] = "~..,,,WWWW.~";
  assert.notDeepEqual(terrainField(moved).scatter, terrainField(study).scatter);
});

test("FE-07 scatter keeps off landmarks, trees keep a glade round them, reeds stand by the sea", () => {
  for (const rows of [...maps, study, bands]) {
    const field = terrainField(rows);
    const at = (x, z) => rows[Math.floor(z)]?.[Math.floor(x)] ?? "~";
    for (const piece of field.scatter) {
      const symbol = at(piece.x, piece.z);
      const distance = Math.min(...field.landmarks.map(({ centre }) => Math.hypot(centre.x - piece.x, centre.z - piece.z)));
      assert.ok(!"~SCF".includes(symbol), `${piece.kind} on ${symbol}`);
      assert.ok(distance >= 0.8, `${piece.kind} ${distance}`);
      if (/^(broadleaf|conifer)/.test(piece.kind)) assert.ok(distance >= 1.6 && symbol === "W", piece.kind);
      if (piece.kind.startsWith("reeds")) {
        const x = Math.floor(piece.x), z = Math.floor(piece.z);
        assert.equal(symbol, ".");
        assert.ok([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dz]) => at(x + dx + 0.5, z + dz + 0.5) === "~"));
      }
      if (symbol === "M") assert.match(piece.kind, /^tallgrass_/);
      if (symbol === "^") assert.match(piece.kind, /^(boulder|rocks)_/);
    }
  }
});

test("FE-07 damp moss reads as close-set long grass, and woods as a canopy", () => {
  const field = terrainField(study);
  const on = symbol => field.scatter.filter(piece => study[Math.floor(piece.z)][Math.floor(piece.x)] === symbol);
  const moss = study.join("").split("M").length - 1;
  assert.ok(on("M").length >= 3 * moss, `${on("M").length} clumps on ${moss} moss tiles`);
  const showcase = terrainField(maps[0]);
  const woods = maps[0].join("").split("W").length - 1;
  const trees = showcase.scatter.filter(piece => /^(broadleaf|conifer)/.test(piece.kind));
  // A tree on nearly every woods tile outside the glades, larger than the kit draws it.
  assert.ok(trees.length > 0.9 * woods, `${trees.length} trees on ${woods} woods tiles`);
  const mean = trees.reduce((sum, tree) => sum + tree.scale, 0) / trees.length;
  assert.ok(mean > 1.15, `woods trees are scaled up (mean ${mean})`);
});

test("FE-07 a production build holds island.glb and nothing of the dev-only kits", () => {
  // `vite build` copies public/; the ART-05 and ART-06 tests check the kits' absence too.
  const dist = new URL("dist/", frontend);
  if (!existsSync(dist)) return;
  const built = readdirSync(dist, { recursive: true }).map(name => String(name).replaceAll("\\", "/"));
  assert.ok(built.includes("clay/island.glb") && built.includes("clay/island.record.json"));
  assert.deepEqual(built.filter(name => /biomes|town|kits/.test(name)), []);
});
