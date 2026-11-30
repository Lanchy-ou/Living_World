// Style slice: "gradient atlas + chiselled low poly". One art direction, tested on the whole
// demo island at three viewing distances. Models come from Blender (style-slice/blender);
// colours come from palette.json at runtime. Demo data only.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import glbUrl from "../../../style-slice/assets/slice.glb?url";
import palette from "../../../style-slice/palette.json";
import { OrthoRig, YAW } from "../../shared/engine/camera";
import { TiltShift } from "../../shared/engine/tiltshift";
import {
  CAVE, FRUIT_TREES, GROUND_APPLES, MAP_H, MAP_W, MOODS, RESIDENTS, SPRING, START_TIME,
  hash2, poseAt, terrainAt, treeStock, valueNoise, type Mood, type ResidentId,
} from "../../shared/scenario";
import { faceTexture } from "./faces";
import { buildGround, buildWater, groundHeight } from "./ground";
import "./slice.css";

// ---------------------------------------------------------------------------------------
// Atlas
// ---------------------------------------------------------------------------------------

function hexToRgb(h: string): [number, number, number] {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

function atlasTexture(): THREE.CanvasTexture {
  const cols = palette.columns;
  const w = cols.length * 8, h = 64;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d") as CanvasRenderingContext2D;
  cols.forEach((col, ci) => {
    const stops = col.stops as [number, string][];
    for (let y = 0; y < h; y++) {
      const t = 1 - y / (h - 1); // canvas top = top of the gradient (glTF v is flipped)
      let k = 0;
      while (k < stops.length - 2 && t > stops[k + 1][0]) k++;
      const [p0, c0] = stops[k], [p1, c1] = stops[k + 1];
      const f = Math.min(1, Math.max(0, (t - p0) / (p1 - p0 || 1)));
      const a = hexToRgb(c0), b = hexToRgb(c1);
      g.fillStyle = `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * f)).join(",")})`;
      g.fillRect(ci * 8, y, 8, 1);
    }
  });
  const tex = new THREE.CanvasTexture(c);
  tex.flipY = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearFilter;
  tex.generateMipmaps = false;
  return tex;
}

// ---------------------------------------------------------------------------------------
// Scene
// ---------------------------------------------------------------------------------------

const root = document.getElementById("app") as HTMLElement;
const canvas = document.createElement("canvas");
root.appendChild(canvas);
const overlay = document.createElement("div");
overlay.className = "overlay";
root.appendChild(overlay);

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.12;

const scene = new THREE.Scene();
scene.background = new THREE.Color("#1f5c7c");
const rig = new OrthoRig();

const hemi = new THREE.HemisphereLight("#e4eeff", "#8a9458", 1.55);
scene.add(hemi);
const sun = new THREE.DirectionalLight("#fff0d6", 2.6);
// From the upper left of the screen, so shadows fall down and to the right.
sun.position.set(32 - 26, 40, 33 - 12);
sun.target.position.set(32, 0, 33);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -44, right: 44, top: 44, bottom: -44, near: 1, far: 120 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.025;
scene.add(sun, sun.target);

scene.add(buildGround());
const water = buildWater();
scene.add(water.mesh);

const composer = new EffectComposer(renderer);
const renderPass = new RenderPass(scene, rig.camera);
composer.addPass(renderPass);
const lens = new TiltShift();
composer.addPass(lens.h);
composer.addPass(lens.v);
composer.addPass(new OutputPass());

// ---------------------------------------------------------------------------------------
// Assets
// ---------------------------------------------------------------------------------------

const atlas = atlasTexture();
const atlasMat = new THREE.MeshLambertMaterial({ map: atlas });
const lib = new Map<string, THREE.Object3D>();

function prepare(obj: THREE.Object3D): void {
  obj.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    if (o.name.startsWith("face_")) return;
    m.material = atlasMat;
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

function firstMesh(name: string): THREE.Mesh {
  const src = lib.get(name) as THREE.Object3D;
  let found: THREE.Mesh | null = null;
  src.traverse((o) => { if (!found && (o as THREE.Mesh).isMesh) found = o as THREE.Mesh; });
  return found as unknown as THREE.Mesh;
}

interface Inst { name: string; x: number; z: number; rot: number; s: number }

function instanced(list: Inst[], name: string, shadow = true): THREE.InstancedMesh | null {
  const items = list.filter((i) => i.name === name);
  if (!items.length) return null;
  const src = firstMesh(name);
  const im = new THREE.InstancedMesh(src.geometry, atlasMat, items.length);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const tint = new THREE.Color();
  items.forEach((it, i) => {
    q.setFromEuler(e.set(0, it.rot, 0));
    m.compose(new THREE.Vector3(it.x, groundHeight(it.x, it.z), it.z), q, new THREE.Vector3(it.s, it.s, it.s));
    im.setMatrixAt(i, m);
    // Small per-instance value and warmth shifts, so repeated models do not read as clones.
    const h = hash2(Math.floor(it.x * 7), Math.floor(it.z * 7), 3);
    tint.setRGB(0.88 + h * 0.2, 0.9 + h * 0.16, 0.86 + (1 - h) * 0.16);
    im.setColorAt(i, tint);
  });
  im.castShadow = shadow;
  im.receiveShadow = true;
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
        if (r(5) < 0.5) out.push({ name: "tuft", ...at(6, 0.4), rot: r(8) * 6.28, s: 0.8 });
      } else if (t === "beach") {
        if (r(1) < 0.05) out.push({ name: "pebble", ...at(2, 0.4), rot: r(4) * 6.28, s: 0.9 + r(5) });
      }
    }
  }
  return out;
}

const fruitTrees: { id: string; apples: THREE.Object3D[] }[] = [];
const residents = new Map<ResidentId, { obj: THREE.Object3D; face: THREE.Mesh; tag: HTMLElement }>();
const state = { mood: null as Mood | null, picked: false, lens: true };

function placeWorld(): void {
  const items = scatter();
  for (const name of ["tree_pine_a", "tree_pine_b", "tree_round_a", "rock_a", "rock_b", "rock_c", "pebble", "moss_clump"]) {
    const im = instanced(items, name);
    if (im) scene.add(im);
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
  cave.scale.setScalar(0.95);
  scene.add(cave);
  const spring = clone("spring");
  spring.position.set(SPRING.x + 0.5, 0, SPRING.y + 0.5);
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
    const p = poseAt(r.id, START_TIME);
    obj.position.set(p.x, 0, p.y);
    const social = p.action === "talking" || p.action === "listening";
    const turn = Math.atan2(Math.sin(p.heading - YAW), Math.cos(p.heading - YAW));
    obj.rotation.y = social ? YAW + turn * 0.55 : p.heading;
    scene.add(obj);
    const tag = document.createElement("div");
    tag.className = `tag tag-${r.control}`;
    tag.textContent = r.letter;
    overlay.appendChild(tag);
    residents.set(r.id, { obj, face, tag });
  }
  applyState();
}

function applyState(): void {
  for (const t of fruitTrees) {
    const stock = state.picked ? 0 : treeStock(t.id, START_TIME);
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
  lens.enabled = state.lens;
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

function aimPortrait(): void {
  const it = residents.get("ella");
  if (!it) return;
  const headPos = it.obj.position.clone().add(new THREE.Vector3(0, 0.78, 0));
  const a = it.obj.rotation.y + THREE.MathUtils.degToRad(28);
  const dir = new THREE.Vector3(Math.sin(a), 0, Math.cos(a));
  portraitCam.position.copy(headPos).addScaledVector(dir, 4.6).add(new THREE.Vector3(0, 0.95, 0));
  portraitCam.lookAt(headPos.clone().add(new THREE.Vector3(0, -0.12, 0)));
}

function setView(v: View, instant = false): void {
  const focus = ella().clone();
  portrait = v === "portrait";
  renderPass.camera = portrait ? portraitCam : rig.camera;
  // The card shows one resident; the others step out of frame instead of blocking it.
  for (const [id, r] of residents) r.obj.visible = !portrait || id === "ella";
  if (portrait) aimPortrait();
  if (v === "full") rig.goTo(rig.fullTarget, rig.fullHeight, instant);
  if (v === "mid") rig.goTo(focus.clone().add(new THREE.Vector3(0.2, 0, -0.6)), 15, instant);
  if (v === "close") rig.goTo(focus.clone().add(new THREE.Vector3(0.4, 0, 0.2)), 6.5, instant);
  document.querySelectorAll<HTMLButtonElement>("[data-view]").forEach((b) => b.classList.toggle("on", b.dataset.view === v));
  location.hash = v;
}

const bar = document.createElement("div");
bar.className = "bar";
bar.innerHTML = `
  <div class="title"><b>Living World</b><span>风格切片 · 渐变图集 + 雕刻低多边形</span></div>
  <div class="group">${(["full", "mid", "close", "portrait"] as View[]).map((v) => `<button data-view="${v}">${{ full: "全岛", mid: "中景", close: "近景", portrait: "角色" }[v]}</button>`).join("")}</div>
  <div class="group"><button data-picked>果树：有果</button><button data-lens class="on">景深</button></div>
  <div class="group moods"><button data-mood="" class="on">设定表情</button>${MOODS.map((m) => `<button data-mood="${m}">${{ calm: "平静", happy: "开心", hungry: "饥饿", tired: "疲惫", worried: "担心" }[m]}</button>`).join("")}</div>
  <div class="note">演示数据 · 第 2 天 14:05</div>`;
root.appendChild(bar);
bar.addEventListener("click", (e) => {
  const b = (e.target as HTMLElement).closest("button");
  if (!b) return;
  if (b.dataset.view) setView(b.dataset.view as View);
  if (b.hasAttribute("data-picked")) {
    state.picked = !state.picked;
    b.textContent = state.picked ? "果树：摘空" : "果树：有果";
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
  rig.pan(e.clientX - drag.x, e.clientY - drag.y);
  drag = { x: e.clientX, y: e.clientY };
});
canvas.addEventListener("pointerup", () => { drag = null; });
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = canvas.getBoundingClientRect();
  rig.zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
}, { passive: false });

function resize(): void {
  const w = root.clientWidth, h = root.clientHeight;
  renderer.setSize(w, h, false);
  composer.setSize(w, h);
  lens.setSize(w * renderer.getPixelRatio(), h * renderer.getPixelRatio());
  rig.setSize(w, h);
  portraitCam.aspect = w / h;
  portraitCam.updateProjectionMatrix();
}
window.addEventListener("resize", resize);

const head = new THREE.Vector3();
const clock = new THREE.Clock();
function frame(): void {
  const dt = clock.getDelta();
  rig.step(dt);
  water.tick(clock.elapsedTime);
  const lvl = rig.height;
  // Lens strength follows distance: subtle for the whole island, stronger up close.
  const px = renderer.getPixelRatio();
  lens.enabled = state.lens && !portrait;
  lens.set(0.5, lvl > 30 ? 0.32 : 0.24, (lvl > 30 ? 1.5 : lvl > 10 ? 3.5 : 4.5) * px);
  composer.render();
  for (const [, r] of residents) {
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
