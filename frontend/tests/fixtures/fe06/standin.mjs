// A stand-in for a clay GLB in node tests: the file's own node tree, names and transforms,
// with a small box in place of every mesh. Nodes that share a mesh in the file share a
// geometry here, so a test can tell which sculpt a scene piece shows.
import { readFileSync } from "node:fs";
import * as THREE from "three";

export function standIn(url) {
  const data = readFileSync(url);
  const gltf = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
  const shapes = gltf.meshes.map(mesh => Object.assign(new THREE.BoxGeometry(0.2, 0.2, 0.2), { name: mesh.name }));
  const build = index => {
    const source = gltf.nodes[index];
    let node = new THREE.Group();
    if (source.mesh !== undefined) {
      // A face is painted: the scene reads its texture.
      const paint = source.name.endsWith("-face") ? { map: new THREE.DataTexture(new Uint8Array(4 * 5), 5, 1) } : {};
      node = new THREE.Mesh(shapes[source.mesh], new THREE.MeshStandardMaterial(paint));
    }
    node.name = source.name;
    if (source.translation) node.position.fromArray(source.translation);
    if (source.rotation) node.quaternion.fromArray(source.rotation);
    if (source.scale) node.scale.fromArray(source.scale);
    for (const child of source.children ?? []) node.add(build(child));
    return node;
  };
  const scene = new THREE.Group();
  for (const index of gltf.scenes[gltf.scene ?? 0].nodes) scene.add(build(index));
  return { scene, names: new Set(gltf.nodes.map(node => node.name)), meshOf: name => scene.getObjectByName(name).geometry };
}
