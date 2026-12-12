import { groundSheet, relief } from "./relief.ts";
export { LEVEL_HEIGHT } from "./relief.ts";

/** The importer admits exactly these symbols. Coordinates are tile units, with +z down a row. */
// Beach, grass and woods take the landform kit's clays of sand, grass and forest floor
// (ART-05). The kit has no sea bed under resin, rock field, spring ground or damp moss, so
// those keep their own.
const pigments = {
  "~": 0xbb9d7a, ".": 0xe2c99f, ",": 0x8fa575, W: 0x64633f, "^": 0x938e95,
  S: 0x6f9580, C: 0x938e95, F: 0x8fa575, M: 0x587958,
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

export function terrainField(rows: readonly string[], elevations?: readonly (readonly number[])[]) {
  const { lift, minY, maxY, hasRelief } = relief(rows, elevations);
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

  function profile(x: number, z: number) {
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
    const shore = bank(sea);
    return { symbol, rgb, cover, sea, bank: shore, y: shore + lift(x, z, sea) };
  }

  // The same triangulation drives the mesh and the moving feet. Keep lightweight
  // consumers (e.g. a list of landmarks) independent of tessellation.
  let mesh: ReturnType<typeof groundSheet> | undefined;
  const sheet = () => mesh ??= groundSheet({ width, height, sample: profile });
  const groundY = (x: number, z: number) => sheet().groundY(x, z);
  function sample(x: number, z: number) {
    const p = profile(x, z);
    if (hasRelief) p.y = groundY(x, z);
    return p;
  }
  function normal(x: number, z: number) {
    // A centred difference over the finest grid smooths out triangle edges.
    const d = 1 / 8;
    const nx = groundY(x - d, z) - groundY(x + d, z);
    const nz = groundY(x, z - d) - groundY(x, z + d);
    const len = Math.hypot(nx, 2 * d, nz);
    return { x: nx / len, y: 2 * d / len, z: nz / len };
  }

  const landmarks: Landmark[] = [];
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
    }
  }
  return { width, height, seed, sample, sheet, groundY, normal, hasRelief, minY, maxY,
    landmarks, scatter: islandScatter(tile, width, height, seed, landmarks), land };
}

/** The kit's trees Watch draws. None has the fruit tree's light yellow-green crown. */
const trees = ["conifer_a", "conifer_b", "conifer_c", "conifer_small_a", "conifer_small_b",
  "broadleaf_a", "broadleaf_c", "broadleaf_small_b"];
const pick = (kinds: readonly string[], r: number) => kinds[Math.min(kinds.length - 1, Math.floor(r * kinds.length))];
const variants = (kind: string, letters = "abc") => [...letters].map(letter => kind + "_" + letter);
/** Nothing stands closer than this to a landmark's centre; no tree closer than `GLADE`. */
const CLEAR = 0.8, GLADE = 1.6;

/**
 * Scatter: pieces of the landform kit, placed by a seeded hash of the map alone (§4.1).
 * Woods carry trees with low undergrowth, rock fields boulders and stones, grass tall
 * grass and flowers with bushes at the woods' edge, damp moss close-set long grass, and
 * beach a few stones, with reeds only on beach that touches the sea. Nothing on the island
 * is fallen wood. A landmark tile stays empty, and a glade round each
 * landmark keeps trees from hiding it.
 */
function islandScatter(tile: (x: number, z: number) => Symbol, width: number, height: number, seed: number,
  landmarks: readonly Landmark[]) {
  const scatter: Scatter[] = [];
  const near = (x: number, z: number, reach: number) =>
    landmarks.some(({centre}) => Math.hypot(centre.x - x, centre.z - z) < reach);
  const around = (x: number, z: number, symbol: Symbol, sides = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) =>
    sides.filter(([dx, dz]) => tile(x + dx, z + dz) === symbol).length;
  for (let z = 0; z < height; z++) for (let x = 0; x < width; x++) {
    const symbol = tile(x, z);
    if (symbol === "~" || symbol === "S" || symbol === "C" || symbol === "F") continue;
    // Salts are spread over the whole word: neighbouring small salts gave correlated draws.
    const rand = (salt: number) => noise(x, z, seed ^ Math.imul(salt, 0x9e3779b9));
    // Up to two pieces a tile: the first in a seeded spot, the second across the tile from it.
    const turn = rand(8) * Math.PI * 2, reach = 0.12 + 0.12 * rand(9);
    const spots = [[Math.cos(turn) * reach, Math.sin(turn) * reach],
      [-Math.cos(turn) * 0.3 + (rand(10) - 0.5) * 0.12, -Math.sin(turn) * 0.3 + (rand(11) - 0.5) * 0.12]];
    const put = (slot: number, kind: string, size: number) => {
      const px = x + 0.5 + spots[slot][0], pz = z + 0.5 + spots[slot][1];
      if (near(px, pz, CLEAR)) return;
      scatter.push({ kind, x: px, z: pz, angle: rand(6 + 20 * slot) * Math.PI * 2,
        scale: size * (0.9 + rand(7 + 20 * slot) * 0.2) });
    };
    if (symbol === "W") {
      // A tree on nearly every tile, larger than the kit's own, so that the crowns close
      // into one canopy from the Island stop. Size costs no triangles; a second tree would.
      const tree = rand(1) < 0.97 && !near(x + 0.5 + spots[0][0], z + 0.5 + spots[0][1], GLADE);
      if (tree) {
        // Broad crowns grow most; the kit's conifers are already tall.
        const kind = pick(trees, rand(2));
        put(0, kind, kind.startsWith("conifer") ? 1.15 : 1.35);
      }
      // Undergrowth where no crown covers it: in the glades and the odd treeless tile.
      if (!tree && rand(3) < 0.8) {
        // Undergrowth: low pieces only. No fallen wood: it could be read as deadwood, a
        // resource (owner, 2026-12-10).
        const r = rand(4);
        put(0, r < 0.6 ? pick(variants("bush", "ab"), r / 0.6) : pick(variants("tallgrass"), rand(5)), 1);
      }
    } else if (symbol === "M") {
      // Damp moss is long grass, close-set: four clumps a tile.
      for (const [i, [dx, dz]] of [[-1, -1], [1, -1], [-1, 1], [1, 1]].entries()) {
        const px = x + 0.5 + dx * 0.22 + (rand(30 + i) - 0.5) * 0.12, pz = z + 0.5 + dz * 0.22 + (rand(34 + i) - 0.5) * 0.12;
        if (rand(38 + i) < 0.9 && !near(px, pz, CLEAR)) scatter.push({ kind: pick(variants("tallgrass"), rand(42 + i)),
          x: px, z: pz, angle: rand(46 + i) * Math.PI * 2, scale: 1.05 + rand(50 + i) * 0.2 });
      }
    } else if (symbol === "^") {
      if (rand(1) < 0.7) put(0, rand(2) < 0.45 ? pick(variants("boulder"), rand(3)) : pick(variants("rocks"), rand(3)), 1);
      if (rand(4) < 0.3) put(1, pick(variants("rocks"), rand(5)), 0.9);
    } else if (symbol === ",") {
      if (around(x, z, "W") && rand(1) < 0.14) put(0, pick(variants("bush", "ab"), rand(2)), 0.85);
      else if (rand(1) < 0.13) {
        const r = rand(2);
        // Flowers are a fifth: the kit's flower patch keeps about 700 triangles at Mid.
        put(0, r < 0.8 ? pick(variants("tallgrass"), r / 0.8) : pick(variants("flowers"), (r - 0.8) / 0.2), 1);
      }
    } else if (symbol === ".") {
      const sea = around(x, z, "~", [[1, 0], [-1, 0], [0, 1], [0, -1]]);
      if (sea && rand(1) < 0.1) put(0, pick(variants("reeds"), rand(2)), 1);
      else if (rand(1) < 0.035) put(0, pick(variants("rocks"), rand(2)), 0.8);
    }
  }
  return scatter;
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
