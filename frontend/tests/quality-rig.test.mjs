import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { MapCamera } from "../src/render3d/camera.ts";
import { daylight } from "../src/render3d/description.ts";
import { readModels } from "../src/kits/quality/manifest.ts";
import { benchmark } from "../src/kits/quality/timing.ts";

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

test("HQ-00 rejects incomplete manifests against Vite's file inventory before loading", () => {
  const path = "/" + folder + "manifest.json";
  const ref = JSON.parse(read(folder + "manifest.json"));
  const files = Object.values(ref.stops).map(stop => "/" + folder + stop.file);
  const parse = (entry, assets = files) => readModels({ [path]: entry }, assets, root);
  assert.equal(parse(ref)[0].watchClay, true);
  const candidate = structuredClone(ref);
  delete candidate.watchClay;
  assert.equal(parse(candidate)[0].watchClay, undefined);
  assert.throws(() => parse({ ...ref, title: "" }), /missing id, title or approach/);
  assert.throws(() => parse({ ...ref, watchClay: "false" }), /watchClay must be boolean/);
  assert.throws(() => readModels({ [path]: ref, copy: ref }, files, root), /Duplicate model id/);
  for (const lod of ["close", "mid", "map"]) {
    const broken = structuredClone(ref);
    delete broken.stops[lod];
    assert.throws(() => parse(broken), { message: path + ": stops." + lod + " is required" });
    const missing = files.filter(file => !file.endsWith("/" + ref.stops[lod].file));
    assert.throws(() => parse(ref, missing), new RegExp("stops[.]" + lod + "[.]file must name an existing GLB"));
    broken.stops[lod] = { ...ref.stops[lod], triangles: 0 };
    assert.throws(() => parse(broken), /triangles must be a positive integer/);
  }
});

test("HQ-00 private light copies track Watch directions, tints and intensities", () => {
  // Watch light() is private and Blender needs bpy. Match the expressions by
  // light role so swapping two colours also fails, independent of whitespace.
  const compact = file => read(file).toString().replace(/\s/g, "");
  const watch = compact("src/render3d/stage.ts");
  const stage = compact("src/kits/quality/stage.ts");
  const blender = compact("../tools/blender/quality/rig/render.py");
  const check = (source, expression) => assert.ok(source.includes(expression), "Missing " + expression);
  const twilight = /const(twilight=[^;]+);/.exec(watch)[1];
  check(stage, twilight + ";");
  check(blender, twilight);
  const lights = JSON.parse(/LIGHTS=({[^}]+})/.exec(blender)[1]);
  const hours = /start_hour:{day:([\d.]+),dusk:([\d.]+),night:([\d.]+)}/.exec(stage);
  for (const [i, time] of ["day", "dusk", "night"].entries()) {
    assert.equal(lights[time], daylight(0, {
      start_hour: Number(hours[i + 1]), tick_minutes: 10, day_start_hour: 6, day_end_hour: 20,
    }));
  }
  const statement = marker => watch.split(marker)[1].split(";")[0]
    .replace(/("#[0-9A-F]+"),day\)/, "$1)").replace("THREE.", "T.");
  for (const prefix of ["hemi.groundColor.copy(", "look.sky.value.copy(", "look.graze.value.setRGB("]) {
    check(stage, prefix + statement(prefix) + ";");
  }
  check(stage, "scene.background=" + statement("sky.copy(").slice(0, -1) + ";");
  for (const name of ["hemi", "sun", "fill", "rim"]) {
    const color = statement(name + ".color.copy(");
    const strength = watch.split(name + ".intensity=")[1].split(";")[0];
    check(stage, name + ".color.copy(" + color + ";");
    check(stage, name + ".intensity=" + strength + ";");
    const tint = color.replaceAll("#", "").replace(")).lerp(newT.Color", ").lerp(linear");
    if (name === "hemi") {
      check(blender, "sky.inputs[0].default_value=(*" + tint.slice(0, -1) + ",1)");
      check(blender, "sky.inputs[1].default_value=(" + strength + ")/pi");
      continue;
    }
    const sun = name === "sun";
    const where = sun ? "towardSun.set(" : name + ".position.set(";
    const direction = watch.split(where)[1].split(")")[0];
    check(stage, (sun ? "constdirection=newT.Vector3(" : where) + direction + ")");
    if (sun) check(blender, "sun=" + tint);
    check(blender, "((" + direction + ")," + (sun ? "sun" : tint.slice(0, -1)) + "," + strength + ")");
  }
});

test("HQ-00 waits for GPU results and discards disjoint batches", async t => {
  let now = 0, draws = 0, deleted = 0, disjointChecks = 0, polls = 0;
  t.mock.method(performance, "now", () => now);
  const gl = {
    getExtension: name => name === "EXT_disjoint_timer_query_webgl2" && {},
    createQuery: () => ({}), deleteQuery: () => deleted++,
    beginQuery() {}, endQuery() {}, flush() {}, readPixels() {}, isContextLost: () => false,
    getParameter: () => ++disjointChecks === 2,
    QUERY_RESULT_AVAILABLE: 1, QUERY_RESULT: 2,
    getQueryParameter: (_, key) => key === 1 ? ++polls % 2 === 0 : 250000,
  };
  const row = await benchmark(gl, () => { now += 200; draws++; });
  assert.equal(row.method, "EXT_disjoint_timer_query_webgl2");
  assert.equal(row.gpuMs, 0.25);
  assert.equal(row.discarded, 16);
  assert.equal(row.validSamples, 16);
  assert.equal(row.frames, draws - 8);
  assert.equal(deleted, 16);
  assert.equal(polls, 4);
});

test("HQ-00 waits for one readback per frame when GPU timers are unavailable", async t => {
  let now = 0, reads = 0;
  t.mock.method(performance, "now", () => now);
  const gl = {
    getExtension: () => null, isContextLost: () => false,
    readPixels() { now += 50; reads++; },
  };
  const row = await benchmark(gl, () => { now += 150; });
  assert.equal(row.method, "readPixels");
  assert.equal(row.gpuMs, null);
  assert.equal(row.frameMs, 200);
  assert.equal(row.fps, 5);
  assert.equal(reads, row.frames + 1);
});
