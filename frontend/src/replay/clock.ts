// Display-only clock arithmetic (replay-frontend §4.2, World Rules §1.3).
import type { ReplayBundle } from "./types.ts";

type Clock = ReplayBundle["clock"];

export interface ClockReadout {
  day: number;
  hh: number;
  mm: number;
  text: string;
}

export function clockAt(tick: number, clock: Clock): ClockReadout {
  const elapsedMinutes = tick * clock.tick_minutes;
  const ofDay = (clock.start_hour * 60 + elapsedMinutes) % 1440;
  const hh = Math.floor(ofDay / 60);
  const mm = ofDay % 60;
  const day = 1 + Math.floor(elapsedMinutes / 1440);
  const pad = (n: number) => String(n).padStart(2, "0");
  return { day, hh, mm, text: `Day ${day} ${pad(hh)}:${pad(mm)}` };
}

/** Daylight is [day_start_hour, day_end_hour); the end hour itself is night. */
export function isNight(tick: number, clock: Clock): boolean {
  const ofDay = (clock.start_hour * 60 + tick * clock.tick_minutes) % 1440;
  return !(clock.day_start_hour * 60 <= ofDay && ofDay < clock.day_end_hour * 60);
}

/** One beat per paint at most. Preserve the cadence across ordinary frame jitter,
 * but do not fast-forward through a backlog when a suspended tab is shown again. */
export function playbackBeat(startMs: number, ticksPerSecond: number) {
  const period = 1000 / ticksPerSecond;
  let next = startMs + period;
  return (nowMs: number) => {
    if (nowMs < next) return false;
    next += period;
    if (next <= nowMs) next = nowMs + period;
    return true;
  };
}

type Scheduler = Pick<Window, "performance" | "requestAnimationFrame" | "cancelAnimationFrame" | "setInterval" | "clearInterval">;

/** Only terrain Watch needs to prevent two ticks between paints from hiding a recorded walk. */
export function startPlaybackClock(scheduler: Scheduler, mode: "watch" | "debug", bundle: ReplayBundle | null,
  speed: number, tick: () => void) {
  if (mode === "watch" && bundle?.terrain !== undefined) {
    const due = playbackBeat(scheduler.performance.now(), speed);
    function frame(now: number) {
      id = scheduler.requestAnimationFrame(frame);
      if (due(now)) tick();
    }
    let id = scheduler.requestAnimationFrame(frame);
    return () => scheduler.cancelAnimationFrame(id);
  }
  const id = scheduler.setInterval(tick, 1000 / speed);
  return () => scheduler.clearInterval(id);
}
