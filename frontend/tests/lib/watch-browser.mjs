// Direct browser acceptance check. Run from frontend with a Chromium executable as argv[2].
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdir, mkdtemp, readFile, readdir, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { setTimeout as delay } from "node:timers/promises";
import { createServer } from "vite";

async function waitFor(read) {
  const end = Date.now() + 25000;
  do {
    const value = await read();
    if (value) return value;
    await delay(100);
  } while (Date.now() < end);
  throw new Error("Timed out waiting for " + read.toString());
}

const server = await createServer({ server: { host: "127.0.0.1", port: 0, hmr: false, watch: null } });
await server.listen();
const profile = await mkdtemp(join(tmpdir(), "de02-browser-"));
const browser = spawn(
  process.argv[2],
  [
    "--headless",
    "--disable-background-networking",
    "--no-first-run",
    "--remote-debugging-port=0",
    "--user-data-dir=" + profile,
    "about:blank",
  ],
  { windowsHide: true, stdio: "ignore" },
);
let ws;
try {
  const port = await waitFor(
    async () =>
      (await readFile(join(profile, "DevToolsActivePort"), "utf8").catch(() => "")).split(/\r?\n/)[0],
  );
  const tabs = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
  ws = new WebSocket(tabs.find((t) => t.type === "page").webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
  });
  const pending = new Map();
  let sequence = 0;
  ws.onmessage = ({ data }) => {
    const row = JSON.parse(data);
    if (row.method === "Runtime.exceptionThrown")
      console.error(row.params.exceptionDetails.exception?.description);
    const request = pending.get(row.id);
    if (request) {
      pending.delete(row.id);
      if (row.error) request.reject(Error(row.error.message));
      else request.resolve(row.result);
    }
  };
  const send = (method, params = {}) =>
    new Promise((resolve, reject) => {
      const id = ++sequence;
      pending.set(id, { resolve, reject });
      ws.send(JSON.stringify({ id, method, params }));
    });
  const evaluate = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  const text = () => evaluate("document.body?.innerText ?? ''");
  const see = async (phrase) => {
    try {
      await waitFor(async () => (await text()).toLowerCase().includes(phrase.toLowerCase()));
    } catch {
      throw Error("Expected " + phrase + " on page:\n" + (await text()));
    }
  };
  const click = (label) =>
    evaluate(
      `[...document.querySelectorAll('button')].find(b => b.textContent.trim() === ${JSON.stringify(label)} || b.getAttribute('aria-label') === ${JSON.stringify(label)}).click()`,
    );
  async function pick(selector, files) {
    const { root } = await send("DOM.getDocument");
    const { nodeId } = await send("DOM.querySelector", { nodeId: root.nodeId, selector });
    await send("DOM.setFileInputFiles", { nodeId, files });
  }
  await send("Emulation.setDeviceMetricsOverride", {
    width: 1680,
    height: 1000,
    deviceScaleFactor: 1,
    mobile: false,
  });
  await send("Runtime.enable");
  await send("Page.navigate", { url: server.resolvedUrls.local[0] });
  // The app opens in Watch, in zh (ACC-01); this script checks Debug.
  await see("调试");
  await click("调试");
  await see("Watch a recorded island");
  // The bundled example is the ACC-01 showcase replay (Gate 3 decision 4), fetched on demand.
  await click("Example");
  await see("showcase-day1.json (recorded v2 example)");
  await click("Last tick");
  await see("Tick 144");
  await click("First tick");
  await see("Tick 0");
  const fixture = (name) => resolve("tests/fixtures/display-v2", name);
  await pick("input[aria-label='Replay file']", [fixture("dialogue.json")]);
  await see("dialogue.json");
  await click("Step forward");
  await see("Tick 1");
  await click("Last tick");
  await see("Tick 5");
  await click("Events");
  await see("Public dialogue");
  await click("Step back");
  await see("Tick 4");
  await evaluate(`(async () => {
    const response = await fetch('/tests/fixtures/display-v2/replay.json');
    const dt = new DataTransfer();
    dt.items.add(new File([await response.arrayBuffer()], "dropped.json"));
    document.querySelector('main').dispatchEvent(new DragEvent('drop',{bubbles:true,dataTransfer:dt}));
  })()`);
  await see("dropped.json");
  await see("Tick 0");
  await click("Step forward");
  await see("Tick 1");
  await pick("input[aria-label='Replay file']", [fixture("retired-v2.json")]);
  await see("This replay uses the retired 0.1 display format.");
  assert.match(await text(), /dropped\.json/);
  await see("Tick 1");
  if (process.argv[3]) {
    // Chromium's file reader cannot traverse pytest's owner-only Windows temp directory.
    const source = resolve(process.argv[3]);
    const archive = join(profile, "fixture");
    await mkdir(archive);
    const files = await readdir(source);
    for (const name of files) await writeFile(join(archive, name), await readFile(join(source, name)));
    const replayPath = join(profile, "replay.json");
    await writeFile(replayPath, await readFile(join(source + "-source", "replay.json")));
    await click("Dismiss");
    await pick("input[aria-label='Replay file']", [replayPath]);
    await see("Tick 0");
    const watch = await text();
    assert.doesNotMatch(
      watch,
      /failed speech only|private-citation-only|terminal-only intention|rejected output only/,
    );
    await pick(
      "input[aria-label='Inspection files']",
      files.map((name) => join(archive, name)),
    );
    await see("Decision debug");
    await click("Decision debug");
    await see("Inspection record");
    await evaluate(`(() => {
      const select = document.querySelector('.p3-selectors select');
      select.value = [...select.options].find(o=>o.textContent.endsWith(':0000000001:ella')).value;
      select.dispatchEvent(new Event('change',{bubbles:true}));
    })()`);
    // FE-05: the packet's failed-speech join shows as a card without a further click.
    await see("Speech the system recorded as failed");
    await see("failed speech only");
  }
  console.log(
    "Passed bundled example, picker, drop, seek and retired-file refusal" +
      (process.argv[3] ? ", plus feedback-confirmed private speech in Debug." : "."),
  );
  await send("Browser.close");
} finally {
  ws?.close();
  browser.kill();
  await server.close();
}
