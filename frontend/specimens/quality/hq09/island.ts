// Standalone dev page. A paused Watch, backed by the actual validated Craft display.
import * as T from "three";
import { hearths } from "./hearths.ts";
import { craftExampleFile, getValidator } from "../../../src/replay/loader.ts";
import { ReplayStore } from "../../../src/replay/store.ts";
import { daylight, type Distance } from "../../../src/render3d/description.ts";
import { openWatch, type WatchScene } from "../../../src/render3d/watch.ts";
import { stock, type Light, type Stock, type Site } from "../hq05/instances.ts";
import type { Lod } from "../../../src/kits/quality/stage.ts";

export type Pose = { tick: number; level: Distance; wide?: boolean; tile?: [number, number] };
export interface SceneStudy {
  watch: WatchScene; kit: Stock; root: T.Group; lod: Lod; light: Light;
}
export type Dress = (study: SceneStudy) => Promise<{ reset(): void; parts: unknown }>;

function stills() {
  // Only this standalone page uses a manual animation queue. Each requested draw is at rest.
  const frame = window.requestAnimationFrame;
  const cancel = window.cancelAnimationFrame;
  let id = 0;
  const pending = new Map<number, FrameRequestCallback>();
  window.requestAnimationFrame = fn => { pending.set(++id, fn); return id; };
  window.cancelAnimationFrame = n => { pending.delete(n); };
  return {
    draw() {
      const todo = [...pending.values()];
      pending.clear();
      todo.forEach(fn => fn(0));
    },
    release() {
      window.requestAnimationFrame = frame;
      window.cancelAnimationFrame = cancel;
    },
  };
}

async function structures({ watch, kit, root, lod, light }: SceneStudy) {
  const group = watch.stage.scene.getObjectByName("entities")!;
  const pieces = watch.describe().entities!.pieces.flatMap(row => Array(row.copies).fill(row.node) as (string | null)[]);
  const meshes = group.children.filter((node): node is T.Mesh => node instanceof T.Mesh);
  if (meshes.length !== pieces.length) throw Error("Unmatched entity mesh");
  const hide: T.Mesh[] = [], sites: Site[] = [];
  for (const [i, lot] of pieces.entries()) {
    if (!lot?.startsWith("structure_")) continue;
    const mesh = meshes[i];
    sites.push({ lot, matrix: mesh.matrixWorld.clone(), lod });
    hide.push(mesh);
  }
  await hearths(kit, sites.map(s => s.lot), lod);
  const parts = await kit.place(root, sites, light);
  return { parts, names: sites.map(s => s.lot),
    visibility: (on: boolean) => { for (const mesh of hide) mesh.visible = on; } };
}

function textureBytes(scene: T.Scene) {
  const textures = new Set<T.Texture>();
  scene.traverseVisible(node => {
    if (!(node instanceof T.Mesh)) return;
    for (const mat of [node.material].flat() as T.Material[]) {
      if (mat.userData.look) textures.add(mat.userData.look.stamp);
      for (const value of Object.values(mat)) if (value instanceof T.Texture) textures.add(value);
      if (mat instanceof T.ShaderMaterial) {
        for (const uniform of Object.values(mat.uniforms)) {
          if (uniform.value instanceof T.Texture) textures.add(uniform.value);
        }
      }
    }
  });
  function bytes(w: number, h: number, stride: number, mip: boolean) {
    let sum = w * h * stride;
    while (mip && (w > 1 || h > 1)) {
      w = Math.max(1, w >> 1);
      h = Math.max(1, h >> 1);
      sum += w * h * stride;
    }
    return sum;
  }
  // material.ts keeps a second 512-square RGBA8 stamp inside the ground shader closure.
  let total = bytes(512, 512, 4, true);
  for (const texture of textures) {
    const { width, height } = texture.image as { width: number; height: number };
    total += bytes(width, height, texture.format === T.RGFormat ? 2 : 4, texture.generateMipmaps === true);
  }
  return total;
}

export async function start(kits: string[] = ["hq09"], dress?: Dress) {
  const canvas = document.querySelector("canvas")!, overlay = document.querySelector("aside")!;
  const kit = await stock(kits);
  const replay = getValidator().validateText(new TextDecoder().decode(await craftExampleFile.arrayBuffer()));
  if (!replay.ok) throw Error(replay.error.message);
  const store = new ReplayStore();
  store.load(replay.bundle);
  const bundle = store.getState().bundle!;
  const controller = new AbortController(), steps = stills();
  const watch = (await openWatch(canvas, overlay, store, bundle, controller.signal,
    { fruit: String, canteen: String, stock: (_, n) => String(n) }))!;
  const { stage } = watch;
  const { scene, rig, stats } = stage;
  const gl = canvas.getContext("webgl2")!, debug = gl.getExtension("WEBGL_debug_renderer_info");
  const adapter: string = gl.getParameter(debug ? debug.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
  steps.draw();
  rig.stop("Island");
  const whole = rig.height;
  rig.stop("Mid");
  const columns = Math.ceil(whole / rig.height);
  const axis = new T.Vector3().setFromMatrixColumn(rig.camera.matrixWorld, 0);
  const back = new T.Vector3(-axis.z, 0, axis.x);
  let reset = () => {};
  let state = "";

  function position({ tick, level, wide, tile }: Pose) {
    store.seek(tick);
    rig.stop("Island");
    if (wide) {
      // Counterfactual full-frame cost. Actual Mid cameras use the normal stop below.
      rig.level = level;
    } else if (level !== "Island") {
      rig.stop(level);
      if (tile) {
        const centre = (columns - 1) / 2;
        rig.target.addScaledVector(axis, 2 * rig.camera.right * (tile[0] - centre));
        rig.target.addScaledVector(back, Math.SQRT2 * rig.height * (tile[1] - centre));
        rig.stop(level);
      } else {
        const rows = bundle.frames[tick].entities!;
        const site = rows.find(row => row.archetype_id.startsWith("shelter")) ??
          rows.find(row => row.archetype_id === "campfire");
        if (site) rig.focus({ x: site.position.x + .5, z: site.position.y + .5 });
      }
    }
    steps.draw();
  }

  function capture() {
    stage.invalidateShadows();
    steps.draw();
    const full = { calls: stats.calls, triangles: stats.triangles };
    steps.draw();
    const colour = { calls: stats.calls, triangles: stats.triangles };
    const shadow = { calls: full.calls - colour.calls, triangles: full.triangles - colour.triangles };
    const meta = watch.describe();
    if (JSON.stringify(meta) !== state) throw Error("Paused Watch state changed");
    return { colour, shadow, textureBytes: textureBytes(scene), camera: meta.camera,
      tick: meta.tick, faded: meta.fadedScatter, lens: canvas.dataset.lens, image: query.has("counts") ? undefined : canvas.toDataURL() };
  }

  function base(pose: Pose) {
    reset();
    position(pose);
    state = JSON.stringify(watch.describe());
    return capture();
  }

  async function replace() {
    const { tick } = watch.describe();
    const lod: Lod = rig.level === "Island" ? "map" : rig.level === "Mid" ? "mid" : "close";
    const day = daylight(tick, bundle.clock);
    const light: Light = day === 1 ? "day" : day === 0 ? "night" : "dusk";
    const root = new T.Group();
    const study = { watch, kit, root, lod, light };
    const lots = await structures(study);
    const others = await dress?.(study);
    lots.visibility(false);
    scene.add(root);
    reset = () => {
      others?.reset();
      root.traverse(node => { if (node instanceof T.InstancedMesh) node.dispose(); });
      root.removeFromParent();
      lots.visibility(true);
      reset = () => {};
    };
    return { ...capture(), parts: lots.parts, names: lots.names, scenery: others?.parts, day };
  }
  function off() {
    reset();
    return capture();
  }
  function end() {
    reset();
    controller.abort();
    steps.release();
  }
  const query = new URLSearchParams(location.search);
  Object.assign(window, { island: { base, replace, off, end, adapter, columns, whole, ticks: bundle.frames.length } });
  if (query.has("bare")) return;
  const pose = { tick: Number(query.get("tick") ?? "126"), level: (query.get("level") ?? "Mid") as Distance,
    wide: query.has("wide") };
  let candidate = !query.has("original"), busy = true;
  function repaint() {
    document.title = [pose.tick, pose.level, candidate ? kits.at(-1) : "original"].join(" · ");
    busy = false;
  }
  base(pose);
  if (candidate) await replace();
  repaint();
  window.onkeydown = async event => {
    if (busy || event.code !== "Space" || event.repeat) return;
    busy = true;
    candidate = !candidate;
    if (candidate) await replace();
    else off();
    repaint();
  };
  window.addEventListener("pagehide", end, { once: true });
}
