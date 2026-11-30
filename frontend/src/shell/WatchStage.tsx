import { useEffect, useRef, useState } from "react";
import type { ReplayBundle } from "../replay/types.ts";
import type { ReplayStore } from "../replay/store.ts";
import { openStage, type IslandStage } from "../render3d/stage.ts";
import "../styles/fonts.css";
import "../styles/watch.css";

export default function WatchStage({bundle, store, onReady}: {
  bundle: ReplayBundle; store: ReplayStore; onReady?: (stage: IslandStage) => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null), overlay = useRef<HTMLDivElement>(null);
  const stage = useRef<IslandStage | undefined>(undefined);
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    const el = canvas.current!;
    void openStage(el, overlay.current!, store, bundle, controller.signal).then(value => {
      if (value) {
        stage.current = value;
        // A capture can read actual renderer counters without changing rendering or playback.
        Object.defineProperty(el, "renderStats", {configurable: true, get: () => value.stats});
        setError("");
        onReady?.(value);
      }
    }).catch((e: Error) => { if (!controller.signal.aborted) setError(e.message); });
    return () => { controller.abort(); stage.current = undefined; Reflect.deleteProperty(el, "renderStats"); };
  }, [bundle, store, onReady]);
  return <section className="clay-stage" aria-label="Watch island">
    <canvas ref={canvas} aria-label="Clay island map" />
    <div className="clay-overlay" ref={overlay} aria-label="Recorded resources" />
    {error && <p role="alert" className="clay-error">The clay view could not open. {error}</p>}
    <nav className="clay-controls" aria-label="Watch camera">
      {(["Island", "Mid", "Close"] as const).map(level =>
        <button key={level} onClick={() => stage.current?.rig.stop(level)}>{level}</button>)}
      <button aria-label="Zoom out" onClick={() => stage.current?.rig.zoom(0.8)}>−</button>
      <button aria-label="Zoom in" onClick={() => stage.current?.rig.zoom(1.25)}>+</button>
    </nav>
  </section>;
}
