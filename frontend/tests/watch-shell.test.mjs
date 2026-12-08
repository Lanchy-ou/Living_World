// FE-04 Watch interface: what the components put on the page, from recorded values only
// (CV-T05, CV-T05a, CV-T06, CV-T08, CV-T11, CV-T17, D8). The view-models have their own
// tests; here the components render to static markup through Vite's SSR loader.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { after, before, test } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { inspectionRouter, makeLoader } from "../src/features/v2-inspection/import.ts";
import { messages } from "../src/i18n/watch.ts";
import { createResidentModel } from "../src/render3d/residents/index.ts";
import { ReplayStore } from "../src/replay/store.ts";
import { tickStamp } from "../src/watch/clock.ts";
import { residentCues } from "../src/watch/cueModel.ts";
import { dialogueRecord } from "../src/watch/dialogue.ts";
import { recordThreads, threadOf } from "../src/watch/record.ts";
import { PRIVATE_SENTINEL, asImport, buildDebugIA } from "./lib/debug-ia.mjs";
import { validator } from "./lib/env.mjs";
import { busyScene, needsScene, placementScene } from "./lib/watch-scenes.mjs";

let server, ui;
before(async () => {
  server = await createServer({
    configFile: false, server: { middlewareMode: true, watch: null }, appType: "custom", esbuild: { jsx: "automatic" },
  });
  const module = (path) => server.ssrLoadModule(path);
  ui = {
    ...(await module("/src/shell/ResidentCard.tsx")), ...(await module("/src/shell/DialogueStack.tsx")),
    ...(await module("/src/shell/DialogueRecord.tsx")), ...(await module("/src/shell/Cues.tsx")),
    ...(await module("/src/shell/Roster.tsx")), ...(await module("/src/shell/MapControls.tsx")),
    ...(await module("/src/shell/people.ts")), ...(await module("/src/controls/PlaybackBar.tsx")),
  };
});
after(() => server?.close());

const html = (component, props) => renderToStaticMarkup(createElement(component, props));
const noop = () => {};
const count = (text, pattern) => (text.match(pattern) ?? []).length;
const all = (text, pattern) => [...text.matchAll(pattern)].map(match => match[1]);
/** Text content of markup: tags dropped, entities read. */
const plain = (markup) => markup.replace(/<[^>]*>/g, "").replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, "&");
const escaped = (text) => text.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");

function admitted(replay) {
  const result = validator.validateValue(replay);
  assert.ok(result.ok, result.ok ? "" : result.error.message);
  return result.bundle;
}
const dialogue = () => admitted(JSON.parse(readFileSync(new URL("./fixtures/display-v2/dialogue.json", import.meta.url), "utf8")));
const flat = { tileCenter: ({ x, y }) => ({ x: x + 0.5, z: y + 0.5 }), landmark: () => null, cameraYaw: 0 };

/** Each record card of a piece of markup, by its entry id. */
function cards(markup) {
  const found = new Map();
  for (const [, id, body] of markup.matchAll(/<article class="entry[^>]*data-entry="([^"]+)"[^>]*>(.*?)<\/article>/gs))
    found.set(id, body);
  return found;
}

/** Everything the Watch view writes for one tick, as one string: map layer, card, record, bar. */
function watchPage(bundle, tick, language) {
  const people = ui.rosterPeople(bundle), roster = [...people.values()];
  const record = dialogueRecord(bundle.events, tick, language), threads = recordThreads(record);
  const cues = residentCues(bundle, tick, createResidentModel(bundle, flat)(tick), language);
  const dead = new Set(bundle.frames[tick].residents.filter(r => !r.alive).map(r => r.id));
  // The store holds the replay alone: the app keeps an inspection archive beside it, never in it.
  const store = new ReplayStore();
  store.load({ ...bundle, inspection: undefined });
  store.seek(tick);
  return [
    html(ui.Cues, { cues, people, selectedId: null, scene: undefined, onOpen: noop }),
    html(ui.DialogueStack, { record, people, clock: bundle.clock, language, onOpenRecord: noop }),
    html(ui.Roster, { people: roster, scene: undefined, dead, shown: new Set(cues.map(c => c.id)), selectedId: null,
      followId: null, language, onOpen: noop, onFollow: noop }),
    ...roster.map(person => html(ui.ResidentCard, { bundle, tick, person, people, scene: undefined, dead, language, onOpen: noop })),
    ...[...threads.pairs, ...threads.broadcasts].map(selected =>
      html(ui.DialogueRecord, { threads, selected, people, clock: bundle.clock, language, onSelect: noop })),
    html(ui.PlaybackView, { store, state: store.getState(), mode: "watch", language }),
  ].join("\n");
}

test("CV-T05 the full record shows every public record once, in its thread, with its recorded parts", () => {
  const bundle = dialogue(), last = bundle.frames.length - 1;
  for (const language of ["zh", "en"]) {
    const copy = messages[language], people = ui.rosterPeople(bundle);
    const record = dialogueRecord(bundle.events, last, language), threads = recordThreads(record);
    const shownIn = new Map();
    for (const selected of [...threads.pairs, ...threads.broadcasts]) {
      const page = html(ui.DialogueRecord, { threads, selected, people, clock: bundle.clock, language, onSelect: noop });
      // The side list names every thread; exactly the open one is current.
      assert.equal(count(page, /class="thread"/g), threads.pairs.length + threads.broadcasts.length);
      assert.deepEqual(all(page, /class="thread" aria-current="true" data-thread="([^"]+)"/g), [escaped(selected.key)]);
      const shown = cards(page);
      assert.deepEqual([...shown.keys()], selected.entries.map(entry => entry.id), "recorded order inside the thread");
      for (const id of shown.keys()) {
        assert.ok(!shownIn.has(id), "a record is filed under one thread");
        shownIn.set(id, shown.get(id));
      }
    }
    assert.deepEqual([...shownIn.keys()].sort(), record.entries.map(entry => entry.id).sort());
    assert.ok(record.entries.length >= 7);

    for (const entry of record.entries) {
      const body = shownIn.get(entry.id), text = plain(body);
      assert.ok(text.includes(tickStamp(entry.tick, bundle.clock, language).label), "day and time of the tick");
      if (entry.kind === "agreement") {
        assert.ok(text.includes(people.get(entry.terms.promisor_id).name) && text.includes(entry.terms.obligation));
        assert.equal(count(body, /data-treatment="terms"/g), 1);
        assert.equal(count(body, /<q>/g), 0);
        continue;
      }
      if (entry.kind === "delivery") {
        for (const part of [people.get(entry.giver).name, people.get(entry.receiver).name, entry.archetypeId, entry.itemId,
          String(entry.quantity), copy.giver, copy.receiver]) assert.ok(text.includes(part), part);
        assert.equal(count(body, /data-treatment="terms"/g), 0, "a delivery is not a promise");
        continue;
      }
      // A line: speaker, addressee, act, the words in their treatment, terms, the listeners.
      assert.ok(text.includes(people.get(entry.speaker).name) && text.includes(entry.actLabel));
      const own = body.replace(/<blockquote.*?<\/blockquote>/s, "");
      const words = all(own, /<p class="words" data-treatment="([^"]+)"/g);
      if (entry.words.treatment === "verbatim") {
        assert.deepEqual(words, ["verbatim"]);
        assert.ok(body.includes("<q>" + escaped(entry.words.text) + "</q>"), "the recorded words, unchanged");
      } else if (entry.words.treatment === "template") {
        assert.deepEqual(words, ["template"]);
        assert.ok(text.includes(entry.words.label + copy.templateText[entry.act]));
        assert.equal(count(own, /<q>/g), 0, "a template line quotes nothing");
      } else assert.deepEqual(words, [], "an act-only line shows its act alone");
      assert.equal(count(own, /data-treatment="terms"/g), entry.terms ? 1 : 0);
      if (entry.terms) assert.ok(plain(own).includes(entry.terms.obligation));
      assert.equal(count(body, /data-treatment="reply"/g), entry.reply ? 1 : 0);
      if (entry.reply) assert.ok(text.includes(copy.reply), "a reply names what it answers");
      const heard = all(body, /<span class="heard-by">([^<]*)<\/span>/g);
      assert.deepEqual(heard, [entry.listeners.length ? entry.listeners.map(id => people.get(id).name).join(", ") : copy.nobody]);
    }
    const kinds = new Set(record.entries.map(entry => entry.kind === "talk" ? entry.words.treatment : entry.kind));
    for (const kind of ["verbatim", "template", "actOnly", "agreement", "delivery"]) assert.ok(kinds.has(kind), kind);
  }
});

test("CV-T05 the map stack keeps the two newest records up to the tick and opens the record at their thread", () => {
  const bundle = dialogue(), people = ui.rosterPeople(bundle);
  let seen = 0;
  for (const { tick } of bundle.frames) {
    const record = dialogueRecord(bundle.events, tick, "zh");
    const page = html(ui.DialogueStack, { record, people, clock: bundle.clock, language: "zh", onOpenRecord: noop });
    assert.ok(record.entries.every(entry => entry.tick <= tick));
    assert.ok(record.entries.length >= seen, "the record only grows with the tick");
    seen = record.entries.length;
    assert.deepEqual(all(page, /class="pile-count"[^>]*>(\d+)</g), [String(seen)]);
    assert.deepEqual([...cards(page).keys()], record.entries.slice(-2).map(entry => entry.id));
    assert.equal(count(page, /class="older"/g), seen > 2 ? 1 : 0);
    assert.equal(page.includes(messages.zh.noRecords), seen === 0);
    if (seen) assert.ok(threadOf(recordThreads(record), record.entries.at(-1).id));
  }
  assert.ok(seen >= 7);
});

test("CV-T11 each kind of record has its own treatment in the markup, not colour alone", () => {
  const bundle = admitted(busyScene()), people = ui.rosterPeople(bundle), last = bundle.frames.length - 1;
  const record = dialogueRecord(bundle.events, last, "zh"), threads = recordThreads(record);
  const pages = [...threads.pairs, ...threads.broadcasts].map(selected =>
    html(ui.DialogueRecord, { threads, selected, people, clock: bundle.clock, language: "zh", onSelect: noop })).join("");
  const treatments = new Set(all(pages, /data-treatment="([^"]+)"/g));
  // Verbatim words, template words, an act-only line, terms, a reply link, an agreement, a delivery.
  for (const treatment of ["verbatim", "template", "actOnly", "terms", "reply", "agreement", "delivery"])
    assert.ok(treatments.has(treatment), treatment);
  const card = html(ui.ResidentCard, { bundle, tick: 1, person: people.get("ryan"), people, scene: undefined, dead: new Set(),
    language: "zh", onOpen: noop });
  assert.ok(card.includes('data-treatment="ownWords"'), "the resident's own words are the eighth treatment");
  // Each record card carries an icon and a written type beside its colour.
  for (const body of cards(pages).values()) {
    assert.equal(count(body.slice(0, body.indexOf("</header>")), /<svg/g), 1);
    assert.match(body, /<header><span class="type-icon">.*?<\/span><strong>[^<]+<\/strong>/s);
  }
  // Rule and model speakers differ by a written origin, and template words by a label.
  assert.deepEqual([...new Set(all(pages, /data-origin="([^"]+)"/g))].sort(), ["model", "rule"]);
  assert.ok(pages.includes('<span class="template-label">' + messages.zh.template + "</span>"));
});

test("CV-T05a the card shows the resident's own dated words, and what was recorded for the tick only", () => {
  const bundle = dialogue(), people = ui.rosterPeople(bundle);
  const card = tick => html(ui.ResidentCard, { bundle, tick, person: people.get("ryan"), people, scene: undefined,
    dead: new Set(), language: "en", onOpen: noop });
  const own = markup => /<section class="self-report" data-treatment="ownWords">(.*?)<\/section>/s.exec(markup)[1];
  const report = bundle.self_reports.find(r => r.resident_id === "ryan" && r.tick === 0);
  const first = own(card(0));
  assert.ok(first.includes("<q>" + escaped(report.intention.set) + "</q>") && first.includes("<q>" + escaped(report.reason) + "</q>"));
  assert.ok(plain(first).includes(messages.en.sinceTick(0)) && plain(first).includes(messages.en.atTick(0)));
  // One tick on, the fixture clears both: the card says so and quotes nothing.
  const later = own(card(1));
  assert.equal(count(later, /<q>/g), 0);
  assert.ok(plain(later).includes(messages.en.noIntention) && plain(later).includes(messages.en.noReason));
  // Seeking back shows the tick-0 words again, the same markup as before.
  assert.equal(own(card(0)), first);
  // Controller label, time and action come from the recorded tick.
  const top = plain(card(3));
  assert.ok(top.includes(messages.en.control.model) && top.includes(tickStamp(3, bundle.clock, "en").label));
});

test("CV-T08 the card marks a need low only at or under its recorded threshold; health is never low", () => {
  const bundle = admitted(needsScene()), people = ui.rosterPeople(bundle);
  const { urgent_satiety_below: s, urgent_hydration_below: h, urgent_stamina_below: st } = bundle.need_thresholds;
  const needs = tick => {
    const page = html(ui.ResidentCard, { bundle, tick, person: people.get("ryan"), people, scene: undefined, dead: new Set(),
      language: "en", onOpen: noop });
    const cells = [...page.matchAll(/<div class="need" data-need="(\w+)" data-low="(\w+)">(.*?)<\/div>/gs)]
      .map(([, need, low, body]) => ({ need, low: low === "true", text: plain(body), marked: body.includes("<em>") }));
    return { page, cells, low: cells.filter(c => c.low).map(c => c.need) };
  };
  const lowAt = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(tick => needs(tick).low);
  assert.deepEqual(lowAt, [
    [], ["satiety"], ["satiety"], [], ["hydration"], ["hydration"], [], ["stamina"], ["stamina"],
    ["satiety", "stamina"], [],
  ], "just above, at and just under each threshold; two at once; health at zero");
  const { page, cells } = needs(10);
  assert.deepEqual(cells.map(c => c.need), ["satiety", "hydration", "stamina", "health"]);
  for (const cell of cells) {
    // The mark is words and a frame, not colour alone; the cell states the value and its bounds.
    assert.equal(cell.marked, cell.low);
    assert.equal(cell.text.includes(messages.en.low), cell.low);
    const frame = bundle.frames[10].residents.find(r => r.id === "ryan");
    assert.ok(cell.text.includes(String(frame[cell.need])) && cell.text.includes("/ " + bundle.condition_bounds.max_value));
  }
  assert.ok(cells[0].text.includes("≤ " + s) && cells[1].text.includes("≤ " + h) && cells[2].text.includes("≤ " + st));
  assert.ok(!cells[3].text.includes("≤"), "health has no threshold");
  for (const value of [s, h, st]) assert.ok(plain(page).includes(String(value)));
  // The expression follows the same recorded numbers and is named in words.
  assert.match(page, /class="face-note" data-expression="hungry"/);
  assert.match(needs(11).page, /class="face-note" data-expression="calm"/);
  assert.match(needs(8).page, /class="face-note" data-expression="tired"/);
});

test("the map cues read the recorded frame: tag, action, low needs, loads, the bubble of the newest line", () => {
  const bundle = admitted(busyScene()), people = ui.rosterPeople(bundle);
  const sample = createResidentModel(bundle, flat);
  for (const language of ["zh", "en"]) {
    const copy = messages[language];
    for (const { tick, residents } of bundle.frames) {
      const subjects = sample(tick), cues = residentCues(bundle, tick, subjects, language);
      const page = html(ui.Cues, { cues, people, selectedId: "mia", scene: undefined, onOpen: noop });
      assert.deepEqual(all(page, /data-cue="([^"]+)"/g), residents.map(r => r.id));
      for (const cue of cues) {
        const frame = residents.find(r => r.id === cue.id), subject = subjects.find(s => s.id === cue.id);
        const group = new RegExp(`<div class="cue" data-cue="${cue.id}"[^>]*>(.*?)</button></div>`, "s").exec(page)[1];
        assert.ok(group.includes(`<span class="letter">${people.get(cue.id).design.letter}</span>`));
        assert.equal(group.includes('aria-pressed="true"'), cue.id === "mia");
        assert.deepEqual(all(group, /data-activity="([^"]+)"/g), frame.active_action ? [frame.active_action.action_type] : []);
        const low = ["satiety", "hydration", "stamina"].filter(key =>
          frame[key] <= bundle.need_thresholds[`urgent_${key}_below`]);
        assert.deepEqual(all(group, /class="low-pin" data-need="([^"]+)"/g), low);
        const items = [...group.matchAll(/data-item="(\w+)"[^>]*>.*?<code>(\d+)<\/code>/gs)].map(([, kind, n]) => [kind, Number(n)]);
        assert.deepEqual(items, [...(frame.fruit_count > 0 ? [["fruit", frame.fruit_count]] : []),
          ...(frame.canteen_servings !== null ? [["canteen", frame.canteen_servings]] : [])], "exact carried quantities");
        // The bubble is the model's current line, in the treatment of the record.
        assert.equal(cue.bubble?.id ?? null, subject.bubbleId);
        assert.equal(count(group, /class="bubble"/g), cue.bubble ? 1 : 0);
        if (!cue.bubble) continue;
        const line = bundle.events.find(e => e.type === "utterance_spoken" && e.payload.utterance_id === subject.bubbleId);
        assert.equal(line.actor_id, cue.id);
        assert.ok(group.includes(`data-treatment="${cue.bubble.treatment}"`));
        if (cue.bubble.treatment === "verbatim") assert.ok(group.includes(">" + escaped(line.payload.text) + "</q>"));
        else assert.equal(count(group, /<q/g), 0);
        if (cue.bubble.treatment === "template")
          assert.ok(plain(group).includes(copy.template + copy.templateText[line.payload.speech_act]));
      }
    }
  }
  // A dead resident keeps a tag with the written mark, and no action, low need, load or bubble.
  const scene = admitted(placementScene()), dead = residentCues(scene, 6, createResidentModel(scene, flat)(6), "en")
    .find(cue => cue.id === "noor");
  assert.deepEqual([dead.dead, dead.activity, dead.low, dead.bubble], [true, null, [], null]);
  assert.equal(dead.label, "Noor · " + messages.en.dead);
  const tag = html(ui.Cue, { cue: dead, person: ui.rosterPeople(scene).get("noor"), selected: false, onOpen: noop });
  assert.ok(tag.includes('data-dead="true"') && tag.includes('<span class="dead-mark">×</span>'));
});

test("CV-T17 the Watch bar marks only what has happened by the tick; Debug marks the whole run", () => {
  const bundle = dialogue(), last = bundle.frames.length - 1;
  const bar = (tick, mode, language) => {
    const store = new ReplayStore();
    store.load(bundle);
    store.seek(tick);
    return html(ui.PlaybackView, { store, state: store.getState(), mode, language });
  };
  const ticks = markup => all(markup, /class="mark" data-kind="\w+" data-shape="\w+" aria-label="\D*(\d+) /g).map(Number);
  const whole = ticks(bar(last, "watch", "zh"));
  assert.ok(whole.length >= 7 && whole.every(tick => tick <= last));
  for (const { tick } of bundle.frames) {
    const watch = bar(tick, "watch", "zh");
    assert.deepEqual(ticks(watch), whole.filter(t => t <= tick), "seeking back takes the later marks away");
    assert.deepEqual(ticks(bar(tick, "debug", "en")), whole);
    // A mark at the current tick is current; every mark says its tick and kind in words.
    assert.equal(count(watch, /class="mark"[^>]*aria-current="true"/g), whole.filter(t => t === tick).length);
    assert.equal(count(watch, /class="mark"/g), count(watch, /class="mark" data-kind="\w+" data-shape="\w+" aria-label="[^"]+" title/g));
  }
  // Three kinds, three shapes (D9): shape and label, not colour alone.
  const shapes = new Map([...bar(last, "watch", "zh").matchAll(/data-kind="(\w+)" data-shape="(\w+)"/g)].map(([, k, s]) => [k, s]));
  assert.deepEqual([...shapes.keys()].sort(), ["agreement", "delivery", "talk"]);
  assert.equal(new Set(shapes.values()).size, 3);
  // The shared bar: the recorded clock first, the transport, speeds, the slider and the tick box.
  for (const [mode, language] of [["watch", "zh"], ["watch", "en"], ["debug", "en"]]) {
    const markup = bar(3, mode, language), copy = messages[language], stamp = tickStamp(3, bundle.clock, language);
    assert.ok(plain(markup).includes(copy.dayNumber(stamp.day)) && plain(markup).includes(stamp.time));
    assert.equal(markup.includes('class="clock-tick"'), mode === "debug", "Debug also names the tick beside the clock");
    assert.equal(count(markup, /class="icon-button/g), 5);
    assert.equal(count(markup, /class="speed( active)?"/g), 5);
    assert.match(markup, /<input class="seek"[^>]*min="0" max="5" value="3"/);
    assert.ok(markup.includes(`aria-label="${copy.seek}"`));
  }
});

test("CV-T06 an attached inspection archive adds nothing to the Watch page, and failed speech stays out", async () => {
  const schema = (name) =>
    JSON.parse(readFileSync(new URL("../src/features/v2-inspection/generated/" + name + ".schema.json", import.meta.url)));
  const ia = buildDebugIA(), { files, source } = asImport(ia);
  const states = [];
  await inspectionRouter(makeLoader(schema("index"), schema("shard")), state => states.push(state)).select(files, source);
  assert.equal(states.at(-1).status, "ready", states.at(-1).message);
  const bundle = admitted(JSON.parse(ia.replay));
  const attached = { ...bundle, inspection: states.at(-1).value };
  // The archive holds a line the system refused. It is private: the public record has no row for it.
  assert.ok(ia.files.some(file => file.text.includes(PRIVATE_SENTINEL)));
  assert.ok(!ia.replay.includes(PRIVATE_SENTINEL));
  for (const language of ["zh", "en"]) for (const { tick } of bundle.frames) {
    const page = watchPage(attached, tick, language);
    assert.equal(page, watchPage(bundle, tick, language), "the same page with and without the archive");
    assert.ok(!page.includes(PRIVATE_SENTINEL));
    assert.ok(!/prompt|digest|sha256|memory|inspection/i.test(plain(page)), "no inspection vocabulary on the Watch page");
  }
});

test("D8 zh is the default and en is complete: the same page structure in both, no stray language", () => {
  const bundle = admitted(busyScene());
  for (const { tick } of bundle.frames.filter(frame => frame.tick % 4 === 1)) {
    const zh = watchPage(bundle, tick, "zh"), en = watchPage(bundle, tick, "en");
    const shape = markup => markup.replace(/>[^<]+</g, "><").replace(/(aria-label|title|aria-valuetext)="[^"]*"/g, "$1");
    assert.equal(shape(zh), shape(en), "only words differ between the languages");
    // English interface text has no Chinese; recorded words (the spoken lines, in either language) stay as they are.
    const words = markup => plain(markup.replace(/<q[^>]*>.*?<\/q>/gs, "").replace(/</g, " <"));
    assert.ok(!/[一-鿿]/.test(words(en)), /[一-鿿][^<]{0,20}/.exec(words(en))?.[0]);
    // The Chinese page uses no English interface word; names, ids and item kinds are recorded values.
    const recorded = new Set(["Ella", "Mia", "Noor", "Ryan", "Tao", "E", "M", "N", "R", "T", "canteen", "fe", "busy", "x"]);
    const stray = (words(zh).match(/[A-Za-z]{2,}/g) ?? []).filter(word => !recorded.has(word) && !/^canteen_\d+$/.test(word));
    assert.deepEqual([...new Set(stray)], []);
  }
});

test("the roster and the map controls name their actions; a dead resident's card is greyed and says so", () => {
  const bundle = admitted(placementScene()), people = ui.rosterPeople(bundle), roster = [...people.values()];
  const dead = new Set(["noor"]);
  const hand = html(ui.Roster, { people: roster, scene: undefined, dead, shown: new Set(roster.map(p => p.id)),
    selectedId: "ella", followId: "ryan", language: "en", onOpen: noop, onFollow: noop });
  assert.equal(count(hand, /class="hand-card"/g), 4);
  assert.deepEqual(all(hand, /class="mini"[^>]*data-grey="(\w+)"/g), ["false", "false", "true", "false"]);
  assert.deepEqual(all(hand, /class="mini"[^>]*aria-current="(\w+)"/g), ["true", "false", "false", "false"]);
  assert.deepEqual(all(hand, /class="mini-follow"[^>]*aria-pressed="(\w+)"/g).length + count(hand, /class="mini-follow"[^>]*disabled/g) >= 3, true);
  assert.equal(count(hand, /class="mini-follow"[^>]*aria-pressed="true"/g), 1, "one resident is followed");
  for (const person of roster) assert.ok(hand.includes(escaped(messages.en.openCard(person.name))));
  const controls = html(ui.MapControls, { level: "Mid", language: "zh", onStop: noop, onZoom: noop });
  assert.deepEqual(all(controls, /aria-pressed="(\w+)"/g), ["false", "true", "false"]);
  for (const label of [messages.zh.island, messages.zh.mid, messages.zh.close]) assert.ok(controls.includes(label));
  assert.ok(controls.includes("data-reserve"));
  const card = html(ui.ResidentCard, { bundle, tick: 6, person: people.get("noor"), people, scene: undefined, dead,
    language: "en", onOpen: noop });
  assert.match(card, /class="resident-face" data-dead="true"/);
  assert.match(card, /class="likeness"[^>]*data-expression="0" data-grey="true"/);
  assert.ok(plain(card).includes(messages.en.dead));
});
