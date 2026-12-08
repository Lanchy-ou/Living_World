// ACC-01 Gate 3 decision 4: the bundled example is the showcase replay, served from public/ and
// fetched when the Example button is pressed. It must stay byte-identical to the export and must
// not be compiled into the bundle. The browser check is capture-showcase.py, section `example`.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { relative } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { validator } from "./lib/env.mjs";

const here = (rel) => fileURLToPath(new URL(rel, import.meta.url));
const SHA256 = "eb322c7b3afb5d556497f373d845efbde84572b709695784931d536cd59a8f62";
const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");
const bytes = readFileSync(here("../public/examples/showcase-day1.json"));
const replay = JSON.parse(bytes.toString("utf8"));
// A recorded sentence from the showcase that no fixture or source file contains.
const marker = replay.self_reports.find((r) => r.resident_id === "ella" && r.reason).reason;

function files(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) =>
    entry.isDirectory() ? files(`${dir}/${entry.name}`) : [`${dir}/${entry.name}`]);
}

test("the bundled example is the ACC-01 showcase replay, byte for byte", () => {
  assert.equal(sha256(bytes), SHA256);
  const result = validator.validateText(bytes.toString("utf8"));
  assert.ok(result.ok, result.ok ? "" : result.error.message);
  assert.equal(result.bundle.replay_schema_version, "display/0.2");
  assert.equal(result.bundle.frames.length, 145);
  assert.deepEqual(result.bundle.residents.map((r) => r.id).sort(), ["ella", "mia", "ryan"]);
});

test("no source file imports the example; the loader fetches it by URL", () => {
  const sources = files(here("../src")).filter((f) => /\.(ts|tsx)$/.test(f) && !f.includes("/generated/"));
  const naming = sources.filter((f) => readFileSync(f, "utf8").includes("showcase-day1"));
  assert.deepEqual(naming.map((f) => relative(here(".."), f).replaceAll("\\", "/")), ["src/replay/loader.ts"]);
  const loader = readFileSync(here("../src/replay/loader.ts"), "utf8");
  assert.match(loader, /fetch\(EXAMPLE_URL\)/);
  assert.doesNotMatch(loader, /^import [^\n]*(showcase-day1|fixtures\/display-v2)[^\n]*$/m);
  for (const file of sources) assert.ok(!readFileSync(file, "utf8").includes(marker), `${file} holds showcase text`);
});

const dist = here("../dist");
test("the built bundle leaves the example out and serves it unchanged", { skip: !existsSync(dist) && "no dist: run the build first" }, () => {
  assert.equal(sha256(readFileSync(`${dist}/examples/showcase-day1.json`)), SHA256);
  const code = files(`${dist}/assets`).filter((f) => /\.(js|css)$/.test(f));
  assert.ok(code.length > 0);
  for (const file of code) assert.ok(!readFileSync(file, "utf8").includes(marker), `${file} holds showcase text`);
});
