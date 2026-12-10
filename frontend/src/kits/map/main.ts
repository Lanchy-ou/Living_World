// The generated map page: a development page, served by `vite` and not linked from the app.
// The production build has one entry, index.html, and never includes it; the kits' files it
// reads sit outside public/, so the build does not copy them either. maps.html names those
// files (`data-files`, `data-land`, `data-town`): no module here names them.
// Nothing here is a world rule, the game's map generator or a Watch scene (MAP-01).
import type { KitRow } from "../town/sets.ts";
import { SPOTS, generateMap, groundPieces, hardBoard, hardClass, type Catalogue } from "./layout.ts";
import { STOPS, openMapStage, type MapScene, type Stop } from "./stage.ts";

const query = new URLSearchParams(location.search);
const { files, land, town } = document.body.dataset as { files: string; land: string; town: string };
const fetchJson = async (path: string) => (await fetch(import.meta.env.BASE_URL + path)).json();
const [kit, rows] = await Promise.all([fetchJson(files + land + ".catalogue.json") as Promise<Catalogue>,
  fetchJson(files + town + ".catalogue.json") as Promise<KitRow[]>]);

const seed = Math.max(0, Math.floor(Number(query.get("seed") ?? 1))) || 0;
// `view=hard`: the board of hard cases (open question 3) in place of a map.
const hardView = query.get("view") === "hard";
const stop: Stop = STOPS.find(name => name === query.get("stop")) ?? (hardView ? "Mid" : "Field");
const hour = Number(query.get("hour") ?? 14);
const spot = SPOTS.find(name => name === query.get("spot")) ?? "town";
document.body.dataset.bare = query.get("bare") ?? "0";

const map = generateMap(seed, kit, rows);
const board = hardView ? boardOf() : undefined;
const at = query.get("at")?.split(",").map(Number);
const focus = at && at.length === 2 && at.every(Number.isFinite) ? { x: at[0], z: at[1] }
  : board ? { x: board.width / 2, z: board.depth / 2 } : map.spots[spot];

/**
 * The hard-case board: every pair of covers the kit has no edge for, and every three or four
 * covers at a corner that the maps of seeds 1 to 6 hold.
 */
function boardOf() {
  const names = kit.covers.map(clay => clay.cover);
  const pairs = names.flatMap((a, k) => names.slice(k + 1).map(b => hardClass([a, b, b, b])))
    .filter((name): name is string => name !== undefined).sort();
  const corners = new Set<string>();
  for (let other = 1; other <= 6; other++) {
    for (const name of (other === seed ? map : generateMap(other, kit, rows)).hard.keys()) if (!name.startsWith("pair")) corners.add(name);
  }
  return hardBoard([...pairs, ...[...corners].sort()]);
}

const go = (change: Record<string, string>) => {
  for (const [key, value] of Object.entries(change)) query.set(key, value);
  if (!("at" in change) && "spot" in change) { query.delete("at"); query.delete("view"); }
  if ("view" in change) query.delete("at");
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
buttons("#spots", [["Town", "town"], ["River mouth", "mouth"], ["Snow line", "snowline"], ["Town edge", "edge"]],
  query.has("at") || hardView ? "" : spot, "spot");
buttons("#views", [["Map", "map"], ["Hard cases", "hard"]], hardView ? "hard" : "map", "view");
buttons("#hours", [["Day", "14"], ["Night", "23"]], String(hour), "hour");

const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const scene: MapScene = board
  ? { width: board.width, depth: board.depth, ...(({ pieces, joints }) => ({ ground: pieces, joints }))(groundPieces(board.covers, seed, kit)),
    scatter: [], town: [] }
  : { width: map.size, depth: map.size, ground: map.ground, joints: map.joints, scatter: map.scatter, town: map.town,
    field: { seed, covers: map.covers, wooded: map.land.wooded } };
const stage = await openMapStage(canvas, { files, town, clays: kit.covers, stop, hour, focus, scene });
// A resident for scale, on open ground near the spot (the board has none: it would hide a case).
if (!board) {
  const stand = standing(focus);
  await stage.resident("ella", stand.x, stand.z);
}
/** Moves the camera to look at a point, at the present stop. */
const look = (x: number, z: number) => { stage.rig.target.set(x, 0, z); stage.rig.pan(0, 0); };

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
const about = board ? `Hard cases: ${board.cases.length} patches, each a pair of covers the kit has no edge for or three `
  + `or four covers at a corner (from the maps of seeds 1 to 6); grass between them. ${scene.joints.length.toLocaleString("en")} `
  + `joiners, ${scene.ground.length.toLocaleString("en")} kit ground pieces.` : `Seed ${seed} (${map.hash}): ${map.size} x ${map.size} tiles generated in ${map.ms.toFixed(0)} ms. `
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
  hard: Object.fromEntries(map.hard) }, board: board?.cases, focus, stop, measure, look, project: stage.project } });
