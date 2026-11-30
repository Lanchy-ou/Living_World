import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { DAY, LOG, MARKS, RESIDENTS, START_TIME, clock, type ResidentId } from "../../shared/scenario";
import type { Lang } from "../../shared/i18n";
import { Language, firstMinute, lastMinute, useCopy } from "./data";
import { Icon, markNames } from "./icons";
import { RecordBoard } from "./records";
import { ResidentBoard } from "./resident";
import { IslandCues, MapPlate, WatchTools, type Scale } from "./watch";
import "./table.css";

function Emblem() {
  return <svg className="emblem" width="46" height="52" viewBox="0 0 46 52" aria-hidden="true">
    <path d="M23 2 43 12v26L23 50 3 39V13Z" stroke="currentColor" fill="none" strokeWidth="1.6"/>
    <path d="m23 6 16 8v21l-16 10L7 36V15Z" stroke="currentColor" fill="none" strokeWidth=".8"/>
    <circle cx="28" cy="18" r="4" fill="currentColor"/>
    <path d="m9 30 9-11 6 7 4-3 9 8-14 8Z" fill="currentColor"/>
    <path d="m14 31 9 4 10-4m-14-8 2 5" fill="none" stroke="#1b353a" strokeWidth="1.6"/>
  </svg>;
}

function ClockBar({ minute, playing, seek, toggle }: { minute: number; playing: boolean;
  seek: (n: number) => void; toggle: () => void }) {
  const { s } = useCopy();
  const pct = (n: number) => (n-firstMinute)/(lastMinute-firstMinute)*100+"%";
  return <footer className="clock-bar"><div className="clock-day"><Icon name="sun" size={21}/>{s.day(DAY)}</div>
    <strong className="clock">{clock(minute)}</strong>
    <button className="play" onClick={toggle} aria-label={playing ? s.pause : s.play} title={playing ? s.pause : s.play}><Icon name={playing ? "pause" : "play"}/></button>
    <time>{clock(firstMinute)}</time><div className="timeline">
      <input aria-label={s.timeline} type="range" min={firstMinute} max={lastMinute} value={minute} onChange={e => seek(+e.target.value)}
        style={{background: `linear-gradient(to right, #e8bf78 ${pct(minute)}, #728581 ${pct(minute)})`}}/>
      <div className="marks">{MARKS.map(m => <button key={m.ref} className={"mark "+m.kind}
        style={{left:pct(m.t)}} onClick={() => seek(m.t)} title={clock(m.t)+" · "+({talk:s.legendTalk, agreement:s.legendAgreement,delivery:s.legendDelivery}[m.kind])}>
        <Icon name={m.kind === "talk" ? "speaking" : m.kind} size={14}/></button>)}</div></div>
    <time>{clock(lastMinute)}</time></footer>;
}

function route() {
  const [page, id] = location.hash.slice(1).split("/");
  return { page: ["resident", "dialogue", "icons"].includes(page) ? page : "watch",
    id: RESIDENTS.find(r => r.id === id)?.id };
}
function Study({ lang, setLang }: { lang: Lang; setLang: (v: Lang) => void }) {
  const { s, tr } = useCopy();
  const [view, setView] = useState(route);
  const [selected, setSelected] = useState<ResidentId>(view.id ?? "ella");
  const [debug, setDebug] = useState(false);
  const [minute, setMinute] = useState(START_TIME);
  const [playing, setPlaying] = useState(false);
  const [scale, setScale] = useState<Scale>("full");
  useEffect(() => {
    const sync = () => {
      const next = route();
      setView(next);
      if (next.id) setSelected(next.id);
    };
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => setMinute(n => Math.min(n + 1, lastMinute)), 800);
    return () => clearInterval(timer);
  }, [playing]);
  useEffect(() => { if (minute === lastMinute) setPlaying(false); }, [minute]);
  useEffect(() => { document.documentElement.lang = lang === "zh" ? "zh-CN" : "en"; }, [lang]);
  const select = (id: ResidentId) => { location.hash = "resident/"+id; };
  const record = () => { location.hash = "dialogue"; };
  const seek = (n: number) => { setPlaying(false); setMinute(n); };
  const items = LOG.filter(i => i.t <= minute && (debug || i.kind !== "draft"));
  if (view.page === "icons") return <main className="icon-sheet"><h1>Tabletop marks</h1><p>16 px · 1×</p><div>
    {markNames.map(name => <span key={name}><Icon name={name}/>{name}</span>)}</div></main>;
  return <main className={`table ${view.page === "watch" ? "is-watch" : "is-detail"}`}>
    <div className="scenery"><div className="plate-frame"><MapPlate scale={scale}/>
      {view.page === "watch" && <IslandCues minute={minute} scale={scale} select={select} record={record}/>}</div></div>
    <div className="edge-light"/>
    <header className="mast"><a className="brand" href="#watch" aria-label={s.views[0]}><Emblem/><span><b>Living Island</b>
      <small>{tr("桌游观察台", "Tabletop watch")}<i/> {s.demoData}</small></span></a>
      <div className="mast-tools">{view.page !== "watch" && <a className="map-return" href="#watch"><Icon name="back"/>{s.fullIsland}</a>}
        <div className="switch"><button aria-pressed={!debug} onClick={() => setDebug(false)}><Icon name="eye"/>{s.watch}</button>
          <button aria-pressed={debug} onClick={() => setDebug(true)}><Icon name="debug"/>{s.debug}</button></div>
        <div className="switch languages">{(["zh","en"] as const).map(l =>
          <button key={l} lang={l} aria-pressed={lang === l} onClick={() => setLang(l)}>{l === "zh" ? "中文" : "EN"}</button>)}</div></div></header>
    {view.page === "watch" && <WatchTools items={items} scale={scale} setScale={setScale} selected={selected} select={select} record={record}/>}
    {view.page === "resident" && <ResidentBoard id={selected} minute={minute} select={select}/>}
    {view.page === "dialogue" && <RecordBoard items={items} select={select}/>}
    <ClockBar minute={minute} playing={playing} seek={seek} toggle={() => {
      if (!playing && minute === lastMinute) setMinute(firstMinute);
      setPlaying(!playing);
    }}/>
  </main>;
}
function App() {
  const [lang, setLang] = useState<Lang>("zh");
  return <Language.Provider value={lang}><Study lang={lang} setLang={setLang}/></Language.Provider>;
}
createRoot(document.getElementById("root")!).render(<App/>);
