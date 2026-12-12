// A fixed art board. Coordinates below are local to the beach with a water margin
// for panning. The paths mark the clay only. They have no navigation meaning.
import { noise } from "../../render3d/field.ts";
import { pressPool } from "./coast.ts";
import { groundIn, type Catalogue, type Placement } from "./layout.ts";

export const MARGIN = 8, SIZE = 36, SEED = 89;
export const CAMERAS = {
  harbour: [8.93, 8.24], lantern: [10.8, 7.6], beach: [8.3, 11.4], garden: [7.1, 9],
} as const;

// First and last occupied column for each row, inclusive. A sand collar
// separates grass from the shallows at every corner of the dual grid.
const shore = [
  [6, 8], [5, 10], [4, 11], [4, 12], [3, 13], [3, 14],
  [3, 14], [2, 14], [3, 12], [3, 11], [4, 10], [5, 10], [6, 9], [6, 7],
];
const turf = [
  [7, 8], [6, 10], [5, 11], [5, 12], [5, 12], [5, 11], [5, 10], [5, 9], [7, 8],
];
function inside(x: number, span: number[] | undefined) {
  return span && x >= span[0] && x <= span[1];
}
export function coverAt(x: number, z: number) {
  const col = Math.floor(x), row = Math.floor(z);
  if (inside(col, turf[row - 4])) return "grass";
  return inside(col, shore[row - 2]) ? "sand" : "shallows";
}

// Interpolating polylines, shared by the clay press and the layout checks.
export const PATHS = [
  [[6.5, 9.13], [6.68, 9.58], [7.37, 9.87], [8.12, 9.72], [8.72, 9.55],
    [9.34, 9.72], [9.97, 10.24], [10.6, 10.65], [11.46, 11.08]],
  [[8.29, 9.69], [8.99, 9.2], [9.51, 8.64], [10.18, 8.32], [10.98, 8.04], [11.18, 7.36]],
  [[8.97, 9.17], [8.72, 8.58], [8.53, 7.94], [8.47, 7.09], [8.17, 6.33], [7.47, 5.87]],
] as const;

export function coveLayout(catalogue: Catalogue, seed = SEED) {
  const covers = Array.from({ length: SIZE }, (_, z) =>
    Array.from({ length: SIZE }, (_, x) => coverAt(x - MARGIN, z - MARGIN)));
  const { pieces: ground, undrawn } = groundIn(covers, seed, catalogue);
  for (const [x, z] of [[6, 13], [14, 9], [4, 10]]) {
    pressPool(ground[(z + MARGIN) * (SIZE + 1) + x + MARGIN], Math.floor(4 * noise(x, z, seed)));
  }
  const sand: Placement[] = [], grass: Placement[] = [], reef: Placement[] = [];
  const place = (group: Placement[], node: string, x: number, z: number, scale = 1, turn = 0) =>
    group.push({ node, x: x + MARGIN, z: z + MARGIN, turn, scale });
  place(grass, "harbour_beacon", 11.15, 6.46);
  place(grass, "shore_cottage", 6.5, 8.15);
  place(grass, "shore_cottage", 7.21, 4.87, 1, -0.20);
  place(sand, "beached_hull", 8.81, 13.13, 1, -0.28);
  place(sand, "net_rack", 9.61, 12.21, 1, -0.12);
  for (const x of [12.22, 14.22]) place(reef, "quay_pier", x, 11.1);
  const scatter = (group: Placement[], node: string, points: number[][]) => {
    for (const [x, z, scale] of points) place(group, node, x, z, scale, noise(x * 100, z * 100, seed) * 4);
  };
  scatter(reef, "reef_a", [[15.33, 9.21, 1.48], [15.24, 8.34, 1.01], [14.27, 12.59, 1.18],
    [13.58, 12.91, 0.65], [10.08, 14.78, 0.8], [4.1, 14.44, 1.08], [2.5, 13.5, 1.18], [12.4, 3.52, 1.1]]);
  scatter(sand, "seastack_a", [[13.86, 7.15, 1.18], [13.62, 7.86, 0.64], [4.1, 11.26, 1.12],
    [4.58, 11.92, 0.68], [5.67, 3.93, 1.08]]);
  scatter(sand, "kelp_a", [[12.73, 9.64, 0.71], [13.12, 8.31, 0.46], [5.17, 12.96, 0.77],
    [9.57, 14.27, 0.72], [6.54, 14.8, 0.65], [3.33, 10.48, 0.75], [12.5, 5.11, 0.83]]);
  scatter(sand, "marram_a", [[4.68, 7.52, 1], [5.42, 12.17, 0.86], [6.77, 12.8, 0.61], [10.71, 12.17, 0.66],
    [7.43, 13.54, 0.92], [7.74, 13.66, 0.57], [11.03, 10.04, 0.62], [12.17, 9.22, 0.72],
    [12.59, 5.75, 0.83], [13.31, 6.7, 0.66], [4.46, 6.39, 0.88], [5.35, 5.81, 0.82]]);
  scatter(sand, "shells_a", [[10.01, 12.95, 0.84], [6.75, 12.29, 0.93], [6.61, 13.55, 0.82],
    [8.33, 13.81, 0.74], [12.12, 9.74, 0.75], [13.69, 8.41, 0.75], [4.28, 10.64, 0.7]]);
  scatter(grass, "broadleaf_small_a", [[5.27, 6.29, 1.16], [9.51, 5.7, 1.45]]);
  scatter(grass, "broadleaf_small_b", [[6.09, 5.84, 1.1], [5.56, 10.28, 1.17]]);
  scatter(grass, "bush_a", [[8.02, 7.19, 0.88], [10, 6.76, 0.75], [5.77, 9.46, 0.8], [7.16, 10.72, 0.68], [11.97, 6.1, .75], [9.68, 5.96, .75]]);
  scatter(grass, "flowers_a", [[7.54, 9.42, 0.86], [9.66, 7.79, 0.7], [8.09, 10.4, 0.66],
    [6.79, 6.42, 0.66], [11.69, 7.82, 0.82], [5.24, 10.56, 0.83]]);
  scatter(grass, "tallgrass_b", [[7.52, 11.85, 0.64], [7.2, 11.91, 0.52], [8.43, 11.38, 0.76],
    [6.37, 10.42, 0.76], [8.89, 10.49, 0.53], [11.05, 8.72, 0.74], [9.56, 7.44, 0.6]]);
  scatter(grass, "bush_c", [[7.53, 11.45, 0.81], [8.08, 11.65, .53], [9.23, 7.04, 0.68]]);
  return { covers, ground, grass, sand, reef, undrawn };
}
