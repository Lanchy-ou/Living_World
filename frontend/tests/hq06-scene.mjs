// Exercise Watch itself, including its replay loader, camera, sun fit and lens.
import { Vector3 } from "three";
import { getValidator, exampleFile } from "../src/replay/loader.ts";
import { ReplayStore } from "../src/replay/store.ts";
import { openWatch } from "../src/render3d/watch.ts";

const result = getValidator().validateText(new TextDecoder().decode(await exampleFile.arrayBuffer()));
if (!result.ok) throw Error(JSON.stringify(result.error));
const store = new ReplayStore();
store.load(result.bundle);
const canvas = document.querySelector("canvas");
const controller = new AbortController();
const watch = await openWatch(canvas, document.querySelector("div"), store,
  store.getState().bundle, controller.signal, { fruit: String, canteen: String, stock: String });
const { rig, scene } = watch.stage;
const { shadow } = scene.children.find(child => child.castShadow && child.isDirectionalLight);
const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
const gl = canvas.getContext("webgl2");

window.capture = async (stop, view, shift) => {
  store.seek(33);
  const { position } = watch.settled(33).find(person => person.id === "ella");
  const point = view === "edge" ? position : { x: 16.5, y: 0, z: 36.5 };
  rig.stop(stop);
  rig.focus(point);
  rig.pan(shift, view === "edge" ? 442 : 0);
  watch.stage.invalidateShadows();
  for (let i = 0; i < 3; i++) await frame();
  if (store.getState().playing || canvas.dataset.tick !== "33" || rig.level !== stop) throw Error("Unsettled");
  const at = rig.project(point.x, point.y, point.z);
  const texel = new Vector3(point.x, point.y, point.z).applyMatrix4(shadow.matrix);
  const { right, top } = shadow.camera;
  return {
    camera: watch.describe().camera, at, lens: Number(canvas.dataset.lens),
    texel: [texel.x * shadow.mapSize.x, texel.y * shadow.mapSize.y],
    span: [2 * right, 2 * top], samples: gl.getParameter(gl.SAMPLES),
    error: gl.getError(), image: canvas.toDataURL(),
  };
};
window.stopWatch = () => controller.abort();
