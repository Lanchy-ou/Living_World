// The kit page's stage: the Watch scene's clay material, camera stops, lens and light rig
// around kit pieces drawn as instances. It imports the production modules read-only and
// repeats the light rig of render3d/stage.ts (which is not exported on its own), so a
// piece looks here as it would in the scene. Only the dev-only kit page opens it.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MapCamera } from "../../render3d/camera.ts";
import { daylight, lensStrength, type Distance } from "../../render3d/description.ts";
import type { TerrainField } from "../../render3d/field.ts";
import { makeLens } from "../../render3d/lens.ts";
import { clayMaterial, figureMaterial } from "../../render3d/material.ts";
import { turnAngle, type Placement } from "./layout.ts";

/** The kit's name for the far stop is Map; the camera calls it Island. */
export type Stop = "Close" | "Mid" | "Map";
const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;
/**
 * Height of the Map stop in tiles. The present island fills its Island stop at about this
 * height; a kit sheet or a 16 x 16 sample is far smaller, and would otherwise show its far
 * meshes much closer than any map will.
 */
export const MAP_HEIGHT = 56;
const base = import.meta.env.BASE_URL;
const load = async (path: string) => (await new GLTFLoader().loadAsync(base + path)).scene;

export interface StageOptions {
  /** Folder of the kit's files under the base URL, as the page names it. */
  files: string;
  /** Extent of the ground in tiles; the camera frames and clamps to it. */
  width: number;
  depth: number;
  stop: Stop;
  hour: number;
  /** Where the Close and Mid stops look. */
  focus: { x: number; z: number };
  /** Height of the far stop in tiles when it must hold more than `MAP_HEIGHT` (the stress field). */
  mapHeight?: number;
}

export async function openKitStage(canvas: HTMLCanvasElement, options: StageOptions) {
  const kit = await load(options.files + "biomes.glb");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "low-power" });
  renderer.setPixelRatio(Math.min(1.5, window.devicePixelRatio));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.info.autoReset = false;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;

  const scene = new THREE.Scene();
  const sky = new THREE.Color();
  scene.background = sky;
  // The camera keeps a land point in view, so the ground gives it a lattice of them.
  const land: { x: number; z: number }[] = [], pitch = Math.max(1, Math.ceil(Math.max(options.width, options.depth) / 64));
  for (let z = 0; z <= options.depth; z += pitch) for (let x = 0; x <= options.width; x += pitch) land.push({ x, z });
  const rig = new MapCamera({ land, width: options.width, height: options.depth } as unknown as TerrainField);
  const clay = clayMaterial(), look = clay.userData.look;
  const lens = makeLens();
  const hemi = new THREE.HemisphereLight(), fill = new THREE.DirectionalLight();
  const rim = new THREE.DirectionalLight(), sun = new THREE.DirectionalLight();
  fill.position.set(1, 0.7, 0.65);
  rim.position.set(-0.45, 0.5, -0.74);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.012;
  sun.shadow.radius = 2.4;
  scene.add(hemi, fill, rim, sun, sun.target);

  // The light rig of render3d/stage.ts at a fixed hour.
  const clock = { tick_minutes: 10, start_hour: options.hour, day_start_hour: 6, day_end_hour: 20 };
  const day = daylight(0, clock as Parameters<typeof daylight>[1]);
  const tint = (night: string, noon: string, t: number) => new THREE.Color(night).lerp(new THREE.Color(noon), t);
  const twilight = 4 * day * (1 - day);
  hemi.color.copy(tint("#93A8C4", "#D5E3F6", day));
  hemi.groundColor.copy(tint("#59646F", "#D8C3AA", day));
  hemi.intensity = 0.7 + 0.3 * day;
  fill.color.copy(tint("#8FB0CF", "#DCE9F7", day));
  fill.intensity = 0.26 + 0.14 * day;
  rim.color.copy(tint("#A9C3E4", "#FFF1DC", day));
  rim.intensity = 0.5 + 0.55 * day;
  sun.color.copy(tint("#C4D4EC", "#FFEBD0", day)).lerp(new THREE.Color("#FFB786"), twilight);
  sun.intensity = 1.2 + 2.2 * day;
  const towardSun = new THREE.Vector3(-0.5, 0.74 - 0.3 * twilight, 0.45).normalize();
  sky.copy(tint("#203347", "#538A89", day));
  look.sky.value.copy(tint("#5B7C9E", "#CFE6F2", day));
  look.graze.value.setRGB(0.035, 0.05, 0.075).lerp(new THREE.Color(0.19, 0.085, 0.043), day);

  const aim = new THREE.Matrix4(), axisX = new THREE.Vector3(), axisY = new THREE.Vector3(), centre = new THREE.Vector3();
  let shadowKey = "";
  function fitShadow() {
    const depth = rig.height * Math.SQRT2, width = rig.height * rig.camera.right / rig.camera.top;
    const reach = Math.hypot(width, depth) / 2 + 2.5, texel = 2 * reach / sun.shadow.mapSize.x;
    aim.lookAt(towardSun, centre.set(0, 0, 0), THREE.Object3D.DEFAULT_UP);
    axisX.setFromMatrixColumn(aim, 0); axisY.setFromMatrixColumn(aim, 1);
    centre.copy(rig.target);
    centre.addScaledVector(axisX, Math.round(centre.dot(axisX) / texel) * texel - centre.dot(axisX));
    centre.addScaledVector(axisY, Math.round(centre.dot(axisY) / texel) * texel - centre.dot(axisY));
    const key = [centre.x, centre.y, centre.z, reach].join();
    if (key === shadowKey) return;
    shadowKey = key;
    sun.target.position.copy(centre);
    sun.position.copy(centre).addScaledVector(towardSun, reach + 8);
    Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach,
      near: 0.1, far: 2 * reach + 16 });
    sun.shadow.camera.updateProjectionMatrix();
    renderer.shadowMap.needsUpdate = true;
  }

  /** Every instanced layer, with the node whose mesh it draws at the present stop. */
  const layers: { mesh: THREE.InstancedMesh; node: string }[] = [];
  const shape = (node: string, level: Distance) =>
    (kit.getObjectByName(node + suffix[level]) as THREE.Mesh | undefined)?.geometry;
  const matrix = new THREE.Matrix4(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  /**
   * Draw placements as instances: one InstancedMesh per node, all with the one clay
   * material. `chunk` splits the field into squares of that many tiles, each with its own
   * meshes, so the renderer culls what the camera does not see.
   */
  function instances(placements: readonly Placement[], cast: boolean, chunk = Infinity) {
    const groups = new Map<string, Placement[]>();
    for (const piece of placements) {
      const key = `${piece.node}|${Math.floor(piece.x / chunk)}|${Math.floor(piece.z / chunk)}`;
      const group = groups.get(key);
      if (group) group.push(piece); else groups.set(key, [piece]);
    }
    const root = new THREE.Group();
    for (const group of groups.values()) {
      const node = group[0].node;
      const mesh = new THREE.InstancedMesh(shape(node, rig.level)!, clay, group.length);
      group.forEach((piece, i) => {
        turn.setFromAxisAngle(up, turnAngle(piece.turn));
        mesh.setMatrixAt(i, matrix.compose(new THREE.Vector3(piece.x, 0, piece.z), turn,
          new THREE.Vector3(piece.scale, piece.scale, piece.scale)));
      });
      mesh.castShadow = cast;
      mesh.receiveShadow = true;
      mesh.computeBoundingSphere();
      layers.push({ mesh, node });
      root.add(mesh);
    }
    scene.add(root);
    return root;
  }

  /** A plain clay table under pieces shown alone, `y` tiles above the ground level. */
  function table(width: number, depth: number, y: number) {
    const shape = new THREE.PlaneGeometry(width + 4, depth + 4).rotateX(-Math.PI / 2);
    const count = shape.getAttribute("position").count;
    const pigment = new THREE.Color("#D8CFBF").convertSRGBToLinear();
    shape.setAttribute("color", new THREE.Float32BufferAttribute(Array.from({ length: count }, () => pigment.toArray()).flat(), 3));
    shape.setAttribute("_glaze", new THREE.Float32BufferAttribute(new Float32Array(count), 1));
    const mesh = new THREE.Mesh(shape, clay);
    mesh.position.set(width / 2, y, depth / 2);
    mesh.receiveShadow = true;
    scene.add(mesh);
  }

  /** A standing resident of residents.glb, for scale. */
  async function resident(asset: string, x: number, z: number) {
    const residents = await load("clay/residents.glb");
    const model = residents.getObjectByName(asset)!;
    const figure = figureMaterial(clay);
    model.traverse(node => {
      if (node.name.endsWith("-canteen")) node.visible = false;
      if (!(node instanceof THREE.Mesh) || node.name.endsWith("-face")) return;
      node.castShadow = node.receiveShadow = true;
      node.material = figure;
    });
    model.position.set(x, 0, z);
    scene.add(model);
    renderer.shadowMap.needsUpdate = true;
  }

  const mapHeight = options.mapHeight ?? MAP_HEIGHT;
  function frame() {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const size = renderer.getDrawingBufferSize(new THREE.Vector2());
    lens.resize(size.x, size.y);
    rig.resize(w, h);
    rig.stop(options.stop === "Map" ? "Island" : options.stop);
    if (options.stop === "Map") {
      // The far stop at the scale of a real map; a pan of nothing applies the height.
      rig.height = Math.max(rig.height, mapHeight);
    } else {
      rig.followId = "focus";
      rig.follow("focus", options.focus);
    }
    rig.pan(0, 0);
  }
  const observer = new ResizeObserver(frame);
  observer.observe(canvas);
  frame();

  const stats = { frames: 0, calls: 0, triangles: 0, shadowTriangles: 0, frameMs: [] as number[] };
  const subscribers = new Set<() => void>();
  let shown: Distance | undefined, last = 0;
  function draw(now: number) {
    if (rig.level !== shown) {
      shown = rig.level;
      for (const { mesh, node } of layers) {
        mesh.geometry = shape(node, shown) ?? shape(node, "Close")!;
        mesh.computeBoundingSphere();
      }
      renderer.shadowMap.needsUpdate = true;
    }
    fitShadow();
    look.dents.value = THREE.MathUtils.clamp((rig.pxPerTile - 12) / 60, 0.15, 1);
    look.prints.value = THREE.MathUtils.clamp((rig.pxPerTile - 75) / 45, 0, 1);
    const shadows = renderer.shadowMap.needsUpdate;
    renderer.info.reset();
    lens.draw(renderer, scene, rig.camera, lensStrength("Watch", rig.level, false));
    // A frame that also drew the shadow map counts its triangles twice; keep them apart.
    if (shadows) stats.shadowTriangles = renderer.info.render.triangles;
    else stats.triangles = renderer.info.render.triangles;
    stats.calls = renderer.info.render.calls;
    stats.frames++;
    if (last) stats.frameMs.push(now - last);
    if (stats.frameMs.length > 240) stats.frameMs.shift();
    last = now;
    canvas.dataset.level = rig.level;
    for (const update of subscribers) update();
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);

  canvas.addEventListener("pointerdown", e => { if (e.button === 0) canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", e => {
    if (canvas.hasPointerCapture(e.pointerId) && e.buttons) rig.pan(e.movementX, e.movementY);
  });
  canvas.addEventListener("wheel", e => {
    e.preventDefault();
    const box = canvas.getBoundingClientRect();
    rig.zoom(Math.exp(-e.deltaY * 0.0015), e.clientX - box.left, e.clientY - box.top);
  }, { passive: false });

  return { kit, scene, rig, clay, stats, instances, resident, table, renderer,
    onFrame(fn: () => void) { subscribers.add(fn); return () => subscribers.delete(fn); },
    /** The box of a ground rectangle (and what stands `tall` above it) on the canvas, in CSS pixels. */
    box(x0: number, z0: number, x1: number, z1: number, tall = 0) {
      const xs: number[] = [], ys: number[] = [];
      for (const x of [x0, x1]) for (const z of [z0, z1]) for (const y of [0, tall]) {
        const at = rig.project(x, y, z);
        xs.push(at.x); ys.push(at.y);
      }
      return { left: Math.min(...xs), top: Math.min(...ys), right: Math.max(...xs), bottom: Math.max(...ys) };
    },
  };
}
export type KitStage = Awaited<ReturnType<typeof openKitStage>>;
