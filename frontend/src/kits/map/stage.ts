// The map page's stage: the Watch scene's clay material, camera stops, lens and light rig
// (imported read-only from render3d, the light rig repeated as the landform kit's page
// repeats it), around a generated map drawn from the two kits:
// - landform kit pieces (ground and scatter) and town kit pieces as instances, one mesh per
//   node, each frame drawing only the pieces in view;
// - joiner pieces built at run time, merged by chunk;
// - at the Field stop, a sheet of cover pigments in place of the ground pieces, the trees
//   thinned out and the small scatter left out.
// The kits' files are named by the page (`maps.html`); this module names no kit file.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MapCamera } from "../../render3d/camera.ts";
import { daylight, lensStrength, type Distance } from "../../render3d/description.ts";
import { noise, type TerrainField } from "../../render3d/field.ts";
import { makeLens } from "../../render3d/lens.ts";
import { clayMaterial, figureMaterial } from "../../render3d/material.ts";
import { CELLS, joinerLook, linear, sheetOf, type CoverClay, type Detail, type Sheet } from "./joiner.ts";
import { TREES, type GeneratedMap, type Joint } from "./layout.ts";

/** The camera stops: the kit's Close, Mid and Map, and Field, the whole map. */
export const STOPS = ["Field", "Map", "Mid", "Close"] as const;
export type Stop = typeof STOPS[number];
const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;
const detailOf = (level: Distance): Detail => level === "Island" ? "Map" : level;
/** Height of the Map stop in tiles: the present island's far stop (the landform kit's `MAP_HEIGHT`). */
export const MAP_HEIGHT = 56;
/** A view drawn back further than this many tiles tall is the Field stop's. */
export const FIELD_FROM = 1.6 * MAP_HEIGHT;
/** At most this many trees stand at the Field stop; the seed thins out the rest. */
export const FIELD_TREES = 3500;
/** A snow wood seen from the Field stop: its sheet is tinted towards the conifers' green. */
const SNOW_WOOD = "#4E6B5C";
/** Side of a chunk of joiners, in tiles: what the camera culls them by. */
const CHUNK = 32;
const base = import.meta.env.BASE_URL;
const load = async (path: string) => (await new GLTFLoader().loadAsync(base + path)).scene;

/** A piece drawn as an instance: node, place in tiles (y up), turn about up in radians, size. */
export interface Instance { node: string; x: number; y: number; z: number; angle: number; scale: number }

export interface MapStageOptions {
  /** The kits' files under the base URL: the landform kit's and the town kit's GLB. */
  land: string;
  town: string;
  map: GeneratedMap;
  clays: readonly CoverClay[];
  stop: Stop;
  hour: number;
  focus: { x: number; z: number };
}

/** The trees kept at the Field stop: a share of every tree, drawn by the seed. */
export function fieldTrees(map: GeneratedMap) {
  const keep = Math.min(1, FIELD_TREES / Math.max(1, map.trees));
  return map.scatter.filter(piece => TREES.some(kind => piece.node.startsWith(kind + "_"))
    && noise(Math.floor(piece.x * 7), Math.floor(piece.z * 13), map.seed ^ 0xf1e1) < keep);
}

export async function openMapStage(canvas: HTMLCanvasElement, options: MapStageOptions) {
  const { map } = options, size = map.size;
  const [land, townKit] = await Promise.all([load(options.land), load(options.town)]);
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
  // The camera keeps a land point in view, so the map gives it a lattice of them.
  const lattice: { x: number; z: number }[] = [];
  for (let z = 0; z <= size; z += 4) for (let x = 0; x <= size; x += 4) lattice.push({ x, z });
  const rig = new MapCamera({ land: lattice, width: size, height: size } as unknown as TerrainField);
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
    Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 0.1, far: 2 * reach + 16 });
    sun.shadow.camera.updateProjectionMatrix();
    renderer.shadowMap.needsUpdate = true;
  }

  /** Every instanced layer: its node, the matrices and places of its pieces, and how far a piece reaches beyond its place. */
  interface Layer { mesh: THREE.InstancedMesh; node: string; kit: THREE.Object3D; matrices: Float32Array; places: Float32Array; reach: [number, number] }
  const layers: Layer[] = [];
  const shape = (kit: THREE.Object3D, node: string, level: Distance) =>
    ((kit.getObjectByName(node + suffix[level]) ?? kit.getObjectByName(node)) as THREE.Mesh).geometry;
  const matrix = new THREE.Matrix4(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  /**
   * Draw pieces of `kit` as instances: one InstancedMesh per node, all with the one clay
   * material; each frame draws only the pieces in view, in one draw call per node in view.
   */
  function instances(kit: THREE.Object3D, pieces: readonly Instance[], cast: boolean, reach: [number, number]) {
    const groups = new Map<string, Instance[]>();
    for (const piece of pieces) {
      const group = groups.get(piece.node);
      if (group) group.push(piece); else groups.set(piece.node, [piece]);
    }
    const root = new THREE.Group();
    for (const [node, group] of groups) {
      const mesh = new THREE.InstancedMesh(shape(kit, node, rig.level), clay, group.length);
      group.forEach((piece, i) => {
        turn.setFromAxisAngle(up, piece.angle);
        mesh.setMatrixAt(i, matrix.compose(new THREE.Vector3(piece.x, piece.y, piece.z), turn,
          new THREE.Vector3(piece.scale, piece.scale, piece.scale)));
      });
      mesh.castShadow = cast;
      mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      layers.push({ mesh, node, kit, matrices: Float32Array.from(mesh.instanceMatrix.array),
        places: Float32Array.from(group.flatMap(piece => [piece.x, piece.z])), reach });
      root.add(mesh);
    }
    scene.add(root);
    viewKey = "";
    return root;
  }
  let viewKey = "";
  const seen = new THREE.Matrix4();
  /** Keep, in every layer, the pieces whose place is on the screen or within reach of it. */
  function cull() {
    const key = [rig.target.x, rig.target.z, rig.height, rig.camera.right].join();
    if (key === viewKey) return;
    viewKey = key;
    const e = seen.multiplyMatrices(rig.camera.projectionMatrix, rig.camera.matrixWorldInverse).elements;
    for (const { mesh, matrices, places, reach } of layers) {
      const wide = 1 + reach[0] / rig.camera.right, tall = 1 + reach[1] / rig.camera.top;
      const target = mesh.instanceMatrix.array;
      let count = 0;
      for (let i = 0; i < places.length / 2; i++) {
        const x = places[2 * i], z = places[2 * i + 1];
        // The camera is orthographic: the place on the screen is linear in (x, z).
        if (Math.abs(e[0] * x + e[8] * z + e[12]) > wide || Math.abs(e[1] * x + e[9] * z + e[13]) > tall) continue;
        target.set(matrices.subarray(16 * i, 16 * i + 16), 16 * count++);
      }
      mesh.count = count;
      mesh.visible = count > 0;
      mesh.instanceMatrix.needsUpdate = true;
    }
    renderer.shadowMap.needsUpdate = true;
  }

  const flat = (pieces: GeneratedMap["ground"]) =>
    pieces.map(piece => ({ node: piece.node, x: piece.x, y: 0, z: piece.z, angle: -piece.turn * Math.PI / 2, scale: piece.scale }));
  // What stands on the ground rises up the screen, and its shadow falls beside it.
  const ground = instances(land, flat(map.ground), false, [0.9, 0.9]);
  const scatter = instances(land, flat(map.scatter), true, [2.2, 2.6]);
  const sparse = instances(land, flat(fieldTrees(map)), true, [2.2, 2.6]);
  instances(townKit, map.town.map(piece => ({ node: piece.node, x: piece.x, y: piece.y, z: piece.z,
    angle: piece.turn * Math.PI / 180, scale: 1 })), true, [3, 4.5]);

  // Joiners, merged by chunk. A joiner's sheet is built once per key and stop, when first shown.
  const joiners = new THREE.Group();
  scene.add(joiners);
  const clays = new Map(options.clays.map(clay => [clay.cover, clay]));
  const sheets = new Map<string, Sheet>();
  const sheet = (joint: Joint, detail: Detail) => {
    const key = `${joint.key}@${detail}`;
    let made = sheets.get(key);
    if (!made) sheets.set(key, made = sheetOf(joinerLook(joint.corners, joint.slant, CELLS[detail], clays, joint.key), CELLS[detail]));
    return made;
  };
  const chunks = new Map<string, Joint[]>();
  for (const joint of map.joints) {
    const key = `${Math.floor(joint.x / CHUNK)},${Math.floor(joint.z / CHUNK)}`;
    chunks.set(key, [...chunks.get(key) ?? [], joint]);
  }
  const joinerChunks = [...chunks.values()].map(joints => {
    const built = new Map<Detail, THREE.BufferGeometry>();
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(), clay);
    mesh.receiveShadow = true;
    joiners.add(mesh);
    return (detail: Detail) => {
      let geometry = built.get(detail);
      if (!geometry) built.set(detail, geometry = merged(joints.map(joint => ({ joint, sheet: sheet(joint, detail) }))));
      mesh.geometry = geometry;
    };
  });

  // The Field sheet: one pigment, level and glaze in every tile's middle.
  const field = fieldSheet(map, clays);
  field.material = clay;
  scene.add(field);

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

  const focus = { ...options.focus };
  function frame() {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const drawn = renderer.getDrawingBufferSize(new THREE.Vector2());
    lens.resize(drawn.x, drawn.y);
    rig.resize(w, h);
    rig.stop(options.stop === "Map" || options.stop === "Field" ? "Island" : options.stop);
    if (options.stop === "Map") {
      // The far stop at the scale of a real map; a pan of nothing applies the height.
      rig.height = MAP_HEIGHT;
      rig.target.set(focus.x, 0, focus.z);
    } else if (options.stop !== "Field") {
      rig.followId = "focus";
      rig.follow("focus", focus);
    }
    rig.pan(0, 0);
  }
  const observer = new ResizeObserver(frame);
  observer.observe(canvas);
  frame();

  /**
   * What the last frames drew. `frameMs` holds the time from one frame to the next (the
   * display's refresh at best) and `drawMs` the time this thread spent issuing a frame.
   */
  const stats = { frames: 0, calls: 0, triangles: 0, shadowTriangles: 0, frameMs: [] as number[], drawMs: [] as number[] };
  const debug = renderer.getContext().getExtension("WEBGL_debug_renderer_info");
  const gpu = String(debug ? renderer.getContext().getParameter(debug.UNMASKED_RENDERER_WEBGL) : "unknown");
  const subscribers = new Set<() => void>();
  let shown: Distance | undefined, far: boolean | undefined, last = 0;
  function draw(now: number) {
    const fieldView = rig.level === "Island" && rig.height > FIELD_FROM;
    if (fieldView !== far) {
      far = fieldView;
      ground.visible = joiners.visible = scatter.visible = !far;
      field.visible = sparse.visible = far;
      renderer.shadowMap.needsUpdate = true;
    }
    if (rig.level !== shown) {
      shown = rig.level;
      for (const { mesh, node, kit } of layers) mesh.geometry = shape(kit, node, shown);
      for (const show of joinerChunks) show(detailOf(shown));
      renderer.shadowMap.needsUpdate = true;
    }
    cull();
    fitShadow();
    look.dents.value = THREE.MathUtils.clamp((rig.pxPerTile - 12) / 60, 0.15, 1);
    look.prints.value = THREE.MathUtils.clamp((rig.pxPerTile - 75) / 45, 0, 1);
    const shadows = renderer.shadowMap.needsUpdate;
    renderer.info.reset();
    const began = performance.now();
    lens.draw(renderer, scene, rig.camera, lensStrength("Watch", rig.level, false));
    stats.drawMs.push(performance.now() - began);
    if (stats.drawMs.length > 240) stats.drawMs.shift();
    // A frame that also drew the shadow map counts its triangles twice; keep them apart.
    if (shadows) stats.shadowTriangles = renderer.info.render.triangles;
    else stats.triangles = renderer.info.render.triangles;
    stats.calls = renderer.info.render.calls;
    stats.frames++;
    if (last) stats.frameMs.push(now - last);
    if (stats.frameMs.length > 240) stats.frameMs.shift();
    last = now;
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

  return { scene, rig, clay, stats, gpu, renderer, resident, sheets,
    isField: () => far === true,
    onFrame(fn: () => void) { subscribers.add(fn); return () => subscribers.delete(fn); },
    /** Where a map point is on the canvas, in CSS pixels. */
    project: (x: number, z: number) => rig.project(x, 0, z) };
}
export type MapStage = Awaited<ReturnType<typeof openMapStage>>;

/** Joiner sheets merged into one geometry, each moved to its tile corner. */
function merged(parts: { joint: Joint; sheet: Sheet }[]) {
  const points = parts.reduce((sum, { sheet }) => sum + sheet.glaze.length, 0);
  const faces = parts.reduce((sum, { sheet }) => sum + sheet.index.length, 0);
  const position = new Float32Array(3 * points), normal = new Float32Array(3 * points), color = new Float32Array(3 * points);
  const glaze = new Float32Array(points), index = new Uint32Array(faces);
  let p = 0, f = 0;
  for (const { joint, sheet } of parts) {
    for (let k = 0; k < sheet.glaze.length; k++) {
      position[3 * (p + k)] = sheet.positions[3 * k] + joint.x;
      position[3 * (p + k) + 1] = sheet.positions[3 * k + 1];
      position[3 * (p + k) + 2] = sheet.positions[3 * k + 2] + joint.z;
    }
    normal.set(sheet.normals, 3 * p);
    color.set(sheet.colors, 3 * p);
    glaze.set(sheet.glaze, p);
    for (let k = 0; k < sheet.index.length; k++) index[f + k] = sheet.index[k] + p;
    p += sheet.glaze.length;
    f += sheet.index.length;
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(position, 3));
  geometry.setAttribute("normal", new THREE.BufferAttribute(normal, 3));
  geometry.setAttribute("color", new THREE.BufferAttribute(color, 3));
  geometry.setAttribute("_glaze", new THREE.BufferAttribute(glaze, 1));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.computeBoundingSphere();
  return geometry;
}

/** The Field stop's sheet: (size + 2)^2 points, in every tile's middle and along the map's edge. */
function fieldSheet(map: GeneratedMap, clays: ReadonlyMap<string, CoverClay>) {
  const size = map.size, n = size + 2;
  const coord = (k: number) => k === 0 ? 0 : k === n - 1 ? size : k - 0.5;
  const wood = linear(SNOW_WOOD);
  const position = new Float32Array(3 * n * n), color = new Float32Array(3 * n * n), glaze = new Float32Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = Math.min(size - 1, Math.max(0, i - 1)), z = Math.min(size - 1, Math.max(0, j - 1));
    const clay = clays.get(map.covers[z][x])!, k = j * n + i;
    let rgb = linear(clay.pigment);
    if (map.land.wooded[z][x]) rgb = rgb.map((c, m) => c + (wood[m] - c) * 0.5) as typeof rgb;
    position.set([coord(i), clay.level, coord(j)], 3 * k);
    color.set(rgb, 3 * k);
    glaze[k] = clay.glaze;
  }
  const index = new Uint32Array(6 * (n - 1) * (n - 1));
  let f = 0;
  for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) {
    const a = j * n + i, b = a + 1, c = a + n, d = c + 1;
    index.set([a, c, d, a, d, b], f);
    f += 6;
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(position, 3));
  geometry.setAttribute("color", new THREE.BufferAttribute(color, 3));
  geometry.setAttribute("_glaze", new THREE.BufferAttribute(glaze, 1));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.computeVertexNormals();
  const mesh = new THREE.Mesh(geometry);
  mesh.receiveShadow = true;
  return mesh;
}
