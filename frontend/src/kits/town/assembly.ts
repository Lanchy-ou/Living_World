// Assembling kit modules on the tile grid. The measures come from the catalogue rows, so
// this file holds rules and no numbers of its own. Axes are the catalogue's: x to the right,
// y away from the front, z up; a turn is in degrees about z.
import type { KitRow } from "./sets.ts";

/** A module placed on the grid: [node, x, y, z, turn]. */
export type Placement = [node: string, x: number, y: number, z: number, turn: number];

const find = (rows: readonly KitRow[], node: string) => {
  const row = rows.find(candidate => candidate.node === node);
  if (!row) throw new Error(`the catalogue has no ${node}`);
  return row;
};

/**
 * The roof over a `w` x `d` footprint whose wall plate is at `top`: the rule of
 * tools/blender/town/houses.py. A gabled roof suits every footprint, and so does a hipped
 * one: its ridge has no tile over a square (a pyramid), a single ridge closed at both ends
 * over one tile, and a ridge end at each end over two or more.
 */
export function roofPlan(rows: readonly KitRow[], w: number, d: number, roof: string, top: number, hip: boolean): Placement[] {
  const name = (part: string) => `roof_${roof}_${part}`;
  const z = top + find(rows, name(`slope_s${d}`)).mount!, ridge = top + d / 2 + find(rows, name("ridge")).mount!;
  const out: Placement[] = [];
  const length = hip ? w - d : w;
  if (hip) {
    const corners = [[-w / 2, -d / 2, 0], [w / 2, -d / 2, 90], [w / 2, d / 2, 180], [-w / 2, d / 2, 270]];
    for (const [x, y, turn] of corners) out.push([name(`corner_s${d}`), x, y, z, turn]);
  }
  for (let i = 0; i < length; i++) {
    const x = -length / 2 + i + 0.5, first = i === 0, last = i === length - 1;
    let front = `slope_s${d}`, back = front;
    // A slope turned to the back has its +X end at the building's left.
    if (!hip && (first || last)) [front, back] = first ? [`gable_s${d}_l`, `gable_s${d}_r`] : [`gable_s${d}_r`, `gable_s${d}_l`];
    out.push([name(front), x, -d / 2, z, 0], [name(back), x, d / 2, z, 180]);
    if (first && last) out.push([name("ridge_single"), x, 0, ridge, 0]);
    else out.push(first || last ? [name("ridge_end"), x, 0, ridge, first ? 180 : 0] : [name("ridge"), x, 0, ridge, 0]);
  }
  return out;
}

/** Bare walls of one storey round a footprint, a floor, gables under a gabled roof, and the roof. */
export function shellPlan(rows: readonly KitRow[], w: number, d: number, wall: string, roof: string, hip: boolean): Placement[] {
  const top = find(rows, `wall_${wall}`).height!;
  const out: Placement[] = [];
  const sides = [[-w / 2, -d / 2, 1, 0, 0, w], [w / 2, -d / 2, 0, 1, 90, d], [w / 2, d / 2, -1, 0, 180, w], [-w / 2, d / 2, 0, -1, 270, d]];
  for (const [sx, sy, dx, dy, turn, length] of sides) {
    out.push([`wall_${wall}_corner`, sx, sy, 0, turn]);
    for (let i = 0; i < length; i++) out.push([`wall_${wall}`, sx + dx * (i + 0.5), sy + dy * (i + 0.5), 0, turn]);
  }
  for (let i = 0; i < w; i++) for (let j = 0; j < d; j++) out.push(["floor_earth", -w / 2 + i + 0.5, -d / 2 + j + 0.5, 0, 0]);
  if (!hip) out.push([`wall_${wall}_gable_s${d}`, w / 2, 0, top, 90], [`wall_${wall}_gable_s${d}`, -w / 2, 0, top, 270]);
  return [...out, ...roofPlan(rows, w, d, roof, top, hip)];
}
