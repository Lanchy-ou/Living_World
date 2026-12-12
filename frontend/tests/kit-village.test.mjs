import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { groundOf as landformGround } from "../src/kits/biomes/layout.ts";
import { groundOf, riverCovers } from "../src/kits/village/ground.ts";
import { DEPTH, WIDTH, sceneSet, villageScene } from "../src/kits/village/layout.ts";
import { deckAt, kitSets } from "../src/kits/village/sets.ts";

const frontend = new URL("../", import.meta.url);
const read = path => readFileSync(new URL(path, frontend));
const rows = JSON.parse(read("specimens/clay/village.catalogue.json"));
const [record] = JSON.parse(read("specimens/clay/village.record.json"));
const townRows = JSON.parse(read("specimens/clay/town.catalogue.json"));
const land = JSON.parse(read("specimens/clay/biomes.catalogue.json"));
const kits = { village: rows, town: townRows, land };
const row = node => rows.find(candidate => candidate.node === node);
function parse(data) {
  const length = data.readUInt32LE(12);
  const gltf = JSON.parse(data.subarray(20, 20 + length));
  return { gltf, bin: data.subarray(20 + length + 8), nodes: new Map(gltf.nodes.map(node => [node.name, node])) };
}
const file = read("specimens/clay/village.glb");
const village = parse(file);
const { gltf, nodes } = village;
const primitives = name => gltf.meshes[nodes.get(name).mesh].primitives;
const triangles = name => primitives(name).reduce((sum, prim) => sum + gltf.accessors[prim.indices].count / 3, 0);
/** The box of a mesh node from its position accessors: [min, max] in glTF axes (Y up). */
function box(source, name) {
  const all = source.gltf.meshes[source.nodes.get(name).mesh].primitives
    .map(prim => source.gltf.accessors[prim.attributes.POSITION]);
  return [0, 1, 2].map(axis => [Math.min(...all.map(a => a.min[axis])), Math.max(...all.map(a => a.max[axis]))]);
}

// asset-expansion-plan-v0.1 §3: Close, Mid and Map triangles per piece, by the line a row names.
const budget = { module: [1500, 400, 60], house: [12000, 3000, 400], street: [1500, 400, 60] };
const stops = [["close", ""], ["mid", "_mid"], ["map", "_map"]];
// The footprints the card allows a workshop, 2 x 2 to 4 x 3: `w` along the ridge by `d` across it.
const footprints = [[2, 2], [3, 2], [4, 2], [3, 3], [4, 3]];

// The residents, for scale: the widest, deepest and tallest of them.
const residents = parse(read("public/clay/residents.glb"));
const bodies = [...residents.nodes.keys()].filter(name => name.endsWith("-clay"));
const size = axis => Math.max(...bodies.map(name => { const [low, high] = box(residents, name)[axis]; return high - low; }));
const resident = { width: size(0), depth: size(2), height: Math.max(...bodies.map(name => box(residents, name)[1][1])) };

// --- Geometry: a piece's triangles on the catalogue's axes (x right, y away from the front, z up).
function numbers(index) {
  const accessor = gltf.accessors[index], view = gltf.bufferViews[accessor.bufferView];
  const Type = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[accessor.componentType];
  const width = { SCALAR: 1, VEC3: 3 }[accessor.type];
  const start = (view.byteOffset ?? 0) + (accessor.byteOffset ?? 0);
  return new Type(village.bin.buffer, village.bin.byteOffset + start, accessor.count * width);
}
const meshes = new Map();
/** Triangles of a node as [x, y, z] corners, nine numbers each. */
function mesh(name) {
  if (!meshes.has(name)) {
    const out = [];
    for (const prim of primitives(name)) {
      const at = numbers(prim.attributes.POSITION), index = numbers(prim.indices);
      for (const i of index) out.push(at[3 * i], -at[3 * i + 2], at[3 * i + 1]);
    }
    meshes.set(name, out);
  }
  return meshes.get(name);
}
/** The triangles of one piece at the origin, binned for rays along each axis. */
const piece = name => ({ soup: mesh(name), bins: new Map() });
const CELL = 0.25;
/** Where a ray along `axis` through (u, v) on the two other axes meets the piece: sorted coordinates. */
function cast(pieces, axis, u, v) {
  const [a, b] = [0, 1, 2].filter(other => other !== axis), { soup } = pieces;
  if (!pieces.bins.has(axis)) {
    const bins = new Map();
    for (let t = 0; t < soup.length; t += 9) {
      const us = [soup[t + a], soup[t + 3 + a], soup[t + 6 + a]], vs = [soup[t + b], soup[t + 3 + b], soup[t + 6 + b]];
      for (let i = Math.floor(Math.min(...us) / CELL); i <= Math.floor(Math.max(...us) / CELL); i++) {
        for (let j = Math.floor(Math.min(...vs) / CELL); j <= Math.floor(Math.max(...vs) / CELL); j++) {
          const key = `${i},${j}`;
          if (!bins.has(key)) bins.set(key, []);
          bins.get(key).push(t);
        }
      }
    }
    pieces.bins.set(axis, bins);
  }
  const hits = [];
  for (const t of pieces.bins.get(axis).get(`${Math.floor(u / CELL)},${Math.floor(v / CELL)}`) ?? []) {
    const [u0, v0, u1, v1, u2, v2] = [soup[t + a], soup[t + b], soup[t + 3 + a], soup[t + 3 + b], soup[t + 6 + a], soup[t + 6 + b]];
    const area = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0);
    if (Math.abs(area) < 1e-12) continue;
    const s = ((u - u0) * (v2 - v0) - (u2 - u0) * (v - v0)) / area, r = ((u1 - u0) * (v - v0) - (u - u0) * (v1 - v0)) / area;
    if (s < -1e-9 || r < -1e-9 || s + r > 1 + 1e-9) continue;
    hits.push(soup[t + axis] + s * (soup[t + 3 + axis] - soup[t + axis]) + r * (soup[t + 6 + axis] - soup[t + axis]));
  }
  return hits.sort((p, q) => p - q);
}
/** Steps from `from` to `to`. */
function samples(from, to, step) {
  const out = [];
  for (let x = from; x <= to + 1e-9; x += step) out.push(x);
  return out;
}

test("ART-09 the record keeps the five standard fields and matches the built file and its catalogue", () => {
  assert.deepEqual(Object.keys(record).sort(), ["file", "licence", "script", "sha256", "triangles"]);
  assert.equal(record.file, "village.glb");
  assert.equal(record.script, "tools/blender/village/build.py");
  assert.equal(record.sha256, createHash("sha256").update(file).digest("hex"));
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  // Every mesh of the file is a catalogue piece at one of its three stops, and the reverse;
  // the other nodes are the buildings' doorways.
  const meshNodes = gltf.nodes.filter(node => "mesh" in node).map(node => node.name).sort();
  assert.deepEqual(meshNodes, rows.flatMap(row => stops.map(([, suffix]) => row.node + suffix)).sort());
  const empties = gltf.nodes.filter(node => !("mesh" in node)).map(node => node.name).sort();
  assert.deepEqual(empties, rows.filter(row => row.group === "house").flatMap(row => row.doors.map((_, i) => `${row.node}_door_${i}`)).sort());
  assert.equal(record.triangles, gltf.meshes.reduce((sum, mesh) =>
    sum + mesh.primitives.reduce((part, prim) => part + gltf.accessors[prim.indices].count / 3, 0), 0));
  for (const row of rows) {
    assert.ok(["module", "house", "crossing", "street"].includes(row.group), row.node);
    assert.ok(row.material.length > 0 && row.part.length > 0, row.node);
    assert.equal(row.footprint.length, 2, row.node);
    assert.equal(typeof row.instancable, "boolean", row.node);
  }
  // A doorway's node is where the catalogue puts it.
  for (const house of rows.filter(row => row.group === "house")) {
    house.doors.forEach(([x, y, z], i) => {
      const [nx, ny, nz] = nodes.get(`${house.node}_door_${i}`).translation;
      assert.ok(Math.abs(nx - x) < 1e-5 && Math.abs(nz + y) < 1e-5 && Math.abs(ny - z) < 1e-5, `${house.node} door ${i}`);
    });
  }
});

test("ART-09 the kit holds every crossing, workshop, the inn and the market set the card lists", () => {
  const have = new Set(rows.map(row => row.node));
  const want = ["ford", "house_smithy", "house_carpenter", "house_mill", "house_barn", "house_inn", "house_market_hall",
    "stall_produce", "trough", "notice_board", "market_cross", "forge", "anvil", "quench_trough", "sawhorse", "timber_stack",
    "mill_wheel", "inn_sign"];
  for (const material of ["timber", "stone"]) for (const span of [1, 2, 3]) want.push(`crossing_${material}_s${span}`);
  for (const node of want) assert.ok(have.has(node), node);
  // Crossings: each says its span, and a bridge is assembled from its material's modules, one
  // deck or arch over each water tile, between an end on each bank.
  for (const crossing of rows.filter(row => row.group === "crossing")) {
    assert.ok([1, 2, 3].includes(crossing.span), crossing.node);
    assert.deepEqual(crossing.footprint, [crossing.span + 2, 1], crossing.node);
    if (crossing.node === "ford") continue;
    const material = crossing.node.split("_")[1], over = material === "timber" ? "deck" : "arch";
    assert.equal(crossing.modules.filter(([node]) => node === `bridge_${material}_${over}`).length, crossing.span, crossing.node);
    assert.equal(crossing.modules.filter(([node]) => node === `bridge_${material}_end`).length, 2, crossing.node);
    for (const [node] of crossing.modules) assert.equal(row(node).group, "module", node);
  }
  // The workshops are whole buildings of whole tiles, 2 x 2 to 4 x 3; the inn has two storeys;
  // the market hall stands open on posts, about 3 x 2.
  for (const node of ["house_smithy", "house_carpenter", "house_mill", "house_barn"]) {
    assert.ok(footprints.some(([w, d]) => w === row(node).footprint[0] && d === row(node).footprint[1]), node);
  }
  assert.equal(row("house_inn").storeys, 2);
  assert.deepEqual(row("house_market_hall").footprint, [3, 2]);
  assert.ok(row("house_market_hall").modules.every(([node]) => !node.startsWith("wall_")));
  // The mill's wheel turns in its yard, which is river water.
  assert.ok(row("house_mill").river && row("house_mill").yard === 1);
  assert.ok(row("house_mill").modules.some(([node]) => node === "mill_wheel"));
  // Buildings are made of modules of either kit and nothing else.
  const town = new Set(townRows.filter(row => row.group !== "house").map(row => row.node));
  for (const house of rows.filter(row => row.group === "house")) {
    for (const [node] of house.modules) assert.ok(row(node)?.group === "module" || town.has(node), `${house.node}: ${node}`);
  }
});

test("ART-09 every catalogue row keeps the plan's budget at Close, Mid and Map", () => {
  for (const row of rows) {
    assert.ok(row.budget in budget, row.node);
    stops.forEach(([stop, suffix], i) => {
      assert.equal(row.triangles[stop], triangles(row.node + suffix), `${row.node} ${stop}`);
      assert.ok(row.triangles[stop] <= budget[row.budget][i], `${row.node} ${stop}: ${row.triangles[stop]}`);
    });
    assert.ok(row.triangles.map <= row.triangles.mid && row.triangles.mid <= row.triangles.close, row.node);
  }
  // Each group is held to its line: modules and street pieces to theirs, buildings to the
  // assembled-building line, a bridge (assembled) to that line and the ford (one piece) to the street line.
  for (const row of rows) {
    const line = row.group === "crossing" ? (row.modules.length ? "house" : "street") : row.group;
    assert.equal(row.budget, line, row.node);
  }
});

test("ART-09 identical pieces share one mesh and one material", () => {
  assert.equal(gltf.materials.length, 1);
  for (const row of rows) {
    assert.ok(row.instancable, row.node);
    for (const [, suffix] of stops) assert.equal(primitives(row.node + suffix).length, 1, row.node + suffix);
  }
});

test("ART-09 a resident stands in every doorway without clipping, and the doorway is open", () => {
  assert.ok(bodies.length >= 5);
  for (const house of rows.filter(row => row.group === "house")) {
    const building = piece(house.node);
    assert.ok(house.doors.length > 0, house.node);
    for (const [x, y, z, turn] of house.doors) {
      const a = turn * Math.PI / 180, out = [Math.sin(a), -Math.cos(a)], along = [Math.cos(a), Math.sin(a)];
      const at = (s, q) => [x + s * along[0] + q * out[0], y + s * along[1] + q * out[1]];
      const name = `${house.node} door at ${x}, ${y}`;
      // On the doorstep, 0.3 out: nothing of the building within the resident's body, over
      // the step a door may have before it.
      for (const s of samples(-resident.width / 2, resident.width / 2, 0.05)) {
        for (const q of samples(0.3 - resident.depth / 2, 0.3 + resident.depth / 2, 0.05)) {
          const [px, py] = at(s, q);
          const inside = cast(building, 2, px, py).filter(h => h > z + 0.08 && h < z + resident.height);
          assert.deepEqual(inside, [], `${name}: body at ${s.toFixed(2)}, ${q.toFixed(2)}`);
        }
      }
      // Into the doorway from the doorstep: nothing across the opening, a resident's width
      // wide, from the doorstep into the wall's thickness, where a door stands ajar behind it.
      const axis = turn % 180 === 0 ? 1 : 0;
      for (const s of samples(-resident.width / 2, resident.width / 2, 0.05)) {
        for (const h of samples(z + 0.1, z + resident.height, 0.05)) {
          const [px, py] = at(s, 0);
          // How far out of the wall's face each hit is, along the way out.
          const hits = axis === 1 ? cast(building, 1, px, h).map(p => (p - y) * out[1]) : cast(building, 0, py, h).map(p => (p - x) * out[0]);
          const across = hits.filter(q => q > -0.05 && q < 0.45);
          assert.deepEqual(across, [], `${name}: opening at ${s.toFixed(2)}, ${h.toFixed(2)}`);
        }
      }
    }
  }
  // Every opening module is wider and taller than a resident.
  for (const wall of rows.filter(row => row.opening)) {
    const [x0, x1, z0, z1] = wall.opening;
    assert.ok(x1 - x0 > resident.width + 0.05 && z1 - z0 > resident.height + 0.1, wall.node);
  }
});

test("ART-09 a resident walks the whole deck of every bridge and over the ford's stones", () => {
  for (const crossing of rows.filter(row => row.group === "crossing")) {
    const pieces = piece(crossing.node), line = crossing.deck;
    if (crossing.node === "ford") {
      // A stone is a stride's foothold, not a deck: its width is the narrowest stone's.
      assert.ok(crossing.width > 0.2);
      // Each stone stands where the line steps, its top at the step's height.
      for (const [x, z] of line.slice(1, -1)) {
        assert.ok(cast(pieces, 2, x, 0).some(h => Math.abs(h - z) < 0.03), `ford at ${x}`);
      }
      continue;
    }
    assert.ok(crossing.width > resident.width + 0.1, crossing.node);
    for (const x of samples(line[0][0] + 0.02, line.at(-1)[0] - 0.02, 0.02)) {
      const floor = deckAt(crossing, x);
      for (const y of [-resident.width / 2, 0, resident.width / 2]) {
        const hits = cast(pieces, 2, x, y);
        // The deck is under the foot wherever the line leaves the bank's ground...
        // (its boards may lie a little proud of the line)...
        if (floor > 0.03) assert.ok(hits.some(h => h > floor - 0.06 && h < floor + 0.05), `${crossing.node} deck at ${x.toFixed(2)}, ${y}`);
        // ...and nothing stands over it within a resident's height.
        assert.deepEqual(hits.filter(h => h > floor + 0.05 && h < floor + resident.height), [],
          `${crossing.node} over the deck at ${x.toFixed(2)}, ${y}`);
      }
    }
  }
});

test("ART-09 the ground under the kit is the landform kit's own rule", () => {
  // The village board on a field, as the kit page lays it, and a crossing board of each span.
  const field = { width: 30, depth: 24 }, origin = { x: 15, z: 12 };
  const boards = [villageScene(kits, 9), ...kitSets(kits).flatMap(set => set.pieces.filter(p => p.kind === "board").map(p => p.board))];
  for (const board of boards) {
    const wet = new Set();
    for (const [x0, y0, x1, y1] of board.water) {
      for (let u = x0; u < x1; u++) for (let v = y0; v < y1; v++) wet.add(`${origin.x + u},${origin.z - v - 1}`);
    }
    const covers = riverCovers(field.width, field.depth, (x, z) => wet.has(`${x},${z}`));
    const theirs = landformGround(covers, 5, land);
    assert.equal(theirs.undrawn, 0);
    assert.deepEqual(groundOf(covers, 5, land), theirs.pieces.map(({ node, x, z, turn }) => ({ node, x, z, quarters: turn })));
  }
});

test("ART-09 the kit page shows every catalogue row", () => {
  const sets = [sceneSet(kits, 9), ...kitSets(kits)];
  const shown = new Set(sets.flatMap(set => set.pieces.flatMap(piece => {
    if (piece.kind === "piece" || piece.kind === "house") return [piece.node];
    if (piece.kind === "board") return piece.board.pieces.filter(item => item.kit === "village").map(item => item.node);
    return [];
  })));
  assert.deepEqual([...shown].sort(), rows.map(row => row.node).sort());
  assert.equal(new Set(sets.map(set => set.id)).size, sets.length);
  for (const set of sets) assert.ok(set.pieces.filter(piece => piece.kind === "piece").length <= 6, set.id);
});

test("ART-09 the village scene is the same for the same seed and reads as one town with round 1", () => {
  const scene = villageScene(kits, 9);
  assert.deepEqual(villageScene(kits, 9), scene);
  assert.ok(new Set([1, 2, 3, 4, 5, 6].map(seed => JSON.stringify(villageScene(kits, seed)))).size >= 3);
  for (const seed of [9, 1, 2, 3, 4, 5]) {
    const { pieces, residents: people, water } = villageScene(kits, seed);
    const wet = (x, y) => water.some(([x0, y0, x1, y1]) => x >= x0 && x < x1 && y >= y0 && y < y1);
    const rowOf = item => (item.kit === "town" ? townRows : rows).find(candidate => candidate.node === item.node);
    for (const item of pieces) {
      assert.ok(rowOf(item), item.node);
      assert.ok(Math.abs(item.x) <= WIDTH / 2 && Math.abs(item.y) <= DEPTH / 2, `${item.node} at ${item.x}, ${item.y}`);
    }
    const used = new Set(pieces.map(item => item.node));
    // Both bridges and the ford cross the river; every workshop, the inn and the market set stand in it.
    for (const node of ["house_smithy", "house_mill", "house_inn", "house_market_hall", "house_barn", "house_carpenter",
      "stall_produce", "trough", "notice_board", "market_cross", "ford"]) assert.ok(used.has(node), `${node}, seed ${seed}`);
    assert.ok([...used].some(node => node.startsWith("crossing_timber_")) && [...used].some(node => node.startsWith("crossing_stone_")));
    // Round 1 houses stand round them.
    assert.ok(pieces.filter(item => item.kit === "town" && item.node.startsWith("house_")).length >= 2);
    // Buildings stand on whole tiles, inside the scene, and on no other building or crossing.
    const lots = pieces.filter(item => rowOf(item).group === "house" || rowOf(item).group === "crossing").map(item => {
      const [w, d] = item.turn % 180 ? [...rowOf(item).footprint].reverse() : rowOf(item).footprint;
      return { item, x0: item.x - w / 2, y0: item.y - d / 2, x1: item.x + w / 2, y1: item.y + d / 2 };
    });
    for (const lot of lots) {
      for (const v of [lot.x0, lot.y0]) assert.ok(Math.abs(v - Math.round(v)) < 1e-9, lot.item.node);
      assert.ok(lot.x0 >= -WIDTH / 2 && lot.x1 <= WIDTH / 2 && lot.y0 >= -DEPTH / 2 && lot.y1 <= DEPTH / 2, lot.item.node);
      for (const other of lots) {
        if (other === lot) continue;
        assert.ok(lot.x1 <= other.x0 || other.x1 <= lot.x0 || lot.y1 <= other.y0 || other.y1 <= lot.y0, `${lot.item.node} | ${other.item.node}`);
      }
      // A crossing spans water and lands on dry banks; a building stands on dry land but for
      // a yard that is river water.
      const crossing = rowOf(lot.item);
      if (crossing.group === "crossing") {
        for (let i = lot.x0; i < lot.x1; i++) {
          const water = i > lot.x0 && i < lot.x1 - 1;
          assert.equal(wet(i, lot.y0), water, `${lot.item.node} tile ${i}`);
        }
      } else {
        const yard = lot.item.kit === "village" && crossing.river ? crossing.yard : 0;
        for (let i = lot.x0; i < lot.x1; i++) for (let j = lot.y0; j < lot.y1; j++) assert.equal(wet(i, j), i >= lot.x1 - yard, `${lot.item.node} ${i}, ${j}`);
      }
    }
    // The smithy and the mill stand by the water; the inn and the market hall on the square.
    const near = (lot, reach) => { for (let i = lot.x0 - reach; i < lot.x1 + reach; i++) for (let j = lot.y0 - reach; j < lot.y1 + reach; j++) if (wet(i, j)) return true; return false; };
    const lot = node => lots.find(candidate => candidate.item.node === node);
    assert.ok(near(lot("house_smithy"), 2) && near(lot("house_mill"), 0));
    const paved = pieces.filter(item => item.node === "road_paved");
    for (const node of ["house_inn", "house_market_hall"]) {
      const { x0, y0, x1, y1 } = lot(node);
      assert.ok(paved.some(({ x, y }) => x > x0 && x < x1 && Math.abs(y - (y0 - 0.5)) < 1e-9 || x > x0 && x < x1 && Math.abs(y - (y1 + 0.5)) < 1e-9
        || y > y0 && y < y1 && Math.abs(x - (x0 - 0.5)) < 1e-9 || y > y0 && y < y1 && Math.abs(x - (x1 + 0.5)) < 1e-9), `${node}, seed ${seed}`);
    }
    // Residents for scale, each a different one; one of them crosses a bridge on its deck.
    assert.ok(people.length >= 4);
    assert.equal(new Set(people.map(person => person.asset)).size, people.length);
    const onBridge = people.some(person => lots.some(({ item, y0, y1 }) => item.node.startsWith("crossing_") && person.y > y0 && person.y < y1
      && wet(Math.floor(person.x), Math.floor(person.y)) && Math.abs(person.z - deckAt(rowOf(item), person.x - item.x)) < 1e-9));
    assert.ok(onBridge, `seed ${seed}`);
  }
});

test("ART-09 town.glb and every other committed file of the kits are unchanged", () => {
  // town.glb as round 1 left it (ART-06, ART-07).
  const town = read("specimens/clay/town.glb");
  assert.equal(createHash("sha256").update(town).digest("hex"), "46eb724622da850824749c332e9a0eb05067577cef25fc5cf1b536466c39d0c7");
  // Every other GLB still matches its own record.
  for (const folder of ["specimens/clay/", "public/clay/"]) {
    for (const name of readdirSync(new URL(folder, frontend)).filter(name => name.endsWith(".glb"))) {
      const [own] = JSON.parse(read(folder + name.replace(".glb", ".record.json")));
      assert.equal(own.sha256, createHash("sha256").update(read(folder + name)).digest("hex"), folder + name);
    }
  }
});

test("ART-09 only development pages read the village kit, and production leaves it out", () => {
  const sources = [];
  const walk = dir => {
    for (const entry of readdirSync(new URL(dir, frontend), { withFileTypes: true })) {
      if (entry.isDirectory()) walk(`${dir}${entry.name}/`);
      else sources.push(dir + entry.name);
    }
  };
  walk("src/");
  const users = sources.filter(path => /village\.(glb|catalogue|record)|kits\/village|kits-village/.test(read(path).toString()));
  for (const path of users) assert.ok(path.startsWith("src/kits/village/"), path);
  // No module names the folder of the dev-only files: the page's HTML does.
  for (const path of sources.filter(path => path.startsWith("src/kits/village/"))) assert.ok(!/specimens/.test(read(path).toString()), path);
  const page = read("kits-village.html").toString();
  assert.match(page, /data-files="specimens\/clay\/"/);
  assert.match(page, /data-village="village"/);
  assert.match(read("kits-cove.html").toString(), /data-harbour="village"/);
  assert.ok(!read("index.html").toString().includes("kits"));
  assert.ok(!/kits|rollupOptions|input/.test(read("vite.config.ts").toString()));
  assert.ok(!existsSync(new URL("public/clay/village.glb", frontend)));
  if (existsSync(new URL("dist/", frontend))) {
    const built = readdirSync(new URL("dist/", frontend), { recursive: true }).map(String);
    assert.deepEqual(built.filter(name => /village|kits/.test(name)), []);
  }
});

// VIS-07. Rotate the exported triangle soup and its placement together. On the
// catalogue axes the deck runs along x and the foot of the piece is z = 0.
function quarter(x, y, turn) {
  return [[x, y], [-y, x], [-x, -y], [y, -x]][turn];
}

function rotated(node, turn, dx = 0, dy = 0) {
  const src = mesh(node), soup = [];
  for (let i = 0; i < src.length; i += 3) {
    soup.push(...quarter(src[i] + dx, src[i + 1] + dy, turn), src[i + 2]);
  }
  return { soup, bins: new Map() };
}

const board = id => kitSets(kits).find(set => set.id === id).pieces[0].board;

test("VIS-07 both street pieces sit on their 2 x 1 footprints at all stops and turns", () => {
  for (const name of ["quay_pier", "net_rack"]) {
    const entry = row(name);
    assert.equal(entry.group, "street");
    assert.equal(entry.instancable, true);
    assert.deepEqual(entry.footprint, [2, 1]);
    assert.deepEqual(Object.keys(entry).sort(),
      ["budget", "footprint", "group", "instancable", "material", "node", "part", "stands", "triangles"]);
    for (const [, suffix] of stops) {
      const node = name + suffix;
      const [{ attributes, material }] = primitives(node);
      assert.equal(material, 0);
      for (const channel of ["COLOR_0", "_GLAZE"]) {
        assert.equal(gltf.accessors[attributes[channel]].count, gltf.accessors[attributes.POSITION].count, node);
      }
      const glaze = numbers(attributes._GLAZE);
      if (!suffix) assert.ok(glaze.some(value => value > 0), node);
      for (let turn = 0; turn < 4; turn++) {
        const { soup } = rotated(node, turn), [w, d] = turn % 2 ? [1, 2] : [2, 1];
        const feet = new Set();
        for (let i = 0; i < soup.length; i += 3) {
          const x = soup[i], y = soup[i + 1], z = soup[i + 2];
          assert.ok(Math.abs(x) <= w / 2 && Math.abs(y) <= d / 2 && z >= 0, node);
          if (z === 0) feet.add(`${Math.sign(x)},${Math.sign(y)}`);
        }
        assert.equal(feet.size, 4, node);
      }
    }
  }
});

test("VIS-07 both sides of the join have a continuous, matching deck profile at every turn", () => {
  const [a, b] = board("quay").pieces.filter(item => item.node === "quay_pier");
  assert.equal(b.x - a.x, row(a.node).footprint[0]);
  assert.deepEqual([a.y, a.z, a.turn], [b.y, b.z, b.turn]);
  for (const [, suffix] of stops) for (let turn = 0; turn < 4; turn++) {
    const node = a.node + suffix;
    const left = rotated(node, turn, a.x, a.y), right = rotated(node, turn, b.x, b.y);
    for (const y of samples(-0.44, 0.44, 0.02)) {
      const [u, v] = quarter((a.x + b.x) / 2, a.y + y, turn);
      const l = cast(left, 2, u, v).at(-1), r = cast(right, 2, u, v).at(-1);
      assert.ok(l > 0.2 && Math.abs(l - r) < 1e-6, `${node} turn ${turn}, y ${y}`);
    }
  }
});

test("VIS-07 the hanging hem stays visible beside Hana, including the Map copy", () => {
  const { pieces, residents: [hana] } = board("quay");
  const rack = pieces.find(item => item.node === "net_rack");
  assert.equal(hana.asset, "hana");
  const [bodyX, bodyY, bodyZ] = box(residents, "hana-clay");
  const radius = Math.hypot(...[bodyX, bodyZ].map(([lo, hi]) => Math.max(-lo, hi)));
  for (const [, suffix] of stops) {
    const node = rack.node + suffix, [x, z] = box(village, node);
    assert.ok(rack.x + x[1] < hana.x - radius && z[1] > bodyY[1], node);
    const points = mesh(node);
    const hem = (lo, hi) => {
      const heights = [];
      for (let i = 0; i < points.length; i += 3) {
        if (lo <= points[i] && points[i] <= hi) heights.push(points[i + 2]);
      }
      assert.ok(heights.length > 0, node);
      return Math.min(...heights);
    };
    const middle = hem(-0.2, 0.2);
    assert.ok(middle > 0 && middle + 0.15 < Math.min(hem(-0.7, -0.48), hem(0.48, 0.7)), node);
  }
});

test("VIS-07 Float line repeats deterministically outside the existing market and crossing sheets", () => {
  const fresh = new Set(["net_rack", "quay_pier"]);
  const previous = { ...kits, village: rows.filter(entry => !fresh.has(entry.node)) };
  const previousSets = input => kitSets(input).filter(set => !["quay", "quay_repeat"].includes(set.id));
  assert.deepEqual(previousSets(kits), previousSets(previous));
  for (const seed of [1, 9]) assert.deepEqual(sceneSet(kits, seed), sceneSet(previous, seed));
  assert.deepEqual(board("quay"), board("quay"));
  const repeat = board("quay_repeat"), occupied = new Set();
  assert.deepEqual(repeat, board("quay_repeat"));
  for (const name of fresh) assert.equal(repeat.pieces.filter(item => item.node === name).length, 24);
  for (const { x, y, node, z } of repeat.pieces) {
    assert.equal(z, land.covers.find(c => c.cover === (node === "net_rack" ? "grass" : "water")).level);
    for (const tile of [x - 1, x]) occupied.add(`${tile},${y - 0.5}`);
  }
  assert.equal(occupied.size, 12 * 8);
});

const harbour = ["harbour_beacon", "shore_cottage", "beached_hull"];
const harbourParts = ["beacon_foot", "beacon_entry", "beacon_shaft", "beacon_gallery", "beacon_lantern", "beacon_cap",
  "wall_board_window", "wall_board_gable_s2", "roof_slate_slope_s2", "roof_slate_gable_s2_l", "roof_slate_gable_s2_r"];

test("VIS-10A the harbour adds two assembled buildings and a static shell, all grounded at every distance", () => {
  const [tower, cottage, shell] = harbour.map(row);
  assert.deepEqual([tower, cottage, shell].map(part => part.footprint), [[2, 2], [3, 2], [2, 1]]);
  assert.deepEqual([tower, cottage, shell].map(part => part.group), ["house", "house", "street"]);
  assert.deepEqual(tower.doors, [[0, -0.9, 0, 0]]);
  assert.deepEqual(cottage.doors, [[0, -1, 0, 0]]);
  assert.deepEqual(Object.keys(shell).sort(),
    ["budget", "footprint", "group", "instancable", "material", "node", "part", "stands", "triangles"]);
  const used = new Set([...tower.modules, ...cottage.modules].map(([name]) => name));
  for (const part of harbourParts) {
    assert.equal(row(part).group, "module");
    assert.ok(used.has(part), part);
  }
  for (const name of [...harbour, ...harbourParts]) {
    for (const [, suffix] of stops) {
      const node = name + suffix;
      const [{ attributes, material }] = primitives(node);
      assert.equal(material, 0);
      for (const channel of ["_GLAZE", "COLOR_0"]) {
        assert.equal(gltf.accessors[attributes[channel]].count, gltf.accessors[attributes.POSITION].count, node);
      }
      assert.equal(box(village, node)[1][0], 0, node);
    }
  }
});

test("VIS-10A the lighthouse keeps two distinct red bands and warm lantern panes after simplification", () => {
  for (const [, suffix] of stops) {
    const node = "harbour_beacon" + suffix;
    const [{ attributes }] = primitives(node);
    const xyz = numbers(attributes.POSITION), pigment = numbers(attributes.COLOR_0);
    // Check both flanks. A red lintel alone cannot stand in for the painted tower.
    for (const side of [-1, 1]) {
      const red = [], amber = [];
      for (let i = 0; i < xyz.length; i += 3) {
        const x = side * xyz[i], h = xyz[i + 1];
        const r = pigment[i], g = pigment[i + 1], b = pigment[i + 2];
        if (x > 0.56 && r > 0.4 && r > 4 * g && r > 4 * b) red.push(h);
        if (x > 0.25 && h > 2.88 && h < 3.52 && r > 0.45 && g > 0.15 && g > 1.5 * b) amber.push(h);
      }
      assert.ok(red.some(h => h > 0.42 && h < 1), node);
      assert.ok(red.some(h => h > 1.75 && h < 2.24), node);
      assert.ok(!red.some(h => h > 1.02 && h < 1.7), node);
      assert.ok(amber.some(h => h > 3), node);
    }
  }
});

test("VIS-10A the beached hull keeps its open well below both sides and its raised prow", () => {
  for (const [, suffix] of stops) {
    const node = "beached_hull" + suffix;
    const [along, , across] = box(village, node);
    assert.ok(along[0] >= -1 && along[1] <= 1 && across[0] >= -0.5 && across[1] <= 0.5);
    const shape = piece(node);
    const top = (x, y) => cast(shape, 2, x, y).at(-1);
    const well = top(0.012, 0);
    assert.ok(well < 0.16, node);
    for (const y of [-0.35, 0.35]) assert.ok(top(0.012, y) > well + 0.1, node);
    assert.ok(top(0.89, 0) > well + 0.18, node);
  }
});

test("VIS-10A harbour sheets leave the seeded village and Float line layouts unchanged", () => {
  const additions = new Set([...harbour, ...harbourParts]);
  const prior = { ...kits, village: rows.filter(item => !additions.has(item.node)) };
  const current = kitSets(kits), original = kitSets(prior);
  for (const sheet of original.filter(set => set.id !== "harbour")) {
    assert.deepEqual(current.find(set => set.id === sheet.id), sheet);
  }
  assert.deepEqual(board("harbour").pieces.map(item => item.node), harbour);
  assert.deepEqual(board("harbour"), board("harbour"));
  for (const seed of [1, 9]) assert.deepEqual(sceneSet(kits, seed), sceneSet(prior, seed));
});
