// FE-06 on the bundled craft run (public/examples/craft-scripted.json, display/0.3): a
// recorded file, not a hand-made one. Its three residents share one tile for most of the
// run, next to the fire and the shelter site, which the hand fixture never does.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { shelterBeds } from "../src/render3d/entities.ts";
import { hasEntities, libraryCatalogue } from "../src/render3d/entityRows.ts";
import { YAW, terrainField } from "../src/render3d/field.ts";
import { residentPlacement } from "../src/render3d/placement.ts";
import { FRAME } from "../src/render3d/residents/placement.ts";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { standIn } from "./fixtures/fe06/standin.mjs";
import { validator } from "./lib/env.mjs";

const clay = new URL("../public/clay/", import.meta.url);
const rows = JSON.parse(readFileSync(new URL("library.record.json", clay)))[0].specimens;
const catalogue = libraryCatalogue(rows);
const read = validator.validateText(readFileSync(new URL("../public/examples/craft-scripted.json", import.meta.url), "utf8"));
assert.ok(read.ok, read.ok ? "" : read.error.message);
const craft = read.bundle;
const beds = shelterBeds(standIn(new URL("library.glb", clay)).scene, catalogue);
const sample = createResidentModel(craft, residentPlacement(terrainField(craft.map.rows)), beds);
const centre = tile => ({ x: tile.x + 0.5, z: tile.y + 0.5 });
const CLEAR = 0.2;
/** Whether a map point is inside a frame's outline with the room a body needs. */
const inFrame = (point, middle) => {
  const dx = point.x - middle.x, dz = point.z - middle.z;
  const u = dx * Math.cos(YAW) - dz * Math.sin(YAW), v = dx * Math.sin(YAW) + dz * Math.cos(YAW);
  return Math.abs(u) < FRAME.halfWidth + CLEAR - 1e-9 && Math.abs(v) < FRAME.halfDepth + CLEAR - 1e-9;
};
const frameRow = frame => frame.entities.find(row => row.archetype_id === "shelter_site" || row.archetype_id === "shelter");
/** The node of the frame's sculpt in this frame. */
const sculptOf = frame => {
  const row = frameRow(frame);
  return row && catalogue.sculpt(row, frame.entities.filter(other => other.where.kind === "in" && other.where.id === row.id).length).node;
};

test("the craft run is a display/0.3 file that the library draws whole, with no marker", () => {
  assert.equal(craft.replay_schema_version, "display/0.3");
  assert.ok(hasEntities(craft));
  const seen = new Set();
  for (const frame of craft.frames) {
    for (const row of frame.entities.filter(row => row.where.kind === "tile")) {
      const inside = frame.entities.filter(other => other.where.kind === "in" && other.where.id === row.id).length;
      const sculpt = catalogue.sculpt(row, inside);
      assert.notEqual(sculpt.kind, "marker", `${row.archetype_id} at ${frame.tick}`);
      if (row.kind !== "item" && row.kind !== "feature") seen.add(sculpt.node);
    }
    // A carried row has a sculpt for the hand.
    for (const row of frame.entities.filter(row => row.where.kind === "held")) assert.ok(catalogue.carried(row), row.archetype_id);
  }
  // The fire is lit and burns down; the site is marked, stocked, worked and finished (spec §3, §5).
  assert.deepEqual([...seen].filter(node => node.includes("campfire")), ["structure_campfire_burning", "structure_campfire_embers"]);
  assert.deepEqual([...seen].filter(node => node.includes("shelter")), ["structure_shelter_site_marked",
    "structure_shelter_site_stocked", "structure_shelter_site_worked", "structure_shelter_site_nearly_done", "structure_shelter_built"]);
});

test("the craft run shows every work stance, and its sleeper lies in the finished shelter", () => {
  const stances = new Set(), rules = new Set();
  for (const { tick } of craft.frames) for (const view of sample(tick, 1, false)) {
    if (view.stance) { stances.add(view.stance); rules.add(view.rule); }
  }
  assert.deepEqual([...stances].sort(), ["build", "combine", "gather", "light", "strike"]);
  for (const rule of ["gather_deposit", "knap_flake", "twist_cord", "make_stone_axe", "cut_wood_with_axe", "light_fire",
    "shape_pot", "mark_shelter_site"]) assert.ok(rules.has(rule), rule);
  // Ella's last sleep settles as sleep_in_shelter, from the tile next to the shelter.
  const tick = craft.frames.findLast(frame => frame.residents[0].active_action?.action_type === "sleep").tick;
  const shelter = centre(frameRow(craft.frames[tick]).position), ella = sample(tick, 1, false)[0];
  assert.equal(sculptOf(craft.frames[tick]), "structure_shelter_built");
  assert.equal(ella.pose, "sleeping");
  assert.deepEqual(ella.tile, { x: frameRow(craft.frames[tick]).position.x - 1, y: frameRow(craft.frames[tick]).position.y });
  assert.ok(Math.hypot(ella.position.x - shelter.x, ella.position.z - shelter.z) < 0.3, "under the roof");
  // Her earlier sleep, in the open, is where she stands.
  const open = craft.frames.find(frame => frame.residents[0].active_action?.action_type === "sleep").tick;
  assert.deepEqual(sample(open, 1, false)[0].position, centre(sample(open, 1, false)[0].tile));
});

test("three builders of one tile stand side by side outside the frame and face in", () => {
  const busy = craft.frames.filter(frame => frame.residents.every(resident => resident.active_action?.action_type === "contribute"));
  assert.ok(busy.length >= 3);
  for (const frame of busy) {
    const site = centre(frameRow(frame).position), views = sample(frame.tick, 1, false);
    assert.equal(new Set(views.map(view => `${view.tile.x},${view.tile.y}`)).size, 1, "one tile");
    for (const view of views) {
      assert.equal(view.stance, "build");
      assert.ok(!inFrame(view.position, site), `${view.id} at ${frame.tick}`);
      const yaw = Math.atan2(site.x - view.position.x, site.z - view.position.z);
      assert.ok(Math.abs(view.yaw - yaw) < 1e-9);
    }
  }
});

test("through the whole run no figure stands in the frame and no two stand in one spot", () => {
  let reached = 0;
  for (const frame of craft.frames) {
    const views = sample(frame.tick, 1, false), row = frameRow(frame);
    for (const view of views) {
      if (!row || view.pose === "sleeping") continue;
      assert.ok(!inFrame(view.position, centre(row.position)), `${view.id} at ${frame.tick}`);
      // The frame reaches into the tile next to it, where the three stand.
      if (inFrame(centre(view.tile), centre(row.position))) reached++;
    }
    for (const [i, a] of views.entries()) for (const b of views.slice(i + 1)) {
      const apart = Math.hypot(a.position.x - b.position.x, a.position.z - b.position.z);
      assert.ok(apart > 0.25, `${a.id} and ${b.id} are ${apart.toFixed(2)} apart at ${frame.tick}`);
    }
  }
  assert.ok(reached > 0);
});
