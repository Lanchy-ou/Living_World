// A paused comparison only. Keep Watch's own scatter lists, clipping, hidden
// residents, landmark transforms, child apples and the separate Map caster layer.
import * as T from "three";
import { CASTERS } from "../../../src/render3d/props.ts";
import type { Lod } from "../../../src/kits/quality/stage.ts";
import type { Stock } from "../hq05/instances.ts";
import type { Dress, SceneStudy } from "../hq09/island.ts";

type Part = Pick<T.Mesh, "geometry" | "material">;
type Swap = { mesh: T.Mesh; lot: string; detail: Lod };
const cache = new WeakMap<Stock, Map<string, Promise<Part>>>();

async function sample(kit: Stock, lot: string, lod: Lod): Promise<Part> {
  // All of these single-piece, opaque sculpts use fired slip by day and night.
  const tmp = new T.Group();
  await kit.place(tmp, [{ lot, matrix: new T.Matrix4(), lod }], "day");
  if (tmp.children.length !== 1) throw Error("Expected one sculpt for " + lot);
  const mesh = tmp.children[0] as T.InstancedMesh;
  mesh.dispose();
  return { geometry: mesh.geometry, material: mesh.material };
}

function targets({ watch, lod }: SceneStudy) {
  const { scene, field } = watch.stage;
  const slots: Swap[] = [];
  const casters: T.InstancedMesh[] = [];
  const visible = new Map<T.InstancedBufferAttribute, T.InstancedMesh>();
  const marks: Record<string, number> = { tree_fruit: 0, spring: 0, cave: 0 };
  let apples = 0;
  scene.traverse(node => {
    if (!(node instanceof T.Mesh)) return;
    if (node instanceof T.InstancedMesh) {
      if (node.layers.isEnabled(CASTERS)) casters.push(node);
      else visible.set(node.instanceMatrix, node);
    } else if (Object.hasOwn(marks, node.name)) {
      slots.push({ mesh: node, lot: node.name, detail: lod });
      ++marks[node.name];
      if (node.name === "tree_fruit") apples += node.children.filter(c => c.visible && /^apple_\d$/.test(c.name)).length;
    }
  });

  // makeProps preserves the insertion order of the field's kinds. Check the
  // shared matrix buffers against the field even when the list is shortened.
  const signatures = new Map<string, Set<string>>();
  const object = new T.Object3D();
  for (const p of field.scatter) {
    if (!signatures.has(p.kind)) signatures.set(p.kind, new Set());
    object.position.set(p.x, field.sample(p.x, p.z).y, p.z);
    object.scale.setScalar(p.scale);
    object.rotation.y = p.angle;
    object.updateMatrix();
    signatures.get(p.kind)!.add(object.matrix.elements.map(Math.fround).join(","));
  }
  if (signatures.size !== casters.length) throw Error("Unmatched scatter batches");
  const matrix = new T.Matrix4();
  let draws = 0, shadows = 0;
  [...signatures].forEach(([lot, positions], i) => {
    const caster = casters[i], mesh = visible.get(caster.instanceMatrix);
    if (!mesh || caster.instanceMatrix.count !== positions.size || caster.count < mesh.count) {
      throw Error("Mismatched instance list for " + lot);
    }
    for (let j = 0; j < caster.count; ++j) {
      caster.getMatrixAt(j, matrix);
      if (!positions.delete(matrix.elements.join(","))) throw Error("Unexpected transform for " + lot);
    }
    draws += mesh.count;
    shadows += caster.count;
    slots.push({ mesh, lot, detail: lod }, { mesh: caster, lot, detail: "map" });
  });
  return { slots, checks: { kinds: casters.length, planted: field.scatter.length, draws, shadows, marks, apples } };
}

export const dress: Dress = async study => {
  const { kit } = study;
  if (!cache.has(kit)) cache.set(kit, new Map());
  const sculpts = cache.get(kit)!;
  const { slots, checks } = targets(study);
  const files = new Map<string, number>();
  const swaps = await Promise.all(slots.map(async ({ mesh, lot, detail }) => {
    const stop = kit.catalogue.get(lot)!.stops[detail];
    files.set(stop.file, stop.bytes);
    if (!sculpts.has(stop.file)) sculpts.set(stop.file, sample(kit, lot, detail));
    const original = { geometry: mesh.geometry, material: mesh.material };
    return { mesh, original, replacement: (await sculpts.get(stop.file))! };
  }));
  const glbBytes = [...files.values()].reduce((a, b) => a + b, 0);
  for (const { mesh, replacement } of swaps) Object.assign(mesh, replacement);
  return {
    reset() { for (const { mesh, original } of swaps) Object.assign(mesh, original); },
    parts: { glbBytes, glbs: files.size, ...checks },
  };
};
