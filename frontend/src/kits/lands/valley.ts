import { YAW } from "../../render3d/field.ts";
import * as THREE from "three";
import "./cove.css";
import { joined, type Catalogue } from "./layout.ts";
import { openLandsStage, type Stop } from "./stage.ts";
import { casting, valleyLayout, CAMERAS, MARGIN, SEED, SIZE } from "./valleyLayout.ts";
import { slope, trail, trailLayout } from "./valleyTrail.ts";
import { dress } from "./valleySurface.ts";

const params = new URLSearchParams(location.search);
const { files, first, lands } = document.body.dataset as Record<string, string>;
const folder = import.meta.env.BASE_URL + files;
const read = async (name: string) => await (await fetch(folder + name + ".catalogue.json")).json() as Catalogue;
const picker = document.querySelector<HTMLSelectElement>("#place")!;
const key = (Object.keys(CAMERAS) as (keyof typeof CAMERAS)[]).find(k => k === params.get("place")) ?? "valley";
picker.value = key;
const pass = key === "trail";
const [x, z] = CAMERAS[key];
const stop = (["Wide", "Close", "Mid", "Map"] as const).find(level => level === params.get("stop")) ?? (pass || key === "valley" ? "Wide" : "Close");
const overview = pass && stop === "Wide";
const focus = { x: x + MARGIN - (overview ? 1.65 : 0), z: z + MARGIN - (overview ? 1.12 : 0) };
const hour = params.get("hour") === "23" ? 23 : 14;
const seed = Number(params.get("seed") ?? SEED);
const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
document.body.dataset.bare = params.get("bare") ?? "0";
const [terrain, firstKit, stage] = await Promise.all([
  read(lands), read(first),
  openLandsStage(canvas, { files, file: lands + ".glb", width: SIZE, depth: SIZE, stop: stop === "Wide" ? "Mid" : stop, hour, focus, vast: true }),
]);
const board = (pass ? trailLayout : valleyLayout)(joined(terrain, firstKit), seed);
const detail = document.querySelector<HTMLButtonElement>("#surface")!;
const show = dress(stage, seed, board, pass);
stage.instances(board.ground, false, true, pass ? 4 : 2);
// The large forms cast shadows. Contact shade in the ground impression anchors
// small details, which would otherwise cost a second draw in the shadow pass.
const matrix = new THREE.Matrix4();
const byNode = new Map<string, typeof board.scatter>();
for (const piece of board.scatter) {
  const group = byNode.get(piece.node);
  if (group) group.push(piece); else byNode.set(piece.node, [piece]);
}
for (const [node, pieces] of byNode) {
  // Each group has one mesh. Keep its copies instanced after raising their roots.
  const layer = stage.instances(pieces, casting.has(node));
  const mesh = layer.children[0] as THREE.InstancedMesh;
  pieces.forEach((piece, i) => {
    mesh.getMatrixAt(i, matrix);
    matrix.elements[13] = piece.height;
    mesh.setMatrixAt(i, matrix);
  });
  mesh.computeBoundingSphere();
}
if (pass) {
  // Scrub the recorded sample positions only. No path search or simulation.
  const sample = document.querySelector<HTMLElement>("#sample")!;
  const input = document.querySelector<HTMLInputElement>("#point")!;
  const output = document.querySelector<HTMLOutputElement>("#reading")!;
  document.querySelector("h1")!.textContent = "Mountain trail";
  sample.hidden = false;
  input.max = String(trail.length - 1);
  input.value = params.get("point") ?? "8";
  await stage.resident("hana", 0, 0);
  const model = stage.scene.getObjectByName("hana")!;
  function locate() {
    const i = input.valueAsNumber, p = trail[i], to = trail[i + 1] ?? p;
    const h = slope(p.x, p.z);
    model.position.set(p.x + MARGIN, h, p.z + MARGIN);
    model.rotation.y = Math.atan2(to.x - p.x, to.z - p.z);
    output.value = i + " / " + input.max;
    params.set("point", input.value);
    history.replaceState(null, "", "?" + params);
    if (stage.rig.level === "Close") {
      const front = h + .37;
      stage.rig.followId = "trail";
      stage.rig.follow("trail", { x: model.position.x - front * Math.sin(YAW), z: model.position.z - front * Math.cos(YAW) });
    }
    stage.renderer.shadowMap.needsUpdate = true;
  }
  for (const button of sample.querySelectorAll<HTMLButtonElement>("[data-step]")) {
    button.onclick = () => { input.value = button.dataset.step!; locate(); };
  }
  input.oninput = locate;
  locate();
}
stage.renderer.shadowMap.needsUpdate = true;

const caption = document.querySelector("#caption")!;
function setDetail(enabled: boolean) {
  show(enabled);
  detail.setAttribute("aria-pressed", String(enabled));
  caption.textContent = pass ? "Scale study · 2D route on a sculpted slope" : enabled ? "Fir needles, river gravel and jade shallows" : "Plain clay on the same slopes";
  params.set("detail", enabled ? "1" : "0");
  history.replaceState(null, "", "?" + params);
}
setDetail(params.get("detail") !== "0");
detail.onclick = () => setDetail(detail.getAttribute("aria-pressed") !== "true");
function change(update: Record<string, string>) {
  for (const [name, value] of Object.entries(update)) params.set(name, value);
  location.search = params.toString();
}
picker.onchange = () => change({ place: picker.value, stop: ["valley", "trail"].includes(picker.value) ? "Wide" : "Close" });
for (const button of document.querySelectorAll<HTMLButtonElement>("[data-hour]")) {
  button.setAttribute("aria-pressed", String(button.dataset.hour === String(hour)));
  button.onclick = () => change({ hour: button.dataset.hour! });
}
const stops = document.querySelectorAll<HTMLButtonElement>("[data-stop]");
for (const button of stops) button.onclick = () => change(button.dataset.stop === "Wide" ? { place: pass ? "trail" : "valley", stop: "Wide" } : { stop: button.dataset.stop! });
let wide = 0;
// Frame the whole silhouette including the snow caps. Keep the three standard
// viewing distances intact for measurement and individual piece inspection.
if (stop === "Wide") {
  const fit = () => {
    const rig = stage.rig;
    const clearance = document.querySelector("header")!.getBoundingClientRect().bottom + 12;
    const space = Math.max(.55, 1 - 2 * clearance / canvas.clientHeight);
    rig.zoom(rig.height / Math.max(pass ? 20.35 : 19.35, (pass ? 17.7 : 17) / space, 23 * canvas.clientHeight / canvas.clientWidth));
    wide = rig.height;
  };
  new ResizeObserver(fit).observe(canvas);
  fit();
}
let count = 0, last: Stop | "Wide" | undefined;
stage.onFrame(() => {
  const current = stage.rig.height === wide ? "Wide" : stage.rig.level === "Island" ? "Map" : stage.rig.level;
  if (current !== last) {
    for (const button of stops) button.setAttribute("aria-pressed", String(button.dataset.stop === current));
    last = current;
  }
  if (++count === 8) document.body.dataset.ready = "1";
});
Object.assign(window, { kit: { stage, size: SIZE, seed, stop, view: picker.value, landform: "valley", setDetail } });
