import { resolve } from "node:path";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

const directory = fileURLToPath(new URL(".", import.meta.url));
const entries = ["index.html", "field-notes/index.html", "observatory/index.html", "island-stories/index.html"]
  .map(file => resolve(directory, file))
  .filter(file => existsSync(file));

export default defineConfig(({ mode }) => {
  if (mode === "observatory") {
    return {
      root: resolve(directory, "observatory"),
      base: "./",
      plugins: [react(), viteSingleFile()],
      build: { outDir: resolve(directory, "dist/observatory"), emptyOutDir: false },
    };
  }
  // Preserve the existing standalone build entry used by Field Notes.
  const demo = process.env.DEMO;
  return {
    base: "./",
    plugins: demo ? [react(), viteSingleFile()] : [react()],
    server: { port: 5190, strictPort: true },
    build: demo
      ? { outDir: `dist/${demo}`, emptyOutDir: false, rollupOptions: { input: resolve(directory, `${demo}/index.html`) } }
      : { emptyOutDir: false, rollupOptions: { input: entries } },
  };
});
