// Produce a local, minified capture harness with the dev-only branch enabled.
// Run from frontend with an absolute scratch directory. Never empty it.
import { copyFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { build } from "vite";

const outDir = process.argv[2];
await build({
  configFile: false, envDir: false,
  define: { "import.meta.env.DEV": "true" },
  build: {
    outDir, emptyOutDir: false, target: "esnext",
    rolldownOptions: {
      input: "tests/hq02-trial.mjs",
      output: { entryFileNames: "trial.js" },
    },
  },
});
await copyFile("specimens/clay/village.glb", join(outDir, "village.glb"));
await writeFile(join(outDir, "index.html"), `<!doctype html>
<meta charset="utf-8"><title>HQ-02</title><link rel="icon" href="data:,">
<style>body {margin:0; overflow:hidden} canvas {width:1600px;height:924px}</style>
<canvas></canvas><div></div><script type="module" src="./trial.js"></script>`);
