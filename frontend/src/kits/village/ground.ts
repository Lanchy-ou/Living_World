// The ground under the village kit: covers of the landform kit (grass, river bank and river
// water) laid on the dual grid by that kit's own rule (its README, "Ground: the dual grid").
// A crossing stands on this ground exactly as it would on a generated map. Pure data, no
// drawing: the kit page and the tests share it.
import { noise } from "../../render3d/field.ts";
import type { LandCatalogue, LandRow } from "./rows.ts";

/** A ground piece on tile corner (x, z), turned clockwise from above by `quarters`. */
export interface GroundPiece { node: string; x: number; z: number; quarters: number }

/** Corner bits NW = 1, NE = 2, SE = 4, SW = 8; a clockwise quarter turn moves each bit one place up. */
export const turnMask = (mask: number, quarters: number) => ((mask << quarters) | (mask >> (4 - quarters))) & 15;

/**
 * Covers of a `width` x `depth` field (rows, z first): river water where `water(x, z)`, its
 * bank on every tile within one tile of the water (diagonals too), grass elsewhere. Grass then
 * never meets water at a tile corner, so every corner is one cover or a pair the kit has edges for.
 */
export function riverCovers(width: number, depth: number, water: (x: number, z: number) => boolean): string[][] {
  const wet = (x: number, z: number) => x >= 0 && z >= 0 && x < width && z < depth && water(x, z);
  return Array.from({ length: depth }, (_, z) => Array.from({ length: width }, (_, x) => {
    if (wet(x, z)) return "water";
    for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) if (wet(x + dx, z + dz)) return "bank";
    return "grass";
  }));
}

/** The corner of a piece whose cover none of the other three corners shares, or -1. */
function oddCorner(corners: readonly string[]) {
  const odd = corners.findIndex(cover => corners.filter(other => other === cover).length === 1);
  return corners.filter(cover => cover === corners[odd]).length === 1 && new Set(corners).size === 2 ? odd : -1;
}
/** The two tiles beyond border k of the piece at tile corner (0, 0), as (x, z) steps. */
const BEYOND = [[[-1, -2], [0, -2]], [[1, -1], [1, 0]], [[0, 1], [-1, 1]], [[-2, 0], [-2, -1]]];

/**
 * The ground pieces of a cover map: one on every tile corner, taking the covers of the four
 * tiles around it (beyond the map the border tiles repeat). A seam crosses a border squarely
 * unless both pieces at that border cut one odd corner off at its two ends; then it is on the
 * slant. Variants are drawn by `seed`. A corner whose covers the kit has no piece for throws.
 */
export function groundOf(covers: readonly (readonly string[])[], seed: number, land: LandCatalogue): GroundPiece[] {
  const depth = covers.length, width = covers[0].length;
  const at = (x: number, z: number) => covers[Math.min(depth - 1, Math.max(0, z))][Math.min(width - 1, Math.max(0, x))];
  const swatches = new Map<string, string[]>(), edges = new Map<string, LandRow[]>();
  for (const row of land.pieces) {
    if (row.group === "cover") swatches.set(row.kind, [...swatches.get(row.kind) ?? [], row.node]);
    if (row.group === "edge") edges.set(row.kind, [...edges.get(row.kind) ?? [], row]);
  }
  const pieces: GroundPiece[] = [];
  for (let j = 0; j <= depth; j++) for (let i = 0; i <= width; i++) {
    const corners = [at(i - 1, j - 1), at(i, j - 1), at(i, j), at(i - 1, j)];
    const kinds = [...new Set(corners)];
    const pick = <T>(list: readonly T[], salt: number) => list[Math.floor(noise(i, j, seed ^ salt) * list.length)];
    if (kinds.length === 1) {
      pieces.push({ node: pick(swatches.get(kinds[0])!, 0x72), x: i, z: j, quarters: 0 });
      continue;
    }
    const rows = edges.get(`${kinds[0]}-${kinds[1]}`) ?? edges.get(`${kinds[1]}-${kinds[0]}`);
    if (kinds.length > 2 || !rows) throw new Error(`the landform kit has no piece for ${corners.join(", ")} at ${i}, ${j}`);
    const second = rows[0].covers![1];
    const mask = corners.reduce((bits, cover, corner) => bits | (cover === second ? 1 << corner : 0), 0);
    const odd = oddCorner(corners);
    let slant = 0;
    if (odd >= 0) for (const border of [(odd + 3) % 4, odd]) {
      if (BEYOND[border].every(([dx, dz]) => at(i + dx, j + dz) === corners[odd])) slant |= 1 << border;
    }
    const quarters = [0, 1, 2, 3].find(turn => rows.some(row => turnMask(row.mask!, turn) === mask && turnMask(row.slant!, turn) === slant));
    if (quarters === undefined) throw new Error(`the landform kit has no ${corners.join(", ")} edge at ${i}, ${j}`);
    const fitting = rows.filter(row => turnMask(row.mask!, quarters) === mask && turnMask(row.slant!, quarters) === slant);
    pieces.push({ node: pick(fitting, 0x71).node, x: i, z: j, quarters });
  }
  return pieces;
}
