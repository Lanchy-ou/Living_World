// Build a local-only Watch test page. Never empty the output folder.
import { writeFile } from "node:fs/promises";
import { join } from "node:path";
import { build } from "vite";

const [outDir, input = "tests/hq06-scene.mjs"] = process.argv.slice(2);
await build({
  configFile: false, envDir: false,
  build: {
    outDir, target: "esnext", emptyOutDir: false,
    rolldownOptions: { input, output: { entryFileNames: "fixture.js" } },
  },
});
await writeFile(join(outDir, "index.html"), `<!doctype html>
<meta charset="utf-8"><title>Watch capture</title><link rel="icon" href="data:,">
<style>body{margin:0;overflow:hidden} canvas{width:1600px;height:924px}</style>
<canvas></canvas><div></div><script type="module" src="./fixture.js"></script>`);
