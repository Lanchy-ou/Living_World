import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { Distance } from "../../render3d/description.ts";
import { YAW } from "../../render3d/field.ts";
import { figureMaterial } from "../../render3d/material.ts";
import { openStage } from "../../render3d/stage.ts";
import type { ReplayStore } from "../../replay/store.ts";
import type { ReplayBundle } from "../../replay/types.ts";
import type { KitSet } from "./sets.ts";

/** `height` (tiles) overrides the stop's frame, to judge a sculpt from nearer or to fit a
 * scene; `piece` centres the view on one piece of the sheet, and `at` on a point of the first
 * piece, in tiles on the catalogue's axes (x right, y away from the front). */
export interface View { files: string; level: Distance; hour: number; height?: number; piece?: number; at?: [number, number] }
const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;
const base = import.meta.env.BASE_URL;
const load = async (path: string) => (await new GLTFLoader().loadAsync(base + path)).scene;

/** A plain field of grass, 40 x 32 tiles, with the sea around it: the kit's own ground. */
export const FIELD = { width: 40, height: 32, margin: 3 };
export const fieldRows = () => Array.from({ length: FIELD.height + 2 * FIELD.margin }, (_, j) =>
  j < FIELD.margin || j >= FIELD.height + FIELD.margin ? "~".repeat(FIELD.width + 2 * FIELD.margin)
    : "~".repeat(FIELD.margin) + ",".repeat(FIELD.width) + "~".repeat(FIELD.margin));
const CENTRE = { x: FIELD.margin + FIELD.width / 2, z: FIELD.margin + FIELD.height / 2 };
const right = { x: Math.cos(YAW), z: -Math.sin(YAW) };

/**
 * Open the production Watch stage (its clay material, light rig, camera stops and lens) on
 * a plain field and stand one sheet of the town kit on it. The kit is drawn here and nowhere
 * else: no production module loads `town.glb` (asset-expansion-plan-v0.1 §2.5).
 */
export async function openKit(canvas: HTMLCanvasElement, overlay: HTMLElement, set: KitSet, view: View) {
  // The clock starts at the requested hour, so tick 0 is the time of day on show.
  const clock = { tick_minutes: 10, start_hour: view.hour, day_start_hour: 6, day_end_hour: 20 };
  const frame = { tick: 0, residents: [], corpses: [], ground_fruit: [], ground_canteen: null, fruit_trees: [] };
  const bundle = { map: { rows: fieldRows() }, clock, frames: [frame] } as unknown as ReplayBundle;
  const state = { bundle, currentTick: 0, playing: false, speed: 1, selectedResidentId: null };
  const store = { getState: () => state, subscribe: () => () => {} } as unknown as ReplayStore;
  const wording = { fruit: String, canteen: String, stock: (_: string, stock: number) => String(stock) };
  const [stage, town, residents] = await Promise.all([
    openStage(canvas, overlay, store, bundle, new AbortController().signal, wording),
    load(view.files + "town.glb"), load("clay/residents.glb")]);
  if (!stage) throw new Error("the stage did not open");
  const { rig, scene, clay } = stage;
  // The field is plain: the island's own scatter is not drawn around the kit.
  scene.traverse(node => { if (node instanceof THREE.InstancedMesh) node.visible = false; });

  const figure = figureMaterial(clay);
  const root = new THREE.Group();
  scene.add(root);
  /** Every mesh that follows the camera stop, with the name of its sculpt. */
  const levelled: { mesh: THREE.Mesh; name: string }[] = [];
  const shape = (name: string) => (town.getObjectByName(name) as THREE.Mesh | undefined)?.geometry;
  function clayMesh(name: string) {
    const mesh = new THREE.Mesh(shape(name)!, clay);
    mesh.castShadow = mesh.receiveShadow = true;
    levelled.push({ mesh, name });
    return mesh;
  }
  /** A standing resident of residents.glb, turned by `turn` degrees from facing the front. */
  function resident(asset: string, turn = 0) {
    const model = residents.getObjectByName(asset)!.clone(true);
    model.traverse(node => {
      if (node.name.endsWith("-canteen")) node.visible = false;
      if (!(node instanceof THREE.Mesh) || node.name.endsWith("-face")) return;
      node.castShadow = node.receiveShadow = true;
      node.material = figure;
    });
    model.rotation.y = turn * Math.PI / 180;
    return model;
  }
  /** The corners of a piece's box in the world, measured in the piece's own frame. */
  function corners(ground: THREE.Group) {
    ground.updateWorldMatrix(true, true);
    const local = new THREE.Box3(), inverse = ground.matrixWorld.clone().invert(), part = new THREE.Box3();
    ground.traverse(node => {
      if (!(node instanceof THREE.Mesh) || !node.visible) return;
      node.geometry.computeBoundingBox();
      local.union(part.copy(node.geometry.boundingBox!).applyMatrix4(inverse.clone().multiply(node.matrixWorld)));
    });
    const { min, max } = local;
    return [min.x, max.x].flatMap(x => [min.y, max.y].flatMap(y => [min.z, max.z].map(z =>
      new THREE.Vector3(x, y, z).applyMatrix4(ground.matrixWorld))));
  }

  // The pieces stand in one line across the screen. Each keeps the tile grid's own
  // directions, as it would in a town, so the camera sees its front and one side.
  const grounds: THREE.Group[] = [], spans: [number, number][] = [];
  for (const piece of set.pieces) {
    const ground = new THREE.Group();
    root.add(ground);
    switch (piece.kind) {
      case "piece": ground.add(clayMesh(piece.node)); break;
      case "resident": ground.add(resident(piece.resident)); break;
      case "house":
        ground.add(clayMesh(piece.node));
        piece.atDoor.forEach((asset, i) => {
          // The doorway's node sits on the threshold and looks out of the house.
          const door = town.getObjectByName(`${piece.node}_door_${i}`)!, body = resident(asset);
          body.position.copy(door.position).add(new THREE.Vector3(0, 0, 0.3).applyQuaternion(door.quaternion));
          body.quaternion.copy(door.quaternion);
          ground.add(body);
        });
        break;
      case "assembly":
        // The catalogue's axes are Blender's: its y runs away from the camera, its z up.
        for (const [node, x, y, z, turn] of piece.modules) {
          const mesh = clayMesh(node);
          mesh.position.set(x, z, -y);
          mesh.rotation.y = turn * Math.PI / 180;
          ground.add(mesh);
        }
        for (const { asset, x, y, z, turn } of piece.residents) {
          const body = resident(asset, turn);
          body.position.set(x, z, -y);
          ground.add(body);
        }
        break;
    }
    // How far the piece reaches along the line, to either side of its origin.
    const reach = corners(ground).map(corner => corner.x * right.x + corner.z * right.z);
    grounds.push(ground);
    spans.push([Math.min(...reach), Math.max(...reach)]);
  }
  const gap = 0.45, total = spans.reduce((sum, [low, high]) => sum + high - low, 0) + gap * (spans.length - 1);
  let along = -total / 2;
  const bounds: THREE.Vector3[][] = [], places: { x: number; z: number }[] = [];
  grounds.forEach((ground, i) => {
    const at = along - spans[i][0];
    along += spans[i][1] - spans[i][0] + gap;
    ground.position.set(CENTRE.x + right.x * at, 0, CENTRE.z + right.z * at);
    bounds.push(corners(ground));
    // A piece is looked at around the middle of its box, not its origin.
    const middle = bounds[i].reduce((sum, corner) => sum.add(corner), new THREE.Vector3()).divideScalar(8);
    places.push({ x: middle.x, z: middle.z });
  });

  let shown: Distance | undefined;
  stage.onFrame(() => {
    if (rig.level === shown) return;
    shown = rig.level;
    for (const { mesh, name } of levelled) mesh.geometry = shape(name + suffix[shown]) ?? shape(name)!;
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
    // Room for the cast shadow and a little ground around the piece.
    const pad = 0.16 * rig.pxPerTile;
    return { left: Math.min(...xs) - pad, top: Math.min(...ys) - pad, right: Math.max(...xs) + 1.6 * pad,
      bottom: Math.max(...ys) + pad };
  }
  return { stage, box };
}
