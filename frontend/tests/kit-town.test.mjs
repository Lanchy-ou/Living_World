import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { roofPlan, shellPlan } from "../src/kits/town/assembly.ts";
import { STREET_SEED, kitSets } from "../src/kits/town/sets.ts";
import { streetScene } from "../src/kits/town/street.ts";

const frontend = new URL("../", import.meta.url);
const read = path => readFileSync(new URL(path, frontend));
const rows = JSON.parse(read("specimens/clay/town.catalogue.json"));
const [record] = JSON.parse(read("specimens/clay/town.record.json"));
const row = node => rows.find(candidate => candidate.node === node);
function parse(data) {
  const length = data.readUInt32LE(12);
  const gltf = JSON.parse(data.subarray(20, 20 + length));
  return { gltf, bin: data.subarray(20 + length + 8), nodes: new Map(gltf.nodes.map(node => [node.name, node])) };
}
const file = read("specimens/clay/town.glb");
const town = parse(file);
const { gltf, nodes } = town;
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
// The footprints the card lists, 2 x 2 to 4 x 3: `w` along the ridge by `d` across it.
const footprints = [[2, 2], [3, 2], [4, 2], [3, 3], [4, 3]];
const storey = row("wall_stone").height, wall = 0.14;

// --- Geometry: a piece's triangles on the catalogue's axes (x right, y away from the front, z up).
function numbers(index) {
  const accessor = gltf.accessors[index], view = gltf.bufferViews[accessor.bufferView];
  const Type = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[accessor.componentType];
  const size = { SCALAR: 1, VEC3: 3 }[accessor.type];
  const start = (view.byteOffset ?? 0) + (accessor.byteOffset ?? 0);
  return new Type(town.bin.buffer, town.bin.byteOffset + start, accessor.count * size);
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
/** The triangles of placed pieces [node, x, y, z, turn], binned for rays along each axis. */
function assemble(placements) {
  const soup = [];
  for (const [node, x, y, z, turn] of placements) {
    const local = mesh(node), cos = Math.cos(turn * Math.PI / 180), sin = Math.sin(turn * Math.PI / 180);
    for (let i = 0; i < local.length; i += 3) {
      soup.push(x + local[i] * cos - local[i + 1] * sin, y + local[i] * sin + local[i + 1] * cos, z + local[i + 2]);
    }
  }
  return { soup, bins: new Map() };
}
const CELL = 0.25;
/** Where a ray along `axis` through (u, v) on the two other axes meets the pieces: sorted coordinates. */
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
/** Steps from `from` to `to`, and each given seam with a point just to either side of it. */
function samples(from, to, step, seams = []) {
  const out = [];
  for (let x = from; x <= to + 1e-9; x += step) out.push(x);
  for (const seam of seams) out.push(seam - 0.004, seam + 0.004);
  return out.filter(x => x >= from - 1e-9 && x <= to + 1e-9);
}

test("ART-06 the record keeps the five standard fields and the catalogue has one row per piece", () => {
  assert.deepEqual(Object.keys(record).sort(), ["file", "licence", "script", "sha256", "triangles"]);
  assert.equal(record.file, "town.glb");
  assert.equal(record.sha256, createHash("sha256").update(file).digest("hex"));
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  // Every mesh of the file is a catalogue piece at one of its three stops, and the reverse.
  const meshNodes = gltf.nodes.filter(node => "mesh" in node).map(node => node.name).sort();
  assert.deepEqual(meshNodes, rows.flatMap(row => stops.map(([, suffix]) => row.node + suffix)).sort());
  assert.equal(record.triangles, gltf.meshes.reduce((sum, mesh) =>
    sum + mesh.primitives.reduce((part, prim) => part + gltf.accessors[prim.indices].count / 3, 0), 0));
  for (const row of rows) {
    assert.ok(["module", "house", "street"].includes(row.group), row.node);
    assert.ok(row.material.length > 0 && row.part.length > 0, row.node);
    assert.equal(row.footprint.length, 2, row.node);
    assert.equal(typeof row.instancable, "boolean", row.node);
  }
});

test("ART-06 the kit holds every module, house and street piece the card lists", () => {
  const have = new Set(rows.map(row => row.node));
  const want = ["floor_earth", "chimney_stone", "steps_stone", "lean_to", "wall_timber_open"];
  for (const material of ["stone", "timber"]) {
    for (const kind of ["", "_door", "_window", "_shutters", "_upper", "_upper_window", "_corner", "_end", "_gable_s2", "_gable_s3"]) {
      want.push(`wall_${material}${kind}`);
    }
  }
  for (const roof of ["thatch", "tile"]) {
    for (const part of ["ridge", "ridge_end", "ridge_single", ...[2, 3].flatMap(s => [`slope_s${s}`, `gable_s${s}_l`, `gable_s${s}_r`, `corner_s${s}`])]) {
      want.push(`roof_${roof}_${part}`);
    }
  }
  want.push("well", "fence", "fence_gate", "wall_low", "stall", "handcart", "barrels", "crates", "bench", "lamp_post", "signpost",
    "road_paved", "road_paved_edge", "road_dirt", "road_dirt_edge");
  for (const node of want) assert.ok(have.has(node), node);
  const houses = rows.filter(row => row.group === "house");
  assert.ok(houses.length >= 3 && houses.length <= 4);
  // The houses differ in footprint, storeys, wall and roof material, and one has two storeys.
  assert.ok(new Set(houses.map(row => row.material)).size >= 3);
  assert.ok(houses.some(row => row.storeys === 2) && houses.some(row => row.roof === "hip"));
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
  for (const row of rows) {
    assert.ok(row.instancable, row.node);
    for (const [, suffix] of stops) assert.equal(primitives(row.node + suffix).length, 1);
  }
});

test("ART-06 a resident fits through every doorway and stands under a storey", () => {
  const residents = parse(read("public/clay/residents.glb"));
  const bodies = [...residents.nodes.keys()].filter(name => name.endsWith("-clay"));
  assert.ok(bodies.length >= 5);
  const width = Math.max(...bodies.map(name => { const [x] = box(residents, name); return x[1] - x[0]; }));
  const height = Math.max(...bodies.map(name => box(residents, name)[1][1]));
  const doors = rows.filter(row => row.part === "wall with door");
  assert.deepEqual(doors.map(row => row.node), ["wall_stone_door", "wall_timber_door"]);
  for (const door of doors) {
    assert.ok(door.opening[0] > width && door.opening[1] > height, door.node);
    assert.ok(door.opening[1] < door.height, door.node);
    // The doorway is really open: a ray through its middle meets nothing but the leaf, which
    // stands ajar inside the wall, and the step on the ground.
    const pieces = assemble([[door.node, 0, 0, 0, 0]]);
    for (const x of [-door.opening[0] / 2 + 0.03, 0.2]) {
      for (const z of [0.1, 0.6, door.opening[1] - 0.03]) assert.ok(cast(pieces, 1, x, z).every(y => y > 0.02), `${door.node} ${x} ${z}`);
    }
    // With the steps before it, a door still admits a resident.
    assert.ok(door.opening[1] - row("house_townhouse").doors[0][2] > height);
  }
  // A wall is one tile long and one storey high, whatever its material.
  const walls = rows.filter(row => row.stands === "edge" && row.part.startsWith("wall"));
  assert.equal(walls.length, 13);
  for (const piece of walls) {
    const [x, y] = box(town, piece.node);
    assert.ok(x[0] >= -0.56 && x[1] <= 0.5 + 1e-6, piece.node);
    assert.ok(Math.abs(y[1] - piece.height) < 1e-3, piece.node);
  }
});

test("ART-06 wall modules meet without gaps along a wall, whichever two stand side by side", () => {
  for (const material of ["stone", "timber"]) {
    const ground = ["", "_door", "_window", "_shutters", ...(material === "timber" ? ["_open"] : [])];
    for (const kinds of [ground, ["_upper", "_upper_window"]]) {
      for (const left of kinds) {
        for (const right of kinds) {
          const pieces = assemble([[`wall_${material}${left}`, -0.5, 0, 0, 0], [`wall_${material}${right}`, 0.5, 0, 0, 0]]);
          // Rays into the wall on both sides of the joint: each meets the wall's face.
          for (const x of [-0.006, -0.002, 0.002, 0.006]) {
            for (const z of samples(0.01, storey - 0.01, 0.01)) {
              const [first] = cast(pieces, 1, x, z);
              assert.ok(first !== undefined && first < 0.09, `wall_${material}: ${left || "plain"} | ${right || "plain"} at ${x}, ${z.toFixed(2)}`);
            }
          }
        }
      }
    }
  }
});

/** Rays into each side of an assembled building; `opening(node)` gives a wall's opening as [half width, low, high]. */
function wallGaps(placements, w, d, storeys, hip) {
  const pieces = assemble(placements.filter(([node]) => !node.startsWith("roof_") || !hip));
  const open = placements.filter(([node]) => /_door$|_open$/.test(node)).map(([node, x, y, z, turn]) => {
    const [width, height] = row(node).opening;
    return { x, y, turn, low: node.endsWith("_open") ? 0.6 : z, high: node.endsWith("_open") ? storey - 0.1 : z + height + 0.02, half: width / 2 + 0.05 };
  });
  const gaps = [];
  // Each side: its turn, the axis its rays run along, the way they run and the face's place.
  const sides = [[0, 1, 1, -d / 2, w], [90, 0, -1, w / 2, d], [180, 1, -1, d / 2, w], [270, 0, 1, -w / 2, d]];
  for (const [turn, axis, way, face, length] of sides) {
    const along = samples(-length / 2 + 0.003, length / 2 - 0.003, 0.05, Array.from({ length: length - 1 }, (_, i) => -length / 2 + i + 1));
    for (const s of along) {
      for (const z of samples(0.02, storeys * storey - 0.02, 0.1, Array.from({ length: storeys - 1 }, (_, i) => (i + 1) * storey))) {
        const [px, py] = axis === 1 ? [s, face] : [face, s];
        if (open.some(o => o.turn === turn && Math.hypot(o.x - px, o.y - py) < o.half && z > o.low && z < o.high)) continue;
        // Axis 1 rays are cast at (x, z); axis 0 rays at (y, z).
        const hits = cast(pieces, axis, s, z).map(at => (at - face) * way).sort((p, q) => p - q);
        if (!(hits.length > 0 && hits[0] < 0.09)) gaps.push(`side ${turn} at ${s.toFixed(3)}, ${z.toFixed(2)}`);
      }
    }
  }
  return gaps;
}

test("ART-06 walls close round every corner: each turn, each material, and a storey on a storey", () => {
  // Bare shells: plain walls and corners of one material, all four corner turns.
  for (const material of ["stone", "timber"]) {
    assert.deepEqual(wallGaps(shellPlan(rows, 2, 2, material, "thatch", true), 2, 2, 1, true), [], material);
  }
  // The houses, with their doors, windows, shop fronts, mixed storeys and lean-to.
  for (const house of rows.filter(row => row.group === "house")) {
    const [w, d] = house.footprint;
    assert.deepEqual(wallGaps(house.modules, w, d, house.storeys, true), [], house.node);
  }
  // A wall end is as deep as the wall and as high: it closes a wall's cut end.
  for (const material of ["stone", "timber"]) {
    const [, y, z] = box(town, `wall_${material}_end`);
    assert.ok(y[1] > storey - 1e-3 && z[0] <= -wall / 2 && z[1] >= wall / 2, material);
  }
});

test("ART-06 ART-07 roofs close over every listed footprint, in both materials, gabled and hipped", () => {
  for (const roof of ["thatch", "tile"]) {
    for (const [w, d] of footprints) {
      for (const hip of [false, true]) {
        const placements = shellPlan(rows, w, d, "stone", roof, hip);
        const cover = assemble(placements.filter(([node]) => node.startsWith("roof_")));
        // Rays straight down over the footprint and a little beyond its walls, with more of
        // them along the joints of the tiles, the ridge and the hips.
        const seams = [...Array.from({ length: w + 1 }, (_, i) => -w / 2 + i), 0];
        let open = 0, rays = 0;
        for (const x of samples(-w / 2 - 0.05, w / 2 + 0.05, 0.043, seams)) {
          for (const y of samples(-d / 2 - 0.05, d / 2 + 0.05, 0.043, [0, x + (w - d) / 2, -x - (w - d) / 2, x - (w - d) / 2, -x + (w - d) / 2])) {
            rays++;
            if (!cast(cover, 2, x, y).some(z => z > storey - 0.3)) open++;
          }
        }
        assert.ok(rays > 2000);
        assert.equal(open, 0, `${roof} ${w} x ${d} ${hip ? "hipped" : "gabled"}`);
        // Under a gabled roof the gable walls close the two ends up to the roof.
        if (!hip) {
          const shell = assemble(placements);
          for (const [face, way] of [[w / 2, -1], [-w / 2, 1]]) {
            for (const y of samples(-d / 2 + 0.01, d / 2 - 0.01, 0.05)) {
              for (const z of samples(storey + 0.01, storey + d / 2 - Math.abs(y) - 0.02, 0.05)) {
                const hits = cast(shell, 0, y, z).map(at => (at - face) * way).sort((p, q) => p - q);
                assert.ok(hits.length > 0 && hits[0] < 0.09, `${roof} ${w} x ${d} gable at ${y.toFixed(2)}, ${z.toFixed(2)}`);
              }
            }
          }
        }
      }
    }
  }
});

test("ART-06 the kit page assembles a roof by the rule the houses are built by", () => {
  const key = ([node, ...place]) => node + place.map(value => value.toFixed(4)).join();
  for (const house of rows.filter(row => row.group === "house")) {
    const [w, d] = house.footprint, roof = house.material.split("+").at(-1);
    const built = house.modules.filter(([node]) => node.startsWith("roof_")).map(key).sort();
    assert.deepEqual(roofPlan(rows, w, d, roof, house.storeys * storey, house.roof === "hip").map(key).sort(), built, house.node);
    // A house is made of catalogue modules and nothing else.
    for (const [node] of house.modules) assert.equal(row(node).group, "module", node);
  }
  // A hipped ridge of one tile is a single ridge, closed at both ends (ART-07).
  for (const roof of ["thatch", "tile"]) {
    for (const [w, d] of [[3, 2], [4, 3]]) {
      const ridges = roofPlan(rows, w, d, roof, storey, true).filter(([node]) => node.includes("_ridge"));
      assert.deepEqual(ridges.map(([node]) => node), [`roof_${roof}_ridge_single`], `${roof} ${w} x ${d}`);
    }
  }
});

test("ART-07 a resident stands under the whole lean-to, which stays under a storey and under the workshop's roof", () => {
  const residents = parse(read("public/clay/residents.glb"));
  const height = Math.max(...[...residents.nodes.keys()].filter(name => name.endsWith("-clay")).map(name => box(residents, name)[1][1]));
  const lean = assemble([["lean_to", 0, 0, 0, 0]]);
  // Rays up through the lean-to, from the wall (y = 0) out to its eave, between the braces
  // at its posts: every one meets the roof, and nothing over a resident's head is lower than it.
  const [length, depth] = row("lean_to").footprint;
  for (const x of samples(-length / 2 + 0.4, length / 2 - 0.4, 0.05)) {
    for (const y of samples(-depth - 0.09, -0.01, 0.02)) {
      const above = cast(lean, 2, x, y).filter(z => z > 0.4);
      assert.ok(above.length > 0 && above[0] > height + 0.04, `lean_to at ${x.toFixed(2)}, ${y.toFixed(2)}: ${above[0]}`);
    }
  }
  const [, , top] = box(town, "lean_to").map(([, max]) => max);
  assert.ok(top < storey - 0.08, `lean_to top ${top}`);
  // On the workshop the lean-to stays under the edge of the roof over the gable.
  const house = row("house_workshop");
  const [, px, py, , turn] = house.modules.find(([node]) => node === "lean_to");
  const roof = assemble(house.modules.filter(([node]) => node.startsWith("roof_")));
  const placed = assemble([["lean_to", px, py, 0, turn]]);
  const cos = Math.cos(turn * Math.PI / 180), sin = Math.sin(turn * Math.PI / 180);
  let under = 0;
  for (const lx of samples(-length / 2 - 0.06, length / 2 + 0.06, 0.02)) {
    for (const ly of samples(-depth - 0.1, 0, 0.02)) {
      const [x, y] = [px + lx * cos - ly * sin, py + lx * sin + ly * cos];
      const shed = cast(placed, 2, x, y), over = cast(roof, 2, x, y);
      if (shed.length === 0 || over.length === 0) continue;
      under++;
      assert.ok(over[0] > shed.at(-1) + 0.01, `workshop lean-to at ${lx.toFixed(2)}, ${ly.toFixed(2)}: ${shed.at(-1)} vs ${over[0]}`);
    }
  }
  assert.ok(under > 100);
});

test("ART-06 each house has its doorway on its footprint's edge, and its Map copy keeps its outline", () => {
  for (const house of rows.filter(row => row.group === "house")) {
    const door = nodes.get(house.node + "_door_0"), [w, d] = house.footprint;
    assert.ok(door, house.node);
    const [x, y, z] = door.translation;
    assert.ok(Math.abs(Math.abs(x) - w / 2) < 1e-6 || Math.abs(Math.abs(z) - d / 2) < 1e-6, house.node);
    assert.ok(Math.abs(x) <= w / 2 + 1e-6 && Math.abs(z) <= d / 2 + 1e-6, house.node);
    const [dx, dy, dz] = house.doors[0];
    assert.ok(Math.abs(dx - x) < 1e-5 && Math.abs(dy + z) < 1e-5 && Math.abs(dz - y) < 1e-5, house.node);
    // The far copy is as wide, as deep and as high as the house, and has a roof over it.
    const near = box(town, house.node), far = box(town, house.node + "_map");
    for (const axis of [0, 1, 2]) for (const end of [0, 1]) assert.ok(Math.abs(near[axis][end] - far[axis][end]) < 0.3, `${house.node} ${axis} ${end}`);
    const copy = assemble([[house.node + "_map", 0, 0, 0, 0]]);
    for (const [x0, y0] of [[0.1, 0.1], [-w / 4, -d / 4], [w / 4, d / 4]]) assert.ok(cast(copy, 2, x0, y0).some(top => top > house.storeys * storey), house.node);
  }
});

test("ART-06 the kit page shows every catalogue row", () => {
  const sets = kitSets(rows);
  const shown = new Set(sets.flatMap(set => set.pieces.flatMap(piece => "node" in piece ? [piece.node] : [])));
  assert.deepEqual([...shown].sort(), rows.map(row => row.node).sort());
  // A sheet's line of single pieces fits the Close stop, which shows about ten tiles across.
  for (const set of sets) assert.ok(set.pieces.filter(piece => piece.kind === "piece").length <= 6, set.id);
  assert.equal(new Set(sets.map(set => set.id)).size, sets.length);
  // Roofs are shown assembled over each listed footprint in both materials.
  const shells = sets.filter(set => set.id.startsWith("footprints_")).flatMap(set => set.pieces.map(piece => `${set.id.split("_")[1]} ${piece.label}`));
  for (const roof of ["thatch", "tile"]) for (const [w, d] of footprints) assert.ok(shells.includes(`${roof} ${w} x ${d}, gabled`));
});

test("ART-06 the street scene is the same for the same seed, and stands on its twelve tiles", () => {
  const scene = streetScene(rows, STREET_SEED);
  assert.deepEqual(streetScene(rows, STREET_SEED), scene);
  assert.equal(scene.size, 12);
  const others = [1, 2, 3, 4, 5].map(seed => JSON.stringify(streetScene(rows, seed)));
  assert.ok(new Set([JSON.stringify(scene), ...others]).size >= 5);
  for (const seed of [STREET_SEED, 1, 2, 3, 4, 5]) {
    const { placements, residents } = streetScene(rows, seed);
    const used = new Set(placements.map(([node]) => node));
    // Every house and every street piece of the kit stands in the scene.
    for (const piece of rows.filter(row => row.group !== "module")) assert.ok(used.has(piece.node), `${piece.node}, seed ${seed}`);
    for (const [node, x, y] of placements) {
      assert.ok(row(node), node);
      assert.ok(Math.abs(x) <= 6.5 && Math.abs(y) <= 6.5, `${node} at ${x}, ${y}`);
    }
    // Residents stand in the scene for scale, each one a different resident, one of them
    // on a doorstep: 0.3 tiles out of a house's doorway, looking out.
    assert.ok(residents.length >= 4);
    assert.equal(new Set(residents.map(resident => resident.asset)).size, residents.length);
    const doorsteps = placements.filter(([node]) => node.startsWith("house_")).map(([node, x, y, , turn]) => {
      const [dx, dy, dz, way] = row(node).doors[0], a = turn * Math.PI / 180, out = (way + turn) * Math.PI / 180;
      return [x + dx * Math.cos(a) - dy * Math.sin(a) + 0.3 * Math.sin(out), y + dx * Math.sin(a) + dy * Math.cos(a) - 0.3 * Math.cos(out), dz];
    });
    const [first] = residents;
    assert.ok(doorsteps.some(([x, y, z]) => Math.hypot(x - first.x, y - first.y, z - first.z) < 1e-6), `seed ${seed}`);
  }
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
  // The generated map page (MAP-01, dev-only) draws the kit too.
  for (const path of users) assert.ok(path.startsWith("src/kits/town/") || path.startsWith("src/kits/map/"), path);
  // No module names the folder of the dev-only files: the kit page's own HTML does.
  for (const path of sources.filter(path => path.startsWith("src/kits/town/"))) assert.ok(!/specimens/.test(read(path).toString()), path);
  assert.match(read("kits-town.html").toString(), /data-files="specimens\/clay\/"/);
  assert.ok(!read("index.html").toString().includes("kits"));
  assert.ok(!/kits|rollupOptions|input/.test(read("vite.config.ts").toString()));
  assert.ok(!existsSync(new URL("public/clay/town.glb", frontend)));
  if (existsSync(new URL("dist/", frontend))) {
    const built = readdirSync(new URL("dist/", frontend), { recursive: true }).map(String);
    assert.deepEqual(built.filter(name => /town|kits/.test(name)), []);
  }
});
