// The village kit page: a development page, served by `vite` and not linked from the app. The
// production build has one entry, index.html, and never includes it. The page names the
// folder and the names of the kits' files (`data-*` on its body): no module under src/ does.
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { Distance } from "../../render3d/description.ts";
import type { Kits, LandCatalogue, TownRow, VillageRow } from "./rows.ts";
import { sceneSet } from "./layout.ts";
import { openVillage } from "./scene.ts";
import { kitSets } from "./sets.ts";

const query = new URLSearchParams(location.search);
const { files, village, town, land } = document.body.dataset as Record<string, string>;
const base = import.meta.env.BASE_URL + files;
const json = async <T>(name: string) => await (await fetch(`${base}${name}.catalogue.json`)).json() as T;
const load = async (path: string) => (await new GLTFLoader().loadAsync(path)).scene;
const [villageRows, townRows, landCatalogue] = await Promise.all([json<VillageRow[]>(village), json<TownRow[]>(town),
  json<LandCatalogue>(land)]);
const kits: Kits = { village: villageRows, town: townRows, land: landCatalogue };
/** The seed the village scene is laid out by. */
const seed = Number(query.get("seed") ?? 9);
const sets = [sceneSet(kits, seed), ...kitSets(kits)];
const set = sets.find(candidate => candidate.id === query.get("set")) ?? sets[0];
// The far stop is the stage's `Island` stop; a large map calls it Map.
const levels: [string, Distance][] = [["Map", "Island"], ["Mid", "Mid"], ["Close", "Close"]];
const level = levels.find(([, name]) => name === query.get("level"))?.[1] ?? "Close";
const hour = Number(query.get("hour") ?? 14);
const height = query.has("height") ? Number(query.get("height")) : undefined;
const piece = query.has("piece") ? Number(query.get("piece")) : undefined;
const at = query.get("at")?.split(",").map(Number) as [number, number] | undefined;
document.body.dataset.bare = query.get("bare") ?? "0";

const go = (change: Record<string, string>) => {
  for (const [key, value] of Object.entries(change)) query.set(key, value);
  location.search = query.toString();
};
const picker = document.querySelector<HTMLSelectElement>("#set")!;
for (const { id, title } of sets) picker.add(new Option(`${id}: ${title}`, id, false, id === set.id));
picker.addEventListener("change", () => go({ set: picker.value }));
function buttons(host: string, choices: [string, string][], current: string, key: string) {
  for (const [label, value] of choices) {
    const button = document.createElement("button");
    button.textContent = label;
    button.setAttribute("aria-pressed", String(value === current));
    button.addEventListener("click", () => go({ [key]: value }));
    document.querySelector(host)!.append(button);
  }
}
buttons("#levels", levels, level, "level");
buttons("#hours", [["Day", "14"], ["Night", "23"]], String(hour), "hour");
document.querySelector("#note")!.textContent = set.pieces.map(piece => piece.label).join("  |  ");

const [villageScene, townScene, landScene, residents] = await Promise.all([
  load(`${base}${village}.glb`), load(`${base}${town}.glb`), load(`${base}${land}.glb`),
  load(import.meta.env.BASE_URL + "clay/residents.glb")]);
const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const kit = await openVillage(canvas, document.querySelector<HTMLElement>("#overlay")!, set, { level, hour, height, piece, at },
  { village: villageScene, town: townScene, land: landScene, residents }, landCatalogue);
let frames = 0;
kit.stage.onFrame(() => { if (++frames === 8) document.body.dataset.ready = "1"; });
Object.assign(window, { villageKit: { ...kit, set, sets } });
