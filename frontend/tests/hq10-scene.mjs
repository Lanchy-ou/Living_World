// Static counters from the real Watch renderer. Copper Cove and grids are isolated
// display fixtures. They never enter a replay, the public asset set or the app bundle.
import * as T from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { coveLayout, CAMERAS, MARGIN, SEED } from "../src/kits/lands/coveLayout.ts";
import { inlay } from "../src/kits/lands/coveSurface.ts";
import { joined, turnAngle } from "../src/kits/lands/layout.ts";
import { makePropBatches } from "../src/render3d/instances.ts";
import { openWatch } from "../src/render3d/watch.ts";
import { getValidator, exampleFile, craftExampleFile } from "../src/replay/loader.ts";
import { ReplayStore } from "../src/replay/store.ts";

const kind = new URLSearchParams(location.search).get("scene");
const replay = kind === "craft" ? craftExampleFile : exampleFile;
const parsed = getValidator().validateText(new TextDecoder().decode(await replay.arrayBuffer()));
if (!parsed.ok) throw Error(JSON.stringify(parsed.error));
const store = new ReplayStore();
store.load(parsed.bundle);
const canvas = document.querySelector("canvas");
const controller = new AbortController();
const watch = await openWatch(canvas, document.querySelector("div"), store,
  store.getState().bundle, controller.signal, { fruit: String, canteen: String, stock: String });
const { stage } = watch;
const { scene, rig, clay, instancing } = stage;
const gl = canvas.getContext("webgl2");
const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
const load = async name => (await new GLTFLoader().loadAsync(name + ".glb")).scene;
const catalogue = async name => (await fetch(name + ".catalogue.json")).json();
const suffix = { Island: "_map", Mid: "_mid", Close: "" };
const tick = kind === "craft" ? 126 : 36;
store.seek(tick);
await frame();

async function counts() {
  // A settled frame with a fresh shadow pass, then the same frame reusing it.
  await frame();
  await frame();
  stage.invalidateShadows();
  await frame();
  const both = { ...stage.stats };
  await frame();
  const colour = { ...stage.stats };
  const shadow = { calls: both.calls - colour.calls, triangles: both.triangles - colour.triangles };
  if (colour.frames !== both.frames + 1 || shadow.calls <= 0 || gl.getError() || store.getState().playing)
    throw Error("Expected one shadow refresh and a cached paused frame");
  return { colour: colour.calls, shadow: shadow.calls, triangles: [colour.triangles, shadow.triangles],
    instancing, image: canvas.toDataURL(), state: watch.describe(), lens: Number(canvas.dataset.lens) };
}

window.selection = async () => {
  const [a, b] = parsed.bundle.residents;
  store.selectResident(a.id);
  watch.follow(a.id);
  await frame();
  const followed = watch.describe();
  if (followed.camera.followId !== a.id || !followed.heads.find(h => h.id === a.id)?.inside)
    throw Error("Selection did not follow the first resident");
  store.selectResident(b.id);
  await frame();
  if (watch.describe().camera.followId !== null || store.getState().selectedResidentId !== b.id)
    throw Error("Changing selection did not release follow");
  return followed;
};

if (kind === "craft" || kind === "showcase") {
  window.capture = async stop => {
    rig.stop(stop);
    if (stop !== "Island") rig.focus(kind === "craft" ? { x: 39.5, z: 31.5 } : { x: 16.5, z: 36.5 });
    return counts();
  };
} else {
  // Keep Watch's own lights, camera, shadow maps, material and drawing path.
  const sun = scene.children.find(n => n.isDirectionalLight && n.castShadow);
  scene.remove(...scene.children.filter(n => !n.isLight && n !== sun.target));
  const village = await load("village");
  const root = new T.Group();
  scene.add(root);
  const models = makePropBatches(root, instancing);
  function place(node, x, y, z, rotation = 0, scale = 1) {
    const copy = node.clone();
    copy.position.set(x, y, z);
    copy.rotation.y = rotation;
    copy.scale.setScalar(scale);
    copy.traverse(n => { if (n.isMesh) n.castShadow = n.receiveShadow = true; });
    models.source.add(copy);
  }
  if (kind === "cove") {
    const [land, first, kit, ground] = await Promise.all([
      catalogue("lands"), catalogue("biomes"), load("lands"), load("biomes")]);
    kit.add(...ground.children, ...village.children);
    const board = coveLayout(joined(land, first));
    inlay({ kit, clay }, SEED, false);
    const level = cover => first.covers.find(row => row.cover === cover).level;
    const floor = new T.Group();
    scene.add(floor);
    window.capture = async stop => {
      rig.stop(stop);
      const [x, z] = CAMERAS.harbour;
      rig.focus({ x: x + MARGIN, z: z + MARGIN });
      models.source.clear();
      for (const tile of [...floor.children]) { tile.removeFromParent(); tile.dispose(); }
      const geometry = name => (kit.getObjectByName(name + suffix[stop]) ?? kit.getObjectByName(name)).geometry;
      // The board's terrain already uses instancing and receives shadows in both cases.
      for (const [name, cells] of Map.groupBy(board.ground, p => p.node)) {
        const tile = new T.InstancedMesh(geometry(name), clay, cells.length);
        tile.receiveShadow = true;
        cells.forEach(({ x, z, turn, scale }, i) => tile.setMatrixAt(i, new T.Matrix4()
          .makeRotationY(turnAngle(turn)).scale(new T.Vector3().setScalar(scale)).setPosition(x, 0, z)));
        floor.add(tile);
      }
      for (const [places, y] of [[board.grass, level("grass") - .004], [board.sand, level("sand") - .005],
        [board.reef, level("shallows") - .004]]) {
        for (const p of places) place(new T.Mesh(geometry(p.node), clay), p.x, y, p.z, turnAngle(p.turn), p.scale);
      }
      models.sync();
      return counts();
    };
  } else {
    rig.stop("Island");
    const { x, z } = rig.target;
    const floor = new T.Mesh(new T.PlaneGeometry(140, 100), new T.MeshStandardMaterial({ color: 0xc7c2ad }));
    floor.rotation.x = -Math.PI / 2;
    floor.position.set(x, -.001, z);
    floor.receiveShadow = true;
    scene.add(floor);
    const cockle = new Map();
    window.capture = async (stop, count, model) => {
      models.source.clear();
      if (model === "hq04" && !cockle.has(stop)) cockle.set(stop, await load(stop));
      const specimen = model === "hq04" ? cockle.get(stop)
        : new T.Mesh(village.getObjectByName("shore_cottage" + suffix[stop]).geometry, clay);
      const cols = count === 48 ? 8 : 20;
      for (let i = 0; i < count; i++) {
        place(specimen, x + (i % cols - (cols - 1) / 2) * 3.6, 0,
          z + (Math.floor(i / cols) - (count / cols - 1) / 2) * 3.3);
      }
      models.sync();
      return counts();
    };
  }
}
window.stopWatch = () => controller.abort();
