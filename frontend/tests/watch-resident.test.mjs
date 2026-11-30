import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { needDisplay, ownWords, residentCard } from "../src/watch/resident.ts";

const fixture = JSON.parse(readFileSync(new URL("./fixtures/display-v2/dialogue.json", import.meta.url)));
const recorded = { urgent_satiety_below: 21, urgent_hydration_below: 44, urgent_stamina_below: 13 };
const bounds = { min_value: 0, max_value: 200 };
const healthy = { health: 200, hydration: 200, satiety: 200, stamina: 200 };

test("CV-T05a dated words survive reason-only and continue rows, clear and backwards seeks", () => {
  const [setRow, clearRow] = fixture.self_reports;
  const rows = [
    setRow,
    { ...setRow, tick: 1, intention: null, reason: "继续。 " },
    { ...setRow, tick: 2, intention: { set: " Wait. " }, reason: null },
    { ...clearRow, tick: 3 },
  ];
  for (const [tick, intention, reasons] of [
    [0, { tick: 0, text: "Fetch water." }, [{ tick: 0, text: "The bottle is here." }]],
    [1, { tick: 0, text: "Fetch water." }, [{ tick: 1, text: "继续。 " }]],
    [2, { tick: 2, text: " Wait. " }, []],
    [3, null, []],
    [4, null, []],
    [2, { tick: 2, text: " Wait. " }, []],
  ]) {
    assert.deepEqual(ownWords(rows, "ryan", tick), { treatment: "ownWords", intention, reasons });
    assert.equal(ownWords(rows, "ella", tick).intention, null);
  }
});

test("CV-T08 each boundary immediately below, equal and above, with health and expression precedence", () => {
  for (const thresholds of [recorded, null]) {
    const boundaries = thresholds
      ? { health: null, hydration: 44, satiety: 21, stamina: 13 }
      : { health: 60, hydration: 60, satiety: 60, stamina: 80 };
    for (const [key, boundary] of Object.entries(boundaries)) {
      for (const delta of [-1, 0, 1]) {
        const value = boundary === null ? 0 : boundary + delta;
        const display = needDisplay({ ...healthy, [key]: value }, bounds, thresholds, "en");
        const cell = display.needs.find((cell) => cell.key === key);
        const low = boundary !== null && (thresholds ? delta <= 0 : delta < 0);
        assert.deepEqual([cell.value, cell.low], [value, low], key);
        assert.equal(
          display.expression,
          low
            ? { health: "worried", hydration: "worried", satiety: "hungry", stamina: "tired" }[key]
            : "calm",
        );
        assert.equal(display.caption, "Based on needs");
        assert.equal(display.lowLabel, "Low");
        assert.equal(display.thresholdLabel, thresholds ? "Recorded threshold" : "Display constant");
      }
    }
    assert.equal(
      needDisplay({ ...healthy, stamina: 0, satiety: 0 }, bounds, thresholds).expression,
      "hungry",
    );
    assert.equal(
      needDisplay({ ...healthy, satiety: 0, hydration: 0 }, bounds, thresholds).expression,
      "worried",
    );
  }
});

test("card reads the configured controller, action, four need cells and exact carried quantities at its tick", () => {
  const replay = structuredClone(fixture);
  const ryan = replay.residents.find((r) => r.id === "ryan");
  Object.assign(replay.frames[2].residents[2], { fruit_count: 3, canteen_servings: 0 });
  for (const lang of ["en", "zh"]) {
    const at = (tick) => residentCard(replay, ryan, tick, recorded, lang);
    const card = at(2);
    assert.equal(card.name, ryan.display_name);
    assert.equal(card.control, "model");
    assert.equal(card.controllerLabel, lang === "en" ? "Model resident" : "模型居民");
    assert.equal(card.caption, lang === "en" ? "Based on needs" : "依据需求数值");
    assert.deepEqual(
      card.needs.map((n) => n.value),
      card.needs.map((n) => replay.frames[2].residents[2][n.key]),
    );
    assert.equal(card.needs.length, 4);
    assert.deepEqual(
      [card.action, card.actionLabel, card.fruitCount, card.canteenServings],
      ["wait", lang === "en" ? "Waiting" : "等待", 3, 0],
    );
    assert.deepEqual([at(3).action, at(3).canteenServings, at(0).canteenServings], [null, null, 2]);
    assert.equal(at(0).ownWords.intention.text, "Fetch water.");
    assert.equal(at(1).ownWords.intention, null);
  }
  const state = replay.frames[1].residents[2];
  state.active_action.action_type = "pack-specific-verb";
  assert.equal(residentCard(replay, ryan, 1, null).actionLabel, "pack-specific-verb");
  state.alive = false;
  state.active_action = null;
  assert.equal(residentCard(replay, ryan, 1, null, "en").actionLabel, "Dead");
});
