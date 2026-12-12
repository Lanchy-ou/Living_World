// A scale study on a separate art board. The points are the output of the
// isolated 2D route probe documented in VIS-11. No movement runs in the viewer.
import { noise } from "../../render3d/field.ts";
import { type Catalogue, groundIn } from "./layout.ts";
import { MARGIN, SIZE, type valleyLayout } from "./valleyLayout.ts";

export const trail = [
  [13,17], [13,16], [12,16], [11,16], [10,16], [9,16], [9,15], [9,14],
  [10,14], [11,14], [12,14], [13,14], [13,13], [13,12], [12,12], [11,12],
  [10,12], [9,12], [9,11], [9,10], [10,10], [11,10], [11,9], [11,8],
].map(([i, j]) => ({ x: i + .5, z: j + .5 }));

function ramp(t: number) {
  const x = Math.min(1, Math.max(0, t));
  return x * x * (3 - 2 * x);
}

// A broad, continuous shoulder below the steep peaks. Water stays level.
export function slope(x: number, z: number) {
  const bank = ramp((x - 4) / 4.5) * ramp((15.9 - x) / 1.95) * ramp((z - 3) / 3);
  const rise = .43 * Math.max(0, Math.min(9, 17.5 - z));
  const bend = .26 * Math.max(-1, Math.min(1, (11.5 - x) / 2)) * Math.cos((z - 16.5) * Math.PI / 2);
  return bank * Math.max(0, rise + bend * ramp((17.5 - z) / 1.1) * ramp((z - 7) / 1.3));
}

function lake(i: number, j: number) {
  const left = j > 16 ? 4 : 3;
  const right = j > 17 ? 16 : j >= 10 ? 17 : j >= 7 ? 19 : 17;
  return i < left || i >= right || j < 3 || j > 20;
}
export function trailCover(x: number, z: number) {
  const i = Math.floor(x), j = Math.floor(z);
  if (lake(i, j)) return "water";
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    if (lake(i + dx, j + dz)) return "bank";
  }
  return "grass";
}

export function trailLayout(catalogue: Catalogue, seed: number): ReturnType<typeof valleyLayout> {
  const covers = Array.from({ length: SIZE }, (_, z) =>
    Array.from({ length: SIZE }, (_, x) => trailCover(x - MARGIN, z - MARGIN)));
  const { pieces: ground, undrawn } = groundIn(covers, seed, catalogue);
  const scatter: ReturnType<typeof valleyLayout>["scatter"] = [];
  function patch(node: string, points: number[][], seat: number) {
    for (const [x, z, scale, turn] of points) {
      const type = trailCover(x, z);
      const level = type === "water" ? -.075 : type === "bank" ? -.03 : 0;
      scatter.push({ x: x + MARGIN, z: z + MARGIN, scale, node, turn: turn ?? noise(100 * x, 100 * z, seed) * 4,
        height: slope(x, z) + level - seat });
    }
  }
  patch("crag_a", [[8.27, 6.68, 3.84, .33], [11.6, 5.92, 3.61, 1.32], [14.8, 6.33, 3.57, -.2],
    [6.67, 9.32, 2.85, .16]], 1.1);
  patch("ledge_a", [[15.45, 8.06, 4.12, -.43], [15.6, 12.38, 3.44, -.42], [6.43, 11.34, 2.94, .3],
    [15.8, 14.65, 2.16, -.6], [6.34, 13.29, 2.43, .14]], .32);
  patch("cascade_a", [[17.21, 10.42, 4.27, -.36]], .066);
  patch("scree_a", [[8.08, 10.88, 1.21], [12.73, 11.06, 1.17], [13.54, 9.35, 1.37],
    [9.79, 13.17, .95], [11.91, 15.34, 1.12], [6.05, 16.84, 1.47], [14.67, 16.41, 1.21]], .098);
  patch("ledge_a", [[7.65, 12.43, 1.88, -.07], [11.66, 13.49, 1.44, -.22],
    [14.87, 10.75, 1.67, .04], [11.23, 15.38, 1.2, -.3]], .64);
  patch("firspire_a", [[8.08, 8.49, .83], [9.96, 8.06, .71], [13.51, 8.26, 1.18], [14, 10.45, .95],
    [8.14, 12.31, .85], [10.67, 11.36, .56], [7.76, 14.64, 1.33], [7.22, 15.91, 1.28],
    [5.88, 15.49, 1.04], [5.42, 14.38, 1.29], [7.81, 17.54, .91], [9.62, 17.85, 1.14],
    [14.62, 13.59, .72], [15.16, 15.72, .88], [14.91, 17.22, 1.3], [11.34, 18.68, 1.14]], .078);
  patch("bracken_a", [[10.32, 15.42, .78], [12.33, 13.38, .78], [11.12, 17.37, 1.18],
    [14.17, 15.05, .68], [12.53, 18.46, .69], [8.35, 9.38, .71]], .041);
  patch("toadstools_a", [[8.36, 13.32, .72], [12.03, 17.44, .87], [8.9, 17.15, .64]], .054);
  patch("flowers_b", [[12.6, 8.79, .85], [11.08, 13.32, .63], [8.47, 15.67, .65], [14.37, 17.46, .79]], .024);
  patch("riffle_a", [[18.45, 12.24, 1.44], [17.66, 14.24, 1.06], [18.53, 15.3, .8]], .005);
  patch("iris_a", [[16.4, 15.87, .96], [16.33, 16.58, .69], [15.77, 18.33, 1.04]], .018);
  return { covers, ground, scatter, undrawn };
}
