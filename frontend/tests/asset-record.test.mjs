import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";

const clay = new URL("../public/clay/", import.meta.url);
// The library and the poses: read by the dev-only specimen gallery, not copied by `vite build`.
const specimens = new URL("../specimens/clay/", import.meta.url);
const reader = dir => name => readFileSync(new URL(name, dir));
const fields = ["file", "licence", "script", "sha256", "triangles"];
function verify(entry, load) {
  // The library's record also carries its catalogue and the pose file's its figures;
  // library.test.mjs and poses.test.mjs check those rows.
  const rows = { "library.glb": "specimens", "poses.glb": "figures" }[entry.file];
  assert.deepEqual(Object.keys(entry).sort(), rows ? [...fields, rows].sort() : fields);
  assert.equal(entry.licence, "project original");
  assert.equal(createHash("sha256").update(load(entry.file)).digest("hex"), entry.sha256);
  assert.ok(Number.isSafeInteger(entry.triangles) && entry.triangles > 0);
  assert.ok(readFileSync(new URL("../../" + entry.script, import.meta.url)).length);
}

test("CV-T20 every clay GLB has a matching original asset record", () => {
  for (const dir of [clay, specimens]) {
    const read = reader(dir);
    const files = readdirSync(dir);
    const records = files.filter(name => name.endsWith(".record.json")).flatMap(name => JSON.parse(read(name)));
    assert.deepEqual(records.map(entry => entry.file).sort(), files.filter(name => name.endsWith(".glb")).sort());
    for (const entry of records) verify(entry, read);
  }
});

test("CV-T20 rejects a changed byte or a missing GLB", () => {
  const read = reader(clay);
  const [entry] = JSON.parse(read("props.record.json"));
  const changed = read(entry.file);
  changed[changed.length - 1] ^= 1;
  assert.throws(() => verify(entry, () => changed), assert.AssertionError);
  assert.throws(() => verify({ ...entry, file: "missing.glb" }, read), { code: "ENOENT" });
});
