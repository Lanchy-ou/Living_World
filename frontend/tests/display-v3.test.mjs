// display/0.3 in Watch (DE-04b): version gating, per-version schemas, the entity cross-field
// rules of display-envelope-v0.3 §2, the bundled craft run and the scripted labels.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { gunzipSync } from "node:zlib";
import { createServer } from "vite";
import { inspectionRouter, makeLoader } from "../src/features/v2-inspection/import.ts";
import { messages } from "../src/i18n/watch.ts";
import { lineText } from "../src/panels/eventView.ts";
import { createReplayLoadCoordinator, readReplayFile } from "../src/replay/loadCoordinator.ts";
import { ReplayStore } from "../src/replay/store.ts";
import { frameEntities } from "../src/replay/types.ts";
import { lineContent } from "../src/watch/dialogue.ts";
import { residentCard } from "../src/watch/resident.ts";
import { exampleText, validator } from "./lib/env.mjs";

const here = (rel) => fileURLToPath(new URL(rel, import.meta.url));
const craftBytes = readFileSync(here("../public/examples/craft-scripted.json"));
const craftText = craftBytes.toString("utf8");
const compatText = readFileSync(here("./fixtures/display-v3/compat.json"), "utf8");
const dialogueText = readFileSync(here("./fixtures/display-v2/dialogue.json"), "utf8");
const showcaseText = readFileSync(here("../public/examples/showcase-day1.json"), "utf8");
const craft = () => JSON.parse(craftText);

function refusal(value) {
  const result = validator.validateValue(value);
  assert.equal(result.ok, false, "expected a refusal");
  return result.error;
}

test("Watch opens both bundled examples and the 0.2 files it opened before", () => {
  for (const text of [showcaseText, exampleText, dialogueText, compatText, craftText]) {
    const result = validator.validateText(text);
    assert.ok(result.ok, result.ok ? "" : result.error.message);
  }
});

test("the craft example is the scripted M13 craft run at display/0.3", () => {
  const b = validator.validateText(craftText).bundle;
  assert.equal(b.replay_schema_version, "display/0.3");
  assert.equal(b.run_id, "craft-201486072");
  assert.equal(b.frames.length, 127);
  assert.deepEqual(b.residents.map((r) => [r.id, r.control]), [["ella", "script"], ["mia", "script"], ["ryan", "script"]]);
  assert.deepEqual(b.self_reports, []);
  assert.ok(b.events.every((e) => e.llm_call_id === null && e.type !== "utterance_spoken"));
  const rows = b.frames.flatMap((f) => frameEntities(f).map((row) => ({ tick: f.tick, row })));
  const of = (archetype) => rows.filter(({ row }) => row.archetype_id === archetype);
  assert.equal(new Set(of("deposit").map(({ row }) => row.id)).size, 10);
  const words = (list, property) => [...new Set(list.map(({ row }) =>
    row.descriptors.find((d) => d.property_id === property)?.value))];
  assert.deepEqual(words(of("campfire"), "fire_state"), ["burning", "embers"]);
  assert.equal(of("campfire").length, 17);
  assert.deepEqual(words(of("shelter_site"), "progress"), ["started", "halfway", "nearly_done"]);
  assert.equal(of("shelter_site").length, 27);
  assert.equal(of("shelter").length, 7);
  assert.ok(rows.some(({ row }) => row.where.kind === "in"));
  for (const archetype of ["stone", "flint_nodule", "sharp_flake", "branch", "vine", "grass_tuft", "cord",
    "clay_lump", "unfired_pot", "clay_pot", "stone_axe"])
    assert.ok(of(archetype).length > 0, archetype);
  // Rows carry public words only: no owners, lineage, ticks or component values.
  for (const { row } of rows) {
    assert.deepEqual(Object.keys(row), ["id", "kind", "archetype_id", "material_id", "quantity", "where", "position", "descriptors"]);
    for (const d of row.descriptors) assert.equal(typeof d.value, "string");
  }
});

test("a compat-v1 export at 0.3 is its 0.2 file with the version and empty rows", () => {
  const v3 = JSON.parse(compatText);
  const v2 = JSON.parse(exampleText);
  assert.ok(v3.frames.every((f) => Array.isArray(f.entities) && f.entities.length === 0));
  for (const f of v3.frames) delete f.entities;
  v3.replay_schema_version = "display/0.2";
  assert.deepEqual(v3, v2);
});

test("each version is checked against its own schema", () => {
  const v2WithRows = JSON.parse(exampleText);
  v2WithRows.frames[0].entities = [];
  assert.equal(refusal(v2WithRows).kind, "schema");
  const v2Script = JSON.parse(exampleText);
  v2Script.residents[0].control = "script";
  assert.equal(refusal(v2Script).kind, "schema");
  const v3WithoutRows = JSON.parse(compatText);
  delete v3WithoutRows.frames[3].entities;
  assert.equal(refusal(v3WithoutRows).kind, "schema");
  const v3Store = craft();
  frameEntities(v3Store.frames[100])[0].where.kind = "store";
  assert.equal(refusal(v3Store).kind, "schema");
});

test("the refusal text names both supported versions", () => {
  assert.equal(refusal({ replay_schema_version: "display/0.4" }).message,
    "Unsupported replay version ‘display/0.4’. This viewer supports display/0.2 and display/0.3.");
  assert.equal(refusal({}).message, "Missing or invalid replay version.");
  assert.match(refusal({ replay_schema_version: "0.1" }).message, /retired 0\.1 display format/);
});

// Find a frame and row to break, in a fresh copy of the craft run.
function edit(mutate) {
  const b = craft();
  mutate(b);
  return b;
}
const rowOf = (b, archetype, kind) => {
  for (const f of b.frames) {
    const row = f.entities.find((r) => r.archetype_id === archetype && (kind === undefined || r.where.kind === kind));
    if (row) return { f, row };
  }
  throw new Error(`no ${archetype} row`);
};
const itemRow = (where) => ({
  id: "e:00000000000000ff", kind: "item", archetype_id: "fruit", material_id: null, quantity: 1, where,
  position: { x: 0, y: 0 }, descriptors: [],
});
function insertRow(frame, row) {
  frame.entities.push(row);
  frame.entities.sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
}

const CROSS_FIELD = {
  "rule 1: a row id differs from residents, trees and corpses": (b) => {
    const { f } = rowOf(b, "deposit");
    insertRow(f, { ...structuredClone(f.entities[0]), id: b.frames[0].fruit_trees[0].id });
  },
  "rule 2: an id keeps its kind, archetype and material": (b) => {
    const { row } = rowOf(b, "vine");
    row.material_id = "grass";
  },
  "rule 3: no fruit tree row": (b) => {
    rowOf(b, "deposit").row.archetype_id = "fruit_tree";
  },
  "rule 3: fruit or the canteen only inside a process": (b) => {
    const { f, row } = rowOf(b, "stone", "tile");
    insertRow(f, { ...itemRow(row.where), position: row.position });
  },
  "rule 4: a row lies on the map": (b) => {
    const { row } = rowOf(b, "deposit");
    row.position = { x: b.map.width, y: 0 };
    row.where.id = `${b.map.width},0`;
  },
  "rule 4: a tile row's id is its position": (b) => {
    rowOf(b, "deposit").row.where.id = "0,0";
  },
  "rule 4: a held row is at its holder": (b) => {
    const { row } = rowOf(b, "sharp_flake", "held");
    row.position = { x: row.position.x + 1, y: row.position.y };
  },
  "rule 4: a held row names a roster resident": (b) => {
    rowOf(b, "sharp_flake", "held").row.where.id = "nobody";
  },
  "rule 4: contents lie in a process row of the same frame": (b) => {
    const { f, row } = rowOf(b, "branch", "in");
    row.where.id = f.entities.find((r) => r.archetype_id === "deposit").id;
  },
  "rule 4: contents share their process row's position": (b) => {
    const { row } = rowOf(b, "branch", "in");
    row.position = { x: row.position.x, y: row.position.y + 1 };
  },
  "rule 5: a canteen row leaves the 0.2 canteen members null": (b) => {
    const { f, row } = rowOf(b, "shelter_site");
    insertRow(f, { ...itemRow({ kind: "in", id: row.id }), archetype_id: "canteen", position: row.position });
    f.ground_canteen = { position: row.position, servings: 0 };
  },
  "rows are unique and ordered by id": (b) => {
    const { f } = rowOf(b, "deposit");
    f.entities.reverse();
  },
  "descriptors are unique and ordered": (b) => {
    rowOf(b, "deposit").row.descriptors.reverse();
  },
  "quantity is set exactly for items": (b) => {
    rowOf(b, "deposit").row.quantity = 1;
  },
};

// The refusal each case must give, so a case cannot pass on an unrelated rule.
const EXPECTED = [
  /shares an id with a resident, tree or corpse/, /changes kind, archetype or material/,
  /duplicates a 0\.2 member/, /duplicates a 0\.2 member/, /^coords: row .* outside the map/,
  /is not where its place says/, /is not where its place says/, /is not where its place says/,
  /is not where its place says/, /is not where its place says/, /canteen row leaves the 0\.2 canteen members null/,
  /entity row id must be sorted/, /descriptor of .* must be sorted/, /quantity exactly when it is an item/,
];

test("each 0.3 cross-field rule refuses a file that breaks it", () => {
  Object.entries(CROSS_FIELD).forEach(([name, mutate], index) => {
    const error = refusal(edit(mutate));
    assert.equal(error.kind, "cross_field", `${name}: ${error.message}`);
    assert.match(error.message, EXPECTED[index], name);
  });
});

test("fruit and the canteen inside a process are accepted as rows", () => {
  const b = edit((b) => {
    const { f, row } = rowOf(b, "shelter_site");
    insertRow(f, { ...itemRow({ kind: "in", id: row.id }), position: row.position });
    insertRow(f, { ...itemRow({ kind: "in", id: row.id }), id: "e:00000000000000fe", archetype_id: "canteen", position: row.position });
    for (const r of f.residents) r.canteen_servings = null;
  });
  assert.ok(validator.validateValue(b).ok);
});

test("a refused 0.3 file keeps the previous replay and tick", async () => {
  const store = new ReplayStore();
  const errors = [];
  const request = createReplayLoadCoordinator({
    onLoad: (bundle, name) => store.load(bundle, name),
    onError: (error) => errors.push(error),
  });
  const load = (name, text) => request(name, () => readReplayFile({ text: async () => text }, validator.validateText));
  await load("craft-scripted.json", craftText);
  store.seek(90);
  const before = store.getState();
  for (const [name, mutate] of Object.entries(CROSS_FIELD)) {
    await load(`${name}.json`, JSON.stringify(edit(mutate)));
    assert.equal(store.getState(), before, name);
  }
  assert.equal(errors.length, Object.keys(CROSS_FIELD).length);
  assert.equal(store.getState().currentTick, 90);
  assert.equal(store.getState().fileName, "craft-scripted.json");
});

// A script resident's line, built from the recorded dialogue fixture as a 0.3 file.
function scriptedDialogue() {
  const b = JSON.parse(dialogueText);
  b.replay_schema_version = "display/0.3";
  for (const f of b.frames) f.entities = [];
  for (const r of b.residents) if (r.control === "rule") r.control = "script";
  for (const e of b.events)
    if (e.type === "utterance_spoken" && e.speech_origin === "rule") e.speech_origin = "script";
  return b;
}

test("script speech appears exactly for script residents", () => {
  const b = scriptedDialogue();
  assert.ok(validator.validateValue(b).ok);
  const line = b.events.find((e) => e.type === "utterance_spoken" && e.speech_origin === "script");
  line.speech_origin = "rule";
  assert.equal(refusal(b).rule, "utterance_refs");
  const model = scriptedDialogue();
  model.events.find((e) => e.type === "utterance_spoken" && e.speech_origin === "model").speech_origin = "script";
  assert.equal(refusal(model).rule, "utterance_refs");
  const reports = scriptedDialogue();
  reports.self_reports[0].resident_id = reports.residents.find((r) => r.control === "script").id;
  assert.equal(refusal(reports).rule, "self_reports");
});

test("Watch labels script residents and their lines as scripted, never as model", () => {
  const b = validator.validateText(craftText).bundle;
  for (const language of ["zh", "en"]) {
    const card = residentCard(b, b.residents[0], 0, b.need_thresholds, language);
    assert.equal(card.controllerLabel, messages[language].control.script);
    assert.notEqual(card.controllerLabel, messages[language].control.model);
  }
  assert.equal(messages.en.control.script, "Scripted resident");
  assert.equal(messages.zh.control.script, "脚本居民");
  const d = scriptedDialogue();
  const line = d.events.find((e) => e.type === "utterance_spoken" && e.speech_origin === "script");
  line.payload.text = "";
  for (const language of ["zh", "en"]) {
    const content = lineContent(line, language);
    assert.equal(content.origin, "script");
    assert.equal(content.words.treatment, "template");
    assert.equal(content.words.label, messages[language].scriptTemplate);
  }
  assert.match(lineText(line), /script · Script template/);
});

const dist = here("../dist");
test("the build serves the craft example unchanged", { skip: !existsSync(dist) && "no dist: run the build first" }, () => {
  assert.ok(readFileSync(`${dist}/examples/craft-scripted.json`).equals(craftBytes));
});

// The second example is fetched on demand, like the first, and offered in the picker.
let server;
let loader;
before(async () => {
  server = await createServer({ configFile: false, server: { middlewareMode: true, watch: null }, appType: "custom" });
  loader = await server.ssrLoadModule("/src/replay/loader.ts");
});
after(() => server?.close());

test("the craft example is fetched only when picked, and a failed fetch is a read error", async () => {
  const realFetch = globalThis.fetch;
  const requested = [];
  try {
    globalThis.fetch = async (url) => { requested.push(url); return new Response(craftBytes); };
    const file = loader.exampleAsFile(loader.craftExampleFile);
    assert.equal(file.name, loader.CRAFT_EXAMPLE_NAME);
    assert.deepEqual(requested, []);
    const text = new TextDecoder().decode(await file.arrayBuffer());
    assert.deepEqual(requested, ["/examples/craft-scripted.json"]);
    assert.ok(loader.getValidator().validateText(text).ok);
    globalThis.fetch = async () => new Response("missing", { status: 404 });
    await assert.rejects(loader.exampleAsFile(loader.craftExampleFile).arrayBuffer(), /HTTP 404/);
  } finally {
    globalThis.fetch = realFetch;
  }
  const controls = readFileSync(here("../src/controls/LoadControls.tsx"), "utf8");
  assert.match(controls, /onFile\(exampleAsFile\(craftExampleFile\)\)/);
  for (const language of ["zh", "en"]) assert.ok(messages[language].craftExample && messages[language].craftExampleTitle);
});

// Inspection binds to the replay's digest, run, final tick and roster in either version.
async function importInspection(version, replayText = null) {
  const fixture = JSON.parse(gunzipSync(readFileSync(here(`./fixtures/display-${version}/short-inspection.json.gz`))));
  const replay = replayText ?? fixture.replay;
  const schema = (name) => JSON.parse(readFileSync(here(`../src/features/v2-inspection/generated/${name}.schema.json`)));
  let state;
  const router = inspectionRouter(makeLoader(schema("index"), schema("shard")), (next) => { state = next; });
  const files = Object.entries(fixture.files).map(([name, text]) => new File([text], name));
  await router.select(files, { bundle: JSON.parse(replay), bytes: await new Blob([replay]).arrayBuffer() });
  return state;
}

test("inspection imports against a 0.2 and a 0.3 replay", async () => {
  for (const version of ["v2", "v3"]) {
    const state = await importInspection(version);
    assert.equal(state.status, "ready", `${version}: ${state.message}`);
  }
  const v3 = JSON.parse(gunzipSync(readFileSync(here("./fixtures/display-v3/short-inspection.json.gz")))).replay;
  const other = JSON.parse(v3);
  other.replay_schema_version = "display/0.4";
  const refused = await importInspection("v3", JSON.stringify(other));
  assert.equal(refused.status, "error");
  assert.match(refused.message, /requires a display\/0\.2 or display\/0\.3 replay/);
});
