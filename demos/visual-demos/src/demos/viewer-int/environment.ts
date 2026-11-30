// Soft clay diorama on the shared demo island. Model pigments and seam occlusion come from Blender.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import glbUrl from "../../../viewer-int/assets/slice-clay.glb?url";
import { clayMaterial } from "./clay";
import { OrthoRig, YAW } from "../../shared/engine/camera";
import {
  CAVE, FRUIT_TREES, GROUND_APPLES, MAP_H, MAP_W, DAY_MINUTES, RESIDENTS, SPRING, START_TIME,
  COAST_ROCKS, carryAt, daylight, hash2, inBlob, poseAt, terrainAt, treeStock, valueNoise, type ResidentId,
} from "../../shared/scenario";
import peopleUrl from "../../../viewer-int/assets/residents-clay.glb?url";
import { transport } from "./transport";
import { placeCues } from "./placement";
import { buildGround, buildWater, groundHeight } from "./ground";

const canvas = document.querySelector<HTMLCanvasElement>("#island")!;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "low-power" });
renderer.setPixelRatio(Math.min(1.5, window.devicePixelRatio));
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
const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 2 });
const lens = new THREE.ShaderMaterial({
  uniforms: {
    sceneColor: { value: target.texture }, pixel: { value: new THREE.Vector2() },
    radius: { value: 0 }, band: { value: 0.32 }
  },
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

const scatterLods: { mesh: THREE.InstancedMesh; detail: THREE.BufferGeometry; map: THREE.BufferGeometry }[] = [];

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
  if (map) scatterLods.push({ mesh: im, detail: src.geometry, map: map.geometry });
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
        out.push({
          name: r(68) < 0.35 ? "coast_wood" : "coast_shell",
          ...at(69, 0.12), rot: r(71) * Math.PI * 2, s: 0.84 + r(72) * 0.2
        });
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

const fruitTrees: { id: string; model: THREE.Object3D; apples: THREE.Object3D[] }[] = [];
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
  sun.position.y = Math.round(2 * (38 - 19 * twilight)) / 2;
  sky.set("#203347").lerp(new THREE.Color("#538A89"), day);
  water.light.value = day;
}

// A low, oval contact shadow anchors each specimen on the flat clay sheet.
// The larger key-light shadow is rendered once and refreshed when visibility changes.
function addContactShadows(items: Inst[]): void {
  const discs = items.filter(it => it.name.startsWith("tree") || it.name.startsWith("rock"))
    .map(it => ({ x: it.x, z: it.z, radius: it.s * (it.name.startsWith("tree") ? .48 : .40) }));
  for (const { model } of fruitTrees) discs.push({ x: model.position.x, z: model.position.z, radius: .69 });
  discs.push({ x: CAVE.x + .5, z: CAVE.y + .5, radius: 1.14 });
  const stamp = document.createElement("canvas");
  stamp.width = stamp.height = 64;
  const ctx = stamp.getContext("2d")!;
  const grad = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  grad.addColorStop(0, "rgba(55,40,39,.45)");
  grad.addColorStop(.45, "rgba(66,52,48,.24)");
  grad.addColorStop(1, "rgba(76,62,50,0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 64, 64);
  const map = new THREE.CanvasTexture(stamp);
  map.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false });
  const geometry = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
  const im = new THREE.InstancedMesh(geometry, material, discs.length);
  discs.forEach(({ x, z, radius }, i) => {
    const matrix = new THREE.Matrix4().makeScale(radius, 1, radius * .85);
    matrix.setPosition(x, groundHeight(x, z) + .005, z);
    im.setMatrixAt(i, matrix);
  });
  scene.add(im);
}

// Keep the authored paths intact. Reserve clearance for the whole figure around
// each tree/rock footprint, including the horizontal extent of a sleeping figure.
interface Obstacle { x: number; z: number; radius: number }
const obstacles: Obstacle[] = [];
const paths = RESIDENTS.flatMap(({ id }) => Array.from({ length: DAY_MINUTES }, (_, t) => poseAt(id, t)));
function scatterClear(it: Inst) {
  if (!/^(tree|rock|pebble)/.test(it.name)) return true;
  const geometry = (lib.get(it.name) as THREE.Mesh).geometry;
  if (!geometry.boundingBox) geometry.computeBoundingBox();
  const box = geometry.boundingBox!;
  const radius = it.s * Math.hypot(Math.max(-box.min.x, box.max.x), Math.max(-box.min.z, box.max.z));
  if (paths.some(p => Math.hypot(p.x - it.x, p.y - it.z) < radius + (p.action === "sleeping" ? .75 : .28))) return false;
  obstacles.push({ x: it.x, z: it.z, radius });
  return true;
}

function placeWorld(): void {
  const items = scatter().filter(scatterClear);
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
    // Centre the orchard models where possible. The morning walk clips the
    // first crown at tile centre. Slide that tree within its own fixture tile.
    const vertices = (tree as THREE.Mesh).geometry.attributes.position;
    let radius = 0;
    for (let i = 0; i < vertices.count; i++) {
      radius = Math.max(radius, tree.scale.x * Math.hypot(vertices.getX(i), vertices.getZ(i)));
    }
    if (t.id === "tree-1") tree.position.set(t.x + .03, 0, t.y + .97);
    obstacles.push({ x: tree.position.x, z: tree.position.z, radius });
    scene.add(tree);
    const apples = tree.children.filter((c) => c.name.startsWith("apple_")).sort((a, b) => a.name.localeCompare(b.name));
    fruitTrees.push({ id: t.id, model: tree, apples });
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
    groundApples.push(a);
    scene.add(a);
  }
  addContactShadows(items);
}

export type Scale = "full" | "mid" | "close";
const groundApples: THREE.Object3D[] = [];
const figures = new Map<ResidentId, {
  root: THREE.Group; body: THREE.Object3D; apples: THREE.Object3D[];
  contact: THREE.Mesh;
}>();

function placeResident(id: ResidentId, library: THREE.Object3D) {
  const body = library.getObjectByName(id)!;
  const face = body.getObjectByName(id + "-face") as THREE.Mesh<THREE.BufferGeometry, THREE.MeshStandardMaterial>;
  body.traverse(part => {
    if (!(part instanceof THREE.Mesh) || part === face) return;
    part.material = clay;
    part.receiveShadow = true;
  });
  // The CH-01 GLB embeds the three five-cell paint strips and their UVs.
  face.material.map!.offset.x = 0;
  face.material.depthWrite = false;
  face.material.polygonOffset = true;
  face.material.polygonOffsetFactor = -1;
  face.renderOrder = 2;
  const root = new THREE.Group();
  root.add(body);
  const apples = [-.19, -.12].map((x, i) => {
    const apple = clone("apple");
    apple.castShadow = false; // The moving figure uses its own contact shadow.
    apple.scale.setScalar(.83);
    apple.position.set(x, .37 + i * .075, .15);
    body.add(apple);
    return apple;
  });
  // Ella's flask and sling are sculpted directly into her CH-01 body.
  const contact = new THREE.Mesh(new THREE.CircleGeometry(1, 20),
    new THREE.MeshBasicMaterial({ color: "#443b36", transparent: true, opacity: .20, depthWrite: false }));
  contact.rotation.x = -Math.PI / 2;
  contact.position.y = .008;
  root.add(contact);
  scene.add(root);
  figures.set(id, { root, body, apples, contact });
}

export const cameraView = { scale: "full" as Scale, follow: true, ready: false };
function aim() {
  const p = figures.get("ella")!.root.position;
  if (cameraView.scale === "full") rig.goTo(rig.fullTarget, rig.fullHeight, true);
  else rig.goTo(new THREE.Vector3(p.x + .45, .25, p.z - .25), cameraView.scale === "mid" ? 15 : 6.5, true);
}
export function setCamera(scale: Scale) {
  cameraView.scale = scale;
  cameraView.follow = true;
  if (cameraView.ready) aim();
}
canvas.addEventListener("pointerdown", e => canvas.setPointerCapture(e.pointerId));
canvas.addEventListener("pointermove", e => {
  if (!canvas.hasPointerCapture(e.pointerId) || !e.buttons) return;
  cameraView.follow = false;
  rig.pan(e.movementX, e.movementY);
});
canvas.addEventListener("wheel", e => {
  e.preventDefault();
  cameraView.follow = false;
  rig.zoomAt(Math.exp(-e.deltaY * .0015), e.clientX, e.clientY);
  cameraView.scale = rig.level();
  window.dispatchEvent(new Event("viewer-zoom"));
}, { passive: false });

const grid = new THREE.GridHelper(MAP_W, MAP_W, 0x614a35, 0x584d38);
grid.material.transparent = true;
grid.material.opacity = .32;
grid.position.set(MAP_W / 2, .013, MAP_H / 2);
scene.add(grid);
const land: THREE.Vector3[] = [];
for (let y = 0; y < MAP_H; y++) for (let x = 0; x < MAP_W; x++) {
  if (terrainAt(x, y) !== "sea") land.push(new THREE.Vector3(x + .5, 0, y + .5));
}
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  renderer.setSize(w, h, false);
  const pixels = renderer.getDrawingBufferSize(new THREE.Vector2());
  target.setSize(pixels.x, pixels.y);
  lens.uniforms.pixel.value.set(1 / pixels.x, 1 / pixels.y);
  rig.setSize(w, h);
  rig.frame(land, 1.30, w * .045);
  if (cameraView.ready && cameraView.follow) aim();
}
window.addEventListener("resize", resize);
const spread = [4, 1, 6, 2, 7, 0, 5, 3];
function updateWorld(t: number) {
  lightAt(t);
  water.tick(t / 5);
  for (const tree of fruitTrees) {
    const stock = treeStock(tree.id, t);
    tree.apples.forEach((a, i) => { a.visible = spread.indexOf(i) < stock; });
  }
  for (const [id, { root, body, apples, contact }] of figures) {
    const p = poseAt(id, t), carry = carryAt(id, t);
    const asleep = p.action === "sleeping";
    root.position.set(p.x, groundHeight(p.x, p.y), p.y);
    const turn = Math.atan2(Math.sin(p.heading - YAW), Math.cos(p.heading - YAW));
    root.rotation.y = ["talking", "listening", "giving"].includes(p.action) ? YAW + .55 * turn : p.heading;
    body.rotation.x = asleep ? -Math.PI / 2 : 0;
    // Centre the horizontal body on the tile, with its back on the clay sheet.
    body.position.set(0, asleep ? .21 : p.moving ? .035 * Math.abs(Math.sin(t * 1.6)) : 0, asleep ? .48 : 0);
    contact.scale.set(.23, asleep ? .50 : .16, 1);
    apples.forEach((a, i) => { a.visible = i < carry.apples; });
  }
}

const head = new THREE.Vector3();
const stats = { frames: 0, calls: 0, triangles: 0, minute: 0 };
let previousShadow = "";
function draw(now: number) {
  const t = transport.advance(now);
  updateWorld(t);
  if (cameraView.follow && cameraView.scale !== "full") aim();
  const map = rig.level() === "full";
  for (const lod of scatterLods) lod.mesh.geometry = map ? lod.map : lod.detail;
  // A resident carries a contact shadow. Only changes to static casters or to
  // the light angle require another island-wide depth pass.
  const shadow = [map, Math.round(sun.position.y * 2), ...fruitTrees.map(tree => treeStock(tree.id, t))].join("/");
  renderer.shadowMap.needsUpdate = shadow !== previousShadow;
  previousShadow = shadow;
  grid.visible = document.querySelector(".table")?.getAttribute("data-debug") === "true";
  lens.uniforms.radius.value = (map ? 1.5 : 2) * renderer.getPixelRatio();
  renderer.info.reset();
  renderer.setRenderTarget(target);
  renderer.render(scene, rig.camera);
  renderer.setRenderTarget(null);
  output.render(renderer);
  stats.frames++;
  stats.calls = renderer.info.render.calls;
  stats.triangles = renderer.info.render.triangles;
  stats.minute = t;
  // Measure the head in screen space after the actual body transform, also in bed.
  const heads = Array.from(figures, ([id, { body }]) => {
    head.set(0, .82, 0);
    body.localToWorld(head);
    return { id, ...rig.project(head), radius: .30 * rig.pxPerUnit };
  });
  placeCues(heads);
  requestAnimationFrame(draw);
}

function inspect() {
  return {
    ...stats, cameraHeight: rig.height, cameraTarget: rig.target.toArray(), level: rig.level(), obstacles, groundApples: groundApples.filter(a => a.visible).length,
    trees: Object.fromEntries(fruitTrees.map(v => [v.id, v.apples.filter(a => a.visible).length])),
    residents: Object.fromEntries(Array.from(figures, ([id, f]) => [id, {
      x: f.root.position.x, y: f.root.position.z,
      apples: f.apples.filter(a => a.visible).length, sleep: f.body.rotation.x !== 0
    }]))
  };
}

async function load() {
  const loader = new GLTFLoader();
  const [island, people] = await Promise.all([loader.loadAsync(glbUrl), loader.loadAsync(peopleUrl)]);
  for (const child of island.scene.children) {
    if (child.name.startsWith("char_")) continue;
    prepare(child);
    lib.set(child.name, child);
  }
  placeWorld();
  RESIDENTS.forEach(({ id }) => placeResident(id, people.scene));
  updateWorld(START_TIME);
  resize();
  cameraView.ready = true;
  aim();
  requestAnimationFrame(draw);
}
// Inspection reads the renderer mounted by this page, including during Vite hot updates.
Object.assign(window, { viewerInspection: { stats, inspect } });
void load();
