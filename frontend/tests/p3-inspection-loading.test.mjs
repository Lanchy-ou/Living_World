import assert from "node:assert/strict";
import { test } from "node:test";
import { createReplayWithSource } from "../src/p3/loadState.ts";
import { exampleText, validator } from "./lib/env.mjs";

const raw = new TextEncoder().encode("\ufeff" + exampleText + "\n").buffer;
const file = (name, arrayBuffer) => ({ name, size: raw.byteLength, arrayBuffer });

test("latest replay selection alone delivers its exact original bytes", async () => {
  const loaded = [];
  const errors = [];
  const { file: selectReplay, example } = createReplayWithSource(
    validator.validateText,
    (bundle, name, bytes) => loaded.push({ bundle, name, bytes }),
    (error) => errors.push(error),
  );
  const firstRead = Promise.withResolvers();
  const first = selectReplay(file("slow.json", () => firstRead.promise));
  await selectReplay(file("current.json", async () => raw));
  firstRead.resolve(raw.slice(0));
  await first;
  assert.equal(loaded.length, 1);
  assert.equal(loaded[0].name, "current.json");
  assert.equal(loaded[0].bytes, raw);
  assert.deepEqual(errors, []);
  const unreadable = selectReplay(file("missing.json", async () => { throw new Error("read failed"); }));
  await unreadable;
  assert.equal(loaded.length, 1);
  assert.equal(errors[0].kind, "file_read");
  const later = Promise.withResolvers();
  const pending = selectReplay(file("another.json", () => later.promise));
  await example("Example", () => validator.validateText(exampleText));
  later.resolve(raw);
  await pending;
  assert.equal(loaded.length, 2);
  assert.equal(loaded[1].name, "Example");
  assert.equal(loaded[1].bytes, null);
});
