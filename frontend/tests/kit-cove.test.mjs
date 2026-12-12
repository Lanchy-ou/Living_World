import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { CAMERAS, coverAt, coveLayout, MARGIN, PATHS, SEED, SIZE } from "../src/kits/lands/coveLayout.ts";
import { PAPER, pressBeach, SPAN } from "../src/kits/lands/covePress.ts";
import { joined } from "../src/kits/lands/layout.ts";

const read = file => readFileSync(new URL("../" + file, import.meta.url), "utf8");
const catalogue = name => JSON.parse(read("specimens/clay/" + name + ".catalogue.json"));
const terrain = joined(catalogue("lands"), catalogue("biomes"));
const rows = new Map([...terrain.pieces, ...catalogue("village")].map(row => [row.node, row]));
const board = coveLayout(terrain);

test("VIS-10 the three clays meet only along authored edges and the seed reproduces the board", () => {
  assert.deepEqual(board, coveLayout(terrain, SEED));
  assert.notDeepEqual(board.ground, coveLayout(terrain, SEED + 1).ground);
  assert.equal(board.undrawn, 0);
  assert.equal(board.ground.length, (SIZE + 1) ** 2);
  const pools = board.ground.filter(piece => piece.node === "cover_tidepool_a");
  assert.equal(pools.length, 3);
  for (const { x, z } of pools) {
    for (const i of [x - 1, x]) for (const j of [z - 1, z]) assert.equal(board.covers[j][i], "sand");
  }
  assert.deepEqual(new Set(board.covers.flat()), new Set(["sand", "grass", "shallows"]));
  for (const { node } of board.ground) assert.ok(rows.has(node), node);
});

test("VIS-10 the cove uses actual meshes from both rounds and the piers meet", () => {
  const count = new Map();
  for (const [group, ground] of [["reef", "shallows"], ["grass", "grass"], ["sand", "sand"]]) {
    for (const { node, x, z } of board[group]) {
      const row = rows.get(node);
      assert.ok(row?.instancable, node);
      assert.equal(coverAt(x - MARGIN, z - MARGIN), ground, node);
      for (const stop of ["close", "mid", "map"]) assert.ok(row.triangles[stop] > 0);
      count.set(node, (count.get(node) ?? 0) + 1);
    }
  }
  for (const id of ["seastack_a", "kelp_a", "quay_pier", "net_rack", "marram_a", "shells_a", "reef_a",
    "shore_cottage", "harbour_beacon", "beached_hull"]) assert.ok(count.has(id), id);
  const decks = board.reef.filter(piece => piece.node === "quay_pier");
  assert.equal(decks.length, 2);
  assert.deepEqual(decks[1], { ...decks[0], x: decks[0].x + rows.get("quay_pier").footprint[0] });
  assert.equal(count.get("shore_cottage"), 2);
  for (const [x, z] of Object.values(CAMERAS)) assert.notEqual(coverAt(x, z), "shallows");
});

test("VIS-10 the continuous stamp follows the beach and leaves open water unpaved", () => {
  const stamp = pressBeach(SEED);
  assert.equal(stamp.length, 4 * PAPER ** 2);
  assert.deepEqual(stamp, pressBeach(SEED));
  const varied = pressBeach(SEED + 1);
  const channel = (x, z, k) => (Math.floor(z * PAPER / SPAN) * PAPER + Math.floor(x * PAPER / SPAN)) * 4 + k;
  let variation = 0;
  for (let i = 0; i < stamp.length; i += 4) {
    if (stamp[i] !== varied[i]) variation++;
    if (stamp[i + 2] === 255 && stamp[i + 3]) assert.fail("lane extends over open water");
  }
  assert.ok(variation > 0);
  for (const line of PATHS) for (const [x, z] of line) {
    assert.notEqual(coverAt(x, z), "shallows");
    assert.ok(stamp[channel(x, z, 3)] > 200, [x, z].join(", "));
  }
  for (const [x, z, value] of [[0.5, 0.5, 255], [5.92, 12.84, 128], [7.5, 9.5, 0]]) {
    assert.equal(stamp[channel(x, z, 2)], value);
  }
  // The land-to-sand blend spans the old tile boundary without a reset.
  const left = channel(5, 8.5, 2);
  assert.ok(stamp[left] > 0 && stamp[left] < 128);
  assert.ok(Math.abs(stamp[left] - stamp[left - 4]) <= 2);
});

test("VIS-10 only the dev page composes the shore and port libraries", () => {
  const page = read("kits-cove.html");
  assert.match(page, /data-lands="lands" data-harbour="village"/);
  assert.match(page, /data-files="specimens\/clay\/"/);
  assert.match(page, /Non-replay/);
  assert.doesNotMatch(read("index.html"), /kits-cove|kits\/lands|specimens/);
});
