import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { gunzipSync } from "node:zlib";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { inspectionRouter, makeLoader } from "../src/features/v2-inspection/import.ts";

const schema = name => JSON.parse(readFileSync(new URL(
  "../src/features/v2-inspection/generated/" + name + ".schema.json", import.meta.url)));

test("EV-02 ordinary import opens the Python-exported resident evidence and section costs", async () => {
  const fixture = JSON.parse(gunzipSync(readFileSync(new URL(
    "./fixtures/display-v2/short-inspection.json.gz", import.meta.url))));
  const files = Object.entries(fixture.files).map(([name, text]) => new File([text], name));
  let state;
  const router = inspectionRouter(makeLoader(schema("index"), schema("shard")), next => { state = next; });
  await router.select(files, { bundle: JSON.parse(fixture.replay), bytes: await new Blob([fixture.replay]).arrayBuffer() });
  assert.equal(state.status, "ready", state.message);
  const inspection = state.value;
  const server = await createServer({ configFile: false, server: { middlewareMode: true, watch: null },
    appType: "custom", esbuild: { jsx: "automatic" } });
  try {
    const { InspectionDetail } = await server.ssrLoadModule("/src/features/v2-inspection/Viewer.tsx");
    async function display(ref) {
      const value = await inspection.read(ref);
      const html = renderToStaticMarkup(createElement(InspectionDetail, {
        value, source: ref, inspection, follow() {}, seek() {},
      }));
      return { value, html };
    }
    const [report] = JSON.parse(fixture.replay).self_reports;
    const decision = await display(inspection.index.decisions.find(d => d.turn_id === report.turn_id).shard);
    const call = await display(inspection.index.calls.find(c => c.call_id === report.call_id).shard);
    assert.equal(call.value.outcome, "adopted");
    assert.equal(call.value.call_kind, "decision_after_recall");
    const [binding] = call.value.adopted_citations;
    const [fragment] = binding.valid[0].fragments;
    const part = call.value.parts.find(p => p.sha256 === fragment.sha256);
    assert.match(decision.html, /Cited · m:ryan:1/);
    assert.ok(part.text.length > 0 && !fixture.replay.includes(part.text));
    const metrics = await display(inspection.index.metrics);
    const analysis = metrics.value.resident_analysis;
    const use = analysis.uses[0];
    const resident = analysis.residents.find(r => r.resident_id === use.resident_id);
    assert.ok(metrics.html.includes("Prior-day dispatches · " + resident.prior_day_uses));
    assert.ok(metrics.html.includes("Self-found skills · " + resident.self_found_skills));
    assert.ok(metrics.html.includes("Store v" + use.before_version + " → v" + use.after_version));
    for (const source of use.links) {
      assert.ok(metrics.html.includes(source.label));
      const refs = inspection.index[source.family];
      const target = refs.map(r => r.shard ?? r).find(r => r.id === source.id);
      assert.equal((await inspection.read(target)).family, source.family);
    }
    const cost = await display(inspection.index.cost);
    const row = cost.value.contexts.find(c => c.call_id === use.call_id);
    assert.ok(cost.html.includes("Full / sent · " + row.full_tokens + " / " + row.sent_tokens));
    for (const section of row.sections) {
      assert.ok(cost.html.includes("<td>" + section.section + "</td><td>" + section.tokens +
        "</td><td>" + section.share + "</td><td>" + section.estimated_input_pico_cny + "</td>"));
    }
    assert.ok(cost.html.includes("Total paid · 0 pico-CNY"));
    assert.ok(cost.html.includes(cost.value.attempts[0].missing_usage_reason));
  } finally {
    await server.close();
  }
});
