// Dev-only street reader. Mesh identities come from the actual exported attribute and index bytes.
import * as T from "three";
import { GLTFLoader, type GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { Lod, Settings } from "../../../src/kits/quality/stage.ts";
import { noise } from "../../../src/render3d/field.ts";

export type Light = Settings["light"];
interface Lot {
  source: string;
  kit: string;
  seed: number;
  stops: Record<Lod, { file: string; triangles: number; bytes: number; primitives: number }>;
}
interface Library { id: string; lots: Record<string, Lot> }
export interface Site { lot: string; matrix: T.Matrix4; lod: Lod }
type Batch = { geometry: T.BufferGeometry; material: T.MeshStandardMaterial; matrices: T.Matrix4[]; tints: T.Color[] };
const file = (id: string) => "/specimens/quality/" + id + "/";
const loader = new GLTFLoader();
const models = new Map<string, Promise<GLTF>>();
export function model(path: string) {
  if (!models.has(path)) models.set(path, loader.loadAsync(path));
  return models.get(path)!;
}

export async function stock(ids: string[]) {
  const catalogue = new Map<string, Lot & { directory: string }>();
  for (const id of ids) {
    const kit: Library = await (await fetch(file(id) + "kit.json")).json();
    for (const [name, lot] of Object.entries(kit.lots)) catalogue.set(name, { ...lot, directory: file(id) });
  }
  // Share actual Three materials and texture objects, including the wash on the glass.
  const surfaces = new Map<string, T.MeshStandardMaterial>();
  const sheets = new Map<string, T.Texture>();
  function material(input: T.MeshStandardMaterial, stop: Lod, source: string, light: Light) {
    const glass = input.name === "Amber";
    const tower = source === "harbour_beacon";
    const night = glass && light === "night";
    const key = [stop, input.name, night ? tower ? "lantern" : "window" : "unlit"].join("/");
    if (!surfaces.has(key)) {
      const mat = input.clone();
      if (night) {
        // The original Copper Cove inlay lights only the gallery, not the shaft portholes.
        mat.emissive.setRGB(1, .42, .085).multiplyScalar(tower ? 3.4 : 1.65);
        if (tower) {
          mat.onBeforeCompile = shader => {
            shader.vertexShader = "varying float paneHeight;\n" + shader.vertexShader.replace(
              "#include <begin_vertex>", "#include <begin_vertex>\n paneHeight = position.y;");
            shader.fragmentShader = "varying float paneHeight;\n" + shader.fragmentShader.replace(
              "#include <lights_fragment_end>", "#include <lights_fragment_end>\n totalEmissiveRadiance *= step(2.8,paneHeight);");
          };
          mat.customProgramCacheKey = () => "cove-lantern";
        }
      }
      for (const field of ["map", "normalMap", "aoMap", "roughnessMap", "metalnessMap"] as const) {
        const texture = mat[field];
        if (!texture) continue;
        const role = field === "map" ? "wash" : field === "normalMap" ? "press" : "orm";
        const slot = stop + "/" + role;
        if (!sheets.has(slot)) sheets.set(slot, texture);
        mat[field] = sheets.get(slot)!;
      }
      surfaces.set(key, mat);
    }
    return surfaces.get(key)!;
  }

  async function place(root: T.Group, sites: Site[], light: Light, instanced = true) {
    const files = new Map<string, number>(), groups = new Map<string, Batch>(), seen = new Map<string, number>();
    const parts = sites.map(({ lot, lod }) => {
      const entry = catalogue.get(lot)!;
      const stop = entry.stops[lod], path = entry.directory + stop.file;
      files.set(path, stop.bytes);
      return model(path);
    });
    const loaded = await Promise.all(parts);
    let triangles = 0, pieces = 0;
    sites.forEach(({ lot, matrix, lod }, i) => {
      const { scene, parser } = loaded[i], entry = catalogue.get(lot)!;
      const index = seen.get(lot) ?? 0;
      seen.set(lot, index + 1);
      const p = new T.Vector3().setFromMatrixPosition(matrix);
      const drift = index ? noise(Math.round(p.x * 100), Math.round(p.z * 100), entry.seed) - .5 : 0;
      scene.updateMatrixWorld();
      scene.traverse(node => {
        if (!(node instanceof T.Mesh)) return;
        const ref = parser.associations.get(node)!;
        const mesh = parser.json.meshes[ref.meshes!];
        const hash = mesh.extras.batch.split("/")[ref.primitives!];
        const mat = material(node.material, lod, entry.source, light);
        const key = [hash, mat.id, lod, instanced ? "" : pieces].join("/");
        if (!groups.has(key)) groups.set(key, { geometry: node.geometry, material: mat, matrices: [], tints: [] });
        const batch = groups.get(key)!;
        batch.matrices.push(matrix.clone().multiply(node.matrixWorld));
        batch.tints.push(new T.Color(1 + .15 * drift, 1 + .073 * drift, 1 - .068 * drift));
        triangles += node.geometry.index.count / 3;
        pieces++;
      });
    });
    for (const { geometry, material, matrices, tints } of groups.values()) {
      // One instance list serves both the colour and sun depth passes, at the selected stop.
      if (!instanced) {
        const finish = material.clone();
        finish.color.multiply(tints[0]);
        const copy = new T.Mesh(geometry, finish);
        copy.applyMatrix4(matrices[0]);
        copy.castShadow = copy.receiveShadow = true;
        copy.userData.single = true;
        root.add(copy);
        continue;
      }
      const mesh = new T.InstancedMesh(geometry, material, matrices.length);
      mesh.castShadow = mesh.receiveShadow = true;
      matrices.forEach((matrix, i) => {
        mesh.setMatrixAt(i, matrix);
        if (matrices.length > 1) mesh.setColorAt(i, tints[i]);
      });
      mesh.computeBoundingSphere();
      root.add(mesh);
    }
    const textures = new Set<T.Texture>();
    for (const { material } of groups.values()) {
      for (const item of Object.values(material)) if (item instanceof T.Texture) textures.add(item);
    }
    let textureBytes = 0;
    for (const texture of textures) {
      for (let size = (texture.image as { width: number }).width; size; size >>= 1) textureBytes += 4 * size ** 2;
    }
    const glbBytes = [...files.values()].reduce((a, b) => a + b, 0);
    return { sites: sites.length, pieces, batches: groups.size, triangles, glbBytes, textures: textures.size, textureBytes };
  }
  return { catalogue, place };
}
export type Stock = Awaited<ReturnType<typeof stock>>;
