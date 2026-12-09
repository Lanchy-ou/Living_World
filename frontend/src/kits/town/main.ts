// The town kit page: a development page, served by `vite` and not linked from the app. The
// production build has one entry, index.html, and never includes it. The page names the
// folder of the kit's files (`data-files`): no module under src/ names the dev-only files.
import type { Distance } from "../../render3d/description.ts";
import { openKit } from "./scene.ts";
import { kitSets, type KitRow } from "./sets.ts";

const query = new URLSearchParams(location.search);
const files = document.body.dataset.files!;
const rows = await (await fetch(import.meta.env.BASE_URL + files + "town.catalogue.json")).json() as KitRow[];
const sets = kitSets(rows);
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

const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const kit = await openKit(canvas, document.querySelector<HTMLElement>("#overlay")!, set, { files, level, hour, height, piece, at });
let frames = 0;
kit.stage.onFrame(() => { if (++frames === 8) document.body.dataset.ready = "1"; });
Object.assign(window, { townKit: { ...kit, set, sets } });
