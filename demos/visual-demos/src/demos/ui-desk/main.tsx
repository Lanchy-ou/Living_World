import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { DAY, MARKS, RESIDENTS, START_TIME, clock, lastSpoken, poseAt, type ResidentId } from "../../shared/scenario";
import type { Lang } from "../../shared/i18n";
import anchors from "../../../ui-desk/assets/anchors.json";
import { Icon, Language, portrait, useWords, type IconName } from "./objects";
import { Dialogue, Notebook } from "./records";
import { ResidentFile } from "./resident";
import "./desk.css";

type View = "watch" | "resident" | "dialogue";
type Zoom = keyof typeof anchors;
const views: View[] = ["watch", "resident", "dialogue"];
const symbols: Record<View, IconName> = { watch: "desk", resident: "file", dialogue: "book" };
const start = MARKS[0].t - 5;
const end = MARKS[MARKS.length - 1].t + 5;
const pct = (minute: number) => (minute - start) / (end - start) * 100 + "%";

function route() {
  const [path, id] = location.hash.slice(1).split("/");
  return { view: views.find(v => v === path) ?? "watch", resident: RESIDENTS.find(r => r.id === id)?.id };
}

function Island({ minute, debug, zoom, setZoom }: { minute: number; debug: boolean; zoom: Zoom; setZoom: (z: Zoom) => void }) {
  const { s, label } = useWords();
  return <section className="map" data-zoom={zoom} aria-label={s.fullIsland}>
    <div className="scene"><img className="plate" src={`./assets/${zoom}.webp`} alt={s.fullIsland}/>
      {RESIDENTS.map(r => {
        const [x, y] = anchors[zoom][r.letter as keyof typeof anchors.full];
        const spoken = lastSpoken(r.id, minute);
        return <div className={`anchor ${r.id}`} key={r.id} style={{left: x * 100 + "%", top: y * 100 + "%"}}>
          <a href={`#resident/${r.id}`} className="map-letter" aria-label={s.names[r.id]}>{r.letter}</a>
          {spoken && <div className="bubble"><div className="cut-paper"><b>{s.names[r.id]} · {r.control === "rule" ? s.kind.rule_utterance : clock(spoken.t)}</b><span className={r.control === "llm" ? "hand" : "typed"}>{s.texts[spoken.text]}</span></div></div>}
        </div>;
      })}
    </div>
    <div className="map-caption"><span className="plate-dot"/>{label("Island plate", "岛屿图版")} · {clock(START_TIME)}</div>
    <div className="lenses"><Icon name="glass"/>{(["full", "mid", "close"] as const).map((z,i) => <button key={z} onClick={() => setZoom(z)} aria-pressed={zoom === z}>{[s.fullIsland, s.midView, s.closeView][i]}</button>)}</div>
    <div className="roster">{RESIDENTS.map(r => <a className={`roster-slip ${r.id}`} key={r.id} href={`#resident/${r.id}`}>
      <img src={portrait(r.id)} alt=""/><div><strong>{s.names[r.id]}</strong><small>{debug ? r.id + " · " : ""}{s.actions[poseAt(r.id, minute).action]}</small></div><i>{r.letter}</i>
    </a>)}</div>
  </section>;
}

interface Playback {
  minute: number; seek: (minute: number) => void; playing: boolean; toggle: () => void;
}
function Ruler({ minute, seek, playing, toggle }: Playback) {
  const { s, label } = useWords();
  const markLabels = { talk: s.legendTalk, agreement: s.legendAgreement, delivery: s.legendDelivery };
  return <footer className="transport">
    <div className="clock-block"><small>{s.day(DAY)}</small><time>{clock(minute)}</time></div>
    <button className="play" onClick={toggle} aria-label={playing ? s.pause : s.play}><Icon name={playing ? "pause" : "play"}/></button>
    <div className="ruler"><div className="ruler-bed">
      {MARKS.map(mark => <button data-ref={mark.ref} className={`mark ${mark.kind}`} key={mark.ref} style={{left: pct(mark.t)}} title={markLabels[mark.kind] + " · " + clock(mark.t)} aria-label={markLabels[mark.kind] + " · " + clock(mark.t)} onClick={() => seek(mark.t)}><Icon name={mark.kind}/></button>)}
      <div className="scale"><i className="needle" style={{left: pct(minute)}}/><input aria-label={s.timeline} type="range" min={start} max={end} value={minute} onChange={e => seek(+e.target.value)}/></div>
      <div className="scale-nums">{[start, start+10, start+20, start+30, start+40, end].map(t => <span key={t} style={{left:pct(t)}}>{clock(t)}</span>)}</div>
    </div></div>
    <div className="legend" aria-label={label("Ruler marks", "标记图例")}>{(["talk","agreement","delivery"] as const).map(k => <span key={k}><Icon name={k}/>{markLabels[k]}</span>)}</div>
  </footer>;
}

function Desk({ changeLanguage }: { changeLanguage: () => void }) {
  const { s, label } = useWords();
  const [view, setView] = useState(route().view);
  const [id, setId] = useState<ResidentId>(route().resident ?? "ella");
  const [minute, setMinute] = useState(START_TIME);
  const [playing, setPlaying] = useState(false);
  const [debug, setDebug] = useState(false);
  const [zoom, setZoom] = useState<Zoom>("full");
  useEffect(() => {
    const navigate = () => {
      const next = route();
      setView(next.view);
      if (next.resident) setId(next.resident);
    };
    window.addEventListener("hashchange", navigate);
    return () => window.removeEventListener("hashchange", navigate);
  }, []);
  useEffect(() => {
    if (!playing) return;
    if (minute >= end) { setPlaying(false); return; }
    const timer = window.setTimeout(() => setMinute(minute + 1), 850);
    return () => window.clearTimeout(timer);
  }, [playing, minute]);
  const names: Record<View,string> = {watch: label("Island", "看岛"), resident: label("Resident files", "居民档案"), dialogue: label("Dialogue", "对话记录")};
  return <main className="desk">
    <header className="desk-top">
      <div className="nameplate"><span className="emblem"><Icon name="island"/></span><div><small>{label("Living Island", "生活岛")} · {s.demoData}</small><h1>{label("Observation desk", "岛屿观察桌")}</h1></div></div>
      <nav className="tabs" aria-label={s.demoNav}>{views.map(v => <a key={v} href={v === "resident" ? "#resident/"+id : "#"+v} aria-current={view === v ? "page" : undefined}><Icon name={symbols[v]}/>{names[v]}</a>)}</nav>
      <div className="tools"><div className="mode">{[false,true].map(d => <button key={String(d)} aria-pressed={debug === d} onClick={() => setDebug(d)}>{d ? s.debug : s.watch}</button>)}</div><button className="lang" onClick={changeLanguage}>{label("中文", "EN")}</button></div>
    </header>
    <div className={`workarea ${view}-area`}>
      {view === "watch" && <><Island minute={minute} debug={debug} zoom={zoom} setZoom={setZoom}/><Notebook minute={minute}/></>}
      {view === "resident" && <ResidentFile id={id} minute={minute} debug={debug}/>}
      {view === "dialogue" && <Dialogue minute={minute} debug={debug}/>}
    </div>
    <Ruler minute={minute} playing={playing} seek={t => {setPlaying(false); setMinute(t);}} toggle={() => {if (minute >= end) setMinute(start); setPlaying(!playing);}}/>
  </main>;
}

function App() {
  const [language, setLanguage] = useState<Lang>("zh");
  useEffect(() => { document.documentElement.lang = language === "zh" ? "zh-CN" : "en"; }, [language]);
  return <Language.Provider value={language}><Desk changeLanguage={() => setLanguage(language === "zh" ? "en" : "zh")}/></Language.Provider>;
}
createRoot(document.querySelector("#root")!).render(<App/>);
