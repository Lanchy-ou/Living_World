// A replay file in the production Watch scene, without the Watch interface around it: a
// development view for a display file the app's loader does not admit yet (FE-06 works
// from a hand-written display/0.3 fixture until DE-04b's loader lands). Nothing is checked
// here: the file is test input, served by the dev server from the frontend folder.
import type { Distance } from "../render3d/description.ts";
import { openWatch } from "../render3d/watch.ts";
import type { ReplayStore } from "../replay/store.ts";
import type { ReplayBundle } from "../replay/types.ts";

/**
 * `replay` is the file's path from the base. `tick` picks the frame, `level` the camera
 * stop, `at=x,y` the tile to centre on (Mid and Close) and `play=1` starts playback.
 */
export async function openReplay(query: URLSearchParams) {
  document.body.dataset.bare = "1";
  const bundle = await (await fetch(import.meta.env.BASE_URL + query.get("replay")!)).json() as ReplayBundle;
  const state = { bundle, currentTick: Number(query.get("tick") ?? 0), playing: false, speed: 1, selectedResidentId: null };
  const store = { getState: () => state, subscribe: () => () => {} } as unknown as ReplayStore;
  const wording = { fruit: String, canteen: String, stock: (_: string, stock: number) => String(stock) };
  const canvas = document.querySelector<HTMLCanvasElement>("#stage")!;
  const scene = await openWatch(canvas, document.querySelector<HTMLElement>("#overlay")!, store, bundle,
    new AbortController().signal, wording);
  if (!scene) throw new Error("the scene did not open");
  const { rig } = scene.stage;
  const level = (["Island", "Mid", "Close"] as Distance[]).find(name => name === query.get("level")) ?? "Mid";
  rig.stop(level);
  const [x, y] = (query.get("at") ?? "").split(",").map(Number);
  if (level !== "Island" && Number.isFinite(y)) {
    rig.followId = "view";
    rig.follow("view", { x: x + 0.5, z: y + 0.5 });
    rig.followId = null;
  }
  if (query.get("play") === "1") {
    state.playing = true;
    setInterval(() => { state.currentTick = (state.currentTick + 1) % bundle.frames.length; }, 1000);
  }
  let frames = 0;
  scene.stage.onFrame(() => { if (++frames === 8) document.body.dataset.ready = "1"; });
  Object.assign(window, { specimens: { scene, seek(tick: number) { state.currentTick = tick; } } });
}
