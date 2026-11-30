import { DAY_MINUTES, START_TIME } from "../../shared/scenario";

let position = START_TIME, speed = 1, playing = false, last = 0;
let snapshot = { minute: START_TIME, speed, playing };
const listeners = new Set<() => void>();
function publish() {
  const minute = Math.floor(position);
  if (snapshot.minute === minute && snapshot.speed === speed && snapshot.playing === playing) return;
  snapshot = { minute, speed, playing };
  listeners.forEach(fn => fn());
}
export const transport = {
  subscribe(fn: () => void) { listeners.add(fn); return () => { listeners.delete(fn); }; },
  snapshot: () => snapshot,
  seek(t: number) {
    position = Math.max(0, Math.min(DAY_MINUTES, t));
    playing = false;
    publish();
  },
  toggle() {
    if (!playing && position === DAY_MINUTES) position = 0;
    playing = !playing;
    last = performance.now();
    publish();
  },
  rate(value: number) { speed = value; publish(); },
  advance(now: number) {
    if (playing) {
      position = Math.min(DAY_MINUTES, position + Math.max(0, now - last) * speed / 1000);
      if (position === DAY_MINUTES) playing = false;
      publish();
    }
    last = now;
    return position;
  }
};
