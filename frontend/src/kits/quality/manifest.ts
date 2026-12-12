import type { Lod } from "./stage.ts";

interface Stop { file: string; triangles: number }
export interface Manifest {
  id: string;
  title: string;
  approach: string;
  watchClay?: boolean;
  stops: Record<Lod, Stop>;
}

// Resolve against Vite's actual file list. A missing URL can return the HTML
// application shell with status 200 in development.
export function readModels(files: Record<string, Manifest>, assets: string[], href: string) {
  const available = new Set(assets.map(path => new URL(path, href).href));
  const ids = new Set<string>();
  return Object.entries(files).map(([path, entry]) => {
    const base = new URL(path, href);
    if (![entry?.id, entry?.title, entry?.approach].every(value => typeof value === "string" && value.trim())) {
      throw Error(`${path}: missing id, title or approach`);
    }
    if (entry.watchClay !== undefined && typeof entry.watchClay !== "boolean") {
      throw Error(`${path}: watchClay must be boolean`);
    }
    if (ids.has(entry.id)) throw Error("Duplicate model id " + entry.id);
    ids.add(entry.id);
    for (const lod of ["close", "mid", "map"] as const) {
      const stop = entry.stops?.[lod];
      const field = `${path}: stops.${lod}`;
      if (!stop) throw Error(field + " is required");
      if (typeof stop.file !== "string" || !available.has(new URL(stop.file, base).href)) {
        throw Error(`${field}.file must name an existing GLB (received ${stop.file})`);
      }
      if (!Number.isInteger(stop.triangles) || stop.triangles < 1) throw Error(field + ".triangles must be a positive integer");
    }
    return { ...entry, base };
  }).sort((a, b) => a.id.localeCompare(b.id));
}
