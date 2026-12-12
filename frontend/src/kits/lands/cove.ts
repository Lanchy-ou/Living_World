import { PointLight } from "three";
import "./cove.css";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { CAMERAS, coveLayout, MARGIN, SEED, SIZE } from "./coveLayout.ts";
import { inlay } from "./coveSurface.ts";
import { type Catalogue, joined } from "./layout.ts";
import { openLandsStage, type Stop } from "./stage.ts";

const params = new URLSearchParams(location.search);
const { files, first, lands, harbour } = document.body.dataset as Record<string, string>;
const folder = import.meta.env.BASE_URL + files;
const read = async (name: string) => await (await fetch(folder + name + ".catalogue.json")).json() as Catalogue;
const picker = document.querySelector<HTMLSelectElement>("#place")!;
const place = params.get("place");
const key = Object.keys(CAMERAS).find(name => name === place) as keyof typeof CAMERAS | undefined;
picker.value = key ?? "harbour";
const [x, z] = CAMERAS[key ?? "harbour"];
const focus = { x: x + MARGIN, z: z + MARGIN };
const stop = (["Close", "Mid", "Map"] as const).find(level => level === params.get("stop")) ?? "Mid";
const hour = params.get("hour") === "23" ? 23 : 14;
const seed = Number(params.get("seed") ?? SEED);
const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
document.body.dataset.bare = params.get("bare") ?? "0";
const [terrain, firstKit, port, stage] = await Promise.all([
  read(lands), read(first), new GLTFLoader().loadAsync(folder + harbour + ".glb"),
  openLandsStage(canvas, { files, file: lands + ".glb", width: SIZE, depth: SIZE, stop, hour, focus, vast: true }),
]);
stage.kit.add(...port.scene.children);
const board = coveLayout(joined(terrain, firstKit), seed);
const level = (name: string) => firstKit.covers.find(row => row.cover === name)!.level;
const detail = document.querySelector<HTMLButtonElement>("#surface")!;
const show = inlay(stage, seed, hour === 23);
if (hour === 23) {
  // Soft light on the model at night, without another shadow pass.
  for (const piece of board.grass) {
    const tower = piece.node === "harbour_beacon";
    if (!tower && piece.node !== "shore_cottage") continue;
    const lamp = new PointLight(0xffb45f, tower ? 3.6 : 2.3, tower ? 4.5 : 3.6);
    const angle = piece.turn * Math.PI / 2;
    const reach = tower ? .86 : 1.53;
    lamp.position.set(piece.x - reach * Math.sin(angle), tower ? 3.34 : 1.02, piece.z + reach * Math.cos(angle));
    stage.scene.add(lamp);
  }
}
stage.instances(board.ground, false, true);
stage.instances(board.grass, true).position.y = level("grass") - 0.004;
stage.instances(board.sand, true).position.y = level("sand") - 0.005;
stage.instances(board.reef, true).position.y = level("shallows") - 0.004;
await stage.resident("hana", MARGIN + 10.59, MARGIN + 10.65);
stage.renderer.shadowMap.needsUpdate = true;

const caption = document.querySelector("#caption")!;
function setDetail(enabled: boolean) {
  show(enabled);
  detail.setAttribute("aria-pressed", String(enabled));
  caption.textContent = enabled ? "Combed grass, damp sand and a pressed stone path" : "Original clay surface";
  params.set("detail", enabled ? "1" : "0");
  history.replaceState(null, "", "?" + params);
}
setDetail(params.get("detail") !== "0");
detail.onclick = () => setDetail(detail.getAttribute("aria-pressed") !== "true");
function change(update: Record<string, string>) {
  for (const [name, value] of Object.entries(update)) params.set(name, value);
  location.search = params.toString();
}
picker.onchange = () => change({ place: picker.value, stop: "Close" });
for (const button of document.querySelectorAll<HTMLButtonElement>("[data-hour]")) {
  button.setAttribute("aria-pressed", String(button.dataset.hour === String(hour)));
  button.onclick = () => change({ hour: button.dataset.hour! });
}
const stops = document.querySelectorAll<HTMLButtonElement>("[data-stop]");
for (const button of stops) button.onclick = () => change({ stop: button.dataset.stop! });
let count = 0, last: Stop | undefined;
stage.onFrame(() => {
  const current = stage.rig.level === "Island" ? "Map" : stage.rig.level;
  if (current !== last) {
    for (const button of stops) button.setAttribute("aria-pressed", String(button.dataset.stop === current));
    last = current;
  }
  if (++count === 8) document.body.dataset.ready = "1";
});
Object.assign(window, { kit: { stage, seed, stop, view: picker.value, landform: "coast", setDetail } });
