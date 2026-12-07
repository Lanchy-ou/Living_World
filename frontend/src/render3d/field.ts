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

export function terrainField(rows: readonly string[]) {
  const width = rows[0].length, height = rows.length;
  const tile = (x: number, z: number) => (rows[z]?.[x] ?? "~") as Symbol;
  let seed = 2166136261;
  for (const c of rows.join("\n")) seed = Math.imul(seed ^ c.charCodeAt(0), 16777619);

  function sample(x: number, z: number) {
    // Compact radial weights round the contours, including isolated and diagonal tiles.
    // A kernel vanishes one tile away, so tile centres receive pure pigment.
    const left = Math.floor(x - 0.5), top = Math.floor(z - 0.5);
    const weights = new Map<Symbol, number>();
    let total = 0;
    for (let j = top; j <= top + 1; j++) for (let i = left; i <= left + 1; i++) {
      const dx = x - i - 0.5, dz = z - j - 0.5;
      const weight = Math.max(0, 1 - dx * dx - dz * dz) ** 3;
      const symbol = tile(i, j);
      weights.set(symbol, (weights.get(symbol) ?? 0) + weight);
      total += weight;
    }
    const rgb = [0, 0, 0];
    let dominant: Symbol = "~", largest = -1;
    for (const [symbol, weight] of weights) {
      if (weight > largest) { dominant = symbol; largest = weight; }
      for (let i = 0; i < 3; i++) rgb[i] += palette[symbol][i] * weight / total;
    }
    const sea = (weights.get("~") ?? 0) / total;
    return { symbol: dominant, rgb, sea, y: -1.09 * smooth(sea) };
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
