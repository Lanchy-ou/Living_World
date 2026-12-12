import { lazy, Suspense, useEffect, useState } from "react";
import type { CSSProperties, DragEvent } from "react";
import { LoadControls } from "./controls/LoadControls.tsx";
import { PlaybackBar } from "./controls/PlaybackBar.tsx";
import { ErrorDetails } from "./debug/ErrorDetails.tsx";
import { defaultLanguage, messages, type Language } from "./i18n/watch.ts";
import { eventInvolvesResident, isFailureEvent } from "./panels/eventView.ts";
import { Hud } from "./panels/Hud.tsx";
import { DRAWER_TABS, DRAWER_TITLES } from "./panels/drawerTabs.ts";
import { InfoDrawer } from "./panels/InfoDrawer.tsx";
import type { InfoDrawerTab } from "./panels/InfoDrawer.tsx";
import { ResidentPanel } from "./panels/ResidentPanel.tsx";
import { Roster } from "./panels/Roster.tsx";
import { residentSprite } from "./render/assets/residentArt.ts";
import { MapCanvas } from "./render/MapCanvas.tsx";
import { SpriteCanvas } from "./render/SpriteCanvas.tsx";
import { exampleFile, getValidator, mountainExampleFile } from "./replay/loader.ts";
import { ReplayStore } from "./replay/store.ts";
import type { ReplayError, WorldEvent } from "./replay/types.ts";
import { useReplayState } from "./replay/useStore.ts";
import { themeProperties } from "./theme/watch.ts";
import { InspectionImport, InspectionNotice } from "./p3/InspectionImport.tsx";
import type { ReplayFileSource } from "./features/v2-inspection/import.ts";
import { createReplayWithSource } from "./p3/loadState.ts";
import { inspectionRouter } from "./features/v2-inspection/import.ts";
import type { ImportState } from "./features/v2-inspection/import.ts";
import "./App.css";

// One store per page. The viewer is read-only: it displays recorded frames and sends no commands.
const store = new ReplayStore();
const WatchShell = lazy(() => import("./shell/WatchShell.tsx"));
const V2Inspection = lazy(() => import("./features/v2-inspection/Viewer.tsx"));

export default function App() {
  // The app opens in Watch (ACC-01). Both views read the one store, so a switch keeps the loaded
  // replay and tick.
  const [mode, setMode] = useState<"Watch" | "Debug">("Watch");
  const debug = mode === "Debug";
  // The interface language is display state (frontend-design-v0.2 §7). Debug stays English.
  const [language, setLanguage] = useState<Language>(defaultLanguage);
  const { bundle, fileName } = useReplayState(store);
  const [followExample, setFollowExample] = useState(false);
  const [error, setError] = useState<{ error: ReplayError; fileName: string | null } | null>(null);
  // Which on-demand detail view is open, if any. Display state only.
  const [drawer, setDrawer] = useState<InfoDrawerTab | null>(null);
  const [replaySource, setReplaySource] = useState<ReplayFileSource | null>(null);
  const [reportLink, setReportLink] = useState<{ callId: string; selection: number } | null>(null);
  const [v2, setV2] = useState<ImportState>({ status: "idle" });
  const [inspectionImport] = useState(() => inspectionRouter(async (files, replay, index) => (await import("./features/v2-inspection/schema.ts")).load(files, replay, index), setV2));

  const [replayLoad] = useState(() =>
    createReplayWithSource(
      (text) => getValidator().validateText(text),
      (nextBundle, name, bytes, source) => {
        // Only the explicit guided example opts into follow, never a file with the same name.
        setFollowExample(source === mountainExampleFile);
        setError(null);
        inspectionImport.reset();
        setReportLink(null);
        setDrawer((open) => open === "inspection" ? null : open);
        store.load(nextBundle, name);
        const acceptedBundle = store.getState().bundle;
        setReplaySource(acceptedBundle !== null && bytes !== null ? { bundle: acceptedBundle, bytes } : null);
      },
      (loadError, name) => setError({ error: loadError, fileName: name }),
    ),
  );

  function onFile(file: File) {
    void replayLoad.file(file);
  }

  function onInspectionFiles(files: File[]) {
    if (replaySource === null || replaySource.bundle !== bundle) return;
    setDrawer((open) => open === "inspection" ? null : open);
    void inspectionImport.select(files, replaySource);
  }

  function onDrop(e: DragEvent<HTMLElement>) {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) onFile(file);
  }

  function showEvent(event: WorldEvent) {
    // If the current filters would hide the event, clear them; then select it (which seeks to
    // its tick). Filters that already show the event are left as the user set them.
    const { filters } = store.getState();
    const hidden =
      (filters.residentId !== null && !eventInvolvesResident(event, filters.residentId)) ||
      (filters.failuresOnly && !isFailureEvent(event));
    if (hidden) store.setFilters({ residentId: null, failuresOnly: false });
    store.selectEvent(event);
    setDrawer("events");
  }

  useEffect(() => {
    // Space plays or pauses and Escape closes the open panel, unless a control has the focus.
    // Watch handles its own Escape: it closes a detail view before it clears the selection.
    const onKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const tag = target?.tagName ?? "";
      if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA" || tag === "BUTTON") return;
      const state = store.getState();
      if (state.bundle === null) return;
      if (e.key === " ") {
        e.preventDefault();
        if (state.playing) store.pause();
        else store.play();
      } else if (e.key === "Escape" && debug) {
        if (state.selectedResidentId !== null) store.selectResident(null);
        else setDrawer(null);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [debug]);

  const load = (
    <LoadControls
      onFile={onFile}
      onExample={() => void replayLoad.file(exampleFile)}
      fileName={fileName}
      language="en"
    />
  );
  const inspectionTab = v2.status === "ready" ? (
    <Suspense fallback={<p role="status">Opening inspection…</p>}>
      <V2Inspection key={reportLink?.selection} initial={v2.value.index.calls.find(c => c.call_id === reportLink?.callId)?.shard} inspection={v2.value} seek={(actor, tick) => {
        store.pause();
        store.selectResident(actor);
        store.seek(tick);
      }} />
    </Suspense>
  ) : undefined;

  return (
    <main
      className="app" data-mode={mode} lang={debug ? undefined : language === "zh" ? "zh-CN" : "en"}
      style={debug ? undefined : themeProperties as CSSProperties}
      onDragOver={(e) => e.preventDefault()} onDrop={onDrop}
    >
      {debug && <header className="topbar">
        <h1 className="brand">
          <span className="brand-mark" aria-hidden="true" />
          Living Island
        </h1>
        <Hud store={store} />
        <div className="topbar-actions">
          <div className="mode-switch" role="group" aria-label="Viewer mode">
            {(["Watch", "Debug"] as const).map(view =>
              <button type="button" key={view} className="text-button" aria-pressed={mode === view}
                onClick={() => setMode(view)}>{view}</button>)}
          </div>
          {load}
          {replaySource !== null && <InspectionImport onFiles={onInspectionFiles} />}
          <span className="inspection-state" role="status">{v2.status === "ready" ? "Inspection loaded" : "No inspection loaded"}</span>
        </div>
      </header>}

      <div className={`stage${debug && drawer !== null ? " has-drawer" : ""}`}>
        {!debug ? (
          <Suspense fallback={<p role="status" className="watch-opening">{messages[language].openingIsland}</p>}>
            <WatchShell
              store={store} language={language} onLanguage={setLanguage} onDebug={() => { setFollowExample(false); setMode("Debug"); }}
              onFile={onFile} onExample={() => void replayLoad.file(exampleFile)}
              onMountain={() => void replayLoad.file(mountainExampleFile)} followExample={followExample}
              refusal={error} onDismiss={() => setError(null)}
            />
          </Suspense>
        ) : bundle === null ? (
          <section className="welcome" aria-label="Welcome">
            <div className="welcome-card">
              <div className="welcome-faces" aria-hidden="true">
                {[0, 1, 2].map((i) => (
                  <SpriteCanvas key={i} sprite={residentSprite(i, "down", "idle")} scale={4} />
                ))}
              </div>
              <h2>Watch a recorded island</h2>
              <p>
                Open a <code>replay.json</code> exported by the simulation, or drop it anywhere on this page.
              </p>
              <p className="hint">Load a replay file to begin. Nothing is sent anywhere: files stay in this browser.</p>
            </div>
          </section>
        ) : (
          <>
            <MapCanvas store={store} />
            <Roster store={store} />
            <ResidentPanel
              store={store} onShowEvent={showEvent}
              inspectReport={id => v2.status === "ready" && v2.value.index.calls.some(c => c.call_id === id) ?
                <button onClick={() => {setReportLink(prev => ({callId: id, selection: (prev?.selection ?? 0) + 1})); setDrawer("inspection");}}>Inspect adopted act</button> : null}
            />
            {drawer !== null && (
              <InfoDrawer
                store={store} tab={drawer} onTab={setDrawer}
                onClose={() => setDrawer(null)} inspection={inspectionTab}
              />
            )}
          </>
        )}
        {debug && v2.status === "error" && <InspectionNotice message={v2.message} onDismiss={inspectionImport.reset} />}
        {debug && v2.status === "loading" && <p role="status">Opening inspection…</p>}
        {debug && error !== null && (
          <div className="error-layer">
            <ErrorDetails error={error.error} fileName={error.fileName} onDismiss={() => setError(null)} />
          </div>
        )}
      </div>

      {bundle !== null && (
        <footer className="bottombar">
          <PlaybackBar store={store} mode={debug ? "debug" : "watch"} language={debug ? "en" : language} />
          {/* The detail views open from the bottom, so their buttons sit at the bottom right. */}
          {debug && <div className="detail-toggles" role="group" aria-label="Detail views">
            {DRAWER_TABS.map((t) => (
              <button
                key={t}
                type="button"
                className={`text-button${drawer === t ? " active" : ""}`}
                aria-pressed={drawer === t}
                onClick={() => setDrawer(drawer === t ? null : t)}
              >
                {DRAWER_TITLES[t]}
              </button>
            ))}
            {(v2.status === "ready") && (
              <button
                type="button" className={`text-button${drawer === "inspection" ? " active" : ""}`}
                aria-pressed={drawer === "inspection"}
                onClick={() => setDrawer(drawer === "inspection" ? null : "inspection")}
              >
                Decision debug
              </button>
            )}
          </div>}
        </footer>
      )}
    </main>
  );
}
