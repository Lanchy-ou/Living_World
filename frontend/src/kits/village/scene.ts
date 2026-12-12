import * as THREE from "three";
import type { Distance } from "../../render3d/description.ts";
import { YAW } from "../../render3d/field.ts";
import { figureMaterial } from "../../render3d/material.ts";
import { openStage } from "../../render3d/stage.ts";
import type { ReplayStore } from "../../replay/store.ts";
import type { ReplayBundle } from "../../replay/types.ts";
import { groundOf, riverCovers } from "./ground.ts";
import type { LandCatalogue } from "./rows.ts";
import { floatLine, type KitSet, type Placed } from "./sets.ts";

/** `height` (tiles) overrides the stop's frame; `piece` centres the view on one piece of the
 * sheet, and `at` on a point of the first piece, in tiles on the catalogue's axes. */
export interface View { level: Distance; hour: number; height?: number; piece?: number; at?: [number, number] }
/** The loaded files: the village kit, the round 1 town kit, the landform kit and the residents. */
export interface Scenes { village: THREE.Group; town: THREE.Group; land: THREE.Group; residents: THREE.Group }
const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;

/** A field of 40 x 32 tiles with water around it, as on the town kit's page. */
export const FIELD = { width: 40, height: 32, margin: 3 };
const fieldRows = () => Array.from({ length: FIELD.height + 2 * FIELD.margin }, (_, j) =>
  j < FIELD.margin || j >= FIELD.height + FIELD.margin ? "~".repeat(FIELD.width + 2 * FIELD.margin)
    : "~".repeat(FIELD.margin) + ",".repeat(FIELD.width) + "~".repeat(FIELD.margin));
const SIZE = { x: FIELD.width + 2 * FIELD.margin, z: FIELD.height + 2 * FIELD.margin };
const CENTRE = { x: SIZE.x / 2, z: SIZE.z / 2 };
const right = { x: Math.cos(YAW), z: -Math.sin(YAW) };
/** Ground pieces are drawn in chunks of this many tiles a side, so the camera culls what it does not see. */
const CHUNK = 8;
/** The seed the ground's variants are drawn by. */
const GROUND_SEED = 5;

/**
 * Open the production Watch stage (its clay material, light rig, camera stops and lens) and
 * stand one sheet of the village kit on ground of the landform kit. The Watch field is not
 * drawn: the landform kit's covers take its place, so a crossing stands on river water and
 * bank as it would on a generated map. The kits are drawn here and nowhere else.
 */
export async function openVillage(canvas: HTMLCanvasElement, overlay: HTMLElement, set: KitSet, view: View, scenes: Scenes,
  land: LandCatalogue) {
  const clock = { tick_minutes: 10, start_hour: view.hour, day_start_hour: 6, day_end_hour: 20 };
  const frame = { tick: 0, residents: [], corpses: [], ground_fruit: [], ground_canteen: null, fruit_trees: [] };
  const bundle = { map: { rows: fieldRows() }, clock, frames: [frame] } as unknown as ReplayBundle;
  const state = { bundle, currentTick: 0, playing: false, speed: 1, selectedResidentId: null };
  const store = { getState: () => state, subscribe: () => () => {} } as unknown as ReplayStore;
  const wording = { fruit: String, canteen: String, stock: (_: string, stock: number) => String(stock) };
  const stage = await openStage(canvas, overlay, store, bundle, new AbortController().signal, wording);
  if (!stage) throw new Error("the stage did not open");
  const { rig, scene, clay } = stage;
  // The Watch field, its water and the island's scatter are not drawn: the kit brings its ground.
  scene.traverse(node => { if (node instanceof THREE.Mesh) node.visible = false; });

  const figure = figureMaterial(clay);
  const root = new THREE.Group();
  scene.add(root);
  /** Every mesh that follows the camera stop, with the file and the name of its sculpt. */
  const levelled: { mesh: THREE.Mesh; from: THREE.Group; name: string }[] = [];
  const shape = (from: THREE.Group, name: string) => (from.getObjectByName(name) as THREE.Mesh | undefined)?.geometry;
  function clayMesh(from: THREE.Group, name: string) {
    const geometry = shape(from, name);
    if (!geometry) throw new Error(`no mesh ${name}`);
    const mesh = new THREE.Mesh(geometry, clay);
    mesh.castShadow = mesh.receiveShadow = true;
    levelled.push({ mesh, from, name });
    return mesh;
  }
  /** A standing resident of residents.glb, turned by `turn` degrees from facing the front. */
  function resident(asset: string, turn = 0) {
    const model = scenes.residents.getObjectByName(asset)!.clone(true);
    model.traverse(node => {
      if (node.name.endsWith("-canteen")) node.visible = false;
      if (!(node instanceof THREE.Mesh) || node.name.endsWith("-face")) return;
      node.castShadow = node.receiveShadow = true;
      node.material = figure;
    });
    model.rotation.y = turn * Math.PI / 180;
    return model;
  }
  function placed({ kit, node, x, y, z, turn }: Placed) {
    const mesh = clayMesh(kit === "town" ? scenes.town : scenes.village, node);
    // The catalogue's axes are Blender's: its y runs away from the camera, its z up.
    mesh.position.set(x, z, -y);
    mesh.rotation.y = turn * Math.PI / 180;
    return mesh;
  }
  /** The two new street pieces repeat across the waterline. Each node has one draw
   * batch per board, including the two sections of the joined pier. */
  function fillBoard(ground: THREE.Group, pieces: Placed[]) {
    const batches = new Map<string, Placed[]>();
    for (const item of pieces) {
      if (floatLine(item.node)) {
        if (!batches.has(item.node)) batches.set(item.node, []);
        batches.get(item.node)!.push(item);
      } else ground.add(placed(item));
    }
    for (const [name, items] of batches) {
      const from = scenes.village;
      const mesh = new THREE.InstancedMesh(shape(from, name)!, clay, items.length);
      mesh.name = name;
      mesh.castShadow = mesh.receiveShadow = true;
      items.forEach(({ x, y, z, turn }, i) => {
        mesh.setMatrixAt(i, new THREE.Matrix4().makeRotationY(turn * Math.PI / 180).setPosition(x, z, -y));
      });
      levelled.push({ mesh, from, name });
      ground.add(mesh);
    }
  }
  /** The corners of a piece's box in the world, measured in the piece's own frame. */
  function corners(ground: THREE.Group) {
    ground.updateWorldMatrix(true, true);
    const local = new THREE.Box3(), inverse = ground.matrixWorld.clone().invert(), part = new THREE.Box3();
    ground.traverse(node => {
      if (!(node instanceof THREE.Mesh) || !node.visible) return;
      const bounds = node instanceof THREE.InstancedMesh ? node : node.geometry;
      bounds.computeBoundingBox();
      local.union(part.copy(bounds.boundingBox!).applyMatrix4(inverse.clone().multiply(node.matrixWorld)));
    });
    const { min, max } = local;
    return [min.x, max.x].flatMap(x => [min.y, max.y].flatMap(y => [min.z, max.z].map(z =>
      new THREE.Vector3(x, y, z).applyMatrix4(ground.matrixWorld))));
  }

  // The pieces stand in one line across the screen, each on whole tiles, so river water
  // under a crossing lies on the ground's tiles.
  const grounds: THREE.Group[] = [], spans: [number, number][] = [];
  for (const piece of set.pieces) {
    const ground = new THREE.Group();
    root.add(ground);
    switch (piece.kind) {
      case "piece": ground.add(clayMesh(scenes.village, piece.node)); break;
      case "resident": ground.add(resident(piece.resident)); break;
      case "house":
        ground.add(clayMesh(scenes.village, piece.node));
        piece.atDoor.forEach((asset, i) => {
          // The doorway's node sits on the threshold and looks out of the building.
          const door = scenes.village.getObjectByName(`${piece.node}_door_${i}`)!, body = resident(asset);
          body.position.copy(door.position).add(new THREE.Vector3(0, 0, 0.3).applyQuaternion(door.quaternion));
          body.quaternion.copy(door.quaternion);
          ground.add(body);
        });
        break;
      case "board":
        fillBoard(ground, piece.board.pieces);
        for (const { asset, x, y, z, turn } of piece.board.residents) {
          const body = resident(asset, turn);
          body.position.set(x, z, -y);
          ground.add(body);
        }
        break;
    }
    const reach = corners(ground).map(corner => corner.x * right.x + corner.z * right.z);
    grounds.push(ground);
    spans.push([Math.min(...reach), Math.max(...reach)]);
  }
  const gap = 0.9, total = spans.reduce((sum, [low, high]) => sum + high - low, 0) + gap * (spans.length - 1);
  let along = -total / 2;
  const bounds: THREE.Vector3[][] = [], places: { x: number; z: number }[] = [];
  const wet = new Set<string>();
  grounds.forEach((ground, i) => {
    const at = along - spans[i][0];
    along += spans[i][1] - spans[i][0] + gap;
    const x = Math.round(CENTRE.x + right.x * at), z = Math.round(CENTRE.z + right.z * at);
    ground.position.set(x, 0, z);
    bounds.push(corners(ground));
    const middle = bounds[i].reduce((sum, corner) => sum.add(corner), new THREE.Vector3()).divideScalar(8);
    places.push({ x: middle.x, z: middle.z });
    const piece = set.pieces[i];
    if (piece.kind !== "board") return;
    // A local tile (u, v) lies on world tile (x + u, z - v - 1).
    for (const [x0, y0, x1, y1] of piece.board.water) {
      for (let u = x0; u < x1; u++) for (let v = y0; v < y1; v++) wet.add(`${x + u},${z - v - 1}`);
    }
  });

  // The ground: water round the field, as on the town kit's page, and the sets' rivers.
  const margin = (x: number, z: number) => x < FIELD.margin || z < FIELD.margin || x >= SIZE.x - FIELD.margin || z >= SIZE.z - FIELD.margin;
  const covers = riverCovers(SIZE.x, SIZE.z, (x, z) => margin(x, z) || wet.has(`${x},${z}`));
  const chunks = new Map<string, { node: string; matrices: THREE.Matrix4[] }>();
  const up = new THREE.Vector3(0, 1, 0);
  for (const piece of groundOf(covers, GROUND_SEED, land)) {
    const key = `${Math.floor(piece.x / CHUNK)},${Math.floor(piece.z / CHUNK)},${piece.node}`;
    if (!chunks.has(key)) chunks.set(key, { node: piece.node, matrices: [] });
    chunks.get(key)!.matrices.push(new THREE.Matrix4().compose(new THREE.Vector3(piece.x, 0, piece.z),
      new THREE.Quaternion().setFromAxisAngle(up, -piece.quarters * Math.PI / 2), new THREE.Vector3(1, 1, 1)));
  }
  const tiles: { mesh: THREE.InstancedMesh; node: string }[] = [];
  for (const { node, matrices } of chunks.values()) {
    const mesh = new THREE.InstancedMesh(shape(scenes.land, node)!, clay, matrices.length);
    matrices.forEach((matrix, i) => mesh.setMatrixAt(i, matrix));
    mesh.receiveShadow = true;
    mesh.computeBoundingSphere();
    tiles.push({ mesh, node });
    root.add(mesh);
  }

  let shown: Distance | undefined;
  stage.onFrame(() => {
    if (rig.level === shown) return;
    shown = rig.level;
    for (const { mesh, from, name } of levelled) {
      mesh.geometry = shape(from, name + suffix[shown]) ?? shape(from, name)!;
      if (mesh instanceof THREE.InstancedMesh) mesh.computeBoundingSphere();
    }
    for (const { mesh, node } of tiles) {
      mesh.geometry = shape(scenes.land, node + suffix[shown]) ?? shape(scenes.land, node)!;
      mesh.computeBoundingSphere();
    }
    stage.invalidateShadows();
  });
  rig.stop(view.level);
  if (view.height) {
    rig.height = view.height;
    rig.resize(canvas.clientWidth, canvas.clientHeight);
  }
  if (view.level !== "Island") {
    rig.followId = "kit";
    const origin = grounds[0].position;
    rig.follow("kit", view.at ? { x: origin.x + view.at[0], z: origin.z - view.at[1] }
      : view.piece === undefined ? CENTRE : places[view.piece]);
  }

  /** The box of the sheet, or of one of its pieces, on the stage in CSS pixels, for a capture to crop to. */
  function box(index?: number) {
    const xs: number[] = [], ys: number[] = [];
    for (const corner of index === undefined ? bounds.flat() : bounds[index]) {
      const at = rig.project(corner.x, corner.y, corner.z);
      xs.push(at.x); ys.push(at.y);
    }
    const pad = 0.16 * rig.pxPerTile;
    return { left: Math.min(...xs) - pad, top: Math.min(...ys) - pad, right: Math.max(...xs) + 1.6 * pad,
      bottom: Math.max(...ys) + pad };
  }
  return { stage, box, covers };
}
