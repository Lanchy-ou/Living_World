import { clockAt } from "../replay/clock.ts";
import type { DisplayFrame, ReplayBundle } from "../replay/types.ts";

export type Distance = "Island" | "Mid" | "Close";

export function lensStrength(view: "Watch" | "Debug" | "Portrait", level: Distance, reduced: boolean) {
  return view !== "Watch" || reduced || level === "Island" ? 0 : level === "Mid" ? 1.5 : 2;
}

export function daylight(tick: number, clock: ReplayBundle["clock"]) {
  const { hh, mm } = clockAt(tick, clock);
  const hour = hh + mm / 60;
  if (hour >= clock.day_start_hour && hour < clock.day_end_hour) return 1;
  const before = (clock.day_start_hour - hour + 24) % 24;
  const after = (hour - clock.day_end_hour + 24) % 24;
  const blend = Math.max(0, 1 - Math.min(before, after));
  return blend * blend * (3 - 2 * blend);
}

export const spread = [4, 1, 6, 2, 7, 0, 5, 3] as const;

export function describeFrame(frame: DisplayFrame, clock: ReplayBundle["clock"]) {
  const trees = frame.fruit_trees.map(({ id, position, stock }) => ({
    id, position, stock, apples: spread.slice(0, stock),
  }));
  const piles = frame.ground_fruit.map(({ position, quantity }) => ({
    position, quantity, apples: Math.min(3, quantity),
  }));
  return { tick: frame.tick, day: daylight(frame.tick, clock), trees, piles, canteen: frame.ground_canteen };
}

export interface FrameClock { tick: number; fraction: number }

/** Only a forward playing tick interpolates. Pauses and seeks display the recorded endpoint. */
export function motionClock(tick: number, elapsedMs: number, speed: number, interpolating: boolean): FrameClock {
  return { tick, fraction: interpolating ? Math.max(0, Math.min(1, elapsedMs * speed / 1000)) : 1 };
}
