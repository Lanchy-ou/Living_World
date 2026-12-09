// A small street scene laid out from the kit by a seed: the same seed gives the same town.
// Axes are the catalogue's: x east, y north (away from the camera), z up; turns in degrees.
import type { Placement } from "./assembly.ts";
import type { KitRow, Standing } from "./sets.ts";

export interface Street { size: number; placements: Placement[]; residents: Standing[] }

/** mulberry32: a small seeded generator, enough to shuffle a street. */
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

const SIZE = 12, HALF = SIZE / 2;
const SIDES = [[0, -1, 0], [1, 0, 90], [0, 1, 180], [-1, 0, 270]] as const;
const CORNERS = [[-1, -1, 0], [1, -1, 90], [1, 1, 180], [-1, 1, 270]] as const;

/**
 * The scene: a paved street from west to east with a row of houses on its north side, a
 * dirt lane north between two of them, a paved market square on the south side with the well,
 * and a fourth house west of the square. Tall things stand north and west and low things
 * south and east, so the camera, which looks from the south-east, sees every front.
 */
export function streetScene(rows: readonly KitRow[], seed: number): Street {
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
  const placements: Placement[] = [];
  const residents: Standing[] = [];
  const names = shuffle(["ella", "hana", "leo", "mia", "ryan"]);

  // Houses. The two houses of 3 x 2 tiles change places with the seed: one stands in the
  // north row, the other west of the square with its front to the east.
  const [north, west] = shuffle(["townhouse", "cottage"]);
  const lots: [string, number, number, number][] = [[north, -4.5, 3, 0], ["shop", -1, 3, 0], ["workshop", 3, 3.5, 0], [west, -5, -2.5, 90]];
  const doors: { x: number; y: number; z: number; turn: number }[] = [];
  const blocks: [number, number, number, number][] = [];
  for (const [name, x, y, turn] of lots) {
    const row = rows.find(candidate => candidate.node === "house_" + name)!;
    placements.push([row.node, x, y, 0, turn]);
    const [w, d] = turn % 180 ? [row.footprint[1], row.footprint[0]] : row.footprint;
    blocks.push([x - w / 2, y - d / 2, x + w / 2, y + d / 2]);
    for (const [dx, dy, dz, way] of row.doors!) {
      const [px, py] = turned(dx, dy, turn);
      doors.push({ x: x + px, y: y + py, z: dz, turn: (way + turn) % 360 });
    }
  }
  const inHouse = (x: number, y: number) => blocks.some(([x0, y0, x1, y1]) => x > x0 - 0.01 && x < x1 + 0.01 && y > y0 - 0.01 && y < y1 + 0.01);

  // Roads, by tile: the street, the square, the lane and a path from the west house's door.
  const roads = new Map<string, { kind: "paved" | "dirt"; turn: number }>();
  const key = (i: number, j: number) => `${i},${j}`;
  // The street stops a tile short of the east side, so its end shows the paving's corners.
  for (let i = -HALF; i < HALF - 1; i++) for (const j of [0, 1]) roads.set(key(i, j), { kind: "paved", turn: 0 });
  for (let i = -2; i <= 2; i++) for (let j = -4; j <= -1; j++) roads.set(key(i, j), { kind: "paved", turn: 0 });
  for (let j = 2; j < HALF - 1; j++) roads.set(key(-3, j), { kind: "dirt", turn: 90 });
  const westDoor = doors.at(-1)!;
  for (const i of [-4, -3]) roads.set(key(i, Math.floor(westDoor.y)), { kind: "dirt", turn: 0 });

  // A low wall closes the square's south side, with one opening.
  const walled = new Set<string>();
  const opening = pick([-1, 0, 1]);
  for (let i = -2; i <= 2; i++) {
    if (i === opening) continue;
    walled.add(key(i, -4));
    placements.push(["wall_low", i + 0.5, -4, 0, 0]);
  }
  for (const x of [-2, opening, opening + 1, 3]) placements.push(["wall_low_pier", x, -4, 0, 0]);

  for (const [name, { kind, turn }] of roads) {
    const [i, j] = name.split(",").map(Number), x = i + 0.5, y = j + 0.5;
    placements.push([`road_${kind}`, x, y, 0, turn]);
    const open = (di: number, dj: number) => {
      const [ni, nj] = [i + di, j + dj];
      return !roads.has(key(ni, nj)) && ni >= -HALF && ni < HALF && nj >= -HALF && nj < HALF;
    };
    for (const [di, dj, way] of SIDES) {
      const [ex, ey] = [x + di / 2, y + dj / 2];
      if (open(di, dj) && !inHouse(ex, ey) && !(dj === -1 && walled.has(name))) placements.push([`road_${kind}_edge`, ex, ey, 0, way]);
    }
    for (const [di, dj, way] of CORNERS) {
      const [cx, cy] = [x + di / 2, y + dj / 2];
      if (open(di, 0) && open(0, dj) && !inHouse(cx, cy) && !(dj === -1 && walled.has(name))) placements.push([`road_${kind}_corner`, cx, cy, 0, way]);
    }
  }

  // The garden south of the west house: a fence along the scene's edge and up to the house,
  // with a gate in one of its two eastern pieces.
  const gate = pick([0, 1]);
  placements.push(["fence", -5.5, -6, 0, 0], ["fence", -4.5, -6, 0, 0]);
  [-5.5, -4.5].forEach((y, k) => placements.push([k === gate ? "fence_gate" : "fence", -4, y, 0, 90]));
  placements.push(["fence_post", -4, -4, 0, 0]);

  // The square: the well, two of three stalls, a bench.
  placements.push(["well", 0.5, -2.5, 0, 0]);
  const stalls = shuffle<[number, number, number]>([[-1, -0.6, 0], [2, -0.6, 0], [2, -3.3, 180]]).slice(0, 2);
  for (const [x, y, turn] of stalls) placements.push(["stall", x, y, 0, turn]);
  placements.push(pick<Placement>([["bench", -1.55, -2.6, 0, 90], ["bench", 2.6, -2.2, 0, 270]]));
  // A lamp post and a signpost at the two corners where the square meets the street.
  const [lamp, sign] = shuffle([-2.35, 3.35]);
  placements.push(["lamp_post", lamp, -0.35, 0, lamp < 0 ? 0 : 180], ["signpost", sign, -0.35, 0, Math.round(random() * 40 - 20)]);
  // Goods and a cart, each at one of a few likely places, the cart a little askew.
  const [barrels, crates] = shuffle<[number, number]>([[0.5, 2.6], [5.5, 2.5], [3.45, -1.5], [3.45, -3.2]]);
  placements.push(["barrels", ...barrels, 0, pick([0, 90, 180, 270])], ["crates", ...crates, 0, pick([0, 90, 180, 270])]);
  const cart = pick<[number, number, number]>([[3.6, 0.7, 10], [-4.2, 0.6, 170], [3.2, 1.45, -5]]);
  placements.push(["handcart", cart[0], cart[1], 0, cart[2] + Math.round(random() * 16 - 8)]);

  // Residents, for scale: one on a doorstep, looking out; one buying at a stall; one at the
  // well; one walking the street; one coming down the lane.
  const door = pick(doors), [ox, oy] = turned(0, -0.3, door.turn);
  residents.push({ asset: names[0], x: door.x + ox, y: door.y + oy, z: door.z, turn: door.turn });
  const [sx, sy, sturn] = stalls[0], [bx, by] = turned(0.3, -0.75, sturn);
  residents.push({ asset: names[1], x: sx + bx, y: sy + by, z: 0, turn: (sturn + 180) % 360 });
  residents.push({ asset: names[2], x: 1.3, y: -2.75, z: 0, turn: 285 });
  const east = random() < 0.5;
  residents.push({ asset: names[3], x: Math.round((random() * 8 - 4) * 10) / 10 - 0.9, y: east ? 0.55 : 1.4, z: 0, turn: east ? 90 : 270 });
  residents.push({ asset: names[4], x: -2.5, y: 3.4, z: 0, turn: 0 });
  return { size: SIZE, placements, residents };
}
