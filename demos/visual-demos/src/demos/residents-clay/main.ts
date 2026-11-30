import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { LEVEL_HEIGHT, OrthoRig, YAW } from "../../shared/engine/camera";
import assetUrl from "../../../residents-clay/assets/residents-clay.glb?url";
import { clayMaterial } from "./clay";
import "./study.css";

const names = ["Ella", "Mia", "Ryan"] as const;
const pigments = ["#a4543b", "#316464", "#687d8f"];
const moods = ["Calm", "Happy", "Hungry", "Tired", "Worried"];
const levels = ["mid", "close"] as const;
const views = ["turntable", "expressions", "scale"] as const;
type Study = typeof views[number];
const section = (id: string) => document.getElementById(id)!;
const lineup = document.querySelector<HTMLElement>(".lineup")!;
const sheet = section("expressions");
const mapPair = document.querySelector<HTMLElement>(".map-pair")!;
const legend = document.querySelector<HTMLElement>(".legend")!;
const slider = document.querySelector<HTMLInputElement>("#angle")!;
const spin = document.querySelector<HTMLButtonElement>("#spin")!;
const degrees = document.querySelector<HTMLOutputElement>("output")!;
const swatch = (i: number) => `<i class="swatch" style="--pigment:${pigments[i]}" aria-hidden="true"></i>`;

for (const [i, name] of names.entries()) {
  lineup.insertAdjacentHTML("beforeend", `<figure><canvas aria-label="${name} turntable"></canvas>
    <figcaption><span class="resident">${name}</span>${swatch(i)}</figcaption></figure>`);
  legend.insertAdjacentHTML("beforeend", `<span>${swatch(i)}${name}</span>`);
}
sheet.innerHTML = '<span class="blank"></span>' + moods.map(m => `<span class="column-name">${m}</span>`).join("");
for (const [i, name] of names.entries()) {
  sheet.insertAdjacentHTML("beforeend", `<div class="row-name">${swatch(i)}<span class="resident">${name}</span></div>` +
    moods.map(m => `<canvas aria-label="${name}, ${m.toLowerCase()}"></canvas>`).join(""));
}
for (const level of levels) {
  mapPair.insertAdjacentHTML("beforeend", `<figure><figcaption><h2>${level === "mid" ? "Mid" : "Close"}</h2>
    <span class="distance">${LEVEL_HEIGHT[level]} tiles high</span></figcaption><canvas aria-label="${level} map distance"></canvas></figure>`);
}

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.03;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene();
const studio = new THREE.Color("#ede6da");
scene.background = studio;
const clay = clayMaterial();
scene.add(new THREE.HemisphereLight("#fff6e9", "#d6c3b5", 1.55));
const key = new THREE.DirectionalLight("#fff2dd", 2.65);
key.position.set(-2.6, 4.6, 3.2);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);
Object.assign(key.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: .2, far: 12 });
key.shadow.bias = -.0003;
key.shadow.normalBias = .0015;
key.shadow.intensity = .52;
key.shadow.radius = 2.5;
scene.add(key);
const fill = new THREE.DirectionalLight("#d8e3ee", .72);
fill.position.set(2, 1.2, 1.8);
scene.add(fill);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(180, 180),
  new THREE.MeshStandardMaterial({ roughness: .98, color: "#d4c5ab" }));
ground.rotation.x = -Math.PI / 2;
ground.position.y = -.002;
ground.receiveShadow = true;
scene.add(ground);

// Soft contact directly under the soles complements the longer cast shadow.
const contactStamp = document.createElement("canvas");
contactStamp.width = contactStamp.height = 64;
const ink = contactStamp.getContext("2d")!;
const gradient = ink.createRadialGradient(32, 32, 0, 32, 32, 32);
gradient.addColorStop(0, "rgba(64,46,36,.44)");
gradient.addColorStop(.48, "rgba(64,46,36,.25)");
gradient.addColorStop(1, "rgba(64,46,36,0)");
ink.fillStyle = gradient;
ink.fillRect(0, 0, 64, 64);
const contactMaterial = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(contactStamp),
  transparent: true, depthWrite: false, toneMapped: false });

const rig = new OrthoRig();
const portrait = new THREE.PerspectiveCamera(16, 1, .01, 20);
const turntable = new THREE.OrthographicCamera(-1, 1, 1, -1, .01, 20);
const target = new THREE.Vector3();
const residents: { root: THREE.Object3D; paint: THREE.Texture }[] = [];
const canvases = (node: HTMLElement) => Array.from(node.querySelectorAll("canvas"));
const tables = canvases(lineup), panels = canvases(sheet), maps = canvases(mapPair);
let active: Study = "turntable";
let rotation = 0;
let spinning = false;
let pending = 0;
let previousTime = 0;

function draw(canvas: HTMLCanvasElement, camera: THREE.Camera) {
  const ratio = Math.min(2, Math.max(1.5, window.devicePixelRatio));
  const width = Math.max(1, Math.round(canvas.clientWidth * ratio));
  const height = Math.max(1, Math.round(canvas.clientHeight * ratio));
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }
  renderer.setSize(width, height, false);
  renderer.render(scene, camera);
  canvas.getContext("2d")!.drawImage(renderer.domElement, 0, 0);
}

function solo(index: number) {
  residents.forEach(({ root, paint }, i) => {
    root.visible = i === index;
    root.position.set(0, 0, 0);
    root.rotation.y = 0;
    paint.offset.x = 0;
  });
}

function drawTables() {
  ground.visible = true;
  ground.material.color.set("#d4c5ab");
  for (const [i, canvas] of tables.entries()) {
    solo(i);
    residents[i].root.rotation.y = THREE.MathUtils.degToRad(rotation);
    const aspect = canvas.clientWidth / canvas.clientHeight;
    const height = Math.max(1.24, .62 / aspect);
    turntable.top = height / 2;
    turntable.bottom = -height / 2;
    turntable.right = height * aspect / 2;
    turntable.left = -turntable.right;
    turntable.position.set(0, .91, 4);
    turntable.lookAt(0, .52, 0);
    turntable.updateProjectionMatrix();
    draw(canvas, turntable);
  }
}

function drawExpressions() {
  ground.visible = false;
  for (const [i, person] of residents.entries()) {
    solo(i);
    // A long lens and low three-quarter angle, cropped to head and shoulders.
    target.set(0, [.828, .831, .854][i], 0);
    portrait.position.copy(target).add(new THREE.Vector3(.19, .19, 1.60));
    portrait.lookAt(target);
    for (const [j, canvas] of panels.slice(i * 5, i * 5 + 5).entries()) {
      portrait.aspect = canvas.clientWidth / canvas.clientHeight;
      portrait.updateProjectionMatrix();
      person.paint.offset.x = j / 5;
      draw(canvas, portrait);
    }
  }
}

function drawMaps() {
  ground.visible = true;
  ground.material.color.set("#b7baa0");
  // A staggered line across the camera's ground-plane right vector keeps
  // positions constant between distances and preserves the real pixel scale.
  const right = new THREE.Vector3(Math.cos(YAW), 0, -Math.sin(YAW));
  const forward = new THREE.Vector3(Math.sin(YAW), 0, Math.cos(YAW));
  residents.forEach(({ root, paint }, i) => {
    root.visible = true;
    root.position.copy(right).multiplyScalar((i - 1) * 1.39).addScaledVector(forward, [0, -.35, .14][i]);
    root.rotation.y = YAW + [-.18, .19, -.30][i];
    paint.offset.x = 0;
  });
  for (const [i, canvas] of maps.entries()) {
    rig.setSize(canvas.clientWidth, canvas.clientHeight);
    rig.goTo(target.set(0, .43, 0), LEVEL_HEIGHT[levels[i]], true);
    draw(canvas, rig.camera);
  }
}

function drawFrame(time: number) {
  pending = 0;
  if (residents.length !== 3) return;
  if (active === "turntable") {
    if (spinning && previousTime) setAngle(rotation + Math.min(time - previousTime, 100) * .027);
    previousTime = time;
    drawTables();
  } else if (active === "expressions") {
    drawExpressions();
  } else {
    drawMaps();
  }
  section(active).dataset.rendered = "true";
  if (spinning) schedule();
}
function schedule() {
  if (!pending) pending = requestAnimationFrame(drawFrame);
}
function setAngle(value: number) {
  rotation = ((value + 540) % 360) - 180;
  slider.value = String(Math.round(rotation));
  degrees.value = `${slider.value}°`;
}
function setSpin(on: boolean) {
  spinning = on;
  previousTime = 0;
  spin.setAttribute("aria-pressed", String(on));
  spin.textContent = on ? "Pause" : "Rotate";
}
spin.addEventListener("click", () => { setSpin(!spinning); schedule(); });
slider.addEventListener("input", () => {
  setSpin(false);
  setAngle(Number(slider.value));
  schedule();
});
for (const canvas of tables) {
  let lastX = 0;
  canvas.addEventListener("pointerdown", event => {
    setSpin(false);
    lastX = event.clientX;
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", event => {
    if (!canvas.hasPointerCapture(event.pointerId)) return;
    setAngle(rotation + (event.clientX - lastX) * .75);
    lastX = event.clientX;
    schedule();
  });
}
function navigate() {
  active = views.find(v => location.hash === "#" + v) ?? "turntable";
  setSpin(false);
  for (const view of views) {
    section(view).hidden = view !== active;
    delete section(view).dataset.rendered;
    const link = document.querySelector(`a[href="#${view}"]`)!;
    if (view === active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  schedule();
}
window.addEventListener("hashchange", navigate);
window.addEventListener("resize", schedule);
navigate();

async function load() {
  const { scene: library } = await new GLTFLoader().loadAsync(assetUrl);
  for (const name of names) {
    const id = name.toLowerCase();
    const root = library.getObjectByName(id)!;
    const face = root.getObjectByName(id + "-face") as THREE.Mesh<THREE.BufferGeometry, THREE.MeshStandardMaterial>;
    root.traverse(part => {
      if (!(part instanceof THREE.Mesh) || part === face) return;
      part.material = clay;
      part.castShadow = true;
      part.receiveShadow = true;
    });
    face.material.depthWrite = false;
    face.material.polygonOffset = true;
    face.material.polygonOffsetFactor = -1;
    face.material.polygonOffsetUnits = -1;
    face.renderOrder = 1;
    residents.push({ root, paint: face.material.map! });
    const contact = new THREE.Mesh(new THREE.PlaneGeometry(.58, .35), contactMaterial);
    contact.rotation.x = -Math.PI / 2;
    contact.position.y = -.001;
    root.add(contact);
    scene.add(root);
  }
  section("status").hidden = true;
  schedule();
}
load().catch(error => {
  section("status").textContent = "The resident models could not be loaded.";
  console.error(error);
});
