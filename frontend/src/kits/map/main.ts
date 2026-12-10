// The generated map page: a development page, served by `vite` and not linked from the app.
// The production build has one entry, index.html, and never includes it; the kits' files it
// reads sit outside public/, so the build does not copy them either. maps.html names those
// files (`data-files`, `data-land`, `data-town`): no module here names them.
// Nothing here is a world rule, the game's map generator or a Watch scene (MAP-01).
import type { KitRow } from "../town/sets.ts";
import { generateMap, type Catalogue } from "./layout.ts";
import { STOPS, openMapStage, type Stop } from "./stage.ts";

const query = new URLSearchParams(location.search);
const { files, land, town } = document.body.dataset as { files: string; land: string; town: string };
const fetchJson = async (path: string) => (await fetch(import.meta.env.BASE_URL + path)).json();
const [kit, rows] = await Promise.all([fetchJson(files + land + ".catalogue.json") as Promise<Catalogue>,
  fetchJson(files + town + ".catalogue.json") as Promise<KitRow[]>]);

const seed = Math.max(0, Math.floor(Number(query.get("seed") ?? 1))) || 0;
const stop: Stop = STOPS.find(name => name === query.get("stop")) ?? "Field";
const hour = Number(query.get("hour") ?? 14);
const spotNames = ["town", "mouth", "snowline"] as const;
type SpotName = typeof spotNames[number];
const spot: SpotName = spotNames.find(name => name === query.get("spot")) ?? "town";
document.body.dataset.bare = query.get("bare") ?? "0";

const map = generateMap(seed, kit, rows);
const at = query.get("at")?.split(",").map(Number);
const focus = at && at.length === 2 && at.every(Number.isFinite) ? { x: at[0], z: at[1] } : map.spots[spot];

const go = (change: Record<string, string>) => {
  for (const [key, value] of Object.entries(change)) query.set(key, value);
  if (!("at" in change) && "spot" in change) query.delete("at");
  location.search = query.toString();
};
const input = document.querySelector<HTMLInputElement>("#seed")!;
input.value = String(seed);
document.querySelector("#go")!.addEventListener("click", () => go({ seed: String(Math.max(0, Math.floor(Number(input.value) || 0))) }));
input.addEventListener("keydown", event => { if (event.key === "Enter") go({ seed: input.value }); });
function buttons(host: string, choices: readonly (readonly [string, string])[], current: string, key: string) {
  for (const [label, value] of choices) {
    const button = document.createElement("button");
    button.textContent = label;
    button.setAttribute("aria-pressed", String(value === current));
    button.addEventListener("click", () => go({ [key]: value }));
    document.querySelector(host)!.append(button);
  }
}
buttons("#stops", STOPS.map(name => [name, name] as const), stop, "stop");
buttons("#spots", [["Town", "town"], ["River mouth", "mouth"], ["Snow line", "snowline"]], query.has("at") ? "" : spot, "spot");
buttons("#hours", [["Day", "14"], ["Night", "23"]], String(hour), "hour");

const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const stage = await openMapStage(canvas, { files, town, clays: kit.covers, stop, hour, focus,
  scene: { width: map.size, depth: map.size, ground: map.ground, joints: map.joints, scatter: map.scatter, town: map.town,
    field: { seed, covers: map.covers, wooded: map.land.wooded } } });
// A resident for scale, on open ground near the spot.
const stand = standing(focus);
await stage.resident("ella", stand.x, stand.z);

/** The open tile nearest a point: not wet, not built on, nothing standing on it. */
function standing(point: { x: number; z: number }) {
  if (!query.has("at") && spot === "town") return point;
  const taken = new Set(map.scatter.map(piece => `${Math.floor(piece.x)},${Math.floor(piece.z)}`));
  for (const piece of map.town) taken.add(`${Math.floor(piece.x)},${Math.floor(piece.z)}`);
  let best = { x: point.x, z: point.z }, distance = Infinity;
  for (let z = Math.max(0, Math.floor(point.z) - 8); z < Math.min(map.size, point.z + 8); z++) {
    for (let x = Math.max(0, Math.floor(point.x) - 8); x < Math.min(map.size, point.x + 8); x++) {
      const cover = map.covers[z][x], far = Math.hypot(x + 0.5 - point.x, z + 0.5 - point.z);
      if (["water", "shallows", "ice", "bank"].includes(cover) || taken.has(`${x},${z}`) || far >= distance) continue;
      best = { x: x + 0.5, z: z + 0.5 }; distance = far;
    }
  }
  return best;
}

const median = (values: readonly number[]) => [...values].sort((a, b) => a - b)[Math.floor(values.length / 2)] ?? 0;
/** What the stage drew over its last frames. */
const measure = () => {
  const frame = median(stage.stats.frameMs);
  return { triangles: stage.stats.triangles, calls: stage.stats.calls, frameMs: frame, fps: frame ? 1000 / frame : 0,
    drawMs: median(stage.stats.drawMs), frames: stage.stats.frameMs.length, gpu: stage.gpu, field: stage.isField(),
    level: stage.rig.level, height: stage.rig.height };
};
const hard = [...map.hard.values()].reduce((sum, { count }) => sum + count, 0);
const about = `Seed ${seed} (${map.hash}): ${map.size} x ${map.size} tiles generated in ${map.ms.toFixed(0)} ms. `
  + `${map.ground.length.toLocaleString("en")} kit ground pieces, ${map.joints.length.toLocaleString("en")} joiners `
  + `(${map.hard.size} kinds of corner the kit has no piece for, ${hard.toLocaleString("en")} corners), `
  + `${map.scatter.length.toLocaleString("en")} scatter (${map.trees.toLocaleString("en")} trees), `
  + `${map.towns.length} towns with ${map.towns.reduce((sum, town) => sum + town.houses.length, 0)} houses.`;
const note = document.querySelector("#note")!;
note.textContent = about;
let frames = 0;
stage.onFrame(() => {
  if (frames % 30 === 0) {
    const now = measure();
    note.textContent = `${about}\n${now.field ? "Field" : stop} stop: ${now.triangles.toLocaleString("en")} triangles in `
      + `${now.calls.toLocaleString("en")} draw calls; median frame ${now.frameMs.toFixed(1)} ms (${now.fps.toFixed(0)} frames `
      + `per second), ${now.drawMs.toFixed(1)} ms of it issuing the frame. ${now.gpu}`;
  }
  // Eight frames after everything is placed: the stop's meshes and the shadow map are drawn.
  if (++frames === 8) document.body.dataset.ready = "1";
});
Object.assign(window, { mapKit: { stage, map: { seed, hash: map.hash, ms: map.ms, size: map.size, spots: map.spots,
  joints: map.joints.length, ground: map.ground.length, scatter: map.scatter.length, trees: map.trees,
  towns: map.towns.length, houses: map.towns.reduce((sum, town) => sum + town.houses.length, 0),
  hard: Object.fromEntries(map.hard) }, focus, stop, measure, project: stage.project } });
