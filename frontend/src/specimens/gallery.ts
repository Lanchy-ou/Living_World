import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { Distance } from "../render3d/description.ts";
import { YAW } from "../render3d/field.ts";
import { figureMaterial } from "../render3d/material.ts";
import { openStage } from "../render3d/stage.ts";
import type { ReplayStore } from "../replay/store.ts";
import type { ReplayBundle } from "../replay/types.ts";
import { layPlot } from "./plot.ts";
import type { SpecimenSet } from "./sets.ts";

/** `Detail` is a gallery-only enlargement for judging a sculpt; Watch has no such stop. */
export interface View { level: Distance | "Detail"; hour: number; piece?: number }
/** Height of the Detail frame in tiles. */
const DETAIL = { item: 1.44, deposit: 2.6, pose: 1.9 };
const suffix = { Island: "_map", Mid: "_mid", Close: "" } as const;
const base = import.meta.env.BASE_URL;
/** A GLB by its path from the base: `clay/` (public) or `specimens/clay/` (dev server only). */
const load = async (path: string) => (await new GLTFLoader().loadAsync(base + path)).scene;

/**
 * Open the production Watch stage (its clay material, light rig, camera stops and lens) on
 * a plain plot and stand one set of library specimens on it. The library is drawn here and
 * nowhere else: the Watch scene never loads `library.glb` (asset-library-plan-v0.1 §2.1).
 */
export async function openGallery(canvas: HTMLCanvasElement, overlay: HTMLElement, set: SpecimenSet,
  island: readonly string[], view: View) {
  const plot = layPlot(set, island);
  // The clock starts at the requested hour, so tick 0 is the time of day on show.
  const clock = { tick_minutes: 10, start_hour: view.hour, day_start_hour: 6, day_end_hour: 20 };
  const frame = { tick: 0, residents: [], corpses: [], ground_fruit: [], ground_canteen: null,
    fruit_trees: plot.trees.map((position, i) => ({ id: "tree_" + i, position, stock: 5 })) };
  const bundle = { map: { rows: plot.rows }, clock, frames: [frame] } as unknown as ReplayBundle;
  const state = { bundle, currentTick: 0, playing: false, speed: 1, selectedResidentId: null };
  const store = { getState: () => state, subscribe: () => () => {} } as unknown as ReplayStore;
  const wording = { fruit: String, canteen: String, stock: (_: string, stock: number) => String(stock) };
  const posing = set.pieces.some(piece => piece.kind === "posed");
  const [stage, library, residents, poses] = await Promise.all([
    openStage(canvas, overlay, store, bundle, new AbortController().signal, wording),
    load("specimens/clay/library.glb"), load("clay/residents.glb"),
    posing ? load("specimens/clay/poses.glb") : undefined]);
  if (!stage) throw new Error("the stage did not open");
  const { rig, scene, clay } = stage;
  // The plot is plain: the island's own scatter is not drawn around the specimens.
  scene.traverse(node => { if (node instanceof THREE.InstancedMesh) node.visible = false; });

  const figure = figureMaterial(clay);
  const root = new THREE.Group();
  scene.add(root);
  /** Every mesh that follows the camera stop, with the name of its sculpt and its source. */
  const levelled: { mesh: THREE.Mesh; name: string; shape(name: string): THREE.BufferGeometry | undefined }[] = [];
  const ofLibrary = (name: string) => (library.getObjectByName(name) as THREE.Mesh | undefined)?.geometry;
  // The stage answers for a prop name with that prop's geometry at the level asked.
  const ofProps = (name: string) => stage.specimen(name);
  const propLevels = new Set(["rock_a", "rock_b", "rock_c", "pebble", "tuft", "tuft_flower_w", "tuft_flower_y",
    "moss_clump", "coast_shell", "coast_wood"]);
  function clayMesh(name: string, source: "library" | "props") {
    const shape = source === "library" ? ofLibrary : (wanted: string) =>
      wanted === name || wanted.endsWith("_map") || propLevels.has(name) ? ofProps(wanted) : undefined;
    const mesh = new THREE.Mesh(shape(name)!, clay);
    mesh.castShadow = mesh.receiveShadow = true;
    levelled.push({ mesh, name, shape });
    return mesh;
  }
  /** A standing resident of residents.glb, or a posed one of poses.glb with its flask shown. */
  function resident(asset: string, turn: number, from: THREE.Object3D = residents) {
    const model = from.getObjectByName(asset)!.clone(true);
    model.traverse(node => {
      if (node.name.endsWith("-canteen") && from === residents) node.visible = false;
      if (!(node instanceof THREE.Mesh) || node.name.endsWith("-face")) return;
      node.castShadow = node.receiveShadow = true;
      node.material = figure;
      if (node.name.startsWith("neutral") && node.name.endsWith("-shirt")) {
        node.material = figureMaterial(clay);
        node.material.color.set("#7a5a9c");
      }
    });
    // The ground group already faces the map camera.
    model.rotation.y = turn * Math.PI / 180;
    return model;
  }
  const copy = (from: THREE.Object3D, to: THREE.Object3D) => {
    to.position.copy(from.position); to.quaternion.copy(from.quaternion); to.scale.copy(from.scale);
  };
  /** Held items, each with the figure's own meshes and the hand anchor it hangs from. */
  const carried: { label: string; item: THREE.Mesh; clay: THREE.Mesh[]; hand: THREE.Object3D }[] = [];
  const clayOf = (body: THREE.Object3D) => {
    const meshes: THREE.Mesh[] = [];
    body.traverse(node => {
      if (node instanceof THREE.Mesh && node.visible && !node.name.endsWith("-face")) meshes.push(node);
    });
    return meshes;
  };
  /**
   * The corners of a piece's box in the world. The box is measured in the piece's own
   * frame, which is turned to the camera, so its projection stays tight.
   */
  function corners(ground: THREE.Group, fixed?: THREE.Box3) {
    ground.updateWorldMatrix(true, true);
    const local = fixed ?? new THREE.Box3(), inverse = ground.matrixWorld.clone().invert(), part = new THREE.Box3();
    if (!fixed) ground.traverse(node => {
      if (!(node instanceof THREE.Mesh) || !node.visible) return;
      node.geometry.computeBoundingBox();
      local.union(part.copy(node.geometry.boundingBox!).applyMatrix4(inverse.clone().multiply(node.matrixWorld)));
    });
    const { min, max } = local;
    return [min.x, max.x].flatMap(x => [min.y, max.y].flatMap(y => [min.z, max.z].map(z =>
      new THREE.Vector3(x, y, z).applyMatrix4(ground.matrixWorld))));
  }
  /** Box corners of each standing piece, in the order of the plot. */
  const bounds: THREE.Vector3[][] = [];
  for (const { piece, x, z } of plot.standing) {
    const ground = new THREE.Group();
    ground.position.set(x, 0, z);
    // A specimen faces the map camera as it was sculpted.
    ground.rotation.y = YAW;
    root.add(ground);
    switch (piece.kind) {
      case "specimen": ground.add(clayMesh(piece.node, "library")); break;
      case "prop": ground.add(clayMesh(piece.name, "props")); break;
      case "pile":
        for (const slot of library.getObjectByName(piece.node)!.children) {
          const mesh = clayMesh(piece.mesh, "library");
          copy(slot, mesh);
          ground.add(mesh);
        }
        break;
      case "carried": {
        const body = resident(piece.resident, piece.turn);
        const item = clayMesh(piece.mesh, "library"), hand = body.getObjectByName(piece.resident + "-apples-hand")!;
        copy(library.getObjectByName(piece.node)!, item);
        carried.push({ label: piece.label, item, clay: clayOf(body), hand });
        hand.add(item);
        ground.add(body);
        break;
      }
      case "shelter": {
        ground.add(clayMesh(piece.node, "library"));
        const slots = piece.sleepers.map((_, i) =>
          library.getObjectByName(`${piece.slots}_${piece.sleepers.length}_slot_${i}`)!);
        piece.sleepers.forEach((asset, i) => {
          // Lying as in the Watch scene: on the back, the body's length centred on the slot.
          const body = resident(asset, 0), bed = new THREE.Group();
          const size = new THREE.Box3().setFromObject(body);
          body.rotation.x = -Math.PI / 2;
          body.position.set(0, -size.min.z, size.max.y / 2);
          copy(slots[i], bed);
          bed.add(body);
          ground.add(bed);
        });
        break;
      }
      case "posed": {
        const body = resident(piece.node, piece.turn, poses), clay = clayOf(body);
        for (const hold of piece.holds) {
          const item = clayMesh(hold.mesh, "library"), at = body.getObjectByName(hold.node)!;
          at.add(item);
          carried.push({ label: `${piece.label}: ${hold.mesh}`, item, clay, hand: at.parent! });
        }
        ground.add(body);
        if (piece.target) {
          // What the verb is done to stands in front of the figure, where it faces.
          const target = clayMesh(piece.target.node, "library"), turn = piece.turn * Math.PI / 180;
          target.position.set(Math.sin(turn) * piece.target.reach, 0, Math.cos(turn) * piece.target.reach);
          body.position.set(-target.position.x / 2, 0, -target.position.z / 2);
          target.position.multiplyScalar(0.5);
          ground.add(target);
        }
        break;
      }
      case "resident": ground.add(resident(piece.resident, 0)); break;
      // The stage planted the fruit tree on this tile.
      case "tree": break;
    }
    bounds.push(corners(ground, piece.kind === "tree"
      ? new THREE.Box3(new THREE.Vector3(-0.75, 0, -0.6), new THREE.Vector3(0.75, 1.75, 0.6)) : undefined));
  }

  let shown: Distance | undefined;
  stage.onFrame(() => {
    if (rig.level === shown) return;
    shown = rig.level;
    for (const { mesh, name, shape } of levelled) mesh.geometry = shape(name + suffix[shown]) ?? shape(name)!;
    stage.invalidateShadows();
  });
  const focus = view.piece === undefined ? plot.centre : plot.standing[view.piece];
  rig.stop(view.level === "Detail" ? "Close" : view.level);
  if (view.level === "Detail") {
    rig.height = set.id.startsWith("item") || set.id.startsWith("pair") ? DETAIL.item
      : set.id.startsWith("poses") ? DETAIL.pose : DETAIL.deposit;
    rig.resize(canvas.clientWidth, canvas.clientHeight);
  }
  if (view.level !== "Island") {
    rig.followId = "plot";
    rig.follow("plot", focus);
  }

  /** The box of the plot, or of one of its pieces, on the stage in CSS pixels, for a capture to crop to. */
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

  /**
   * How far a held item is inside the figure that holds it. A point is inside when the
   * figure's clay encloses it in all six axis directions. A gripped item has a few such
   * points in the hand: `reach` is how far, in tiles, the farthest of them lies from the
   * hand anchor (which is between the hands where both hold one thing). `head` counts the
   * points inside the head and hair alone: an item must not cross the face.
   */
  function crossings() {
    scene.updateMatrixWorld(true);
    const ray = new THREE.Raycaster(), at = new THREE.Vector3();
    const axes = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].map(v => new THREE.Vector3(...v));
    const solid = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
    const twin = (mesh: THREE.Mesh) => {
      const made = new THREE.Mesh(mesh.geometry, solid);
      made.matrixWorld.copy(mesh.matrixWorld);
      return made;
    };
    const within = (shell: THREE.Mesh[]) =>
      axes.every(axis => { ray.set(at, axis); return ray.intersectObjects(shell, false).length > 0; });
    return carried.map(({ label, item, clay, hand }) => {
      const shell = clay.map(twin);
      // A posed figure's head is a mesh of its own; a standing figure's is part of its clay.
      const skull = clay.filter(mesh => /-(head-clay|curls)$/.test(mesh.name)).map(twin);
      const points = item.geometry.getAttribute("position"), palm = hand.getWorldPosition(new THREE.Vector3());
      let inside = 0, head = 0, reach = 0;
      for (let i = 0; i < points.count; i++) {
        at.fromBufferAttribute(points, i).applyMatrix4(item.matrixWorld);
        if (!within(shell)) continue;
        inside++;
        reach = Math.max(reach, at.distanceTo(palm));
        if (skull.length && within(skull)) head++;
      }
      return { label, points: points.count, inside, head, reach: Math.round(reach * 1000) / 1000 };
    });
  }
  return { stage, plot, box, crossings };
}
