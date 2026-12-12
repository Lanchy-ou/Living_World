import * as THREE from "three";
import { YAW } from "../../render3d/field.ts";
import { clayMaterial, type Look } from "../../render3d/material.ts";
import { models, type Asset, type Stop } from "./models.ts";

// Crop the 1600 x 924 Watch canvas. The kit galleries use 56 tiles for a map view.
const tiles = { Close: 6.5, Mid: 15, Map: 56 };
export interface View { stop: Stop; night: boolean; inspect: boolean; angle: number }

export async function studio(canvas: HTMLCanvasElement) {
  const clay = clayMaterial(), look = clay.userData.look as Look;
  const { assets, pair, fire } = await models(clay);
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  const output = canvas.getContext("2d")!;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera();
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(180, 180), new THREE.MeshStandardMaterial({ color: "#d8cdbb" }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;

  // Day and night endpoints of Watch's light rig. The subject alone casts a
  // shadow on a plain table, with the same shadow camera on the two sides.
  const hemi = new THREE.HemisphereLight(), fill = new THREE.DirectionalLight();
  const rim = new THREE.DirectionalLight(), sun = new THREE.DirectionalLight();
  fill.position.set(1, 0.7, 0.65);
  rim.position.set(-0.45, 0.5, -0.74);
  sun.position.set(-0.5, 0.74, 0.45).multiplyScalar(10);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.012;
  sun.shadow.radius = 2.4;
  Object.assign(sun.shadow.camera, { left: -2, right: 2, top: 2, bottom: -2, near: 0.1, far: 22 });
  sun.shadow.camera.updateProjectionMatrix();
  scene.add(floor, hemi, fill, rim, sun);

  function illuminate(night: boolean, px: number) {
    hemi.color.set(night ? "#93A8C4" : "#D5E3F6");
    hemi.groundColor.set(night ? "#59646F" : "#D8C3AA");
    hemi.intensity = night ? 0.7 : 1;
    fill.color.set(night ? "#8FB0CF" : "#DCE9F7");
    fill.intensity = night ? 0.26 : 0.4;
    rim.color.set(night ? "#A9C3E4" : "#FFF1DC");
    rim.intensity = night ? 0.5 : 1.05;
    sun.color.set(night ? "#C4D4EC" : "#FFEBD0");
    sun.intensity = night ? 1.2 : 3.4;
    look.sky.value.set(night ? "#5B7C9E" : "#CFE6F2");
    if (night) look.graze.value.setRGB(0.035, 0.05, 0.075);
    else look.graze.value.setRGB(0.19, 0.085, 0.043);
    look.dents.value = THREE.MathUtils.clamp((px - 12) / 60, 0.15, 1);
    look.prints.value = THREE.MathUtils.clamp((px - 75) / 45, 0, 1);
    fire.userData.glow.value = night ? 1 : 0.12;
  }

  let shown = "", subjects: ReturnType<typeof pair>;
  const sphere = new THREE.Sphere();
  function draw(asset: Asset, view: View) {
    const key = [asset.family, asset.node, view.stop].join("/");
    if (shown !== key) {
      subjects = pair(asset, view.stop);
      const bounds = new THREE.Box3();
      for (const {root} of subjects) bounds.expandByObject(root, true);
      bounds.min.y = Math.max(0, bounds.min.y);
      bounds.getBoundingSphere(sphere);
      shown = key;
    }
    // Equal, integer backing-store widths keep subpixel positions identical.
    const ratio = Math.min(1.5, devicePixelRatio);
    const w = Math.floor(canvas.clientWidth * ratio / 2), h = Math.floor(canvas.clientHeight * ratio);
    if (renderer.domElement.width !== w || canvas.width !== w * 2 || canvas.height !== h) {
      renderer.setSize(w, h, false);
      canvas.width = w * 2;
      canvas.height = h;
    }
    const native = 924 / tiles[view.stop];
    const px = view.inspect ? Math.min(w, h) * 0.87 / (2 * sphere.radius) : native * ratio;
    illuminate(view.night, native);
    const yaw = YAW + THREE.MathUtils.degToRad(view.angle);
    camera.position.set(Math.sin(yaw), 1, Math.cos(yaw)).multiplyScalar(32).add(sphere.center);
    camera.lookAt(sphere.center);
    Object.assign(camera, { left: -w / (2 * px), right: w / (2 * px), top: h / (2 * px), bottom: -h / (2 * px) });
    camera.updateProjectionMatrix();
    // Render both from the same world AND screen origin. Even the shadow filter
    // samples then match, which is not true for two side-by-side WebGL viewports.
    subjects.forEach(({root}, i) => {
      scene.add(root);
      renderer.render(scene, camera);
      output.drawImage(renderer.domElement, i * w, 0);
      scene.remove(root);
    });
    return { pxPerTile: px / ratio, triangles: subjects.map(s => s.triangles), copies: subjects[0].copies };
  }
  const gl = renderer.getContext(), debug = gl.getExtension("WEBGL_debug_renderer_info");
  const gpu = debug ? String(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)) : "unknown";
  return { assets, draw, gpu };
}
