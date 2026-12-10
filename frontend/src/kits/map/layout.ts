// A generated map assembled from the two kits: land (terrain.ts), towns (town.ts), the
// ground pieces that draw the land, and the scatter that stands on it. Pure data, no
// drawing: the map page and the tests share it. A dev-only demo (MAP-01), not a world rule.
import { noise } from "../../render3d/field.ts";
import type { KitRow } from "../town/sets.ts";
import { meeting, type CoverClay } from "./joiner.ts";
import { SIZE, makeLand, type Land } from "./terrain.ts";
import { makeTowns, type Piece, type Towns } from "./town.ts";

/** One row of the landform kit's catalogue (its kit page's `CatalogueRow`). */
export interface CatalogueRow {
  node: string;
  group: "cover" | "edge" | "scatter";
  kind: string;
  landform: "temperate" | "snow";
  covers?: [string, string];
  mask?: number;
  slant?: number;
  triangles: { close: number; mid: number; map: number };
}
/** The landform kit's catalogue: its pieces and the plain clay of every cover. */
export interface Catalogue { pieces: CatalogueRow[]; covers: CoverClay[] }

/**
 * Corner bits of a ground piece: NW = 1, NE = 2, SE = 4, SW = 8; border bits (N, E, S, W)
 * turn the same way. As the landform kit's page: a clockwise quarter turn moves every bit up.
 */
export const turnMask = (mask: number, quarters: number) => ((mask << quarters) | (mask >> (4 - quarters))) & 15;

/** A kit piece on the ground: the node, its corner or place in tiles, its turn in quarters and its size. */
export interface Placement { node: string; x: number; z: number; turn: number; scale: number }
/** A tile corner no kit piece draws: its four covers (NW, NE, SE, SW) and the slant of its seam. */
export interface Joint { x: number; z: number; corners: string[]; slant: number; key: string }

/** The two tiles beyond border k of the piece at tile corner (0, 0), as (x, z) steps (the landform kit page's `groundOf`). */
const BEYOND = [[[-1, -2], [0, -2]], [[1, -1], [1, 0]], [[0, 1], [-1, 1]], [[-2, 0], [-2, -1]]];
/** The corner whose cover differs from the other three, if a piece has one. */
function oddCorner(corners: readonly string[]) {
  const odd = corners.findIndex(cover => corners.filter(other => other === cover).length === 1);
  return odd >= 0 && new Set(corners).size === 2 && corners.filter(cover => cover === corners[odd]).length === 1 ? odd : -1;
}

/** What a hard corner is: three or four covers, or a pair the kit has no edge for. */
export const hardClass = (corners: readonly string[]) => {
  const kinds = [...new Set(corners)].sort();
  if (kinds.length > 2) return `${kinds.length === 3 ? "three" : "four"}: ${kinds.join(" | ")}`;
  if (kinds.length === 2 && !meeting(kinds[0], kinds[1]).listed) return `pair: ${kinds.join(" | ")}`;
  return undefined;
};

/**
 * The ground pieces of a cover map: a piece on every tile corner, taking the covers of the
 * four tiles around it; beyond the map the border tiles repeat. One cover is a kit swatch, a
 * pair the kit lists is a kit edge piece chosen and turned as the kit chooses it (with its
 * slant on a diagonal run), and anything else is a joint, drawn by a joiner. A pair the kit
 * does not list takes the same slant rule, so a joiner's diagonal runs straight too.
 */
export function groundPieces(covers: readonly (readonly string[])[], seed: number, catalogue: Catalogue) {
  const height = covers.length, width = covers[0].length;
  const at = (x: number, z: number) => covers[Math.min(height - 1, Math.max(0, z))][Math.min(width - 1, Math.max(0, x))];
  const swatches = new Map<string, string[]>(), edges = new Map<string, CatalogueRow[]>();
  for (const row of catalogue.pieces) {
    if (row.group === "cover") swatches.set(row.kind, [...swatches.get(row.kind) ?? [], row.node]);
    if (row.group === "edge") edges.set(row.covers!.join("|"), [...edges.get(row.covers!.join("|")) ?? [], row]);
  }
  const pieces: Placement[] = [], joints: Joint[] = [];
  for (let j = 0; j <= height; j++) for (let i = 0; i <= width; i++) {
    const corners = [at(i - 1, j - 1), at(i, j - 1), at(i, j), at(i - 1, j)];
    const kinds = [...new Set(corners)];
    const pick = <T>(list: readonly T[], salt: number) => list[Math.floor(noise(i, j, seed ^ salt) * list.length)];
    if (kinds.length === 1) {
      pieces.push({ node: pick(swatches.get(kinds[0])!, 0x72), x: i, z: j, turn: 0, scale: 1 });
      continue;
    }
    let slant = 0;
    const odd = oddCorner(corners);
    if (odd >= 0) for (const border of [(odd + 3) % 4, odd]) {
      if (BEYOND[border].every(([dx, dz]) => at(i + dx, j + dz) === corners[odd])) slant |= 1 << border;
    }
    if (kinds.length === 2) {
      const pair = meeting(kinds[0], kinds[1]);
      const rows = edges.get(pair.key);
      if (rows) {
        const mask = corners.reduce((bits, cover, corner) => bits | (cover === pair.second ? 1 << corner : 0), 0);
        let placed = false;
        for (let quarters = 0; quarters < 4 && !placed; quarters++) {
          const fitting = rows.filter(row => turnMask(row.mask!, quarters) === mask && turnMask(row.slant!, quarters) === slant);
          if (fitting.length) { pieces.push({ node: pick(fitting, 0x71).node, x: i, z: j, turn: quarters, scale: 1 }); placed = true; }
        }
        if (placed) continue;
      }
    }
    if (kinds.length > 2) slant = 0;
    joints.push({ x: i, z: j, corners, slant, key: `${corners.join(",")}/${slant}` });
  }
  return { pieces, joints };
}

/**
 * Scatter per tile of each cover: the first kind whose chance comes up stands there. These
 * are the densities of the landform kit's page (its `DENSITY`), repeated here.
 */
export const DENSITY: Record<"temperate" | "snow", Record<string, { kind: string; perTile: number }[]>> = {
  temperate: {
    forest: [{ kind: "broadleaf", perTile: 0.46 }, { kind: "conifer", perTile: 0.34 }, { kind: "bush", perTile: 0.06 },
      { kind: "log", perTile: 0.04 }, { kind: "boulder", perTile: 0.02 }],
    grass: [{ kind: "broadleaf", perTile: 0.03 }, { kind: "conifer", perTile: 0.02 }, { kind: "bush", perTile: 0.04 },
      { kind: "tallgrass", perTile: 0.08 }, { kind: "flowers", perTile: 0.05 }, { kind: "boulder", perTile: 0.02 },
      { kind: "rocks", perTile: 0.03 }, { kind: "log", perTile: 0.01 }],
    meadow: [{ kind: "flowers", perTile: 0.6 }, { kind: "tallgrass", perTile: 0.12 }, { kind: "bush", perTile: 0.03 },
      { kind: "broadleaf", perTile: 0.02 }],
    earth: [{ kind: "rocks", perTile: 0.14 }, { kind: "boulder", perTile: 0.08 }, { kind: "log", perTile: 0.03 }],
    bank: [{ kind: "reeds", perTile: 0.3 }, { kind: "rocks", perTile: 0.06 }],
    sand: [{ kind: "rocks", perTile: 0.05 }],
  },
  snow: {
    snow: [{ kind: "snowconifer", perTile: 0.14 }, { kind: "wintertree", perTile: 0.05 }, { kind: "snowboulder", perTile: 0.03 },
      { kind: "drygrass", perTile: 0.07 }, { kind: "icerocks", perTile: 0.01 }],
    ice: [{ kind: "icerocks", perTile: 0.12 }],
    frozen: [{ kind: "drygrass", perTile: 0.3 }, { kind: "snowboulder", perTile: 0.08 }, { kind: "wintertree", perTile: 0.05 }],
    grass: [{ kind: "drygrass", perTile: 0.25 }, { kind: "wintertree", perTile: 0.06 }],
  },
};
/** Conifers standing thick in a wood under snow (this map's own table). */
export const SNOW_WOOD = [{ kind: "snowconifer", perTile: 0.62 }, { kind: "wintertree", perTile: 0.06 },
  { kind: "snowboulder", perTile: 0.02 }];
/** In a town only small plants grow between the houses. */
const TOWN = new Set(["flowers", "tallgrass", "bush"]);
/** Scatter kinds counted as trees (as the landform kit page counts them). */
export const TREES = ["broadleaf", "conifer", "snowconifer", "wintertree"];

export function scatterOf(land: Land, towns: Towns, covers: readonly (readonly string[])[], seed: number, catalogue: Catalogue) {
  const variants = new Map<string, string[]>();
  for (const row of catalogue.pieces) if (row.group === "scatter") variants.set(row.kind, [...variants.get(row.kind) ?? [], row.node]);
  const inTown = (x: number, z: number) => towns.towns.some(({ box: [x0, z0, x1, z1] }) => x >= x0 && x < x1 && z >= z0 && z < z1);
  const pieces: Placement[] = [];
  for (let z = 0; z < land.size; z++) for (let x = 0; x < land.size; x++) {
    if (towns.taken.has(z * land.size + x)) continue;
    const cover = covers[z][x], town = inTown(x, z);
    const table = land.wooded[z][x] ? SNOW_WOOD : DENSITY[land.snow[z][x] ? "snow" : "temperate"][cover] ?? [];
    let roll = noise(x, z, seed ^ 0x81);
    for (const { kind, perTile } of table) {
      if (roll < perTile) {
        if (town && !TOWN.has(kind)) break;
        const nodes = variants.get(kind)!;
        pieces.push({ node: nodes[Math.floor(noise(x, z, seed ^ 0x82) * nodes.length)],
          x: x + 0.5 + (noise(x, z, seed ^ 0x83) - 0.5) * 0.5, z: z + 0.5 + (noise(x, z, seed ^ 0x84) - 0.5) * 0.5,
          turn: noise(x, z, seed ^ 0x85) * 4, scale: 0.9 + 0.2 * noise(x, z, seed ^ 0x86) });
        break;
      }
      roll -= perTile;
    }
  }
  return pieces;
}

/** Places the page can pan to. */
export interface Spots { town: { x: number; z: number }; mouth: { x: number; z: number }; snowline: { x: number; z: number } }

/** Where a river meets the sea, and where a river crosses the snow line (or the line's middle). */
function spotsOf(land: Land, towns: Towns, covers: readonly (readonly string[])[]): Spots {
  const { size, rivers, snow } = land;
  // The longest river that reaches the sea (its last tile is the sea's).
  const mouths = rivers.filter(course => covers[course.at(-1)!.z][course.at(-1)!.x] === "shallows").sort((a, b) => b.length - a.length);
  const end = mouths[0]?.at(-2) ?? { x: size / 2, z: size / 2 };
  let snowline = { x: size / 2, z: 0 };
  for (let z = 0; z < size; z++) if (snow[z][size / 2]) snowline = { x: size / 2 + 0.5, z: z + 0.5 };
  outer: for (const course of rivers) for (let k = 1; k < course.length; k++) {
    const a = course[k - 1], b = course[k];
    if (covers[a.z][a.x] === "ice" && covers[b.z][b.x] === "water") { snowline = { x: b.x + 0.5, z: b.z + 0.5 }; break outer; }
  }
  const town = towns.towns[0]?.square ?? { x: size / 2, z: size / 2 };
  return { town, mouth: { x: end.x + 0.5, z: end.z + 0.5 }, snowline };
}

/** FNV-1a over the map's covers and every placed piece: the same seed gives the same hash. */
export function layoutHash(map: Pick<GeneratedMap, "covers" | "ground" | "joints" | "scatter" | "town">) {
  let h = 2166136261;
  const text = (value: string) => { for (let i = 0; i < value.length; i++) h = Math.imul(h ^ value.charCodeAt(i), 16777619); };
  const number = (value: number) => text(value.toFixed(4) + ";");
  for (const row of map.covers) text(row.join(",") + "\n");
  for (const list of [map.ground, map.scatter]) for (const piece of list) { text(piece.node); number(piece.x); number(piece.z); number(piece.turn); number(piece.scale); }
  for (const joint of map.joints) { text(joint.key); number(joint.x); number(joint.z); }
  for (const piece of map.town) { text(piece.node); number(piece.x); number(piece.y); number(piece.z); number(piece.turn); }
  return (h >>> 0).toString(16).padStart(8, "0");
}

export type GeneratedMap = ReturnType<typeof generateMap>;

/** The whole map of a seed: land, towns, ground pieces and joints, scatter, spots and a census of hard corners. */
export function generateMap(seed: number, kit: Catalogue, town: readonly KitRow[], size = SIZE) {
  const began = performance.now();
  const land = makeLand(seed, size);
  const towns = makeTowns(land, town, seed);
  const covers = land.covers.map((row, z) => row.map((cover, x) => towns.covers.get(z * size + x) ?? cover));
  const { pieces: ground, joints } = groundPieces(covers, seed, kit);
  const scatter = scatterOf(land, towns, covers, seed, kit);
  const spots = spotsOf(land, towns, covers);
  const hard = new Map<string, { count: number; x: number; z: number }>();
  for (const joint of joints) {
    const name = hardClass(joint.corners)!;
    const known = hard.get(name);
    if (known) known.count++; else hard.set(name, { count: 1, x: joint.x, z: joint.z });
  }
  const trees = scatter.filter(piece => TREES.some(kind => piece.node.startsWith(kind + "_"))).length;
  const map = { size, seed, land, covers, towns: towns.towns, roads: towns.roads, town: towns.pieces as Piece[], ground, joints,
    scatter, spots, hard, trees, ms: 0, hash: "" };
  map.ms = performance.now() - began;
  map.hash = layoutHash(map);
  return map;
}
