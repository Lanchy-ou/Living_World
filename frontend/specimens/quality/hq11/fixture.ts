import * as T from "three";
import type { Layout } from "../hq05/boards.ts";
import { model } from "../hq05/instances.ts";
import anchors from "./flags.json";

const suffix = { close: "", mid: "_mid", map: "_map" };

// Sample the actual level-specific surface, including the transition to sand.
// The brush sets the plan, the triangles supply only the grade and height.
async function path({ set, kit, places, root, library, clay }: Layout) {
  const lod = set.focus && set.lod === "close" ? "mid" : set.lod;
  const ground = places.filter(p => !p.casts).map(p => {
    const shape = (library.getObjectByName(p.source + suffix[lod]) ?? library.getObjectByName(p.source)) as T.Mesh;
    const tile = new T.Mesh(shape.geometry, clay);
    tile.matrixWorld.copy(p.matrix);
    tile.position.setFromMatrixPosition(p.matrix);
    return tile;
  });
  const road = kit.catalogue.get("road_paved")!;
  const tmp = new T.Group();
  await kit.place(tmp, [{ lot: "road_paved", lod, matrix: new T.Matrix4() }], set.light);
  const ref = (await model(road.directory + road.stops[lod].file)).scene;
  const master = ref.getObjectByName(lod === "map" ? "road_paved" : "beach_sett") as T.Mesh;
  const parts = tmp.children as T.InstancedMesh[];
  const piece = parts.find(c => c.geometry === master.geometry)!;
  const stones = new T.InstancedMesh(piece.geometry, piece.material, anchors.flags.length);
  parts.forEach(part => part.dispose());
  stones.name = "impressions";
  stones.receiveShadow = stones.castShadow = true;
  const ray = new T.Raycaster(new T.Vector3(), new T.Vector3(0, -1, 0));
  anchors.flags.forEach(([u, v, a, b, angle, ink], i) => {
    const x = anchors.margin + u, z = anchors.margin + v;
    const c = Math.cos(angle), s = Math.sin(angle);
    const near = ground.filter(g => Math.abs(g.position.x - x) < 1.6 && Math.abs(g.position.z - z) < 1.6);
    function height(p: number, q: number) {
      ray.ray.origin.set(x + c * p - s * q, 3, z + s * p + c * q);
      return ray.intersectObjects(near, false)[0].point.y;
    }
    const y = height(0, 0);
    const along = height(a, 0) - height(-a, 0), across = height(0, b) - height(0, -b);
    const matrix = new T.Matrix4().set(
      2 * a * c, 0, -2 * b * s, x,
      along, 1, across, y - .013,
      2 * a * s, 0, 2 * b * c, z,
      0, 0, 0, 1);
    stones.setMatrixAt(i, matrix);
    const tint = .87 + ink * .0039;
    stones.setColorAt(i, new T.Color(tint, tint * .916, tint * .793));
  });
  stones.computeBoundingSphere();
  root.add(stones);
}

export async function prepare(layout: Layout) {
  const { set, root, library, places } = layout;
  if (set.board === "cove" && set.variant === "hq11") await path(layout);
  if (set.board !== "studio") return;
  if (places.some(p => ["tree_fruit", "spring", "cave"].includes(p.source)) && !library.getObjectByName("tree_fruit")) {
    library.add((await model("/clay/props.glb")).scene);
  }
  // A separate diagnostic tests all eight sockets, never the stock of a live tree.
  if (set.subject === "tree_fruit" && new URLSearchParams(location.search).has("fruit")) {
    const tree = library.getObjectByName("tree_fruit")!;
    for (const child of tree.children) {
      child.updateMatrix();
      places.push({ name: "apple", source: "apple", matrix: child.matrix.clone(), casts: true });
    }
  }
  // Let the studio inspect submerged sides. Keep the real bank and water in the village.
  if (set.subject === "ford") {
    root.children[0].position.y -= .16;
    root.children[1].position.y -= .16;
  }
}
