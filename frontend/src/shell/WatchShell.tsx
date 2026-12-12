import { useEffect, useMemo, useState } from "react";
import { Emblem, Glyph } from "../controls/glyphs.tsx";
import { LoadControls } from "../controls/LoadControls.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import type { Distance } from "../render3d/description.ts";
import type { WatchScene } from "../render3d/watch.ts";
import type { ReplayStore } from "../replay/store.ts";
import type { ReplayBundle, ReplayError } from "../replay/types.ts";
import { useReplayState } from "../replay/useStore.ts";
import { residentCues } from "../watch/cueModel.ts";
import { dialogueRecord } from "../watch/dialogue.ts";
import { recordThreads, threadOf } from "../watch/record.ts";
import { Cues } from "./Cues.tsx";
import { DialogueRecord } from "./DialogueRecord.tsx";
import { DialogueStack } from "./DialogueStack.tsx";
import { MapControls } from "./MapControls.tsx";
import { rosterPeople } from "./people.ts";
import { ResidentCard } from "./ResidentCard.tsx";
import { Roster } from "./Roster.tsx";
import { WatchStage } from "./WatchStage.tsx";
import "../styles/fonts.css";
import "../styles/watch.css";
import "../styles/watch-cards.css";
import "../styles/watch-detail.css";

type Detail = { kind: "resident" } | { kind: "record"; thread: string | null } | null;
interface Props {
  store: ReplayStore;
  language: Language;
  onLanguage: (language: Language) => void;
  onDebug: () => void;
  onFile: (file: File) => void;
  onExample: () => void;
  onMountain: () => void;
  followExample: boolean;
  refusal: { error: ReplayError; fileName: string | null } | null;
  onDismiss: () => void;
}

/**
 * The Watch view (frontend-design-v0.2 §5): the clay map with its cues, the dialogue
 * stack, the roster and the two detail sheets. It reads the public replay only and sends
 * nothing but display commands (seek, select, camera) to the store and the scene.
 */
export default function WatchShell(props: Props) {
  const { store, language, onLanguage, onDebug, onFile, onExample, refusal, onDismiss } = props;
  const copy = messages[language];
  const { bundle, fileName, currentTick, selectedResidentId } = useReplayState(store);
  const [detail, setDetail] = useState<Detail>(null);
  const [shown, setShown] = useState(bundle);
  if (shown !== bundle) {
    // Another replay: its detail views start closed.
    setShown(bundle);
    setDetail(null);
  }
  const [opened, setScene] = useState<WatchScene | undefined>(undefined);
  const scene = opened?.bundle === bundle ? opened : undefined;
  const { followExample } = props;
  useEffect(() => {
    if (scene && followExample) {
      scene.stage.rig.stop("Close");
      scene.follow("ella");
    }
  }, [scene, followExample]);
  const [camera, setCamera] = useState<{ level: Distance; followId: string | null }>({ level: "Island", followId: null });
  useEffect(() => scene?.onLayout(({ level, followId }) =>
    setCamera(now => now.level === level && now.followId === followId ? now : { level, followId })), [scene]);

  // A resident sheet needs a selected resident; clearing the selection closes it.
  const sheet = detail?.kind === "resident" && selectedResidentId === null ? null : detail;
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName ?? "";
      if (e.key !== "Escape" || tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
      if (sheet !== null) setDetail(null);
      else store.selectResident(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [sheet, store]);

  const openResident = (id: string) => {
    // Selection is display state: it never moves the camera or pauses playback (§3.1).
    store.selectResident(id);
    setDetail({ kind: "resident" });
  };

  return (
    <div className="watch" data-detail={sheet?.kind ?? "none"}>
      {bundle !== null && (
        <Island bundle={bundle} tick={currentTick} selectedId={selectedResidentId} scene={scene} camera={camera}
          sheet={sheet} language={language} store={store} onScene={setScene} onOpen={openResident}
          onRecord={thread => setDetail({ kind: "record", thread })} />
      )}
      {bundle === null && (
        <section className="watch-welcome" aria-label={copy.welcome}>
          <div className="welcome-sheet">
            <Emblem size={54} />
            <h2>{copy.welcomeTitle}</h2>
            <p>{copy.welcomeText}</p>
            <p className="welcome-hint">{copy.welcomeHint}</p>
          </div>
        </section>
      )}
      <div className="edge-light" aria-hidden="true" />
      <header className="mast">
        <div className="mast-brand" data-reserve="">
          <Emblem />
          <div>
            <h1>{copy.productName}</h1>
            <p className="brand-note">
              <span>{copy.productNote}</span>
              {bundle !== null && <><i aria-hidden="true" /><span className="run-name" title={copy.run}>{bundle.run_id}</span></>}
            </p>
          </div>
        </div>
        <div className="mast-tools" data-reserve="">
          {sheet !== null && (
            <button type="button" className="map-return" autoFocus onClick={() => setDetail(null)}>
              <Glyph name="back" />{copy.backToIsland}
            </button>
          )}
          <LoadControls onMountain={props.onMountain} onFile={onFile} onExample={onExample} fileName={fileName} language={language} />
          <div className="switch" role="group" aria-label={copy.viewerMode}>
            <button type="button" aria-pressed="true"><Glyph name="eye" />{copy.watch}</button>
            <button type="button" aria-pressed="false" onClick={onDebug}><Glyph name="debug" />{copy.debug}</button>
          </div>
          <div className="switch" role="group" aria-label={copy.language}>
            <button type="button" lang="zh-CN" aria-pressed={language === "zh"} onClick={() => onLanguage("zh")}>{copy.chinese}</button>
            <button type="button" lang="en" aria-pressed={language === "en"} onClick={() => onLanguage("en")}>{copy.english}</button>
          </div>
        </div>
      </header>
      {refusal !== null && (
        <div className="watch-refusal" role="alert">
          <strong>{copy.loadRefused}</strong>
          {refusal.fileName !== null && <span className="refusal-file">{refusal.fileName}</span>}
          <p>{refusal.error.message}</p>
          <button type="button" onClick={onDismiss}>{copy.dismiss}</button>
        </div>
      )}
    </div>
  );
}

/** The loaded island: the map layer and, over it, the open detail sheet. */
function Island({ bundle, tick, selectedId, scene, camera, sheet, language, store, onScene, onOpen, onRecord }: {
  bundle: ReplayBundle; tick: number; selectedId: string | null; scene: WatchScene | undefined;
  camera: { level: Distance; followId: string | null }; sheet: Detail; language: Language; store: ReplayStore;
  onScene: (scene: WatchScene | undefined) => void; onOpen: (id: string) => void;
  onRecord: (thread: string | null) => void;
}) {
  const people = useMemo(() => rosterPeople(bundle), [bundle]);
  const roster = useMemo(() => [...people.values()], [people]);
  const record = useMemo(() => dialogueRecord(bundle.events, tick, language), [bundle, tick, language]);
  const cues = useMemo(() => scene ? residentCues(bundle, tick, scene.settled(tick), language) : [],
    [bundle, tick, language, scene]);
  const frame = bundle.frames[tick];
  const dead = useMemo(() => new Set(frame.residents.filter(r => !r.alive).map(r => r.id)), [frame]);
  const onMap = useMemo(() => new Set(cues.map(cue => cue.id)), [cues]);
  const threads = useMemo(() => sheet?.kind === "record" ? recordThreads(record) : null, [sheet, record]);
  const person = selectedId === null ? undefined : people.get(selectedId);
  let thread;
  if (threads && sheet?.kind === "record") {
    const all = [...threads.pairs, ...threads.broadcasts];
    thread = all.find(t => t.key === sheet.thread) ?? all.at(-1);
  }
  return (
    <>
      <div className="watch-map" inert={sheet !== null}>
        <WatchStage bundle={bundle} store={store} language={language} onScene={onScene} />
        <Cues cues={cues} people={people} selectedId={selectedId} scene={scene} onOpen={onOpen} />
        <DialogueStack record={record} people={people} clock={bundle.clock} language={language}
          onOpenRecord={entry => onRecord(entry === null ? null : threadOf(recordThreads(record), entry)!.key)} />
        <Roster people={roster} scene={scene} dead={dead} shown={onMap} selectedId={selectedId}
          followId={camera.followId} language={language} onOpen={onOpen} onFollow={id => scene?.follow(id)} />
        <MapControls level={camera.level} language={language} onStop={level => scene?.stage.rig.stop(level)}
          onZoom={factor => scene?.stage.rig.zoom(factor)} />
      </div>
      {sheet !== null && (
        <div className="watch-sheet">
          {sheet.kind === "resident" && person && (
            <ResidentCard bundle={bundle} tick={tick} person={person} people={people} scene={scene} dead={dead}
              language={language} onOpen={onOpen} />
          )}
          {threads && (
            <DialogueRecord threads={threads} selected={thread} people={people} clock={bundle.clock}
              language={language} onSelect={onRecord} />
          )}
        </div>
      )}
    </>
  );
}
