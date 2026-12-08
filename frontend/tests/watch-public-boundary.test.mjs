import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { test } from "node:test";
import { makeLoader } from "../src/features/v2-inspection/import.ts";
import { dialogueRecord } from "../src/watch/dialogue.ts";
import { residentCard } from "../src/watch/resident.ts";
import { seekMarks } from "../src/watch/seek.ts";

const read = (path) => readFileSync(new URL(path, import.meta.url));
const schema = (name) => JSON.parse(read("../src/features/v2-inspection/generated/" + name + ".schema.json"));

test("CV-T06 a bound IA archive contributes no private field to cards, public records or marks", async () => {
  const archive = JSON.parse(gunzipSync(read("./fixtures/display-v2/short-inspection.json.gz")));
  const bundle = JSON.parse(archive.replay);
  const index = JSON.parse(archive.files["index.json"]);
  const files = Object.entries(archive.files).map(([name, body]) => new File([body], name));
  const load = makeLoader(schema("index"), schema("shard"));
  const source = { bundle, bytes: new TextEncoder().encode(archive.replay).buffer };
  const inspection = await load(files, source, index);
  const call = await inspection.read(index.calls[0].shard);
  const store = await inspection.read(index.stores[0].shard);
  // Use identified private fields from verified shards, distinct from public values.
  const privateFields = {
    promptFragment: call.parts[0].text,
    requestDigest: call.attempts[0].dispatch.request_sha256,
    privateThought: call.attempts[0].dispatch.sent.manifest.derived[0].text,
    memoryGist: store.records[0].gist,
  };
  const overlappingWords = "Remember the beach.";
  assert.ok(store.index_lines.some((line) => line.includes(overlappingWords)));
  const attached = { ...bundle, inspection };
  for (const { tick } of bundle.frames) {
    function watch(replay) {
      return {
        cards: replay.residents.map((r) => residentCard(replay, r, tick, replay.need_thresholds)),
        dialogue: dialogueRecord(replay.events, tick),
        timeline: seekMarks(replay.events, tick, "watch"),
      };
    }
    const model = watch(attached);
    assert.deepEqual(model, watch(bundle));
    const output = JSON.stringify(model);
    for (const [field, value] of Object.entries(privateFields)) {
      assert.ok(value.length > 0 && !archive.replay.includes(value), field);
      assert.ok(!output.includes(JSON.stringify(value).slice(1, -1)), field);
    }
    assert.equal(model.cards.find((c) => c.id === "ryan").ownWords.intention.text, overlappingWords);
    // The decision report at zero cannot supply a spoken line or a talk mark before emission.
    if (tick === 0) {
      assert.deepEqual(model.dialogue.entries, []);
      assert.deepEqual(model.timeline, []);
    } else {
      assert.deepEqual(model.dialogue.entries[0].words, { treatment: "verbatim", text: "明天见。" });
      assert.equal(model.timeline[0].tick, 1);
    }
  }
});
