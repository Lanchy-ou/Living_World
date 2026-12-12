// A display-only composition. The river and the perches have no gameplay meaning.
import { noise } from "../../render3d/field.ts";
import { groundIn, type Catalogue, type Placement } from "./layout.ts";

export const SEED = 89, SPAN = 24, MARGIN = 9, SIZE = SPAN + 2 * MARGIN;
export const CAMERAS = {
  valley: [12.15, 9.98], trail: [11.72, 10.75], falls: [11.85, 8.25], grove: [9.3, 14.2],
  bend: [14.25, 13.5], ridge: [9.56, 4.47],
} as const;

// Exclusive right edges. At the outlet both sides of the valley run into the lake.
const land = [
  [8, 13], [6, 16], [5, 17], [5, 18], [4, 19], [4, 20],
  [3, 21], [3, 21], [3, 20], [4, 21], [4, 21], [3, 20],
  [3, 20], [4, 21], [5, 20], [6, 19], [6, 18], [7, 16], [8, 14],
] as const;
const stream = [
  [11, 13], [11, 14], [11, 15], [12, 16], [13, 16], [14, 16],
  [13, 16], [12, 15], [11, 14], [10, 13], [9, 12], [9, 12], [9, 13], [10, 14],
] as const;
function water(x: number, z: number) {
  const outer = land[z - 3], inner = stream[z - 8];
  return !outer || x < outer[0] || x >= outer[1] || Boolean(inner && x >= inner[0] && x < inner[1]);
}
function near(x: number, z: number, radius: number) {
  for (let j = -radius; j <= radius; j++) for (let i = -radius; i <= radius; i++) {
    if (water(x + i, z + j)) return true;
  }
  return false;
}
export function coverAt(x: number, z: number) {
  const i = Math.floor(x), j = Math.floor(z);
  if (water(i, j)) return "water";
  // Leave a continuous bank around water and grass around the deep forest.
  if (near(i, j, 1)) return "bank";
  if (!near(i, j, 2) && ((i <= 8 && j >= 9) || (i >= 15 && j <= 11))) return "forest";
  return "grass";
}

// Smooth an ensemble of small hills at the tile centres. A bank has zero
// height, so every surface shared with a water tile stays on the water line.
const hills = [
  [9.2, 6.1, 4.2, 1.45], [13.3, 6.5, 4.5, 1.16], [6.6, 11.2, 3.8, 0.83],
  [17.2, 8.5, 4.8, 1.04], [16.8, 16, 4, 0.64], [7.8, 15, 3.6, 0.38],
];
function knot(x: number, z: number) {
  if (near(x, z, 1)) return 0;
  let h = 0.085;
  for (const [cx, cz, radius, lift] of hills) {
    const falloff = Math.max(0, 1 - ((x + .5 - cx) ** 2 + (z + .5 - cz) ** 2) / (radius * radius));
    h += lift * falloff * falloff;
  }
  return h;
}
const smooth = (t: number) => t * t * (3 - 2 * t);
export function heightAt(x: number, z: number) {
  const i = Math.floor(x - .5), j = Math.floor(z - .5);
  const a = smooth(x - .5 - i), b = smooth(z - .5 - j);
  return (1 - b) * ((1 - a) * knot(i, j) + a * knot(i + 1, j))
    + b * ((1 - a) * knot(i, j + 1) + a * knot(i + 1, j + 1));
}

export const casting = new Set(["crag_a", "ledge_a", "firspire_a", "cascade_a", "broadleaf_small_a", "log_b"]);
export function valleyLayout(catalogue: Catalogue, seed = SEED) {
  const covers = Array.from({ length: SIZE }, (_, z) =>
    Array.from({ length: SIZE }, (_, x) => coverAt(x - MARGIN, z - MARGIN)));
  const { pieces: ground, undrawn } = groundIn(covers, seed, catalogue);
  const scatter: (Placement & { height: number })[] = [];
  function place(node: string, x: number, z: number, scale: number, turn: number, height: number) {
    scatter.push({ node, x: x + MARGIN, z: z + MARGIN, turn, scale, height });
  }
  type Spot = [x: number, z: number, size: number, turn?: number];
  function patch(node: string, spots: Spot[], seat = .018) {
    for (const [x, z, size, turn] of spots) {
      const cover = coverAt(x, z);
      const level = cover === "bank" ? -.03 : cover === "water" ? -.075 : cover === "forest" ? .006 : 0;
      place(node, x, z, size, turn ?? noise(x * 100, z * 100, seed) * 4, heightAt(x, z) + level - seat);
    }
  }
  // The peaks overlap the backs of the shelves. Their roots are sunk to cross
  // the slopes. The waterfall has its own lip and lands on the water plane.
  patch("crag_a", [[8.45, 6.34, 4.12, -.24], [11.3, 5.37, 3.48, 1.4],
    [14.38, 6.32, 3.15, -.56], [6.25, 7.83, 2.94, .63]], .58);
  patch("cascade_a", [[11.95, 8.75, 3.24, -.095]], .063);
  for (const [x, z, size, rotation] of [[9.54, 8.47, 2.93, -.18], [14.35, 8.33, 3.15, .13],
    [7.54, 8.93, 2.37, .17], [16.47, 8.8, 2.18, -.39]]) {
    const base = -.095;
    place("ledge_a", x, z, size, rotation, base);
    place("firspire_a", x, z, size * .34, rotation, base + size * .65 - .03);
  }
  patch("firspire_a", [
    [6.33, 10.72, 1.49], [7.71, 11.16, 1.2], [8.97, 10.96, .83],
    [5.73, 12.25, .96], [5.43, 9.36, .89], [6.94, 12.65, 1.33], [5.48, 14.41, 1.06],
    [7.28, 15.12, .89], [6.79, 16.53, 1.26], [8.36, 15.81, .71],
    [17.04, 10.23, 1.32], [18.18, 10.57, 1.69], [18.27, 9.52, .83], [17.48, 11.6, .74],
    [17.75, 14.31, 1.24], [17.14, 15.45, 1.03], [15.21, 17.34, .81],
    [17.12, 16.4, 1.49], [14.39, 18.12, .95], [14.22, 19.19, .68],
  ], .048);
  patch("broadleaf_small_a", [[7.96, 12.29, 1.08], [5.85, 15.76, .92], [17.86, 12.98, 1.16], [15.92, 17.44, .91]], .04);
  patch("scree_a", [[9.88, 9.85, 1.57], [5.74, 13.76, 1.42], [8.35, 16.65, .93],
    [14.47, 9.76, 1.17], [14.65, 16.43, 1.06], [12.9, 18.78, .97]], .064);
  patch("bracken_a", [[8.77, 12.46, 1.24], [7.68, 14.46, 1.3], [9.35, 15.15, .97],
    [10.57, 12.21, .95], [6.14, 11.74, .88], [17.03, 12.69, 1.13],
    [8.09, 10.49, .76]]);
  patch("toadstools_a", [[8.49, 13.86, .91], [7.14, 13.37, .69], [9.24, 11.94, .75],
    [7.66, 15.79, .82], [17.22, 14.83, .91]], .01);
  patch("iris_a", [[10.56, 10.51, 1.32], [11.58, 12.39, .86], [12.34, 12.78, 1.07],
    [16.39, 13.34, 1.14], [15.5, 15.25, .81], [10.55, 15.46, .93],
    [13.59, 17.21, .86], [8.59, 17.45, .88]], .014);
  patch("riffle_a", [[12.47, 10.71, 1.59, -.08], [14.49, 11.79, 1.09, -.26],
    [14.71, 13.12, .93, .3], [13.27, 14.49, 1.22, .64], [11.25, 16.92, .92, .23],
    [10.41, 18.54, 1.49, -.13]], .005);
  patch("log_b", [[8.98, 14.39, .95, .67], [16.49, 16.14, .81, -.31]], .079);
  patch("flowers_b", [[9.73, 13.24, .68], [10.11, 14.5, .95], [17.26, 13.78, .81], [9.34, 11.38, .82]]);
  patch("reeds_a", [[6.37, 17.29, .9], [9.43, 16.55, .69], [13.31, 17.94, .88],
    [18.59, 7.42, .95], [4.54, 12.45, .95], [16.63, 12.3, .76], [15.51, 10.74, .57]]);
  patch("scree_a", [[4.45, 8.48, 1.49], [18.84, 8.98, 1.23], [7.31, 19.37, .93]], .046);
  patch("rocks_a", [[7.33, 18.39, .86], [8.65, 19.8, 1.2], [14.25, 20.44, .77], [5.26, 8.51, .86],
    [4.66, 11.31, .76], [16.64, 18.4, 1.08], [18.43, 15.6, 1.14], [11.29, 13.37, .67]]);
  patch("tallgrass_a", [[6.29, 15.02, .85], [8.18, 16.94, .78], [15.79, 18.25, .84],
    [9.66, 12.64, .86], [10.64, 13.68, .81], [17.98, 14.84, .87]]);
  return { ground, scatter, covers, undrawn };
}
