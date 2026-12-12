import * as THREE from "three";
import type { DisplayFrame } from "../replay/types.ts";
import { describeFrame } from "./description.ts";
import { YAW, type TerrainField } from "./field.ts";
import type { MapCamera } from "./camera.ts";
import { CASTERS, makePropBatches } from "./instances.ts";

type Frame = ReturnType<typeof describeFrame>;
type Label = { node: HTMLSpanElement; anchor: THREE.Vector3; size?: { width: number; height: number } };
/** Wording of the quantity badges. The numbers are the recorded quantities. */
export interface QuantityLabels {
  fruit(quantity: number): string;
  canteen(servings: number): string;
  stock(treeId: string, stock: number): string;
}
export interface ScreenBox { left: number; top: number; right: number; bottom: number }
/** Asset level: the sculpt, its `_mid` copy for Mid, or its `_map` copy for Island. */
type Level = "" | "_mid" | "_map";
const levels = { Island: "_map", Mid: "_mid", Close: "" } as const;
/**
 * The layer of the scatter's shadow casters: the sun's shadow camera sees it, the map
 * camera does not. A scatter piece casts its shadow from its `_map` copy at every stop: a
 * shadow is soft, and the shadow pass is drawn again whenever a figure moves, so it would
 * otherwise cost as much as the scatter itself.
 */
export { CASTERS };
const cos = Math.cos(YAW), sin = Math.sin(YAW);

export function disposeLibrary(library: THREE.Object3D) {
  const geometries = new Set<THREE.BufferGeometry>(), materials = new Set<THREE.Material>();
  library.traverse(node => {
    if (node instanceof THREE.Mesh) {
      geometries.add(node.geometry);
      for (const material of [node.material].flat()) materials.add(material);
    }
  });
  geometries.forEach(g => g.dispose());
  materials.forEach(m => {
    // A figure's face paint is a texture of the file.
    (m as THREE.MeshStandardMaterial).map?.dispose();
    m.dispose();
  });
}

/**
 * The island's props: landmarks, fruit trees and ground items from `library` (props.glb)
 * and the scatter from `kit` (island.glb, pieces of the landform kit).
 */
export function makeProps(library: THREE.Group, kit: THREE.Group, field: TerrainField, first: DisplayFrame,
  clay: THREE.Material, overlay: HTMLElement, wording: QuantityLabels, instancing = false) {
  const root = new THREE.Group();
  const models = makePropBatches(root, instancing);
  const specimen = (name: string) => library.getObjectByName(name) as THREE.Mesh;
  const piece = (name: string) => kit.getObjectByName(name) as THREE.Mesh;
  let level: Level = "_map";
  // A piece without a copy at a level (the canteen, a landmark at Mid) is drawn in full.
  const shape = (name: string, at: Level) => (specimen(name + at) ?? specimen(name)).geometry;
  const scatterShape = (name: string, at: Level) => (piece(name + at) ?? piece(name)).geometry;
  // The apples on a tree are numbered nodes that share the apple's levels.
  const dress = (model: THREE.Object3D) => model.traverse(node => {
    if (node instanceof THREE.Mesh) node.geometry = shape(node.name.replace(/_\d$/, ""), level);
  });
  const placed = new Set<THREE.Object3D>();
  function place(name: string, x: number, z: number, scale = 1) {
    const model = specimen(name).clone(true);
    model.traverse(node => {
      if (node instanceof THREE.Mesh) {
        node.material = clay;
        node.castShadow = node.receiveShadow = true;
      }
    });
    dress(model);
    placed.add(model);
    model.position.set(x, field.sample(x, z).y, z);
    model.scale.setScalar(scale);
    models.source.add(model);
    return model;
  }
  function label(x: number, y: number, z: number): Label {
    const node = document.createElement("span");
    node.className = "clay-quantity";
    overlay.append(node);
    return { node, anchor: new THREE.Vector3(x, y, z) };
  }
  const trees = first.fruit_trees.map(({position}) => {
    const x = position.x + 0.5, z = position.y + 0.5;
    const model = place("tree_fruit", x, z);
    return { apples: Array.from({length: 8}, (_, i) => model.getObjectByName("apple_" + i)!),
      badge: label(x, 1.68, z) };
  });
  for (const {symbol, centre} of field.landmarks) {
    if (symbol === "F") continue;
    // Keep the front edge free for the landmark stand point on a one-tile feature.
    const model = place(symbol === "C" ? "cave" : "spring", centre.x, centre.z - 0.12,
      symbol === "C" ? 0.64 : 0.78);
    model.rotation.y = 28 * Math.PI / 180;
  }

  const batches = [...new Set(field.scatter.map(p => p.kind))].map(kind => {
    const detail = piece(kind).geometry;
    detail.computeBoundingBox();
    const instances = field.scatter.filter(p => p.kind === kind).map(p => {
      const obj = new THREE.Object3D();
      obj.position.set(p.x, field.sample(p.x, p.z).y, p.z);
      obj.scale.setScalar(p.scale);
      obj.rotation.y = p.angle;
      obj.updateMatrix();
      return { x: p.x, y: obj.position.y, z: p.z, matrix: obj.matrix, bounds: detail.boundingBox!.clone().applyMatrix4(obj.matrix) };
    });
    const mesh = new THREE.InstancedMesh(scatterShape(kind, level), clay, instances.length);
    mesh.receiveShadow = true;
    instances.forEach(({matrix}, i) => mesh.setMatrixAt(i, matrix));
    mesh.computeBoundingSphere();
    // The caster shares the instances; the sphere covers every instance, so a shorter list
    // never needs a new one.
    const caster = new THREE.InstancedMesh(scatterShape(kind, "_map"), clay, instances.length);
    caster.instanceMatrix = mesh.instanceMatrix;
    caster.boundingSphere = mesh.boundingSphere;
    caster.castShadow = true;
    caster.layers.set(CASTERS);
    root.add(mesh, caster);
    return { kind, mesh, caster, instances, hidden: new Set<number>() };
  });
  type Box = { side: number; far: number; near: number };
  /** The frame's centre, the ground a drawn piece can show in, and the wider ground a shadow can fall from. */
  type View = { x: number; y: number; z: number; drawn: Box; cast: Box };
  let view: View | undefined, viewKey = "";
  /**
   * Draw the instances that no displayed body covers and, with a view, that it can show.
   * The pieces drawn come first in the shared list; the casters go on to the wider ground.
   */
  function fill(b: typeof batches[number]) {
    const drawn: THREE.Matrix4[] = [], cast: THREE.Matrix4[] = [];
    const within = (box: Box, across: number, toward: number) =>
      Math.abs(across) <= box.side && toward >= -box.far && toward <= box.near;
    b.instances.forEach(({x, y, z, matrix}, i) => {
      if (b.hidden.has(i)) return;
      if (!view) { drawn.push(matrix); return; }
      const dx = x - view.x, dz = z - view.z, across = cos * dx - sin * dz, toward = sin * dx + cos * dz;
      // A high hillside can project above a nearer tile at the same ground-plane depth.
      const projected = field.hasRelief ? toward - y + view.y : toward;
      if (within(view.drawn, across, projected)) drawn.push(matrix);
      else if (within(view.cast, across, projected)) cast.push(matrix);
    });
    [...drawn, ...cast].forEach((matrix, i) => b.mesh.setMatrixAt(i, matrix));
    b.mesh.count = drawn.length;
    b.caster.count = drawn.length + cast.length;
    b.mesh.instanceMatrix.needsUpdate = true;
  }
  function show(next: Level, nextView: View | undefined) {
    if (level !== next) {
      level = next;
      placed.forEach(dress);
      models.sync();
    }
    view = nextView;
    for (const b of batches) {
      b.mesh.geometry = scatterShape(b.kind, level);
      fill(b);
    }
  }

  let items: THREE.Object3D[] = [];
  let badges: Label[] = [];
  let previousItems = "";
  let shown: Frame | undefined;
  function write(badge: Label, text: string) {
    if (badge.node.textContent === text) return;
    badge.node.textContent = text;
    badge.size = undefined;
  }
  function update(frame: Frame) {
    const stockChanged = frame.trees.some((tree, i) => tree.stock !== shown?.trees[i].stock);
    shown = frame;
    frame.trees.forEach((tree, i) => {
      const {apples, badge} = trees[i];
      apples.forEach((apple, j) => { apple.visible = tree.apples.some(slot => slot === j); });
      write(badge, String(tree.stock));
      badge.node.setAttribute("aria-label", wording.stock(tree.id, tree.stock));
    });
    const key = JSON.stringify([frame.piles, frame.canteen]);
    if (key === previousItems) {
      if (stockChanged) models.sync();
      return;
    }
    previousItems = key;
    items.forEach(item => { item.removeFromParent(); placed.delete(item); });
    badges.forEach(b => b.node.remove());
    items = [];
    badges = [];
    function groundBadge(x: number, z: number, caption: string) {
      const badge = label(x, field.sample(x, z).y + 0.32, z);
      write(badge, caption);
      badges.push(badge);
    }
    for (const {position, quantity, apples} of frame.piles) {
      const x = position.x + 0.24, z = position.y + 0.63;
      for (let i = 0; i < apples; i++) {
        const slot = specimen("pile_slot_" + i).position;
        items.push(place("apple", x + slot.x, z + slot.z));
      }
      groundBadge(x, z, wording.fruit(quantity));
    }
    if (frame.canteen) {
      const {position, servings} = frame.canteen;
      const x = position.x + 0.76, z = position.y + 0.45;
      items.push(place("canteen", x, z));
      groundBadge(x, z, wording.canteen(servings));
    }
    models.sync();
  }
  let clear: readonly ScreenBox[] = [], panels: readonly ScreenBox[] = [];
  const touching = (a: ScreenBox, b: ScreenBox) =>
    a.left < b.right + 2 && a.right > b.left - 2 && a.top < b.bottom + 2 && a.bottom > b.top - 2;
  /**
   * Where each badge goes for this camera. A badge sits on its anchor; when that would
   * cover a head or another badge (a pile and a canteen on one tile) it is lifted clear.
   * A badge that would lie under an interface panel is not shown: its item is there too.
   */
  function arrange(rig: MapCamera) {
    const taken = [...clear];
    return [...trees.map(t => t.badge), ...badges].map(badge => {
      const {x, y, inside} = rig.project(badge.anchor.x, badge.anchor.y, badge.anchor.z);
      // A badge that was out of view until now has no layout box yet.
      const size = badge.size ?? { width: badge.node.offsetWidth, height: badge.node.offsetHeight };
      if (!inside || !size.width) return { badge, x, y, inside };
      badge.size = size;
      const at = (bottom: number) =>
        ({ left: x - size.width / 2, right: x + size.width / 2, top: bottom - size.height, bottom });
      let box = at(y);
      for (let lift = 6; lift <= 96 && taken.some(other => touching(box, other)); lift += 6) box = at(y - lift);
      if (panels.some(panel => touching(box, panel))) return { badge, x, y, inside: false };
      taken.push(box);
      return { badge, x, y: box.bottom, inside, box };
    });
  }
  return {
    root, update,
    /** A prop's geometry at full detail, for pieces another layer draws (a carried apple). */
    specimen: (name: string) => specimen(name).geometry,
    /** The interface language changed: write the shown frame's badges again. */
    reword(next: QuantityLabels) {
      wording = next;
      previousItems = "";
      if (shown) update(shown);
    },
    /** Screen boxes the badges must not cover: this frame's heads, and the interface panels. */
    keepClear(heads: readonly ScreenBox[], over: readonly ScreenBox[]) { clear = heads; panels = over; },
    project(rig: MapCamera) {
      for (const {badge: {node}, x, y, inside} of arrange(rig)) {
        node.hidden = !inside;
        node.style.left = x + "px";
        node.style.top = y + "px";
      }
    },
    /** Stage-relative boxes of the badges in view, so map cues can keep clear of them. */
    badgeBoxes: (rig: MapCamera) => arrange(rig).flatMap(({box}) => box ? [box] : []),
    /** The whole island at one level: the `_map` copies, or every sculpt in full. */
    setDistance(island: boolean) {
      viewKey = "";
      show(island ? "_map" : "", undefined);
    },
    /**
     * Follow the camera: the level of its stop and, below Island, only the scatter its
     * frame can show (with room for a tall tree under the frame and for cast shadows).
     * Returns true when what is drawn changed.
     */
    setView(rig: MapCamera) {
      const step = (n: number) => Math.round(n * 2) / 2;
      const x = step(rig.target.x), y = step(rig.target.y), z = step(rig.target.z);
      const key = [rig.level, x, y, z, rig.height, rig.camera.right].join();
      if (key === viewKey) return false;
      viewKey = key;
      // A drawn piece shows from under the frame's lower edge as far as the tallest tree
      // reaches up (2.9 tiles as placed), and from past the other edges by a crown's reach
      // (0.9); the centre's half-tile step adds a quarter. Shadows fall from further off.
      const depth = rig.height * Math.SQRT2 / 2;
      show(levels[rig.level], rig.level === "Island" ? undefined : { x, y, z,
        drawn: { side: rig.camera.right + 1.2, far: depth + 1.2, near: depth + 3.2 },
        cast: { side: rig.camera.right + 2.5, far: depth + 2.5, near: depth + 3.5 } });
      return true;
    },
    /** FE-04 passes world-space bounds of the displayed bodies, including lying poses. */
    fadeScatter(poses: readonly THREE.Box3[]) {
      let changed = false;
      for (const b of batches) {
        const hidden = new Set<number>();
        b.instances.forEach(({bounds}, i) => {
          if (poses.some(p => p.intersectsBox(bounds))) hidden.add(i);
        });
        if (hidden.size === b.hidden.size && [...hidden].every(i => b.hidden.has(i))) continue;
        b.hidden = hidden;
        fill(b);
        changed = true;
      }
      return changed;
    },
    /** How many scatter pieces are hidden under residents now. */
    faded: () => batches.reduce((sum, b) => sum + b.hidden.size, 0),
    dispose() {
      models.dispose();
      batches.forEach(b => { b.mesh.dispose(); b.caster.dispose(); });
      badges.forEach(b => b.node.remove());
      trees.forEach(t => t.badge.node.remove());
    },
  };
}
