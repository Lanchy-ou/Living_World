// FE-06: work stances and held items of display/0.3 residents (display-envelope-v0.3 §6,
// OQ-DE-04-1 items 6 and 7). The model reads the active action's verb, looks ahead in the
// same file for the rule that settles it, and never moves a figure off its recorded tile.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { entitiesOf, libraryCatalogue } from "../src/render3d/entityRows.ts";
import { YAW, terrainField } from "../src/render3d/field.ts";
import { makeFigures } from "../src/render3d/figures.ts";
import { clayMaterial } from "../src/render3d/material.ts";
import { residentPlacement } from "../src/render3d/placement.ts";
import { rosterDesigns } from "../src/render3d/residents/identity.ts";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { workIndex, workOf, workPlace } from "../src/render3d/residents/work.ts";
import { NORTH, plates } from "./fixtures/fe06/build.mjs";
import { standIn } from "./fixtures/fe06/standin.mjs";
import { busyScene, placementScene } from "./lib/watch-scenes.mjs";

const clay = new URL("../public/clay/", import.meta.url);
const record = name => JSON.parse(readFileSync(new URL(name, clay)))[0];
const catalogue = libraryCatalogue(record("library.record.json").specimens);
const stances = record("poses.record.json").figures;
const library = standIn(new URL("library.glb", clay));
const hand = JSON.parse(readFileSync(new URL("./fixtures/fe06/hand.json", import.meta.url), "utf8"));
const field = terrainField(hand.map.rows), placement = residentPlacement(field);
const centre = tile => ({ x: tile.x + 0.5, z: tile.y + 0.5 });
const near = (a, b, message) => assert.ok(Math.abs(a - b) < 1e-9, `${message ?? ""} ${a} vs ${b}`);

/** Spec §6: the stance each verb is drawn in. `contribute` is FE-06's choice (item 7). */
const VERBS = { gather: "gather", strike: "strike", cut: "strike", combine: "combine", build: "build", light: "light",
  contribute: "build" };

test("spec §6: each work verb has its stance, and no other action has one", () => {
  // Every stance exists for every figure of the pose file, the neutral one included.
  for (const figure of ["ella", "mia", "ryan", "neutral"]) {
    for (const stance of new Set(Object.values(VERBS))) assert.ok(stances.some(row => row.node === `${figure}-${stance}`));
  }
  const index = workIndex(hand), frame = hand.frames[0];
  const act = verb => workOf(frame, { intent_id: "x", action_type: verb, tick_started: 0, remaining_ticks: 1 }, index);
  for (const [verb, stance] of Object.entries(VERBS)) assert.equal(act(verb).stance, stance);
  for (const verb of ["eat", "drink", "sleep", "rest", "move", "fill", "give", "wait"]) {
    assert.equal(act(verb), null);
  }
  assert.equal(workOf(frame, null, index), null);
});

test("the model gives the stance of the active verb and the rule that settles the same intent later", () => {
  const sample = createResidentModel(hand, placement);
  for (let tick = 0; tick <= 15; tick++) {
    const views = new Map(sample(tick, 1, false).map(view => [view.id, view]));
    for (const id of ["ella", "mia", "ryan"]) {
      const [, , verb, rule] = plates[tick % 8][id], view = views.get(id);
      assert.equal(view.stance, VERBS[verb] ?? null, `${id} at tick ${tick}`);
      // `contribute` settles no rule: it borrows the post and cord of marking a site.
      assert.equal(view.rule, verb === "contribute" ? "mark_shelter_site" : VERBS[verb] ? rule : null, `${id} at tick ${tick}`);
      // A figure at work shows what the rule names, not the row it carries.
      if (view.stance) assert.equal(view.carried, null);
    }
  }
  // The last frame's acts settle after the file ends: the stance is known, the rule is not.
  const last = new Map(sample(16, 1, false).map(view => [view.id, view]));
  assert.equal(last.get("ella").stance, null);
  const cut = structuredClone(hand);
  for (const event of cut.events) if (event.type === "act_settled" && event.actor_id === "ella") event.intent_id = "another";
  const early = new Map(createResidentModel(cut, placement)(2, 1, false).map(view => [view.id, view]));
  assert.deepEqual([early.get("ella").stance, early.get("ella").rule], ["strike", null]);
  // A walking figure is not posed: the stance comes when it stands (Ryan steps one tile west at tick 4).
  const ryan = fraction => sample(4, fraction, false).find(view => view.id === "ryan");
  assert.deepEqual([ryan(0.3).pose, ryan(0.3).stance], ["walking", null]);
  assert.deepEqual([ryan(1).pose, ryan(1).stance], ["upright", "build"]);
});

test("a figure at work stays on its recorded tile, at the edge nearest its target, facing it", () => {
  const sample = createResidentModel(hand, placement);
  for (let tick = 0; tick <= 16; tick++) {
    const frame = hand.frames[tick];
    for (const view of sample(tick, 1, false)) {
      const tile = frame.residents.find(resident => resident.id === view.id).position, own = centre(tile);
      assert.deepEqual(view.tile, tile);
      assert.ok(Math.abs(view.position.x - own.x) <= 0.5 + 1e-9 && Math.abs(view.position.z - own.z) <= 0.5 + 1e-9,
        `${view.id} at tick ${tick} left its tile`);
    }
  }
  // Ella gathers from the vine tangle on the next tile east (plate 1).
  const ella = sample(1, 1, false).find(view => view.id === "ella");
  const tangle = hand.frames[1].entities.find(entity => entity.id === "vine_tangle_h1");
  assert.deepEqual([tangle.position.x - ella.tile.x, tangle.position.y - ella.tile.y], [1, 0]);
  near(ella.position.x, ella.tile.x + 0.95);
  near(ella.position.z, ella.tile.y + 0.5);
  near(ella.yaw, Math.PI / 2, "faces east");
  // Mia tends the embers on her own tile (plate 2): beside them, turned to them.
  const mia = sample(2, 1, false).find(view => view.id === "mia"), own = centre(mia.tile);
  near(Math.hypot(mia.position.x - own.x, mia.position.z - own.z), 0.5);
  near(mia.yaw, Math.atan2(own.x - mia.position.x, own.z - mia.position.z), "faces the tile's middle");
  near(mia.yaw, YAW + 70 * Math.PI / 180);
  // A verb without a target (knapping, plate 3) keeps the tile's own stand point and facing.
  const knapping = sample(3, 1, false).find(view => view.id === "ella");
  assert.deepEqual(knapping.position, centre(knapping.tile));
});

test("workPlace spreads several workers around one tile's target and reaches a diagonal one", () => {
  const tile = { x: 10, y: 10 }, own = centre(tile);
  const spots = [0, 1, 2, 3].map(nth => workPlace(tile, own, nth, placement));
  assert.equal(new Set(spots.map(({ position }) => `${position.x.toFixed(3)},${position.z.toFixed(3)}`)).size, 4);
  for (const { position, yaw } of spots) {
    near(Math.hypot(position.x - own.x, position.z - own.z), 0.5);
    near(Math.sin(yaw), (own.x - position.x) / 0.5);
  }
  assert.deepEqual(workPlace(tile, own, 4, placement), spots[0]);
  const corner = workPlace(tile, { x: 11.5, z: 9.5 }, 0, placement);
  near(corner.position.x, 10.95);
  near(corner.position.z, 10.05);
  near(corner.yaw, 3 * Math.PI / 4);
  // A far target is still worked from the tile's own edge.
  const far = workPlace(tile, { x: 14.5, z: 10.5 }, 0, placement);
  near(far.position.x, 10.95);
  near(far.position.z, 10.5);
});

test("an idle resident on a tile with a deposit, a structure or a site stands off it, on the camera-side edge", () => {
  const sample = createResidentModel(hand, placement);
  // Plate 7: Ryan stands on the tile of a shelter site; Mia on a tile with nothing but grass.
  const views = new Map(sample(7, 1, false).map(view => [view.id, view]));
  const ryan = views.get("ryan"), site = centre(ryan.tile);
  assert.ok(entitiesOf(hand.frames[7]).some(entity => entity.archetype_id === "shelter_site"
    && entity.position.x === ryan.tile.x && entity.position.y === ryan.tile.y));
  near(ryan.position.z, site.z + 0.5);
  near(ryan.position.x, site.x - Math.tan(YAW) / 2);
  assert.deepEqual(views.get("mia").position, centre(views.get("mia").tile));
  // A tile with only item stacks is not taken: the figure keeps the middle.
  const frame = structuredClone(hand.frames[7]);
  frame.residents.find(resident => resident.id === "mia").position = { x: 40, y: 37 - NORTH };
  const moved = createResidentModel({ ...hand, frames: hand.frames.map((f, i) => (i === 7 ? frame : f)) }, placement);
  assert.deepEqual(moved(7, 1, false).find(view => view.id === "mia").position, { x: 40.5, z: 37.5 - NORTH });
});

test("a standing figure carries the row it has held least long", () => {
  const sample = createResidentModel(hand, placement);
  const carried = (tick, id) => sample(tick, 1, false).find(view => view.id === id).carried;
  assert.equal(carried(0, "ella").archetype_id, "stone_axe");
  assert.equal(carried(0, "mia").archetype_id, "clay_pot");
  assert.equal(carried(0, "ryan").archetype_id, "branch");
  // Mia takes up a cord at tick 4 and stands idle at tick 7: the cord is the newer row.
  assert.equal(carried(7, "mia").archetype_id, "cord");
  // The cord is gone from tick 8: the pot shows again.
  assert.equal(carried(8, "mia").archetype_id, "clay_pot");
  // Lying down shows nothing in the hand.
  const ryan = sample(5, 1, false).find(view => view.id === "ryan");
  assert.deepEqual([ryan.pose, ryan.carried], ["sleeping", null]);
});

function stage(bundle) {
  const designs = rosterDesigns(bundle.residents);
  const poses = standIn(new URL("poses.glb", clay));
  const work = {
    poses: poses.scene, stances, sculpt: library.meshOf,
    carried(row) {
      const found = catalogue.carried(row);
      return found && { node: found.node, shape: library.meshOf(found.node), at: library.scene.getObjectByName(found.carry) };
    },
  };
  const figures = makeFigures({
    library: standIn(new URL("residents.glb", clay)).scene, apple: new THREE.SphereGeometry(0.05), clay: clayMaterial(),
    field: terrainField(bundle.map.rows), roster: bundle.residents.map(({ id }, i) => ({ id, design: designs[i] })), work,
  });
  const sample = createResidentModel(bundle, residentPlacement(terrainField(bundle.map.rows)));
  const show = (tick, fraction = 1) => {
    const changed = figures.apply(sample(tick, fraction, false));
    return { changed, seen: new Map(figures.describe().map(f => [f.id, f])) };
  };
  return { figures, show, poses };
}

test("the figures swap to the posed body of the stance and hold the library items of the rule", () => {
  const { figures, show } = stage(hand);
  const body = (id, name) => figures.root.getObjectByName("resident:" + id).children.find(node => node.name === name);
  for (let tick = 0; tick <= 15; tick++) {
    const { seen } = show(tick);
    for (const id of ["ella", "mia", "ryan"]) {
      const [, , verb, rule] = plates[tick % 8][id], figure = seen.get(id), stance = VERBS[verb] ?? null;
      assert.equal(figure.stance, stance, `${id} at tick ${tick}`);
      const used = verb === "contribute" ? "mark_shelter_site" : rule;
      const expected = stance === null ? [] : stances.find(row => row.node === `${id}-${stance}`).holds
        .filter(hold => hold.rule === used).map(hold => hold.mesh);
      assert.deepEqual(figure.holds.toSorted(), expected.toSorted(), `${id} at tick ${tick}`);
      // One body at a time: the standing figure or the posed one.
      assert.equal(body(id, id).visible, stance === null);
      if (stance) assert.equal(body(id, `${id}-${stance}`).visible, true);
      if (stance) assert.equal(figure.item, null);
    }
  }
  // The rules the pose file knows put their own items in the hands.
  assert.deepEqual(show(2).seen.get("ella").holds, ["item_stone_axe"]);
  assert.deepEqual(show(3).seen.get("ella").holds.toSorted(), ["item_flint_nodule", "item_stone"]);
  assert.deepEqual(show(3).seen.get("mia").holds, ["item_branch"]);
  assert.deepEqual(show(1).seen.get("ryan").holds.toSorted(), ["item_branch", "item_cord_grass"]);
  assert.deepEqual(show(2).seen.get("ryan").holds.toSorted(), ["item_branch", "item_cord_grass"]);
  // A rule the pose file has no items for leaves the hands empty: nothing is guessed.
  assert.deepEqual(show(1).seen.get("mia").holds, []);
  // A posed body is made once and kept: going back and forth adds no node.
  const count = () => figures.root.getObjectByName("resident:ella").children.length;
  show(2);
  const made = count();
  show(0);
  show(2);
  assert.equal(count(), made);
});

test("the head anchor and the flask follow the body on show", () => {
  const { figures, show, poses } = stage(hand);
  const rig = { project: (x, y, z) => ({ x, y, z }) };
  show(0);
  const standing = figures.heads(rig).find(head => head.id === "ella");
  show(1);
  const gathering = figures.heads(rig).find(head => head.id === "ella");
  // Bent over the tangle, the head is lower than when standing.
  const height = name => poses.scene.getObjectByName(name).getWorldPosition(new THREE.Vector3()).y;
  assert.ok(height("ella-gather-head") < height("ella-strike-head"));
  assert.ok(gathering.y - field.sample(gathering.x, gathering.z).y < standing.y - field.sample(standing.x, standing.z).y);
  // Only the gather stance has a flask, shown when the frame records one.
  const flask = structuredClone(hand);
  for (const frame of flask.frames) frame.residents.find(resident => resident.id === "ella").canteen_servings = 1;
  const carrying = stage(flask);
  carrying.show(1);
  const node = name => carrying.figures.root.getObjectByName("resident:ella").getObjectByName(name);
  assert.equal(node("ella-gather-canteen").visible, true);
  show(1);
  assert.equal(figures.root.getObjectByName("resident:ella").getObjectByName("ella-gather-canteen").visible, false);
  assert.equal(poses.names.has("ella-strike-canteen"), false);
});

test("the standing hand shows the carried row's sculpt at its carry transform, and apples come first", () => {
  const { figures, show } = stage(hand);
  const first = show(0);
  assert.equal(first.changed, true);
  assert.deepEqual(["ella", "mia", "ryan"].map(id => first.seen.get(id).item), ["item_stone_axe", "item_clay_pot", "item_branch"]);
  const hand0 = figures.root.getObjectByName("resident:mia").getObjectByName("mia-apples-hand");
  const item = hand0.children.find(mesh => mesh.name === "item_clay_pot");
  const carry = library.scene.getObjectByName("item_clay_pot_carry");
  assert.equal(item.geometry, library.meshOf("item_clay_pot"));
  assert.deepEqual(item.position.toArray(), carry.position.toArray());
  assert.deepEqual(item.quaternion.toArray(), carry.quaternion.toArray());
  assert.equal(show(0).changed, false);
  assert.equal(show(7).seen.get("mia").item, "item_cord_grass");
  // Hand apples are the frozen 0.2 picture (frontend-design-v0.2 §4.3): they keep the hand.
  const fruit = structuredClone(hand);
  fruit.frames[0].residents.find(resident => resident.id === "ryan").fruit_count = 2;
  const ryan = stage(fruit).show(0).seen.get("ryan");
  assert.deepEqual([ryan.apples, ryan.item], [2, null]);
});

test("a display/0.2 replay asks for no stance and no item: its figures are the standing ones", () => {
  for (const bundle of [busyScene(), placementScene()]) {
    const sample = createResidentModel(bundle, residentPlacement(terrainField(bundle.map.rows)));
    const designs = rosterDesigns(bundle.residents);
    // No work kit: the scene has none for a file without rows.
    const figures = makeFigures({
      library: standIn(new URL("residents.glb", clay)).scene, apple: new THREE.SphereGeometry(0.05), clay: clayMaterial(),
      field: terrainField(bundle.map.rows), roster: bundle.residents.map(({ id }, i) => ({ id, design: designs[i] })),
    });
    for (let tick = 0; tick < bundle.frames.length; tick++) {
      const views = sample(tick, 1, false);
      for (const view of views) assert.deepEqual([view.stance, view.rule, view.carried], [null, null, null]);
      figures.apply(views);
      for (const figure of figures.describe()) assert.deepEqual([figure.stance, figure.holds, figure.item], [null, [], null]);
    }
  }
});
