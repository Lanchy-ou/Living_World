import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { layPlot } from "../src/specimens/plot.ts";
import { specimenSets } from "../src/specimens/sets.ts";

const frontend = new URL("../", import.meta.url);
const [record] = JSON.parse(readFileSync(new URL("public/clay/library.record.json", frontend)));
const rows = record.specimens;
const data = readFileSync(new URL("public/clay/library.glb", frontend));
const gltf = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
const nodes = new Map(gltf.nodes.map(node => [node.name, node]));
const primitives = name => gltf.meshes[nodes.get(name).mesh].primitives;
const triangles = name => primitives(name).reduce((sum, prim) => sum + gltf.accessors[prim.indices].count / 3, 0);

// starter-content-v0.1 §5.8: what each deposit kind holds, and §5.4: the item archetypes.
const deposits = { clay_bank: "clay_lump", grass_patch: "grass_tuft", stone_outcrop: "stone",
  flint_scatter: "flint_nodule", deadwood: "branch", vine_tangle: "vine" };
const items = ["stone", "flint_nodule", "sharp_flake", "branch", "vine", "grass_tuft", "cord", "clay_lump",
  "unfired_pot", "clay_pot", "stone_axe", "rotten_fruit"];

test("ART-03 the catalogue covers the starter-v1 deposits and items in every state", () => {
  for (const row of rows) {
    assert.equal(row.pack, "starter-v1");
    assert.equal(row.file, record.file);
    assert.equal(row.script, record.script);
    assert.equal(row.licence, "project original");
  }
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  const stored = rows.filter(row => row.archetype === "deposit");
  assert.deepEqual(Object.fromEntries(stored.map(row => [row.kind, row.holds])), deposits);
  for (const kind of Object.keys(deposits)) {
    assert.deepEqual(stored.filter(row => row.kind === kind).map(row => row.state), ["full", "partial", "empty"]);
  }
  const carried = rows.filter(row => row.archetype !== "deposit");
  assert.deepEqual([...new Set(carried.map(row => row.archetype))], items);
  // Cord takes its material from its fibre, so it has a grass and a vine specimen.
  assert.deepEqual(carried.filter(row => row.archetype === "cord" && row.state === "ground").map(row => row.material),
    ["grass", "vine"]);
  for (const ground of carried.filter(row => row.state === "ground")) {
    assert.deepEqual(carried.filter(row => row.mesh === ground.node).map(row => row.state), ["pile", "carried"]);
  }
});

test("ART-03 every catalogue row matches the committed GLB, within the library budgets", () => {
  for (const row of rows) {
    const mesh = row.mesh ?? row.node, pieces = row.state === "pile" ? 3 : 1;
    const expected = Object.fromEntries([["close", ""], ["mid", "_mid"], ["map", "_map"]].map(([level, suffix]) =>
      [level, pieces * triangles(nodes.has(mesh + suffix) ? mesh + suffix : mesh)]));
    assert.deepEqual(row.triangles, expected, row.node);
    assert.ok(row.triangles.close / pieces <= (row.archetype === "deposit" ? 6000 : 1500), row.node);
    assert.ok(row.triangles.map < row.triangles.close, row.node);
    // A deposit has both distance copies; an item, like the apple, is drawn in full at Mid.
    assert.equal(nodes.has(mesh + "_mid"), row.archetype === "deposit", row.node);
    if (row.state === "pile") {
      assert.deepEqual(nodes.get(row.node).children.map(i => gltf.nodes[i].name).sort(),
        [0, 1, 2].map(i => `${row.node}_slot_${i}`));
    }
    if (row.state === "carried") {
      assert.equal(row.anchor, "<asset>-apples-hand");
      assert.ok(nodes.get(row.node).translation, row.node);
    }
  }
  assert.equal(gltf.meshes.reduce((sum, mesh) => sum + mesh.primitives.reduce((n, prim) =>
    n + gltf.accessors[prim.indices].count / 3, 0), 0), record.triangles);
});

test("ART-03 every library mesh stands on the ground at its origin and carries the glaze attribute", () => {
  for (const node of gltf.nodes.filter(node => "mesh" in node)) {
    assert.equal(node.translation, undefined, node.name);
    for (const { attributes } of primitives(node.name)) {
      assert.ok("_GLAZE" in attributes && "COLOR_0" in attributes, node.name);
      const { min, max } = gltf.accessors[attributes.POSITION];
      // Y is up. A sheet folds its rim just under the ground; nothing floats or sinks.
      assert.ok(min[1] > -0.03 && min[1] < 0.012, `${node.name} stands at ${min[1]}`);
      // Tile units: a deposit stays within its tile, an item within half of one.
      const reach = Math.max(-min[0], max[0], -min[2], max[2]);
      assert.ok(reach < (node.name.startsWith("deposit_") ? 0.56 : 0.34), `${node.name} reaches ${reach}`);
    }
  }
});

function sources(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const url = new URL(entry.name + (entry.isDirectory() ? "/" : ""), dir);
    return entry.isDirectory() ? sources(url) : [url];
  });
}

test("ART-03 library is not scene: only the specimen gallery reads the library", () => {
  const gallery = new URL("src/specimens/", frontend).href;
  const app = [new URL("index.html", frontend), ...sources(new URL("src/", frontend)).filter(url => !url.href.startsWith(gallery))];
  assert.ok(app.length > 50);
  for (const url of app) {
    const text = readFileSync(url, "utf8");
    assert.ok(!/library\.(glb|record)/.test(text), `${url.pathname} names the library`);
    assert.ok(!/specimens/.test(text), `${url.pathname} reaches into the specimen gallery`);
  }
  // The production build has one entry, index.html: the build configuration names no other.
  assert.ok(!/specimens|rollupOptions|input/.test(readFileSync(new URL("vite.config.ts", frontend), "utf8")));
  assert.match(readFileSync(new URL("specimens.html", frontend), "utf8"), /src="\/src\/specimens\/main\.ts"/);
});

test("ART-03 the gallery shows every catalogue row, in a line that fits the Close stop", () => {
  const sets = specimenSets(rows);
  const shown = new Set(sets.flatMap(set => set.pieces.flatMap(piece => "node" in piece ? [piece.node] : [])));
  assert.deepEqual(rows.map(row => row.node).filter(node => !shown.has(node)), []);
  assert.equal(new Set(sets.map(set => set.id)).size, sets.length);
  const island = Array.from({ length: 64 }, (_, j) => j < 3 || j > 60 ? "~".repeat(64) : "~~~." + ",".repeat(56) + ".~~~");
  for (const set of sets) {
    const { standing, rows: ground, trees, half } = layPlot(set, island);
    // 1600 x 1000 at the Close stop shows 10.4 tiles across.
    assert.ok(2 * half <= 10.4, `${set.id} is ${2 * half} tiles long`);
    assert.equal(standing.length, set.pieces.length);
    assert.deepEqual(ground.map(row => row.length), island.map(row => row.length));
    assert.equal(ground.join("").split("F").length - 1, trees.length);
    for (const { piece, x, z } of standing) {
      const symbol = ground[Math.floor(z)][Math.floor(x)];
      assert.equal(symbol, piece.kind === "tree" ? "F" : set.terrain === "woods" ? "W" : ",", `${set.id} ${piece.label}`);
    }
  }
  const woods = sets.filter(set => set.terrain === "woods").map(set => set.id);
  assert.deepEqual(woods, ["deposit_deadwood", "deposit_vine_tangle"]);
});
