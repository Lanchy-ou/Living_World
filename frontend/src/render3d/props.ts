import * as THREE from "three";
import type { DisplayFrame } from "../replay/types.ts";
import { describeFrame } from "./description.ts";
import type { TerrainField } from "./field.ts";
import type { MapCamera } from "./camera.ts";

type Frame = ReturnType<typeof describeFrame>;
type Label = { node: HTMLSpanElement; anchor: THREE.Vector3 };

export function disposeLibrary(library: THREE.Object3D) {
  const geometries = new Set<THREE.BufferGeometry>(), materials = new Set<THREE.Material>();
  library.traverse(node => {
    if (node instanceof THREE.Mesh) {
      geometries.add(node.geometry);
      for (const material of [node.material].flat()) materials.add(material);
    }
  });
  geometries.forEach(g => g.dispose());
  materials.forEach(m => m.dispose());
}

export function makeProps(library: THREE.Group, field: TerrainField, first: DisplayFrame,
  clay: THREE.Material, overlay: HTMLElement) {
  const root = new THREE.Group();
  const specimen = (name: string) => library.getObjectByName(name) as THREE.Mesh;
  function place(name: string, x: number, z: number, scale = 1) {
    const model = specimen(name).clone(true);
    model.traverse(node => {
      if (node instanceof THREE.Mesh) {
        node.material = clay;
        node.castShadow = node.receiveShadow = true;
      }
    });
    model.position.set(x, field.sample(x, z).y, z);
    model.scale.setScalar(scale);
    root.add(model);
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
    const detail = specimen(kind).geometry, map = specimen(kind + "_map").geometry;
    detail.computeBoundingBox();
    const instances = field.scatter.filter(p => p.kind === kind).map(p => {
      const obj = new THREE.Object3D();
      obj.position.set(p.x, field.sample(p.x, p.z).y, p.z);
      obj.scale.setScalar(p.scale);
      obj.rotation.y = p.angle;
      obj.updateMatrix();
      return { matrix: obj.matrix, bounds: detail.boundingBox!.clone().applyMatrix4(obj.matrix) };
    });
    const mesh = new THREE.InstancedMesh(map, clay, instances.length);
    mesh.castShadow = mesh.receiveShadow = true;
    instances.forEach(({matrix}, i) => mesh.setMatrixAt(i, matrix));
    mesh.computeBoundingSphere();
    root.add(mesh);
    return { mesh, instances, detail, map, hidden: new Set<number>() };
  });

  let items: THREE.Object3D[] = [];
  let badges: Label[] = [];
  let previousItems = "";
  function update(frame: Frame) {
    frame.trees.forEach((tree, i) => {
      const {apples, badge} = trees[i];
      apples.forEach((apple, j) => { apple.visible = tree.apples.some(slot => slot === j); });
      badge.node.textContent = String(tree.stock);
      badge.node.setAttribute("aria-label", tree.id + " fruit stock " + tree.stock);
    });
    const key = JSON.stringify([frame.piles, frame.canteen]);
    if (key === previousItems) return;
    previousItems = key;
    items.forEach(item => item.removeFromParent());
    badges.forEach(b => b.node.remove());
    items = [];
    badges = [];
    function groundBadge(x: number, z: number, caption: string) {
      const badge = label(x, field.sample(x, z).y + 0.32, z);
      badge.node.textContent = caption;
      badges.push(badge);
    }
    for (const {position, quantity, apples} of frame.piles) {
      const x = position.x + 0.24, z = position.y + 0.63;
      for (let i = 0; i < apples; i++) {
        const slot = specimen("pile_slot_" + i).position;
        items.push(place("apple", x + slot.x, z + slot.z));
      }
      groundBadge(x, z, "Fruit × " + quantity);
    }
    if (frame.canteen) {
      const {position, servings} = frame.canteen;
      const x = position.x + 0.76, z = position.y + 0.45;
      items.push(place("canteen", x, z));
      groundBadge(x, z, "Canteen · " + servings);
    }
  }
  return {
    root, update,
    project(rig: MapCamera) {
      for (const {node, anchor} of [...trees.map(t => t.badge), ...badges]) {
        const p = rig.project(anchor.x, anchor.y, anchor.z);
        node.hidden = !p.inside;
        node.style.left = p.x + "px";
        node.style.top = p.y + "px";
      }
    },
    setDistance(island: boolean) {
      for (const b of batches) b.mesh.geometry = island ? b.map : b.detail;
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
        let count = 0;
        b.instances.forEach(({matrix}, i) => {
          if (!hidden.has(i)) b.mesh.setMatrixAt(count++, matrix);
        });
        b.mesh.count = count;
        b.mesh.instanceMatrix.needsUpdate = true;
        changed = true;
      }
      return changed;
    },
    dispose() {
      batches.forEach(b => b.mesh.dispose());
      badges.forEach(b => b.node.remove());
      trees.forEach(t => t.badge.node.remove());
    },
  };
}
