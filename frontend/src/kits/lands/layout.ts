// Seeded layouts of the second landform kit (desert and wetland): a cover per tile, the
// ground pieces that draw it on the dual grid, and the scatter that stands on it. Pure data,
// no drawing: the kit page and the tests share it. Nothing here is a world rule or a map
// generator of the game; it only shows that the kit's pieces assemble into land, alone and
// against the temperate land of the first kit.
//
// The first kit's layout module is imported read-only: its dual-grid rule (`groundOf`), its
// turns and its temperate densities. A ground piece holds at most two covers, of a pair one
// of the kits lists, so a layout never lets three covers meet at a corner: every border
// between two covers is a closed loop or runs from one edge of the map to another.
import { noise } from "../../render3d/field.ts";
import { DENSITY as FIRST_DENSITY, groundOf, pairsOf, type Catalogue as FirstCatalogue } from "../biomes/layout.ts";

export { turnAngle, turnMask } from "../biomes/layout.ts";
export type Landform = "desert" | "wetland";
export interface CatalogueRow {
  node: string;
  group: "cover" | "edge" | "scatter";
  kind: string;
  landform: string;
  variant: string;
  footprint: [number, number];
  covers?: [string, string];
  shape?: string;
  mask?: number;
  slant?: number;
  budget: string;
  /** For scatter: the covers it stands on, comma-separated. */
  stands_on?: string;
  triangles: { close: number; mid: number; map: number };
  instancable: boolean;
}
export interface CoverClay { cover: string; landform: string; pigment: string; level: number; glaze: number }
export interface Catalogue {
  file: string;
  budgets: Record<string, { close: number; mid: number; map: number }>;
  covers: CoverClay[];
  shapes: Record<string, { mask: number; slant: number }>;
  pieces: CatalogueRow[];
}
/** One drawn piece: the node, its place in tiles and its turn. */
export interface Placement { node: string; x: number; z: number; turn: number; scale: number }

/** Both kits as one catalogue: the first kit's rule picks pieces from either. */
export function joined(lands: Catalogue, first: Catalogue) {
  return { ...lands, pieces: [...first.pieces, ...lands.pieces] };
}
/** The first kit's layout functions take its own catalogue type; the rows are alike. */
const asFirst = (catalogue: Catalogue) => catalogue as unknown as FirstCatalogue;
export const pairsIn = (catalogue: Catalogue) => pairsOf(asFirst(catalogue));
const pairKey = (a: string, b: string) => a < b ? `${a}|${b}` : `${b}|${a}`;

const smooth = (t: number) => t * t * (3 - 2 * t);
/** Slow lattice noise in 0..1 with features about `scale` tiles wide. */
export function drift(x: number, z: number, scale: number, seed: number) {
  const u = x / scale, v = z / scale, i = Math.floor(u), j = Math.floor(v);
  const fu = smooth(u - i), fv = smooth(v - j);
  return (noise(i, j, seed) * (1 - fu) + noise(i + 1, j, seed) * fu) * (1 - fv)
    + (noise(i, j + 1, seed) * (1 - fu) + noise(i + 1, j + 1, seed) * fu) * fv;
}

/**
 * A cover map under construction. `lay` changes a tile only where every 2 x 2 block it
 * belongs to keeps one cover or a pair the kits list, so the map stays drawable as it grows.
 */
class Grid {
  readonly tiles: string[][];
  readonly size: number;
  private readonly pairs: ReadonlySet<string>;
  constructor(size: number, base: string, pairs: ReadonlySet<string>) {
    this.size = size;
    this.pairs = pairs;
    this.tiles = Array.from({ length: size }, () => new Array<string>(size).fill(base));
  }
  at(x: number, z: number) {
    return this.tiles[Math.min(this.size - 1, Math.max(0, z))][Math.min(this.size - 1, Math.max(0, x))];
  }
  /** Whether tile (x, z) may take `cover`: the four blocks it belongs to stay drawable. */
  fits(x: number, z: number, cover: string) {
    for (let j = z - 1; j <= z; j++) for (let i = x - 1; i <= x; i++) {
      const block = new Set<string>();
      for (let dz = 0; dz < 2; dz++) for (let dx = 0; dx < 2; dx++) {
        block.add(i + dx === x && j + dz === z ? cover : this.at(i + dx, j + dz));
      }
      if (block.size > 2) return false;
      if (block.size === 2 && !this.pairs.has(pairKey(...[...block] as [string, string]))) return false;
    }
    return true;
  }
  /** Lay `cover` on every wanted tile that now holds one of `on` and fits, in reading order. */
  lay(cover: string, on: readonly string[], wanted: (x: number, z: number) => boolean) {
    for (let z = 0; z < this.size; z++) for (let x = 0; x < this.size; x++) {
      if (on.includes(this.tiles[z][x]) && wanted(x, z) && this.fits(x, z, cover)) this.tiles[z][x] = cover;
    }
  }
  /**
   * A patch of `core` ringed by `ring` where `wanted` holds, laid whole or not at all: the
   * core never touches anything but its ring, and the ring only what it may meet.
   */
  nest(ring: string, core: string, on: readonly string[], wanted: (x: number, z: number) => boolean) {
    const blob: [number, number][] = [];
    for (let z = 1; z < this.size - 1; z++) for (let x = 1; x < this.size - 1; x++) {
      if (on.includes(this.tiles[z][x]) && wanted(x, z)) blob.push([x, z]);
    }
    if (!blob.length) return;
    const before = this.tiles.map(row => [...row]);
    // The ring is laid round this patch only, not round other tiles of the same cover.
    for (const [x, z] of blob) for (let j = z - 1; j <= z + 1; j++) for (let i = x - 1; i <= x + 1; i++) this.tiles[j][i] = ring;
    for (const [x, z] of blob) this.tiles[z][x] = core;
    if (!this.drawable()) this.tiles.forEach((row, z) => row.splice(0, row.length, ...before[z]));
  }
  /**
   * Ring each patch of `core` (tiles joined by a king's move) with `ring`, where the dice
   * allow and the whole ring lies on `on`: a ring is laid whole or not at all.
   */
  fringe(core: string, ring: string, on: readonly string[], chance: (x: number, z: number) => boolean) {
    const seen = new Set<number>();
    for (let z = 0; z < this.size; z++) for (let x = 0; x < this.size; x++) {
      if (this.tiles[z][x] !== core || seen.has(z * this.size + x)) continue;
      const patch: [number, number][] = [], stack: [number, number][] = [[x, z]];
      seen.add(z * this.size + x);
      while (stack.length) {
        const [i, j] = stack.pop()!;
        patch.push([i, j]);
        for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
          const u = i + di, v = j + dj;
          if (u < 0 || v < 0 || u >= this.size || v >= this.size || seen.has(v * this.size + u) || this.tiles[v][u] !== core) continue;
          seen.add(v * this.size + u);
          stack.push([u, v]);
        }
      }
      if (!chance(x, z)) continue;
      const around = new Map<number, [number, number]>();
      for (const [i, j] of patch) for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
        const u = i + di, v = j + dj;
        if (u >= 0 && v >= 0 && u < this.size && v < this.size && this.tiles[v][u] !== core) around.set(v * this.size + u, [u, v]);
      }
      if (![...around.values()].every(([u, v]) => on.includes(this.tiles[v][u]) || this.tiles[v][u] === ring)) continue;
      const before = [...around.values()].map(([u, v]) => this.tiles[v][u]);
      for (const [u, v] of around.values()) this.tiles[v][u] = ring;
      if (!this.drawable()) [...around.values()].forEach(([u, v], k) => { this.tiles[v][u] = before[k]; });
    }
  }
  /** Whether every 2 x 2 block holds one cover or a listed pair. */
  drawable() {
    for (let z = 0; z < this.size - 1; z++) for (let x = 0; x < this.size - 1; x++) {
      const block = new Set([this.tiles[z][x], this.tiles[z][x + 1], this.tiles[z + 1][x], this.tiles[z + 1][x + 1]]);
      if (block.size > 2 || block.size === 2 && !this.pairs.has(pairKey(...[...block] as [string, string]))) return false;
    }
    return true;
  }
}

/** The open cover of each landform: where a resident stands, and what other covers lie in. */
export const OPEN: Record<Landform, string> = { desert: "dune", wetland: "marsh" };

/**
 * A cover map of one landform, `size` x `size` tiles, rows first. The kit pairs every two
 * covers of a landform, so patches may meet freely; only three covers at a corner are kept out.
 */
export function coverMap(landform: Landform, size: number, seed: number, pairs: ReadonlySet<string>): string[][] {
  const grid = new Grid(size, OPEN[landform], pairs);
  const blob = (scale: number, salt: number, above: number) => (x: number, z: number) =>
    drift(x + 0.5, z + 0.5, scale, seed ^ salt) > above;
  if (landform === "desert") {
    // A dune sea with stony plains and dry flats; salt in the lowest flats; a spring now and then.
    grid.lay("gravel", ["dune"], blob(5.2, 0x41, 0.56));
    grid.lay("hardpan", ["dune"], blob(4.4, 0x42, 0.55));
    grid.lay("salt", ["hardpan"], (x, z) => drift(x + 0.5, z + 0.5, 4.4, seed ^ 0x42) > 0.7);
    grid.lay("oasis", ["dune", "hardpan"], blob(3.4, 0x43, 0.74));
  } else {
    // Wet grassland with pools of bog water fringed by reeds, mud flats and peat hummocks.
    grid.lay("bog", ["marsh"], blob(4.2, 0x61, 0.64));
    // Most pools are fringed with reeds; the rest lie open in the grass.
    grid.fringe("bog", "reedbed", ["marsh"], (x, z) => noise(x, z, seed ^ 0x62) < 0.7);
    grid.lay("reedbed", ["marsh"], blob(3, 0x65, 0.74));
    grid.lay("mud", ["marsh"], blob(3.6, 0x63, 0.66));
    grid.lay("peat", ["marsh"], blob(5, 0x64, 0.6));
  }
  return grid.tiles;
}

/**
 * Where a landform meets temperate land: temperate grass to the west, the landform to the
 * east, the border between them wandering from the north edge to the south edge. Each cross
 * pair of the kit shows at a place of its own, kept a tile apart from the others so that no
 * three covers meet at a corner (the places are given for 16 tiles and scale with `size`):
 * - desert: dune against grass along the border; a beach in the south-east corner (dune,
 *   beach sand, sea shallows); a dry pan in the grass (bare earth round hardpan); two springs
 *   in the dunes, oasis water round a deep pool of river water and round a bank islet;
 * - wetland: marsh against grass along the border; a wooded island in the marsh (forest
 *   floor); bog pools round open river water and round a bank islet; a mud flat round a
 *   bank; a pond in the grass (bank round river water).
 * The seed moves the border, the beach and the patches laid between the places.
 */
export function meetMap(landform: Landform, size: number, seed: number, pairs: ReadonlySet<string>): string[][] {
  const own = OPEN[landform], unit = size / 16;
  const grid = new Grid(size, "grass", pairs);
  // The border keeps between 4.9 and 7.9 tiles from the west edge (of 16).
  const border = (z: number) => unit * (6.4 + (drift(0, z + 0.5, 5, seed ^ 0x91) - 0.5) * 3);
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) if (x + 0.5 > border(z)) grid.tiles[z][x] = own;
  const east = (x: number, z: number) => x + 0.5 > border(z) + 2 * unit;
  const west = (x: number, z: number) => x + 0.5 < border(z) - 2 * unit;
  /** The tiles of a core, from (x0, z0) to (x1, z1) inclusive, in tiles of 16. */
  const core = (x0: number, z0: number, x1: number, z1: number) => (x: number, z: number) =>
    x >= Math.round(x0 * unit) && x <= Math.round(x1 * unit) && z >= Math.round(z0 * unit) && z <= Math.round(z1 * unit);
  if (landform === "desert") {
    // The sea fills the south-east corner behind a beach, both running out over the map edges.
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      const reach = Math.hypot(size - x - 0.5, size - z - 0.5) + (drift(x + 0.5, z + 0.5, 3, seed ^ 0x92) - 0.5) * 1.5;
      if (reach < unit * 4) grid.tiles[z][x] = "shallows";
      else if (reach < unit * 4 + 1.6) grid.tiles[z][x] = "sand";
    }
    // The beach stays between the sea and the dunes where the shore wanders.
    const sea = grid.tiles.map(row => [...row]);
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      if (sea[z][x] !== "shallows") continue;
      for (let j = z - 1; j <= z + 1; j++) for (let i = x - 1; i <= x + 1; i++) {
        if (grid.at(i, j) !== "shallows" && grid.at(i, j) !== "sand") grid.tiles[z][x] = "sand";
      }
    }
    grid.nest("earth", "hardpan", ["grass"], core(1, 3, 1, 5));
    grid.nest("oasis", "water", ["dune"], core(12, 2, 13, 3));
    // A second, shallower spring round a bank islet.
    grid.nest("oasis", "bank", ["dune"], core(12, 7, 12, 7));
    grid.lay("hardpan", ["dune"], (x, z) => east(x, z) && drift(x + 0.5, z + 0.5, 3.5, seed ^ 0x97) > 0.64);
    grid.lay("gravel", ["dune"], (x, z) => east(x, z) && drift(x + 0.5, z + 0.5, 3.5, seed ^ 0x98) > 0.68);
  } else {
    grid.nest("marsh", "forest", ["marsh"], core(12, 1, 13, 2));
    grid.nest("bog", "bank", ["marsh"], core(12, 6, 12, 6));
    grid.nest("mud", "bank", ["marsh"], core(13, 10, 13, 10));
    grid.nest("bog", "water", ["marsh"], core(11, 14, 13, 15));
    grid.nest("bank", "water", ["grass"], core(1, 7, 1, 9));
    grid.lay("reedbed", ["marsh"], (x, z) => east(x, z) && drift(x + 0.5, z + 0.5, 3, seed ^ 0xa8) > 0.68);
    grid.lay("peat", ["marsh"], (x, z) => east(x, z) && drift(x + 0.5, z + 0.5, 3.5, seed ^ 0xa6) > 0.66);
    grid.lay("forest", ["grass"], (x, z) => west(x, z) && drift(x + 0.5, z + 0.5, 4, seed ^ 0xa7) > 0.62);
  }
  return grid.tiles;
}

/** The ground pieces of a cover map, by the first kit's rule, from both kits. */
export function groundIn(covers: readonly (readonly string[])[], seed: number, catalogue: Catalogue) {
  return groundOf(covers, seed, asFirst(catalogue));
}

/**
 * Scatter per tile of each cover: the first kind whose chance comes up stands there. These
 * are the densities the sample maps and the stress field are filled at. Two kinds keep to
 * places of their own: palms stand only within two tiles of oasis water (`PALMS`), and lily
 * pads only on bog water away from its edge.
 */
export const DENSITY: Record<Landform, Record<string, { kind: string; perTile: number }[]>> = {
  desert: {
    dune: [{ kind: "dunegrass", perTile: 0.1 }, { kind: "deadbush", perTile: 0.02 }, { kind: "desertboulder", perTile: 0.01 }],
    hardpan: [{ kind: "dryshrub", perTile: 0.07 }, { kind: "deadbush", perTile: 0.05 }, { kind: "stones", perTile: 0.05 },
      { kind: "succulent", perTile: 0.02 }, { kind: "desertboulder", perTile: 0.02 }],
    gravel: [{ kind: "stones", perTile: 0.18 }, { kind: "succulent", perTile: 0.07 }, { kind: "dryshrub", perTile: 0.05 },
      { kind: "desertboulder", perTile: 0.05 }],
    salt: [{ kind: "stones", perTile: 0.03 }, { kind: "deadbush", perTile: 0.02 }],
  },
  wetland: {
    marsh: [{ kind: "willow", perTile: 0.05 }, { kind: "alder", perTile: 0.06 }, { kind: "tussock", perTile: 0.12 },
      { kind: "sedge", perTile: 0.1 }, { kind: "stump", perTile: 0.02 }, { kind: "branch", perTile: 0.02 }],
    peat: [{ kind: "tussock", perTile: 0.16 }, { kind: "alder", perTile: 0.05 }, { kind: "willow", perTile: 0.03 },
      { kind: "stump", perTile: 0.03 }, { kind: "branch", perTile: 0.03 }],
    mud: [{ kind: "sedge", perTile: 0.07 }, { kind: "cattail", perTile: 0.05 }, { kind: "branch", perTile: 0.02 },
      { kind: "stump", perTile: 0.01 }],
    reedbed: [{ kind: "cattail", perTile: 0.55 }, { kind: "sedge", perTile: 0.15 }],
    bog: [{ kind: "lilypads", perTile: 0.32 }],
  },
};
/** Palms a tile on dune or hardpan within two tiles of oasis water. */
export const PALMS = 0.45;
/** Scatter kinds counted as trees when a density is stated. */
export const TREES = ["palm", "willow", "alder"];

/**
 * The scatter of a cover map: at most one piece per tile, placed, turned and sized by the
 * seed. Covers of the first kit take its temperate densities.
 */
export function scatterOf(covers: readonly (readonly string[])[], seed: number, catalogue: Catalogue) {
  const variants = new Map<string, string[]>();
  for (const row of catalogue.pieces) {
    if (row.group === "scatter") variants.set(row.kind, [...variants.get(row.kind) ?? [], row.node]);
  }
  const size = covers.length, wide = covers[0].length;
  const at = (x: number, z: number) => covers[Math.min(size - 1, Math.max(0, z))][Math.min(wide - 1, Math.max(0, x))];
  const within = (x: number, z: number, reach: number, test: (cover: string) => boolean) => {
    for (let j = z - reach; j <= z + reach; j++) for (let i = x - reach; i <= x + reach; i++) if (test(at(i, j))) return true;
    return false;
  };
  const table: Record<string, { kind: string; perTile: number }[]> = {
    ...FIRST_DENSITY.temperate, ...DENSITY.desert, ...DENSITY.wetland };
  const pieces: Placement[] = [];
  covers.forEach((row, z) => row.forEach((cover, x) => {
    let kinds = table[cover] ?? [];
    if ((cover === "dune" || cover === "hardpan") && within(x, z, 2, other => other === "oasis")) {
      kinds = [{ kind: "palm", perTile: PALMS }, ...kinds];
    }
    // Lily pads float clear of the bank: every tile around is bog water too.
    if (cover === "bog" && within(x, z, 1, other => other !== "bog")) kinds = [];
    let roll = noise(x, z, seed ^ 0x81);
    for (const { kind, perTile } of kinds) {
      const nodes = variants.get(kind)!;
      if (roll < perTile) {
        // A lily pad stays in the middle of its tile; anything else may wander a little.
        const wander = kind === "lilypads" ? 0.2 : 0.5;
        pieces.push({ node: nodes[Math.floor(noise(x, z, seed ^ 0x82) * nodes.length)],
          x: x + 0.5 + (noise(x, z, seed ^ 0x83) - 0.5) * wander, z: z + 0.5 + (noise(x, z, seed ^ 0x84) - 0.5) * wander,
          turn: noise(x, z, seed ^ 0x85) * 4, scale: 0.9 + 0.2 * noise(x, z, seed ^ 0x86) });
        return;
      }
      roll -= perTile;
    }
  }));
  return pieces;
}

/** Where a resident stands: the open tile nearest the middle with nothing on it. */
function standOn(covers: readonly (readonly string[])[], scatter: readonly Placement[], open: string) {
  const size = covers.length;
  const taken = new Set(scatter.map(piece => `${Math.floor(piece.x)},${Math.floor(piece.z)}`));
  let stand = { x: size / 2, z: size / 2 }, best = Infinity;
  covers.forEach((row, z) => row.forEach((cover, x) => {
    const far = Math.hypot(x + 0.5 - size / 2, z + 0.5 - size * 0.56);
    if (cover === open && !taken.has(`${x},${z}`) && far < best) { best = far; stand = { x: x + 0.5, z: z + 0.5 }; }
  }));
  return stand;
}

/** A sample map of one landform: covers, ground pieces, scatter and a tile for a resident. */
export function sampleMap(landform: Landform, size: number, seed: number, catalogue: Catalogue) {
  const covers = coverMap(landform, size, seed, pairsIn(catalogue));
  const ground = groundIn(covers, seed, catalogue);
  const scatter = scatterOf(covers, seed, catalogue);
  return { landform, size, seed, covers, ground: ground.pieces, undrawn: ground.undrawn, scatter,
    stand: standOn(covers, scatter, OPEN[landform]) };
}

/**
 * A sample where a landform meets temperate land, drawn from both kits; `catalogue` is the
 * two joined (`joined`). The resident stands on the border.
 */
export function meetSample(landform: Landform, size: number, seed: number, catalogue: Catalogue) {
  const covers = meetMap(landform, size, seed, pairsIn(catalogue));
  const ground = groundIn(covers, seed, catalogue);
  const scatter = scatterOf(covers, seed, catalogue);
  return { landform, size, seed, covers, ground: ground.pieces, undrawn: ground.undrawn, scatter,
    stand: standOn(covers, scatter, OPEN[landform]) };
}

/** The seeds of the samples the kit page shows: each holds every cover and scatter kind of its landform. */
export const SEEDS: Record<"map" | "meet", Record<Landform, number>> = { map: { desert: 4, wetland: 4 }, meet: { desert: 2, wetland: 2 } };

/** Side of the stress field in tiles, and the seed the kit page fills it from. */
export const STRESS_SIZE = 256;
export const STRESS_SEED = 7;

/**
 * The stress field: `STRESS_SIZE` x `STRESS_SIZE` tiles of one landform, laid out and
 * filled like a sample map, with the densities it came to (pieces per tile of the field).
 */
export function stressField(landform: Landform, seed: number, catalogue: Catalogue) {
  const size = STRESS_SIZE;
  const covers = coverMap(landform, size, seed, pairsIn(catalogue));
  const ground = groundIn(covers, seed, catalogue);
  const scatter = scatterOf(covers, seed, catalogue);
  const kinds = new Map(catalogue.pieces.map(row => [row.node, row.kind]));
  const trees = scatter.filter(piece => TREES.includes(kinds.get(piece.node)!)).length;
  return { landform, size, seed, covers, ground: ground.pieces, undrawn: ground.undrawn, scatter,
    perTile: { trees: trees / (size * size), scatter: scatter.length / (size * size) } };
}

/** A labelled piece of a kit sheet. */
export interface Shown extends Placement { label: string }
const GAP = 1.5;

/**
 * Every piece of one group and landform alone on a sheet: one line per kind (two cover
 * kinds share a line), variants left to right, `GAP` tiles apart, as on the first kit's page.
 */
export function pieceSheet(catalogue: Catalogue, group: CatalogueRow["group"], landform: Landform | "coast" | "valley") {
  const rows = catalogue.pieces.filter(row => row.group === group && row.landform === landform);
  const kinds = [...new Set(rows.map(row => row.kind))];
  // Three single-variant kinds fit side by side at Close.
  const perLine = group === "cover" ? 2 : landform === "coast" || landform === "valley" ? 3 : 1;
  const lineGap = group === "scatter" ? 2.4 : GAP;
  const pieces: Shown[] = [];
  let width = 0;
  kinds.forEach((kind, k) => {
    const line = Math.floor(k / perLine);
    const before = kinds.slice(line * perLine, k).reduce((sum, other) => sum + rows.filter(row => row.kind === other).length, 0);
    rows.filter(row => row.kind === kind).forEach((row, i) => {
      const x = (before + i + 0.75) * GAP;
      pieces.push({ node: row.node, x, z: (line + 0.75) * lineGap, turn: 0, scale: 1, label: row.node });
      width = Math.max(width, x + 0.75 * GAP);
    });
  });
  return { pieces, width, depth: (Math.ceil(kinds.length / perLine) + 0.5) * lineGap };
}

/**
 * The edge cases of every pair of a landform (its own pairs and its links to the first
 * kit), as on the first kit's page: a patch of the first cover with the second pressed in,
 * a ring around a lone tile, a small diamond, a block with a diamond cut out, a lone tile
 * and two diagonal pairs, which together need every edge shape at every turn. `catalogue`
 * is the two kits joined, so a link draws the first kit's swatches.
 */
export const EDGE_PATTERN = [
  "...............",
  ".###..#..#####.",
  ".#.#.###.##.##.",
  ".###..#..#...#.",
  ".........##.##.",
  ".#..#.#..#####.",
  "...#...#.......",
  "...............",
];
export function edgePatches(catalogue: Catalogue, landform: Landform, seed: number, columns = 3) {
  const pairs = [...new Map(catalogue.pieces.filter(row => row.group === "edge" && row.landform === landform)
    .map(row => [row.kind, row.covers!])).values()];
  const wide = EDGE_PATTERN[0].length + 2, deep = EDGE_PATTERN.length + 2;
  const pieces: Shown[] = [];
  const labels: { text: string; x: number; z: number }[] = [];
  let undrawn = 0;
  pairs.forEach(([first, second], p) => {
    const covers = EDGE_PATTERN.map(line => [...line].map(mark => mark === "#" ? second : first));
    const ground = groundIn(covers, seed + p, catalogue);
    undrawn += ground.undrawn;
    const x0 = (p % columns) * wide + 1, z0 = Math.floor(p / columns) * deep + 1;
    for (const piece of ground.pieces) pieces.push({ ...piece, x: piece.x + x0, z: piece.z + z0, label: `${first}-${second}` });
    labels.push({ text: `${first} / ${second}`, x: x0 + (wide - 2) / 2, z: z0 + deep - 1.4 });
  });
  return { pairs, pieces, labels, undrawn, width: Math.min(columns, pairs.length) * wide, depth: Math.ceil(pairs.length / columns) * deep };
}
