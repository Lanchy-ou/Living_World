import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import {test} from "node:test";

const dist = new URL("../dist/", import.meta.url);
// Existing React diagnostics, DOM namespaces, and Ajv meta-schema identifiers are data.
// Keep the exception for the inspection schema default tied to that JSON field.
const identifiers = new Set([
  "https://react.dev/errors/", "http://json-schema.org/schema",
  "https://raw.githubusercontent.com/ajv-validator/ajv/master/lib/refs/data.json#",
  ...["1998/Math/MathML", "1999/xlink", "1999/xhtml", "2000/svg", "XML/1998/namespace"]
    .map(path => "http://www.w3.org/" + path),
  "https://json-schema.org/draft/2020-12/schema",
  ...["meta", "vocab"].flatMap(group =>
    ["applicator", "content", "core", "format-annotation", "meta-data", "unevaluated", "validation"]
      .map(name => "https://json-schema.org/draft/2020-12/" + group + "/" + name)),
]);

function checkUrls(text, js) {
  if (js) text = text.replace(/("endpoint":\s*\{\s*"default":\s*)"https:\/\/api\.deepseek\.com\/responses"/g, "$1null");
  for (const m of text.matchAll(/(?:https?:\/\/|(?<=["'\x60(])\/\/)[^\s"'\x60<>\\)]+/gi)) {
    assert.ok(js && identifiers.has(m[0]), "External URL in production output: " + m[0]);
  }
}

test("CV-T12 production CSS and JS refer only to local resources and ship every font licence", () => {
  const assets = new URL("assets/", dist);
  for (const name of readdirSync(assets).filter(name => /\.(css|js)$/.test(name))) {
    checkUrls(readFileSync(new URL(name, assets), "utf8"), name.endsWith(".js"));
  }
  const notices = readdirSync(new URL("licences/", dist));
  assert.equal(notices.length, 7);
  for (const name of notices) assert.match(readFileSync(new URL("licences/" + name, dist), "utf8"), /SIL OPEN FONT LICENSE/i);
});

test("CV-T12 catches a remote font, module URL or protocol-relative request", () => {
  for (const [code, js] of [["url(https://example.com/foo.woff2)", false],
    ["import('https://example.org/x.js')", true], ["fetch('//example.org/font')", true],
    ["fetch('https://api.deepseek.com/responses')", true]]) {
    assert.throws(() => checkUrls(code, js), /External URL/);
  }
});
