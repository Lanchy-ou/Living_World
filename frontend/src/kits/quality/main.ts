import "./style.css";
import { clayMaterial } from "../../render3d/material.ts";
import { build, models } from "./models.ts";
import { stage, type Settings } from "./stage.ts";
import { resources } from "./resources.ts";
import rig from "./rig.json";

const canvas = document.querySelector("canvas")!;
const bare = new URLSearchParams(location.search).has("bare");
document.body.classList.toggle("bare", bare);
const { scene, frame, paint, renderer } = stage(canvas);
const get = (id: string) => document.getElementById(id)!;
const picker = get("model") as HTMLSelectElement;
const candidate = get("candidate") as HTMLButtonElement;
const gl = renderer.getContext(), debug = gl.getExtension("WEBGL_debug_renderer_info");
const gpu = gl.getParameter(debug ? debug.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
const choices = models.filter(m => m.id !== "baseline");
for (const m of choices) picker.add(new Option(m.title, m.id));
if (!choices.length) {
  picker.add(new Option("Baseline only", "baseline"));
  picker.disabled = candidate.disabled = true;
}
const options = {
  view: ["Camera", ...Object.keys(rig.views)],
  light: ["Light", "day", "dusk", "night"],
  mode: ["Surface", "material", "grey", "wire"],
  lod: ["LOD", "auto", "close", "mid", "map"],
  context: ["Context", "studio", "cove"],
  lens: ["Band lens", "off", "on"],
  dpr: ["DPR", "1", "1.25", "1.5"],
  count: ["Houses", "1", "12", "48"],
};
const controls = new Map<string, HTMLSelectElement>();
for (const [name, [label, ...values]] of Object.entries(options)) {
  const row = document.createElement("label");
  const field = document.createElement("select");
  field.id = name;
  for (const value of values) {
    const title = value === "cove" ? "Copper Cove" : value === "door" ? "Door and step" :
      value[0].toUpperCase() + value.slice(1);
    field.add(new Option(title, value));
  }
  row.append(label, field);
  get("controls").append(row);
  controls.set(name, field);
}
const settings: Settings = { id: "baseline", view: "close", light: "day", context: "studio",
  mode: "material", count: 1, lod: "auto", dpr: rig.dpr, lens: false };
let assets: ReturnType<typeof resources> | undefined;
let data: Awaited<ReturnType<typeof build>>["data"];
let intervals: number[] = [], previous = 0, loading = false;
let timing = false;
const mb = (bytes: number) => (bytes / 1048576).toFixed(2);
const mean = (items: number[]) => items.reduce((a, b) => a + b, 0) / items.length;
function stats() {
  const { triangles, calls } = renderer.info.render;
  return { ...settings, ...data, ...assets!.bytes, triangles, calls, ...renderer.info.memory,
    gpu, width: canvas.width, height: canvas.height, cssWidth: canvas.clientWidth, cssHeight: canvas.clientHeight };
}
function update(now: number) {
  if (!loading && assets && (!bare || timing)) {
    paint();
    if (previous) intervals.push(now - previous);
    previous = now;
    if (intervals.length >= 30) {
      const ms = mean(intervals);
      const s = stats();
      get("stats").textContent = [
        `${s.triangles.toLocaleString("en")} triangles   ${s.calls} calls   ${(1000 / ms).toFixed(1)} fps   ${ms.toFixed(2)} ms`,
        `${s.geometries} geometries ~${mb(s.geometryBytes)} MiB   ${s.textures} textures ~${mb(s.textureBytes)} MiB`,
        `GLB ${s.glbBytes.toLocaleString("en")} B   ${s.loadMs.toFixed(1)} ms   ${s.width} × ${s.height}`,
      ].join("\n");
      intervals = [];
    }
  }
  requestAnimationFrame(update);
}
requestAnimationFrame(update);
const next = () => new Promise<number>(resolve => requestAnimationFrame(resolve));
async function show(change: Partial<Settings>) {
  loading = true;
  document.body.dataset.ready = "0";
  get("message").textContent = "Loading…";
  get("stats").textContent = "";
  Object.assign(settings, change);
  if (settings.context === "cove") settings.count = 1;
  for (const [name, field] of controls) {
    field.value = name === "lens" ? (settings.lens ? "on" : "off") : String(settings[name as keyof Settings]);
    field.disabled = name === "count" && settings.context === "cove";
  }
  const base = settings.id === "baseline";
  if (!base) picker.value = settings.id;
  get("reference").setAttribute("aria-pressed", String(base));
  candidate.setAttribute("aria-pressed", String(!base));
  assets?.dispose();
  const clay = settings.context === "cove" ? clayMaterial() : undefined;
  const result = await build(settings, clay);
  assets = resources(result.root);
  data = result.data;
  scene.add(result.root);
  frame(settings, result.origin, clay?.userData.look);
  const model = models.find(m => m.id === settings.id)!;
  get("caption").textContent = `${model.id}  /  ${data.lod}  ·  ${data.modelTriangles.toLocaleString("en")} tris per house`;
  get("message").textContent = model.approach;
  intervals = [];
  previous = 0;
  loading = false;
  // Prime the shadow pass. A paused capture only paints again on request.
  if (bare) paint();
  await next();
  await next();
  document.body.dataset.ready = "1";
}
// Keep controls and image in sync during slow decodes and quick successive changes.
let pending: Partial<Settings> | undefined;
async function select(change: Partial<Settings>) {
  if (loading) {
    pending = { ...pending, ...change };
    return;
  }
  try {
    await show(change);
  } catch (error) {
    loading = false;
    assets = undefined;
    get("message").textContent = String(error);
    document.body.dataset.ready = "error";
    console.error(error);
  }
  if (pending) {
    const nextChange = pending;
    pending = undefined;
    await select(nextChange);
  }
}
picker.onchange = candidate.onclick = () => select({ id: picker.value });
get("reference").onclick = () => select({ id: "baseline" });
for (const [name, field] of controls) field.onchange = () => {
  const value = name === "dpr" || name === "count" ? Number(field.value) :
    name === "lens" ? field.value === "on" : field.value;
  select({ [name]: value });
};
window.onkeydown = event => {
  if (event.key.toLowerCase() === "h") document.body.classList.toggle("hidden");
  if (event.target instanceof HTMLSelectElement || event.target instanceof HTMLButtonElement) return;
  if (event.key === " ") {
    event.preventDefault();
    select({ id: settings.id === "baseline" ? picker.value : "baseline" });
  }
};
async function measure() {
  timing = true;
  await next();
  const start = await next(), samples = [];
  let last = start;
  while (last - start < 6000) {
    const now = await next();
    samples.push(now - last);
    last = now;
  }
  samples.sort((a, b) => a - b);
  timing = false;
  return { ...stats(), frames: samples.length, elapsedMs: last - start, frameMs: mean(samples),
    p95Ms: samples[Math.floor(samples.length * 0.95)], fps: 1000 / mean(samples) };
}
Object.assign(window, { quality: { show, stats, measure, ids: models.map(m => m.id),
  png() { paint(); return canvas.toDataURL("image/png"); } } });
select({});
