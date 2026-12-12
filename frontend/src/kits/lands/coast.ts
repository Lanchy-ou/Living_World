// The coast is a static arrangement on the first kit's sand and shallows.
// Only the three specimen meshes are new. No terrain or resource is added.
import { noise } from "../../render3d/field.ts";
import { groundIn, type Catalogue, type Placement } from "./layout.ts";

export const SHORE_SEED = 89;
const SIZE = 16;
const SHORE = [
  "....######......",
  "...########.....",
  "...#########....",
  "....########....",
  "....#########...",
  ".....########...",
];
const REPEAT = [
  "...##########...",
  "..############..",
  "..############..",
  "..############..",
  "..############..",
  "..############..",
  "..############..",
  "...##########...",
];

/** One swatch, addressed by its tile corner. Only a full sand swatch can
 * take a pool. Never change an edge piece, even on its sandy side. */
export function pressPool(sheet: Placement, turn: number) {
  if (!sheet.node.startsWith("cover_sand_")) return;
  sheet.node = "cover_tidepool_a";
  sheet.turn = turn;
}

/** Stacks, kelp and the first kit's stones follow the arc of the beach.
 * Coordinates are in tiles, turns in clockwise quarter turns. */
const stacks = [
  [6.04, 7.45, 1.43, -0.28], [5.27, 7.83, 0.85, 0.02], [6.65, 8.34, 0.64, 0.04],
  [10.35, 7.56, 1.02, -0.15], [10.92, 7.7, 0.62, 1.8], [9.33, 5.61, 0.61, 1.4],
  [12.05, 9.55, 1.28, 0.08], [12.69, 9.69, 0.61, 1.2],
];
const kelp = [
  [8.88, 7.87, 1.1], [9.53, 7.65, 0.68], [9.88, 8, 0.54], [8.88, 7.3, 0.49],
  [6.42, 9.88, 0.96], [7.04, 9.78, 0.63], [6.77, 9.38, 0.47], [5.65, 8.72, 0.57], [4.76, 8.08, 0.78],
  [7.35, 5.93, 0.78], [10.71, 9.8, 0.94], [11.27, 9.54, 0.64], [11.38, 9.96, 0.56], [7.92, 9.47, 0.46],
  [5.09, 5.87, 0.77], [11.58, 8.47, 0.83], [9.65, 6.76, 0.42], [9.05, 5.89, 0.79], [9.40, 5.97, 0.44],
  [7.76, 10.05, 0.83], [7.27, 10.26, 0.50], [4.33, 6.88, 0.55],
];
const stones = [
  [7.24, 8.56, 0.56], [5.7, 8.19, 0.73], [7.93, 6.36, 0.52], [9.76, 8.23, 0.44], [11.32, 8.81, 0.76],
  [8.39, 9.86, 0.67], [11.86, 10.21, 0.53], [10.08, 9.82, 0.38], [7.16, 9.67, 0.45], [5.63, 9.68, 0.36],
  [8.48, 8.62, 0.46], [6.79, 6.36, 0.36], [4, 7.39, 0.65], [4.67, 6.52, 0.52], [9.43, 6.61, 0.7],
  [7.06, 10.43, 0.36], [9.54, 5.4, 0.6],
];

export function coastSample(repeat: boolean, seed: number, catalogue: Catalogue) {
  const beach = repeat ? REPEAT : SHORE;
  const covers = Array.from({ length: SIZE }, (_, z) => Array.from({ length: SIZE }, (_, x) =>
    beach[z - (SIZE - beach.length) / 2]?.[x] === "#" ? "sand" : "shallows"));
  const { pieces: ground, undrawn } = groundIn(covers, seed, catalogue);
  const pool = (x: number, z: number, turn: number) => pressPool(ground[z * (SIZE + 1) + x], turn);
  const scatter: Placement[] = [];
  const place = (node: string, x: number, z: number, scale: number, turn: number) =>
    scatter.push({ node, x, z, scale, turn });
  if (repeat) {
    // Twelve repetitions in the centre of the Close view. Reuse each mesh,
    // turning the pool through all four directions and staggering the stacks.
    for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) {
      const x = 5 + i * 2, z = 6 + j * 2, sign = j === 1 ? -1 : 1;
      pool(x, z, (i + j) % 4);
      place("seastack_a", x - 0.84 * sign, z - 0.55, 0.93, noise(x, z, seed) - 0.6);
      place("kelp_a", x + 0.34 * sign, z + 0.79, 0.84, i + 0.5);
      place("kelp_a", x - 0.4 * sign, z + 0.73, 0.58, j);
      place("kelp_a", x - 0.9 * sign, z + 0.25, 0.63, j + i);
    }
  } else {
    for (const [x, z] of [[7, 7], [8, 8], [10, 9], [6, 9]]) pool(x, z, Math.floor(noise(x, z, seed) * 4));
    for (const [x, z, size, turn] of stacks) place("seastack_a", x, z, size, turn);
    for (const [x, z, size] of kelp) place("kelp_a", x, z, size, x + z);
    for (const [x, z, size] of stones) place("rocks_a", x, z, size, x - z);
  }
  return { size: SIZE, seed, covers, ground, scatter, undrawn };
}
