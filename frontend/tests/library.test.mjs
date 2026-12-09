import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { starterAssets } from "../src/render3d/entityRows.ts";
import { layPlot } from "../src/specimens/plot.ts";
import { specimenSets } from "../src/specimens/sets.ts";

const frontend = new URL("../", import.meta.url);
const [record] = JSON.parse(readFileSync(new URL("public/clay/library.record.json", frontend)));
const [posed] = JSON.parse(readFileSync(new URL("public/clay/poses.record.json", frontend)));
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

// starter-content-v0.1 §5.4: the structures, with the states the recorded world can show:
// the three words of `fire_state` with and without the one pot a fire holds, the site by
// its contents and work, and the shelter.
const structures = {
  campfire: ["burning", "burning_pot", "embers", "embers_pot", "out", "out_pot"],
  shelter_site: ["marked", "stocked", "worked", "nearly_done"],
  shelter: ["built", "occupied"],
};

test("ART-03 the catalogue covers the starter-v1 deposits and items in every state", () => {
  for (const row of rows) {
    assert.equal(row.pack, "starter-v1");
    assert.equal(row.file, record.file);
    assert.equal(row.script, record.script);
    assert.equal(row.licence, "project original");
  }
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  assert.deepEqual([...new Set(rows.map(row => row.group))], ["deposit", "item", "structure"]);
  const stored = rows.filter(row => row.group === "deposit");
  assert.deepEqual(Object.fromEntries(stored.map(row => [row.kind, row.holds])), deposits);
  for (const kind of Object.keys(deposits)) {
    assert.deepEqual(stored.filter(row => row.kind === kind).map(row => row.state), ["full", "partial", "empty"]);
  }
  const carried = rows.filter(row => row.group === "item");
  assert.deepEqual([...new Set(carried.map(row => row.archetype))], items);
  // Cord takes its material from its fibre, so it has a grass and a vine specimen.
  assert.deepEqual(carried.filter(row => row.archetype === "cord" && row.state === "ground").map(row => row.material),
    ["grass", "vine"]);
  for (const ground of carried.filter(row => row.state === "ground")) {
    assert.deepEqual(carried.filter(row => row.mesh === ground.node).map(row => row.state), ["pile", "carried"]);
  }
});

test("ART-04 the catalogue covers the starter-v1 structures in every state the world can record", () => {
  const built = rows.filter(row => row.group === "structure");
  assert.deepEqual(Object.fromEntries(Object.keys(structures).map(archetype =>
    [archetype, built.filter(row => row.archetype === archetype).map(row => row.state)])), structures);
  for (const row of built) assert.ok(row.when.length > 0, row.node);
  // A fire holds nothing or the one unfired pot; its state follows the fuel alone.
  for (const row of built.filter(row => row.archetype === "campfire")) {
    assert.equal(row.holds, row.state.endsWith("_pot") ? "unfired_pot" : undefined, row.node);
  }
  const fuel = state => built.find(row => row.node === "structure_campfire_" + state).when;
  assert.match(fuel("burning"), /^fuel\.ticks_left > 3$/);
  assert.match(fuel("embers"), /^1 <= fuel\.ticks_left <= 3$/);
  assert.match(fuel("out"), /^fuel\.ticks_left == 0/);
  // The site's stages are told by its contents and by work_done of work_required 24, without gaps.
  const site = Object.fromEntries(built.filter(row => row.archetype === "shelter_site").map(row => [row.state, row.when]));
  assert.deepEqual(site, { marked: "contents empty and work_done == 0", stocked: "contents not empty and work_done == 0",
    worked: "1 <= work_done <= 15", nearly_done: "16 <= work_done <= 23" });
  // The occupied shelter is the built one with places for one, two and three sleepers.
  const occupied = built.find(row => row.state === "occupied");
  assert.equal(occupied.mesh, "structure_shelter_built");
  assert.equal(occupied.slots, 3);
  const places = nodes.get(occupied.node).children.map(i => gltf.nodes[i].name).sort();
  assert.deepEqual(places, [1, 2, 3].flatMap(count => Array.from({ length: count }, (_, i) =>
    `${occupied.node}_${count}_slot_${i}`)).sort());
});

test("ART-03 every catalogue row matches the committed GLB, within the library budgets", () => {
  for (const row of rows) {
    const mesh = row.mesh ?? row.node, pieces = row.state === "pile" ? 3 : 1;
    const expected = Object.fromEntries([["close", ""], ["mid", "_mid"], ["map", "_map"]].map(([level, suffix]) =>
      [level, pieces * triangles(nodes.has(mesh + suffix) ? mesh + suffix : mesh)]));
    assert.deepEqual(row.triangles, expected, row.node);
    assert.ok(row.triangles.close / pieces <= (row.group === "item" ? 1500 : 6000), row.node);
    assert.ok(row.triangles.map < row.triangles.close, row.node);
    // A deposit or a structure has both distance copies; an item, like the apple, is drawn in full at Mid.
    assert.equal(nodes.has(mesh + "_mid"), row.group !== "item", row.node);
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
      // Tile units: a deposit or a campfire stays within its tile, an item within half of one.
      // The shelter is wider than its tile, so that a sleeper lies between its posts.
      const reach = Math.max(-min[0], max[0], -min[2], max[2]);
      const limit = node.name.startsWith("item_") ? 0.34 : node.name.startsWith("structure_shelter") ? 0.72 : 0.56;
      assert.ok(reach < limit, `${node.name} reaches ${reach}`);
    }
  }
});

function sources(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const url = new URL(entry.name + (entry.isDirectory() ? "/" : ""), dir);
    return entry.isDirectory() ? sources(url) : [url];
  });
}

test("FE-06 the library and the poses are loaded lazily, only for entities", () => {
  // Both files ship: `vite build` copies public/ whole into dist/.
  const shipped = sources(new URL("public/", frontend)).map(url => url.pathname.split("/").pop());
  for (const name of ["library.glb", "library.record.json", "poses.glb", "poses.record.json"]) assert.ok(shipped.includes(name), name);
  // One place in the app names them, and it names them only for a replay that has rows.
  const gallery = new URL("src/specimens/", frontend).href;
  const app = [new URL("index.html", frontend), ...sources(new URL("src/", frontend)).filter(url => !url.href.startsWith(gallery))];
  assert.ok(app.length > 50);
  const naming = app.filter(url => /"clay\/(library|poses)\./.test(readFileSync(url, "utf8")));
  assert.deepEqual(naming.map(url => url.pathname.split("/src/").pop()), ["render3d/entityRows.ts"]);
  const paths = { library: "clay/library.glb", catalogue: "clay/library.record.json", poses: "clay/poses.glb",
    stances: "clay/poses.record.json" };
  const frame = entities => ({ tick: 0, residents: [], ...(entities ? { entities } : {}) });
  // A display/0.2 file has no `entities`; a compat run at 0.3 has an empty list in every frame.
  assert.equal(starterAssets({ frames: [frame(), frame()] }), null);
  assert.equal(starterAssets({ frames: [frame([]), frame([])] }), null);
  assert.deepEqual(starterAssets({ frames: [frame([]), frame([{ id: "e:1" }])] }), paths);
  // The scene asks that one place and fetches nothing when it answers null.
  const watch = readFileSync(new URL("src/render3d/watch.ts", frontend), "utf8");
  assert.match(watch, /const paths = starterAssets\(bundle\);\s+if \(!paths\) return undefined;/);
  // The app still does not reach into the gallery, and the build has one entry, index.html.
  for (const url of app) assert.ok(!/specimens\//.test(readFileSync(url, "utf8")), `${url.pathname} reaches into the specimen gallery`);
  assert.ok(!/specimens|rollupOptions|input/.test(readFileSync(new URL("vite.config.ts", frontend), "utf8")));
  assert.match(readFileSync(new URL("specimens.html", frontend), "utf8"), /src="\/src\/specimens\/main\.ts"/);
});

test("ART-03 the gallery shows every catalogue row, in a line that fits the Close stop", () => {
  const sets = specimenSets(rows, posed.figures);
  const shown = new Set(sets.flatMap(set => set.pieces.flatMap(piece =>
    [..."node" in piece ? [piece.node] : [], ..."slots" in piece ? [piece.slots] : []])));
  assert.deepEqual(rows.map(row => row.node).filter(node => !shown.has(node)), []);
  // Every posed figure is on a sheet, holding each thing its verb gives it.
  assert.deepEqual(posed.figures.map(row => row.node).filter(node => !shown.has(node)), []);
  const held = new Set(sets.flatMap(set => set.pieces.flatMap(piece => piece.kind === "posed" ? piece.holds.map(hold => hold.node) : [])));
  assert.deepEqual(posed.figures.flatMap(row => row.holds.map(hold => hold.node)).filter(node => !held.has(node)), []);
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
