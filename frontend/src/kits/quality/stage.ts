import * as T from "three";
import { daylight, lensStrength, type Distance } from "../../render3d/description.ts";
import { makeLens } from "../../render3d/lens.ts";
import rig from "./rig.json";

export type View = keyof typeof rig.views;
export type Lod = "close" | "mid" | "map";
export interface Settings {
  id: string;
  view: View;
  mode: "grey" | "wire" | "material";
  light: "day" | "dusk" | "night";
  dpr: number;
  lens: boolean;
  context: "studio" | "cove";
  count: number;
  lod: "auto" | Lod;
}

export const distance = (view: View) => view === "mid" || view === "map" ? view : "close";
const levels: Record<Lod, Distance> = { close: "Close", mid: "Mid", map: "Island" };

// The Watch stage keeps light() and fitShadow() private. Use its clock, linear tints,
// directions and texel snap here so the inspection cameras can share the same pass.
export function stage(canvas: HTMLCanvasElement) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.info.autoReset = false;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;
  const scene = new T.Scene();
  const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 320);
  const hemi = new T.HemisphereLight(), fill = new T.DirectionalLight();
  const rim = new T.DirectionalLight(), sun = new T.DirectionalLight();
  fill.position.set(1, 0.7, 0.65);
  rim.position.set(-0.45, 0.5, -0.74);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow, { bias: -0.0004, normalBias: 0.012, radius: 2.4 });
  scene.add(hemi, fill, rim, sun, sun.target);
  const lens = makeLens();
  let strength = 0;
  function frame(s: Settings, origin: T.Vector3, look?: {
    sky: { value: T.Color }; graze: { value: T.Color }; dents: { value: number }; prints: { value: number };
  }) {
    renderer.setPixelRatio(s.dpr);
    renderer.setSize(rig.width, rig.height, false);
    lens.resize(canvas.width, canvas.height);
    const view = rig.views[s.view];
    const height = view.height, width = height * rig.width / rig.height;
    const yaw = T.MathUtils.degToRad(view.yaw), pitch = T.MathUtils.degToRad(view.pitch);
    const target = new T.Vector3().fromArray(view.target).add(origin);
    Object.assign(camera, { left: -width / 2, right: width / 2, top: height / 2, bottom: -height / 2 });
    camera.position.setFromSphericalCoords(100, Math.PI / 2 - pitch, yaw).add(target);
    camera.lookAt(target);
    camera.updateProjectionMatrix();
    strength = lensStrength("Watch", levels[distance(s.view)], !s.lens);

    const day = daylight(0, { tick_minutes: 10, start_hour: { day: 14, dusk: 20.5, night: 23 }[s.light],
      day_start_hour: 6, day_end_hour: 20 } as Parameters<typeof daylight>[1]);
    const twilight = 4 * day * (1 - day);
    const tint = (a: string, b: string) => new T.Color(a).lerp(new T.Color(b), day);
    hemi.color.copy(tint("#93A8C4", "#D5E3F6"));
    hemi.groundColor.copy(tint("#59646F", "#D8C3AA"));
    hemi.intensity = 0.7 + 0.3 * day;
    fill.color.copy(tint("#8FB0CF", "#DCE9F7"));
    fill.intensity = 0.26 + 0.14 * day;
    rim.color.copy(tint("#A9C3E4", "#FFF1DC"));
    rim.intensity = 0.5 + 0.55 * day;
    sun.color.copy(tint("#C4D4EC", "#FFEBD0")).lerp(new T.Color("#FFB786"), twilight);
    sun.intensity = 1.2 + 2.2 * day;
    scene.background = tint("#203347", "#538A89");
    if (look) {
      look.sky.value.copy(tint("#5B7C9E", "#CFE6F2"));
      look.graze.value.setRGB(0.035, 0.05, 0.075).lerp(new T.Color(0.19, 0.085, 0.043), day);
      look.dents.value = T.MathUtils.clamp((rig.height / height - 12) / 60, 0.15, 1);
      look.prints.value = T.MathUtils.clamp((rig.height / height - 75) / 45, 0, 1);
    }

    const direction = new T.Vector3(-0.5, 0.74 - 0.3 * twilight, 0.45).normalize();
    const reach = Math.hypot(width, height * Math.SQRT2) / 2 + 2.5;
    const step = 2 * reach / sun.shadow.mapSize.x;
    const aim = new T.Matrix4().lookAt(direction, new T.Vector3(), camera.up);
    for (const i of [0, 1]) {
      const axis = new T.Vector3().setFromMatrixColumn(aim, i);
      target.addScaledVector(axis, Math.round(target.dot(axis) / step) * step - target.dot(axis));
    }
    sun.target.position.copy(target);
    sun.position.copy(target).addScaledVector(direction, reach + 8);
    Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach,
      near: 0.1, far: 2 * reach + 16 });
    sun.shadow.camera.updateProjectionMatrix();
    renderer.shadowMap.needsUpdate = true;
  }
  function paint() {
    renderer.info.reset();
    lens.draw(renderer, scene, camera, strength);
  }
  return { scene, renderer, frame, paint };
}
