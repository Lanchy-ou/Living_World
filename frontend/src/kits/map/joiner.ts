// Joiner pieces: ground pieces for the tile corners the landform kit has no piece for (three
// or four covers at one corner, or two covers the kit lists no edge for). They are built
// here, at run time, by the kit's own rule (its Blender family's `ground.py`), so they meet
// the kit's pieces without a seam:
//
// - A piece is a square sheet one tile wide, centred on a tile corner, of n x n cells
//   (14, 7 and 3 at Close, Mid and Map, as the kit's sheets).
// - Along a border it shows only the plain clay of a cover, or the straight fade between the
//   border's two corners: the share of the second cover runs linearly along the border and
//   is sharpened by the pair's seam (pigment and glaze) and slope (level). Everything else
//   is pressed in under a window that is zero, and flat, on the border.
// - Normals come from the height field, so two pieces share border normals as well.
//
// Two covers use the kit's edge rule as it is, with its quarter circles, straight cuts and
// slants; a pair the kit does not list takes `UNLISTED`. Three or four covers generalise it:
// each cover's share is the kit's blend of its own corners against the rest, and each pair
// of covers is sharpened by its own seam. On a border only two covers have a share, and the
// result is exactly the kit's fade for that pair. Pure data, no drawing: tests read it.

/** The plain clay of a cover, as the landform kit's catalogue lists it under `covers`. */
export interface CoverClay { cover: string; pigment: string; level: number; glaze: number }

/** Cells along a side at each stop, as the kit's ground sheets (ground.py `RESOLUTION`). */
export const CELLS = { Close: 14, Mid: 7, Map: 3 } as const;
export type Detail = keyof typeof CELLS;

/**
 * How a pair meets: half width of the pigment seam, half width of the slope, and the
 * wobble of the seam, in tiles. The kit's pairs are ground.py's `MEETING`, repeated here
 * (the catalogue does not carry them); a test reads the kit's borders and checks that a
 * joiner draws them point for point.
 */
export const MEETING: Record<string, [seam: number, slope: number, wobble: number]> = {
  "grass|meadow": [0.2, 0.3, 0.2], "grass|forest": [0.12, 0.25, 0.2], "grass|earth": [0.07, 0.2, 0.18],
  "grass|bank": [0.07, 0.32, 0.16], "bank|water": [0.05, 0.3, 0.14], "grass|sand": [0.08, 0.25, 0.18],
  "sand|shallows": [0.09, 0.35, 0.16], "snow|packed": [0.1, 0.25, 0.16], "snow|ice": [0.05, 0.3, 0.15],
  "snow|frozen": [0.12, 0.25, 0.2], "grass|snow": [0.1, 0.28, 0.22], "snow|water": [0.05, 0.3, 0.14],
};
/** How a pair the kit does not list meets: a firm seam, the kit's middle values. */
export const UNLISTED: [number, number, number] = [0.08, 0.28, 0.16];
/** The pair's key and its meeting, whichever order the covers come in. */
export function meeting(a: string, b: string): { key: string; first: string; second: string; listed: boolean;
  seam: number; slope: number; wobble: number } {
  for (const [first, second] of [[a, b], [b, a]]) {
    const listed = MEETING[`${first}|${second}`];
    if (listed) return { key: `${first}|${second}`, first, second, listed: true, seam: listed[0], slope: listed[1], wobble: listed[2] };
  }
  const [first, second] = a < b ? [a, b] : [b, a];
  return { key: `${first}|${second}`, first, second, listed: false, seam: UNLISTED[0], slope: UNLISTED[1], wobble: UNLISTED[2] };
}

const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
/** sRGB hex to linear RGB, as the kit's `tone`. */
export function linear(hex: string): [number, number, number] {
  const h = hex.replace("#", "");
  return [0, 2, 4].map(i => {
    const v = parseInt(h.slice(i, i + 2), 16) / 255;
    return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  }) as [number, number, number];
}
type RGB = [number, number, number];
const mix = (a: RGB, b: RGB, t: number): RGB => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

/** One in the middle of a piece; zero, with zero slope, on its border (x, z in -0.5..0.5). */
const window = (x: number, z: number) => (Math.cos(Math.PI * x) * Math.cos(Math.PI * z)) ** 2;

/** A small seeded generator (mulberry32). */
export function generator(seed: number) {
  let state = seed >>> 0;
  return () => {
    state = state + 0x6D2B79F5 >>> 0;
    let t = Math.imul(state ^ state >>> 15, 1 | state);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
/** A string's seed (FNV-1a). */
export function hashString(text: string) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  return h >>> 0;
}

/** Kneaded variation in about -1..1: a few free waves, under the window (ground.py `Detail`). */
function detail(seed: string, count = 5, reach = 2.4) {
  const random = generator(hashString(seed));
  const terms = Array.from({ length: count }, () => [(random() * 2 - 1) * reach, (random() * 2 - 1) * reach, random() * 2 * Math.PI]);
  const scale = 1.5 / Math.sqrt(count);
  const raw = (x: number, z: number) => scale * terms.reduce((sum, [kx, kz, p]) => sum + Math.cos(2 * Math.PI * (kx * x + kz * z) + p), 0);
  return (x: number, z: number) => window(x, z) * raw(x, z);
}

/** A cover's kneaded pigments (ground.py's looks): towards `low` and `high`, and how far. */
const KNEAD: Record<string, [low: string, high: string, share: number, rise: number]> = {
  grass: ["7C9963", "A7B47D", 0.6, 0.004], meadow: ["A6AE5C", "CCCB7E", 0.6, 0.004], forest: ["596F40", "83683F", 0.7, 0.006],
  earth: ["84684E", "B1926F", 0.6, 0.005], bank: ["66594A", "8D7C62", 0.6, 0.003], water: ["2C7684", "469BA5", 0.6, 0],
  shallows: ["50AFB0", "8ED4C8", 0.6, 0], sand: ["D6BC92", "ECD7B0", 0.6, 0.003], snow: ["D2DDEA", "F7F8F8", 0.8, 0.013],
  packed: ["8F9495", "BBBFC0", 0.6, 0.003], ice: ["98C1D2", "C6E1EA", 0.6, 0], frozen: ["787061", "978E7B", 0.6, 0.004],
};
interface Look { (x: number, z: number): { h: number; color: RGB; glaze: number } }
/** A cover's look on one joiner: its plain clay, kneaded under the window. */
function coverLook(clay: CoverClay, seed: string): Look {
  const base = linear(clay.pigment), [low, high, share, rise] = KNEAD[clay.cover] ?? ["000000", "FFFFFF", 0, 0];
  const lo = linear(low), hi = linear(high), a = detail(seed + ":a"), b = detail(seed + ":b");
  return (x, z) => {
    const value = a(x, z);
    const color = mix(mix(base, lo, share * smooth(0.05, 0.9, -value)), hi, share * smooth(0.05, 0.9, value));
    return { h: clay.level + rise * b(x, z), color, glaze: clay.glaze };
  };
}

/** The corners NW, NE, SE, SW as (u, v): u runs west to east and v north to south. */
const PLACES = [[0, 0], [1, 0], [1, 1], [0, 1]] as const;
const DIAGONAL = Math.SQRT2;

/** The share of an odd corner cut off from the other three, and its lean (ground.py `cut`). */
function cut(u: number, v: number, corner: number, slant: number): [number, number] {
  const [cu, cv] = PLACES[corner], [bu, bv] = PLACES[(corner + 3) % 4], [au, av] = PLACES[(corner + 1) % 4];
  const p = (u - cu) * (bu - cu) + (v - cv) * (bv - cv);
  const q = (u - cu) * (au - cu) + (v - cv) * (av - cv);
  const before = slant >> ((corner + 3) % 4) & 1, after = slant >> corner & 1;
  const turn = smooth(0, 1, Math.atan2(q, p) / (Math.PI / 2));
  const lean = before * (1 - turn) + after * turn;
  const circle = 1 - Math.hypot(p, q), plane = 1 - (p + q);
  return [circle + (plane - circle) * lean, lean];
}

/** Share of the corners in `held` (NW, NE, SE, SW as 0 or 1) at (u, v), and the lean (ground.py `blend`). */
function blend(u: number, v: number, held: readonly number[], slant = 0): [number, number] {
  const count = held.reduce((a, b) => a + b, 0);
  if (count === 0) return [0, 0];
  if (count === 4) return [1, 0];
  if (count === 1) return cut(u, v, held.indexOf(1), slant);
  if (count === 3) {
    const [share, lean] = cut(u, v, held.indexOf(0), slant);
    return [1 - share, lean];
  }
  if (held[0] === held[2]) {
    let sum = 0;
    PLACES.forEach(([cu, cv], k) => { if (held[k]) sum += Math.max(0, 1 - Math.hypot(u - cu, v - cv)); });
    return [Math.min(1, sum), 0];
  }
  const [nw, ne, se, sw] = held;
  return [nw * (1 - u) * (1 - v) + ne * u * (1 - v) + se * u * v + sw * (1 - u) * v, 0];
}

/** What a sheet point shows. */
export interface Point { h: number; color: RGB; glaze: number }

/**
 * The look of the piece whose corners (NW, NE, SE, SW) hold `corners`, on a sheet of
 * `cells` cells a side; `slant` as the kit's (only for two covers). (x, z) in -0.5..0.5,
 * x east and z south.
 */
export function joinerLook(corners: readonly string[], slant: number, cells: number, clays: ReadonlyMap<string, CoverClay>,
  key = corners.join(",")): (x: number, z: number) => Point {
  const kinds = [...new Set(corners)];
  const looks = new Map(kinds.map(cover => [cover, coverLook(clays.get(cover)!, `${key}:${cover}`)]));
  if (kinds.length === 1) return (x, z) => looks.get(kinds[0])!(x, z);
  if (kinds.length === 2) {
    // The kit's edge rule (ground.py `edge`), for any pair.
    const pair = meeting(kinds[0], kinds[1]);
    const seam = Math.max(pair.seam, 1 / cells), slope = Math.max(pair.slope, 1.4 / cells);
    const held = corners.map(cover => cover === pair.second ? 1 : 0);
    const bend = detail(`${key}:seam`, 4, 1.7), a = looks.get(pair.first)!, b = looks.get(pair.second)!;
    return (x, z) => {
      const [share, lean] = blend(x + 0.5, z + 0.5, held, slant);
      let t = clamp01(share);
      t += pair.wobble * Math.max(-1, Math.min(1, bend(x, z))) * (4 * t * (1 - t)) ** 2;
      const wide = 1 + (DIAGONAL - 1) * lean;
      const w = smooth(0.5 - Math.min(0.5, seam * wide), 0.5 + Math.min(0.5, seam * wide), t);
      const rise = smooth(0.5 - Math.min(0.5, slope * wide), 0.5 + Math.min(0.5, slope * wide), t);
      const pa = a(x, z), pb = b(x, z);
      const groove = Math.max(0, 1 - Math.abs(2 * w - 1)) ** 3;
      const color = mix(pa.color, pb.color, w).map(c => c * (1 - 0.08 * groove)) as RGB;
      const matte = Math.abs(pb.h - pa.h) > 0.01 ? 1 - 4 * rise * (1 - rise) : 1;
      return { h: pa.h + (pb.h - pa.h) * rise - 0.002 * groove, color, glaze: (pa.glaze + (pb.glaze - pa.glaze) * w) * matte };
    };
  }
  // Three or four covers: each cover's own blend against the rest, each pair sharpened by its seam.
  const held = kinds.map(cover => corners.map(other => other === cover ? 1 : 0));
  const pairs = kinds.map((a, i) => kinds.map((b, j) => {
    if (i === j) return undefined;
    const pair = meeting(a, b), plain = (cover: string) => clays.get(cover)!.level;
    return { seam: Math.max(pair.seam, 1 / cells), slope: Math.max(pair.slope, 1.4 / cells),
      stepped: Math.abs(plain(a) - plain(b)) > 0.01 };
  }));
  const ordered = kinds.map(cover => looks.get(cover)!);
  return (x, z) => {
    const u = x + 0.5, v = z + 0.5;
    const share = held.map(h => clamp01(blend(u, v, h)[0]));
    const sharpen = (width: (i: number, j: number) => number) => {
      const out = share.map((s, i) => share.reduce((product, t, j) => {
        if (i === j) return product;
        const r = s + t > 0 ? s / (s + t) : 0.5, half = Math.min(0.5, width(i, j));
        return product * smooth(0.5 - half, 0.5 + half, r);
      }, 1));
      const total = out.reduce((a, b) => a + b, 0);
      return out.map(value => value / total);
    };
    const w = sharpen((i, j) => pairs[i][j]!.seam), rise = sharpen((i, j) => pairs[i][j]!.slope);
    let groove = 0, steps = 0;
    for (let i = 0; i < kinds.length; i++) for (let j = i + 1; j < kinds.length; j++) {
      groove = Math.max(groove, (2 * Math.min(w[i], w[j])) ** 3);
      if (pairs[i][j]!.stepped) steps += rise[i] * rise[j];
    }
    const points = ordered.map(look => look(x, z));
    const color: RGB = [0, 0, 0];
    let h = 0, glaze = 0;
    points.forEach((point, i) => {
      for (let c = 0; c < 3; c++) color[c] += w[i] * point.color[c];
      h += rise[i] * point.h;
      glaze += w[i] * point.glaze;
    });
    return { h: h - 0.002 * groove, color: color.map(c => c * (1 - 0.08 * groove)) as RGB,
      glaze: glaze * Math.max(0, 1 - 4 * steps) };
  };
}

/** A joiner's sheet: (n + 1)^2 points (rows north to south), normals, pigments, glaze and faces. */
export interface Sheet { positions: Float32Array; normals: Float32Array; colors: Float32Array; glaze: Float32Array; index: Uint16Array }

/** The sheet of a look on n x n cells, cut as the kit cuts its cells (ground.py `sheet`). */
export function sheetOf(look: (x: number, z: number) => Point, n: number): Sheet {
  const count = (n + 1) * (n + 1);
  const positions = new Float32Array(3 * count), normals = new Float32Array(3 * count);
  const colors = new Float32Array(3 * count), glaze = new Float32Array(count);
  const e = 0.004;
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) {
    const k = j * (n + 1) + i, x = -0.5 + i / n, z = -0.5 + j / n;
    const point = look(x, z);
    positions.set([x, point.h, z], 3 * k);
    colors.set(point.color, 3 * k);
    glaze[k] = point.glaze;
    const dx = (look(x + e, z).h - look(x - e, z).h) / (2 * e), dz = (look(x, z + e).h - look(x, z - e).h) / (2 * e);
    const length = Math.hypot(dx, 1, dz);
    normals.set([-dx / length, 1 / length, -dz / length], 3 * k);
  }
  const apart = (p: number, q: number) => (40 * (positions[3 * p + 1] - positions[3 * q + 1])) ** 2 + (glaze[p] - glaze[q]) ** 2
    + (colors[3 * p] - colors[3 * q]) ** 2 + (colors[3 * p + 1] - colors[3 * q + 1]) ** 2 + (colors[3 * p + 2] - colors[3 * q + 2]) ** 2;
  const index: number[] = [];
  // Rows run north to south here, the kit's run south to north, so its "falling" diagonal
  // (from its row's first point to the next row's second) is this sheet's (a + n + 1, a + 1).
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = a + n + 2;
    const falling = apart(c, b), rising = apart(a, d);
    const along = Math.max(falling, rising) > 4e-3 && Math.min(falling, rising) < 0.25 * Math.max(falling, rising);
    // Faces wind counter-clockwise seen from above (+y).
    if (along ? falling < rising : (i + (n - 1 - j)) % 2) index.push(c, d, b, c, b, a);
    else index.push(a, c, d, a, d, b);
  }
  return { positions, normals, colors, glaze, index: Uint16Array.from(index) };
}
