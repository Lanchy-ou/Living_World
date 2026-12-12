// A paused HQ-00 stage for mixed streets. No frame loop and no clock sampling.
import * as T from "three";
import { stage, type Lod, type Settings } from "../../../src/kits/quality/stage.ts";
import { resources } from "../../../src/kits/quality/resources.ts";
import { stock } from "./instances.ts";
import { boards, type Board, type Plate } from "./boards.ts";

export async function openStreet(canvas: HTMLCanvasElement, kits: string[]) {
  const rig = stage(canvas);
  const { scene, renderer, frame, paint } = rig;
  const [kit, build] = await Promise.all([stock(kits), boards(kits)]);
  let previous: T.Group | undefined;
  async function show(options: Plate & { view?: Lod }) {
    if (previous) {
      previous.traverse(item => { if (item instanceof T.InstancedMesh) item.dispose();
        else if (item instanceof T.Mesh && item.userData.single) item.material.dispose(); });
      previous.removeFromParent();
    }
    const { root, parts, origin, look } = await build(options, kit);
    previous = root;
    scene.add(root);
    const settings: Settings = { id: options.variant, view: options.view ?? options.lod, light: options.light,
      dpr: 1.25, lens: false, context: options.board === "cove" ? "cove" : "studio",
      count: options.count ?? 1, mode: "material", lod: options.lod };
    frame(settings, origin, look);
    paint();
    const { triangles, calls } = renderer.info.render;
    paint();
    const colour = { triangles: renderer.info.render.triangles, calls: renderer.info.render.calls };
    const shadow = { triangles: triangles - colour.triangles, calls: calls - colour.calls };
    const { bytes } = resources(root, options.board === "cove");
    return { parts, colour, shadow, bytes, size: [canvas.width, canvas.height], origin: origin.toArray() };
  }
  function photo() {
    paint();
    return canvas.toDataURL("image/png");
  }
  // A silhouette from the same camera isolates pigment readings from the studio and Ella.
  function mask() {
    const background = scene.background;
    const flat = new T.MeshBasicMaterial({ color: 0xffffff, side: T.DoubleSide, toneMapped: false });
    scene.background = new T.Color(0);
    scene.overrideMaterial = flat;
    const hidden = previous!.children.slice(0, 2); // studio floor and figure
    hidden.forEach(object => { object.visible = false; });
    const silhouette = photo();
    hidden.forEach(object => { object.visible = true; });
    scene.overrideMaterial = null;
    scene.background = background;
    flat.dispose();
    return silhouette;
  }
  return { show, photo, mask, rig, kit };
}

export async function start(canvas: HTMLCanvasElement) {
  const query = new URLSearchParams(location.search);
  const kits = (query.get("kits") ?? "hq05").split(",");
  const study = await openStreet(canvas, kits);
  Object.assign(window, { study });
  if (query.has("bare")) return;
  const board = (query.get("board") ?? "cove") as Board;
  const lod = (query.get("lod") ?? "mid") as Lod;
  const light = (query.get("light") ?? "day") as Settings["light"];
  const subject = query.get("subject") ?? undefined;
  let original = query.has("original"), busy = false;
  async function show() {
    busy = true;
    const variant = original ? "original" : kits.at(-1)!;
    await study.show({ board, lod, light, subject, variant, focus: query.get("focus") ?? undefined });
    document.title = [board, variant, lod, light].join(" · ");
    busy = false;
  }
  window.onkeydown = event => {
    if (!busy && event.code === "Space" && !event.repeat) {
      event.preventDefault();
      original = !original;
      void show();
    }
  };
  await show();
}
