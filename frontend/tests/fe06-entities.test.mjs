// FE-06: display/0.3 entity rows in the Watch scene. A row is drawn from its recorded
// words alone (display-envelope-v0.3 §3 and §5), with the sculpts of the clay library.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { daylight } from "../src/render3d/description.ts";
import { makeEntityLayer } from "../src/render3d/entities.ts";
import { hasEntities, libraryCatalogue, libraryState } from "../src/render3d/entityRows.ts";
import { frameEntities } from "../src/replay/types.ts";
import { terrainField } from "../src/render3d/field.ts";
import { clayMaterial } from "../src/render3d/material.ts";
import { text } from "./fixtures/fe06/build.mjs";
import { standIn } from "./fixtures/fe06/standin.mjs";
import { validator } from "./lib/env.mjs";
import { busyScene } from "./lib/watch-scenes.mjs";

const clay = new URL("../public/clay/", import.meta.url);
const rows = JSON.parse(readFileSync(new URL("library.record.json", clay)))[0].specimens;
const library = standIn(new URL("library.glb", clay));
const catalogue = libraryCatalogue(rows);
const hand = JSON.parse(readFileSync(new URL("./fixtures/fe06/hand.json", import.meta.url), "utf8"));

const words = pairs => Object.entries(pairs).map(([property_id, value]) => ({ property_id, value }));
const row = (archetype, kind, material, pairs = {}, extra = {}) => ({
  id: "e:" + archetype, kind, archetype_id: archetype, material_id: material, quantity: kind === "item" ? 1 : null,
  where: { kind: "tile", id: "3,4" }, position: { x: 3, y: 4 }, descriptors: words(pairs), ...extra,
});

test("the hand fixture is what its builder writes: a display/0.3 file with day and night frames", () => {
  assert.equal(readFileSync(new URL("./fixtures/fe06/hand.json", import.meta.url), "utf8"), text);
  assert.equal(hand.replay_schema_version, "display/0.3");
  // It passes the import boundary: the schema and the cross-field rules of spec §2.
  const admitted = validator.validateValue(hand);
  assert.ok(admitted.ok, admitted.ok ? "" : admitted.error.message);
  assert.equal(daylight(1, hand.clock), 1);
  for (let tick = 9; tick <= 17; tick++) assert.equal(daylight(tick, hand.clock), 0);
  // Every row has the members of spec §2, and only those.
  const members = ["archetype_id", "descriptors", "id", "kind", "material_id", "position", "quantity", "where"];
  for (const frame of hand.frames) {
    for (const entity of frame.entities) {
      assert.deepEqual(Object.keys(entity).sort(), members);
      assert.equal(entity.quantity !== null, entity.kind === "item");
    }
    assert.deepEqual(frame.entities.map(entity => entity.id), frame.entities.map(entity => entity.id).sort());
  }
});

test("a display/0.2 frame has no rows, and a file needs the library only when some frame has one", () => {
  const old = busyScene();
  assert.ok(old.frames.every(frame => !("entities" in frame) && frameEntities(frame).length === 0));
  assert.equal(hasEntities(old), false);
  assert.equal(hasEntities({ frames: old.frames.map(frame => ({ ...frame, entities: [] })) }), false);
  assert.equal(hasEntities(hand), true);
});

test("spec §3: a deposit's stock word picks the full, partial or empty sculpt of its kind", () => {
  const kinds = rows.filter(entry => entry.group === "deposit" && entry.state === "full");
  assert.equal(kinds.length, 6);
  for (const { kind, material } of kinds) {
    for (const [stock, state] of [["plenty", "full"], ["a little", "partial"], ["empty", "empty"]]) {
      const sculpt = catalogue.sculpt(row("deposit", "feature", material, { stock_amount: stock, hardness: "hard" }), 0);
      assert.deepEqual(sculpt, { kind: "site", node: `deposit_${kind}_${state}`, state });
      assert.ok(library.names.has(sculpt.node), sculpt.node);
    }
  }
});

test("spec §3: a campfire shows its fire word and never a pot variant, whatever lies in it", () => {
  for (const fire of ["burning", "embers", "out"]) {
    for (const contents of [0, 1, 2]) {
      const sculpt = catalogue.sculpt(row("campfire", "structure", null, { fire_state: fire }), contents);
      assert.deepEqual(sculpt, { kind: "site", node: "structure_campfire_" + fire, state: fire });
      assert.ok(library.names.has(sculpt.node));
    }
  }
});

test("spec §5: the shelter site follows its progress word and, when started, whether anything lies in it", () => {
  const stage = (progress, contents) => catalogue.sculpt(row("shelter_site", "process", null, { progress }), contents);
  assert.deepEqual(stage("started", 0), { kind: "site", node: "structure_shelter_site_marked", state: "marked" });
  assert.deepEqual(stage("started", 1), { kind: "site", node: "structure_shelter_site_stocked", state: "stocked" });
  assert.deepEqual(stage("started", 3), stage("started", 1));
  for (const contents of [0, 2]) {
    assert.deepEqual(stage("halfway", contents), { kind: "site", node: "structure_shelter_site_worked", state: "worked" });
    assert.deepEqual(stage("nearly_done", contents),
      { kind: "site", node: "structure_shelter_site_nearly_done", state: "nearly_done" });
  }
  assert.deepEqual(catalogue.sculpt(row("shelter", "structure", null), 0),
    { kind: "site", node: "structure_shelter_built", state: "built" });
  for (const sculpt of [stage("started", 0), stage("started", 1), stage("halfway", 0), stage("nearly_done", 0)]) {
    assert.ok(library.names.has(sculpt.node));
  }
});

test("spec §3: every item specimen lies as its ground sculpt, as a stack of at most three pieces", () => {
  const ground = rows.filter(entry => entry.group === "item" && entry.state === "ground");
  assert.equal(ground.length, 13);
  for (const { archetype, material, node } of ground) {
    const item = quantity => row(archetype, "item", material, {}, { quantity });
    assert.deepEqual(catalogue.sculpt(item(1), 0), { kind: "stack", node, pile: node + "_pile", copies: 1 });
    assert.equal(catalogue.sculpt(item(2), 0).copies, 2);
    // Acceptance 3: the picture never counts past three; 5 and 50 look the same.
    assert.deepEqual(catalogue.sculpt(item(5), 0), catalogue.sculpt(item(50), 0));
    assert.equal(catalogue.sculpt(item(50), 0).copies, 3);
    assert.equal(library.scene.getObjectByName(node + "_pile").children.length, 3);
    assert.deepEqual(catalogue.carried(item(1)), { node, carry: node + "_carry" });
    assert.ok(library.names.has(node + "_carry"));
  }
  // Cord is told apart by its fibre.
  assert.equal(catalogue.sculpt(row("cord", "item", "grass"), 0).node, "item_cord_grass");
  assert.equal(catalogue.sculpt(row("cord", "item", "vine"), 0).node, "item_cord_vine");
});

test("spec §3: the wear of an axe and the water of a pot stay in the inspector", () => {
  const axe = wear => catalogue.sculpt(row("stone_axe", "item", "flint", { wear_state: wear, sharp: "sharp" }), 0);
  assert.deepEqual(axe("sound"), axe("nearly broken"));
  const pot = water => catalogue.sculpt(row("clay_pot", "item", "fired_clay", { water_amount: water }), 0);
  assert.deepEqual(pot("empty"), pot("two servings"));
});

test("a row the library has no sculpt or no state for gets the neutral marker, and nothing is guessed", () => {
  const marker = { kind: "marker" };
  assert.deepEqual(catalogue.sculpt(row("woven_basket", "item", "grass"), 0), marker);
  assert.deepEqual(catalogue.sculpt(row("signal_cairn", "structure", "stone"), 0), marker);
  // A word outside the three the mapping knows (a later vocabulary), or none at all.
  assert.deepEqual(catalogue.sculpt(row("deposit", "feature", "clay", { stock_amount: "heaps" }), 0), marker);
  assert.deepEqual(catalogue.sculpt(row("deposit", "feature", "clay"), 0), marker);
  assert.deepEqual(catalogue.sculpt(row("campfire", "structure", null, { fire_state: "smouldering" }), 0), marker);
  assert.deepEqual(catalogue.sculpt(row("shelter_site", "process", null, { progress: "abandoned" }), 0), marker);
  // A material the kind does not come in.
  assert.deepEqual(catalogue.sculpt(row("deposit", "feature", "obsidian", { stock_amount: "plenty" }), 0), marker);
  assert.equal(libraryState(row("signal_cairn", "structure", "stone"), 0), undefined);
  assert.equal(catalogue.carried(row("woven_basket", "item", "grass")), undefined);
  assert.equal(catalogue.carried(row("campfire", "structure", null, { fire_state: "out" })), undefined);
});

function layer() {
  const field = terrainField(hand.map.rows);
  const made = makeEntityLayer({ library: library.scene, catalogue, clay: clayMaterial(), field });
  const meshes = () => made.root.children.filter(node => node instanceof THREE.Mesh);
  return { field, made, meshes, lamps: made.root.children.filter(node => node instanceof THREE.PointLight) };
}

test("the layer stands every tile row of a frame on its tile, with the sculpt its words name", () => {
  const { field, made, meshes } = layer();
  const frame = hand.frames[0];
  assert.equal(made.update(frame.entities, 1), true);
  made.setLevel("Close");
  const { pieces } = made.describe();
  const onTiles = frame.entities.filter(entity => entity.where.kind === "tile");
  assert.ok(onTiles.length > 40 && onTiles.length < frame.entities.length);
  // Rows held by a resident or lying in a site are not drawn here.
  assert.deepEqual(pieces.map(piece => piece.id).sort(), onTiles.map(entity => entity.id).sort());
  for (const piece of pieces) {
    const entity = onTiles.find(candidate => candidate.id === piece.id);
    const inside = frame.entities.filter(other => other.where.kind === "in" && other.where.id === entity.id).length;
    const sculpt = catalogue.sculpt(entity, inside);
    const cx = entity.position.x + 0.5, cz = entity.position.y + 0.5;
    assert.equal(piece.node, sculpt.kind === "marker" ? null : sculpt.node);
    assert.equal(piece.copies, sculpt.kind === "stack" ? sculpt.copies : 1);
    if (sculpt.kind === "site") assert.deepEqual([piece.x, piece.z], [cx, cz]);
    else assert.ok(Math.abs(piece.x - cx) < 0.5 && Math.abs(piece.z - cz) < 0.5 && (piece.x !== cx || piece.z !== cz));
  }
  // Two rows of one tile do not share a spot.
  assert.equal(new Set(pieces.map(piece => `${piece.x},${piece.z}`)).size, pieces.length);
  // One mesh per piece of a stack, each with the sculpt's own geometry, on the ground.
  assert.equal(meshes().length, pieces.reduce((sum, piece) => sum + piece.copies, 0));
  const branch = pieces.find(piece => piece.node === "item_branch" && piece.copies === 3);
  const sticks = meshes().filter(mesh => mesh.geometry === library.meshOf("item_branch") && Math.hypot(
    mesh.position.x - branch.x, mesh.position.z - branch.z) < 0.4);
  assert.equal(sticks.length, 3);
  assert.equal(new Set(sticks.map(mesh => mesh.position.toArray().join())).size, 3);
  const fire = meshes().find(mesh => mesh.geometry === library.meshOf("structure_campfire_burning"));
  assert.equal(fire.position.y, field.sample(fire.position.x, fire.position.z).y);
  // The sites and the three fires: all stages of the fixture are on show at once.
  for (const state of ["marked", "stocked", "worked", "nearly_done"]) {
    assert.ok(pieces.some(piece => piece.node === "structure_shelter_site_" + state), state);
  }
  assert.ok(pieces.some(piece => piece.node === "structure_shelter_built"));
  assert.equal(pieces.filter(piece => piece.node === null).length, 2);
  // Deposits and structures make room in the scatter; item stacks and markers do not.
  assert.equal(made.boxes().length, pieces.filter(piece => /^(deposit|structure)_/.test(piece.node ?? "")).length);
});

test("the layer follows the camera stop with the map and mid copies a sculpt has", () => {
  const { made, meshes } = layer();
  made.update(hand.frames[0].entities, 1);
  const shown = name => meshes().some(mesh => mesh.geometry === library.meshOf(name));
  assert.equal(made.setLevel("Island"), false, "the layer starts at Island");
  assert.ok(shown("deposit_clay_bank_full_map") && shown("item_stone_map") && !shown("deposit_clay_bank_full"));
  assert.equal(made.setLevel("Mid"), true);
  // Items have no mid copy: they keep the close sculpt.
  assert.ok(shown("deposit_clay_bank_full_mid") && shown("item_stone") && !library.names.has("item_stone_mid"));
  assert.equal(made.setLevel("Close"), true);
  assert.ok(shown("deposit_clay_bank_full") && shown("structure_campfire_embers"));
  assert.equal(made.setLevel("Close"), false);
});

test("update reports a change only when what stands on the map changed", () => {
  const { made, meshes } = layer();
  const entities = structuredClone(hand.frames[0].entities);
  assert.equal(made.update(entities, 1), true);
  assert.equal(made.update(structuredClone(entities), 0), false, "daylight alone moves no sculpt");
  const fire = entities.find(entity => entity.archetype_id === "campfire" && entity.descriptors[0].value === "burning");
  fire.descriptors[0].value = "embers";
  assert.equal(made.update(entities, 0), true);
  assert.equal(made.describe().pieces.find(piece => piece.id === fire.id).node, "structure_campfire_embers");
  // A word that only the inspector shows changes nothing on the map.
  entities.find(entity => entity.archetype_id === "stone_axe" && entity.where.kind === "tile").descriptors
    .find(d => d.property_id === "wear_state").value = "nearly broken";
  assert.equal(made.update(entities, 0), false);
  assert.equal(made.update([], 0), true);
  assert.equal(meshes().length, 0);
  assert.deepEqual(made.describe().pieces, []);
});

test("a burning fire lights the ground at night within a fixed budget; embers glow faintly; out is dark", () => {
  const { made, lamps } = layer();
  const frame = hand.frames[0];
  const at = fire => frame.entities.find(entity => entity.descriptors.some(d => d.property_id === "fire_state" && d.value === fire));
  // The budget: two point lights, there from the start and never more, casting no shadow.
  assert.equal(lamps.length, 2);
  assert.ok(lamps.every(lamp => !lamp.castShadow && lamp.intensity === 0));
  made.update(frame.entities, 1);
  assert.ok(made.describe().lights.every(lamp => lamp.intensity === 0), "no fire light by day");
  const day = made.describe().glow;
  made.update(frame.entities, 0);
  const { lights, glow } = made.describe();
  assert.ok(glow > day && glow === 1);
  const [burning, embers] = lights;
  assert.deepEqual([burning.x, burning.z], [at("burning").position.x + 0.5, at("burning").position.y + 0.5]);
  assert.deepEqual([embers.x, embers.z], [at("embers").position.x + 0.5, at("embers").position.y + 0.5]);
  assert.ok(burning.intensity >= 1.5 && embers.intensity > 0 && embers.intensity < burning.intensity / 5);
  assert.ok(lamps[0].distance > lamps[1].distance);
  // Dusk scales the light with the night.
  made.update(frame.entities, 0.5);
  assert.equal(made.describe().lights[0].intensity, burning.intensity / 2);
  // A cold fire takes no lamp; only the glowing ones do.
  const cold = frame.entities.filter(entity => entity.archetype_id !== "campfire" || entity === at("out"));
  made.update(cold, 0);
  assert.ok(made.describe().lights.every(lamp => lamp.intensity === 0));
  // More fires than lamps: burning ones come first, and the count of lights stays two.
  const fires = [at("embers"), ...[0, 1, 2].map(i => ({ ...at("burning"), id: "e:fire" + i,
    where: { kind: "tile", id: `${30 + 2 * i},30` }, position: { x: 30 + 2 * i, y: 30 } }))];
  made.update(fires, 0);
  const lit = made.describe().lights;
  assert.deepEqual(lit.map(lamp => [lamp.x, lamp.z, lamp.intensity]), [[30.5, 30.5, burning.intensity], [32.5, 30.5, burning.intensity]]);
  assert.equal(made.root.children.filter(node => node instanceof THREE.PointLight).length, 2);
});
