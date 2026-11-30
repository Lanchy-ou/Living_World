// Soft clay diorama on the shared demo island. Model pigments and seam occlusion come from Blender.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import glbUrl from "../../../style-slice-clay/assets/slice-clay.glb?url";
import { clayMaterial } from "./clay";
import { OrthoRig, YAW } from "../../shared/engine/camera";
import {
  CAVE, FRUIT_TREES, GROUND_APPLES, MAP_H, MAP_W, MOODS, RESIDENTS, SPRING, START_TIME,
  COAST_ROCKS, clock, daylight, hash2, inBlob, poseAt, terrainAt, treeStock, valueNoise, type Mood, type ResidentId,
} from "../../shared/scenario";
import { faceTexture } from "./faces";
import { buildGround, buildWater, groundHeight } from "./ground";
import "./slice.css";

const root = document.getElementById("app") as HTMLElement;
const canvas = document.createElement("canvas");
root.appendChild(canvas);
const overlay = document.createElement("div");
overlay.className = "overlay";
root.appendChild(overlay);

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
renderer.info.autoReset = false;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;

const scene = new THREE.Scene();
const sky = new THREE.Color();
scene.background = sky;
const rig = new OrthoRig();

const hemi = new THREE.HemisphereLight("#fff7ee", "#E4D4C9", 1.45);
scene.add(hemi);
const fill = new THREE.DirectionalLight("#DEEFFF", 0.92);
fill.position.set(1, 0.7, 0.65);
scene.add(fill);
const sun = new THREE.DirectionalLight("#fff0de", 2.95);
// From the upper left of the screen, so shadows fall down and to the right.
sun.position.set(32 - 20, 38, 33 + 24);
sun.target.position.set(32, 0, 33);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -44, right: 44, top: 44, bottom: -44, near: 1, far: 120 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.009;
sun.shadow.radius = 2;
scene.add(sun, sun.target);

scene.add(buildGround());
const water = buildWater();
scene.add(water.mesh);

// The small edge blur and output transform fit in one pass. Only the scene needs MSAA.
const target = new THREE.WebGLRenderTarget(1, 1, {type: THREE.HalfFloatType, samples: 2});
const lens = new THREE.ShaderMaterial({
  uniforms: {sceneColor: {value: target.texture}, pixel: {value: new THREE.Vector2()},
    radius: {value: 0}, band: {value: 0.32}},
  depthTest: false, depthWrite: false,
  vertexShader: `varying vec2 vUv;
    void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D sceneColor; uniform vec2 pixel;
    uniform float radius, band; varying vec2 vUv;
    void main(){
      float r=radius*smoothstep(band,band+.25,abs(vUv.y-.5));
      vec4 center=texture2D(sceneColor,vUv);
      if(r>.15){
        vec2 d=.66*r*pixel;
        center=.36*center+.16*(texture2D(sceneColor,vUv+d)+texture2D(sceneColor,vUv-d)
                 +texture2D(sceneColor,vUv+vec2(d.x,-d.y))+texture2D(sceneColor,vUv+vec2(-d.x,d.y)));
      }
      gl_FragColor=center;
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const output = new FullScreenQuad(lens);

// ---------------------------------------------------------------------------------------
// Assets
// ---------------------------------------------------------------------------------------

const clay = clayMaterial();
const lib = new Map<string, THREE.Object3D>();

function prepare(obj: THREE.Object3D): void {
  obj.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    if (o.name.startsWith("face_")) return;
    m.material = clay;
    m.castShadow = true;
    m.receiveShadow = true;
  });
}

function clone(name: string): THREE.Object3D {
  const src = lib.get(name);
  if (!src) throw new Error(`missing asset ${name}`);
  const c = src.clone(true);
  c.position.set(0, 0, 0);
  return c;
}

interface Inst { name: string; x: number; z: number; rot: number; s: number }

const scatterLods: {mesh: THREE.InstancedMesh; detail: THREE.BufferGeometry; map: THREE.BufferGeometry}[] = [];

function instanced(list: Inst[], name: string, shadow = true): THREE.InstancedMesh | null {
  const items = list.filter((i) => i.name === name);
  if (!items.length) return null;
  const src = lib.get(name) as THREE.Mesh;
  const im = new THREE.InstancedMesh(src.geometry, clay, items.length);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const tint = new THREE.Color();
  const up = new THREE.Vector3(0, 1, 0);
  items.forEach((it, i) => {
    q.setFromEuler(e.set(0, it.rot, 0));
    if (name.startsWith("coast_")) {
      const step = 0.125;
      const normal = new THREE.Vector3(
        groundHeight(it.x - step, it.z) - groundHeight(it.x + step, it.z),
        2 * step,
        groundHeight(it.x, it.z - step) - groundHeight(it.x, it.z + step),
      ).normalize();
      q.premultiply(new THREE.Quaternion().setFromUnitVectors(up, normal));
    }
    m.compose(new THREE.Vector3(it.x, groundHeight(it.x, it.z), it.z), q, new THREE.Vector3(it.s, it.s, it.s));
    im.setMatrixAt(i, m);
    // Small per-instance value and warmth shifts, so repeated models do not read as clones.
    const h = hash2(Math.floor(it.x * 7), Math.floor(it.z * 7), 3);
    tint.setRGB(0.88 + h * 0.2, 0.9 + h * 0.16, 0.86 + (1 - h) * 0.16);
    im.setColorAt(i, tint);
  });
  im.castShadow = shadow;
  im.receiveShadow = true;
  const map = lib.get(name + "_map") as THREE.Mesh | undefined;
  if (map) scatterLods.push({mesh: im, detail: src.geometry, map: map.geometry});
  return im;
}

function scatter(): Inst[] {
  const out: Inst[] = [];
  const reserved = new Set<string>([
    `${CAVE.x},${CAVE.y}`, `${SPRING.x},${SPRING.y}`, ...FRUIT_TREES.map((t) => `${t.x},${t.y}`),
  ]);
  for (let ty = 0; ty < MAP_H; ty++) {
    for (let tx = 0; tx < MAP_W; tx++) {
      if (reserved.has(`${tx},${ty}`)) continue;
      const t = terrainAt(tx, ty);
      const r = (k: number) => hash2(tx, ty, k);
      const at = (k: number, spread = 0.3) => ({ x: tx + 0.5 + (r(k) - 0.5) * 2 * spread, z: ty + 0.5 + (r(k + 1) - 0.5) * 2 * spread });
      const coastRock = t === "rock" && inBlob(tx + 0.5, ty + 0.5, COAST_ROCKS) < 1;
      if ((t === "beach" || coastRock) && r(67) < (coastRock ? 0.45 : 0.085)) {
        out.push({name: r(68) < 0.35 ? "coast_wood" : "coast_shell",
          ...at(69, 0.12), rot: r(71) * Math.PI * 2, s: 0.84 + r(72) * 0.2});
      }
      if (t === "woods") {
        if (r(1) < 0.92) {
          const kind = r(2) < 0.32 ? "tree_round_a" : r(3) < 0.5 ? "tree_pine_a" : "tree_pine_b";
          out.push({ name: kind, ...at(4, 0.26), rot: r(6) * Math.PI * 2, s: 0.95 + r(7) * 0.35 });
        }
        if (r(8) < 0.35) out.push({ name: "tuft", ...at(9, 0.42), rot: r(10) * 6.28, s: 0.9 });
      } else if (t === "rock") {
        if (r(1) < 0.7) {
          const kind = ["rock_a", "rock_b", "rock_c"][Math.floor(r(2) * 3)];
          out.push({ name: kind, ...at(3, 0.22), rot: r(5) * 6.28, s: 0.55 + r(6) * 0.5 });
        }
        if (r(7) < 0.6) out.push({ name: "pebble", ...at(8, 0.42), rot: r(9) * 6.28, s: 0.8 + r(10) * 0.9 });
      } else if (t === "grass") {
        // Tufts gather in drifts instead of an even sprinkle.
        const drift = valueNoise(tx * 0.22, ty * 0.22, 17);
        const n = drift < 0.45 ? (r(1) < 0.25 ? 1 : 0) : Math.floor(r(1) * 2 + (drift - 0.45) * 7);
        for (let k = 0; k < n; k++) {
          const f = r(20 + k);
          const kind = f < 0.07 ? "tuft_flower_w" : f < 0.12 ? "tuft_flower_y" : "tuft";
          out.push({ name: kind, ...at(30 + k * 3, 0.45), rot: r(40 + k) * 6.28, s: 0.85 + r(50 + k) * 0.5 });
        }
      } else if (t === "damp_moss") {
        out.push({ name: "moss_clump", ...at(1, 0.25), rot: r(3) * 6.28, s: 0.9 + r(4) * 0.6 });
      } else if (t === "beach") {
        if (r(1) < 0.05) out.push({ name: "pebble", ...at(2, 0.4), rot: r(4) * 6.28, s: 0.9 + r(5) });
      }
    }
  }
  return out;
}

const fruitTrees: { id: string; apples: THREE.Object3D[] }[] = [];
const residents = new Map<ResidentId, { obj: THREE.Object3D; face: THREE.Mesh; tag: HTMLElement }>();
const state = { mood: null as Mood | null, picked: false, lens: true, minute: START_TIME };

function lightAt(minute: number): void {
  const day = daylight(minute);
  const twilight = 4 * day * (1 - day);
  hemi.color.set("#B1C6EF").lerp(new THREE.Color("#FFF7EE"), day);
  hemi.groundColor.set("#888BAC").lerp(new THREE.Color("#E4D4C9"), day);
  hemi.intensity = 0.94 + 0.51 * day;
  fill.color.set("#A2C6E8").lerp(new THREE.Color("#DEEFFF"), day);
  fill.intensity = 0.60 + 0.32 * day;
  sun.color.set("#B5CDF4").lerp(new THREE.Color("#FFF0DE"), day)
    .lerp(new THREE.Color("#FFB786"), twilight);
  sun.intensity = 0.88 + 2.07 * day;
  sun.position.y = 38 - 19 * twilight;
  sky.set("#203347").lerp(new THREE.Color("#538A89"), day);
  water.light.value = day;
}

// A low, oval contact shadow anchors each specimen on the flat clay sheet.
// The larger key-light shadow is rendered once and refreshed when visibility changes.
function addContactShadows(items: Inst[]): void {
  const discs = items.filter(it => it.name.startsWith("tree") || it.name.startsWith("rock"))
    .map(it => ({x: it.x, z: it.z, radius: it.s * (it.name.startsWith("tree") ? .48 : .40)}));
  for (const tree of FRUIT_TREES) discs.push({x: tree.x+.5, z: tree.y+.5, radius: .69});
  discs.push({x: CAVE.x+.5, z: CAVE.y+.5, radius: 1.14});
  const stamp = document.createElement("canvas");
  stamp.width = stamp.height = 64;
  const ctx = stamp.getContext("2d")!;
  const grad = ctx.createRadialGradient(32,32,0,32,32,32);
  grad.addColorStop(0,"rgba(55,40,39,.45)");
  grad.addColorStop(.45,"rgba(66,52,48,.24)");
  grad.addColorStop(1,"rgba(76,62,50,0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0,0,64,64);
  const map = new THREE.CanvasTexture(stamp);
  map.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.MeshBasicMaterial({map, transparent: true, depthWrite: false});
  const geometry = new THREE.PlaneGeometry(2,2).rotateX(-Math.PI/2);
  const im = new THREE.InstancedMesh(geometry,material,discs.length);
  discs.forEach(({x,z,radius},i) => {
    const matrix = new THREE.Matrix4().makeScale(radius,1,radius*.85);
    matrix.setPosition(x,groundHeight(x,z)+.005,z);
    im.setMatrixAt(i,matrix);
  });
  scene.add(im);
  // Attached to each figure so the portrait visibility switch includes its footprint.
  for (const {id} of RESIDENTS) {
    const figure = residents.get(id)!.obj;
    const contact = new THREE.Mesh(geometry,material);
    contact.position.y = .004;
    contact.scale.set(.24,1,.16);
    figure.add(contact);
  }
}

function placeWorld(): void {
  const items = scatter();
  for (const name of ["tree_pine_a", "tree_pine_b", "tree_round_a", "rock_a", "rock_b", "rock_c", "pebble", "moss_clump", "coast_shell", "coast_wood"]) {
    const im = instanced(items, name);
    if (im) {
      im.name = name;
      scene.add(im);
    }
  }
  for (const name of ["tuft", "tuft_flower_w", "tuft_flower_y"]) {
    const im = instanced(items, name, false);
    if (im) scene.add(im);
  }
  for (const t of FRUIT_TREES) {
    const tree = clone("tree_fruit");
    tree.position.set(t.x + 0.5, 0, t.y + 0.5);
    tree.scale.setScalar(1.25);
    scene.add(tree);
    const apples = tree.children.filter((c) => c.name.startsWith("apple_")).sort((a, b) => a.name.localeCompare(b.name));
    fruitTrees.push({ id: t.id, apples });
  }
  const cave = clone("cave");
  cave.position.set(CAVE.x + 0.5, 0, CAVE.y + 0.4);
  cave.rotation.y = YAW * 0.8;
  cave.scale.setScalar(1.12);
  scene.add(cave);
  const spring = clone("spring");
  spring.position.set(SPRING.x + 0.5, 0, SPRING.y + 0.5);
  spring.scale.setScalar(1.52);
  scene.add(spring);
  for (let k = 0; k < GROUND_APPLES.quantity; k++) {
    const a = clone("apple");
    a.position.set(GROUND_APPLES.x + 0.38 + k * 0.13, 0, GROUND_APPLES.y + 0.5 + (k % 2) * 0.12);
    a.rotation.set(0.4 * k, k, 0.6);
    a.position.y = 0.0;
    scene.add(a);
  }
  for (const r of RESIDENTS) {
    const obj = clone(`char_${r.id}`);
    const face = obj.children.find((c) => c.name.startsWith("face_")) as THREE.Mesh;
    face.material = new THREE.MeshLambertMaterial({
      map: faceTexture(r.id, r.demoMood), transparent: true, alphaTest: 0.35, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2,
    });
    face.renderOrder = 2;
    scene.add(obj);
    const tag = document.createElement("div");
    tag.className = `tag tag-${r.control}`;
    tag.textContent = r.letter;
    overlay.appendChild(tag);
    residents.set(r.id, { obj, face, tag });
  }
  addContactShadows(items);
  setMinute(START_TIME);
  applyState();
}

function setMinute(minute: number): void {
  state.minute = minute;
  lightAt(minute);
  for (const [id, {obj}] of residents) {
    const p = poseAt(id, minute);
    obj.position.set(p.x, 0, p.y);
    const social = p.action === "talking" || p.action === "listening";
    const turn = Math.atan2(Math.sin(p.heading - YAW), Math.cos(p.heading - YAW));
    obj.rotation.y = social ? YAW + turn * 0.55 : p.heading;
  }
}

function applyState(): void {
  for (const t of fruitTrees) {
    const stock = state.picked ? 0 : treeStock(t.id, state.minute);
    // Apples are named left to right; reveal them in a spread order so a small stock
    // still reads around the crown rather than on one side.
    const order = [4, 1, 6, 2, 7, 0, 5, 3];
    t.apples.forEach((a, i) => { a.visible = order.indexOf(i) < stock; });
  }
  for (const r of RESIDENTS) {
    const it = residents.get(r.id);
    if (!it) continue;
    (it.face.material as THREE.MeshLambertMaterial).map = faceTexture(r.id, state.mood ?? r.demoMood);
    (it.face.material as THREE.MeshLambertMaterial).needsUpdate = true;
  }
  renderer.shadowMap.needsUpdate = true;
}

// ---------------------------------------------------------------------------------------
// Views and controls
// ---------------------------------------------------------------------------------------

type View = "full" | "mid" | "close" | "portrait";
const ella = () => residents.get("ella")?.obj.position ?? new THREE.Vector3(32, 0, 33);

// The character card's close-up: the same model and scene, seen from a low three-quarter
// angle with a long lens. The map camera looks down at 45°, which hides faces under hair.
const portraitCam = new THREE.PerspectiveCamera(16, 1, 0.1, 300);
let portrait = false;
let currentView: View = "full";
let followResident = false;

function aimPortrait(): void {
  const it = residents.get("ella");
  if (!it) return;
  const headPos = it.obj.position.clone().add(new THREE.Vector3(0, 0.78, 0));
  // Beside the spring the woods fill Ella's right three-quarter sightline.
  const side = it.obj.position.x > SPRING.x - 1 ? -28 : 28;
  const a = it.obj.rotation.y + THREE.MathUtils.degToRad(side);
  const dir = new THREE.Vector3(Math.sin(a), 0, Math.cos(a));
  portraitCam.position.copy(headPos).addScaledVector(dir, 4.6).add(new THREE.Vector3(0, 0.95, 0));
  portraitCam.lookAt(headPos.clone().add(new THREE.Vector3(0, -0.12, 0)));
}

function setView(v: View, instant = false): void {
  currentView = v;
  followResident = v === "mid" || v === "close";
  const focus = ella().clone();
  portrait = v === "portrait";
  // The card shows one resident; the others step out of frame instead of blocking it.
  for (const [id, r] of residents) r.obj.visible = !portrait || id === "ella";
  if (portrait) aimPortrait();
  const lensButton = document.querySelector<HTMLButtonElement>("[data-lens]")!;
  lensButton.disabled = portrait;
  lensButton.classList.toggle("on", state.lens && !portrait);
  renderer.shadowMap.needsUpdate = true;
  if (v === "full") rig.goTo(rig.fullTarget, rig.fullHeight, instant);
  if (v === "mid") rig.goTo(focus.clone().add(new THREE.Vector3(0.2, 0, -0.6)), 15, instant);
  if (v === "close") rig.goTo(focus.clone().add(new THREE.Vector3(0.4, 0, 0.2)), 6.5, instant);
  document.querySelectorAll<HTMLButtonElement>("[data-view]").forEach((b) => b.classList.toggle("on", b.dataset.view === v));
  location.hash = v;
}

const bar = document.createElement("div");
bar.className = "bar";
bar.innerHTML = `
  <div class="title"><b>Living Island</b><span>Soft clay diorama</span></div>
  <div class="group" aria-label="Camera">${(["full","mid","close","portrait"] as View[]).map(v => `<button data-view="${v}">${{full:"Island",mid:"Mid",close:"Close",portrait:"Portrait"}[v]}</button>`).join("")}</div>
  <div class="group"><button data-picked>Fruit stocked</button><button data-lens class="on">Lens</button></div>
  <div class="group moods" aria-label="Expression"><button data-mood="" class="on">Default</button>${MOODS.map(m => `<button data-mood="${m}">${m}</button>`).join("")}</div>
  <div class="group times" role="group" aria-label="Day 2 time"><span>Day 2</span>${[START_TIME, 1170, 1320].map(t =>
    `<button data-minute="${t}" aria-pressed="${t === START_TIME}">${clock(t)}</button>`).join("")}</div>`;
root.appendChild(bar);
bar.addEventListener("click", (e) => {
  const b = (e.target as HTMLElement).closest("button");
  if (!b) return;
  if (b.dataset.view) setView(b.dataset.view as View);
  if (b.dataset.minute) {
    setMinute(Number(b.dataset.minute));
    bar.querySelectorAll("[data-minute]").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
    if (portrait) aimPortrait();
    else if (followResident) setView(currentView, true);
  }
  if (b.hasAttribute("data-picked")) {
    state.picked = !state.picked;
    b.textContent = state.picked ? "Fruit picked" : "Fruit stocked";
    b.classList.toggle("on", state.picked);
  }
  if (b.hasAttribute("data-lens")) {
    state.lens = !state.lens;
    b.classList.toggle("on", state.lens);
  }
  if (b.dataset.mood !== undefined) {
    state.mood = (b.dataset.mood || null) as Mood | null;
    bar.querySelectorAll("[data-mood]").forEach((x) => x.classList.toggle("on", x === b));
  }
  applyState();
});

let drag: { x: number; y: number } | null = null;
canvas.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener("pointermove", (e) => {
  if (!drag) return;
  followResident = false;
  rig.pan(e.clientX - drag.x, e.clientY - drag.y);
  drag = { x: e.clientX, y: e.clientY };
});
canvas.addEventListener("pointerup", () => { drag = null; });
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  followResident = false;
  const r = canvas.getBoundingClientRect();
  rig.zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
}, { passive: false });

function resize(): void {
  const w = root.clientWidth, h = root.clientHeight;
  renderer.setSize(w, h, false);
  const pixels = renderer.getDrawingBufferSize(new THREE.Vector2());
  target.setSize(pixels.x, pixels.y);
  lens.uniforms.pixel.value.set(1 / pixels.x, 1 / pixels.y);
  rig.setSize(w, h);
  portraitCam.aspect = w / h;
  portraitCam.updateProjectionMatrix();
}
window.addEventListener("resize", resize);

const head = new THREE.Vector3();
let previous = performance.now();
const stats = {calls: 0, triangles: 0};
Object.assign(window, {__clayStats: stats});
let usingMapMeshes = false;
function frame(): void {
  const now = performance.now();
  const dt = (now - previous) / 1000;
  previous = now;
  rig.step(dt);
  water.tick(now / 1000);
  const lvl = rig.height;
  const mapDistance = !portrait && rig.level() === "full";
  if (usingMapMeshes !== mapDistance) {
    for (const {mesh, detail, map} of scatterLods) mesh.geometry = mapDistance ? map : detail;
    usingMapMeshes = mapDistance;
    renderer.shadowMap.needsUpdate = true;
  }
  // Lens strength follows distance: subtle for the whole island, stronger up close.
  const px = renderer.getPixelRatio();
  lens.uniforms.band.value = lvl > 30 ? 0.32 : 0.36;
  lens.uniforms.radius.value = state.lens && !portrait ? (lvl > 30 ? 1.5 : lvl > 10 ? 2.5 : 2) * px : 0;
  renderer.info.reset();
  renderer.setRenderTarget(target);
  renderer.render(scene, portrait ? portraitCam : rig.camera);
  renderer.setRenderTarget(null);
  output.render(renderer);
  stats.calls = renderer.info.render.calls;
  stats.triangles = renderer.info.render.triangles;
  for (const r of residents.values()) {
    head.copy(r.obj.position).add(new THREE.Vector3(0, 1.12, 0));
    const p = rig.project(head);
    r.tag.style.transform = `translate(${p.x}px, ${p.y}px) translate(-50%, -100%)`;
    r.tag.style.display = p.inside && !portrait ? "" : "none";
  }
  requestAnimationFrame(frame);
}

new GLTFLoader().load(glbUrl, (gltf) => {
  for (const child of [...gltf.scene.children]) {
    prepare(child);
    lib.set(child.name, child);
  }
  resize();
  const pts: THREE.Vector3[] = [];
  for (let ty = 0; ty < MAP_H; ty++) for (let tx = 0; tx < MAP_W; tx++) {
    if (terrainAt(tx, ty) !== "sea") pts.push(new THREE.Vector3(tx + 0.5, 0, ty + 0.5));
  }
  rig.frame(pts, 1.12);
  placeWorld();
  const v = (location.hash.slice(1) || "mid") as View;
  setView(v, true);
  (window as unknown as { __ready: boolean }).__ready = true;
  frame();
});
