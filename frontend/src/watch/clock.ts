import { messages, type Language } from "../i18n/watch.ts";
import { clockAt } from "../replay/clock.ts";
import type { ReplayBundle } from "../replay/types.ts";

/** A recorded tick as the observer reads it: the day and the time of the recorded clock. */
export function tickStamp(tick: number, clock: ReplayBundle["clock"], language: Language) {
  const { day, text } = clockAt(tick, clock);
  const time = text.slice(-5);
  return { tick, day, time, label: `${messages[language].dayNumber(day)} ${time}` };
}
