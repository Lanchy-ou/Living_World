import { Glyph } from "../controls/glyphs.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import type { Distance } from "../render3d/description.ts";

const stops = [["Island", "island"], ["Mid", "mid"], ["Close", "close"]] as const;

/** The camera stops and zoom of the Watch map (frontend-design-v0.2 §3.1). */
export function MapControls({ level, language, onStop, onZoom }: {
  level: Distance; language: Language; onStop: (level: Distance) => void; onZoom: (factor: number) => void;
}) {
  const copy = messages[language];
  return (
    <nav className="zoom" aria-label={copy.mapCamera} data-reserve="">
      <Glyph name="zoom" size={16} />
      {stops.map(([stop, key]) =>
        <button type="button" key={stop} aria-pressed={level === stop} onClick={() => onStop(stop)}>{copy[key]}</button>)}
      <button type="button" className="zoom-step" aria-label={copy.zoomOut} title={copy.zoomOut} onClick={() => onZoom(0.8)}>
        <Glyph name="minus" size={16} />
      </button>
      <button type="button" className="zoom-step" aria-label={copy.zoomIn} title={copy.zoomIn} onClick={() => onZoom(1.25)}>
        <Glyph name="plus" size={16} />
      </button>
    </nav>
  );
}
