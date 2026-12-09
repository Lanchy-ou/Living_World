// FE-06: the entity inspector of the Debug drawer. For a picked row it shows the name, the
// place and the descriptor words a resident there would get, in English or Chinese, and
// nothing else about the row (display-envelope-v0.3 §3; acceptance 3).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { after, before, test } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { entityMessages } from "../src/i18n/entities.ts";
import { DRAWER_TABS, DRAWER_TITLES } from "../src/panels/drawerTabs.ts";
import { entityDetail, entityGroups, entityName } from "../src/panels/entityView.ts";
import { busyScene } from "./lib/watch-scenes.mjs";

const hand = JSON.parse(readFileSync(new URL("./fixtures/fe06/hand.json", import.meta.url), "utf8"));
const catalogue = JSON.parse(readFileSync(new URL("../public/clay/library.record.json", import.meta.url)))[0].specimens;
const vocabulary = readFileSync(new URL("../../content/vocabulary/vocab-0.1.toml", import.meta.url), "utf8");
const { en, zh } = entityMessages;
const frame = hand.frames[0];
const row = (archetype, where = "tile") => frame.entities.find(entity => entity.archetype_id === archetype && entity.where.kind === where);
const detail = (entity, copy) => entityDetail(frame, entity.id, hand.residents, copy);

let server, ui;
before(async () => {
  server = await createServer({
    configFile: false, server: { middlewareMode: true, watch: null }, appType: "custom", esbuild: { jsx: "automatic" },
  });
  ui = await server.ssrLoadModule("/src/panels/EntityPanel.tsx");
});
after(() => server?.close());
const html = (component, props) => renderToStaticMarkup(createElement(component, props));

test("both languages name every library archetype, deposit kind and cord", () => {
  for (const copy of [en, zh]) {
    for (const { group, archetype, material } of catalogue) {
      const name = entityName({ archetype_id: archetype, material_id: material ?? null }, copy);
      assert.ok(name !== archetype && name.length > 0, `${archetype} ${material}`);
      // A deposit and a cord are told apart by material.
      if (group === "deposit") assert.notEqual(name, copy.archetypes.deposit);
      if (archetype === "cord") assert.notEqual(name, copy.archetypes.cord);
    }
  }
  assert.equal(new Set(["clay", "grass", "stone", "flint", "wood", "vine"].map(material => zh.deposits[material])).size, 6);
  // An archetype or a material of a later pack keeps its recorded identifier.
  assert.equal(entityName({ archetype_id: "woven_basket", material_id: "grass" }, zh), "woven_basket");
  assert.equal(entityName({ archetype_id: "deposit", material_id: "obsidian" }, en), "Deposit");
  assert.equal(entityName({ archetype_id: "cord", material_id: "hemp" }, zh), "绳子");
});

test("both languages have a string for every visible property and word of the vocabulary", () => {
  const properties = vocabulary.split("[[property]]").slice(1).map(block => ({
    id: /id = "([^"]+)"/.exec(block)[1], words: [...block.split("[[")[0].matchAll(/word = "([^"]+)"/g)].map(match => match[1]),
  })).filter(property => property.words.length > 0);
  assert.ok(properties.length >= 12);
  for (const { id, words } of properties) {
    assert.ok(en.properties[id] && zh.properties[id], id);
    for (const word of words) assert.ok(zh.words[word] && zh.words[word] !== word, word);
  }
  // The built-in progress words of a process (spec §3).
  for (const word of ["started", "halfway", "nearly_done"]) assert.ok(zh.words[word], word);
  assert.ok(en.properties.progress && zh.properties.progress);
  assert.equal(en.words.nearly_done, "nearly done");
});

test("the inspector rows are the name, the place and the row's words, and nothing else", () => {
  const fire = row("campfire");
  assert.deepEqual(detail(fire, en).rows, [
    { label: "Name", value: "Campfire" },
    { label: "Place", value: `On tile (${fire.position.x}, ${fire.position.y})` },
    { label: "Fire", value: "burning" },
  ]);
  assert.deepEqual(detail(fire, zh).rows, [
    { label: "名称", value: "营火" },
    { label: "位置", value: `在格子 (${fire.position.x}, ${fire.position.y})` },
    { label: "火势", value: "燃烧" },
  ]);
  // One row per descriptor, in the file's order; the labels are the name, the place and the properties.
  for (const entity of frame.entities) {
    for (const copy of [en, zh]) {
      const shown = detail(entity, copy);
      assert.equal(shown.rows.length, 2 + entity.descriptors.length, entity.id);
      assert.equal(shown.words, entity.descriptors.length);
      assert.deepEqual(shown.rows.slice(2).map(line => line.label),
        entity.descriptors.map(d => copy.properties[d.property_id]), entity.id);
    }
    assert.deepEqual(detail(entity, en).rows.slice(2).map(line => line.value),
      entity.descriptors.map(d => (d.value === "nearly_done" ? "nearly done" : d.value)));
  }
  // The words that only the inspector shows (spec §3): the wear of an axe, the water of a pot.
  assert.deepEqual(detail(row("stone_axe"), zh).rows.slice(2), [{ label: "硬度", value: "坚硬" }, { label: "刃口", value: "锋利" },
    { label: "结实程度", value: "结实" }, { label: "磨损", value: "有磨损" }]);
  assert.deepEqual(detail(row("clay_pot"), en).rows.at(-1), { label: "Water", value: "one serving" });
  // Acceptance 3: a stack of five shows no count, and the row's ID and material are not listed.
  const stack = frame.entities.find(entity => entity.quantity === 5);
  for (const line of detail(stack, en).rows.filter(line => line.label !== "Place")) assert.ok(!/\d/.test(line.value), line.value);
  assert.ok(!JSON.stringify(detail(stack, en)).includes("wood"));
  // A property or a word without a string is shown as recorded; a row without words says so.
  const odd = structuredClone(frame);
  odd.entities[0].descriptors = [{ property_id: "glow", value: "faint" }];
  assert.deepEqual(entityDetail(odd, odd.entities[0].id, hand.residents, zh).rows.at(-1), { label: "glow", value: "faint" });
  assert.equal(detail(row("shelter"), en).words, 0);
  assert.equal(entityDetail(frame, "e:missing", hand.residents, en), null);
});

test("a held row names its holder and a row in a site names the site", () => {
  const held = row("stone_axe", "held"), ella = frame.residents.find(resident => resident.id === "ella").position;
  assert.equal(detail(held, en).rows[1].value, `Held by Ella at (${ella.x}, ${ella.y})`);
  assert.equal(detail(held, zh).rows[1].value, `Ella 手持，位于 (${ella.x}, ${ella.y})`);
  const inside = row("grass_tuft", "in");
  assert.equal(detail(inside, en).rows[1].value, `In the shelter site at (${inside.position.x}, ${inside.position.y})`);
  assert.equal(detail(inside, zh).rows[1].value, `在 (${inside.position.x}, ${inside.position.y}) 的庇护所工地里`);
});

test("the list groups the frame's rows by the kind of place, in the file's order", () => {
  const groups = entityGroups(frame, hand.residents, en);
  assert.deepEqual(groups.map(group => [group.kind, group.title]),
    [["tile", "On the map"], ["held", "Held by a resident"], ["in", "Inside a site"]]);
  for (const group of groups) {
    assert.deepEqual(group.entries.map(entry => entry.id),
      frame.entities.filter(entity => entity.where.kind === group.kind).map(entity => entity.id));
  }
  assert.equal(groups.flatMap(group => group.entries).length, frame.entities.length);
  assert.deepEqual(entityGroups(busyScene().frames[0], hand.residents, en), []);
});

test("the Debug drawer has an Entities tab that lists the rows and waits for a pick", () => {
  assert.ok(DRAWER_TABS.includes("entities"));
  assert.equal(DRAWER_TITLES.entities, "Entities");
  const page = html(ui.EntityInspector, { bundle: hand, tick: 0 });
  assert.match(page, /<h2>Entities at tick 0/);
  assert.match(page, /aria-pressed="true"[^>]*>EN</);
  for (const title of ["On the map", "Held by a resident", "Inside a site"]) assert.ok(page.includes(`<h3>${title}</h3>`), title);
  assert.equal(page.match(/<li>/g).length, frame.entities.length);
  assert.ok(page.includes("Pick a row to see what a resident there would see."));
  assert.ok(!page.includes("<dl>"));
  // A display/0.2 replay has no rows: the tab says so and lists nothing.
  const empty = html(ui.EntityInspector, { bundle: busyScene(), tick: 0 });
  assert.ok(empty.includes("This frame has no entity rows."));
  assert.ok(!empty.includes("<li>") && !empty.includes("Pick a row"));
  // The drawer shows the panel under that tab.
  assert.match(readFileSync(new URL("../src/panels/InfoDrawer.tsx", import.meta.url), "utf8"),
    /tab === "entities" && <EntityPanel store=\{store\} \/>/);
});
