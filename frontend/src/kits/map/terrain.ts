// The land of a generated map: a cover per tile and the landform it belongs to. Seeded and
// deterministic. Nothing here is a world rule or the game's map generator: it is a dev-only
// demo that the two asset kits can assemble a large map (MAP-01).
//
// Tiles are (x, z) with x east and z south; north is the top of the map. Snow lies in the
// north behind a wandering snow line, the sea along one or two of the other sides, and
// rivers run from far inland down to the sea along a noisy shortest-path tree, so they
// meander, join and always reach the sea.
import { noise } from "../../render3d/field.ts";
import { generator } from "./joiner.ts";

export const SIZE = 256;
export type Landform = "temperate" | "snow";

const smoothstep = (t: number) => t * t * (3 - 2 * t);
/** Slow lattice noise in 0..1 with features about `scale` tiles wide. */
export function lattice(x: number, z: number, scale: number, seed: number) {
  const u = x / scale, v = z / scale, i = Math.floor(u), j = Math.floor(v);
  const fu = smoothstep(u - i), fv = smoothstep(v - j);
  return (noise(i, j, seed) * (1 - fu) + noise(i + 1, j, seed) * fu) * (1 - fv)
    + (noise(i, j + 1, seed) * (1 - fu) + noise(i + 1, j + 1, seed) * fu) * fv;
}
/** `value` pushed away from 0.5 by `gain`, kept in 0..1. */
const contrast = (value: number, gain: number) => Math.min(1, Math.max(0, 0.5 + (value - 0.5) * gain));
/** Three octaves of lattice noise, in about 0..1 (most values 0.25..0.75). */
export function fbm(x: number, z: number, scale: number, seed: number) {
  return (4 * lattice(x, z, scale, seed) + 2 * lattice(x, z, scale / 2.3, seed ^ 0x9e37) + lattice(x, z, scale / 5.1, seed ^ 0x7f4a)) / 7;
}

/** A min-heap of tile indices keyed by cost. */
export class Heap {
  private keys: number[] = [];
  private items: number[] = [];
  get size() { return this.items.length; }
  push(item: number, key: number) {
    const { keys, items } = this;
    let i = items.length;
    items.push(item); keys.push(key);
    while (i > 0) {
      const up = (i - 1) >> 1;
      if (keys[up] <= key) break;
      items[i] = items[up]; keys[i] = keys[up]; i = up;
    }
    items[i] = item; keys[i] = key;
  }
  pop(): [number, number] {
    const { keys, items } = this;
    const top = items[0], topKey = keys[0], item = items.pop()!, key = keys.pop()!;
    const n = items.length;
    if (n) {
      let i = 0;
      for (;;) {
        let child = 2 * i + 1;
        if (child >= n) break;
        if (child + 1 < n && keys[child + 1] < keys[child]) child++;
        if (keys[child] >= key) break;
        items[i] = items[child]; keys[i] = keys[child]; i = child;
      }
      items[i] = item; keys[i] = key;
    }
    return [top, topKey];
  }
}

const SIDES = ["west", "south", "east"] as const;
type Side = typeof SIDES[number];
/** Which sides of the map the sea lies along, by seed. */
const COASTS: Side[][] = [["west", "south"], ["south"], ["east", "south"], ["west"], ["east"], ["west", "east"]];

export interface Land {
  size: number;
  seed: number;
  /** The cover of every tile, rows (z) first. */
  covers: string[][];
  /** The landform of every tile: snow north of the snow line, temperate south of it. */
  snow: boolean[][];
  /** Tiles of standing trees in the snow (cover snow, conifers on it). */
  wooded: boolean[][];
  /** River courses from source to sea, tile by tile. */
  rivers: { x: number; z: number }[][];
  coasts: Side[];
}

/** The land of a map of `size` x `size` tiles. */
export function makeLand(seed: number, size = SIZE): Land {
  const random = generator(seed ^ 0x5eed);
  const coasts = COASTS[Math.floor(random() * COASTS.length)];
  const salt = (k: number) => (seed * 2654435761 ^ k * 40503) >>> 0;
  const grid = <T>(value: T) => Array.from({ length: size }, () => new Array<T>(size).fill(value));
  const covers = grid("grass"), snow = grid(false), wooded = grid(false), sea = grid(false);
  const inside = (x: number, z: number) => x >= 0 && z >= 0 && x < size && z < size;

  // The sea: a coast along each chosen side, its depth wandering in bays and headlands.
  const along = (side: Side, x: number, z: number) => side === "south" ? [x, size - 1 - z] : side === "west" ? [z, x] : [z, size - 1 - x];
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    for (const side of coasts) {
      const [t, depth] = along(side, x, z), k = SIDES.indexOf(side);
      const reach = size * (0.02 + 0.13 * contrast(fbm(t, k * 31.7, 46, salt(1 + k)), 2.4)) + 9 * (fbm(t, k * 7.1, 10, salt(4 + k)) - 0.5);
      if (depth < reach) sea[z][x] = true;
    }
  }

  // The snow line wanders across the north; tongues of snow and patches of thaw lie around it.
  const line = Array.from({ length: size }, (_, x) =>
    size * (0.16 + 0.2 * contrast(fbm(x, 0, 70, salt(10)), 2.2)) + 22 * (fbm(x, 3.3, 22, salt(11)) - 0.5));
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    const into = line[x] - z;
    snow[z][x] = into + 24 * (fbm(x, z, 10, salt(12)) - 0.5) + 7 * (fbm(x, z, 3.4, salt(13)) - 0.5) > 0;
  }

  // Distance to the sea over land (8-connected), smoothed: rivers run down it.
  const cost = new Float64Array(size * size).fill(Infinity), parent = new Int32Array(size * size).fill(-1);
  const heap = new Heap();
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) if (sea[z][x]) { cost[z * size + x] = 0; heap.push(z * size + x, 0); }
  while (heap.size) {
    const [at, key] = heap.pop();
    if (key > cost[at]) continue;
    const x = at % size, z = (at - x) / size;
    for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
      const nx = x + dx, nz = z + dz;
      if ((!dx && !dz) || !inside(nx, nz) || sea[nz][nx]) continue;
      const next = key + Math.hypot(dx, dz);
      if (next < cost[nz * size + nx]) { cost[nz * size + nx] = next; parent[nz * size + nx] = at; heap.push(nz * size + nx, next); }
    }
  }
  let slope: Float64Array = cost.map(value => value);
  for (let pass = 0; pass < 3; pass++) for (const [sx, sz] of [[1, 0], [0, 1]]) {
    const next = new Float64Array(size * size);
    for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
      let sum = 0, n = 0;
      for (let k = -3; k <= 3; k++) {
        const i = x + k * sx, j = z + k * sz;
        if (inside(i, j)) { sum += slope[j * size + i]; n++; }
      }
      next[z * size + x] = sum / n;
    }
    slope = next;
  }
  const height = (x: number, z: number) => slope[Math.min(size - 1, Math.max(0, Math.round(z))) * size + Math.min(size - 1, Math.max(0, Math.round(x)))];

  // Sources: far from the sea and from each other; the first lies deep in the snow.
  const far = Math.max(...Array.from(cost).filter(Number.isFinite));
  const candidates: { x: number; z: number; score: number }[] = [];
  for (let z = 12; z < size - 12; z += 2) for (let x = 12; x < size - 12; x += 2) {
    const c = cost[z * size + x];
    if (Number.isFinite(c) && c > 0.5 * far) candidates.push({ x, z, score: c / far + 0.6 * noise(x, z, salt(21)) });
  }
  candidates.sort((a, b) => b.score - a.score || a.z - b.z || a.x - b.x);
  const sources: { x: number; z: number }[] = [];
  const wanted = 2 + Math.floor(random() * 2);
  const snowFirst = candidates.find(c => snow[c.z][c.x] && line[c.x] - c.z > 14);
  if (snowFirst) sources.push(snowFirst);
  for (const c of candidates) {
    if (sources.length >= wanted) break;
    if (sources.every(s => Math.hypot(s.x - c.x, s.z - c.z) > size * 0.3)) sources.push(c);
  }
  // Each river walks down the slope in half-tile steps, its heading bent by a slow meander,
  // and widens towards the sea. It ends at the sea or where it joins an earlier river.
  const water = grid(false), river = new Int16Array(size * size).fill(-1);
  const rivers = sources.map((source, r) => {
    const course: { x: number; z: number }[] = [];
    let px = source.x + 0.5, pz = source.z + 0.5, last = -1, best = Infinity, since = 0;
    const top = height(px, pz);
    const downhill = () => Math.atan2(height(px, pz - 2) - height(px, pz + 2), height(px - 2, pz) - height(px + 2, pz));
    let heading = downhill();
    const mark = (x: number, z: number) => {
      if (!inside(x, z) || sea[z][x]) return;
      water[z][x] = true;
      if (river[z * size + x] < 0) river[z * size + x] = r;
    };
    /** The course on from tile `at` down the distance field's path, to the sea. */
    const seaward = (at: number) => {
      for (let next = parent[at]; next >= 0; next = parent[next]) {
        const x = next % size, z = (next - x) / size;
        course.push({ x, z });
        mark(x, z);
      }
    };
    for (let step = 0, length = 0; step < size * 8; step++, length += 0.5) {
      const bend = 1.25 * (2 * lattice(length, r * 17.3, 24, salt(22)) - 1) + 0.55 * (2 * lattice(length, r * 5.1, 7, salt(23)) - 1);
      let turn = downhill() + bend - heading;
      turn = Math.atan2(Math.sin(turn), Math.cos(turn));
      heading += 0.2 * turn;
      px += 0.5 * Math.cos(heading);
      pz += 0.5 * Math.sin(heading);
      const x = Math.floor(px), z = Math.floor(pz);
      // A walker about to leave the map follows the distance field's own path to the sea.
      if (!inside(x, z)) { seaward(last); break; }
      const at = z * size + x;
      if (at !== last) {
        // Keep the course edge-connected: a diagonal step also takes the nearer side tile.
        if (last >= 0) {
          const lx = last % size, lz = (last - lx) / size;
          if (lx !== x && lz !== z) {
            const side = Math.hypot(lx + 0.5 - px, z + 0.5 - pz) < Math.hypot(x + 0.5 - px, lz + 0.5 - pz) ? [lx, z] : [x, lz];
            course.push({ x: side[0], z: side[1] });
            mark(side[0], side[1]);
          }
        }
        course.push({ x, z });
        last = at;
      }
      if (sea[z][x]) break;
      if (river[at] >= 0 && river[at] !== r && step > 8) break;
      // Wider towards the sea: one tile at the source, three near the mouth.
      const wide = 0.5 + 1.05 * Math.min(1, Math.max(0, 1 - height(px, pz) / top)) ** 1.5;
      for (let j = Math.floor(pz - wide); j <= pz + wide; j++) for (let i = Math.floor(px - wide); i <= px + wide; i++) {
        if (Math.hypot(i + 0.5 - px, j + 0.5 - pz) <= wide || (i === x && j === z)) mark(i, j);
      }
      // A walker that stops getting nearer the sea follows the distance field's own path.
      const here = cost[at];
      if (here < best - 2) { best = here; since = 0; } else if (++since > 120) { seaward(at); break; }
    }
    return course;
  });

  // Covers. The sea is shallows; temperate land is grass with forest and meadow. Snow land is
  // snow, with packed snow and frozen ponds; its woods are conifers standing on snow. Bare
  // earth and frozen ground come last, in places tied to the water and the snow line.
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (sea[z][x]) { covers[z][x] = "shallows"; continue; }
    const woods = 0.72 * fbm(x, z, 26, salt(30)) + 0.28 * fbm(x, z, 6, salt(31)) > 0.555;
    if (!snow[z][x]) {
      if (woods) covers[z][x] = "forest";
      else if (fbm(x, z, 15, salt(32)) > 0.62) covers[z][x] = "meadow";
      continue;
    }
    covers[z][x] = "snow";
    wooded[z][x] = woods;
    const into = line[x] - z;
    if (!woods && fbm(x, z, 22, salt(34)) > 0.71 && into > 18) covers[z][x] = "ice";
    else if (fbm(x, z, 12, salt(36)) > 0.72) covers[z][x] = "packed";
  }
  // The beach: one to three tiles of sand (of frozen gravel under snow) along the sea.
  const near = (x: number, z: number, reach: number, test: (x: number, z: number) => boolean) => {
    for (let j = z - reach; j <= z + reach; j++) for (let i = x - reach; i <= x + reach; i++) if (inside(i, j) && test(i, j)) return true;
    return false;
  };
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (sea[z][x]) continue;
    const reach = 1 + Math.floor(2.99 * lattice(x, z, 9, salt(40)));
    if (near(x, z, reach, (i, j) => sea[j][i])) {
      covers[z][x] = snow[z][x] ? "frozen" : "sand";
      wooded[z][x] = false;
    }
  }
  // Under snow a river is frozen, but it runs open in fast reaches. A temperate river has a bank.
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (!water[z][x]) continue;
    covers[z][x] = snow[z][x] && fbm(x, z, 10, salt(50)) < 0.6 ? "ice" : "water";
    wooded[z][x] = false;
  }
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (water[z][x] || sea[z][x] || snow[z][x]) continue;
    if (near(x, z, 1, (i, j) => water[j][i])) covers[z][x] = "bank";
  }

  // Bare earth: gravel flats in long stretches beside the river banks, never a lone patch.
  const fromWater = steps(size, (x, z) => water[z][x], 3);
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    const cover = covers[z][x];
    if ((cover === "grass" || cover === "meadow") && fromWater[z * size + x] <= 3 && lattice(x, z, 16, salt(60)) > 0.6) {
      covers[z][x] = "earth";
    }
  }
  // Frozen ground: a thaw band just inside the snow line, broken in long reaches, and the
  // frozen banks of rivers under snow.
  const fromThaw = steps(size, (x, z) => !snow[z][x] && !sea[z][x], 4);
  const fromRiver = steps(size, (x, z) => water[z][x], 1);
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (covers[z][x] !== "snow" && covers[z][x] !== "packed") continue;
    const at = z * size + x;
    const thaw = fromThaw[at] <= 1 + 3 * lattice(x, z, 11, salt(61)) && lattice(x, z, 28, salt(62)) > 0.38;
    const bank = fromRiver[at] <= 1 && lattice(x, z, 14, salt(63)) > 0.3;
    if (thaw || bank) { covers[z][x] = "frozen"; wooded[z][x] = false; }
  }
  // Too small to read as a place: back to the land around it.
  tidy(covers, "earth", "grass", 10);
  tidy(covers, "frozen", "snow", 10);
  return { size, seed, covers, snow, wooded, rivers, coasts };
}

/** Steps (four ways) from the nearest tile passing `from`, up to `limit`; further is `limit + 1`. */
function steps(size: number, from: (x: number, z: number) => boolean, limit: number) {
  const far = new Uint8Array(size * size).fill(limit + 1);
  let ring: number[] = [];
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) if (from(x, z)) { far[z * size + x] = 0; ring.push(z * size + x); }
  for (let step = 1; step <= limit && ring.length; step++) {
    const next: number[] = [];
    for (const at of ring) {
      const x = at % size, z = (at - x) / size;
      for (const [i, j] of [[x + 1, z], [x - 1, z], [x, z + 1], [x, z - 1]]) {
        if (i < 0 || j < 0 || i >= size || j >= size || far[j * size + i] <= step) continue;
        far[j * size + i] = step;
        next.push(j * size + i);
      }
    }
    ring = next;
  }
  return far;
}

/** Areas of `cover` (four ways connected) smaller than `least` tiles become `instead`. */
function tidy(covers: string[][], cover: string, instead: string, least: number) {
  const size = covers.length, seen = new Uint8Array(size * size);
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (seen[z * size + x] || covers[z][x] !== cover) continue;
    const area = [z * size + x];
    seen[z * size + x] = 1;
    for (let k = 0; k < area.length; k++) {
      const i0 = area[k] % size, j0 = (area[k] - i0) / size;
      for (const [i, j] of [[i0 + 1, j0], [i0 - 1, j0], [i0, j0 + 1], [i0, j0 - 1]]) {
        if (i < 0 || j < 0 || i >= size || j >= size || seen[j * size + i] || covers[j][i] !== cover) continue;
        seen[j * size + i] = 1;
        area.push(j * size + i);
      }
    }
    if (area.length < least) for (const at of area) covers[Math.floor(at / size)][at % size] = instead;
  }
}
