import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { DENSITY, EDGE_PATTERN, OPEN, PALMS, SEEDS, STRESS_SEED, STRESS_SIZE, TREES, coverMap, edgePatches, groundIn, joined, meetMap,
  meetSample, pairsIn, pieceSheet, sampleMap, scatterOf, stressField, turnMask } from "../src/kits/lands/layout.ts";
import { SHORE_SEED, coastSample, pressPool } from "../src/kits/lands/coast.ts";
import { DENSITY as FIRST_DENSITY } from "../src/kits/biomes/layout.ts";

const frontend = new URL("../", import.meta.url);
const clay = new URL("specimens/clay/", frontend);

/** A built kit: its catalogue, record and the glTF inside its GLB. */
function kit(name) {
  const data = readFileSync(new URL(`${name}.glb`, clay));
  const jsonLength = data.readUInt32LE(12);
  const gltf = JSON.parse(data.subarray(20, 20 + jsonLength));
  const bin = data.subarray(20 + jsonLength + 8);
  const nodes = new Map(gltf.nodes.map(node => [node.name, node]));
  const primitive = node => gltf.meshes[nodes.get(node).mesh].primitives[0];
  /** The values of an accessor, one array per element. */
  const values = index => {
    const accessor = gltf.accessors[index], view = gltf.bufferViews[accessor.bufferView];
    const width = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[accessor.type];
    const [size, read, scale] = { 5126: [4, "readFloatLE", 1], 5123: [2, "readUInt16LE", 1 / 65535],
      5121: [1, "readUInt8", 1 / 255] }[accessor.componentType];
    const start = (view.byteOffset ?? 0) + (accessor.byteOffset ?? 0), stride = view.byteStride ?? width * size;
    return Array.from({ length: accessor.count }, (_, i) =>
      Array.from({ length: width }, (_, k) => bin[read](start + i * stride + k * size) * scale));
  };
  return {
    data, gltf, nodes, primitive, values,
    catalogue: JSON.parse(readFileSync(new URL(`${name}.catalogue.json`, clay))),
    record: JSON.parse(readFileSync(new URL(`${name}.record.json`, clay))),
    triangles: node => gltf.accessors[primitive(node).indices].count / 3,
  };
}

const lands = kit("lands"), first = kit("biomes");
const { catalogue } = lands;
const rows = catalogue.pieces;
const both = joined(catalogue, first.catalogue);
const stops = { close: "", mid: "_mid", map: "_map" };
const landforms = ["desert", "wetland"];
const COVERS = { desert: ["dune", "hardpan", "gravel", "salt", "oasis"], wetland: ["marsh", "mud", "bog", "peat", "reedbed"] };
const SCATTER = {
  desert: ["palm", "dryshrub", "succulent", "desertboulder", "stones", "deadbush", "dunegrass"],
  wetland: ["willow", "alder", "cattail", "tussock", "lilypads", "stump", "branch", "sedge"],
};
/** The links to the first kit the card asks for: (cover of this kit, cover of the first). */
const CROSS = {
  desert: [["dune", "sand"], ["dune", "grass"], ["hardpan", "earth"], ["oasis", "water"], ["oasis", "bank"]],
  wetland: [["bog", "water"], ["bog", "bank"], ["marsh", "grass"], ["marsh", "forest"], ["mud", "bank"]],
};
const key = (a, b) => a < b ? `${a}|${b}` : `${b}|${a}`;

test("ART-08 the record keeps the five standard fields and names the built file", () => {
  const { record, data } = lands;
  assert.equal(record.length, 1);
  assert.deepEqual(Object.keys(record[0]).sort(), ["file", "licence", "script", "sha256", "triangles"]);
  assert.equal(record[0].file, "lands.glb");
  assert.equal(record[0].script, "tools/blender/lands/build.py");
  assert.equal(record[0].sha256, createHash("sha256").update(data).digest("hex"));
  assert.equal(record[0].triangles, rows.reduce((sum, row) => sum + Object.values(row.triangles).reduce((a, b) => a + b, 0), 0));
  assert.equal(catalogue.file, record[0].file);
});

test("ART-08 the first kit it builds on is the one ART-05 committed", () => {
  // The lands kit reuses the biomes clay and border rule; its seams hold only against this file.
  assert.equal(createHash("sha256").update(first.data).digest("hex"),
    "2a38f6171f873c1fd6a38cdb07db023d66f5d6fbd13abdcb6daaf09ca17187b2");
});

test("ART-08 every piece has a catalogue row, three stops and one shared material", () => {
  const { gltf, nodes, primitive, triangles } = lands;
  assert.equal(new Set(rows.map(row => row.node)).size, rows.length);
  const expected = new Set(rows.flatMap(row => Object.values(stops).map(suffix => row.node + suffix)));
  assert.deepEqual(new Set(nodes.keys()), expected);
  assert.equal(gltf.materials.length, 1);
  for (const row of rows) {
    assert.equal(row.instancable, true);
    assert.deepEqual(row.footprint, [1, 1]);
    assert.ok([...landforms, "coast", "valley"].includes(row.landform));
    assert.equal(row.anchor, row.group === "scatter" ? "ground contact" : "tile corner");
    for (const [stop, suffix] of Object.entries(stops)) {
      assert.equal(gltf.meshes[nodes.get(row.node + suffix).mesh].primitives.length, 1);
      assert.equal(row.triangles[stop], triangles(row.node + suffix), row.node + suffix);
      assert.ok("_GLAZE" in primitive(row.node + suffix).attributes && "COLOR_0" in primitive(row.node + suffix).attributes);
    }
  }
  // The rows have the shape of the first kit's rows.
  const shape = row => Object.keys(row).filter(name => name !== "stands_on").sort().join();
  for (const group of ["cover", "edge", "scatter"]) {
    const theirs = first.catalogue.pieces.find(row => row.group === group);
    for (const row of rows.filter(row => row.group === group)) assert.equal(shape(row), shape(theirs), row.node);
  }
});

test("ART-08 every catalogue row is within the budgets of the expansion plan §3", () => {
  // asset-expansion-plan-v0.1 §3, written out here so a changed catalogue cannot move them.
  const budgets = {
    scatter: { close: 3000, mid: 800, map: 45 }, tree: { close: 3000, mid: 800, map: 70 },
    "bare tree": { close: 3000, mid: 800, map: 110 }, ground: { close: 400, mid: 120, map: 24 },
  };
  const lines = { palm: "tree", willow: "tree", alder: "tree", firspire: "tree" };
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

test("ART-08 the covers, pairs and scatter kinds of the card, each with its variants", () => {
  for (const landform of landforms) {
    const covers = rows.filter(row => row.group === "cover" && row.landform === landform);
    assert.deepEqual([...new Set(covers.map(row => row.kind))], COVERS[landform]);
    for (const kind of COVERS[landform]) assert.ok(covers.filter(row => row.kind === kind).length >= 3, kind);
    const scatter = rows.filter(row => row.group === "scatter" && row.landform === landform);
    assert.deepEqual([...new Set(scatter.map(row => row.kind))], SCATTER[landform]);
    for (const kind of SCATTER[landform]) assert.ok(scatter.filter(row => row.kind === kind).length >= 3, kind);
  }
  for (const tree of TREES) {
    const sizes = new Set(rows.filter(row => row.kind === tree).map(row => row.variant.startsWith("small")));
    assert.equal(sizes.size, 2, `${tree} comes in two sizes`);
  }
  assert.deepEqual(rows.find(row => row.kind === "lilypads").stands_on, "bog");
  // Every two covers of a landform pair up, and so does every link of the card; nothing else.
  const pairs = new Set(rows.filter(row => row.group === "edge").map(row => key(...row.covers)));
  const wanted = new Set(landforms.flatMap(landform => [
    ...COVERS[landform].flatMap((a, i) => COVERS[landform].slice(i + 1).map(b => key(a, b))),
    ...CROSS[landform].map(([a, b]) => key(a, b))]));
  assert.deepEqual(pairs, wanted);
  // Every pair has every shape; a shape's mask names the corners of the pair's second cover.
  assert.deepEqual(catalogue.shapes, first.catalogue.shapes);
  const edges = rows.filter(row => row.group === "edge");
  for (const kind of new Set(edges.map(row => row.kind))) {
    assert.deepEqual([...new Set(edges.filter(row => row.kind === kind).map(row => row.shape))].sort(),
      Object.keys(catalogue.shapes).sort(), kind);
  }
  for (const row of edges) assert.deepEqual({ mask: row.mask, slant: row.slant }, catalogue.shapes[row.shape]);
});

/**
 * The four borders of a ground piece as profiles from one corner to the next: for each
 * border point its place along the border, height, pigment, glaze and the upward part of
 * its normal. Corners run NW, NE, SE, SW; north is -z in the exported file.
 */
function borders({ primitive, values }, node) {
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

test("ART-08 pieces whose corner covers agree share their border, across both kits", () => {
  // The first kit's pieces come first, so every border a link shares with it is read against
  // the first kit's own: a lands piece meets a biomes piece without a seam.
  const ground = [...first.catalogue.pieces.map(row => [first, row]), ...rows.map(row => [lands, row])]
    .filter(([, row]) => row.group !== "scatter");
  let linked = 0;
  for (const suffix of Object.values(stops)) {
    const seen = new Map();
    for (const [source, row] of ground) {
      const corners = [0, 1, 2, 3].map(corner => row.group === "cover" ? row.kind : row.covers[row.mask >> corner & 1]);
      borders(source, row.node + suffix).forEach((profile, side) => {
        let from = corners[side], to = corners[(side + 1) % 4];
        if (from > to) {
          [from, to] = [to, from];
          profile = profile.map(([t, ...rest]) => [1 - t, ...rest]).reverse();
        }
        const border = `${from}>${to}${row.slant >> side & 1 ? " on the slant" : ""}`, earlier = seen.get(border);
        if (!earlier) { seen.set(border, { profile, node: row.node, source }); return; }
        if (earlier.source !== source) linked++;
        assert.equal(profile.length, earlier.profile.length);
        profile.forEach((point, i) => point.forEach((value, k) => {
          assert.ok(Math.abs(value - earlier.profile[i][k]) < (k === 6 ? 0.01 : 1e-4),
            `${row.node}${suffix} side ${side} differs from ${earlier.node} on the ${border} border`);
        }));
      });
    }
    for (const [border, { profile, node }] of seen) {
      const [from, to] = border.split(" ")[0].split(">");
      if (from !== to) continue;
      for (const point of profile) for (let k = 1; k < 6; k++) {
        assert.ok(Math.abs(point[k] - profile[0][k]) < 1e-4, `${node}${suffix} ${border}`);
      }
    }
  }
  assert.ok(linked > 0, "lands pieces share borders with biomes pieces");
});

test("ART-08 the catalogue gives the plain clay of every cover: pigment, level and glaze", () => {
  const linear = n => n <= 0.04045 ? n / 12.92 : ((n + 0.055) / 1.055) ** 2.4;
  assert.deepEqual(catalogue.covers.map(row => row.cover), [...COVERS.desert, ...COVERS.wetland]);
  for (const { cover, landform, pigment, level, glaze } of catalogue.covers) {
    assert.ok(COVERS[landform].includes(cover));
    assert.match(pigment, /^#[0-9A-F]{6}$/);
    const color = [1, 3, 5].map(at => linear(parseInt(pigment.slice(at, at + 2), 16) / 255));
    for (const variant of ["a", "b", "c"]) for (const suffix of Object.values(stops)) {
      for (const profile of borders(lands, `cover_${cover}_${variant}${suffix}`)) for (const point of profile) {
        const [, height, r, g, b, wet] = point;
        assert.ok(Math.abs(height - level) < 1e-4 && Math.abs(wet - glaze) < 1e-3, `${cover} ${variant}${suffix}`);
        [r, g, b].forEach((value, k) => assert.ok(Math.abs(value - color[k]) < 2e-3, `${cover} ${variant}${suffix}`));
      }
    }
  }
  // Desert dune sand is not the first kit's beach sand.
  const pigment = (list, cover) => list.find(row => row.cover === cover).pigment;
  assert.notEqual(pigment(catalogue.covers, "dune"), pigment(first.catalogue.covers, "sand"));
});

const byNode = new Map(both.pieces.map(row => [row.node, row]));
/** The borders a placed piece's seam crosses on the slant, and the corner it cuts off, as drawn. */
function drawn(piece) {
  const row = byNode.get(piece.node);
  if (row.group !== "edge" || !row.slant) return { slant: 0, odd: -1 };
  const lone = [1, 2, 4, 8].includes(row.mask) ? row.mask : 15 - row.mask;
  return { slant: turnMask(row.slant, piece.turn), odd: Math.log2(turnMask(lone, piece.turn)) };
}
/** Neighbouring pieces of a ground, `wide` to a row, agree on how a seam crosses their shared border. */
function agree(ground, wide, name) {
  let slanted = 0;
  ground.forEach((piece, index) => {
    const here = drawn(piece);
    for (const [step, mine, theirs] of [[1, 1, 3], [wide, 2, 0]]) {
      if (step === 1 && index % wide === wide - 1) continue;
      const other = ground[index + step];
      if (!other) continue;
      const there = drawn(other), crossing = here.slant >> mine & 1;
      assert.equal(crossing, there.slant >> theirs & 1, `${name}: ${piece.node} and ${other.node} at ${piece.x},${piece.z}`);
      if (!crossing) continue;
      slanted++;
      assert.equal((here.odd - mine + 4) % 4, (there.odd - theirs + 4) % 4, `${name}: ${piece.node} and ${other.node}`);
    }
  });
  return slanted;
}
/** Every pair of covers that meet in a cover map, side by side or across a corner. */
function meetings(covers) {
  const met = new Set();
  covers.forEach((row, z) => row.forEach((cover, x) => {
    for (const [dx, dz] of [[1, 0], [0, 1], [1, 1], [1, -1]]) {
      const other = covers[z + dz]?.[x + dx];
      if (other && other !== cover) met.add(key(cover, other));
    }
  }));
  return met;
}
/** Scatter stands only where the stated densities and the two placement rules put it. */
function placedByDensity(map, name) {
  const table = { ...FIRST_DENSITY.temperate, ...DENSITY.desert, ...DENSITY.wetland };
  for (const piece of map.scatter) {
    const x = Math.floor(piece.x), z = Math.floor(piece.z), cover = map.covers[z][x], kind = byNode.get(piece.node).kind;
    const near = reach => map.covers.slice(Math.max(0, z - reach), z + reach + 1)
      .flatMap(row => row.slice(Math.max(0, x - reach), x + reach + 1));
    if (kind === "palm") {
      assert.ok(["dune", "hardpan"].includes(cover) && near(2).includes("oasis"), `${name}: palm at ${x},${z}`);
    } else {
      assert.ok((table[cover] ?? []).some(entry => entry.kind === kind), `${name}: ${piece.node} on ${cover}`);
    }
    if (kind === "lilypads") assert.ok(near(1).every(other => other === "bog"), `${name}: lily pads at ${x},${z}`);
    assert.ok(byNode.get(piece.node).group === "scatter");
  }
}

test("ART-08 the sample maps draw from the kit alone, the same for the same seed", () => {
  const known = new Set(rows.map(row => row.node));
  for (const landform of landforms) {
    for (let seed = 1; seed <= 12; seed++) {
      const map = sampleMap(landform, 16, seed, catalogue);
      assert.deepEqual(sampleMap(landform, 16, seed, catalogue), map);
      assert.equal(map.undrawn, 0, `${landform} seed ${seed}`);
      assert.equal(map.ground.length, 17 * 17);
      agree(map.ground, 17, `${landform} seed ${seed}`);
      for (const piece of [...map.ground, ...map.scatter]) assert.ok(known.has(piece.node), piece.node);
      placedByDensity(map, `${landform} seed ${seed}`);
      assert.equal(map.covers[Math.floor(map.stand.z)][Math.floor(map.stand.x)], OPEN[landform]);
    }
    assert.notDeepEqual(coverMap(landform, 16, 1, pairsIn(catalogue)), coverMap(landform, 16, 2, pairsIn(catalogue)));
    // The sample the kit page shows holds every cover and every scatter kind of its landform.
    const shown = sampleMap(landform, 16, SEEDS.map[landform], catalogue);
    assert.deepEqual(new Set(shown.covers.flat()), new Set(COVERS[landform]));
    assert.deepEqual(new Set(shown.scatter.map(piece => byNode.get(piece.node).kind)), new Set(SCATTER[landform]));
    // Every scatter kind stands somewhere in the densities of its landform, palms by the oasis.
    const placed = new Set(Object.values(DENSITY[landform]).flat().map(({ kind }) => kind));
    if (landform === "desert") placed.add("palm");
    assert.deepEqual(placed, new Set(SCATTER[landform]));
  }
  assert.ok(PALMS > 0 && PALMS < 1);
});

test("ART-08 where each landform meets temperate land every link of the card shows, without a seam", () => {
  const known = new Set(both.pieces.map(row => row.node));
  for (const landform of landforms) {
    for (let seed = 1; seed <= 12; seed++) {
      const map = meetSample(landform, 16, seed, both);
      assert.deepEqual(meetSample(landform, 16, seed, both), map);
      assert.equal(map.undrawn, 0, `${landform} meet seed ${seed}`);
      agree(map.ground, 17, `${landform} meet seed ${seed}`);
      for (const piece of [...map.ground, ...map.scatter]) assert.ok(known.has(piece.node), piece.node);
      placedByDensity(map, `${landform} meet seed ${seed}`);
      const met = meetings(map.covers);
      for (const [a, b] of CROSS[landform]) assert.ok(met.has(key(a, b)), `${landform} meet seed ${seed}: ${a} and ${b}`);
      // Temperate land lies to the west, the landform to the east.
      assert.equal(map.covers[8][0] === "grass" || map.covers[8][0] === "forest" || map.covers[8][0] === "bank", true);
      assert.equal(map.covers[0][15] === OPEN[landform] || COVERS[landform].includes(map.covers[0][15]), true);
    }
    assert.notDeepEqual(meetMap(landform, 16, 1, pairsIn(both)), meetMap(landform, 16, 2, pairsIn(both)));
  }
});

test("ART-08 the stress field is 256 x 256, drawable, and the same for the same seed", () => {
  assert.equal(STRESS_SIZE, 256);
  for (const landform of landforms) {
    const field = stressField(landform, STRESS_SEED, catalogue);
    assert.equal(JSON.stringify(stressField(landform, STRESS_SEED, catalogue)), JSON.stringify(field));
    assert.notEqual(JSON.stringify(stressField(landform, STRESS_SEED + 1, catalogue).covers), JSON.stringify(field.covers));
    assert.equal(field.covers.length, 256);
    assert.equal(field.ground.length, 257 * 257);
    assert.equal(field.undrawn, 0);
    assert.ok(agree(field.ground, 257, `${landform} field`) > 100, "the field has diagonal runs");
    const trees = field.scatter.filter(piece => TREES.includes(byNode.get(piece.node).kind)).length;
    assert.equal(field.perTile.trees, trees / 65536);
    assert.equal(field.perTile.scatter, field.scatter.length / 65536);
    assert.ok(trees > 0 && trees < field.scatter.length);
    assert.deepEqual(new Set(field.scatter.map(piece => byNode.get(piece.node).kind)), new Set(SCATTER[landform]));
    assert.deepEqual(scatterOf(field.covers, STRESS_SEED, catalogue), field.scatter);
  }
});

test("ART-08 the edge cases need every shape of every pair at every turn", () => {
  assert.ok(EDGE_PATTERN.every(line => line.length === EDGE_PATTERN[0].length));
  for (const landform of landforms) {
    const patches = edgePatches(both, landform, 1);
    assert.equal(patches.undrawn, 0);
    assert.equal(patches.pairs.length, 10 + CROSS[landform].length);
    for (const [first, second] of patches.pairs) {
      const shown = patches.pieces.filter(piece => piece.label === `${first}-${second}`);
      const turns = shape => new Set(shown.filter(piece => byNode.get(piece.node).shape === shape).map(piece => piece.turn));
      for (const shape of Object.keys(catalogue.shapes)) {
        assert.equal(turns(shape).size, shape === "c2d" ? 2 : 4, `${first}-${second} ${shape}`);
      }
      assert.ok(agree(shown.map(({ label: _, ...piece }) => piece), EDGE_PATTERN[0].length + 1, `${first}-${second}`) > 0);
    }
  }
});

test("ART-08 every piece has a view on the kit page", () => {
  const shown = new Set();
  for (const landform of landforms) for (const group of ["cover", "edge", "scatter"]) {
    for (const piece of pieceSheet(catalogue, group, landform).pieces) shown.add(piece.node);
  }
  for (const group of ["cover", "scatter"]) {
    for (const piece of pieceSheet(catalogue, group, "coast").pieces) shown.add(piece.node);
  }
  for (const piece of pieceSheet(catalogue, "scatter", "valley").pieces) shown.add(piece.node);
  assert.deepEqual(shown, new Set(rows.map(row => row.node)));
});

test("ART-08 the kit stays out of the scene and out of the production build", () => {
  // No module outside the kit page names the kit's files.
  const source = fileURLToPath(new URL("src/", frontend));
  const files = readdirSync(source, { recursive: true, withFileTypes: true }).filter(entry => entry.isFile());
  for (const entry of files) {
    const path = `${entry.parentPath}/${entry.name}`.replaceAll("\\", "/");
    if (path.includes("/src/kits/lands/")) continue;
    assert.ok(!/lands\.(glb|catalogue|record)|kits-lands|kits\/lands/.test(readFileSync(path, "utf8")), path);
  }
  assert.ok(!readFileSync(new URL("index.html", frontend), "utf8").includes("kits"));
  assert.ok(!existsSync(new URL("public/clay/lands.glb", frontend)));
  // `vite build` has one entry and copies only public/; a built dist holds nothing of the kit.
  const dist = new URL("dist/", frontend);
  if (existsSync(dist)) {
    const built = readdirSync(dist, { recursive: true }).map(String);
    assert.deepEqual(built.filter(name => /lands|kits/.test(name)), []);
  }
});

test("VIS-04 keeps the first three coast rows and existing choices and seeds", () => {
  const old = { ...catalogue, pieces: rows.filter(row => landforms.includes(row.landform)) };
  // SHA of the parsed ART-08 catalogue at 69a9ea8, before the three study rows.
  assert.equal(createHash("sha256").update(JSON.stringify(old)).digest("hex"),
    "da58fa840304df4d5a7c66cc985552ca78a004f3471a4e915ab911a427d95397");
  assert.deepEqual(rows.slice(old.pieces.length, old.pieces.length + 3).map(row => row.node),
    ["cover_tidepool_a", "seastack_a", "kelp_a"]);
  const before = joined(old, first.catalogue);
  for (const landform of landforms) {
    assert.deepEqual(sampleMap(landform, 16, SEEDS.map[landform], both), sampleMap(landform, 16, SEEDS.map[landform], before));
    assert.deepEqual(meetSample(landform, 16, SEEDS.meet[landform], both), meetSample(landform, 16, SEEDS.meet[landform], before));
  }
  for (const row of rows.filter(row => row.landform === "coast")) {
    for (const suffix of Object.values(stops)) {
      const node = row.node + suffix;
      const { attributes } = lands.primitive(node);
      const positions = lands.values(attributes.POSITION);
      const foot = Math.min(...positions.map(p => p[1]));
      assert.ok(positions.every(([x, , z]) => Math.max(Math.abs(x), Math.abs(z)) <= 0.5), node);
      if (row.group === "scatter") {
        assert.equal(row.stands_on, "sand");
        assert.equal(foot, 0, node);
      } else {
        const sand = first.catalogue.covers.find(cover => cover.cover === "sand");
        assert.ok(foot < sand.level, node);
        assert.ok(lands.values(attributes._GLAZE).some(([v]) => v === 1), node);
      }
    }
  }
});

test("VIS-04 all turns of the pool fit the sand swatches and both shoreline directions at each stop", () => {
  // Place the pool just inland, with the beach opening to the west and then to
  // the east. Compare the actual GLB borders in world order on all four sides.
  for (const strip of [["shallows", "sand", "sand", "sand"], ["sand", "sand", "sand", "shallows"]]) {
    const { pieces } = groundIn([strip, strip, strip, strip], SHORE_SEED, both);
    const middle = 2 * 5 + 2;
    for (const piece of pieces) {
      if (byNode.get(piece.node).kind === "sand") continue;
      const original = { ...piece };
      pressPool(piece, 1);
      assert.deepEqual(piece, original);
    }
    for (let turn = 0; turn < 4; turn++) {
      const pool = { ...pieces[middle] };
      pressPool(pool, turn);
      assert.equal(pool.node, "cover_tidepool_a");
      assert.equal(pool.turn, turn);
      for (const suffix of Object.values(stops)) {
        const profiles = borders(lands, pool.node + suffix);
        for (const [side, step] of [-5, 1, 5, -1].entries()) {
          const other = pieces[middle + step];
          const mine = profiles[(side + 4 - pool.turn) % 4];
          const theirs = borders(first, other.node + suffix)[(side + 6 - other.turn) % 4].reverse();
          assert.equal(mine.length, theirs.length);
          mine.forEach((values, i) => values.forEach((value, k) => {
            const opposite = k === 0 ? 1 - theirs[i][k] : theirs[i][k];
            assert.ok(Math.abs(value - opposite) < (k === 6 ? 0.01 : 1e-4),
              `turn ${turn} side ${side} at ${other.node}${suffix}`);
          }));
        }
      }
    }
  }
});

test("VIS-04 seeded shore and dense repeat use only sand interiors, with no map symbols or pickups", () => {
  for (const repeat of [false, true]) {
    const map = coastSample(repeat, SHORE_SEED, both);
    assert.deepEqual(map, coastSample(repeat, SHORE_SEED, both));
    assert.notDeepEqual(map.ground, coastSample(repeat, SHORE_SEED + 1, both).ground);
    assert.equal(map.undrawn, 0);
    assert.equal(map.ground.length, 17 * 17);
    assert.deepEqual(new Set(map.covers.flat()), new Set(["sand", "shallows"]));
    agree(map.ground, 17, "coast");
    const pools = map.ground.filter(p => p.node === "cover_tidepool_a");
    assert.equal(pools.length, repeat ? 12 : 4);
    if (repeat) assert.deepEqual(new Set(pools.map(p => p.turn)), new Set([0, 1, 2, 3]));
    for (const { x, z } of pools) {
      for (const i of [x - 1, x]) for (const j of [z - 1, z]) assert.equal(map.covers[j][i], "sand");
    }
    for (const piece of map.scatter) {
      assert.equal(byNode.get(piece.node).group, "scatter");
      assert.equal(map.covers[Math.floor(piece.z)][Math.floor(piece.x)], "sand");
    }
    assert.equal(map.scatter.filter(p => p.node === "seastack_a").length, repeat ? 12 : 8);
    assert.equal(map.scatter.filter(p => p.node === "kelp_a").length, repeat ? 36 : 22);
    // A conservative upper bound counts even offscreen instances, every
    // shadow caster twice, and the lens's full-screen triangle.
    for (const stop of Object.keys(stops)) {
      const cost = p => byNode.get(p.node).triangles[stop];
      const sum = pieces => pieces.reduce((n, p) => n + cost(p), 0);
      assert.ok(sum(map.ground) + 2 * sum(map.scatter) + 1 <= 400000, stop);
    }
  }
});

test("VIS-10 keeps every Tideline row and board while adding only three decorative scatter kinds", () => {
  const baseline = { ...catalogue, pieces: rows.slice(0, 474) };
  // Full parsed lands catalogue from VIS-04, including the coast swatch and scatter.
  assert.equal(createHash("sha256").update(JSON.stringify(baseline)).digest("hex"),
    "e26feb379877d8940b24c238341a7913f16222a6b934281274ae0462cff0930a");
  for (const repeat of [false, true]) {
    assert.deepEqual(coastSample(repeat, SHORE_SEED, both), coastSample(repeat, SHORE_SEED, joined(baseline, first.catalogue)));
  }
  const added = rows.slice(baseline.pieces.length, 477);
  assert.deepEqual(added.map(row => row.node), ["reef_a", "marram_a", "shells_a"]);
  const sheet = pieceSheet(catalogue, "scatter", "coast");
  assert.equal(sheet.pieces.length, 5);
  for (const row of added) {
    assert.equal(row.landform, "coast");
    assert.equal(row.group, "scatter");
    assert.equal(row.stands_on, "sand");
    assert.equal(sheet.pieces.filter(p => p.node === row.node).length, 1);
    for (const [stop, suffix] of Object.entries(stops)) {
      const { attributes } = lands.primitive(row.node + suffix);
      const points = lands.values(attributes.POSITION);
      const pigment = lands.values(attributes.COLOR_0);
      assert.ok(new Set(pigment.map(rgb => rgb.join())).size > 1, row.node + suffix);
      assert.equal(points.length, pigment.length);
      assert.equal(points.length, lands.values(attributes._GLAZE).length);
      assert.ok(row.triangles[stop] <= { close: 1100, mid: 300, map: 36 }[stop], row.node + suffix);
    }
  }
});

test("VIS-11 preserves the complete VIS-10 catalogue and adds nine grounded valley pieces", () => {
  const old = { ...catalogue, pieces: rows.slice(0, 477) };
  assert.equal(createHash("sha256").update(JSON.stringify(old)).digest("hex"),
    "3aac87a0962a8d7e1654a6c19a1988715b492e97867bba23773981520201b971");
  const added = rows.slice(477);
  assert.deepEqual(added.map(row => row.kind),
    ["firspire", "bracken", "toadstools", "crag", "ledge", "scree", "cascade", "riffle", "iris"]);
  const sheet = pieceSheet(catalogue, "scatter", "valley");
  assert.deepEqual(sheet.pieces.map(piece => piece.node), added.map(row => row.node));
  for (const row of added) {
    assert.equal(row.landform, "valley");
    assert.equal(row.group, "scatter");
    for (const suffix of Object.values(stops)) {
      const { attributes } = lands.primitive(row.node + suffix);
      const points = lands.values(attributes.POSITION);
      const pigment = lands.values(attributes.COLOR_0);
      assert.ok(Math.min(...points.map(p => p[1])) === 0, row.node + suffix);
      assert.ok(new Set(pigment.map(rgb => rgb.join())).size > 1, row.node + suffix);
      assert.equal(points.length, pigment.length);
      assert.equal(points.length, lands.values(attributes._GLAZE).length);
    }
  }
});
