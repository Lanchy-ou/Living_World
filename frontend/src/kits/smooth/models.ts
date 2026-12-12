import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { PoseRow } from "../../render3d/entityRows.ts";
import { figureMaterial, fireMaterial } from "../../render3d/material.ts";

const families = ["props", "island", "residents", "poses", "library"] as const;
type Family = typeof families[number];
export interface Asset { family: Family; node: string }
const suffix = { Close: "", Mid: "_mid", Map: "_map" };
export type Stop = keyof typeof suffix;

async function load(path: string) {
  const loader = new GLTFLoader();
  const scenes = await Promise.all(families.map(async family =>
    [family, (await loader.loadAsync(import.meta.env.BASE_URL + path + family + ".glb")).scene]));
  return Object.fromEntries(scenes) as Record<Family, THREE.Group>;
}

export async function models(clay: THREE.MeshStandardMaterial) {
  const specimens = document.body.dataset.files!;
  const [standard, hi, records] = await Promise.all([
    load("clay/"), load(specimens),
    // The catalogue test checks that the two sets share every hold and rule.
    fetch(import.meta.env.BASE_URL + specimens + "poses.record.json").then(r => r.json() as Promise<{ figures: PoseRow[] }[]>),
  ]);
  const figure = figureMaterial(clay), shirt = figureMaterial(clay), fire = fireMaterial(clay);
  shirt.color.set("hsl(278, 36%, 40%)"); // First neutral shirt in Watch.
  // Include transform-only roots too. The item piles, carries and bed illustrate the
  // same meshes in different positions. Distance copies belong to their base entry.
  const assets: Asset[] = families.flatMap(family => standard[family].children
    .filter(root => !/_(mid|map)$/.test(root.name)).map(root => ({family, node: root.name})));

  function make(source: typeof standard, {family, node}: Asset, stop: Stop) {
    const copies = new Set<string>();
    function resident(id: string, from = source.residents) {
      copies.add(id);
      const body = from.getObjectByName(id)!.clone();
      body.traverse(part => {
        if (!(part instanceof THREE.Mesh) || part.name.endsWith("-face")) return;
        part.material = part.name.endsWith("-shirt") ? shirt : figure;
      });
      return body;
    }

    // Watch uses the sculpt for pieces with no separate copy at this stop.
    function piece(from: THREE.Group, name: string, level: Stop = stop) {
      const root = from.getObjectByName(name)!.clone();
      // Keep the fruit tree's children and change only the geometries, as in props.ts.
      root.traverse(part => {
        if (!(part instanceof THREE.Mesh)) return;
        const base = part.name.replace(/^apple_\d$/, "apple");
        const copy = from.getObjectByName(base + suffix[level]) as THREE.Mesh | undefined;
        copies.add(copy?.name ?? base);
        if (copy) part.geometry = copy.geometry;
        part.material = name.startsWith("structure_campfire_") ? fire : clay;
      });
      return root;
    }

    function mount(at: THREE.Object3D, object: THREE.Object3D) {
      object.position.copy(at.position);
      object.quaternion.copy(at.quaternion);
      object.scale.copy(at.scale);
      return object;
    }

    function assemble() {
      if (family === "residents") return resident(node);
      if (family === "poses") {
        const body = resident(node, source.poses);
        // One rule per pose. Watch uses full-size meshes in a figure's hands.
        const { holds } = records[0].figures.find(row => row.node === node)!;
        for (const hold of holds) {
          if (hold.rule === holds[0].rule) body.getObjectByName(hold.node)!.add(piece(source.library, hold.mesh, "Close"));
        }
        return body;
      }
      const from = source[family];
      if (node.endsWith("_pile")) {
        const pile = new THREE.Group();
        const item = node === "ground_pile" ? "apple" : node.slice(0, -5);
        for (const slot of from.getObjectByName(node)!.children) pile.add(mount(slot, piece(from, item)));
        return pile;
      }
      if (node.endsWith("_carry")) {
        const body = resident("ella");
        const item = piece(from, node.slice(0, -6), "Close");
        body.getObjectByName("ella-apples-hand")!.add(mount(from.getObjectByName(node)!, item));
        return body;
      }
      if (node.endsWith("_sleepers")) {
        const shelter = piece(from, "structure_shelter_built"), body = resident("ella");
        const box = new THREE.Box3().setFromObject(body);
        body.rotation.x = -Math.PI / 2;
        body.position.set(0, -box.min.z, box.max.y / 2);
        shelter.add(mount(from.getObjectByName(node + "_1_slot_0")!, new THREE.Group()).add(body));
        return shelter;
      }
      return piece(from, node);
    }

    const root = assemble();
    let triangles = 0;
    root.traverse(mesh => {
      if (!(mesh instanceof THREE.Mesh)) return;
      if (!mesh.name.endsWith("-face")) mesh.castShadow = mesh.receiveShadow = true;
      triangles += (mesh.geometry.index?.count ?? mesh.geometry.getAttribute("position").count) / 3;
    });
    return { root, triangles, copies: [...copies] };
  }

  return { assets, fire, pair: (asset: Asset, stop: Stop) => [make(standard, asset, stop), make(hi, asset, stop)] };
}
