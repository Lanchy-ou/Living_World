// Small pre-industrial towns on a generated map, assembled from the town kit: its assembled
// houses and shells of its modules (`roofPlan`/`shellPlan` of the kit page, read-only), on
// streets that reach every door. A town stands on dry, flat ground away from water.
//
// A town is laid out in its own frame, the town kit's: x east, y north, tiles from its
// origin, a tile corner of the map. Local tile (i, j) is map tile (ox + i, oz - 1 - j).
import { shellPlan, type Placement as Module } from "../town/assembly.ts";
import type { KitRow } from "../town/sets.ts";
import { generator } from "./joiner.ts";
import { Heap, fbm, type Land } from "./terrain.ts";

/** A town piece on the map: node, place in tiles (x east, y up, z south) and turn in degrees about up. */
export interface Piece { node: string; x: number; y: number; z: number; turn: number }
export interface House { kind: string; x: number; z: number; w: number; d: number; turn: number; door: { x: number; z: number } }
export interface Town {
  /** The town's origin, a tile corner of the map. */
  ox: number; oz: number;
  /** Map tiles the town spreads over: [x0, z0, x1, z1), houses, roads and all. */
  box: [number, number, number, number];
  houses: House[];
  /** The middle of the market square, where a resident may stand. */
  square: { x: number; z: number };
}
export interface Towns {
  towns: Town[];
  pieces: Piece[];
  /** Road tiles of the map: "paved" or "dirt". */
  roads: Map<number, "paved" | "dirt">;
  /** Map tiles nothing else may stand on: houses, gardens, props and roads. */
  taken: Set<number>;
  /** Covers the towns lay: earth under roads and in gardens, grass where a wood was cleared. */
  covers: Map<number, string>;
}

/** A point of a piece turned by `turn` degrees (a multiple of 90) about its origin (street.ts). */
export function turned(x: number, y: number, turn: number): [number, number] {
  switch (((turn % 360) + 360) % 360) {
    case 90: return [-y, x];
    case 180: return [-x, -y];
    case 270: return [y, -x];
    default: return [x, y];
  }
}

/** Half extents of a town around its origin, in tiles: east-west, then north-south. */
const HALF = [13, 10] as const;
const BUILDABLE = new Set(["grass", "meadow", "earth", "forest"]);
const WET = new Set(["water", "bank", "shallows", "sand", "ice"]);

/** Distance in tiles (king's moves) from every tile to the nearest wet tile. */
function dryness(land: Land) {
  const { size, covers } = land, far = new Int32Array(size * size).fill(1 << 20), queue: number[] = [];
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) if (WET.has(covers[z][x])) { far[z * size + x] = 0; queue.push(z * size + x); }
  for (let head = 0; head < queue.length; head++) {
    const at = queue[head], x = at % size, z = (at - x) / size;
    for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
      const nx = x + dx, nz = z + dz;
      if (nx < 0 || nz < 0 || nx >= size || nz >= size || far[nz * size + nx] <= far[at] + 1) continue;
      far[nz * size + nx] = far[at] + 1;
      queue.push(nz * size + nx);
    }
  }
  return far;
}

/** Town sites: on dry, flat temperate ground, near (not at) water, with a wood at the edge. */
export function townSites(land: Land, seed: number) {
  const { size, covers, snow } = land, far = dryness(land);
  const random = generator(seed ^ 0x70bb);
  const sites: { x: number; z: number; score: number }[] = [];
  for (let oz = HALF[1] + 8; oz <= size - HALF[1] - 8; oz += 3) for (let ox = HALF[0] + 8; ox <= size - HALF[0] - 8; ox += 3) {
    let ok = true, forest = 0, tiles = 0;
    for (let z = oz - HALF[1]; z < oz + HALF[1] && ok; z++) for (let x = ox - HALF[0]; x < ox + HALF[0]; x++) {
      if (snow[z][x] || !BUILDABLE.has(covers[z][x]) || far[z * size + x] < 3) { ok = false; break; }
      tiles++;
      if (covers[z][x] === "forest") forest++;
    }
    if (!ok || forest > 0.3 * tiles) continue;
    // A wood within a few tiles of the town's edge.
    let edgeWood = 0;
    for (let z = oz - HALF[1] - 4; z < oz + HALF[1] + 4; z += 2) for (let x = ox - HALF[0] - 4; x < ox + HALF[0] + 4; x += 2) {
      if (covers[z]?.[x] === "forest") edgeWood++;
    }
    const water = far[oz * size + ox];
    sites.push({ x: ox, z: oz, score: -Math.abs(water - 14) / 6 + Math.min(edgeWood, 40) / 20 + random() });
  }
  sites.sort((a, b) => b.score - a.score || a.z - b.z || a.x - b.x);
  const chosen: typeof sites = [];
  const wanted = random() < 0.7 ? 2 : 1;
  // A second town stands where a road from the first can reach it: the kit has no bridge.
  const reach = lands(land);
  for (const site of sites) {
    if (chosen.length >= wanted) break;
    if (chosen.every(other => Math.hypot(other.x - site.x, other.z - site.z) > size * 0.3
      && reach[other.z * size + other.x] === reach[site.z * size + site.x])) chosen.push(site);
  }
  return chosen;
}

/** What a road may cross, at what cost a step: dry land, never snow or water. */
const STEP: Record<string, number> = { grass: 1, meadow: 1.2, earth: 1, forest: 2.5, sand: 3 };
/** A label for every tile: tiles a road can join (four ways) share one; -1 where no road runs. */
function lands({ size, covers, snow }: Land) {
  const label = new Int32Array(size * size).fill(-1), open = (x: number, z: number) => !snow[z][x] && covers[z][x] in STEP;
  let next = 0;
  for (let z = 0; z < size; z++) for (let x = 0; x < size; x++) {
    if (label[z * size + x] >= 0 || !open(x, z)) continue;
    const queue = [z * size + x];
    label[queue[0]] = next;
    while (queue.length) {
      const at = queue.pop()!, i0 = at % size, j0 = (at - i0) / size;
      for (const [i, j] of [[i0 + 1, j0], [i0 - 1, j0], [i0, j0 + 1], [i0, j0 - 1]]) {
        if (i < 0 || j < 0 || i >= size || j >= size || label[j * size + i] >= 0 || !open(i, j)) continue;
        label[j * size + i] = next;
        queue.push(j * size + i);
      }
    }
    next++;
  }
  return label;
}

/** The houses the kit has assembled, with their footprints. */
const ASSEMBLED = ["cottage", "townhouse", "workshop", "shop"];

/**
 * The towns of a map: the sites, each town's streets, houses, gardens and props, and a dirt
 * road between two towns where one can run without crossing water.
 */
export function makeTowns(land: Land, rows: readonly KitRow[], seed: number): Towns {
  const { size, covers } = land;
  const pieces: Piece[] = [], roads = new Map<number, "paved" | "dirt">(), taken = new Set<number>();
  const laid = new Map<number, string>(), towns: Town[] = [];
  /** House footprints on the map, [x0, z0, x1, z1]: no road edge stands along a wall. */
  const walls: [number, number, number, number][] = [];
  const row = (node: string) => rows.find(candidate => candidate.node === node)!;
  const inside = (x: number, z: number) => x >= 0 && z >= 0 && x < size && z < size;

  townSites(land, seed).forEach((site, t) => {
    const random = generator(seed ^ 0x7000 ^ t * 977);
    const pick = <T>(list: readonly T[]) => list[Math.floor(random() * list.length)];
    const { x: ox, z: oz } = site;
    /** Map tile of local tile (i, j), and map point of local point (x, y). */
    const tile = (i: number, j: number) => (oz - 1 - j) * size + ox + i;
    const point = (x: number, y: number) => ({ x: ox + x, z: oz - y });
    const put = (node: string, x: number, y: number, z: number, turn: number) => {
      const at = point(x, y);
      pieces.push({ node, x: at.x, y: z, z: at.z, turn });
    };
    const local = new Map<number, "paved" | "dirt">();
    const block = (cx: number, cy: number, w: number, d: number) => walls.push([ox + cx - w / 2, oz - cy - d / 2, ox + cx + w / 2, oz - cy + d / 2]);
    const free = (i: number, j: number) => !local.has(tile(i, j)) && !taken.has(tile(i, j))
      && i >= -HALF[0] && i < HALF[0] && j >= -HALF[1] && j < HALF[1];

    // Streets: the main street, two tiles wide, east to west; a market square south of it;
    // a dirt lane north from it and another south.
    const length = 8 + Math.floor(random() * 3), square = Math.floor(random() * 7) - 5, lane = pick([-4, -1, 3, 5]);
    for (let i = -length; i < length; i++) for (const j of [-1, 0]) local.set(tile(i, j), "paved");
    for (let i = square; i < square + 5; i++) for (let j = -4; j <= -2; j++) local.set(tile(i, j), "paved");
    for (let j = 1; j <= 7; j++) local.set(tile(lane, j), "dirt");
    const south = square + 5 + 2 + Math.floor(random() * 3);
    if (south < length - 1) for (let j = -7; j <= -2; j++) local.set(tile(south, j), "dirt");

    // Houses along the street, fronts on its edges: north of it facing south (turn 0), south
    // of it facing north (turn 180), with a garden behind some north houses.
    const houses: House[] = [];
    const build = (x0: number, front: number, side: 1 | -1) => {
      const kind = random() < 0.55 ? pick(ASSEMBLED) : "shell";
      let w: number, d: number;
      if (kind === "shell") [w, d] = pick([[2, 2], [3, 2], [4, 2], [3, 3], [4, 3]]);
      else [w, d] = row("house_" + kind).footprint;
      // Turned so that its door faces the street (a kit door's way: 0 south, 90 east); a
      // quarter turn lays the footprint's depth along the street.
      const way = kind === "shell" ? 0 : row("house_" + kind).doors![0][3];
      const turn = ((side > 0 ? 0 : 180) + 360 - way) % 360, [along, deep] = turn % 180 ? [d, w] : [w, d];
      const tiles: [number, number][] = [];
      for (let i = x0; i < x0 + along; i++) for (let k = 0; k < deep; k++) tiles.push([i, side > 0 ? front + k : front - 1 - k]);
      // The whole front stands along the street, so the door opens onto it.
      if (x0 < -length || x0 + along > length || !tiles.every(([i, j]) => free(i, j))) return 0;
      const cx = x0 + along / 2, cy = front + side * deep / 2;
      let door: [number, number];
      if (kind === "shell") {
        const wall = pick(["stone", "timber"] as const), roof = pick(["thatch", "tile"] as const);
        const hip = w >= d && random() < 0.35, doorAt = w > 2 ? 1 + Math.floor(random() * (w - 2)) : Math.floor(random() * w);
        let k = 0;
        for (const [node, x, y, z, mturn] of shellPlan(rows, w, d, wall, roof, hip)) {
          let name = node;
          // The front wall's modules run west to east; one becomes the door, some windows.
          if (node === `wall_${wall}` && Math.abs(y + d / 2) < 1e-6) name = k++ === doorAt ? `wall_${wall}_door` : random() < 0.6 ? `wall_${wall}_window` : node;
          else if (node === `wall_${wall}` && random() < 0.45) name = `wall_${wall}_window`;
          const [px, py] = turned(x, y, turn);
          put(name, cx + px, cy + py, z, (mturn + turn) % 360);
        }
        door = turned(-w / 2 + doorAt + 0.5, -d / 2, turn);
      } else {
        put("house_" + kind, cx, cy, 0, turn);
        const [dx, dy] = row("house_" + kind).doors![0];
        door = turned(dx, dy, turn);
      }
      for (const [i, j] of tiles) taken.add(tile(i, j));
      block(cx, cy, along, deep);
      const at = point(cx + door[0], cy + door[1]);
      houses.push({ kind, ...point(cx, cy), w, d, turn, door: at });
      // A garden behind a north house: earth, fenced, with a gate.
      if (side > 0 && random() < 0.5) {
        const back = front + deep, long = 2;
        const garden: [number, number][] = [];
        for (let i = x0; i < x0 + along; i++) for (let j = back; j < back + long; j++) garden.push([i, j]);
        if (garden.every(([i, j]) => free(i, j))) {
          for (const [i, j] of garden) { taken.add(tile(i, j)); laid.set(tile(i, j), "earth"); }
          const gate = x0 + Math.floor(random() * along);
          for (let i = x0; i < x0 + along; i++) put(i === gate ? "fence_gate" : "fence", i + 0.5, back + long, 0, 0);
          for (let j = back; j < back + long; j++) { put("fence", x0, j + 0.5, 0, 90); put("fence", x0 + along, j + 0.5, 0, 90); }
          put("fence_post", x0, back + long, 0, 0);
          put("fence_post", x0 + along, back + long, 0, 0);
        }
      }
      return along;
    };
    for (const [front, side] of [[1, 1], [-1, -1]] as const) {
      let i = -length + Math.floor(random() * 2);
      while (i < length) {
        const built = build(i, front, side);
        i += built ? built + (random() < 0.35 ? 2 : 1) : 1;
      }
    }
    // A house or two facing the north lane, beyond the street's row.
    for (const [x0, turn] of [[lane - 3, 90], [lane + 1, 270]] as const) {
      const j0 = 5;
      const kind = pick(["cottage", "shop", "shell"]);
      const [w, d] = kind === "shell" ? [2, 2] : row("house_" + kind).footprint;
      // Turned a quarter, the house is d tiles along x and w along y.
      const tiles: [number, number][] = [];
      for (let i = 0; i < d; i++) for (let j = 0; j < w; j++) tiles.push([turn === 90 ? x0 + 3 - d + i : x0 + i, j0 + j]);
      if (!tiles.every(([i, j]) => free(i, j))) continue;
      const cx = turn === 90 ? lane - d / 2 : lane + 1 + d / 2, cy = j0 + w / 2;
      // An assembled house turns further by its door's way, so the door faces the lane (the
      // one house whose door is not in front, the shop, is square).
      const way = kind === "shell" ? 0 : row("house_" + kind).doors![0][3], piece = (turn + 360 - way) % 360;
      let door: [number, number];
      if (kind === "shell") {
        const wall = pick(["stone", "timber"] as const), roof = pick(["thatch", "tile"] as const);
        let k = 0;
        for (const [node, x, y, z, mturn] of shellPlan(rows, w, d, wall, roof, false)) {
          const name = node === `wall_${wall}` && Math.abs(y + d / 2) < 1e-6 && k++ === 0 ? `wall_${wall}_door` : node;
          const [px, py] = turned(x, y, turn);
          put(name, cx + px, cy + py, z, (mturn + turn) % 360);
        }
        door = turned(-w / 2 + 0.5, -d / 2, turn);
      } else {
        put("house_" + kind, cx, cy, 0, piece);
        const [dx, dy] = row("house_" + kind).doors![0];
        door = turned(dx, dy, piece);
      }
      for (const [i, j] of tiles) taken.add(tile(i, j));
      block(cx, cy, d, w);
      houses.push({ kind, ...point(cx, cy), w, d, turn: piece, door: point(cx + door[0], cy + door[1]) });
    }

    // The square: the well, two stalls, a bench, lamp posts where it meets the street, and
    // goods. A signpost at each end of the street.
    const sx = square + 2.5;
    put("well", square + 1.5, -2.5, 0, 0);
    const stalls: Module[] = [["stall", square + 3.5, -1.6, 0, 0], ["stall", square + 3.5, -3.5, 0, 180]];
    for (const [node, x, y, z, turn] of stalls) put(node, x, y, z, turn);
    put("bench", square + 0.4, -3.4, 0, 90);
    put("lamp_post", square - 0.35, -1.35, 0, 0);
    put("lamp_post", square + 5.35, -1.35, 0, 180);
    put("signpost", -length - 0.4, -1.4, 0, Math.round(random() * 30 - 15));
    put("signpost", length + 0.4, 1.4, 0, 180 + Math.round(random() * 30 - 15));
    put("barrels", square + 4.6, -2.55, 0, pick([0, 90, 180, 270]));
    put("crates", square + 1.5, -3.6, 0, pick([0, 90, 180, 270]));
    put("handcart", -length + 2 + random() * (2 * length - 4), -0.45, 0, pick([0, 180]) + Math.round(random() * 16 - 8));
    for (const [i, j] of [[square - 1, -2], [square + 5, -2], [-length - 1, -2], [length, 1]]) taken.add(tile(i, j));

    for (const [at, kind] of local) { roads.set(at, kind); taken.add(at); laid.set(at, "earth"); }
    // The town clears its wood.
    for (let z = oz - HALF[1]; z < oz + HALF[1]; z++) for (let x = ox - HALF[0]; x < ox + HALF[0]; x++) {
      if (covers[z][x] === "forest" && !laid.has(z * size + x)) laid.set(z * size + x, "grass");
    }
    towns.push({ ox, oz, box: [ox - HALF[0], oz - HALF[1], ox + HALF[0], oz + HALF[1]], houses, square: point(sx, -4.6) });
  });

  // A dirt road between two towns, from the end of one street to the end of the other, where
  // it can run on dry land.
  if (towns.length === 2) {
    const [a, b] = towns[0].ox < towns[1].ox ? towns : [towns[1], towns[0]];
    const ends = (town: Town, east: boolean) => {
      const street = [...roads.keys()].filter(at => {
        const x = at % size, z = (at - x) / size;
        return x >= town.box[0] && x < town.box[2] && z >= town.box[1] && z < town.box[3] && roads.get(at) === "paved" && z === town.oz - 1;
      }).map(at => at % size);
      return { x: east ? Math.max(...street) + 1 : Math.min(...street) - 1, z: town.oz - 1 };
    };
    const from = ends(a, true), to = ends(b, false);
    const path = route(land, from, to, at => taken.has(at) && !roads.has(at));
    if (path) for (const at of path) {
      if (!roads.has(at)) { roads.set(at, "dirt"); taken.add(at); laid.set(at, "earth"); }
      // A wood gives the road a verge of grass.
      const x = at % size, z = (at - x) / size;
      for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
        const nx = x + dx, nz = z + dz;
        if (inside(nx, nz) && covers[nz][nx] === "forest" && !laid.has(nz * size + nx)) laid.set(nz * size + nx, "grass");
      }
    }
  }
  // Road pieces, once every road is known: map tile (x, z) is tile (x, -1 - z) of a frame with y north.
  const inHouse = (x: number, y: number) => walls.some(([x0, z0, x1, z1]) => x > x0 - 0.01 && x < x1 + 0.01 && -y > z0 - 0.01 && -y < z1 + 0.01);
  for (const [at, kind] of roads) {
    const x = at % size, z = (at - x) / size;
    roadPieces(kind, x, -1 - z, (di, dj) => roads.has((z - dj) * size + x + di), inHouse,
      (node, px, py, pz, turn) => pieces.push({ node, x: px, y: pz, z: -py, turn }));
  }
  return { towns, pieces, roads, taken, covers: laid };
}

/**
 * The pieces of one road tile (i, j) in a frame with y north: the road, its edges where
 * `road(di, dj)` is false, and its corners where two edges meet (street.ts).
 */
function roadPieces(kind: "paved" | "dirt", i: number, j: number, road: (di: number, dj: number) => boolean,
  inHouse: (x: number, y: number) => boolean, put: (node: string, x: number, y: number, z: number, turn: number) => void) {
  const x = i + 0.5, y = j + 0.5;
  put(`road_${kind}`, x, y, 0, 0);
  for (const [di, dj, way] of [[0, -1, 0], [1, 0, 90], [0, 1, 180], [-1, 0, 270]]) {
    if (!road(di, dj) && !inHouse(x + di / 2, y + dj / 2)) put(`road_${kind}_edge`, x + di / 2, y + dj / 2, 0, way);
  }
  for (const [di, dj, way] of [[-1, -1, 0], [1, -1, 90], [1, 1, 180], [-1, 1, 270]]) {
    if (!road(di, 0) && !road(0, dj) && !inHouse(x + di / 2, y + dj / 2)) put(`road_${kind}_corner`, x + di / 2, y + dj / 2, 0, way);
  }
}

/** A road route over dry land (4-connected tiles), or undefined where water parts the two ends. */
function route(land: Land, from: { x: number; z: number }, to: { x: number; z: number }, blocked: (at: number) => boolean) {
  const { size, covers, snow } = land;
  const cost = new Float64Array(size * size).fill(Infinity), parent = new Int32Array(size * size).fill(-1);
  const heap = new Heap();
  cost[from.z * size + from.x] = 0;
  heap.push(from.z * size + from.x, 0);
  const goal = to.z * size + to.x;
  while (heap.size) {
    const [at, key] = heap.pop();
    if (at === goal) break;
    if (key > cost[at]) continue;
    const x = at % size, z = (at - x) / size;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, nz = z + dz, next = nz * size + nx;
      if (nx < 0 || nz < 0 || nx >= size || nz >= size || blocked(next) || snow[nz][nx]) continue;
      const c = STEP[covers[nz][nx]];
      if (c === undefined) continue;
      const total = key + c * (0.6 + 1.6 * fbm(nx, nz, 9, land.seed ^ 0x40ad));
      if (total < cost[next]) { cost[next] = total; parent[next] = at; heap.push(next, total); }
    }
  }
  if (!Number.isFinite(cost[goal])) return undefined;
  const path: number[] = [];
  for (let at = goal; at >= 0; at = parent[at]) path.push(at);
  return path.reverse();
}
