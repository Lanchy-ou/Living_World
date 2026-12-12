import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { MapCamera } from "../src/render3d/camera.ts";

const root = new URL("../", import.meta.url);
const read = path => readFileSync(new URL(path, root));
const folder = "specimens/quality/baseline/";

function mesh(bytes, name) {
  const length = bytes.readUInt32LE(12);
  const gltf = JSON.parse(bytes.subarray(20, 20 + length));
  const node = gltf.nodes.find(n => n.name === name);
  const [primitive] = gltf.meshes[node.mesh].primitives;
  function unpack(index) {
    const { bufferView, ...accessor } = gltf.accessors[index];
    const view = gltf.bufferViews[bufferView];
    const start = 28 + length + (view.byteOffset ?? 0);
    return { accessor, bytes: bytes.subarray(start, start + view.byteLength) };
  }
  const attributes = Object.fromEntries(Object.entries(primitive.attributes).map(([k, i]) => [k, unpack(i)]));
  return { attributes, indices: unpack(primitive.indices), material: gltf.materials[primitive.material] };
}

test("HQ-00 keeps the original village indices, attributes and materials at all stops", () => {
  const source = read("specimens/clay/village.glb");
  const manifest = JSON.parse(read(folder + "manifest.json"));
  for (const [level, suffix] of [["close", ""], ["mid", "_mid"], ["map", "_map"]]) {
    const name = "shore_cottage" + suffix;
    const stop = manifest.stops[level];
    const actual = mesh(read(folder + stop.file), name);
    assert.deepEqual(actual, mesh(source, name));
    assert.equal(stop.triangles, actual.indices.accessor.count / 3);
  }
});

test("HQ-00 framing agrees with Watch and Copper Cove at all three orthographic stops", () => {
  const { width, height, views } = JSON.parse(read("src/kits/quality/rig.json"));
  // The kit stage reads Vite's import.meta.env on import, unavailable in Node.
  const mapHeight = Number(/export const MAP_HEIGHT = ([\d.]+);/.exec(read("src/kits/biomes/stage.ts"))[1]);
  const rig = new MapCamera({ width: 36, height: 36, hasRelief: false, land: [] });
  rig.resize(width, height);
  for (const [name, level] of [["close", "Close"], ["mid", "Mid"], ["map", "Island"]]) {
    rig.stop(level);
    const direction = rig.camera.position.clone().sub(rig.target).normalize();
    assert.equal(views[name].height, name === "map" ? mapHeight : rig.height);
    assert.ok(Math.abs(Math.asin(direction.y) * 180 / Math.PI - views[name].pitch) < 1e-8);
    assert.ok(Math.abs(Math.atan2(direction.x, direction.z) * 180 / Math.PI - views[name].yaw) < 1e-8);
  }
});

test("HQ-00 discovery stays in the dev page", () => {
  assert.match(read("quality.html").toString(), /import\.meta\.glob\("\/specimens\/quality\/\*\/manifest\.json"/);
  assert.doesNotMatch(read("index.html").toString(), /quality\.html|kits\/quality/);
  for (const path of ["dist/quality.html", "dist/specimens/quality", "public/quality"]) {
    assert.equal(existsSync(new URL(path, root)), false);
  }
});
