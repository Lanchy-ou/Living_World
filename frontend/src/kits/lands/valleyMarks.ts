// The broad relief belongs to the board. Near the camera, a second, finer
// impression catches light on little leaf pairs, pine needles and river gravel.
import { slope, trail, trailCover } from "./valleyTrail.ts";
import { noise } from "../../render3d/field.ts";
import { coverAt, heightAt, MARGIN, SPAN, type valleyLayout } from "./valleyLayout.ts";

const RATE = 72;
export const PAPER = SPAN * RATE, GRID = SPAN * 10;
const byte = (v: number) => Math.min(255, Math.max(0, Math.round(v)));

export function relief(pass = false) {
  const height = pass ? slope : heightAt, coverOf = pass ? trailCover : coverAt;
  // One height and its two slopes. Adjacent tiles sample identical coordinates.
  const pixels = new Uint8Array(GRID * GRID * 4);
  const step = SPAN / GRID;
  for (let j = 0, k = 0; j < GRID; j++) for (let i = 0; i < GRID; i++, k += 4) {
    const x = (i + .5) * step, z = (j + .5) * step;
    pixels[k] = byte(height(x, z) * (pass ? 63.75 : 127.5));
    pixels[k + 1] = byte(128 + (pass ? 16 : 32) * (height(x + step, z) - height(x - step, z)) / step);
    pixels[k + 2] = byte(128 + (pass ? 16 : 32) * (height(x, z + step) - height(x, z - step)) / step);
    // Broad wet tint along the stream. Keep a soft transition across tile borders.
    let wet = 0;
    for (const dx of [-.48, 0, .48]) for (const dz of [-.48, 0, .48]) {
      const cover = coverOf(x + dx, z + dz);
      wet += cover === "water" ? 28 : cover === "bank" ? 13 : 0;
    }
    pixels[k + 3] = wet;
  }
  return pixels;
}

export function floorMarks(seed: number, scatter: ReturnType<typeof valleyLayout>["scatter"], pass = false) {
  const height = pass ? slope : heightAt, coverOf = pass ? trailCover : coverAt;
  const pixels = new Uint8Array(PAPER * PAPER * 4);
  // RGBA holds relief, warm pigment, contact shade and the scattered leaf colour.
  for (let i = 0; i < pixels.length; i += 4) pixels[i] = 128;
  let index = 0;
  const roll = () => noise(++index, 61, seed);
  function print(x: number, z: number, major: number, minor: number, angle: number,
    lift: number, warmth: number, shade = 0, leaf = 0) {
    const cx = x * RATE - .5, cz = z * RATE - .5, c = Math.cos(angle), s = Math.sin(angle);
    const radius = Math.ceil(major * RATE);
    const endX = Math.min(PAPER, cx + radius), endZ = Math.min(PAPER, cz + radius);
    for (let j = Math.max(0, Math.floor(cz - radius)); j <= Math.min(PAPER - 1, endZ); j++) {
      for (let i = Math.max(0, Math.floor(cx - radius)); i <= Math.min(PAPER - 1, endX); i++) {
        const u = ((i - cx) * c + (j - cz) * s) / (major * RATE);
        const v = ((j - cz) * c - (i - cx) * s) / (minor * RATE);
        const t = 1 - u * u - v * v;
        if (t <= 0) continue;
        const k = (j * PAPER + i) * 4;
        pixels[k] = byte(pixels[k] + lift * t);
        pixels[k + 1] = Math.max(pixels[k + 1], byte(warmth * t));
        pixels[k + 2] = Math.max(pixels[k + 2], byte(shade * t * t));
        pixels[k + 3] = Math.max(pixels[k + 3], byte(leaf * Math.min(1, 2 * t)));
      }
    }
  }
  for (const piece of scatter) {
    const x = piece.x - MARGIN, z = piece.z - MARGIN;
    if (piece.height > height(x, z) + .3) continue;
    const scale = piece.scale;
    print(x, z, .59 * scale, .46 * scale, piece.turn, 0, 0, 210);
    // A soft penumbra where the smaller forms meet the slope.
    print(x + .11 * scale, z - .09 * scale, .52 * scale, .39 * scale, -.63, 0, 0, 167);
  }
  for (let i = 0; i < 19000; i++) {
    const x = 2 + roll() * 20, z = 2 + roll() * 20;
    const cover = coverOf(x, z);
    if (cover === "water") continue;
    const spin = roll() * Math.PI * 2;
    if (cover === "bank") {
      const size = .012 + .056 * roll() ** 2;
      print(x, z, size, size * (.5 + .42 * roll()), spin, 76, 18 + 192 * roll());
    } else if (roll() < (cover === "forest" ? .19 : .052)) {
      for (const a of [spin, spin + 1.47]) {
        print(x + .045 * Math.cos(a), z + .045 * Math.sin(a), .06, .026, a, 66, 15, 0, 72 + roll() * 168);
      }
    } else {
      const lean = .58 * Math.sin(2.3 * z + x) + .73 * roll();
      print(x, z, .038 + roll() * .065, .009 + roll() * .017, lean, roll() > .4 ? -72 : 60, 53 * roll());
    }
  }
  if (pass) {
    // Press a continuous track through the sampled centres. Alpha on this
    // board is a path mask. It replaces the little paired leaf accents.
    for (let k = 3; k < pixels.length; k += 4) pixels[k] = 0;
    for (const [i, p] of trail.entries()) {
      const prev = trail[i - 1] ?? p, next = trail[i + 1] ?? p;
      for (let n = 0; n <= 14; n++) {
        const t = n / 14, a = (1 - t) ** 2 * .5, b = t * t * .5;
        const x = p.x + (prev.x - p.x) * a + (next.x - p.x) * b;
        const z = p.z + (prev.z - p.z) * a + (next.z - p.z) * b;
        const radius = .34 + .04 * Math.sin(i * 2.6 + t * 2.6) + roll() * .054;
        print(x, z, radius, radius, 0, -4, 0, 0, 255);
        const twist = roll() * 2 * Math.PI, r = roll() * .31;
        print(x + r * Math.cos(twist), z + r * Math.sin(twist), .048 + roll() * .066, .038 + .019 * roll(), twist, 82, 220);
      }
    }
  }
  return pixels;
}
