import { useEffect, useRef, useState } from "react";
import { messages, type Language } from "../i18n/watch.ts";
import type { QuantityLabels } from "../render3d/props.ts";
import { openWatch, type WatchScene } from "../render3d/watch.ts";
import type { ReplayBundle } from "../replay/types.ts";
import type { ReplayStore } from "../replay/store.ts";

const wording = (language: Language): QuantityLabels => {
  const { groundFruit, groundCanteen, treeStock } = messages[language];
  return { fruit: groundFruit, canteen: groundCanteen, stock: treeStock };
};

/** The clay map: FE-01's canvas and badge overlay, with FE-02's residents in the scene. */
export function WatchStage({ bundle, store, language, onScene }: {
  bundle: ReplayBundle; store: ReplayStore; language: Language; onScene: (scene: WatchScene | undefined) => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null), overlay = useRef<HTMLDivElement>(null);
  const opened = useRef<WatchScene | undefined>(undefined);
  const spoken = useRef(language);
  const [error, setError] = useState("");
  const copy = messages[language];
  useEffect(() => {
    const controller = new AbortController();
    const el = canvas.current!;
    void openWatch(el, overlay.current!, store, bundle, controller.signal, wording(spoken.current)).then(scene => {
      if (!scene) return;
      opened.current = scene;
      // Captures and browser checks read the renderer counters and the scene as data.
      Object.defineProperty(el, "renderStats", { configurable: true, get: () => scene.stage.stats });
      Object.defineProperty(el, "watchScene", { configurable: true, get: () => scene.describe() });
      setError("");
      onScene(scene);
    }).catch((e: Error) => {
      if (controller.signal.aborted) return;
      controller.abort();
      setError(e.message);
    });
    return () => {
      controller.abort();
      opened.current = undefined;
      onScene(undefined);
      Reflect.deleteProperty(el, "renderStats");
      Reflect.deleteProperty(el, "watchScene");
    };
  }, [bundle, store, onScene]);
  useEffect(() => {
    // The language is display state: the open scene only writes its badges again.
    spoken.current = language;
    opened.current?.stage.reword(wording(language));
  }, [language]);
  return (
    <section className="clay-stage" aria-label={copy.watchIsland}>
      <canvas ref={canvas} aria-label={copy.clayMap} />
      <div className="clay-overlay" ref={overlay} aria-label={copy.recordedResources} />
      {error && <p role="alert" className="clay-error">{copy.clayError} {error}</p>}
    </section>
  );
}
