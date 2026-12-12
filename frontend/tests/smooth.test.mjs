import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const frontend = new URL("../", import.meta.url);
const read = path => readFileSync(new URL(path, frontend));
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const families = ["island", "props", "residents", "poses", "library"];
const folder = "specimens/clay/hi/";
const study = "../docs/tasks/post-p3.5/evidence/RQ-02/";
const evidence = file => JSON.parse(read(study + file));
const inventory = evidence("builds.json");
const gallery = evidence("gallery.json");
const blender = evidence("blender.json");

function asset(base, family) {
  const data = read(base + family + ".glb");
  const [record] = JSON.parse(read(base + family + ".record.json"));
  const doc = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
  const { nodes, meshes, accessors } = doc;
  const counts = meshes.map(mesh => mesh.primitives.reduce(
    (sum, p) => sum + accessors[p.indices].count / 3, 0));
  const byName = new Map(nodes.map(n => [n.name, n]));
  const count = n => (counts[n.mesh] ?? 0) + (n.children ?? []).reduce((sum, i) => sum + count(nodes[i]), 0);
  const roots = doc.scenes[doc.scene].nodes.map(i => nodes[i].name).sort();
  const graph = nodes.map(n => [n.name, n.mesh !== undefined, (n.children ?? []).map(i => nodes[i].name).sort()])
    .sort(([a], [b]) => a.localeCompare(b));
  assert.equal(nodes.length, byName.size);
  assert.equal(sha(data), record.sha256);
  assert.equal(record.triangles, counts.reduce((a, b) => a + b));
  return { doc, record, roots, graph, byName, count, counts };
}

for (const family of families) test("RQ-02 " + family + " names, copies, materials, dimensions and records", () => {
  const standard = asset("public/clay/", family), hi = asset(folder, family);
  assert.deepEqual(hi.graph, standard.graph);
  assert.deepEqual(hi.roots, standard.roots);
  const shown = Object.entries(gallery.sheets).filter(([name]) => name.startsWith("gallery-" + family + "-"))
    .flatMap(([, sheet]) => sheet.assets.map(row => row.node)).sort();
  assert.deepEqual(shown, standard.roots.filter(name => !/_(mid|map)$/.test(name)));
  const omitMetrics = (key, value) => ["triangles", "sha256"].includes(key) ? undefined : value;
  assert.equal(JSON.stringify(standard.record, omitMetrics), JSON.stringify(hi.record, omitMetrics));
  assert.equal(hi.record.sha256, inventory.files[family + ".glb"].hi);
  assert.equal(standard.record.sha256, inventory.files[family + ".glb"].main);
  assert.equal(blender.sha256.standard[family], standard.record.sha256);
  assert.equal(blender.sha256.hi[family], hi.record.sha256);
  assert.deepEqual(hi.doc.materials.map(m => m.name).sort(), standard.doc.materials.map(m => m.name).sort());
  for (const [name, n] of hi.byName) {
    const original = standard.byName.get(name);
    // Roots stay at ground contact, with the very same local axes and tile scale.
    if (hi.roots.includes(name)) {
      for (const key of ["translation", "rotation", "scale", "matrix"]) assert.deepEqual(n[key], original[key], name);
    }
    if (n.mesh === undefined) continue;
    const [piece] = hi.doc.meshes[n.mesh].primitives;
    const [ref] = standard.doc.meshes[original.mesh].primitives;
    assert.equal(hi.doc.materials[piece.material].name, standard.doc.materials[ref.material].name);
    const attrs = piece.attributes;
    const position = hi.doc.accessors[attrs.POSITION];
    const paint = name.endsWith("-face");
    for (const key of paint ? ["NORMAL", "TEXCOORD_0"] : ["NORMAL", "COLOR_0", "_GLAZE"]) {
      assert.equal(hi.doc.accessors[attrs[key]].count, position.count, name + " " + key);
    }
    if (!paint) assert.equal(hi.doc.accessors[attrs._GLAZE].type, "SCALAR");
    if (!/_(map|mid)$/.test(name)) {
      const source = standard.doc.accessors[ref.attributes.POSITION];
      for (const key of ["min", "max"]) for (let axis = 0; axis < 3; axis++) {
        // Allow a finer sampling of an extremum, but catch a shrunken crown or a changed unit.
        assert.ok(Math.abs(source[key][axis] - position[key][axis]) < 0.04, name + " " + key + axis);
      }
    }
    for (const suffix of ["_mid", "_map"]) if (hi.byName.has(name + suffix)) {
      assert.ok(hi.counts[hi.byName.get(name + suffix).mesh] < hi.counts[n.mesh], name + suffix);
    }
    if (/^apple_\d$/.test(name)) assert.equal(n.mesh, hi.byName.get("apple").mesh);
  }
  if (family === "poses" || family === "residents") {
    for (const root of hi.roots) assert.ok(hi.count(hi.byName.get(root)) <= 40_000, root);
  }
  for (const row of hi.record.figures ?? []) assert.equal(hi.count(hi.byName.get(row.node)), row.triangles);
  for (const row of hi.record.specimens ?? []) {
    const node = row.mesh ?? row.node;
    const copies = row.state === "pile" ? row.slots : 1;
    for (const [stop, suffix] of [["close", ""], ["mid", "_mid"], ["map", "_map"]]) {
      const n = hi.byName.get(node + suffix) ?? hi.byName.get(node);
      assert.equal(hi.counts[n.mesh] * copies, row.triangles[stop], row.node + suffix);
    }
  }
});

test("RQ-02 study evidence covers the measured files and stays within the capture budget", () => {
  const watch = evidence("watch/watch.json");
  for (const [file, hashes] of Object.entries(inventory.files)) {
    assert.equal(hashes.defaultBuild, hashes.main, file);
    assert.equal(hashes.hi, hashes.repeatHi, file);
    assert.equal(sha(read(folder + file)), hashes.hi, file);
    if (file.endsWith(".glb")) {
      assert.equal(watch.responseSha256.standard[file], hashes.main, file);
      assert.equal(watch.responseSha256.hi[file], hashes.hi, file);
    }
  }
  const sheets = new Map([
    ...Object.entries(gallery.sheets),
    ...Object.entries(blender.sheets).map(([stem, row]) => [stem + ".webp", row]),
    ...Object.values(watch.shots).map(row => ["watch/" + row.file, row]),
  ]);
  const report = read(study + "../../RQ-02-report.md").toString();
  let bytes = 0;
  const base = fileURLToPath(new URL(study, frontend));
  for (const entry of readdirSync(base, { recursive: true, withFileTypes: true })) {
    if (!entry.isFile()) continue;
    const path = join(entry.parentPath, entry.name);
    const file = relative(base, path).replaceAll("\\", "/");
    const data = readFileSync(path);
    bytes += data.length;
    assert.ok(report.includes("](evidence/RQ-02/" + file + ")"), file);
    if (file.endsWith(".json")) continue;
    assert.ok(file.endsWith(".webp") && data.length <= 600_000, file);
    const row = sheets.get(file);
    assert.equal(row.bytes, data.length, file);
    if (row.sha256) assert.equal(sha(data), row.sha256, file);
    sheets.delete(file);
  }
  assert.deepEqual([...sheets.keys()], []);
  assert.ok(bytes <= 40_000_000);
});

test("RQ-02 only the dev page loads the high set and the paired studio", () => {
  assert.match(read("smooth.html").toString(), /data-files="specimens\/clay\/hi\/"/);
  assert.doesNotMatch(read("index.html") + read("vite.config.ts"), /smooth|specimens\/clay\/hi/);
  const files = dir => readdirSync(new URL(dir, frontend), { recursive: true, withFileTypes: true })
    .filter(entry => entry.isFile()).map(entry => entry.parentPath + "/" + entry.name);
  for (const path of files("src/").filter(p => /\.[jt]sx?$/.test(p))) {
    const code = readFileSync(path, "utf8");
    if (path.replaceAll("\\", "/").includes("/src/kits/smooth/")) {
      assert.doesNotMatch(code, /Math\.random|specimens\//);
    } else assert.doesNotMatch(code, /kits\/smooth|specimens\/clay\/hi/);
  }
  const assets = files(folder).map(p => readFileSync(p));
  assert.ok(assets.reduce((sum, f) => sum + f.length, 0) <= 25_000_000);
  assert.equal(assets.length, families.length * 2);
  if (!existsSync(new URL("dist/", frontend))) return;
  const hashes = new Set(assets.map(sha));
  for (const path of files("dist/")) {
    assert.doesNotMatch(path.replaceAll("\\", "/"), /\/smooth[.-]|\/hi\/|\/kits\/smooth/);
    const bytes = readFileSync(path);
    assert.ok(!hashes.has(sha(bytes)), path);
    if (/\.(js|html|css)$/.test(path)) {
      assert.doesNotMatch(bytes.toString(), /smoothTrial|smooth-island|Play turntable|specimens\/clay\/hi/);
    }
  }
});
