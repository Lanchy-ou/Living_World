import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { isDelivery, describeTerms } from "../src/panels/eventView.ts";
import { example, validator } from "./lib/env.mjs";

const dialogue = () =>
  JSON.parse(readFileSync(new URL("./fixtures/display-v2/dialogue.json", import.meta.url)));
const spoken = (b, act) =>
  b.events.find((e) => e.type === "utterance_spoken" && e.payload.speech_act === act);
test("earlier proposal, hearing and acceptance references are typed", () => {
  for (const [kind, field] of [
    ["utterance_spoken", "in_reply_to"],
    ["utterance_heard", "utterance_id"],
    ["agreement_accepted", "proposal_id"],
    ["agreement_accepted", "acceptance_id"],
  ]) {
    const b = dialogue();
    const e = kind === "utterance_spoken" ? spoken(b, "refuse") : b.events.find((e) => e.type === kind);
    e.payload[field] = b.events[0].event_id;
    assert.equal(
      validator.validateValue(b).error.rule,
      kind === "agreement_accepted" ? "agreement_refs" : "utterance_refs",
    );
  }
  for (const what of [
    { kind: "give_item", item: { item_id: "canteen_01" } },
    { kind: "give_item", item: { archetype_id: "fruit", quantity: 2 } },
    { kind: "return_item", item_id: "canteen_01" },
    { kind: "be_at", position: { x: 2, y: 1 } },
    { kind: "contribute", process_id: "site", work_ticks: 2 },
  ]) {
    const b = dialogue();
    for (const e of b.events) if (e.payload.terms) Object.assign(e.payload.terms, { what, due_tick: 8 });
    assert.ok(validator.validateValue(b).ok, what.kind);
    assert.match(describeTerms(spoken(b, "propose").payload.terms), /ryan → ella/);
    spoken(b, "propose").payload.terms.what = { kind: what.kind };
    assert.equal(validator.validateValue(b).error.kind, "schema");
  }
});

test("an acceptance precedes one physical delivery", () => {
  const b = dialogue();
  const acceptance = spoken(b, "accept");
  assert.equal(acceptance.intent_id, null);
  const [give] = b.events.filter((e) => e.type === "item_transferred" && isDelivery(e));
  assert.equal(give.tick, acceptance.tick + 1);
  const held = (tick) => b.frames[tick].residents.filter((r) => r.canteen_servings !== null).map((r) => r.id);
  assert.deepEqual(held(acceptance.tick), ["ryan"]);
  assert.deepEqual(held(give.tick), ["ella"]);
  for (const via of ["pick_up", "drop"])
    assert.equal(isDelivery({ ...give, payload: { ...give.payload, via } }), false);
});

test("Watch DOM attributes reports, quotes the linked proposal and keeps broadcasts separate", async () => {
  const server = await createServer({
    configFile: false,
    server: { middlewareMode: true, hmr: false, watch: null },
    appType: "custom",
    esbuild: { jsx: "automatic" },
  });
  try {
    const { Dialogue } = await server.ssrLoadModule("/src/panels/Dialogue.tsx");
    const { SelfReports } = await server.ssrLoadModule("/src/panels/SelfReports.tsx");
    const b = dialogue();
    const html = (tick) => renderToStaticMarkup(createElement(Dialogue, { bundle: b, tick }));
    assert.equal(html(0), "");
    const discussion = html(5);
    assert.equal((discussion.match(/<summary>/g) ?? []).length, 2);
    assert.match(discussion, /Broadcast/);
    assert.match(discussion, /Reply to ella · rule · Rule template/);
    assert.match(discussion, /Reply to ella · rule · “Another request”/);
    assert.match(discussion, /ryan · fallback · Rule template/);
    assert.match(discussion, /ryan · model · Empty text/);
    assert.match(discussion, /Heard by ella, mia/);
    assert.match(
      renderToStaticMarkup(createElement(Dialogue, { bundle: example(), tick: 1 })),
      /Heard by nobody/,
    );
    const panel = (tick) =>
      renderToStaticMarkup(createElement(SelfReports, { bundle: b, resident: b.residents[2], tick }));
    assert.match(panel(0), /Fetch water/);
    assert.match(panel(0), /The bottle is here/);
    assert.match(panel(1), /cleared/);
    assert.doesNotMatch(panel(1), /The bottle is here|Fetch water/);
    assert.match(panel(0), /The bottle is here/);
    assert.doesNotMatch(panel(2) + discussion, /private-fragment-id|failed speech only/);
  } finally {
    await server.close();
  }
});
