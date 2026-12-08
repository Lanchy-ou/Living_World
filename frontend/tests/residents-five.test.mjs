// CH-03: Leo and Hana beside Ella, Mia and Ryan. The checks read the committed figure
// library, the theme accents and a synthetic five-resident display/0.2 scene.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as THREE from "three";
import { terrainField } from "../src/render3d/field.ts";
import { makeFigures } from "../src/render3d/figures.ts";
import { residentPlacement } from "../src/render3d/placement.ts";
import { rosterDesigns } from "../src/render3d/residents/identity.ts";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { residentCard } from "../src/watch/resident.ts";
import { residentAccents, themeProperties } from "../src/theme/watch.ts";
import { validator } from "./lib/env.mjs";
import { FIVE, fiveScene } from "./lib/five-residents.mjs";

const NEW = ["leo", "hana"];
const bytes = readFileSync(new URL("../public/clay/residents.glb", import.meta.url));
const jsonLength = bytes.readUInt32LE(12);
const gltf = JSON.parse(bytes.toString("utf8", 20, 20 + jsonLength));
const bin = bytes.subarray(20 + jsonLength + 8);
const view = i => {
  const { byteOffset = 0, byteLength } = gltf.bufferViews[i];
  return bin.subarray(byteOffset, byteOffset + byteLength);
};
/** Accessor values as a typed array; the exporter packs each accessor tightly. */
function accessor(i) {
  const { bufferView, componentType, count, type } = gltf.accessors[i];
  const width = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[type];
  const Kind = { 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }[componentType];
  const raw = view(bufferView);
  return new Kind(raw.buffer.slice(raw.byteOffset, raw.byteOffset + count * width * Kind.BYTES_PER_ELEMENT));
}
const node = name => gltf.nodes.find(n => n.name === name);
const primitive = name => gltf.meshes[node(name).mesh].primitives[0];
function bounds(values, width) {
  const min = Array(width).fill(Infinity), max = Array(width).fill(-Infinity);
  values.forEach((v, i) => {
    min[i % width] = Math.min(min[i % width], v);
    max[i % width] = Math.max(max[i % width], v);
  });
  return { min, max };
}

test("CH-03 Leo and Hana follow the resident scene contract: nodes, soles, height and front", () => {
  for (const id of NEW) {
    const root = node(id);
    const children = root.children.map(i => gltf.nodes[i].name).sort();
    assert.deepEqual(children, ["apples-hand", "canteen-hand", "clay", "face", "head"].map(part => id + "-" + part));
    assert.deepEqual(node(id + "-canteen-hand").children.map(i => gltf.nodes[i].name), [id + "-canteen"]);
    const body = bounds(accessor(primitive(id + "-clay").attributes.POSITION), 3);
    assert.ok(Math.abs(body.min[1]) < 1e-6, `${id} soles at Y=0: ${body.min[1]}`);
    assert.ok(body.max[1] > 0.97 && body.max[1] < 1.03, `${id} is about one tile tall: ${body.max[1]}`);
    // The face decal is on the +Z side, and the head is about a third of the figure (D3).
    const face = bounds(accessor(primitive(id + "-face").attributes.POSITION), 3);
    assert.ok(face.max[2] > 0.08 && face.min[2] + face.max[2] > 0, `${id} faces +Z`);
    const head = (body.max[1] - face.min[1]) / body.max[1];
    assert.ok(head > 0.3 && head < 0.4, `${id} head share ${head.toFixed(3)}`);
    // Both hands hang clear of the body's axis, at the same height on either side.
    const [apples, canteen] = ["apples-hand", "canteen-hand"].map(part => node(id + "-" + part).translation);
    assert.ok(apples[0] < -0.15 && canteen[0] > 0.15 && apples[1] === canteen[1]);
    assert.ok(node(id + "-head").translation[1] > face.min[1]);
  }
});

test("CH-03 face paint: the GLB embeds the checked-in five-cell strips and maps the first cell", () => {
  for (const id of [...FIVE]) {
    const strip = readFileSync(new URL(`../../tools/blender/residents/paint/${id}-paint.png`, import.meta.url));
    assert.equal(strip.toString("latin1", 1, 4), "PNG");
    assert.deepEqual([strip.readUInt32BE(16), strip.readUInt32BE(20)], [1920, 384], `${id} strip is five square cells`);
    const material = gltf.materials[primitive(id + "-face").material];
    const image = gltf.images[gltf.textures[material.pbrMetallicRoughness.baseColorTexture.index].source];
    assert.ok(view(image.bufferView).equals(strip), `${id} strip is the source of record`);
  }
  for (const id of NEW) {
    // The decal's own U range stays inside the first cell, so `index / 5` selects a cell.
    const u = bounds(accessor(primitive(id + "-face").attributes.TEXCOORD_0), 2);
    assert.ok(u.min[0] >= 0 && u.max[0] <= 0.2, `${id} U ${u.min[0]}..${u.max[0]}`);
  }
});

test("CH-03 identity: letters L and H, their accents, and tile contrast under the theme's rule", () => {
  assert.deepEqual(residentAccents.leo, { letter: "L", shirt: "#ae8229" });
  assert.deepEqual(residentAccents.hana, { letter: "H", shirt: "#6b4a6e" });
  const designs = rosterDesigns(FIVE.map(id => ({ id, display_name: id, control: "rule" })));
  assert.deepEqual(designs.map(d => [d.asset, d.letter]),
    [["ella", "E"], ["mia", "M"], ["ryan", "R"], ["leo", "L"], ["hana", "H"]]);
  // A stranger whose name starts with a taken letter keeps the neutral figure and a free tag.
  const mixed = rosterDesigns([{ id: "leo", display_name: "Leo" }, { id: "lena", display_name: "Lena" },
    { id: "hana", display_name: "Hana" }, { id: "hugo", display_name: "Hugo" }]);
  assert.deepEqual(mixed.map(d => [d.asset, d.letter]), [["leo", "L"], ["neutral", "A"], ["hana", "H"], ["neutral", "B"]]);

  // The letter tile and the roster name band mix the accent with a dark tone (watch.css).
  const css = readFileSync(new URL("../src/styles/watch.css", import.meta.url), "utf8");
  const rule = selector => new RegExp(selector.replace(".", "\\.") +
    " \\{[^}]*background: color-mix\\(in srgb, var\\(--shirt\\) (\\d+)%, ([^)]+\\)?)\\);[^}]*color: #fff;").exec(css);
  const rgb = hex => hex.slice(1).match(/../g).map(h => parseInt(h, 16) / 255);
  const channel = v => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  const contrast = ([r, g, b]) => 1.05 / (0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b) + 0.05);
  for (const selector of [".letter", ".mini-name"]) {
    const [, share, tone] = rule(selector);
    const dark = rgb(tone === "var(--deep)" ? themeProperties["--deep"] : tone);
    const mix = hex => rgb(hex).map((v, i) => v * share / 100 + dark[i] * (1 - share / 100));
    for (const id of NEW) {
      const ratio = contrast(mix(residentAccents[id].shirt));
      assert.ok(ratio >= 4.5, `${id} ${selector}: ${ratio.toFixed(2)}`);
    }
    // Leo's clay mustard itself does not reach the rule, which is why his accent is darker.
    assert.ok(contrast(mix("#c4932f")) < 4.5);
  }
});

/** The figure library as the scene reads it: real positions, indices and node offsets. */
function library() {
  const scene = new THREE.Group();
  const build = index => {
    const { name, mesh, children = [], translation } = gltf.nodes[index];
    let made;
    if (mesh === undefined) made = new THREE.Group();
    else {
      const { attributes, indices } = gltf.meshes[mesh].primitives[0];
      const shape = new THREE.BufferGeometry();
      shape.setAttribute("position", new THREE.BufferAttribute(accessor(attributes.POSITION), 3));
      shape.setIndex(new THREE.BufferAttribute(accessor(indices), 1));
      made = new THREE.Mesh(shape, new THREE.MeshStandardMaterial(
        name.endsWith("-face") ? { map: new THREE.DataTexture(new Uint8Array(4 * 5), 5, 1) } : {}));
    }
    made.name = name;
    if (translation) made.position.fromArray(translation);
    for (const child of children) made.add(build(child));
    return made;
  };
  for (const index of gltf.scenes[gltf.scene].nodes) scene.add(build(index));
  return scene;
}

function stage(replay) {
  const result = validator.validateValue(replay);
  assert.ok(result.ok, result.ok ? "" : result.error.message);
  const bundle = result.bundle;
  const field = terrainField(bundle.map.rows);
  const designs = rosterDesigns(bundle.residents);
  const figures = makeFigures({
    library: library(), apple: new THREE.SphereGeometry(0.05), clay: new THREE.MeshStandardMaterial(), field,
    roster: bundle.residents.map(({ id }, i) => ({ id, design: designs[i] })),
  });
  const sample = createResidentModel(bundle, residentPlacement(field));
  const show = tick => {
    const views = new Map(sample(tick).map(v => [v.id, v]));
    figures.apply([...views.values()]);
    return { views, seen: new Map(figures.describe().map(f => [f.id, f])) };
  };
  return { bundle, figures, show };
}

test("CH-03 the five-resident scene: own figures, loads, and expressions from the recorded needs", () => {
  for (const night of [false, true]) {
    const { bundle, show } = stage(fiveScene({ night }));
    const start = show(0);
    assert.deepEqual(FIVE.map(id => [start.seen.get(id).asset, start.views.get(id).tag]),
      [["ella", "E"], ["mia", "M"], ["ryan", "R"], ["leo", "L"], ["hana", "H"]]);
    assert.ok(FIVE.every(id => start.views.get(id).pose === "upright" && !start.seen.get(id).lying));
    const loaded = show(1).seen;
    assert.deepEqual([loaded.get("leo").apples, loaded.get("leo").canteen], [2, false]);
    assert.deepEqual([loaded.get("hana").apples, loaded.get("hana").canteen], [2, true]);
    const roster = id => bundle.residents.find(r => r.id === id);
    const faces = id => [0, 1, 2, 4].map(tick => residentCard(bundle, roster(id), tick, bundle.need_thresholds).expression);
    assert.deepEqual(faces("leo"), ["calm", "hungry", "worried", "tired"]);
    assert.deepEqual(faces("hana"), ["calm", "tired", "hungry", "worried"]);
  }
});

test("CH-03 lying: asleep and dead, Leo's tuft and Hana's bun stay on or above the ground", () => {
  const { figures, show } = stage(fiveScene());
  const extent = id => {
    const outer = figures.root.getObjectByName("resident:" + id);
    return { ground: outer.position.y, box: new THREE.Box3().setFromObject(outer.getObjectByName(id), true),
      head: outer.getObjectByName(id + "-head").getWorldPosition(new THREE.Vector3()) };
  };
  show(0);
  for (const id of NEW) {
    const { ground, box } = extent(id);
    assert.ok(Math.abs(box.min.y - ground) < 1e-6 && box.max.y - ground > 0.97, `${id} stands on the ground`);
  }
  for (const [tick, pose] of [[3, "sleeping"], [5, "dead"]]) {
    const { views, seen } = show(tick);
    for (const id of NEW) {
      const v = views.get(id), { ground, box, head } = extent(id);
      assert.equal(v.pose, pose);
      assert.equal(v.greyed, pose === "dead");
      assert.equal(v.tag, id[0].toUpperCase() + (pose === "dead" ? " ×" : ""));
      assert.ok(seen.get(id).lying && seen.get(id).greyed === (pose === "dead"));
      // The back of the hair (the bun, the swept locks) is the lowest point and rests on the ground.
      assert.ok(box.min.y - ground > -1e-6 && box.min.y - ground < 1e-3, `${id} ${pose}: lowest point ${box.min.y - ground}`);
      assert.ok(head.y > ground && box.max.y - ground < 0.45, `${id} ${pose} lies flat`);
      // The whole length stays inside the recorded footprint disc.
      const reach = Math.max(box.max.x - v.position.x, v.position.x - box.min.x, box.max.z - v.position.z, v.position.z - box.min.z);
      assert.ok(reach <= v.footprint.radius, `${id} ${pose}: reach ${reach.toFixed(3)}`);
    }
    for (const id of ["ella", "mia", "ryan"]) assert.equal(views.get(id).pose, "upright");
  }
});
