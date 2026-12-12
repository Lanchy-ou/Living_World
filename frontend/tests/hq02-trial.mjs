// Fixed, test-only still life. None of these specimens enter the viewer.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { getValidator, exampleFile } from "../src/replay/loader.ts";
import { ReplayStore } from "../src/replay/store.ts";
import { openWatch } from "../src/render3d/watch.ts";
import { figureMaterial } from "../src/render3d/material.ts";
import { YAW } from "../src/render3d/field.ts";

const result = getValidator().validateText(new TextDecoder().decode(await exampleFile.arrayBuffer()));
if (!result.ok) throw Error(JSON.stringify(result.error));
const store = new ReplayStore();
store.load(result.bundle);
const canvas = document.querySelector("canvas");
const controller = new AbortController();
const load = path => new GLTFLoader().loadAsync(path).then(file => file.scene);
const [village, people] = await Promise.all([load("village.glb"), load("clay/residents.glb")]);

// Queue one callback before Watch and another after it. No browser compositing
// in the interval. Record idle and explicitly refreshed shadow frames separately.
let start, sample;
function before() {
  if (sample) {
    if (sample.redraw) stage.invalidateShadows();
    start = performance.now();
  }
  requestAnimationFrame(before);
}
requestAnimationFrame(before);
const watch = await openWatch(canvas, document.querySelector("div"), store,
  store.getState().bundle, controller.signal, { fruit: String, canteen: String, stock: String });
const { stage } = watch;
const { rig, scene, stats, clay } = stage;
const house = new THREE.Mesh(undefined, clay);
house.position.set(13.3, 0, 36.4);
house.castShadow = house.receiveShadow = true;
const ella = people.getObjectByName("ella");
const cloth = figureMaterial(clay);
ella.traverse(node => {
  if (node.isMesh && !node.name.endsWith("-face")) {
    node.material = cloth;
    node.castShadow = node.receiveShadow = true;
  }
});
ella.rotation.y = YAW + .15;
ella.position.set(12.2, 0, 38.15);
scene.add(house, ella);
const gl = canvas.getContext("webgl2");
const pixel = new Uint8Array(4);
const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
async function place(stop, tick, view) {
  store.seek(tick);
  const level = { Island: "_map", Mid: "_mid", Close: "" }[stop];
  house.geometry = village.getObjectByName("shore_cottage" + level).geometry;
  rig.stop(stop);
  if (stop !== "Island") {
    // Peripheral tests reframe the same still life along the ground-depth axis.
    const focus = view === "face" ? ella.position : house.position;
    const offset = view === "face" ? -.68 * rig.height : view === "roof" ?
      .65 * rig.height - 4.03 : -1.45;
    rig.focus({ x: focus.x + Math.sin(YAW) * offset, z: focus.z + Math.cos(YAW) * offset });
  }
  stage.invalidateShadows();
  for (let i = 0; i < 4; ++i) await frame();
  if (Number(canvas.dataset.tick) !== tick || rig.level !== stop) throw Error("Unsettled camera");
  const { camera } = watch.describe();
  return {
    camera, house: rig.project(house.position.x, 0, house.position.z),
    face: rig.project(ella.position.x, 0, ella.position.z), scale: rig.pxPerTile,
    size: [gl.drawingBufferWidth, gl.drawingBufferHeight],
    samples: gl.getParameter(gl.SAMPLES), options: gl.getInternalformatParameter(
      gl.RENDERBUFFER, gl.RGBA16F, gl.SAMPLES).join(","), error: gl.getError(),
  };
}

async function measure(count) {
  const draws = [];
  for (let i = 0; i < count + 4; i++) {
    const previous = stats.frames;
    sample = { redraw: i % 2 === 0 };
    await frame();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    const ms = performance.now() - start;
    if (stats.frames !== previous + 1 || ms < 0) throw Error("Missed draw");
    if (i >= 4) draws.push({ ms, ...sample, calls: stats.calls, triangles: stats.triangles });
    sample = null;
  }
  return draws;
}
async function detail() {
  await place("Close", 36, "main");
  // Compare the first pan frame with a settled draw at the same destination.
  rig.pan(48, 0);
  await frame();
  const pan = canvas.toDataURL();
  for (let i = 0; i < 5; ++i) await frame();
  const still = canvas.toDataURL();
  rig.focus({ x: 38.5, z: 30.5 });
  for (let i = 0; i < 5; ++i) await frame();
  return { pan, still, spring: canvas.toDataURL() };
}
window.trial = { place, measure, detail };
