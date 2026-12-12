import { useEffect, useMemo, useRef, useState } from "react";
import { messages, type Language } from "../i18n/watch.ts";
import { clockAt, isNight, playbackBeat } from "../replay/clock.ts";
import { SPEEDS, lastTick } from "../replay/store.ts";
import type { ReplayState, ReplayStore, Speed } from "../replay/store.ts";
import { useReplayState } from "../replay/useStore.ts";
import { fanMarks, seekMarks } from "../watch/seek.ts";
import { Glyph } from "./glyphs.tsx";
import { Icon } from "./icons.tsx";

/** One timeline mark needs this much of the track: its pointer target (WCAG 2.5.8). */
const HIT = 24;

interface Props { store: ReplayStore; mode: "watch" | "debug"; language: Language }

/**
 * The playback bar of Watch and Debug (frontend-design-v0.2 §5.1). Watch marks the talk,
 * agreements and deliveries up to the current tick; Debug marks the whole run (D9).
 */
export function PlaybackBar(props: Props) {
  const { store } = props;
  const state = useReplayState(store);
  const { playing, speed } = state;
  const mountainWalk = props.mode === "watch" && state.bundle?.terrain !== undefined;
  useEffect(() => {
    if (!playing) return;
    if (mountainWalk) {
      // Avoid two timer callbacks between paints dropping an entire recorded walk.
      const due = playbackBeat(performance.now(), speed);
      let id: number;
      function frame(now: number) {
        id = requestAnimationFrame(frame);
        if (due(now)) store.tickPlayback();
      }
      id = requestAnimationFrame(frame);
      return () => cancelAnimationFrame(id);
    }
    const id = window.setInterval(() => store.tickPlayback(), 1000 / speed);
    return () => window.clearInterval(id);
  }, [mountainWalk, playing, speed, store]);
  return <PlaybackView {...props} state={state} />;
}

/** The bar for one store state. It holds no replay state of its own. */
export function PlaybackView({ store, state, mode, language }: Props & { state: ReplayState }) {
  const { bundle, currentTick, playing, speed } = state;
  const copy = messages[language];
  const track = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);

  const loaded = bundle !== null;
  useEffect(() => {
    const el = track.current;
    if (!el) return;
    const observer = new ResizeObserver(() => setWidth(el.clientWidth));
    observer.observe(el);
    return () => observer.disconnect();
  }, [loaded]);

  // Debug's marks do not depend on the tick, so a seek there keeps the same list.
  const horizon = bundle === null ? 0 : mode === "debug" ? lastTick(bundle) : currentTick;
  const marks = useMemo(
    () => bundle === null ? [] : fanMarks(seekMarks(bundle.events, horizon, mode), lastTick(bundle), width, HIT),
    [bundle, horizon, mode, width]);

  if (bundle === null) return null;
  const end = lastTick(bundle);
  const clock = clockAt(currentTick, bundle.clock);
  const night = isNight(currentTick, bundle.clock);
  const time = clock.text.slice(-5);
  const rows = marks.length ? marks[marks.length - 1].y / HIT : 0;
  const transport = [
    { name: "first", label: copy.firstTick, title: copy.firstTick, go: () => store.seek(0), off: currentTick === 0 },
    { name: "stepBack", label: copy.previousTick, title: copy.previousTickTitle, go: () => store.step(-1), off: currentTick === 0 },
    { name: playing ? "pause" : "play", label: playing ? copy.pause : copy.play, title: playing ? copy.pause : copy.play,
      go: () => (playing ? store.pause() : store.play()), off: !playing && currentTick >= end },
    { name: "stepForward", label: copy.nextTick, title: copy.nextTickTitle, go: () => store.step(1), off: currentTick >= end },
    { name: "last", label: copy.lastTick, title: copy.lastTick, go: () => store.seek(end), off: currentTick >= end },
  ] as const;

  return (
    <section className="playback" aria-label={copy.playback} data-night={night}>
      <span className="clock num" aria-label={copy.clock}>
        <Glyph name={night ? "moon" : "sun"} size={18} />
        {mode === "debug" && <span className="clock-tick">{copy.atTick(currentTick)} · </span>}
        <span className="clock-day">{copy.dayNumber(clock.day)}</span>{" "}
        <time className="clock-time">{time}</time>
        <span className="clock-phase">{night ? copy.night : copy.daylight}</span>
      </span>
      <div className="transport">
        {transport.map(({ name, label, title, go, off }) => (
          <button
            key={name === "pause" ? "play" : name} type="button"
            className={`icon-button${name === "play" || name === "pause" ? " primary" : ""}`}
            aria-label={label} title={title} onClick={go} disabled={off}
          >
            <Icon name={name} size={name === "play" || name === "pause" ? 18 : 16} />
          </button>
        ))}
      </div>
      <div className="speeds" role="group" aria-label={copy.speed}>
        {SPEEDS.map((s) => (
          <button
            key={s} type="button" className={`speed${s === speed ? " active" : ""}`} aria-pressed={s === speed}
            title={copy.speedTitle(s)} onClick={() => store.setSpeed(s as Speed)}
          >
            {s}×
          </button>
        ))}
      </div>
      <div className="timeline">
        <input
          className="seek" aria-label={copy.seekSlider} type="range" min={0} max={end} value={currentTick}
          onChange={(e) => store.seek(Number(e.target.value))}
        />
        <div className="marks" role="group" aria-label={copy.timelineMarks}>
          <div className="marks-rows" ref={track} style={{ height: rows * HIT }}>
            <svg className="mark-leaders" aria-hidden="true" focusable="false">
              {marks.map(({ id, leader: { from, to } }) =>
                <line key={id} x1={from.x} y1={from.y} x2={to.x} y2={to.y} />)}
            </svg>
            {marks.map((mark) => (
              <button
                key={mark.id} type="button" className="mark" data-kind={mark.kind} data-shape={mark.shape}
                aria-label={copy.markAt(mark.tick, copy[mark.kind])} title={copy.markAt(mark.tick, copy[mark.kind])}
                aria-current={mark.tick === currentTick ? "true" : undefined}
                style={{ left: mark.x, top: mark.y - HIT }} onClick={() => store.seek(mark.tick)}
              >
                <i />
              </button>
            ))}
          </div>
        </div>
      </div>
      <label className="tick-input">
        {copy.tick}{" "}
        <input
          aria-label={copy.seek} type="number" min={0} max={end} value={currentTick}
          onChange={(e) => store.seek(Number(e.target.value))}
        />{" "}
        <span className="quiet">/ {end}</span>
      </label>
    </section>
  );
}
