import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { CELLS, joinerLook, sheetOf } from "../src/kits/map/joiner.ts";
import { GUTTER, PATCH, SPOTS, generateMap, groundPieces, hardBoard, hardClass } from "../src/kits/map/layout.ts";

// MAP-01: a dev-only page that generates a 256 x 256 map from the landform and town kits.
const frontend = new URL("../", import.meta.url);
const clay = new URL("specimens/clay/", frontend);
const kit = JSON.parse(readFileSync(new URL("biomes.catalogue.json", clay)));
const townRows = JSON.parse(readFileSync(new URL("town.catalogue.json", clay)));
const clays = new Map(kit.covers.map(clay => [clay.cover, clay]));
const data = readFileSync(new URL("biomes.glb", clay));
const jsonLength = data.readUInt32LE(12);
const gltf = JSON.parse(data.subarray(20, 20 + jsonLength));
const bin = data.subarray(20 + jsonLength + 8);
const nodes = new Map(gltf.nodes.map(node => [node.name, node]));
const SEEDS = [1, 2, 3];
const maps = new Map(SEEDS.map(seed => [seed, generateMap(seed, kit, townRows)]));
/** The kit's mesh suffix of each joiner detail. */
const SUFFIX = { Close: "", Mid: "_mid", Map: "_map" };

/** The values of an accessor, one array per element (float accessors: the kit's ground is all float). */
function values(index) {
  const accessor = gltf.accessors[index], view = gltf.bufferViews[accessor.bufferView];
  const width = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[accessor.type];
  assert.equal(accessor.componentType, 5126);
  const start = (view.byteOffset ?? 0) + (accessor.byteOffset ?? 0), stride = view.byteStride ?? width * 4;
  return Array.from({ length: accessor.count }, (_, i) => Array.from({ length: width }, (_, k) => bin.readFloatLE(start + i * stride + k * 4)));
}

/**
 * The four borders of a piece as profiles from one corner to the next (NW, NE, SE, SW; north
 * is -z): for each border point its place along the border, height, pigment, glaze and the
 * upward part of its normal. As kit-biomes.test.mjs reads them.
 */
function borders({ position, color, glaze, normal }) {
  const sides = [
    { on: p => Math.abs(p[2] + 0.5) < 1e-6, along: p => p[0] + 0.5 },
    { on: p => Math.abs(p[0] - 0.5) < 1e-6, along: p => p[2] + 0.5 },
    { on: p => Math.abs(p[2] - 0.5) < 1e-6, along: p => 0.5 - p[0] },
    { on: p => Math.abs(p[0] + 0.5) < 1e-6, along: p => 0.5 - p[2] },
  ];
  return sides.map(({ on, along }) => position.map((p, i) => on(p)
    ? [along(p), p[1], ...color[i].slice(0, 3), glaze[i][0], normal[i][1]] : undefined)
    .filter(Boolean).sort((a, b) => a[0] - b[0]));
}
const kitBorders = node => {
  const { attributes } = gltf.meshes[nodes.get(node).mesh].primitives[0];
  return borders({ position: values(attributes.POSITION), color: values(attributes.COLOR_0), glaze: values(attributes._GLAZE),
    normal: values(attributes.NORMAL) });
};
const groups = (flat, width) => Array.from({ length: flat.length / width }, (_, i) => Array.from(flat.subarray(width * i, width * i + width)));
const sheetBorders = sheet => borders({ position: groups(sheet.positions, 3), color: groups(sheet.colors, 3),
  glaze: groups(sheet.glaze, 1), normal: groups(sheet.normals, 3) });

/** Every border of a piece with its corner covers `corners` and seam slant, keyed by what crosses it, read from its first cover. */
function keyed(profiles, corners, slant) {
  return profiles.map((profile, side) => {
    let from = corners[side], to = corners[(side + 1) % 4];
    if (from > to) {
      [from, to] = [to, from];
      profile = profile.map(([t, ...rest]) => [1 - t, ...rest]).reverse();
    }
    return { key: `${from}>${to}${slant >> side & 1 ? " on the slant" : ""}`, profile };
  });
}
function same(profile, first, what) {
  assert.equal(profile.length, first.length, what);
  profile.forEach((point, i) => point.forEach((value, k) => {
    assert.ok(Math.abs(value - first[i][k]) < (k === 6 ? 0.01 : 2e-4), `${what}: point ${i}, value ${k}: ${value} against ${first[i][k]}`);
  }));
}

test("MAP-01 the same seed gives the same map; three seeds give different maps, each generated in under 2 s", () => {
  for (const seed of SEEDS) {
    const again = generateMap(seed, kit, townRows);
    assert.equal(again.hash, maps.get(seed).hash, `seed ${seed}`);
    assert.ok(again.ms < 2000, `seed ${seed}: ${again.ms.toFixed(0)} ms`);
  }
  assert.equal(new Set([...maps.values()].map(map => map.hash)).size, SEEDS.length);
  // Visibly different: most tiles change cover from one seed to the next.
  const [a, b, c] = [...maps.values()];
  for (const [one, two] of [[a, b], [b, c], [a, c]]) {
    let differ = 0;
    for (let z = 0; z < one.size; z++) for (let x = 0; x < one.size; x++) if (one.covers[z][x] !== two.covers[z][x]) differ++;
    assert.ok(differ > 0.3 * one.size * one.size, `${one.seed} and ${two.seed}: ${differ} tiles differ`);
  }
});

test("MAP-01 a map is 256 x 256 with snow, sea, rivers into the sea and one or two towns", () => {
  for (const map of maps.values()) {
    assert.equal(map.size, 256);
    assert.equal(map.covers.length, 256);
    const count = cover => map.covers.flat().filter(value => value === cover).length;
    for (const cover of ["snow", "shallows", "water", "grass", "forest", "sand", "earth", "frozen"]) assert.ok(count(cover) > 0, `${map.seed} ${cover}`);
    assert.ok(map.land.rivers.some(course => map.covers[course.at(-1).z][course.at(-1).x] === "shallows"), `seed ${map.seed}`);
    assert.ok(map.towns.length >= 1 && map.towns.length <= 2);
    for (const name of SPOTS) {
      const spot = map.spots[name];
      assert.ok(spot.x >= 0 && spot.z >= 0 && spot.x <= 256 && spot.z <= 256, `${map.seed} ${name}`);
    }
  }
});

test("MAP-01 bare earth and frozen ground lie in areas, not lone patches", () => {
  for (const map of maps.values()) {
    const { size } = map, land = map.land.covers;
    for (const cover of ["earth", "frozen"]) {
      const seen = new Uint8Array(size * size);
      for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
        if (seen[z * size + x] || land[z][x] !== cover) continue;
        const area = [[x, z]];
        seen[z * size + x] = 1;
        for (let k = 0; k < area.length; k++) {
          const [i0, j0] = area[k];
          for (const [i, j] of [[i0 + 1, j0], [i0 - 1, j0], [i0, j0 + 1], [i0, j0 - 1]]) {
            if (i < 0 || j < 0 || i >= size || j >= size || seen[j * size + i] || land[j][i] !== cover) continue;
            seen[j * size + i] = 1;
            area.push([i, j]);
          }
        }
        assert.ok(area.length >= 10, `seed ${map.seed}: ${cover} area of ${area.length} at ${x},${z}`);
      }
    }
  }
});

test("MAP-01 every tile corner is drawn once: by a kit swatch, a kit edge piece or a joiner", () => {
  for (const map of maps.values()) {
    const corners = new Set([...map.ground, ...map.joints].map(piece => `${piece.x},${piece.z}`));
    assert.equal(map.ground.length + map.joints.length, 257 * 257);
    assert.equal(corners.size, 257 * 257);
    const known = new Set(kit.pieces.map(row => row.node));
    for (const piece of map.ground) assert.ok(known.has(piece.node), piece.node);
    // A joiner draws only what the kit has no piece for.
    for (const joint of map.joints) assert.ok(hardClass(joint.corners), joint.key);
  }
});

test("MAP-01 joiners meet the kit and each other without a seam, at every stop", () => {
  // Every joint of the three maps and of the hard-case board, each kind built once per stop.
  const board = hardBoard([...hardNames()]);
  const joints = new Map();
  for (const map of maps.values()) for (const joint of map.joints) joints.set(joint.key, joint);
  for (const joint of groundPieces(board.covers, 0, kit).joints) joints.set(joint.key, joint);
  for (const [detail, cells] of Object.entries(CELLS)) {
    // The kit's own borders: every swatch and edge piece, by the covers at its two ends.
    const reference = new Map();
    for (const row of kit.pieces.filter(row => row.group !== "scatter")) {
      const corners = [0, 1, 2, 3].map(corner => row.group === "cover" ? row.kind : row.covers[row.mask >> corner & 1]);
      for (const { key, profile } of keyed(kitBorders(row.node + SUFFIX[detail]), corners, row.slant ?? 0)) {
        if (!reference.has(key)) reference.set(key, { profile, by: row.node });
      }
    }
    let kitSides = 0;
    for (const joint of joints.values()) {
      const sheet = sheetOf(joinerLook(joint.corners, joint.slant, cells, clays, joint.key), cells);
      for (const { key, profile } of keyed(sheetBorders(sheet), joint.corners, joint.slant)) {
        const first = reference.get(key);
        if (first) kitSides++;
        // A border the kit draws matches the kit; any other matches the first joiner that drew it.
        if (first) same(profile, first.profile, `${detail}: joiner ${joint.key} on the ${key} border against ${first.by}`);
        else {
          assert.ok(!key.includes(" on the slant") || !meetingListed(key), key);
          reference.set(key, { profile, by: `joiner ${joint.key}` });
        }
      }
    }
    assert.ok(kitSides > 1000, `${detail}: ${kitSides}`);
  }
});
const listedPairs = new Set(kit.pieces.filter(row => row.group === "edge").map(row => [...row.covers].sort().join(">")));
const meetingListed = key => listedPairs.has(key.split(" ")[0]);

/** Every hard class: each pair the kit has no edge for, and the three and four covers the three maps hold. */
function hardNames() {
  const names = kit.covers.map(clay => clay.cover);
  const pairs = names.flatMap((a, k) => names.slice(k + 1).map(b => hardClass([a, b, b, b]))).filter(Boolean).sort();
  const corners = new Set();
  for (const map of maps.values()) for (const name of map.hard.keys()) if (!name.startsWith("pair")) corners.add(name);
  return new Set([...pairs, ...[...corners].sort()]);
}

test("MAP-01 the hard-case board holds every hard class the maps make, each in its own patch", () => {
  const names = hardNames();
  for (const map of maps.values()) for (const name of map.hard.keys()) assert.ok(names.has(name), name);
  const board = hardBoard([...names]);
  const { joints } = groundPieces(board.covers, 0, kit);
  const pitch = PATCH + GUTTER;
  for (const { name, x, z } of board.cases) {
    // A corner inside the patch, or on its rim against the grass between patches.
    const own = joints.filter(joint => Math.abs(joint.x - x) <= pitch / 2 && Math.abs(joint.z - z) <= pitch / 2)
      .map(joint => hardClass(joint.corners));
    assert.ok(own.includes(name), name);
  }
});

test("MAP-01 town houses stand apart on dry ground, every door on a road", () => {
  const wet = new Set(["water", "bank", "shallows", "sand", "ice"]);
  for (const map of maps.values()) {
    const houses = map.towns.flatMap(town => town.houses);
    assert.ok(houses.length >= 6, `seed ${map.seed}`);
    const boxes = houses.map(house => {
      const [w, d] = house.turn % 180 ? [house.d, house.w] : [house.w, house.d];
      return [house.x - w / 2, house.z - d / 2, house.x + w / 2, house.z + d / 2];
    });
    boxes.forEach(([x0, z0, x1, z1], k) => {
      for (let z = Math.floor(z0); z < z1; z++) for (let x = Math.floor(x0); x < x1; x++) {
        assert.ok(!wet.has(map.land.covers[z][x]) && !map.land.snow[z][x], `seed ${map.seed} house ${k} on ${map.land.covers[z][x]}`);
        assert.ok(!map.roads.has(z * map.size + x), `seed ${map.seed} house ${k} on a road`);
      }
      for (const [a0, b0, a1, b1] of boxes.slice(k + 1)) {
        assert.ok(x1 <= a0 + 1e-6 || a1 <= x0 + 1e-6 || z1 <= b0 + 1e-6 || b1 <= z0 + 1e-6, `seed ${map.seed}: houses overlap`);
      }
      // The door is on a wall: of the two tiles it sits between, the one outside is a road.
      const { door } = houses[k], inside = (x, z) => x > x0 && x < x1 && z > z0 && z < z1;
      const across = Number.isInteger(door.x) ? [[door.x - 0.5, door.z], [door.x + 0.5, door.z]]
        : [[door.x, door.z - 0.5], [door.x, door.z + 0.5]];
      const out = across.filter(([x, z]) => !inside(x, z));
      assert.equal(out.length, 1, `seed ${map.seed}: the door of house ${k} at ${door.x},${door.z} is not on a wall`);
      const front = Math.floor(out[0][1]) * map.size + Math.floor(out[0][0]);
      assert.ok(map.roads.has(front), `seed ${map.seed}: the door of house ${k} at ${door.x},${door.z}`);
    });
    // Towns are joined by a road when there are two: one connected road network.
    const start = map.roads.keys().next().value, seen = new Set([start]), queue = [start];
    while (queue.length) {
      const at = queue.pop(), x = at % map.size;
      for (const next of [x + 1 < map.size ? at + 1 : -1, x > 0 ? at - 1 : -1, at + map.size, at - map.size]) {
        if (map.roads.has(next) && !seen.has(next)) { seen.add(next); queue.push(next); }
      }
    }
    assert.equal(seen.size, map.roads.size, `seed ${map.seed}`);
  }
});

test("MAP-01 the map page stays out of the production build", () => {
  assert.ok(!readFileSync(new URL("index.html", frontend), "utf8").includes("maps"));
  assert.ok(!/maps|kits/.test(readFileSync(new URL("vite.config.ts", frontend), "utf8")));
  // No module outside the page names it.
  const source = new URL("src/", frontend);
  for (const entry of readdirSync(source, { recursive: true, withFileTypes: true }).filter(entry => entry.isFile())) {
    const path = `${entry.parentPath}/${entry.name}`.replaceAll("\\", "/");
    if (path.includes("/src/kits/map/")) continue;
    assert.ok(!/kits\/map|maps\.html/.test(readFileSync(path, "utf8")), path);
  }
  const dist = new URL("dist/", frontend);
  if (existsSync(dist)) {
    const built = readdirSync(dist, { recursive: true }).map(String);
    assert.deepEqual(built.filter(name => /maps|kits|biomes|town/.test(name)), []);
    for (const name of built.filter(name => name.endsWith(".js"))) {
      assert.ok(!readFileSync(new URL(name.replaceAll("\\", "/"), dist), "utf8").includes("kinds of corner the kit has no piece for"), name);
    }
  }
});
