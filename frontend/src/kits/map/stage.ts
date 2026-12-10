// The map page's stage: the landform kit page's stage (its clay material, light rig, camera
// stops and instanced, culled kit pieces), imported read-only, with what a generated map adds:
// - town kit pieces, one instanced mesh per node and chunk, so the camera culls a town it
//   does not see;
// - joiner pieces built at run time, merged by chunk;
// - at the Field stop, a sheet of cover pigments in place of the ground pieces, the trees
//   thinned out and the small scatter left out.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { Distance } from "../../render3d/description.ts";
import { noise } from "../../render3d/field.ts";
import { TREES } from "../biomes/layout.ts";
import { MAP_HEIGHT, openKitStage, type Stop } from "../biomes/stage.ts";
import { CELLS, joinerLook, linear, sheetOf, type CoverClay, type Detail, type Sheet } from "./joiner.ts";
import type { Joint, Placement } from "./layout.ts";
import type { Piece } from "./town.ts";

/** The camera stops: the kit's Map, Mid and Close, and Field, the whole map. */
export const STOPS: readonly Stop[] = ["Field", "Map", "Mid", "Close"];
export type { Stop };
const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;
const detailOf = (level: Distance): Detail => level === "Island" ? "Map" : level;
/** A view drawn back further than this many tiles tall is the Field stop's. */
export const FIELD_FROM = 1.6 * MAP_HEIGHT;
/** At most this many trees stand at the Field stop; the seed thins out the rest. */
export const FIELD_TREES = 3500;
/** A snow wood seen from the Field stop: its sheet is tinted towards the conifers' green. */
const SNOW_WOOD = "#4E6B5C";
/** Side of a chunk of joiners or town pieces, in tiles: what the camera culls by. */
const CHUNK = 32;
const base = import.meta.env.BASE_URL;

/** What the stage draws: kit pieces, joints, town pieces and, for a map, its Field sheet. */
export interface MapScene {
  width: number;
  depth: number;
  ground: Placement[];
  joints: Joint[];
  scatter: Placement[];
  town: Piece[];
  /** A generated map's covers: the Field stop draws them as a sheet, with the trees thinned. */
  field?: { seed: number; covers: string[][]; wooded: boolean[][] };
}

export interface MapStageOptions {
  /** The folder of the kits' files under the base URL (the landform kit page loads its own GLB from it). */
  files: string;
  /** The town kit's name in that folder: its GLB is `<town>.glb`. */
  town: string;
  scene: MapScene;
  clays: readonly CoverClay[];
  stop: Stop;
  hour: number;
  focus: { x: number; z: number };
}

/** The trees kept at the Field stop: a share of every tree, drawn by the seed. */
export function fieldTrees(scatter: readonly Placement[], seed: number) {
  const trees = scatter.filter(piece => TREES.some(kind => piece.node.startsWith(kind + "_")));
  const keep = Math.min(1, FIELD_TREES / Math.max(1, trees.length));
  return trees.filter(piece => noise(Math.floor(piece.x * 7), Math.floor(piece.z * 13), seed ^ 0xf1e1) < keep);
}

export async function openMapStage(canvas: HTMLCanvasElement, options: MapStageOptions) {
  const { scene: drawn } = options;
  const [stage, townKit] = await Promise.all([
    openKitStage(canvas, { files: options.files, width: drawn.width, depth: drawn.depth, stop: options.stop,
      hour: options.hour, focus: options.focus, vast: true }),
    new GLTFLoader().loadAsync(base + options.files + options.town + ".glb").then(gltf => gltf.scene)]);
  const { scene, rig, clay, renderer } = stage;
  const clays = new Map(options.clays.map(clay => [clay.cover, clay]));

  // Landform kit pieces: the ground and the scatter, and the trees the Field stop keeps.
  const ground = stage.instances(drawn.ground, false, true);
  const scatter = stage.instances(drawn.scatter, true, true);
  const sparse = stage.instances(drawn.field ? fieldTrees(drawn.scatter, drawn.field.seed) : [], true, true);

  // Joiners, merged by chunk. A joiner's sheet is built once per key and stop, when first shown.
  const joiners = new THREE.Group();
  scene.add(joiners);
  const sheets = new Map<string, Sheet>();
  const sheet = (joint: Joint, detail: Detail) => {
    const key = `${joint.key}@${detail}`;
    let made = sheets.get(key);
    if (!made) sheets.set(key, made = sheetOf(joinerLook(joint.corners, joint.slant, CELLS[detail], clays, joint.key), CELLS[detail]));
    return made;
  };
  const chunks = new Map<string, Joint[]>();
  for (const joint of drawn.joints) {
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

  // Town pieces, one instanced mesh per node and chunk.
  const townRoot = new THREE.Group();
  scene.add(townRoot);
  const shape = (node: string, level: Distance) =>
    ((townKit.getObjectByName(node + suffix[level]) ?? townKit.getObjectByName(node)) as THREE.Mesh).geometry;
  const groups = new Map<string, Piece[]>();
  for (const piece of drawn.town) {
    const key = `${piece.node}#${Math.floor(piece.x / CHUNK)},${Math.floor(piece.z / CHUNK)}`;
    groups.set(key, [...groups.get(key) ?? [], piece]);
  }
  const matrix = new THREE.Matrix4(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  const townMeshes = [...groups].map(([key, pieces]) => {
    const node = key.split("#")[0];
    const mesh = new THREE.InstancedMesh(shape(node, rig.level), clay, pieces.length);
    pieces.forEach((piece, i) => mesh.setMatrixAt(i, matrix.compose(new THREE.Vector3(piece.x, piece.y, piece.z),
      turn.setFromAxisAngle(up, piece.turn * Math.PI / 180), one)));
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.computeBoundingSphere();
    townRoot.add(mesh);
    return { mesh, node };
  });

  // The Field sheet: one pigment, level and glaze in every tile's middle.
  const field = drawn.field ? fieldSheet(drawn.field, clays) : new THREE.Mesh();
  field.material = clay;
  scene.add(field);

  let shown: Distance | undefined, far: boolean | undefined;
  const update = () => {
    const fieldView = drawn.field !== undefined && rig.level === "Island" && rig.height > FIELD_FROM;
    if (fieldView !== far) {
      far = fieldView;
      ground.visible = joiners.visible = scatter.visible = !far;
      field.visible = sparse.visible = far;
      renderer.shadowMap.needsUpdate = true;
    }
    if (rig.level !== shown) {
      shown = rig.level;
      for (const show of joinerChunks) show(detailOf(shown));
      for (const { mesh, node } of townMeshes) { mesh.geometry = shape(node, shown); mesh.computeBoundingSphere(); }
      renderer.shadowMap.needsUpdate = true;
    }
  };
  // Before the first frame, and after every frame for a stop changed by the wheel.
  update();
  stage.onFrame(update);
  return { ...stage, sheets, isField: () => far === true, project: (x: number, z: number) => rig.project(x, 0, z) };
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
function fieldSheet(map: NonNullable<MapScene["field"]>, clays: ReadonlyMap<string, CoverClay>) {
  const size = map.covers.length, n = size + 2;
  const coord = (k: number) => k === 0 ? 0 : k === n - 1 ? size : k - 0.5;
  const wood = linear(SNOW_WOOD);
  const position = new Float32Array(3 * n * n), color = new Float32Array(3 * n * n), glaze = new Float32Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = Math.min(size - 1, Math.max(0, i - 1)), z = Math.min(size - 1, Math.max(0, j - 1));
    const clay = clays.get(map.covers[z][x])!, k = j * n + i;
    let rgb = linear(clay.pigment);
    if (map.wooded[z][x]) rgb = rgb.map((c, m) => c + (wood[m] - c) * 0.5) as typeof rgb;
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
