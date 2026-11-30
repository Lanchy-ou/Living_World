import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { dialogueRecord, lineContent, termsSlip } from "../src/watch/dialogue.ts";
import { seekMarks } from "../src/watch/seek.ts";

const fixture = JSON.parse(readFileSync(new URL("./fixtures/display-v2/dialogue.json", import.meta.url)));
const record = (tick) => dialogueRecord(fixture.events, tick, "en");

test("CV-T05 public records, hearings and pair headers follow the admitted tick/sequence order", () => {
  const {
    entries,
    threads: [pair, broadcast],
    latest,
  } = record(5);
  assert.deepEqual(
    entries.map((e) => [e.tick, e.seq]),
    [
      [1, 4],
      [1, 7],
      [2, 2],
      [2, 5],
      [3, 3],
      [4, 2],
      [5, 3],
    ],
  );
  assert.deepEqual(latest, entries.slice(-2));
  assert.deepEqual([pair.participants, pair.firstTick, pair.lastTick], [["ella", "ryan"], 1, 5]);
  assert.deepEqual(
    pair.lines.map((line) => line.tick),
    [1, 2, 4, 5],
  );
  assert.deepEqual(pair.listeners, ["mia", "ryan", "ella"]);
  assert.deepEqual([broadcast.participants, broadcast.lines[0].listeners], [["ryan"], ["ella", "mia"]]);
  const spoken = fixture.events.filter((e) => e.type === "utterance_spoken");
  const missingHearings = dialogueRecord(spoken, 1);
  assert.deepEqual(missingHearings.entries[0].listeners, []);
  assert.equal(missingHearings.entries[0].addressee, "ryan");
  const anotherBroadcast = {
    ...spoken[1],
    event_id: "broadcast-2",
    seq_in_tick: 12,
    payload: { ...spoken[1].payload, utterance_id: "broadcast-2" },
  };
  assert.equal(dialogueRecord([spoken[1], anotherBroadcast], 1).threads.length, 2);
  assert.deepEqual(record(0).entries, []);
  assert.equal(record(1).threads[0].lastTick, 1);
  assert.deepEqual(record(1).latest, entries.slice(0, 2));
});

test("CV-T05 verbatim, template and act-only lines retain their treatment inside replies", () => {
  for (const lang of ["zh", "en"]) {
    const [proposal, broadcast, accept, , , request, refuse] = dialogueRecord(
      fixture.events,
      5,
      lang,
    ).entries;
    assert.equal(proposal.words.treatment, "template");
    assert.equal(proposal.words.label, lang === "en" ? "Template" : "模板");
    assert.ok(proposal.words.text.includes(proposal.terms.text));
    assert.deepEqual(broadcast.words, { treatment: "actOnly" });
    assert.equal(broadcast.actLabel, lang === "en" ? "Statement" : "陈述");
    for (const [reply, original] of [
      [accept, proposal],
      [refuse, request],
    ]) {
      assert.equal(reply.reply.treatment, "reply");
      const preview = reply.reply.line;
      assert.deepEqual(
        [preview.id, preview.act, preview.words, preview.terms],
        [original.id, original.act, original.words, original.terms],
      );
    }
    assert.deepEqual(request.words, { treatment: "verbatim", text: "Another request" });
    assert.deepEqual(accept.words, { treatment: "verbatim", text: "好。" });
    assert.equal(refuse.origin, "fallback");
    assert.equal(refuse.words.treatment, "template");
    const row = fixture.events.find((e) => e.type === "utterance_spoken");
    for (const origin of ["model", "fallback", "rule"]) {
      const exact = " \t岛  ";
      assert.deepEqual(
        lineContent({ ...row, speech_origin: origin, payload: { ...row.payload, text: exact } }, lang).words,
        { treatment: "verbatim", text: exact },
      );
    }
  }
});

test("CV-T05 terms take direction from the roles, localize all obligations and preserve optional dates", () => {
  const proposal = record(1).entries[0];
  assert.equal(proposal.speaker, "ella");
  assert.deepEqual([proposal.terms.promisor_id, proposal.terms.promisee_id], ["ryan", "ella"]);
  for (const [what, en, zh] of [
    [{ kind: "give_item", item: { item_id: "flask:1" } }, "Give flask:1", "给予 flask:1"],
    [{ kind: "give_item", item: { archetype_id: "fruit", quantity: 3 } }, "Give 3 × fruit", "给予 3 × fruit"],
    [{ kind: "return_item", item_id: "flask:2" }, "Return flask:2", "归还 flask:2"],
    [{ kind: "be_at", position: { x: 2, y: 1 } }, "Be at (2, 1)", "到达 (2, 1)"],
    [
      { kind: "contribute", process_id: "site:4", work_ticks: 5 },
      "Contribute 5 ticks to site:4",
      "为 site:4 工作 5 刻",
    ],
  ]) {
    const terms = { promisor_id: "ryan", promisee_id: "ella", what, due_tick: 8 };
    for (const [language, expected] of [
      ["en", en],
      ["zh", zh],
    ]) {
      const slip = termsSlip(terms, language);
      assert.equal(slip.obligation, expected);
      assert.equal(slip.due, language === "en" ? "Due at tick 8" : "到期时刻 8");
      assert.equal(slip.text, ["ryan → ella", expected, slip.due].join(" · "));
      assert.equal(termsSlip({ ...terms, due_tick: null }, language).text, "ryan → ella · " + expected);
      const events = fixture.events.map((e) =>
        e.payload.terms ? { ...e, payload: { ...e.payload, terms } } : e,
      );
      const [line, , accept, agreement] = dialogueRecord(events, 2, language).entries;
      assert.deepEqual([line.terms, accept.reply.line.terms, agreement.terms], [slip, slip, slip]);
    }
  }
});

test("CV-T05 promise links and physical handovers are independent and only held-to-held gives qualify", () => {
  const [proposal, , accepting, agreement, delivery] = record(3).entries;
  assert.deepEqual(agreement, {
    kind: "agreement",
    treatment: "agreement",
    id: agreement.id,
    tick: 2,
    seq: 5,
    label: "Promise made at tick 2",
    proposalId: proposal.id,
    acceptanceId: accepting.id,
    terms: proposal.terms,
  });
  assert.deepEqual(delivery, {
    kind: "delivery",
    treatment: "delivery",
    id: delivery.id,
    tick: 3,
    seq: 3,
    label: "Item handed over",
    giver: "ryan",
    receiver: "ella",
    itemId: "canteen_01",
    archetypeId: "canteen",
    quantity: 1,
  });
  const give = fixture.events.find((e) => e.type === "item_transferred");
  for (const overrides of [
    { via: "pick_up" },
    { via: "drop" },
    { from: { kind: "store", id: "bin" } },
    { to: { kind: "tile", id: "1,1" } },
  ]) {
    const events = [{ ...give, payload: { ...give.payload, ...overrides } }];
    assert.deepEqual(dialogueRecord(events, 5).entries, []);
    assert.deepEqual(seekMarks(events, 0, "debug"), []);
  }
  const [receipt] = dialogueRecord([{ ...give, actor_id: null, target_id: null }], 3).entries;
  assert.deepEqual([receipt.giver, receipt.receiver], ["ryan", "ella"]);
});
