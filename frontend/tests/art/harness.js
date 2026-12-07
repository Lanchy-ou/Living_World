// Dev-only capture page for art tasks. It opens the Watch stage on a chosen map, clock and
// camera without the app shell, from this checkout or from a baseline copy of render3d
// (see capture.py). Served by `vite` in dev mode only; the production build never includes it.
const query = new URLSearchParams(location.search);
const param = (name, fallback) => query.get(name) ?? fallback;

const maps = {
  // Every scatter kind and landmark within one Close frame.
  study: [
    "~~~~~~~~~~~~~~~~~~",
    "~~..............~~",
    "~..,,,,^^^^,,WW..~",
    "~.,,F,,^^^^^,WWW.~",
    "~.,,,,,,^^^,,,WW.~",
    "~.,,,S,,,,,F,,,,.~",
    "~.,MM,,,,,,,,C,,.~",
    "~.,MM,,,F,,,,,,..~",
    "~~..............~~",
    "~~~~~~~~~~~~~~~~~~",
  ],
  // Wide bands of each cover, so every scatter kind appears several times.
  gallery: [
    "~~~~~~~~~~~~~~~~~~~~~~",
    "~~..................~~",
    "~....,,,,,,,,WWWWW...~",
    "~....,,C,,,,,WWWWW...~",
    "~....,,,,,,,,WWWW....~",
    "~....,,,,,,MM,,,,....~",
    "~....,,S,,,MM,,F,....~",
    "~....,,,,,,,,,,,,....~",
    "~....^^^^,,,,,,,,....~",
    "~....^^^^............~",
    "~~..................~~",
    "~~~~~~~~~~~~~~~~~~~~~~",
  ],
};

const base = param("base", "0") === "1";
const { openStage } = base
  ? await import("/node_modules/.art02-base/src/render3d/stage.ts")
  : await import("../../src/render3d/stage.ts");

const fixture = await (await fetch("../fixtures/display-v2/" + param("fixture", "dialogue") + ".json")).json();
const rows = maps[param("map", "")] ?? fixture.map.rows;
const stocks = param("stock", "3,8,0,5,2").split(",").map(Number);
const fruit_trees = [];
rows.forEach((row, y) => [...row].forEach((symbol, x) => {
  if (symbol === "F") fruit_trees.push({ id: "tree_" + fruit_trees.length, position: { x, y },
    stock: stocks[fruit_trees.length % stocks.length] });
}));
const pile = param("pile", "");
const [px, py, quantity] = pile.split(",").map(Number);
const frame = { tick: 0, fruit_trees, residents: [], corpses: [],
  ground_fruit: pile ? [{ position: { x: px, y: py }, quantity }] : [], ground_canteen: null };
// The clock starts at the requested minute so tick 0 is the captured time of day.
const minutes = Math.round(Number(param("hour", "14")) * 60);
const clock = { tick_minutes: 10, start_hour: 0, day_start_hour: 6, day_end_hour: 20 };
const tick = minutes / 10;
const bundle = { map: { rows }, clock, frames: Array.from({ length: tick + 1 }, (_, i) => ({ ...frame, tick: i })) };
const state = { bundle, currentTick: tick, playing: false, speed: 1, selectedResidentId: null };
const store = { getState: () => state, subscribe: () => () => {} };

document.body.dataset.badges = param("badges", "1");
const canvas = document.getElementById("stage");
const stage = await openStage(canvas, document.getElementById("overlay"), store, bundle,
  new AbortController().signal);
const rig = stage.rig;

// Residents stand in for FE-04's integration: figures from the GLB, facing the camera.
const cast = param("residents", "");
if (cast) {
  const THREE = await import("three");
  const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
  const figures = (await new GLTFLoader().loadAsync(
    (base ? "/node_modules/.art02-base/public" : "") + "/clay/residents.glb")).scene;
  let clay;
  stage.scene.traverse(node => { if (node.isInstancedMesh) clay = node.material; });
  if (!base) clay = (await import("../../src/render3d/material.ts")).figureMaterial(stage.clay);
  const accents = ["#7a5a9c", "#9c7a3a", "#3a7a5a", "#9c3a5a"];
  const named = ["ella", "mia", "ryan"];
  const [ax, az] = param("at", "8,5").split(",").map(Number);
  const list = cast === "fixture"
    ? fixture.frames[0].residents.map(r => ({ asset: named.includes(r.id) ? r.id : "neutral",
        x: r.position.x + 0.5, z: r.position.y + 0.5 }))
    : cast.split(",").map((asset, i) => ({ asset, x: ax + 0.85 * i, z: az }));
  list.forEach(({ asset, x, z }, i) => {
    const model = figures.getObjectByName(asset).clone(true);
    model.traverse(node => {
      if (node.name.endsWith("-canteen")) node.visible = false;
      if (!node.isMesh || node.name.endsWith("-face")) return;
      node.castShadow = node.receiveShadow = true;
      node.material = clay;
      if (node.name === "neutral-shirt") {
        node.material = clay.clone();
        node.material.onBeforeCompile = clay.onBeforeCompile;
        node.material.customProgramCacheKey = clay.customProgramCacheKey;
        node.material.color.set(accents[i % accents.length]);
      }
    });
    model.position.set(x, stage.field.sample(x, z).y, z);
    model.rotation.y = 28 * Math.PI / 180;
    stage.scene.add(model);
  });
}
rig.stop(param("level", "Island"));
if (query.has("h")) rig.zoom(rig.height / Number(query.get("h")));
if (query.has("x")) {
  rig.followId = "capture";
  rig.follow("capture", { x: Number(query.get("x")), z: Number(query.get("z")) });
}
window.art = { stage, rig, state };
let frames = 0;
stage.onFrame(() => { if (++frames === 6) document.body.dataset.ready = "1"; });
