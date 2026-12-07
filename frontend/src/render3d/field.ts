/** The importer admits exactly these symbols. Coordinates are tile units, with +z down a row. */
const pigments = {
  "~": 0xbb9d7a, ".": 0xe8cfa6, ",": 0x8fa575, W: 0x4f6551, "^": 0x9a938d,
  S: 0x6f9580, C: 0x9a938d, F: 0x8fa575, M: 0x587958,
};
export type Symbol = keyof typeof pigments;
export type Point = { x: number; z: number };
export const YAW = 28 * Math.PI / 180;

export function noise(x: number, z: number, seed: number) {
  let n = seed ^ Math.imul(x, 374761393) ^ Math.imul(z, 668265263);
  n = Math.imul(n ^ n >>> 13, 1274126177);
  return ((n ^ n >>> 16) >>> 0) / 4294967296;
}

function smooth(t: number) {
  return t * t * (3 - 2 * t);
}

const linear = (n: number) => n <= 0.04045 ? n / 12.92 : ((n + 0.055) / 1.055) ** 2.4;
const palette = Object.fromEntries(Object.entries(pigments).map(([key, hex]) => [
  key, [16, 8, 0].map(shift => linear(((hex >> shift) & 255) / 255)),
])) as Record<Symbol, number[]>;

/** Ground covers that are drawn differently. The cave floor is rock and an orchard tile is grass. */
export const covers = ["~", ".", ",", "W", "^", "S", "M"] as const;
const coverOf: Record<Symbol, number> = { "~": 0, ".": 1, ",": 2, W: 3, "^": 4, S: 5, M: 6, C: 4, F: 2 };
/** Linear pigment of each cover, in the order of `covers`. */
export const coverPigments = covers.map(symbol => palette[symbol]);

/** The sea share a land tile centre may keep; a sea tile centre keeps at least 1 - SHORE. */
const SHORE = 0.3;
/** The rolled bank: level ground, a rounded shoulder, then the bed under the water. */
export const bank = (sea: number) => -1.09 * smooth(Math.min(1, Math.max(0, (sea - 0.32) / 0.36)));

export function terrainField(rows: readonly string[]) {
  const width = rows[0].length, height = rows.length;
  const tile = (x: number, z: number) => (rows[z]?.[x] ?? "~") as Symbol;
  let seed = 2166136261;
  for (const c of rows.join("\n")) seed = Math.imul(seed ^ c.charCodeAt(0), 16777619);

  // A broad kernel over 4 x 4 tiles draws straight diagonals and round bays in place of
  // tile steps. It returns the sea share and the shares of the land covers among themselves.
  function broad(x: number, z: number) {
    const land = new Array<number>(covers.length).fill(0);
    const left = Math.floor(x - 0.5) - 1, top = Math.floor(z - 0.5) - 1;
    let total = 0, sea = 0;
    for (let j = top; j < top + 4; j++) for (let i = left; i < left + 4; i++) {
      const dx = x - i - 0.5, dz = z - j - 0.5;
      const weight = Math.max(0, 1 - (dx * dx + dz * dz) / 4) ** 3;
      const cover = coverOf[tile(i, j)];
      if (cover) land[cover] += weight; else sea += weight;
      total += weight;
    }
    const dry = total - sea;
    return { sea: sea / total, land: dry ? land.map(value => value / dry) : land };
  }
  // The kernel alone would wash out a tile's own class, so each tile keeps a correction that
  // vanishes one tile away. On land it restores the tile's own cover at the tile centre. For
  // the sea share it moves the centre only as far as the bank needs (level ground at a land
  // centre, the full bed at a sea centre), which leaves straight and diagonal coasts alone.
  const corrections = new Map<number, { sea: number; land?: number[] }>();
  function correction(i: number, j: number) {
    const key = (j + 2) * (width + 4) + i + 2;
    let value = corrections.get(key);
    if (!value) {
      const own = coverOf[tile(i, j)], centre = broad(i + 0.5, j + 0.5);
      value = own
        ? { sea: Math.min(0, SHORE - centre.sea), land: centre.land.map((share, cover) => (cover === own ? 1 : 0) - share) }
        : { sea: Math.max(0, 1 - SHORE - centre.sea) };
      corrections.set(key, value);
    }
    return value;
  }
  // Slow lattice noise bends the contours like a hand-cut edge. The bend is zero at tile centres.
  function drift(x: number, z: number, salt: number) {
    const u = x / 2.3, v = z / 2.3, i = Math.floor(u), j = Math.floor(v);
    const fu = smooth(u - i), fv = smooth(v - j);
    const at = (a: number, b: number) => noise(a, b, seed ^ salt) - 0.5;
    return (at(i, j) * (1 - fu) + at(i + 1, j) * fu) * (1 - fv) + (at(i, j + 1) * (1 - fu) + at(i + 1, j + 1) * fu) * fv;
  }

  function sample(x: number, z: number) {
    const loose = (Math.cos(Math.PI * x) ** 2 + Math.cos(Math.PI * z) ** 2) / 2;
    const bx = x + 0.55 * loose * drift(x, z, 11), bz = z + 0.55 * loose * drift(x, z, 12);
    const { sea: wide, land } = broad(bx, bz);
    let sea = wide;
    const left = Math.floor(bx - 0.5), top = Math.floor(bz - 0.5);
    for (let j = top; j <= top + 1; j++) for (let i = left; i <= left + 1; i++) {
      const dx = bx - i - 0.5, dz = bz - j - 0.5;
      const near = Math.max(0, 1 - dx * dx - dz * dz) ** 3;
      if (!near) continue;
      const fix = correction(i, j);
      sea += near * fix.sea;
      fix.land?.forEach((value, index) => { land[index] += near * value; });
    }
    sea = Math.min(1, Math.max(0, sea));
    let dry = 0;
    for (let c = 1; c < land.length; c++) dry += land[c] = Math.max(0, land[c]);
    const cover = land.map(share => dry ? share / dry * (1 - sea) : 0);
    cover[0] = sea;
    const rgb = [0, 0, 0];
    let dominant = 0;
    for (let c = 0; c < cover.length; c++) {
      if (cover[c] > cover[dominant]) dominant = c;
      for (let i = 0; i < 3; i++) rgb[i] += coverPigments[c][i] * cover[c];
    }
    // The tile's own symbol where its cover leads (so a cave or orchard tile names itself).
    const here = tile(Math.floor(x), Math.floor(z));
    const symbol: Symbol = coverOf[here] === dominant ? here : covers[dominant];
    return { symbol, rgb, cover, sea, y: bank(sea) };
  }

  const landmarks: Landmark[] = [];
  const scatter: Scatter[] = [];
  const land: Point[] = [];
  for (let z = 0; z < height; z++) for (let x = 0; x < width; x++) {
    const symbol = tile(x, z);
    if (symbol === "~") continue;
    const centre = { x: x + 0.5, z: z + 0.5 };
    land.push(centre);
    if (symbol === "S" || symbol === "C" || symbol === "F") {
      const stand = { x: centre.x + Math.tan(YAW) * 0.5, z: centre.z + 0.5 };
      landmarks.push({ symbol, tile: { x, z }, centre, stand,
        sleeperLine: [{ x: x + 0.04, z: stand.z }, { x: x + 0.96, z: stand.z }] });
      continue;
    }
    const rand = (salt: number) => noise(x, z, seed ^ salt);
    let kind: string | undefined;
    if (symbol === "W" && rand(1) < 0.92) {
      kind = ["tree_round_a", "tree_pine_a", "tree_pine_b"][Math.floor(rand(2) * 3)];
    } else if (symbol === "^" && rand(1) < 0.68) {
      kind = ["rock_a", "rock_b", "rock_c", "pebble"][Math.floor(rand(2) * 4)];
    } else if (symbol === "," && rand(1) < 0.20) {
      kind = rand(2) < 0.8 ? "tuft" : rand(3) < 0.5 ? "tuft_flower_w" : "tuft_flower_y";
    } else if (symbol === "M" && rand(1) < 0.76) {
      kind = "moss_clump";
    } else if (symbol === "." && rand(1) < 0.085) {
      kind = rand(2) < 0.35 ? "coast_wood" : "coast_shell";
    }
    if (kind) scatter.push({ kind, x: centre.x + (rand(4) - 0.5) * 0.46,
      z: centre.z + (rand(5) - 0.5) * 0.46, angle: rand(6) * Math.PI * 2, scale: 0.9 + rand(7) * 0.25 });
  }
  return { width, height, seed, sample, landmarks, scatter, land };
}

export interface Landmark {
  symbol: "F" | "S" | "C";
  tile: Point;
  centre: Point;
  stand: Point;
  sleeperLine: [Point, Point];
}
export interface Scatter extends Point { kind: string; angle: number; scale: number }
export type TerrainField = ReturnType<typeof terrainField>;
