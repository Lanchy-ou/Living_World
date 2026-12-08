import { YAW } from "../render3d/field.ts";
import type { Piece, SpecimenSet } from "./sets.ts";

/** Where the plot's line crosses the island: open ground near its middle. */
const CENTRE = { x: 31.5, z: 33.5 };
const right = { x: Math.cos(YAW), z: -Math.sin(YAW) };

export interface Standing { piece: Piece; x: number; z: number }

/**
 * Stand a set's pieces in one line across the screen and prepare the ground under them:
 * the island's own outline with every tile plain grass (so the Island stop is the one of
 * the present scene), woods floor under a set that grows in the woods, and one orchard
 * tile where the fruit tree stands for scale.
 */
export function layPlot(set: SpecimenSet, island: readonly string[]) {
  const total = set.pieces.reduce((sum, piece) => sum + piece.room, 0);
  let along = -total / 2;
  const standing: Standing[] = set.pieces.map(piece => {
    const at = along + piece.room / 2;
    along += piece.room;
    let x = CENTRE.x + right.x * at, z = CENTRE.z + right.z * at;
    // The stage plants a fruit tree at the centre of its tile.
    if (piece.kind === "tree") { x = Math.floor(x) + 0.5; z = Math.floor(z) + 0.5; }
    return { piece, x, z };
  });
  const rows = island.map(row => [...row].map((symbol): string => symbol === "~" || symbol === "." ? symbol : ","));
  if (set.terrain === "woods") {
    const half = total / 2 + 1;
    rows.forEach((row, j) => row.forEach((symbol, i) => {
      const dx = i + 0.5 - CENTRE.x, dz = j + 0.5 - CENTRE.z;
      const across = right.x * dx + right.z * dz, off = right.z * dx - right.x * dz;
      if (symbol === "," && Math.abs(across) < half && Math.abs(off) < 2.2) row[i] = "W";
    }));
  }
  const trees = standing.filter(({ piece }) => piece.kind === "tree")
    .map(({ x, z }) => ({ x: Math.floor(x), y: Math.floor(z) }));
  for (const { x, y } of trees) rows[y][x] = "F";
  return { standing, rows: rows.map(row => row.join("")), trees,
    centre: CENTRE, half: total / 2 };
}
