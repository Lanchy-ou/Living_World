import * as T from "three";
import { PAPER } from "../lands/covePress.ts";

// Count each uploaded array once even if 48 copies share it. Texture estimates use
// uncompressed RGBA8 plus mipmaps. Driver storage, MSAA and targets are separate.
export function resources(root: T.Group) {
  const geometries = new Set<T.BufferGeometry>(), materials = new Set<T.Material>();
  const textures = new Set<T.Texture>(), instances = new Set<T.InstancedMesh>();
  const arrays = new Set<T.TypedArray>();
  root.traverseVisible(node => {
    if (!(node instanceof T.Mesh)) return;
    geometries.add(node.geometry);
    if (node instanceof T.InstancedMesh) {
      instances.add(node);
      arrays.add(node.instanceMatrix.array);
    }
    for (const material of [node.material].flat()) materials.add(material);
  });
  for (const geometry of geometries) {
    if (geometry.index) arrays.add(geometry.index.array);
    for (const attribute of Object.values(geometry.attributes)) arrays.add(attribute.array);
  }
  for (const material of materials) {
    for (const item of Object.values(material)) if (item instanceof T.Texture) textures.add(item);
    if (material.userData.look) textures.add(material.userData.look.stamp);
  }
  const geometryBytes = [...arrays].reduce((sum, a) => sum + a.byteLength, 0);
  // The Cove inlay adds a mipmapped RGBA stamp via onBeforeCompile. Its texture
  // is private to that closure and released by the clay's dispose listener.
  const beachBytes = [...materials].some(m => m.userData.look) ? PAPER ** 2 * 4 * 4 / 3 : 0;
  const textureBytes = Math.round([...textures].reduce((sum, texture) => {
    const { width, height } = texture.image as { width: number; height: number };
    return sum + width * height * 4 * (texture.generateMipmaps ? 4 / 3 : 1);
  }, beachBytes));
  return {
    bytes: { geometryBytes, textureBytes },
    dispose() {
      instances.forEach(m => m.dispose());
      geometries.forEach(g => g.dispose());
      textures.forEach(t => t.dispose());
      materials.forEach(m => m.dispose());
      root.removeFromParent();
    },
  };
}
