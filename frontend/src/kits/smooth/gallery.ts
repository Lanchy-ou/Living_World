import { studio, type View } from "./studio.ts";
import "./style.css";

const params = new URLSearchParams(location.search);
const byId = (id: string) => document.getElementById(id)!;
const note = byId("note");
const canvas = document.querySelector("canvas")!;
const family = byId("family") as HTMLSelectElement;
const asset = byId("asset") as HTMLSelectElement;
const angle = byId("turn") as HTMLInputElement;
const spin = byId("spin");
if (params.has("bare")) document.body.dataset.bare = "";

async function openGallery() {
  const { assets, draw, gpu } = await studio(canvas);
  const view: View = {
    stop: params.get("stop") === "Mid" ? "Mid" : params.get("stop") === "Map" ? "Map" : "Close",
    night: params.get("light") === "Night", inspect: params.get("scale") !== "Watch", angle: 0,
  };
  const initial = assets.find(a => a.node === params.get("asset")) ?? assets.find(a => a.node === "tree_fruit")!;
  let current = initial;
  angle.value = params.get("angle") ?? "0";
  for (const name of new Set(assets.map(a => a.family))) {
    family.add(new Option(name[0].toUpperCase() + name.slice(1), name));
  }
  function choose(next: typeof current) {
    if (current.family !== next.family || asset.length === 0) {
      family.value = next.family;
      asset.replaceChildren(...assets.filter(a => a.family === next.family).map(a => new Option(a.node, a.node)));
    }
    current = next;
    asset.value = current.node;
    byId("counter").textContent = (assets.indexOf(current) + 1) + " / " + assets.length;
  }
  choose(initial);
  function paint() {
    view.angle = angle.valueAsNumber;
    const stats = draw(current, view);
    document.querySelector("output")!.value = angle.value + "°";
    ["standard", "hi"].forEach((id, i) => {
      byId(id).textContent = stats.triangles[i].toLocaleString("en-US") + " triangles";
    });
    byId("measure").textContent = stats.copies.join(" + ") + "  ·  " + stats.pxPerTile.toFixed(1) + " px / tile";
    for (const [id, value] of [["stop", view.stop], ["light", view.night ? "Night" : "Day"],
      ["scale", view.inspect ? "Inspect" : "Watch scale"]]) {
      byId(id).querySelectorAll("button").forEach(button =>
        button.setAttribute("aria-pressed", String(button.textContent === value)));
    }
  }
  function update() {
    paint();
    const query = new URLSearchParams({ asset: current.node, stop: view.stop, light: view.night ? "Night" : "Day",
      scale: view.inspect ? "Inspect" : "Watch", angle: angle.value });
    history.replaceState(null, "", "?" + query);
  }

  family.onchange = () => { choose(assets.find(a => a.family === family.value)!); update(); };
  asset.onchange = () => { choose(assets.find(a => a.node === asset.value)!); update(); };
  function step(by: number) {
    choose(assets[(assets.indexOf(current) + by + assets.length) % assets.length]);
    update();
  }
  byId("prev").onclick = () => step(-1);
  byId("next").onclick = () => step(1);
  for (const button of document.querySelectorAll<HTMLButtonElement>(".group button")) {
    button.onclick = () => {
      const value = button.textContent;
      if (value === "Close" || value === "Mid" || value === "Map") view.stop = value;
      if (value === "Day" || value === "Night") view.night = value === "Night";
      if (value === "Inspect" || value === "Watch scale") view.inspect = value === "Inspect";
      update();
    };
  }

  // Exactly one degree per animation frame. Manual scrubbing always stops playback.
  let playing = false, animation = 0;
  function play(on: boolean) {
    cancelAnimationFrame(animation);
    playing = on;
    spin.textContent = on ? "Pause turntable" : "Play turntable";
    spin.setAttribute("aria-pressed", String(on));
  }
  function advance() {
    if (!playing) return;
    angle.valueAsNumber = (angle.valueAsNumber + 1) % 360;
    paint();
    animation = requestAnimationFrame(advance);
  }
  spin.onclick = () => {
    play(!playing);
    if (playing) animation = requestAnimationFrame(advance);
    else update();
  };
  angle.oninput = () => { play(false); paint(); };
  angle.onchange = update;
  byId("reset").onclick = () => { play(false); angle.value = "0"; update(); };
  let from = 0;
  canvas.onpointerdown = event => {
    if (event.button !== 0) return;
    play(false);
    canvas.setPointerCapture(event.pointerId);
    from = angle.valueAsNumber - event.clientX;
  };
  canvas.onpointermove = event => {
    if (!canvas.hasPointerCapture(event.pointerId)) return;
    angle.valueAsNumber = ((Math.round(from + event.clientX) % 360) + 360) % 360;
    paint();
  };
  canvas.onlostpointercapture = update;
  new ResizeObserver(paint).observe(canvas);
  paint();
  note.textContent = "";
  // The sheet script uses the same draw function, without controls in the frame.
  if (params.has("bare")) Object.assign(window, { smooth: { assets, draw, gpu } });
  document.body.dataset.ready = "1";
}

openGallery().catch(error => {
  note.textContent = "Could not open the clay sets. " + error;
  console.error(error);
});
