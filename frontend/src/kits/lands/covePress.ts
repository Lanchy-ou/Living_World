// One non-repeating impression for the whole beach. R holds the height of
// tool marks, G their pigment, B the grass/sand/water blend, A the worn lane.
// The mesh still owns every shoreline, pool, silhouette and shadow.
import { noise } from "../../render3d/field.ts";
import { coverAt, PATHS } from "./coveLayout.ts";

export const SPAN = 18;
const RES = 96;
export const PAPER = SPAN * RES;
const unit = (t: number) => Math.min(1, Math.max(0, t));
const ease = (t: number) => t * t * (3 - 2 * t);

function blend(x: number, z: number) {
  const sample = (a: number, b: number) => {
    const type = coverAt(a, b);
    return type === "grass" ? 0 : type === "sand" ? 0.5 : 1;
  };
  const i = Math.floor(x - 0.5), j = Math.floor(z - 0.5);
  const u = x - i - 0.5, v = z - j - 0.5;
  return (1 - v) * ((1 - u) * sample(i, j) + u * sample(i + 1, j))
    + v * ((1 - u) * sample(i, j + 1) + u * sample(i + 1, j + 1));
}

export function pressBeach(seed: number) {
  const pixels = new Uint8Array(PAPER * PAPER * 4);
  let index = 0;
  const random = () => noise(++index, 37, seed);
  for (let y = 0, k = 0; y < PAPER; y++) for (let x = 0; x < PAPER; x++, k += 4) {
    const sand = blend((x + 0.5) / RES, (y + 0.5) / RES);
    const grit = noise(x, y, seed) - 0.5;
    pixels[k] = 128 + 26 * grit;
    pixels[k + 1] = 128 + 18 * grit;
    pixels[k + 2] = Math.round(255 * sand);
  }

  // A rounded press with a lip. The whole footprint is expressed in tile units,
  // including the tiny tools, so a rotated tile cannot rotate the marks.
  function dab(x: number, z: number, a: number, b: number, angle: number,
    height: number, ink: number, wear = 0, square = false) {
    const cx = x * RES - 0.5, cy = z * RES - 0.5, c = Math.cos(angle), s = Math.sin(angle);
    const w = RES * (Math.abs(a * c) + Math.abs(b * s)), h = RES * (Math.abs(a * s) + Math.abs(b * c));
    const endX = Math.min(PAPER, Math.ceil(cx + w)), endY = Math.min(PAPER, Math.ceil(cy + h));
    for (let j = Math.max(0, Math.floor(cy - h)); j < endY; j++) {
      for (let i = Math.max(0, Math.floor(cx - w)); i < endX; i++) {
        const u = ((i - cx) * c + (j - cy) * s) / (RES * a);
        const v = ((j - cy) * c - (i - cx) * s) / (RES * b);
        const r = square ? u ** 4 + v ** 4 : u * u + v * v;
        if (r >= 1) continue;
        const p = (j * PAPER + i) * 4;
        if (wear) {
          pixels[p + 3] = Math.max(pixels[p + 3], Math.round(wear * ease(unit((1 - r) * 1.7))));
        } else {
          const f = square ? ease(unit((1 - r) * 2.4)) : 1 - r;
          const rim = square ? 0.32 * (1 - f) : 0;
          pixels[p] = Math.min(255, Math.max(0, pixels[p] + height * (f - rim)));
          pixels[p + 1] = Math.min(255, Math.max(0, pixels[p + 1] + ink * f - rim * 130));
        }
      }
    }
  }
  // Press the earth first. Overlapping soft strokes make the fork one piece.
  for (const line of PATHS) for (let i = 1; i < line.length; i++) {
    const [x, z] = line[i - 1], [endX, endZ] = line[i];
    for (let step = 0; step < 9; step++) {
      const t = step / 9, size = 0.42 + 0.105 * random();
      dab(x + t * (endX - x), z + t * (endZ - z), size, size, 0, 0, 0, 245);
    }
  }
  for (let k = 0; k < 9400; k++) {
    const x = 1 + random() * 16, z = 1 + random() * 16;
    const cover = blend(x, z);
    if (cover > 0.72) continue;
    const path = pixels[(Math.floor(z * RES) * PAPER + Math.floor(x * RES)) * 4 + 3];
    if (cover < 0.25 && path < 145) {
      // Each tiny comb leans with the same broad current as its neighbours.
      const tilt = -0.86 + 0.5 * Math.sin(x * 2 + z * 1.8) + 0.48 * (random() - 0.5);
      for (let finger = -1; finger <= 1; finger++) {
        const a = tilt + finger * 0.38, length = 0.047 + random() * 0.058;
        dab(x + Math.cos(a) * length, z + Math.sin(a) * length,
          length, 0.014 + random() * 0.016, a, -90, finger === 0 ? -82 : 67);
      }
    } else {
      const size = 0.019 + random() ** 3 * 0.05;
      const tint = random() < 0.51 ? 108 : -90;
      dab(x, z, size, size * 0.68, random() * Math.PI, 60, tint);
      dab(x + size * 1.6, z + 0.024, 0.017, 0.012, 0.4, -50, -40);
    }
  }
  // Staggered clay flags. Leave occasional breaks and chipped edges so the
  // footpath narrows to loose grit at the beach.
  for (const line of PATHS) for (let i = 1; i < line.length; i++) {
    const [x, z] = line[i - 1], [endX, endZ] = line[i];
    const a = Math.atan2(endZ - z, endX - x);
    const length = Math.hypot(endX - x, endZ - z);
    const count = Math.round(length / 0.36);
    for (let j = 0; j < count; j++) {
      const t = (j + 0.5) / count;
      const u = x + (endX - x) * t, v = z + (endZ - z) * t;
      if (Math.hypot(u - 8.7, v - 9.53) < 0.29) continue;
      const split = random() < 0.35;
      for (const side of split ? [-1, 1] : [0]) {
        const drift = 0.132 * side + (random() - 0.5) * 0.072;
        if (u > 10.4 && v > 9.5 && random() > 0.54) continue;
        dab(u - drift * Math.sin(a), v + drift * Math.cos(a), length / count * (0.29 + random() * 0.106),
          (split ? 0.074 : 0.15) + 0.067 * random(), a + 0.32 * (random() - 0.5),
          104, 9 + 84 * random(), 0, true);
      }
    }
  }
  dab(8.70, 9.54, 0.177, 0.218, 0.52, 106, 34, 0, true);
  return pixels;
}
