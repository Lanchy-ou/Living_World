// FE-04 scene integration: the placement adapter between FE-01's field and FE-02's model,
// and the figures the Watch scene poses from that model (CV-T04, CV-T04a, CV-T04b, D7).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { MapCamera } from "../src/render3d/camera.ts";
import { YAW, terrainField } from "../src/render3d/field.ts";
import { makeFigures } from "../src/render3d/figures.ts";
import { residentPlacement } from "../src/render3d/placement.ts";
import { makeProps } from "../src/render3d/props.ts";
import { rosterDesigns } from "../src/render3d/residents/identity.ts";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { describeFrame } from "../src/render3d/description.ts";
import { messages } from "../src/i18n/watch.ts";
import { themeProperties } from "../src/theme/watch.ts";
import { validator } from "./lib/env.mjs";
import { busyScene, needsScene, nightScene, placementScene } from "./lib/watch-scenes.mjs";

const close = (a, b, message) => assert.ok(Math.abs(a - b) < 1e-9, `${message ?? ""} ${a} vs ${b}`);

function admitted(replay) {
  const result = validator.validateValue(replay);
  assert.ok(result.ok, result.ok ? "" : result.error.message);
  return result.bundle;
}

/** A stand-in for `clay/residents.glb`: the named parts the scene reads, as small boxes. */
function library() {
  const scene = new THREE.Group();
  const shape = new THREE.BoxGeometry(0.3, 0.9, 0.2).translate(0, 0.45, 0);
  for (const name of ["ella", "mia", "ryan", "neutral"]) {
    const root = new THREE.Group();
    root.name = name;
    const part = (suffix, node) => {
      node.name = name + "-" + suffix;
      root.add(node);
      return node;
    };
    part("body", new THREE.Mesh(shape, new THREE.MeshStandardMaterial()));
    part("head", new THREE.Group()).position.set(0, 0.8, 0);
    part("apples-hand", new THREE.Group());
    part("canteen-hand", new THREE.Group()).add(Object.assign(new THREE.Mesh(shape, new THREE.MeshStandardMaterial()),
      { name: name + "-canteen" }));
    if (name === "neutral") part("shirt", new THREE.Mesh(shape, new THREE.MeshStandardMaterial()));
    else part("face", new THREE.Mesh(shape, new THREE.MeshStandardMaterial({
      map: new THREE.DataTexture(new Uint8Array(4 * 5), 5, 1),
    })));
    scene.add(root);
  }
  return scene;
}

function stage(bundle) {
  const field = terrainField(bundle.map.rows);
  const designs = rosterDesigns(bundle.residents);
  const clay = new THREE.MeshStandardMaterial();
  const figures = makeFigures({
    library: library(), apple: new THREE.SphereGeometry(0.05), clay, field,
    roster: bundle.residents.map(({ id }, i) => ({ id, design: designs[i] })),
  });
  const sample = createResidentModel(bundle, residentPlacement(field));
  const show = (tick, fraction = 1) => {
    const views = sample(tick, fraction, false);
    const changed = figures.apply(views);
    return { views, changed, seen: new Map(figures.describe().map(f => [f.id, f])) };
  };
  return { field, designs, clay, figures, show };
}

test("the placement adapter gives tile centres, camera-side stand points and the room beside them", () => {
  const rows = ["~~~~~~", "~.,C,~", "~F,,S~", "~~~~~~"];
  const field = terrainField(rows), placement = residentPlacement(field);
  assert.deepEqual(placement.tileCenter({ x: 2, y: 1 }), { x: 2.5, z: 1.5 });
  assert.equal(placement.cameraYaw, YAW);
  assert.equal(placement.landmark({ x: 2, y: 1 }), null);
  assert.equal(field.landmarks.length, 3);
  for (const mark of field.landmarks) {
    const { stand, sleeperYaw, halfSpan } = placement.landmark({ x: mark.tile.x, y: mark.tile.z });
    assert.deepEqual(stand, mark.stand);
    // The stand point is on the tile edge toward the camera, off the middle of the tile.
    close(stand.z, mark.tile.z + 1);
    assert.ok(stand.x > mark.tile.x + 0.5 && stand.x < mark.tile.x + 1);
    // The sleeper line runs along +X, and angles are measured from +Z toward +X.
    close(sleeperYaw, Math.PI / 2);
    const [a, b] = mark.sleeperLine;
    close(a.z, stand.z);
    close(b.z, stand.z);
    close(halfSpan, Math.min(stand.x - a.x, b.x - stand.x), "the shorter side");
    assert.ok(halfSpan > 0 && stand.x - halfSpan >= mark.tile.x && stand.x + halfSpan <= mark.tile.x + 1);
  }
});

test("CV-T04 figures stand where the model puts them: centres, stand points, shared tiles, the ground", () => {
  const bundle = admitted(placementScene()), { field, figures, show } = stage(bundle);
  const rest = show(0);
  assert.deepEqual([...rest.seen.keys()], ["ella", "mia", "noor", "ryan"]);
  for (const [id, f] of rest.seen) {
    const tile = bundle.frames[0].residents.find(r => r.id === id).position;
    close(f.x, tile.x + 0.5, id);
    close(f.z, tile.y + 0.5, id);
    close(f.y, field.sample(f.x, f.z).y, "on the ground");
    assert.ok(!f.lying && f.lift === 0);
  }
  // Tick 1: three residents on landmark tiles stand at the stand point, not the centre.
  const marks = new Map(field.landmarks.map(mark => [mark.tile.x + "," + mark.tile.z, mark]));
  const landed = show(1);
  for (const id of ["ella", "ryan", "noor"]) {
    const tile = bundle.frames[1].residents.find(r => r.id === id).position, f = landed.seen.get(id);
    const { stand } = marks.get(tile.x + "," + tile.y);
    close(f.x, stand.x, id);
    close(f.z, stand.z, id);
  }
  // Tick 2: a sleeper and a standing resident share the cave tile, apart on the sleeper line.
  const shared = show(2), sleeper = shared.seen.get("ryan"), guest = shared.seen.get("ella");
  assert.ok(sleeper.lying && !guest.lying);
  close(sleeper.z, guest.z);
  assert.ok(Math.abs(sleeper.x - guest.x) > 0.3);
  assert.deepEqual([sleeper.contact, guest.contact], [[0.3, 0.58], [0.27, 0.2]]);
  // Tick 7: two standing residents and the remains share the spring tile, each at its own place.
  const crowd = show(7), places = ["ella", "mia", "noor"].map(id => crowd.seen.get(id).x);
  assert.equal(new Set(places.map(x => x.toFixed(3))).size, 3);
  assert.ok(crowd.seen.get("noor").lying && !crowd.seen.get("ella").lying && !crowd.seen.get("mia").lying);
  // A walk shows between its tiles, lifted by the bob, and the box for scatter fading follows it.
  const walking = show(3, 0.5), mia = walking.seen.get("mia");
  assert.ok(mia.x > 7.5 && mia.x < 8.5 && mia.lift > 0);
  const box = figures.boxes()[[...walking.seen.keys()].indexOf("mia")];
  assert.ok(box.min.x < mia.x && box.max.x > mia.x && box.min.z < mia.z && box.max.z > mia.z);
  assert.ok(box.max.y - box.min.y > 1.5);
  assert.equal(figures.boxes().length, 4);
});

test("CV-T04a what a figure carries and its state come from the recorded frame only", () => {
  const bundle = admitted(placementScene()), { figures, show, clay } = stage(bundle);
  const apples = tick => show(tick).seen.get("ella").apples;
  assert.deepEqual([0, 3, 4].map(apples), [0, 2, 2], "at most two apples in the hand, for 0, 2 and 3 fruit");
  const canteen = (tick, id) => show(tick).seen.get(id).canteen;
  assert.deepEqual([canteen(2, "ryan"), canteen(3, "ryan"), canteen(5, "ryan"), canteen(5, "noor"), canteen(0, "ella")],
    [true, true, false, true, false], "a canteen with 0 servings is still carried; it moves with the handover");
  // The dead resident lies greyed; every part of that figure, and only that figure, changes material.
  const meshes = id => {
    const found = [];
    figures.root.getObjectByName("resident:" + id).traverse(node => {
      if (node instanceof THREE.Mesh && node.geometry.type === "BoxGeometry") found.push(node);
    });
    return found;
  };
  const before = show(5);
  assert.ok(!before.seen.get("noor").greyed);
  const living = meshes("noor").map(mesh => mesh.material), others = meshes("ryan").map(mesh => mesh.material);
  const after = show(6), noor = after.seen.get("noor");
  assert.ok(noor.greyed && noor.lying && !noor.canteen && noor.apples === 0);
  meshes("noor").forEach((mesh, i) => assert.notEqual(mesh.material, living[i]));
  assert.equal(new Set(meshes("noor").map(mesh => mesh.material)).size, 1, "one grey material for the whole body");
  assert.deepEqual(meshes("ryan").map(mesh => mesh.material), others);
  show(5);
  assert.deepEqual(meshes("noor").map(mesh => mesh.material), living, "seeking back restores the living look");
  // Every clay part casts and takes the sun's shadow; the hand apples use the stage's clay.
  for (const id of ["ella", "noor"]) for (const mesh of meshes(id)) {
    if (!mesh.name.endsWith("-face")) assert.ok(mesh.castShadow && mesh.receiveShadow, mesh.name);
  }
  const hand = figures.root.getObjectByName("resident:ella").getObjectByName("ella-apples-hand");
  assert.equal(hand.children.length, 2);
  assert.ok(hand.children.every(apple => apple.material === clay && apple.castShadow));
});

test("apply reports a change only when something the shadow depends on moved", () => {
  const { show } = stage(admitted(placementScene()));
  assert.equal(show(0).changed, true);
  assert.equal(show(0).changed, false);
  assert.equal(show(0, 0.3).changed, false, "nobody moves at tick 0");
  assert.equal(show(1, 0.3).changed, true);
  assert.equal(show(1, 0.6).changed, true, "a walker is between tiles");
  assert.equal(show(3).changed, true);
  assert.equal(show(3).changed, false);
});

test("D7 an unknown resident gets the neutral figure, a letter and an accent dark enough for white text", () => {
  const bundle = admitted(busyScene()), { designs, figures, show } = stage(bundle);
  assert.deepEqual(designs.map(d => [d.asset, d.letter]),
    [["ella", "E"], ["mia", "M"], ["neutral", "N"], ["ryan", "R"], ["neutral", "T"]]);
  show(1);
  const shirt = id => figures.root.getObjectByName("resident:" + id).getObjectByName("neutral-shirt").material.color;
  assert.equal("#" + shirt("noor").getHexString(), "#" + new THREE.Color(designs[2].accent).getHexString());
  assert.notEqual(shirt("noor").getHex(), shirt("tao").getHex());

  // The letter tile and the roster name band mix the accent with a dark tone (watch.css).
  const css = readFileSync(new URL("../src/styles/watch.css", import.meta.url), "utf8");
  const rule = (selector) => new RegExp(selector.replace(".", "\\.") +
    " \\{[^}]*background: color-mix\\(in srgb, var\\(--shirt\\) (\\d+)%, ([^)]+\\)?)\\);[^}]*color: #fff;").exec(css);
  const tones = [rule(".letter"), rule(".mini-name")].map(([, share, tone]) =>
    ({ share: Number(share) / 100, tone: new THREE.Color(tone === "var(--deep)" ? themeProperties["--deep"] : tone) }));
  const channel = v => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  const contrast = ({ r, g, b }) => 1.05 / (0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b) + 0.05);
  const roster = Array.from({ length: 60 }, (_, i) => ({ id: "guest" + i, display_name: "Guest " + i, control: "rule" }));
  for (const design of [...rosterDesigns(roster), ...rosterDesigns(bundle.residents)]) {
    for (const { share, tone } of tones) {
      // Mixed in sRGB values, as the browser does for `color-mix(in srgb, …)`.
      const accent = new THREE.Color().setStyle(design.accent, THREE.SRGBColorSpace);
      const [a, t] = [accent, tone].map(c => c.clone().convertLinearToSRGB());
      const mixed = { r: a.r * share + t.r * (1 - share), g: a.g * share + t.g * (1 - share), b: a.b * share + t.b * (1 - share) };
      assert.ok(contrast(mixed) >= 4.5, `${design.accent} at ${share}: ${contrast(mixed).toFixed(2)}`);
    }
  }
});

test("heads project through the map camera for every displayed figure, also when lying", () => {
  const bundle = admitted(placementScene()), { field, figures, show } = stage(bundle);
  const rig = new MapCamera(field);
  rig.resize(1600, 872);
  show(6);
  const heads = figures.heads(rig);
  assert.deepEqual(heads.map(head => head.id), ["ella", "mia", "noor", "ryan"]);
  assert.ok(heads.every(head => head.inside && Number.isFinite(head.x) && Number.isFinite(head.y)));
  // A lying figure's head is at ground level beside its place; a standing one is above it.
  const at = id => heads.find(head => head.id === id);
  const feet = id => {
    const f = figures.describe().find(f => f.id === id);
    return rig.project(f.x, f.y, f.z);
  };
  assert.ok(feet("ella").y - at("ella").y > 2 * Math.abs(feet("noor").y - at("noor").y));
});

test("the portrait pass shows one roster row with its expression cell, greyed when dead, without the canteen", () => {
  const bundle = admitted(placementScene()), { figures } = stage(bundle);
  const shown = scene => scene.children.filter(node => node.visible && !node.isLight).map(node => node.name);
  const face = (scene, name) => scene.getObjectByName(name + "-face").material;
  for (const cell of [0, 1, 2, 3, 4]) {
    const { scene, camera } = figures.portrait(0, cell, false, 232 / 212, false);
    assert.deepEqual(shown(scene), ["ella"]);
    close(face(scene, "ella").map.offset.x, cell / 5);
    assert.ok(camera.isCamera);
  }
  // The portrait's expression never reaches the figure on the map.
  const onMap = figures.root.getObjectByName("resident:ella").getObjectByName("ella-face").material;
  assert.equal(onMap.map.offset.x, 0);
  const calm = face(figures.portrait(3, 0, false, 1, true).scene, "ryan");
  const { scene } = figures.portrait(3, 0, true, 1, true);
  assert.deepEqual(shown(scene), ["ryan"]);
  assert.notEqual(face(scene, "ryan"), calm, "a dead resident's portrait wears the grey face");
  assert.equal(scene.getObjectByName("ryan-canteen").visible, false);
  // The neutral figure has no face: the same pass draws it as it is.
  assert.deepEqual(shown(figures.portrait(2, 4, false, 1, true).scene), ["neutral"]);
  figures.dispose();
});

test("quantity badges lift clear of heads and of each other, and are not shown under a panel", () => {
  const bundle = admitted(placementScene()), field = terrainField(bundle.map.rows);
  const parts = new THREE.Group();
  const scatter = new Set(field.scatter.map(piece => piece.kind));
  for (const name of ["tree_fruit", "cave", "spring", "canteen", "apple", "pile_slot_0", "pile_slot_1", "pile_slot_2", ...scatter]) {
    const node = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.3, 0.2));
    node.name = name;
    parts.add(node);
  }
  for (let i = 0; i < 8; i++) {
    const apple = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.05));
    apple.name = "apple_" + i;
    parts.getObjectByName("tree_fruit").add(apple);
  }
  const nodes = [];
  const old = globalThis.document;
  globalThis.document = { createElement: () => ({ style: {}, setAttribute() {}, remove() {}, offsetWidth: 64, offsetHeight: 22 }) };
  try {
    const { groundFruit, groundCanteen, treeStock } = messages.zh;
    const props = makeProps(parts, parts, field, bundle.frames[0], new THREE.MeshBasicMaterial(), { append: node => nodes.push(node) },
      { fruit: groundFruit, canteen: groundCanteen, stock: treeStock });
    // Tick 6: the tree's stock, and a dropped pile and a dropped canteen on one tile.
    props.update(describeFrame(bundle.frames[6], bundle.clock));
    const rig = new MapCamera(field);
    rig.resize(1600, 872);
    const shown = () => nodes.filter(node => !node.hidden).map(node => {
      const left = parseFloat(node.style.left) - 32, bottom = parseFloat(node.style.top);
      return { text: node.textContent, left, right: left + 64, top: bottom - 22, bottom };
    });
    const apart = (a, b) => a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top;
    props.keepClear([], []);
    props.project(rig);
    const free = shown();
    assert.deepEqual(free.map(badge => badge.text), ["3", "水果 × 3", "水壶 · 0 份"]);
    const [stock, pile, canteen] = free;
    assert.ok(apart(pile, canteen), "two badges on one tile do not cover each other");
    assert.ok(pile.left < canteen.right && canteen.left < pile.right, "they share a column, so one of them was lifted");
    assert.deepEqual(props.badgeBoxes(rig).length, 3);
    // A head where the stock badge sits: the badge is lifted until it is clear of it.
    const head = { left: stock.left + 10, right: stock.right - 10, top: stock.top - 4, bottom: stock.bottom + 4 };
    props.keepClear([head], []);
    props.project(rig);
    const lifted = shown()[0];
    assert.ok(apart(lifted, head) && lifted.bottom < stock.bottom && lifted.left === stock.left);
    // An interface panel over the pile's place: neither badge of that tile is shown or reported.
    props.keepClear([], [{ left: pile.left - 5, right: pile.right + 5, top: Math.min(pile.top, canteen.top) - 5,
      bottom: Math.max(pile.bottom, canteen.bottom) + 5 }]);
    props.project(rig);
    assert.deepEqual(shown().map(badge => badge.text), ["3"]);
    assert.equal(props.badgeBoxes(rig).length, 1);
    props.keepClear([], []);
    props.project(rig);
    assert.deepEqual(shown(), free, "with nothing in the way the badges return to their places");
    props.dispose();
  } finally { globalThis.document = old; }
});

test("the synthetic scenes pass the import boundary", () => {
  for (const build of [placementScene, busyScene, needsScene, nightScene]) admitted(build());
  assert.equal(admitted(nightScene()).clock.start_hour, 22);
});
