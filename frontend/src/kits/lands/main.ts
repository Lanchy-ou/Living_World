// The desert, wetland, coast and valley kit page: a development page, served by `vite` and not linked from
// the app. The production build has one entry, index.html, and never includes it; the kits'
// files it reads sit outside public/, so the build does not copy them either. kits-lands.html
// names their folder and files (`data-files`, `data-lands`, `data-first`): no module under
// src/ names the dev-only files. The kit is a library, not a scene: nothing here is drawn in Watch.
import { SEEDS, STRESS_SEED, edgePatches, joined, meetSample, pieceSheet, sampleMap, stressField, type Catalogue, type Landform,
  type Placement } from "./layout.ts";
import { coastSample, SHORE_SEED } from "./coast.ts";
import { openLandsStage, type Stop } from "./stage.ts";

const query = new URLSearchParams(location.search);
const { files, lands: landsName, first: firstName } = document.body.dataset as Record<string, string>;
const read = async (name: string) => await (await fetch(import.meta.env.BASE_URL + files + name + ".catalogue.json")).json() as Catalogue;
const [lands, first] = await Promise.all([read(landsName), read(firstName)]);
/** Both kits: a link edge or a temperate sample draws the first kit's swatches and scatter. */
const both = joined(lands, first);
const selected = query.get("landform");
const landform: Landform | "coast" | "valley" = selected === "wetland" || selected === "coast" || selected === "valley" ? selected : "desert";
const views = landform === "valley" ? [["scatter", "Fern Falls, each alone"]] as const : landform === "coast" ? [
  ["map", "Tideline, 16 x 16"], ["repeat", "Dense repeat, 16 x 16"],
  ["cover", "Thumbprint pool"], ["scatter", "Coastal scatter, each alone"],
] as const : [["map", "Sample map, 16 x 16"], ["meet", "Meeting temperate land, 16 x 16"],
  ["cover", "Ground covers, each alone"], ["edge", "Edge pieces, each alone"], ["edges", "Edge cases, assembled"],
  ["scatter", "Scatter, each alone"], ["stress", "Stress field, 256 x 256"]] as const;
type View = typeof views[number][0];
const view: View = views.find(([id]) => id === query.get("view"))?.[0] ?? views[0][0];
// The stress field has a fourth stop, drawn back until all of it is in view.
const stops: Stop[] = view === "stress" ? ["Field", "Map", "Mid", "Close"] : ["Map", "Mid", "Close"];
const stop = stops.find(name => name === query.get("stop")) ?? (landform === "coast" ? "Close" : "Mid");
const hour = Number(query.get("hour") ?? 14);
/** Seeds of the sample maps; `?seed=` shows another. */
const defaultSeed = landform === "valley" || landform === "coast" ? SHORE_SEED : view === "stress" ? STRESS_SEED
  : view === "meet" ? SEEDS.meet[landform] : SEEDS.map[landform];
const seed = Number(query.get("seed") ?? defaultSeed);
document.body.dataset.landform = landform;
document.body.dataset.bare = query.get("bare") ?? "0";

const go = (change: Record<string, string>) => {
  for (const [key, value] of Object.entries(change)) query.set(key, value);
  location.search = query.toString();
};
const picker = document.querySelector<HTMLSelectElement>("#view")!;
for (const [id, title] of views) picker.add(new Option(title, id, false, id === view));
picker.addEventListener("change", () => go({ view: picker.value }));
function buttons(host: string, choices: [string, string][], current: string, key: string) {
  for (const [label, value] of choices) {
    const button = document.createElement("button");
    button.textContent = label;
    button.setAttribute("aria-pressed", String(value === current));
    button.addEventListener("click", () => go({ [key]: value }));
    document.querySelector(host)!.append(button);
  }
}
buttons("#landforms", [["Desert", "desert"], ["Wetland", "wetland"], ["Coast", "coast"], ["Valley", "valley"]], landform, "landform");
buttons("#stops", stops.map(name => [name, name]), stop, "stop");
buttons("#hours", [["Day", "14"], ["Night", "23"]], String(hour), "hour");

// What the view shows: ground pieces, pieces that cast shadows, labels and the ground's extent.
let ground: Placement[] = [], standing: Placement[] = [], width = 16, depth = 16, note: string;
let labels: { text: string; x: number; z: number }[] = [];
let stand: { x: number; z: number } | undefined;
/** The stress field's size and densities, for the capture script's report. */
let field: { tiles: number; ground: number; scatter: number; perTile: { trees: number; scatter: number } } | undefined;
const sheetGroup = view === "cover" || view === "edge" || view === "scatter" ? view : undefined;
if (landform === "valley" || sheetGroup) {
  const group = sheetGroup ?? "scatter";
  const sheet = pieceSheet(lands, group, landform);
  ({ width, depth } = sheet);
  if (group === "scatter") standing = sheet.pieces; else ground = sheet.pieces;
  labels = sheet.pieces.map(piece => ({ text: piece.label, x: piece.x, z: piece.z + 0.6 }));
  note = `${sheet.pieces.length} pieces at the ${stop} stop`;
} else if (landform === "coast") {
  const shore = coastSample(view === "repeat", seed, both);
  ({ ground, scatter: standing, size: width } = shore);
  depth = width;
  note = "Tideline · Decorative kit only · Seed " + seed + " · " + standing.length + " scatter";
} else if (view === "map" || view === "meet") {
  const map = view === "map" ? sampleMap(landform, 16, seed, both) : meetSample(landform, 16, seed, both);
  ({ ground, scatter: standing, stand } = map);
  note = `${landform} ${view === "map" ? "sample" : "meeting temperate land"}, seed ${seed}: ${ground.length} ground pieces, `
    + `${standing.length} scatter` + (map.undrawn ? `, ${map.undrawn} corners without a piece` : "");
} else if (view === "stress") {
  const filled = stressField(landform, seed, both);
  ({ ground, scatter: standing } = filled);
  width = depth = filled.size;
  field = { tiles: filled.size * filled.size, ground: ground.length, scatter: standing.length, perTile: filled.perTile };
  note = `${landform} field, ${filled.size} x ${filled.size} tiles, seed ${seed}: ${ground.length.toLocaleString("en")} ground pieces, `
    + `${standing.length.toLocaleString("en")} scatter (${filled.perTile.trees.toFixed(3)} trees and `
    + `${filled.perTile.scatter.toFixed(3)} scatter per tile)`;
} else {
  const patches = edgePatches(both, landform, seed);
  ({ pieces: ground, width, depth } = patches);
  ({ labels } = patches);
  note = `${patches.pairs.length} pairs, every shape at every turn`;
}
const focus = query.has("at") ? { x: Number(query.get("at")!.split(",")[0]), z: Number(query.get("at")!.split(",")[1]) }
  : stand ?? { x: width / 2, z: depth / 2 };
document.querySelector("#note")!.textContent = note;

const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
const stage = await openLandsStage(canvas, { files, file: landsName + ".glb", width, depth, stop, hour, focus,
  vast: view === "stress" });
const vast = view === "stress";
if (view === "scatter") {
  // Scatter that floats on water (lily pads) lies at the water's level, below the table: it is
  // shown on a swatch of its water, both raised until the water is level with the table.
  const rows = new Map(lands.pieces.map(row => [row.node, row]));
  const water = new Map(lands.covers.filter(cover => cover.level < -0.03).map(cover => [cover.cover, cover.level]));
  const afloat = standing.filter(piece => water.has(rows.get(piece.node)!.stands_on!));
  standing = standing.filter(piece => !afloat.includes(piece));
  for (const [cover, level] of water) {
    const here = afloat.filter(piece => rows.get(piece.node)!.stands_on === cover);
    if (!here.length) continue;
    const swatch = lands.pieces.find(row => row.group === "cover" && row.kind === cover)!.node;
    stage.instances(here.map(piece => ({ ...piece, node: swatch, turn: 0 })), true).position.y = -level + 0.002;
    stage.instances(here, true).position.y = -level + 0.002;
  }
}
// A lone ground piece is a loose sheet and casts its own shadow; assembled ground does not.
stage.instances(ground, view === "cover" || view === "edge", vast);
const scatterLayer = stage.instances(standing, true, vast);
if (landform === "coast" && (view === "map" || view === "repeat")) {
  // Bury the feet just below the first kit's sand, including its small surface dents.
  scatterLayer.position.y = first.covers.find(cover => cover.cover === "sand")!.level - 0.006;
}
// Pieces shown alone lie on a plain table: loose ground sheets a little above it.
if (view === "cover" || view === "edge") stage.table(width, depth, -0.11);
if (view === "scatter") stage.table(width, depth, 0);
if (stand) await stage.resident("ella", stand.x, stand.z);

const host = document.querySelector<HTMLElement>("#labels")!;
const tags = labels.map(label => {
  const tag = document.createElement("span");
  tag.textContent = label.text;
  host.append(tag);
  return { tag, ...label };
});
const median = (values: readonly number[]) => [...values].sort((a, b) => a - b)[Math.floor(values.length / 2)] ?? 0;
/** What the stage drew over its last frames. */
const measure = () => {
  const frame = median(stage.stats.frameMs);
  return { triangles: stage.stats.triangles, calls: stage.stats.calls, frameMs: frame, fps: frame ? 1000 / frame : 0,
    drawMs: median(stage.stats.drawMs), frames: stage.stats.frameMs.length, gpu: stage.gpu };
};
let settled = 0;
stage.onFrame(() => {
  if (view === "stress" && settled % 30 === 0) {
    const now = measure();
    document.querySelector("#note")!.textContent = `${note}\n${now.triangles.toLocaleString("en")} triangles in `
      + `${now.calls.toLocaleString("en")} draw calls at the ${stop} stop; median frame ${now.frameMs.toFixed(1)} ms `
      + `(${now.fps.toFixed(0)} frames per second), ${now.drawMs.toFixed(1)} ms of it issuing the frame\n${now.gpu}`;
  }
  for (const { tag, x, z } of tags) {
    const at = stage.rig.project(x, 0, z);
    tag.style.left = `${at.x}px`;
    tag.style.top = `${at.y}px`;
  }
  // Eight frames after everything is placed: the stop's meshes and the shadow map are drawn.
  if (++settled === 8) document.body.dataset.ready = "1";
});
Object.assign(window, { kit: { stage, catalogue: lands, view, landform, stop, seed, width, depth, measure, field,
  /** The canvas box of the whole ground, with room for what stands on it. */
  box: () => stage.box(0, 0, width, depth, view === "cover" || view === "edge" || view === "edges" ? 0.1 : 1.9) } });
