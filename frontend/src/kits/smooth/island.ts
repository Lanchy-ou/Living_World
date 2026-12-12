/** Use Watch itself for the island trial. Only this dev page redirects GLB requests.
 * Watch reads the production catalogue for names and anchors, which both sets share. */
import { DefaultLoadingManager } from "three";
import { craftExampleFile, exampleFile, getValidator } from "../../replay/loader.ts";
import { ReplayStore, lastTick } from "../../replay/store.ts";
import type { Distance } from "../../render3d/description.ts";
import { openWatch } from "../../render3d/watch.ts";
import "./island.css";

const params = new URLSearchParams(location.search);
const hi = params.get("detail") !== "standard";
const craft = params.get("replay") !== "showcase";
const example = craft ? craftExampleFile : exampleFile;
const store = new ReplayStore();
const signal = new AbortController();
document.body.className = "smooth-island";
document.body.innerHTML = `
  <main><canvas aria-label="Recorded island"></canvas><div id="badges"></div></main>
  <footer>
    <a href="smooth.html">← Gallery</a>
    <a id="detail">${hi ? "High" : "Standard"} · switch set</a>
    <a id="replay">${craft ? "Crafting" : "Showcase"} · switch replay</a>
    <button>Island</button><button>Mid</button><button>Close</button>
    <button id="play">Play ×16</button>
    <output>Loading island…</output>
  </footer>`;

function switchTo(id: string, value: string) {
  const query = new URLSearchParams(params);
  query.set(id, value);
  document.querySelector<HTMLAnchorElement>("#" + id)!.href = "?" + query;
}
switchTo("detail", hi ? "standard" : "hi");
switchTo("replay", craft ? "showcase" : "craft");

const output = document.querySelector("output")!;
async function start() {
  const result = getValidator().validateText(new TextDecoder().decode(await example.arrayBuffer()));
  if (!result.ok) throw new Error(JSON.stringify(result.error));
  store.load(result.bundle);
  store.setSpeed(16);
  const bundle = store.getState().bundle!;
  const files = document.body.dataset.files!;
  if (hi) DefaultLoadingManager.setURLModifier(url => url.replace(/^\/clay\/(\w+\.glb)$/, files + "$1"));
  const canvas = document.querySelector("canvas")!;
  const watch = await openWatch(canvas, document.querySelector("#badges")!, store, bundle, signal.signal,
    { fruit: String, canteen: String, stock: (id, n) => id + " × " + n });
  if (!watch) return;
  const { rig, field, stats } = watch.stage;
  const stops: Distance[] = ["Island", "Mid", "Close"];
  const buttons = document.querySelectorAll("button");
  function place(stop: Distance, tile?: [number, number]) {
    if (tile) rig.target.set(tile[0] + 0.5, 0, tile[1] + 0.5);
    rig.stop(stop);
  }
  stops.forEach((stop, i) => buttons[i].onclick = () => place(stop));
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  play.onclick = () => {
    const { playing, currentTick } = store.getState();
    if (currentTick === lastTick(bundle)) store.seek(0);
    if (playing) store.pause();
    else store.play();
  };
  const clock = window.setInterval(() => store.tickPlayback(), 1000 / 16);
  const monitor = window.setInterval(() => {
    const { currentTick, playing } = store.getState();
    play.textContent = playing ? "Pause" : "Play ×16";
    stops.forEach((stop, i) => buttons[i].setAttribute("aria-pressed", String(stop === rig.level)));
    output.value = `Tick ${currentTick} · ${stats.triangles.toLocaleString("en-US")} triangles`;
  }, 250);
  // Snapshot counters after Watch has painted, including shadow redraws and the lens.
  Object.assign(window, { smoothTrial: { place, stats, store, rows: bundle.map.rows,
    scatter: field.scatter.length, replay: example.name, hi } });
  window.addEventListener("pagehide", () => {
    window.clearInterval(clock);
    window.clearInterval(monitor);
    signal.abort();
  }, { once: true });
}
void start().catch(error => { output.value = String(error); });
