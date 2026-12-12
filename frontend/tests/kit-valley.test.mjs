import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { YAW } from "../src/render3d/field.ts";
import { joined } from "../src/kits/lands/layout.ts";
import { casting, coverAt, heightAt, MARGIN, SEED, SIZE, SPAN, valleyLayout } from "../src/kits/lands/valleyLayout.ts";
import { slope, trail, trailCover, trailLayout } from "../src/kits/lands/valleyTrail.ts";
import { floorMarks, GRID, PAPER, relief } from "../src/kits/lands/valleyMarks.ts";

const read = file => readFileSync(new URL("../" + file, import.meta.url), "utf8");
const kit = name => JSON.parse(read("specimens/clay/" + name + ".catalogue.json"));
const terrain = joined(kit("lands"), kit("biomes"));
const rows = new Map(terrain.pieces.map(row => [row.node, row]));
const board = valleyLayout(terrain);

test("VIS-11 one continuous stream reaches the lake and every dual-grid corner has a piece", () => {
  assert.deepEqual(board, valleyLayout(terrain, SEED));
  assert.notDeepEqual(board.ground, valleyLayout(terrain, SEED + 1).ground);
  assert.equal(board.undrawn, 0);
  assert.equal(board.ground.length, (SIZE + 1) ** 2);
  assert.deepEqual(new Set(board.covers.flat()), new Set(["water", "bank", "grass", "forest"]));
  const falls = board.scatter.find(p => p.node === "cascade_a");
  const wet = new Set();
  board.covers.forEach((line, z) => line.forEach((tile, x) => {
    if (tile === "water") wet.add(x + z * SIZE);
  }));
  const queue = [Math.floor(falls.x) + Math.floor(falls.z) * SIZE];
  assert.ok(wet.delete(queue[0]));
  for (const cell of queue) {
    const x = cell % SIZE;
    const steps = [-SIZE, SIZE];
    if (x > 0) steps.push(-1);
    if (x + 1 < SIZE) steps.push(1);
    for (const step of steps) {
      if (wet.delete(cell + step)) queue.push(cell + step);
    }
  }
  assert.equal(wet.size, 0);
});

test("VIS-11 each piece stands on its stated cover or the grass shelf directly under its roots", () => {
  const kinds = new Set();
  let onRock = 0;
  for (const p of board.scatter) {
    const row = rows.get(p.node);
    const x = p.x - MARGIN, z = p.z - MARGIN;
    const tile = coverAt(x, z);
    const shelf = board.scatter.find(ledge => ledge.node === "ledge_a" && ledge.x === p.x && ledge.z === p.z);
    if (p.node === "firspire_a" && shelf) {
      assert.equal(p.height, shelf.height + .65 * shelf.scale - .03);
      onRock++;
    } else {
      assert.ok(row.stands_on.split(", ").includes(tile), [p.node, x, z, tile].join(" "));
      assert.ok(p.height <= heightAt(x, z) + .006);
    }
    if (row.landform === "valley") kinds.add(p.node);
  }
  assert.equal(onRock, 4);
  assert.deepEqual(kinds, new Set(terrain.pieces.filter(row => row.landform === "valley").map(row => row.node)));
});

test("VIS-11 hills meet level water and the two floor textures repeat exactly for one seed", () => {
  const field = relief();
  assert.equal(field.length, GRID * GRID * 4);
  assert.deepEqual(relief(), field);
  let high = 0;
  for (let i = 0; i < GRID * GRID; i++) {
    const x = (i % GRID + .5) * SPAN / GRID, z = (Math.floor(i / GRID) + .5) * SPAN / GRID;
    const h = heightAt(x, z);
    if (coverAt(x, z) === "water") assert.equal(h, 0);
    assert.ok(Math.abs(field[4 * i] / 127.5 - h) <= 1 / 255);
    high = Math.max(high, h);
  }
  assert.ok(high > 1);
  const stamp = floorMarks(SEED, board.scatter);
  assert.equal(stamp.length, PAPER * PAPER * 4);
  assert.deepEqual(floorMarks(SEED, board.scatter), stamp);
  assert.notDeepEqual(floorMarks(SEED + 1, board.scatter), stamp);
});

test("VIS-11 the standard camera stays below 400k triangles including a shadow redraw", () => {
  // At the last Close zoom the culler includes another 0.9 on each projected
  // side. A unit square about each lattice point adds one rotated tile to the
  // rectangle's width and depth. The disjoint squares bound every possible pan.
  const tile = Math.abs(Math.sin(YAW)) + Math.abs(Math.cos(YAW));
  const width = 10.75 * 1.6 + 1.8, depth = (10.75 + 1.8) * Math.SQRT2;
  // Include the full height range of each relief texture. On the trail
  // reserve a whole resident budget for both ordinary and shadow draws.
  for (const [scene, rise, resident] of [[board, 2, 0], [trailLayout(terrain, SEED), 4, 15000]]) {
    const corners = Math.floor((width + tile) * (depth + tile + rise));
    for (const stop of ["close", "mid", "map"]) {
      const cost = p => rows.get(p.node).triangles[stop];
      const ground = stop === "close" ? corners * Math.max(...scene.ground.map(cost))
        : scene.ground.reduce((total, p) => total + cost(p), 0);
      const scenery = scene.scatter.reduce((sum, p) => sum + cost(p) * (casting.has(p.node) ? 2 : 1), 0);
      assert.ok(ground + scenery + 2 * resident + 1 <= 400000, [stop, ground, scenery].join(" "));
    }
  }
});

test("VIS-11 the non-replay page is isolated from the production entry", () => {
  const page = read("kits-valley.html");
  assert.match(page, /Non-replay/);
  assert.match(page, /data-files="specimens\/clay\/"/);
  assert.doesNotMatch(read("index.html"), /kits-valley|kits\/lands|specimens/);
});

test("VIS-11 the trail footprint stays on grass and climbs continuously to the overlook", () => {
  const mountain = trailLayout(terrain, SEED);
  assert.equal(mountain.undrawn, 0);
  assert.equal(trail.length, 24);
  const reliefMap = relief(true), paint = floorMarks(SEED, mountain.scatter, true);
  const seen = new Set();
  for (const [i, p] of trail.entries()) {
    assert.equal(trailCover(p.x, p.z), "grass");
    const h = slope(p.x, p.z);
    const cell = Math.floor(p.z * GRID / SPAN) * GRID + Math.floor(p.x * GRID / SPAN);
    assert.ok(Math.abs(reliefMap[cell * 4] / 63.75 - h) < .055);
    const ink = Math.floor(p.z * PAPER / SPAN) * PAPER + Math.floor(p.x * PAPER / SPAN);
    assert.ok(paint[ink * 4 + 3] >= 128);
    seen.add([p.x, p.z].join());
    if (i) {
      const prev = trail[i - 1];
      assert.equal(Math.abs(prev.x - p.x) + Math.abs(prev.z - p.z), 1);
      assert.ok(slope(prev.x, prev.z) < h);
    }
    for (const piece of mountain.scatter) {
      assert.ok(Math.hypot(piece.x - MARGIN - p.x, piece.z - MARGIN - p.z) > .5, piece.node);
    }
  }
  assert.equal(seen.size, trail.length);
  for (const p of mountain.scatter) {
    const tile = trailCover(p.x - MARGIN, p.z - MARGIN);
    assert.ok(rows.get(p.node).stands_on.split(", ").includes(tile), [p.node, p.x, p.z, tile].join(" "));
  }
});
