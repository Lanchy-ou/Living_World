// Synthetic IA directory for FE-05's Debug checks, bound to the bundled example replay.
// Packets reuse the recorded tick-0 packets of short-inspection.json.gz with their boundary,
// delivery ID and utterance feedback rewritten; submissions reuse its recorded submission shape.
// Run `node tests/lib/debug-ia.mjs <directory>` to write replay.json and ia/*.json for a browser.
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { gunzipSync } from "node:zlib";
import { canonicalJson } from "../../src/p3/encoding.ts";

const here = (rel) => fileURLToPath(new URL(rel, import.meta.url));
const sha = (text) => createHash("sha256").update(text).digest("hex");

/** Words only present in the IA, to check that Watch never shows them (CV-T06). */
export const PRIVATE_SENTINEL = "failed-speech-sentinel-7f3a";

export const SPEECH = {
  failed: { actor: "ella", boundary: 1, code: "OUT_OF_HEARING" },
  noFeedback: { actor: "mia", boundary: 2 },
  spoken: { actor: "ryan", boundary: 1, utteranceId: "p1_07_mechanics:utterance:0000000002:000000" },
  orphanFeedback: { actor: "mia", boundary: 4, code: "DIALOGUE_LIMIT" },
};

export function buildDebugIA() {
  const archive = JSON.parse(gunzipSync(readFileSync(here("../fixtures/display-v2/short-inspection.json.gz"))));
  const recordedIndex = JSON.parse(archive.files["index.json"]);
  const recorded = (ref) => JSON.parse(archive.files[ref.parts[0].name]);
  const bundle = JSON.parse(readFileSync(here("../fixtures/display-v2/replay.json"), "utf-8"));
  bundle.self_reports = [];
  const replay = JSON.stringify(bundle);
  const runId = bundle.run_id;
  const files = [];

  function shard(family, id, value) {
    const body = canonicalJson({ family, ...value });
    const name = sha(canonicalJson([family, id])) + ".1.json";
    files.push({ name, text: body });
    return { family, id, sha256: sha(body), parts: [{ name, sha256: sha(body), size: Buffer.byteLength(body) }] };
  }

  const template = recorded(recordedIndex.attempts).submissions.find((s) => s.utterance !== null);
  function submission(actor, boundary, utterance) {
    const turn = `${actor}:t${String(boundary).padStart(6, "0")}`;
    return { ...structuredClone(template), actor_id: actor, observed_tick: boundary, turn_id: turn,
      action: { kind: "continue" }, utterance };
  }
  const say = (addressee, text) => ({ addressee_id: addressee, in_reply_to: null, speech_act: "statement", terms: null, text });
  const submissions = [
    submission(SPEECH.spoken.actor, SPEECH.spoken.boundary, say(null, "明天见。")),
    submission(SPEECH.failed.actor, SPEECH.failed.boundary, say("mia", PRIVATE_SENTINEL + " meet at the spring")),
    submission(SPEECH.noFeedback.actor, SPEECH.noFeedback.boundary, say("ella", "Wait for me.")),
  ];

  const packets = new Map(recordedIndex.deliveries.map((ref) => {
    const value = recorded(ref);
    return [value.packet.actor_id, value];
  }));
  function delivery(actor, tick, feedback) {
    const value = structuredClone(packets.get(actor));
    const id = `${runId}:perception:${String(tick).padStart(10, "0")}:${actor}`;
    value.packet.delivery_id = id;
    value.packet.observed_tick = tick;
    value.packet.perception.tick = tick;
    value.packet.perception.last_utterance_feedback = feedback;
    delete value.family;
    return shard("deliveries", id, value);
  }
  const deliveries = [
    delivery(SPEECH.failed.actor, SPEECH.failed.boundary + 1, { utterance_id: null, failure_code: SPEECH.failed.code }),
    delivery(SPEECH.spoken.actor, SPEECH.spoken.boundary + 1, { utterance_id: SPEECH.spoken.utteranceId, failure_code: null }),
    delivery(SPEECH.orphanFeedback.actor, SPEECH.orphanFeedback.boundary + 1,
      { utterance_id: null, failure_code: SPEECH.orphanFeedback.code }),
  ];

  const index = {
    inspection_schema_version: "ia/0.1", run_id: runId, final_tick: bundle.frames.at(-1).tick,
    replay_sha256: sha(replay), manifest_sha256: "0".repeat(64), arm: "on", pack_ids: [],
    residents: bundle.residents.map((r) => ({ resident_id: r.id, profile_id: "fixture" })),
    decisions: [], calls: [], stores: [], consolidations: [], revisions: [], evidence_writes: [], deliveries,
    metrics: shard("metrics", "metrics", { instances: [], content_checks: [], checked_parts: [],
      resident_analysis: { packs: [], residents: [], learning: [], skills: [], uses: [], periods: [], consolidations: [] } }),
    time_use: shard("time_use", "time_use", { intervals: [] }),
    cost: shard("cost", "cost", { attempts: [] }),
    attempts: shard("attempts", "attempts", { events: [], submissions }),
  };
  files.push({ name: "index.json", text: canonicalJson(index) });
  return { bundle, replay, index, files };
}

/** Browser `File` objects for `inspectionRouter`, plus the replay source it binds to. */
export function asImport({ replay, files }) {
  return {
    files: files.map((f) => new File([f.text], f.name)),
    source: { bundle: JSON.parse(replay), bytes: new TextEncoder().encode(replay).buffer },
  };
}

if (process.argv[1] === fileURLToPath(import.meta.url) && process.argv[2]) {
  const { replay, files } = buildDebugIA();
  const out = process.argv[2];
  mkdirSync(join(out, "ia"), { recursive: true });
  writeFileSync(join(out, "replay.json"), replay);
  for (const f of files) writeFileSync(join(out, "ia", f.name), f.text);
  console.log("Wrote", files.length, "IA files and replay.json to", out);
}
