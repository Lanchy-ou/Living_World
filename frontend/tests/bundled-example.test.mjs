// ACC-01 Gate 3 decision 4: the bundled example is the showcase replay, served from public/ and
// fetched when the Example button is pressed. It must stay byte-identical to the export and must
// not be compiled into the bundle. The browser check is capture-showcase.py, section `example`.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { relative } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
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
  assert.match(loader, /bundledExample\(EXAMPLE_NAME, EXAMPLE_URL\)/);
  assert.match(loader, /fetch\(url\)/);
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

// The fetch can fail for real (the file missing from a deployment, or blocked). The loader then
// rejects instead of parsing the error body, and the viewer gets its existing read error.
let server;
let loader;
let loadState;
before(async () => {
  server = await createServer({ configFile: false, server: { middlewareMode: true, watch: null }, appType: "custom" });
  loader = await server.ssrLoadModule("/src/replay/loader.ts");
  loadState = await server.ssrLoadModule("/src/p3/loadState.ts");
});
after(() => server?.close());

async function openExample(response) {
  const realFetch = globalThis.fetch;
  const requested = [];
  globalThis.fetch = async (url) => { requested.push(url); return response(); };
  try {
    const loaded = [];
    const errors = [];
    const { file } = loadState.createReplayWithSource(
      loader.getValidator().validateText,
      (bundle, name) => loaded.push({ bundle, name }),
      (error, name) => errors.push({ error, name }),
    );
    await file(loader.exampleFile);
    return { requested, loaded, errors };
  } finally {
    globalThis.fetch = realFetch;
  }
}

test("a failed example fetch rejects with the HTTP status and reaches the viewer as a read error", async () => {
  const notFound = () => new Response("<!doctype html><title>Not found</title>", { status: 404 });
  const realFetch = globalThis.fetch;
  globalThis.fetch = async () => notFound();
  try {
    await assert.rejects(loader.exampleFile.arrayBuffer(), /HTTP 404/);
  } finally {
    globalThis.fetch = realFetch;
  }
  const { requested, loaded, errors } = await openExample(notFound);
  assert.deepEqual(requested, [loader.EXAMPLE_URL]);
  assert.deepEqual(loaded, []);
  assert.equal(errors.length, 1);
  assert.equal(errors[0].name, loader.EXAMPLE_NAME);
  assert.equal(errors[0].error.kind, "file_read");
});

test("a served example loads the showcase replay", async () => {
  const { requested, loaded, errors } = await openExample(() => new Response(bytes));
  assert.deepEqual(requested, ["/examples/showcase-day1.json"]);
  assert.deepEqual(errors, []);
  assert.equal(loaded.length, 1);
  assert.equal(loaded[0].name, loader.EXAMPLE_NAME);
  assert.equal(loaded[0].bundle.frames.length, 145);
});
