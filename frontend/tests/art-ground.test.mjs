import assert from "node:assert/strict";
import { test } from "node:test";
import * as THREE from "three";
import { example } from "./lib/env.mjs";
import { bank, covers, terrainField } from "../src/render3d/field.ts";
import { buildGround } from "../src/render3d/surface.ts";

const maps = [["W~F.S", "~W^,C", "M~.MW"], example().map.rows, ["~~~~~", "~.,.~", "~~~.~", "~,~~~", "~~~~~"]];

test("ART-02 a land tile centre is one clay over level ground; a sea centre is the full bed", () => {
  for (const rows of maps) {
    const field = terrainField(rows);
    rows.forEach((row, z) => [...row].forEach((symbol, x) => {
      const { cover, sea, y } = field.sample(x + 0.5, z + 0.5);
      assert.ok(Math.abs(cover.reduce((sum, share) => sum + share) - 1) < 1e-12);
      assert.equal(cover[0], sea);
      if (symbol === "~") {
        assert.ok(sea >= 0.7 && y === -1.09);
        return;
      }
      const own = Math.max(...cover.slice(1));
      assert.ok(sea <= 0.3 && y === 0 && Math.abs(own + sea - 1) < 1e-12, `${symbol} at ${x},${z}`);
      const lead = covers[cover.indexOf(own)];
      assert.equal(lead, symbol === "C" ? "^" : symbol === "F" ? "," : symbol);
    }));
  }
  assert.ok(bank(0.3) === 0);
  assert.equal(bank(0.7), -1.09);
});

test("ART-02 the ground sheet is closed: every border point of a leaf is one of its corners", () => {
  for (const rows of maps) {
    const field = terrainField(rows);
    const { geometry, material } = buildGround(field, new THREE.MeshBasicMaterial());
    const pos = geometry.attributes.position, index = geometry.index;
    const edges = new Map();
    for (let i = 0; i < index.count; i += 3) for (let k = 0; k < 3; k++) {
      const a = index.getX(i + k), b = index.getX(i + (k + 1) % 3);
      const key = Math.min(a, b) + ":" + Math.max(a, b);
      edges.set(key, (edges.get(key) ?? 0) + 1);
    }
    // An edge used once lies on the outline of the sheet, one tile outside the map.
    for (const [key, uses] of edges) {
      assert.ok(uses <= 2);
      if (uses === 2) continue;
      const [a, b] = key.split(":").map(Number);
      const outline = (at) => pos.getX(at) === -1 || pos.getX(at) === field.width + 1
        || pos.getZ(at) === -1 || pos.getZ(at) === field.height + 1;
      assert.ok(outline(a) && outline(b), key);
    }
    // Triangles cover the sheet exactly once and face up.
    let area = 0;
    for (let i = 0; i < index.count; i += 3) {
      const [a, b, c] = [0, 1, 2].map(k => index.getX(i + k));
      const turn = (pos.getZ(b) - pos.getZ(a)) * (pos.getX(c) - pos.getX(a))
        - (pos.getX(b) - pos.getX(a)) * (pos.getZ(c) - pos.getZ(a));
      assert.ok(turn > 0);
      area += turn / 2;
    }
    assert.ok(Math.abs(area - (field.width + 2) * (field.height + 2)) < 1e-6);
    geometry.dispose();
    material.dispose();
  }
});
