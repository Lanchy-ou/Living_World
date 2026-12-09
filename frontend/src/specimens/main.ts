// The specimen gallery of the asset library: a development page, served by `vite` and not
// linked from the app. The production build has one entry, index.html, and never includes it;
// the library and pose files it reads sit in specimens/clay/, outside public/, so the build
// does not copy them either.
import type { Distance } from "../render3d/description.ts";
import { openGallery } from "./gallery.ts";
import { specimenSets, type CatalogueRow, type PoseRow } from "./sets.ts";

const query = new URLSearchParams(location.search);
const base = import.meta.env.BASE_URL;
const json = async (path: string) => (await fetch(base + path)).json();
// The island of the present scene gives the gallery its Island stop and its coast.
const [[record], [posed], fixture] = await Promise.all([
  json("specimens/clay/library.record.json") as Promise<[{ specimens: CatalogueRow[] }]>,
  json("specimens/clay/poses.record.json") as Promise<[{ figures: PoseRow[] }]>,
  json("tests/fixtures/display-v2/dialogue.json") as Promise<{ map: { rows: string[] } }>]);
const sets = specimenSets(record.specimens, posed.figures);
const set = sets.find(candidate => candidate.id === query.get("set")) ?? sets[0];
const levels: (Distance | "Detail")[] = ["Island", "Mid", "Close", "Detail"];
const level = levels.find(name => name === query.get("level")) ?? "Close";
const piece = query.has("piece") ? Number(query.get("piece")) : undefined;
const hour = Number(query.get("hour") ?? 14);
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
buttons("#levels", levels.map(name => [name, name]), level, "level");
buttons("#hours", [["Day", "14"], ["Night", "23"]], String(hour), "hour");
document.querySelector("#note")!.textContent = set.pieces.map(piece => piece.label).join("  |  ");

const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const gallery = await openGallery(canvas, document.querySelector<HTMLElement>("#overlay")!, set, fixture.map.rows,
  { level, hour, piece });
let frames = 0;
gallery.stage.onFrame(() => { if (++frames === 8) document.body.dataset.ready = "1"; });
Object.assign(window, { specimens: { ...gallery, set, sets } });
