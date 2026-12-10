// The village scene: 16 x 12 tiles laid out from both kits by a seed; the same seed gives the
// same village. Axes are the catalogue's: x east, y north (away from the camera), z up; turns
// in degrees. The camera looks from the south-east, so tall things stand north and west.
import type { Kits, VillageRow } from "./rows.ts";
import { type Board, type KitSet, type Placed, type Standing, NAMES, atDoor, crossingX, deckAt } from "./sets.ts";

/** The scene's size in tiles: x from -WIDTH / 2, y from -DEPTH / 2. */
export const WIDTH = 16, DEPTH = 12;
/** How far the river runs north and south of the scene's middle: past any field it stands on. */
const RUN = 40;

/** mulberry32: a small seeded generator, enough to shuffle a village. */
function generator(seed: number) {
  let state = seed >>> 0;
  return () => {
    state = state + 0x6D2B79F5 >>> 0;
    let t = Math.imul(state ^ state >>> 15, 1 | state);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

/** A point of a piece turned by `turn` degrees (a multiple of 90) about its origin. */
function turned(x: number, y: number, turn: number): [number, number] {
  switch (((turn % 360) + 360) % 360) {
    case 90: return [-y, x];
    case 180: return [-x, -y];
    case 270: return [y, -x];
    default: return [x, y];
  }
}

const SIDES = [[0, -1, 0], [1, 0, 90], [0, 1, 180], [-1, 0, 270]] as const;
const CORNERS = [[-1, -1, 0], [1, -1, 90], [1, 1, 180], [-1, 1, 270]] as const;

/**
 * The village: a river two tiles wide runs north through it and narrows to one tile at its
 * north end. The stone bridge and the footbridge cross it where it is wide, the ford where it
 * is narrow. West of it a paved square holds the market hall, the market pieces and the inn
 * on its north side, beside the watermill, whose wheel turns in a bay of the river. East of
 * it stand the smithy and the barn, the carpenter's shed south of them; round 1's houses
 * stand along the north edge and west of the square.
 */
export function villageScene(kits: Kits, seed: number): Board {
  const random = generator(seed);
  const pick = <T>(list: readonly T[]) => list[Math.floor(random() * list.length)];
  const shuffle = <T>(list: readonly T[]) => {
    const out = [...list];
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(random() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  };
  const village = (node: string) => kits.village.find(row => row.node === node)!;
  const pieces: Placed[] = [], residents: Standing[] = [];
  const names = shuffle(NAMES);

  // The river: water tiles [x0, y0, x1, y1), and the mill's bay.
  // It runs on past the scene's edges to the sea round the kit page's field.
  const water: Board["water"] = [[1, -RUN, 3, 3], [2, 3, 3, RUN], [0, 1, 1, 3]];

  // Buildings: [kit, name, x, y, turn], each on whole tiles. The two round 1 houses of 3 x 2
  // tiles change places with the seed.
  const [northWest, north] = shuffle(["house_townhouse", "house_cottage"]);
  const lots: [Placed["kit"], string, number, number, number][] = [
    ["village", "house_inn", -5, 2, 0], ["village", "house_mill", -1, 2, 0],
    ["village", "house_market_hall", -5.5, -2, 0], ["village", "house_smithy", 6, -1, 0],
    ["village", "house_barn", 6, 3.5, 0], ["village", "house_carpenter", 6, -5, 0],
    ["town", northWest, -6.5, 5, 0], ["town", north, -2.5, 5, 0], ["town", "house_shop", -7, -5, 0],
  ];
  const doors: { x: number; y: number; z: number; turn: number }[] = [];
  const blocks: [number, number, number, number][] = [];
  for (const [kit, node, x, y, turn] of lots) {
    const row = (kit === "town" ? kits.town : kits.village).find(candidate => candidate.node === node)!;
    pieces.push({ kit, node, x, y, z: 0, turn });
    const [w, d] = turn % 180 ? [row.footprint[1], row.footprint[0]] : row.footprint;
    blocks.push([x - w / 2, y - d / 2, x + w / 2, y + d / 2]);
    for (const [dx, dy, dz, way] of row.doors!) {
      const [px, py] = turned(dx, dy, turn);
      doors.push({ x: x + px, y: y + py, z: dz, turn: (way + turn) % 360 });
    }
  }

  // The crossings, each with its water between whole tile edges.
  const stone = village("crossing_stone_s2"), timber = village("crossing_timber_s2"), ford = village("ford");
  const crossings: [VillageRow, number, number][] = [[stone, 2 + crossingX(2), 0.5], [timber, 2 + crossingX(2), -2.5],
    [ford, 2 + crossingX(1), 5.5]];
  for (const [row, x, y] of crossings) pieces.push({ kit: "village", node: row.node, x, y, z: 0, turn: 0 });

  // Roads, by tile: the paved square and dirt paths from the crossings' landings. No road
  // lies on the river's bank, which is lower than the grass.
  const roads = new Map<string, "paved" | "dirt">();
  const key = (i: number, j: number) => `${i},${j}`;
  const wet = (i: number, j: number) => water.some(([x0, y0, x1, y1]) => i >= x0 && i < x1 && j >= y0 && j < y1);
  const bank = (i: number, j: number) => [-1, 0, 1].some(di => [-1, 0, 1].some(dj => wet(i + di, j + dj)));
  const inHouse = (x: number, y: number) => blocks.some(([x0, y0, x1, y1]) => x > x0 - 0.01 && x < x1 + 0.01 && y > y0 - 0.01 && y < y1 + 0.01);
  const road = (i: number, j: number, kind: "paved" | "dirt") => {
    if (!bank(i, j) && !inHouse(i + 0.5, j + 0.5)) roads.set(key(i, j), kind);
  };
  for (let i = -7; i < 0; i++) for (let j = -3; j < 1; j++) road(i, j, "paved");
  for (let i = 4; i < 8; i++) for (const j of [-3, 0]) road(i, j, "dirt");
  for (const j of [4, 5]) road(0, j, "dirt");
  const inside = (i: number, j: number) => i >= -WIDTH / 2 && i < WIDTH / 2 && j >= -DEPTH / 2 && j < DEPTH / 2;
  for (const [name, kind] of roads) {
    const [i, j] = name.split(",").map(Number), x = i + 0.5, y = j + 0.5;
    pieces.push({ kit: "town", node: `road_${kind}`, x, y, z: 0, turn: kind === "dirt" && i === 0 ? 90 : 0 });
    const open = (di: number, dj: number) => !roads.has(key(i + di, j + dj)) && inside(i + di, j + dj);
    for (const [di, dj, way] of SIDES) {
      if (open(di, dj) && !inHouse(x + di / 2, y + dj / 2)) pieces.push({ kit: "town", node: `road_${kind}_edge`, x: x + di / 2, y: y + dj / 2, z: 0, turn: way });
    }
    for (const [di, dj, way] of CORNERS) {
      if (open(di, 0) && open(0, dj) && !inHouse(x + di / 2, y + dj / 2)) pieces.push({ kit: "town", node: `road_${kind}_corner`, x: x + di / 2, y: y + dj / 2, z: 0, turn: way });
    }
  }

  // The square: the cross in its middle, the stall on its south side facing the camera, the
  // trough along its west side and the notice board on its east side facing the bridge, each
  // at one of a few places.
  const cross = pick([-2.5, -1.5]);
  pieces.push({ kit: "village", node: "market_cross", x: cross, y: -1, z: 0, turn: 0 });
  pieces.push({ kit: "village", node: "stall_produce", x: -2, y: -2.5, z: 0, turn: 0 });
  pieces.push({ kit: "village", node: "trough", x: -3.6, y: pick([-1.5, -0.4]), z: 0, turn: 90 });
  pieces.push({ kit: "village", node: "notice_board", x: -0.45, y: pick([-1.5, -0.5]), z: 0, turn: 90 });
  // The round 1 pieces round the village: barrels by the barn, a well by the houses, a bench.
  pieces.push({ kit: "town", node: "barrels", x: 4.5, y: 1.4, z: 0, turn: pick([0, 90, 180]) });
  pieces.push({ kit: "town", node: "well", x: -4.5, y: 4.5 - 1.2, z: 0, turn: 0 });
  pieces.push({ kit: "town", node: "handcart", x: pick([5.4, 6.6]), y: 1.0, z: 0, turn: 170 + Math.round(random() * 16 - 8) });

  // Residents, for scale: one crossing the stone bridge; one on the inn's doorstep; one at
  // the stall; one at the forge; one on the ford's stones.
  const [bx, by] = crossings[0].slice(1) as [number, number];
  const along = pick([-0.6, 0.15, 0.6]);
  residents.push({ asset: names[0], x: bx + along, y: by, z: deckAt(stone, along), turn: pick([90, 270]) });
  const inn = village("house_inn").doors![0];
  residents.push(atDoor(names[1], inn, { x: -5, y: 2 }));
  residents.push({ asset: names[2], x: -1.7, y: -3.35, z: 0, turn: 180 });
  residents.push({ asset: names[3], x: 7.6, y: -2.35, z: 0, turn: 180 });
  const step = ford.deck![3 + Math.floor(random() * 2)];
  residents.push({ asset: names[4], x: crossings[2][1] + step[0], y: 5.5, z: step[1], turn: 270 });
  return { pieces, residents, water };
}

/** The village scene as a sheet of the kit page. */
export function sceneSet(kits: Kits, seed: number): KitSet {
  return { id: "village", title: `village of ${WIDTH} x ${DEPTH} tiles, seed ${seed}`,
    pieces: [{ kind: "board", board: villageScene(kits, seed), label: "the village" }] };
}
