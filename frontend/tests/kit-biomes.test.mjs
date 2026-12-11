import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { DENSITY, EDGE_PATTERN, STRESS_SEED, STRESS_SIZE, TREES, coverMap, edgePatches, pairsOf, pieceSheet, sampleMap, stressField,
  turnAngle, turnMask }
  from "../src/kits/biomes/layout.ts";

const frontend = new URL("../", import.meta.url);
const clay = new URL("specimens/clay/", frontend);
const catalogue = JSON.parse(readFileSync(new URL("biomes.catalogue.json", clay)));
const record = JSON.parse(readFileSync(new URL("biomes.record.json", clay)));
const data = readFileSync(new URL("biomes.glb", clay));
const jsonLength = data.readUInt32LE(12);
const gltf = JSON.parse(data.subarray(20, 20 + jsonLength));
const bin = data.subarray(20 + jsonLength + 8);
const nodes = new Map(gltf.nodes.map(node => [node.name, node]));
const primitive = name => gltf.meshes[nodes.get(name).mesh].primitives[0];
const triangles = name => gltf.accessors[primitive(name).indices].count / 3;
const rows = catalogue.pieces;
const stops = { close: "", mid: "_mid", map: "_map" };
const landforms = ["temperate", "snow"];

/** The values of an accessor, one array per element. */
function values(index) {
  const accessor = gltf.accessors[index], view = gltf.bufferViews[accessor.bufferView];
  const width = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[accessor.type];
  const [size, read, scale] = { 5126: [4, "readFloatLE", 1], 5123: [2, "readUInt16LE", 1 / 65535],
    5121: [1, "readUInt8", 1 / 255] }[accessor.componentType];
  const start = (view.byteOffset ?? 0) + (accessor.byteOffset ?? 0), stride = view.byteStride ?? width * size;
  return Array.from({ length: accessor.count }, (_, i) =>
    Array.from({ length: width }, (_, k) => bin[read](start + i * stride + k * size) * scale));
}

test("ART-05 the record keeps the five standard fields and names the built file", () => {
  assert.equal(record.length, 1);
  assert.deepEqual(Object.keys(record[0]).sort(), ["file", "licence", "script", "sha256", "triangles"]);
  assert.equal(record[0].file, "biomes.glb");
  assert.equal(record[0].sha256, createHash("sha256").update(data).digest("hex"));
  assert.equal(catalogue.file, record[0].file);
});

test("ART-05 every piece has a catalogue row, three stops and one shared material", () => {
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  const expected = new Set(rows.flatMap(row => Object.values(stops).map(suffix => row.node + suffix)));
  assert.deepEqual(new Set(nodes.keys()), expected);
  // One material for the whole kit, so a viewer can draw any piece as instances of one mesh.
  assert.equal(gltf.materials.length, 1);
  for (const row of rows) {
    assert.equal(row.instancable, true);
    assert.deepEqual(row.footprint, [1, 1]);
    assert.ok(landforms.includes(row.landform));
    for (const [stop, suffix] of Object.entries(stops)) {
      assert.equal(gltf.meshes[nodes.get(row.node + suffix).mesh].primitives.length, 1);
      assert.equal(row.triangles[stop], triangles(row.node + suffix), row.node + suffix);
      assert.ok("_GLAZE" in primitive(row.node + suffix).attributes && "COLOR_0" in primitive(row.node + suffix).attributes);
    }
  }
});

test("ART-05 every catalogue row is within the budgets of the expansion plan §3", () => {
  // asset-expansion-plan-v0.1 §3, written out here so a changed catalogue cannot move them.
  // Scatter at Map: 45, a tree with a crown 70, the bare winter tree 110 (owner, 2026-12-09).
  const budgets = {
    scatter: { close: 3000, mid: 800, map: 45 }, tree: { close: 3000, mid: 800, map: 70 },
    "bare tree": { close: 3000, mid: 800, map: 110 }, ground: { close: 400, mid: 120, map: 24 },
  };
  const lines = { broadleaf: "tree", conifer: "tree", snowconifer: "tree", wintertree: "bare tree" };
  assert.deepEqual(catalogue.budgets, budgets);
  for (const row of rows) {
    assert.equal(row.budget, row.group === "scatter" ? lines[row.kind] ?? "scatter" : "ground", row.node);
    const budget = budgets[row.budget];
    for (const stop of Object.keys(stops)) {
      assert.ok(row.triangles[stop] <= budget[stop], `${row.node} ${stop}: ${row.triangles[stop]}`);
    }
    assert.ok(row.triangles.map < row.triangles.mid && row.triangles.mid < row.triangles.close, row.node);
  }
});

test("ART-05 covers, pairs and scatter kinds have their variants", () => {
  const covers = rows.filter(row => row.group === "cover");
  for (const kind of new Set(covers.map(row => row.kind))) {
    assert.ok(covers.filter(row => row.kind === kind).length >= 3, kind);
  }
  const pairs = pairsOf(catalogue);
  for (const pair of ["forest|grass", "earth|grass", "bank|grass", "bank|water", "sand|shallows", "grass|snow", "ice|snow"]) {
    assert.ok(pairs.has(pair), pair);
  }
  // Every pair has every shape; a shape's mask names the corners of the pair's second cover.
  const edges = rows.filter(row => row.group === "edge");
  for (const kind of new Set(edges.map(row => row.kind))) {
    assert.deepEqual([...new Set(edges.filter(row => row.kind === kind).map(row => row.shape))].sort(),
      Object.keys(catalogue.shapes).sort(), kind);
  }
  for (const row of edges) assert.deepEqual({ mask: row.mask, slant: row.slant }, catalogue.shapes[row.shape]);
  // A seam slants only across a border it crosses, at the piece's one odd corner.
  for (const { mask, slant } of Object.values(catalogue.shapes)) {
    const odd = [1, 2, 4, 8].includes(mask) ? Math.log2(mask) : [14, 13, 11, 7].includes(mask) ? Math.log2(15 - mask) : -1;
    assert.equal(slant & ~(odd < 0 ? 0 : turnMask(0b1001, odd)), 0);
  }
  const scatter = rows.filter(row => row.group === "scatter");
  for (const kind of new Set(scatter.map(row => row.kind))) {
    assert.ok(scatter.filter(row => row.kind === kind).length >= 3, kind);
  }
  for (const tree of ["broadleaf", "conifer"]) {
    const sizes = new Set(scatter.filter(row => row.kind === tree).map(row => row.variant.startsWith("small")));
    assert.equal(sizes.size, 2, `${tree} comes in two sizes`);
  }
});

/**
 * The four borders of a ground piece as profiles from one corner to the next: for each
 * border point its place along the border, height, pigment, glaze and the upward part of
 * its normal. Corners run NW, NE, SE, SW; north is -z in the exported file.
 */
function borders(node) {
  const { attributes } = primitive(node);
  const position = values(attributes.POSITION), color = values(attributes.COLOR_0);
  const glaze = values(attributes._GLAZE), normal = values(attributes.NORMAL);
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

test("ART-05 pieces whose corner covers agree share their border: no seam at any turn", () => {
  const ground = rows.filter(row => row.group !== "scatter");
  for (const suffix of Object.values(stops)) {
    /** The first profile seen for each kind of border: its two corner covers and its crossing. */
    const seen = new Map();
    for (const row of ground) {
      const corners = [0, 1, 2, 3].map(corner => row.group === "cover" ? row.kind : row.covers[row.mask >> corner & 1]);
      borders(row.node + suffix).forEach((profile, side) => {
        let from = corners[side], to = corners[(side + 1) % 4];
        // Read every border from its first cover in name order, so both directions compare.
        if (from > to) {
          [from, to] = [to, from];
          profile = profile.map(([t, ...rest]) => [1 - t, ...rest]).reverse();
        }
        // A seam that crosses the border on the slant is another border: the share runs on
        // through it, so its normals differ from those of a square crossing.
        const key = `${from}>${to}${row.slant >> side & 1 ? " on the slant" : ""}`, first = seen.get(key);
        if (!first) { seen.set(key, { profile, node: row.node }); return; }
        assert.equal(profile.length, first.profile.length);
        profile.forEach((point, i) => point.forEach((value, k) => {
          assert.ok(Math.abs(value - first.profile[i][k]) < (k === 6 ? 0.01 : 1e-4),
            `${row.node}${suffix} side ${side} differs from ${first.node} on the ${key} border`);
        }));
      });
    }
    // A border between two corners of one cover is plain: one height and one pigment.
    for (const [key, { profile, node }] of seen) {
      const [from, to] = key.split(" ")[0].split(">");
      if (from !== to) continue;
      for (const point of profile) for (let k = 1; k < 6; k++) {
        assert.ok(Math.abs(point[k] - profile[0][k]) < 1e-4, `${node}${suffix} ${key}`);
      }
    }
  }
});

test("ART-05 the catalogue gives the plain clay of every cover: pigment, level and glaze", () => {
  // What a viewer would hand the field renderer to draw a cover as a pigment, not a mesh.
  const linear = n => n <= 0.04045 ? n / 12.92 : ((n + 0.055) / 1.055) ** 2.4;
  assert.deepEqual(catalogue.covers.map(row => row.cover), [...new Set(rows.filter(row => row.group === "cover").map(row => row.kind))]);
  for (const { cover, pigment, level, glaze } of catalogue.covers) {
    assert.match(pigment, /^#[0-9A-F]{6}$/);
    const clay = [1, 3, 5].map(at => linear(parseInt(pigment.slice(at, at + 2), 16) / 255));
    for (const variant of ["a", "b", "c"]) for (const suffix of Object.values(stops)) {
      // Every border point of a swatch is the plain clay.
      for (const profile of borders(`cover_${cover}_${variant}${suffix}`)) for (const point of profile) {
        const [, height, r, g, b, wet] = point;
        assert.ok(Math.abs(height - level) < 1e-4 && Math.abs(wet - glaze) < 1e-3, `${cover} ${variant}${suffix}`);
        [r, g, b].forEach((value, k) => assert.ok(Math.abs(value - clay[k]) < 2e-3, `${cover} ${variant}${suffix}`));
      }
    }
  }
  // The kit's grass is the grass of the present island.
  assert.equal(catalogue.covers.find(row => row.cover === "grass").pigment, "#8FA575");
  assert.match(readFileSync(new URL("src/render3d/field.ts", frontend), "utf8"), /",": 0x8fa575/);
});

test("ART-05 a mask turned by quarters follows the drawn turn of the piece", () => {
  // Corners NW, NE, SE, SW in (x, z); the stage turns a piece about the up axis by turnAngle.
  const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let quarters = 0; quarters < 4; quarters++) {
    const angle = turnAngle(quarters), cos = Math.cos(angle), sin = Math.sin(angle);
    corners.forEach(([x, z], corner) => {
      const turned = [Math.round(x * cos + z * sin), Math.round(-x * sin + z * cos)];
      const lands = corners.findIndex(([cx, cz]) => cx === turned[0] && cz === turned[1]);
      assert.equal(turnMask(1 << corner, quarters), 1 << lands);
    });
  }
});

const byNode = new Map(rows.map(row => [row.node, row]));
/** The borders a placed piece's seam crosses on the slant, and the corner it cuts off, as drawn. */
function drawn(piece) {
  const row = byNode.get(piece.node);
  if (row.group !== "edge" || !row.slant) return { slant: 0, odd: -1 };
  const lone = [1, 2, 4, 8].includes(row.mask) ? row.mask : 15 - row.mask;
  return { slant: turnMask(row.slant, piece.turn), odd: Math.log2(turnMask(lone, piece.turn)) };
}
/**
 * Neighbouring pieces of a ground, `wide` to a row, agree on how the seam crosses their
 * shared border; on a slanted border they cut off the corners at its two ends.
 */
function agree(ground, wide, name) {
  let slanted = 0;
  ground.forEach((piece, index) => {
    const here = drawn(piece);
    // The border to the east (1) is the eastern neighbour's west (3); south (2) meets north (0).
    for (const [step, mine, theirs] of [[1, 1, 3], [wide, 2, 0]]) {
      if (step === 1 && index % wide === wide - 1) continue;
      const other = ground[index + step];
      if (!other) continue;
      const there = drawn(other), crossing = here.slant >> mine & 1;
      assert.equal(crossing, there.slant >> theirs & 1, `${name}: ${piece.node} and ${other.node} at ${piece.x},${piece.z}`);
      if (!crossing) continue;
      slanted++;
      // Corner k and border k: border `mine` runs from corner `mine` to the next, and the
      // neighbour's border runs the other way, so cutting off opposite ends reads the same.
      assert.equal((here.odd - mine + 4) % 4, (there.odd - theirs + 4) % 4, `${name}: ${piece.node} and ${other.node}`);
    }
  });
  return slanted;
}

test("ART-05 the sample maps and the edge cases draw from the kit alone, the same for the same seed", () => {
  const pairs = pairsOf(catalogue), known = new Set(rows.map(row => row.node));
  for (const landform of landforms) {
    for (let seed = 1; seed <= 12; seed++) {
      const map = sampleMap(landform, 16, seed, catalogue);
      assert.deepEqual(sampleMap(landform, 16, seed, catalogue), map);
      assert.equal(map.undrawn, 0, `${landform} seed ${seed}`);
      assert.equal(map.ground.length, 17 * 17);
      agree(map.ground, 17, `${landform} seed ${seed}`);
      for (const piece of [...map.ground, ...map.scatter]) assert.ok(known.has(piece.node), piece.node);
      // Scatter stands only where the stated densities put it.
      for (const piece of map.scatter) {
        const cover = map.covers[Math.floor(piece.z)][Math.floor(piece.x)];
        assert.ok(DENSITY[landform][cover].some(({ kind }) => piece.node.startsWith(kind + "_")), `${piece.node} on ${cover}`);
      }
    }
    assert.notDeepEqual(coverMap(landform, 16, 1, pairs), coverMap(landform, 16, 2, pairs));

  }
  // The samples the kit page shows hold every cover of their landform; the snow sample
  // also has open water and a thawed patch of grass, so water and grass meet snow.
  const covers = landform => rows.filter(row => row.group === "cover" && row.landform === landform).map(row => row.kind);
  assert.deepEqual(new Set(sampleMap("temperate", 16, 5, catalogue).covers.flat()), new Set(covers("temperate")));
  assert.deepEqual(new Set(sampleMap("snow", 16, 12, catalogue).covers.flat()), new Set([...covers("snow"), "water", "grass"]));
  // Every scatter kind stands somewhere in the densities of its landform.
  for (const landform of landforms) {
    const placed = new Set(Object.values(DENSITY[landform]).flat().map(({ kind }) => kind));
    assert.deepEqual(placed, new Set(rows.filter(row => row.group === "scatter" && row.landform === landform).map(row => row.kind)));
  }
});

test("ART-05 the stress field is 256 x 256, drawable, and the same for the same seed", () => {
  assert.equal(STRESS_SIZE, 256);
  for (const landform of landforms) {
    const field = stressField(landform, STRESS_SEED, catalogue);
    assert.equal(JSON.stringify(stressField(landform, STRESS_SEED, catalogue)), JSON.stringify(field));
    assert.notEqual(JSON.stringify(stressField(landform, STRESS_SEED + 1, catalogue).covers), JSON.stringify(field.covers));
    assert.equal(field.covers.length, 256);
    assert.equal(field.ground.length, 257 * 257);
    assert.equal(field.undrawn, 0);
    assert.ok(agree(field.ground, 257, `${landform} field`) > 100, "the field has diagonal runs");
    // The stated densities are those of the field itself, and every kind of the landform stands in it.
    const trees = field.scatter.filter(piece => TREES.includes(byNode.get(piece.node).kind)).length;
    assert.equal(field.perTile.trees, trees / 65536);
    assert.equal(field.perTile.scatter, field.scatter.length / 65536);
    assert.ok(trees > 0 && trees < field.scatter.length);
    assert.deepEqual(new Set(field.scatter.map(piece => byNode.get(piece.node).kind)),
      new Set(rows.filter(row => row.group === "scatter" && row.landform === landform).map(row => row.kind)));
  }
});

test("ART-05 the edge cases need every shape of every pair at every turn", () => {
  assert.ok(EDGE_PATTERN.every(line => line.length === EDGE_PATTERN[0].length));
  for (const landform of landforms) {
    const patches = edgePatches(catalogue, landform, 1);
    assert.equal(patches.undrawn, 0);
    for (const [first, second] of patches.pairs) {
      const shown = patches.pieces.filter(piece => piece.label === `${first}-${second}`);
      const turns = shape => new Set(shown.filter(piece => byNode.get(piece.node).shape === shape).map(piece => piece.turn));
      // Two opposite corners look the same after a half turn; every other shape has four turns.
      for (const shape of Object.keys(catalogue.shapes)) {
        assert.equal(turns(shape).size, shape === "c2d" ? 2 : 4, `${first}-${second} ${shape}`);
      }
      assert.ok(agree(shown.map(({ label: _, ...piece }) => piece), EDGE_PATTERN[0].length + 1, `${first}-${second}`) > 0);
    }
  }
});

test("ART-05 every piece has a view on the kit page", () => {
  const shown = new Set();
  for (const landform of landforms) for (const group of ["cover", "edge", "scatter"]) {
    for (const piece of pieceSheet(catalogue, group, landform).pieces) shown.add(piece.node);
  }
  assert.deepEqual(shown, new Set(rows.map(row => row.node)));
});

test("ART-05 the kit stays out of the scene and out of the production build", () => {
  // No module outside the kit page names the kit's files.
  const source = fileURLToPath(new URL("src/", frontend));
  const files = readdirSync(source, { recursive: true, withFileTypes: true }).filter(entry => entry.isFile());
  for (const entry of files) {
    const path = `${entry.parentPath}/${entry.name}`.replaceAll("\\", "/");
    // The generated map page (MAP-01, dev-only) draws the kit too.
    if (path.includes("/src/kits/biomes/") || path.includes("/src/kits/map/")) continue;
    if (path.includes("/src/kits/lands/")) continue; // ART-08: the lands kit page builds on the first kit.
    assert.ok(!/biomes|kits-biomes/.test(readFileSync(path, "utf8")), path);
  }
  assert.ok(!readFileSync(new URL("index.html", frontend), "utf8").includes("kits"));
  assert.ok(!existsSync(new URL("public/clay/biomes.glb", frontend)));
  // `vite build` has one entry and copies only public/; a built dist holds nothing of the kit.
  const dist = new URL("dist/", frontend);
  if (existsSync(dist)) {
    const built = readdirSync(dist, { recursive: true }).map(String);
    assert.deepEqual(built.filter(name => /biomes|kits/.test(name)), []);
  }
});
