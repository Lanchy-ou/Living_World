import assert from "node:assert/strict";
import { test } from "node:test";
import { entryTreatments, residentAccents, textPairs, themeProperties } from "../src/theme/watch.ts";
import { defaultLanguage, messages } from "../src/i18n/watch.ts";

test("Watch custom properties pin the INT-01 root tokens at 724ce2c and the signed paper and type roles", () => {
  assert.deepEqual(themeProperties, {
    "--ink": "#1b3032",
    "--mat": "#193438",
    "--deep": "#132b30",
    "--stock": "#f5eddb",
    "--sheet": "#fff9eb",
    "--line": "#c8bda3",
    "--muted": "#525e56",
    "--foil": "#edc784",
    "--rim": "clamp(20px, 2.4vw, 40px)",
    "--serif": 'Fraunces, "Noto Serif SC", serif',
    "--sans": 'Nunito, "Noto Sans SC", sans-serif',
    "--mono": '"Courier Prime", "Noto Serif SC", serif',
    "--hand": '"Shantell Sans", "Xiaolai SC", cursive',
    "--paper-backdrop": "linear-gradient(110deg,#ececdbf5,#f1ede2f2 54%,#e8edddf5)",
    "--body-min": "15px",
    "--speech-min": "17px",
    "--numbers": "tabular-nums",
  });
  assert.deepEqual(residentAccents, {
    ella: { letter: "E", shirt: "#a4543b" },
    mia: { letter: "M", shirt: "#2e6464" },
    ryan: { letter: "R", shirt: "#5f7689" },
    leo: { letter: "L", shirt: "#ae8229" },
    hana: { letter: "H", shirt: "#6b4a6e" },
  });
});

function luminance(hex) {
  const [r, g, b] = hex
    .slice(1)
    .match(/../g)
    .map((h) => parseInt(h, 16) / 255)
    .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return r * 0.2126 + g * 0.7152 + b * 0.0722;
}

test("each text pair has 4.5:1 contrast and the nine record treatments have distinct non-colour cues", () => {
  for (const [role, pair] of Object.entries(textPairs)) {
    const [dark, light] = pair.map((p) => luminance(themeProperties[p])).sort((a, b) => a - b);
    assert.ok((light + 0.05) / (dark + 0.05) >= 4.5, role);
  }
  assert.deepEqual(Object.keys(entryTreatments), [
    "verbatim",
    "template",
    "actOnly",
    "terms",
    "reply",
    "agreement",
    "delivery",
    "ownWords",
    "failedSpeech",
  ]);
  assert.equal(new Set(Object.values(entryTreatments).map((s) => s.treatment)).size, 9);
  assert.equal(entryTreatments.verbatim.face, "--hand");
  assert.equal(entryTreatments.ownWords.face, "--hand");
  assert.equal(entryTreatments.reply.face, "inherit");
});

test("Chinese is the default and every label, template and term formatter exists in both languages", () => {
  assert.equal(defaultLanguage, "zh");
  function compare(zh, en) {
    assert.deepEqual(Object.keys(zh).sort(), Object.keys(en).sort());
    for (const key of Object.keys(en)) {
      assert.equal(typeof zh[key], typeof en[key], key);
      if (typeof en[key] === "object") compare(zh[key], en[key]);
      else if (typeof en[key] === "string") assert.ok(zh[key].trim() && en[key].trim(), key);
    }
  }
  compare(messages.zh, messages.en);
  for (const copy of Object.values(messages)) {
    assert.deepEqual(Object.keys(copy.templateText).sort(), Object.keys(copy.act).sort());
    assert.deepEqual(Object.keys(copy.act).sort(), ["accept", "propose", "refuse", "statement"]);
  }
});
