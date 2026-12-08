// FE-05 Debug mode: CV-T19, CV-T18 (flat part), CV-T06 (Debug part), failed speech and
// low marks. View-models are pure; components render to static markup through Vite's SSR loader.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { after, before, test } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { inspectionRouter, makeLoader } from "../src/features/v2-inspection/import.ts";
import { joinAllSpeech, joinFeedback, joinSubmission } from "../src/features/v2-inspection/speechJoin.ts";
import {
  FAILURES_FILTER_LABEL,
  filterEvents,
  isDelivery,
  isFailureEvent,
  summarize,
  transferKind,
} from "../src/panels/eventView.ts";
import { CONDITIONS, isLowNeed, needThreshold, residentView } from "../src/panels/residentView.ts";
import { layoutFor, screenToTile } from "../src/render/camera.ts";
import { MIN_GRID_PX, MIN_LABEL_PX, debugOverlay } from "../src/render/debugOverlay.ts";
import { drawFrame } from "../src/render/drawFrame.ts";
import { SCENE_LAYERS, buildScene } from "../src/render/scene.ts";
import { ReplayStore, frameAt } from "../src/replay/store.ts";
import { seekMarks } from "../src/watch/seek.ts";
import { dialogueRecord } from "../src/watch/dialogue.ts";
import { residentCard } from "../src/watch/resident.ts";
import { addEvent, example, staticScene, validator } from "./lib/env.mjs";
import { PRIVATE_SENTINEL, SPEECH, asImport, buildDebugIA } from "./lib/debug-ia.mjs";

const schema = (name) =>
  JSON.parse(readFileSync(new URL("../src/features/v2-inspection/generated/" + name + ".schema.json", import.meta.url)));
const load = makeLoader(schema("index"), schema("shard"));
const VIEW = { width: 600, height: 400 };

function validate(replay) {
  const result = validator.validateText(JSON.stringify(replay));
  assert.ok(result.ok, result.ok ? "" : result.error.message);
  return result.bundle;
}

let server;
let ui;
before(async () => {
  server = await createServer({
    configFile: false, server: { middlewareMode: true, watch: null }, appType: "custom", esbuild: { jsx: "automatic" },
  });
  const module = (path) => server.ssrLoadModule(path);
  ui = {
    ...(await module("/src/panels/ResidentPanel.tsx")),
    ...(await module("/src/panels/EventList.tsx")),
    ...(await module("/src/panels/ResourcesPanel.tsx")),
    ...(await module("/src/panels/InfoDrawer.tsx")),
    ...(await module("/src/render/Legend.tsx")),
    ...(await module("/src/p3/InspectionImport.tsx")),
    ...(await module("/src/features/v2-inspection/FailedSpeech.tsx")),
  };
});
after(() => server?.close());

const html = (component, props) => renderToStaticMarkup(createElement(component, props));
const noop = () => {};

/** Failures, stops, a rejected settlement and the four kinds of transfer, on a static island. */
function debugScene() {
  const b = staticScene(4);
  addEvent(b, 1, "action_failed", { action: "act", verb: "gather", failure_code: "ITEM_TAKEN" }, "ella");
  addEvent(b, 1, "action_stopped", { action: "act", verb: "sleep", by: "world", reason: "FAINTED" }, "ryan");
  addEvent(b, 1, "act_settled", { verb: "gather", rule_id: "compat_gather", kind: "unmet", at: "start",
    failed_check: "stock", phenomena: [] }, "mia");
  addEvent(b, 1, "action_succeeded", { action: "wait" }, "mia");
  const item = (via, from, to) => ({ item_id: "fruit-1", archetype_id: "fruit", quantity: 1, from, to, via,
    owner_before: null, owner_after: null });
  const held = (id) => ({ kind: "held", id });
  const tile = { kind: "tile", id: "3,2" };
  addEvent(b, 2, "item_transferred", item("give", held("ella"), held("ryan")), "ella");
  addEvent(b, 2, "item_transferred", item("pick_up", tile, held("mia")), "mia");
  addEvent(b, 2, "item_transferred", item("drop", held("ryan"), tile), "ryan");
  addEvent(b, 2, "item_transferred", item("give", held("ella"), { kind: "store", id: "chest" }), "ella");
  const died = addEvent(b, 3, "resident_died", { resident_id: "ella", position: { x: 3, y: 2 }, cause: "starvation" }, "ella");
  addEvent(b, 3, "item_transferred", item("drop", held("ella"), tile), "ella", { caused_by_event_ids: [died.event_id] });
  return validate(b);
}

// ---------- CV-T19: event list ----------

test("CV-T19 the failures filter selects exactly action_failed and action_stopped", () => {
  const bundle = debugScene();
  const failures = filterEvents(bundle, { residentId: null, failuresOnly: true });
  assert.deepEqual(failures.map((e) => e.type), ["action_failed", "action_stopped"]);
  const others = bundle.events.filter((e) => !isFailureEvent(e)).map((e) => e.type);
  assert.ok(others.includes("act_settled") && others.includes("action_succeeded") && others.includes("resident_died"));
  assert.match(FAILURES_FILTER_LABEL, /failures and stops/i);
  assert.doesNotMatch(FAILURES_FILTER_LABEL, /interrupt/i);
  const ryan = filterEvents(bundle, { residentId: "ryan", failuresOnly: true });
  assert.deepEqual(ryan.map((e) => [e.type, e.actor_id]), [["action_stopped", "ryan"]]);
});

test("CV-T19 the event list renders both filters, the v2 label, rows and raw JSON on demand", () => {
  const bundle = debugScene();
  const failed = bundle.events.find((e) => e.type === "action_failed");
  const props = { bundle, tick: 1, filters: { residentId: null, failuresOnly: true }, selectedEventId: null,
    onFilters: noop, onSelect: noop };
  const list = html(ui.EventListView, props);
  assert.match(list, /aria-label="Filter by resident"/);
  for (const r of bundle.residents) assert.match(list, new RegExp(`${r.display_name} \\(${r.id}\\)`));
  assert.match(list, new RegExp(FAILURES_FILTER_LABEL));
  assert.doesNotMatch(list, /interruption/i);
  assert.ok(list.includes(`Events (2 of ${bundle.events.length})`));
  assert.equal((list.match(/<tr class="[^"]*failure/g) ?? []).length, 2);
  assert.doesNotMatch(list, /act_settled/);
  assert.match(list, /Select an event to jump to its tick and see its raw JSON/);
  const raw = html(ui.EventListView, { ...props, selectedEventId: failed.event_id });
  assert.match(raw, /Raw event /);
  assert.ok(raw.includes(JSON.stringify(failed, null, 2).replaceAll('"', "&quot;")));
});

test("CV-T19 transfers that are not deliveries are described as such; isDelivery is unchanged", () => {
  const bundle = debugScene();
  const transfers = bundle.events.filter((e) => e.type === "item_transferred");
  assert.deepEqual(transfers.map((e) => transferKind(e, bundle)), ["delivery", "pick_up", "drop", "other", "death_drop"]);
  assert.deepEqual(transfers.map(isDelivery), [true, false, false, false, false]);
  const lines = transfers.map((e) => summarize(e, bundle));
  assert.equal(lines[0], "Item handed over · 1 × fruit · ella → ryan");
  assert.equal(lines[1], "Picked up (not a delivery) · 1 × fruit · tile (3,2) → mia");
  assert.equal(lines[2], "Dropped (not a delivery) · 1 × fruit · ryan → tile (3,2)");
  assert.equal(lines[3], "Transferred via give (not a delivery) · 1 × fruit · ella → store chest");
  assert.equal(lines[4], "Dropped at death (not a delivery) · 1 × fruit · ella → tile (3,2)");
  for (const line of lines.slice(1)) assert.doesNotMatch(line, /handed over|delivered/i);
});

test("CV-T19 the resources view and the legend stay available in Debug", () => {
  const bundle = example();
  const resources = html(ui.ResourcesView, { bundle, tick: 6 });
  assert.match(resources, /Resources at tick 6/);
  for (const t of frameAt(bundle, 6).fruit_trees)
    assert.match(resources, new RegExp(`${t.id} at \\(${t.position.x},${t.position.y}\\): stock ${t.stock}`));
  const legend = html(ui.Legend, { bundle });
  assert.match(legend, /aria-label="Legend"/);
  for (const entry of bundle.map.terrain_legend)
    assert.ok(legend.includes(`${entry.terrain.replace("_", " ")} <code>${entry.symbol}</code>`), entry.terrain);
});

// ---------- §5.3 Debug diagnostics ----------

test("§5.3 diagnostics: ID and tile, need bars from condition_bounds, raw value, change, action timing, tick events", () => {
  const bundle = example();
  for (const tick of [0, 3, 6]) {
    for (const r of bundle.residents) {
      const view = residentView(bundle, tick, r.id);
      const panel = html(ui.ResidentPanelView, { bundle, tick, residentId: r.id, follow: false,
        onClose: noop, onFollow: noop, onShowEvent: noop });
      assert.match(panel, new RegExp(`${r.id} · ${r.control} · (alive|dead) · tile \\(${view.position.x},${view.position.y}\\)`));
      for (const c of view.conditions) {
        const { min_value: min, max_value: max } = bundle.condition_bounds;
        assert.match(panel, new RegExp(`aria-label="${c.name}" aria-valuemin="${min}" aria-valuemax="${max}" aria-valuenow="${c.value}"`));
        assert.match(panel, new RegExp(`width:${c.fraction * 100}%`));
        assert.ok(panel.includes(`<span class="num value">${c.value}</span>`));
        const delta = c.delta === null ? "" : c.delta === 0 ? "±0" : c.delta > 0 ? `+${c.delta}` : `${c.delta}`;
        assert.ok(panel.includes(`>${delta}</span>`), `${r.id} ${c.name} ${delta}`);
        if (tick === 0) assert.equal(c.delta, null);
      }
      if (view.action === null) assert.match(panel, /No active action in this frame/);
      else {
        assert.ok(panel.includes(`started tick ${view.action.tickStarted}`));
        assert.ok(panel.includes(`remaining ${view.action.remainingTicks ?? "open"}`));
        assert.ok(panel.includes(`intent <code>${view.action.intentId}</code>`));
      }
      const own = bundle.events.filter((e) => e.tick === tick &&
        (e.actor_id === r.id || e.target_id === r.id || e.payload.resident_id === r.id));
      assert.match(panel, new RegExp(`This tick <span class="quiet">\\(${own.length}\\)</span>`));
      for (const e of own) assert.ok(panel.includes(`<span class="event-type">${e.type}</span>`));
    }
  }
});

test("§8.3 low marks use the recorded thresholds: just below, at and above; health is never low", () => {
  const bundle = example();
  const t = bundle.need_thresholds;
  for (const name of ["satiety", "hydration", "stamina"]) {
    const threshold = t[`urgent_${name}_below`];
    assert.equal(needThreshold(name, t), threshold);
    assert.equal(isLowNeed(name, threshold - 1, t), true, name + " below");
    assert.equal(isLowNeed(name, threshold, t), true, name + " at");
    assert.equal(isLowNeed(name, threshold + 1, t), false, name + " above");
  }
  assert.equal(needThreshold("health", t), null);
  assert.equal(isLowNeed("health", bundle.condition_bounds.min_value, t), false);
  assert.deepEqual([...CONDITIONS], ["satiety", "hydration", "stamina", "health"]);

  // The panel marks exactly the needs at or below their thresholds, with a word.
  const b = structuredClone(bundle);
  const ella = b.frames[2].residents.find((r) => r.id === "ella");
  Object.assign(ella, { satiety: t.urgent_satiety_below, hydration: t.urgent_hydration_below + 1,
    stamina: t.urgent_stamina_below - 1, health: b.condition_bounds.min_value });
  const rows = residentView(b, 2, "ella").conditions;
  assert.deepEqual(rows.map((c) => [c.name, c.low]), [["satiety", true], ["hydration", false], ["stamina", true], ["health", false]]);
  const panel = html(ui.ResidentPanelView, { bundle: b, tick: 2, residentId: "ella", follow: false,
    onClose: noop, onFollow: noop, onShowEvent: noop });
  assert.equal((panel.match(/<span class="low-mark"[^>]*>low<\/span>/g) ?? []).length, 2);
  assert.match(panel, new RegExp(`satiety ${t.urgent_satiety_below}`));
  assert.match(panel, /Health has no threshold/);
  assert.doesNotMatch(panel, /display constant/i);
});

// ---------- CV-T18 (flat part): grid, IDs and tile coordinates ----------

test("CV-T18 the overlay grid, resident IDs and tile coordinates match the recorded frame", () => {
  const bundle = example();
  for (const zoom of [1, 2.25, 5]) {
    const layout = layoutFor(VIEW, bundle.map, { zoom, panX: 0, panY: 0, follow: false });
    for (const frame of bundle.frames) {
      const scene = buildScene(bundle, frame, layout, {});
      const overlay = debugOverlay(bundle.map, layout, VIEW, scene.sprites);
      assert.ok(overlay.gridStep * layout.tile >= MIN_GRID_PX && overlay.labelStep * layout.tile >= MIN_LABEL_PX);
      for (const line of overlay.lines) {
        const origin = line.axis === "x" ? layout.offsetX : layout.offsetY;
        assert.equal(line.at, origin + line.index * layout.tile);
        assert.equal(line.index % overlay.gridStep, 0);
      }
      for (const text of overlay.texts.filter((x) => x.kind !== "resident")) {
        const at = screenToTile(layout, text.x, text.y);
        if (text.kind === "column") assert.equal(Number(text.text), at.x);
        else assert.equal(Number(text.text), at.y);
      }
      const named = overlay.texts.filter((x) => x.kind === "resident");
      const expected = [
        ...frame.residents.filter((r) => r.alive).map((r) => `${r.id} (${r.position.x},${r.position.y})`),
        ...frame.corpses.map((c) => `${c.resident_id}× (${c.position.x},${c.position.y})`),
      ].sort();
      assert.deepEqual(named.map((x) => x.text).sort(), expected);
    }
  }
  // The whole grid shows when the map fits: every boundary at a fit zoom with large tiles.
  const fit = layoutFor(VIEW, bundle.map, { zoom: 1, panX: 0, panY: 0, follow: false });
  const lines = debugOverlay(bundle.map, fit, VIEW, []).lines;
  assert.equal(lines.filter((l) => l.axis === "x").length, bundle.map.width + 1);
  assert.equal(lines.filter((l) => l.axis === "y").length, bundle.map.height + 1);
});

test("CV-T18 the overlay is drawn on request only, and the default drawing is unchanged", () => {
  const bundle = example();
  const layout = layoutFor(VIEW, bundle.map, { zoom: 1, panX: 0, panY: 0, follow: false });
  function draw(overlay) {
    const texts = [];
    const seen = [];
    const ctx = new Proxy({}, {
      get: (_t, key) => key === "fillText" ? (text) => texts.push(text) : () => {},
      set: () => true,
    });
    drawFrame(ctx, bundle, frameAt(bundle, 6), layout, VIEW, { selectedResidentId: null, overlay, onLayer: (l) => seen.push(l) });
    return { texts, seen };
  }
  const plain = draw(false);
  const debug = draw(true);
  assert.deepEqual(plain.seen, [...SCENE_LAYERS]);
  assert.deepEqual(debug.seen, [...SCENE_LAYERS]);
  for (const r of frameAt(bundle, 6).residents) {
    const label = `${r.id} (${r.position.x},${r.position.y})`;
    assert.ok(debug.texts.includes(label), label);
    assert.ok(!plain.texts.includes(label));
  }
  // The overlay only adds text after the scene's own labels.
  assert.deepEqual(debug.texts.slice(0, plain.texts.length), plain.texts);
});

test("CV-T18 the shared store keeps the tick; Debug views read it after any seek (D9 index)", () => {
  const bundle = example();
  const store = new ReplayStore();
  store.load(bundle, "replay.json");
  store.seek(4);
  // Watch and Debug render from this one store; switching mode changes neither state nor tick.
  assert.equal(store.getState().currentTick, 4);
  const panel = html(ui.ResidentPanelView, { bundle, tick: store.getState().currentTick, residentId: "ryan",
    follow: false, onClose: noop, onFollow: noop, onShowEvent: noop });
  const view = residentView(bundle, 4, "ryan");
  assert.ok(panel.includes(`tile (${view.position.x},${view.position.y})`));
  // Debug's playback marks are the whole run's index at every tick (D9); Watch's stop at the tick.
  const all = seekMarks(bundle.events, bundle.frames.at(-1).tick, "watch");
  for (const tick of [0, 4]) assert.deepEqual(seekMarks(bundle.events, tick, "debug"), all);
});

// ---------- Failed speech ----------

test("failed speech: a resolved join, a missing feedback packet and a spoken line", async () => {
  const states = [];
  const { files, source } = asImport(buildDebugIA());
  await inspectionRouter(load, (s) => states.push(s)).select(files, source);
  assert.equal(states.at(-1).status, "ready", states.at(-1).message);
  const joins = await joinAllSpeech(states.at(-1).value);
  const by = Object.fromEntries(joins.map((j) => [`${j.speaker}@${j.boundary}`, j]));
  const failed = by[`${SPEECH.failed.actor}@${SPEECH.failed.boundary}`];
  assert.equal(failed.status, "failed");
  assert.equal(failed.failureCode, SPEECH.failed.code);
  assert.ok(failed.utterance.text.includes(PRIVATE_SENTINEL));
  const missing = by[`${SPEECH.noFeedback.actor}@${SPEECH.noFeedback.boundary}`];
  assert.equal(missing.status, "unresolved");
  assert.match(missing.reason, /No packet for the speaker one boundary later/);
  const spoken = by[`${SPEECH.spoken.actor}@${SPEECH.spoken.boundary}`];
  assert.deepEqual([spoken.status, spoken.utteranceId], ["spoken", SPEECH.spoken.utteranceId]);

  const cards = html(ui.SpeechJoins, { joins });
  assert.match(cards, /3 committed utterances: 1 recorded as failed, 1 unresolved, 1 spoken/);
  assert.equal((cards.match(/Speech the system recorded as failed/g) ?? []).length, 1);
  assert.equal((cards.match(/Failed-speech join unresolved/g) ?? []).length, 1);
  assert.match(cards, /Not shown as failed speech: No packet for the speaker/);
  assert.doesNotMatch(cards, /明天见/);
  assert.match(cards, /class="failed-speech"/);
  assert.match(cards, new RegExp(`<code>${SPEECH.failed.code}</code>`));
});

test("failed speech: feedback cases decide the join; nothing is guessed", () => {
  const { index, files } = buildDebugIA();
  const read = (ref) => JSON.parse(files.find((f) => f.name === ref.parts[0].name).text);
  const submissions = read(index.attempts).submissions;
  const packet = (actor, tick) => read(index.deliveries.find((r) => r.id.endsWith(`:${String(tick).padStart(10, "0")}:${actor}`))).packet;
  const failedPacket = packet(SPEECH.failed.actor, SPEECH.failed.boundary + 1);
  const spokenPacket = packet(SPEECH.spoken.actor, SPEECH.spoken.boundary + 1);
  const orphan = packet(SPEECH.orphanFeedback.actor, SPEECH.orphanFeedback.boundary + 1);
  assert.equal(joinFeedback(failedPacket, submissions).status, "failed");
  // A non-null utterance ID is not failed speech.
  assert.equal(joinFeedback(spokenPacket, submissions), null);
  // Feedback with a failure code and no committed submission one boundary earlier.
  const unresolved = joinFeedback(orphan, submissions);
  assert.deepEqual([unresolved.status, unresolved.failureCode, unresolved.utterance],
    ["unresolved", SPEECH.orphanFeedback.code, null]);
  assert.match(unresolved.reason, /No committed submission/);
  const card = html(ui.SpeechCard, { join: unresolved });
  assert.match(card, /Failed-speech join unresolved/);
  assert.match(card, new RegExp(`feedback at boundary ${SPEECH.orphanFeedback.boundary + 1} · no committed submission`));
  assert.doesNotMatch(card, /submitted at/);
  // A submission without an utterance one boundary earlier is not joined either.
  const silent = submissions.map((s) => ({ ...s, observed_tick: SPEECH.orphanFeedback.boundary, actor_id: SPEECH.orphanFeedback.actor, utterance: null }));
  assert.match(joinFeedback(orphan, silent).reason, /carries no utterance/);
  // Contradictory feedback leaves the join unresolved.
  const spokenSubmission = submissions.find((s) => s.actor_id === SPEECH.failed.actor);
  const blank = structuredClone(failedPacket);
  blank.perception.last_utterance_feedback = { utterance_id: null, failure_code: null };
  assert.equal(joinSubmission(spokenSubmission, blank).status, "unresolved");
  blank.perception.last_utterance_feedback = null;
  assert.match(joinSubmission(spokenSubmission, blank).reason, /records no utterance feedback/);
});

test("failed speech: an unverifiable packet leaves the join unresolved", async () => {
  const ia = buildDebugIA();
  const target = ia.index.deliveries[0].parts[0].name;
  // Same size, altered byte: import accepts the part list, reading the shard fails its digest.
  ia.files = ia.files.map((f) => f.name === target ? { ...f, text: f.text.replace(/"tick":2/, '"tick":3') } : f);
  const states = [];
  const { files, source } = asImport(ia);
  await inspectionRouter(load, (s) => states.push(s)).select(files, source);
  assert.equal(states.at(-1).status, "ready");
  const failed = (await joinAllSpeech(states.at(-1).value)).find((j) => j.speaker === SPEECH.failed.actor);
  assert.equal(failed.status, "unresolved");
  assert.match(failed.reason, /failed verification: .*hash mismatch/i);
});

// ---------- CV-T06 (Debug part) ----------

test("CV-T06 Debug without IA, with a foreign IA and with a corrupted part shows no inspection loaded", async () => {
  const none = html(ui.NoInspection, {});
  assert.match(none, /No inspection loaded/);
  assert.match(none, /bound to this replay/);

  async function refused(mutate) {
    const ia = buildDebugIA();
    mutate(ia);
    const { files, source } = asImport(ia);
    const states = [];
    await inspectionRouter(load, (s) => states.push(s)).select(files, source);
    const state = states.at(-1);
    assert.equal(state.status, "error");
    const notice = html(ui.InspectionNotice, { state, onDismiss: noop });
    assert.match(notice, /No inspection loaded/);
    return state.message;
  }
  // Bound to another replay: the replay SHA-256 differs.
  const foreign = await refused((ia) => {
    ia.replay = ia.replay.replace('"tick_minutes":', '"tick_minutes": ');
  });
  assert.match(foreign, /different replay/);
  // A corrupted part whose size no longer matches the index.
  const corrupt = await refused((ia) => {
    const name = ia.index.deliveries[0].parts[0].name;
    ia.files = ia.files.map((f) => f.name === name ? { ...f, text: f.text + " " } : f);
  });
  assert.match(corrupt, /numbered part/);
});

test("CV-T06 Watch models take no inspection and never carry its private words", async () => {
  const ia = buildDebugIA();
  const { files, source } = asImport(ia);
  const states = [];
  await inspectionRouter(load, (s) => states.push(s)).select(files, source);
  assert.equal(states.at(-1).status, "ready");
  const replay = source.bundle;
  for (const { tick } of replay.frames) {
    const watch = JSON.stringify({
      cards: replay.residents.map((r) => residentCard(replay, r, tick, replay.need_thresholds)),
      dialogue: dialogueRecord(replay.events, tick),
      marks: seekMarks(replay.events, tick, "watch"),
    });
    assert.ok(!watch.includes(PRIVATE_SENTINEL));
  }
});
