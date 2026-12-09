// Seeded layouts of the landform kit: a cover per tile, the ground pieces that draw it on
// the dual grid, and the scatter that stands on it. Pure data, no drawing: the kit page and
// the tests share it. Nothing here is a world rule or a map generator of the game; it only
// shows that the kit's pieces assemble into land.
import { noise } from "../../render3d/field.ts";

export type Landform = "temperate" | "snow";
export interface CatalogueRow {
  node: string;
  group: "cover" | "edge" | "scatter";
  kind: string;
  landform: Landform;
  variant: string;
  footprint: [number, number];
  covers?: [string, string];
  shape?: string;
  mask?: number;
  slant?: number;
  triangles: { close: number; mid: number; map: number };
  instancable: boolean;
}
export interface Catalogue {
  file: string;
  budgets: Record<"scatter" | "ground", { close: number; mid: number; map: number }>;
  shapes: Record<string, { mask: number; slant: number }>;
  pieces: CatalogueRow[];
}
/** One drawn piece: the node, its place in tiles and its turn. */
export interface Placement { node: string; x: number; z: number; turn: number; scale: number }

const smooth = (t: number) => t * t * (3 - 2 * t);
/** Slow lattice noise in 0..1 with features about `scale` tiles wide. */
function drift(x: number, z: number, scale: number, seed: number) {
  const u = x / scale, v = z / scale, i = Math.floor(u), j = Math.floor(v);
  const fu = smooth(u - i), fv = smooth(v - j);
  return (noise(i, j, seed) * (1 - fu) + noise(i + 1, j, seed) * fu) * (1 - fv)
    + (noise(i, j + 1, seed) * (1 - fu) + noise(i + 1, j + 1, seed) * fu) * fv;
}

/**
 * Corner bits of a ground piece: NW = 1, NE = 2, SE = 4, SW = 8. Border bits (N = 1, E = 2,
 * S = 4, W = 8; border k runs clockwise from corner k to the next) turn the same way.
 */
export const turnMask = (mask: number, quarters: number) => ((mask << quarters) | (mask >> (4 - quarters))) & 15;
/** The turn about the up axis that draws a piece `quarters` quarter turns clockwise from above (north is -z). */
export const turnAngle = (quarters: number) => -quarters * Math.PI / 2;
const pairKey = (a: string, b: string) => a < b ? `${a}|${b}` : `${b}|${a}`;

/** The cover pairs the kit has edge pieces for, in either order. */
export function pairsOf(catalogue: Catalogue) {
  const pairs = new Set<string>();
  for (const row of catalogue.pieces) if (row.covers) pairs.add(pairKey(...row.covers));
  return pairs;
}

/**
 * A cover map of `size` x `size` tiles, rows first. Every 2 x 2 block of tiles holds one
 * cover or two covers the kit has an edge for, so the ground pieces can draw it.
 */
export function coverMap(landform: Landform, size: number, seed: number, pairs: ReadonlySet<string>): string[][] {
  const base = landform === "temperate" ? "grass" : "snow";
  const grid = Array.from({ length: size }, () => new Array<string>(size).fill(base));
  const at = (x: number, z: number) => grid[Math.min(size - 1, Math.max(0, z))][Math.min(size - 1, Math.max(0, x))];
  /** Whether tile (x, z) may take `cover`: the four blocks it belongs to stay drawable. */
  function fits(x: number, z: number, cover: string) {
    for (let j = z - 1; j <= z; j++) for (let i = x - 1; i <= x; i++) {
      const block = new Set<string>();
      for (let dz = 0; dz < 2; dz++) for (let dx = 0; dx < 2; dx++) {
        block.add(i + dx === x && j + dz === z ? cover : at(i + dx, j + dz));
      }
      if (block.size > 2) return false;
      if (block.size === 2 && !pairs.has(pairKey(...[...block] as [string, string]))) return false;
    }
    return true;
  }
  /** Lay `cover` on every wanted tile that fits, in reading order. */
  function lay(cover: string, wanted: (x: number, z: number) => boolean) {
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      if (grid[z][x] === base && wanted(x, z) && fits(x, z, cover)) grid[z][x] = cover;
    }
  }
  /** Tiles within `reach` (king's moves) of a tile of `cover`. */
  function near(cover: string, reach: number) {
    const hit = Array.from({ length: size }, () => new Array<boolean>(size).fill(false));
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      if (grid[z][x] !== cover) continue;
      for (let j = Math.max(0, z - reach); j <= Math.min(size - 1, z + reach); j++) {
        for (let i = Math.max(0, x - reach); i <= Math.min(size - 1, x + reach); i++) hit[j][i] = true;
      }
    }
    return hit;
  }
  // A stream every 48 tiles or so, winding down the rows; the first runs east of the middle.
  const streams = Math.max(1, Math.round(size / 48));
  const course = (k: number, z: number) => (k + 0.7) * size / streams
    + (drift(z, k * 7.3, 5, seed ^ 0x51) - 0.5) * 6 + (drift(z, k, 2.2, seed ^ 0x52) - 0.5) * 1.4;
  // A tile is water where the course crosses its row, so the stream never breaks.
  const stream = (x: number, z: number) => {
    for (let k = 0; k < streams; k++) {
      const a = course(k, z), b = course(k, z + 1);
      if (x + 0.5 > Math.min(a, b) - 0.5 && x + 0.5 < Math.max(a, b) + 0.5) return true;
    }
    return false;
  };

  if (landform === "temperate") {
    // The sea lies to the west, behind a beach; the stream keeps clear of the beach.
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      if (x + 0.5 < 0.6 + 2.4 * drift(z + 0.5, 0, 5, seed ^ 0x11)) grid[z][x] = "shallows";
    }
    const shore = near("shallows", 1), beach = near("shallows", 2), coast = near("shallows", 5);
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      if (grid[z][x] !== base) continue;
      if (shore[z][x] || (beach[z][x] && drift(x + 0.5, z + 0.5, 3.2, seed ^ 0x12) > 0.45)) grid[z][x] = "sand";
      else if (!coast[z][x] && stream(x, z)) grid[z][x] = "water";
    }
    const wet = near("water", 1);
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) if (grid[z][x] === base && wet[z][x]) grid[z][x] = "bank";
    lay("forest", (x, z) => drift(x + 0.5, z + 0.5, 4.6, seed ^ 0x21) > 0.5);
    lay("meadow", (x, z) => drift(x + 0.5, z + 0.5, 3.8, seed ^ 0x22) > 0.56);
    lay("earth", (x, z) => drift(x + 0.5, z + 0.5, 2.4, seed ^ 0x23) > 0.66);
  } else {
    // Open water runs through the snow with no bank; a pond is frozen; a trail is trodden.
    lay("water", stream);
    lay("ice", (x, z) => drift(x + 0.5, z + 0.5, 5.2, seed ^ 0x31) > 0.7);
    lay("packed", (x, z) => Math.abs(z + 0.5 - size * 0.62 - (drift(x + 0.5, 0, 4, seed ^ 0x32) - 0.5) * 6) % 40 < 0.8);
    lay("frozen", (x, z) => drift(x + 0.5, z + 0.5, 2.6, seed ^ 0x33) > 0.7);
    lay("grass", (x, z) => drift(x + 0.5, z + 0.5, 5.5, seed ^ 0x34) > 0.7);
  }
  return grid;
}

/** The corner whose cover differs from the other three, if a piece has one. */
function oddCorner(corners: readonly string[]) {
  const odd = corners.findIndex(cover => corners.filter(other => other === cover).length === 1);
  return corners.filter(cover => cover === corners[odd]).length === 1 && new Set(corners).size === 2 ? odd : -1;
}
/** The two tiles beyond border k of the piece at tile corner (0, 0), as (x, z) steps. */
const BEYOND = [[[-1, -2], [0, -2]], [[1, -1], [1, 0]], [[0, 1], [-1, 1]], [[-2, 0], [-2, -1]]];

/**
 * The ground pieces of a cover map. A piece sits on every tile corner (i, j) and takes the
 * covers of the four tiles around it; beyond the map the border tiles repeat. `undrawn`
 * counts corners whose covers the kit has no piece for (drawn with their first cover).
 *
 * A seam crosses a border squarely unless both pieces at that border cut one odd corner
 * off and the two corners are the two ends of the border: then the seam is on a diagonal
 * run and both pieces take the shape that crosses that border on the slant. For a piece
 * with an odd corner that is so where the two tiles beyond the border have the odd
 * corner's cover.
 */
export function groundOf(covers: readonly (readonly string[])[], seed: number, catalogue: Catalogue) {
  const height = covers.length, width = covers[0].length;
  const at = (x: number, z: number) => covers[Math.min(height - 1, Math.max(0, z))][Math.min(width - 1, Math.max(0, x))];
  const swatches = new Map<string, string[]>(), edges = new Map<string, CatalogueRow[]>();
  for (const row of catalogue.pieces) {
    if (row.group === "cover") swatches.set(row.kind, [...swatches.get(row.kind) ?? [], row.node]);
    if (row.group === "edge") edges.set(row.kind, [...edges.get(row.kind) ?? [], row]);
  }
  const pieces: Placement[] = [];
  let undrawn = 0;
  for (let j = 0; j <= height; j++) for (let i = 0; i <= width; i++) {
    const corners = [at(i - 1, j - 1), at(i, j - 1), at(i, j), at(i - 1, j)];
    const kinds = [...new Set(corners)];
    const pick = <T>(list: readonly T[], salt: number) => list[Math.floor(noise(i, j, seed ^ salt) * list.length)];
    let node: string | undefined, turn = 0;
    if (kinds.length === 2) {
      const rows = edges.get(`${kinds[0]}-${kinds[1]}`) ?? edges.get(`${kinds[1]}-${kinds[0]}`);
      if (rows) {
        const second = rows[0].covers![1];
        const mask = corners.reduce((bits, cover, corner) => bits | (cover === second ? 1 << corner : 0), 0);
        const odd = oddCorner(corners);
        let slant = 0;
        if (odd >= 0) for (const border of [(odd + 3) % 4, odd]) {
          if (BEYOND[border].every(([dx, dz]) => at(i + dx, j + dz) === corners[odd])) slant |= 1 << border;
        }
        for (let quarters = 0; quarters < 4 && !node; quarters++) {
          const fitting = rows.filter(row => turnMask(row.mask!, quarters) === mask && turnMask(row.slant!, quarters) === slant);
          if (fitting.length) { node = pick(fitting, 0x71).node; turn = quarters; }
        }
      }
    }
    if (!node) {
      if (kinds.length > 1) undrawn++;
      node = pick(swatches.get(corners[0])!, 0x72);
    }
    pieces.push({ node, x: i, z: j, turn, scale: 1 });
  }
  return { pieces, undrawn };
}

/**
 * Scatter per tile of each cover of a landform: the first kind whose chance comes up stands
 * there. These are the densities the sample maps and the stress field are filled at.
 */
export const DENSITY: Record<Landform, Record<string, { kind: string; perTile: number }[]>> = {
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

/** The scatter of a cover map: at most one piece per tile, placed, turned and sized by the seed. */
export function scatterOf(covers: readonly (readonly string[])[], landform: Landform, seed: number, catalogue: Catalogue) {
  const variants = new Map<string, string[]>();
  for (const row of catalogue.pieces) {
    if (row.group === "scatter") variants.set(row.kind, [...variants.get(row.kind) ?? [], row.node]);
  }
  const pieces: Placement[] = [];
  covers.forEach((row, z) => row.forEach((cover, x) => {
    let roll = noise(x, z, seed ^ 0x81);
    for (const { kind, perTile } of DENSITY[landform][cover] ?? []) {
      const nodes = variants.get(kind)!;
      if (roll < perTile) {
        pieces.push({ node: nodes[Math.floor(noise(x, z, seed ^ 0x82) * nodes.length)],
          x: x + 0.5 + (noise(x, z, seed ^ 0x83) - 0.5) * 0.5, z: z + 0.5 + (noise(x, z, seed ^ 0x84) - 0.5) * 0.5,
          turn: noise(x, z, seed ^ 0x85) * 4, scale: 0.9 + 0.2 * noise(x, z, seed ^ 0x86) });
        return;
      }
      roll -= perTile;
    }
  }));
  return pieces;
}

/** A sample map of the kit: covers, ground pieces, scatter and a tile for a resident to stand on. */
export function sampleMap(landform: Landform, size: number, seed: number, catalogue: Catalogue) {
  const covers = coverMap(landform, size, seed, pairsOf(catalogue));
  const ground = groundOf(covers, seed, catalogue);
  const scatter = scatterOf(covers, landform, seed, catalogue);
  // The resident stands on the open tile nearest the middle with nothing on it.
  const taken = new Set(scatter.map(piece => `${Math.floor(piece.x)},${Math.floor(piece.z)}`));
  const open = landform === "temperate" ? "grass" : "snow";
  let stand = { x: size / 2, z: size / 2 }, best = Infinity;
  covers.forEach((row, z) => row.forEach((cover, x) => {
    const far = Math.hypot(x + 0.5 - size / 2, z + 0.5 - size * 0.56);
    if (cover === open && !taken.has(`${x},${z}`) && far < best) { best = far; stand = { x: x + 0.5, z: z + 0.5 }; }
  }));
  return { landform, size, seed, covers, ground: ground.pieces, undrawn: ground.undrawn, scatter, stand };
}

/** Side of the stress field in tiles, and the seed the kit page fills it from. */
export const STRESS_SIZE = 256;
export const STRESS_SEED = 7;
/** Scatter kinds counted as trees when a density is stated. */
export const TREES = ["broadleaf", "conifer", "snowconifer", "wintertree"];

/**
 * The stress field: `STRESS_SIZE` x `STRESS_SIZE` tiles of one landform, laid out and
 * filled like a sample map, with the densities it came to (pieces per tile of the field).
 */
export function stressField(landform: Landform, seed: number, catalogue: Catalogue) {
  const size = STRESS_SIZE;
  const covers = coverMap(landform, size, seed, pairsOf(catalogue));
  const ground = groundOf(covers, seed, catalogue);
  const scatter = scatterOf(covers, landform, seed, catalogue);
  const trees = scatter.filter(piece => TREES.some(kind => piece.node.startsWith(kind + "_"))).length;
  return { landform, size, seed, covers, ground: ground.pieces, undrawn: ground.undrawn, scatter,
    perTile: { trees: trees / (size * size), scatter: scatter.length / (size * size) } };
}

/** A labelled piece of a kit sheet. */
export interface Shown extends Placement { label: string }
const GAP = 1.5;

/**
 * Every piece of one group and landform alone on a sheet: one line per kind (two cover
 * kinds share a line), variants left to right, `GAP` tiles apart.
 */
export function pieceSheet(catalogue: Catalogue, group: CatalogueRow["group"], landform: Landform) {
  const rows = catalogue.pieces.filter(row => row.group === group && row.landform === landform);
  const kinds = [...new Set(rows.map(row => row.kind))];
  // Tall scatter needs room behind it; flat ground does not.
  const perLine = group === "cover" ? 2 : 1, lineGap = group === "scatter" ? 2.4 : GAP;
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
 * The edge cases of every pair of a landform, each as a patch of the first cover with the
 * second pressed in: a ring around a lone tile of the first, a small diamond, a block with
 * a diamond of the first cut out, a lone tile of the second, and two diagonal pairs.
 * Together they need every edge shape at every turn.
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
export function edgePatches(catalogue: Catalogue, landform: Landform, seed: number) {
  const pairs = [...new Map(catalogue.pieces.filter(row => row.group === "edge" && row.landform === landform)
    .map(row => [row.kind, row.covers!])).values()];
  const columns = 2, wide = EDGE_PATTERN[0].length + 2, deep = EDGE_PATTERN.length + 2;
  const pieces: Shown[] = [];
  const labels: { text: string; x: number; z: number }[] = [];
  let undrawn = 0;
  pairs.forEach(([first, second], p) => {
    const covers = EDGE_PATTERN.map(line => [...line].map(mark => mark === "#" ? second : first));
    const ground = groundOf(covers, seed + p, catalogue);
    undrawn += ground.undrawn;
    const x0 = (p % columns) * wide + 1, z0 = Math.floor(p / columns) * deep + 1;
    for (const piece of ground.pieces) pieces.push({ ...piece, x: piece.x + x0, z: piece.z + z0, label: `${first}-${second}` });
    labels.push({ text: `${first} / ${second}`, x: x0 + (wide - 2) / 2, z: z0 + deep - 1.4 });
  });
  return { pairs, pieces, labels, undrawn, width: Math.min(columns, pairs.length) * wide, depth: Math.ceil(pairs.length / columns) * deep };
}
