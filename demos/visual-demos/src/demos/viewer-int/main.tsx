import { useEffect, useState, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import { DAY, LOG, MARKS, RESIDENTS, clock, type ResidentId } from "../../shared/scenario";
import type { Lang } from "../../shared/i18n";
import { Language, firstMinute, lastMinute, useCopy } from "./data";
import { Icon } from "./icons";
import { RecordBoard } from "./records";
import { ResidentBoard } from "./resident";
import { IslandCues, WatchTools } from "./watch";
import { cameraView, setCamera, type Scale } from "./environment";
import { transport } from "./transport";
import "./fonts.css";
import "./table.css";

function Emblem() {
  return <svg className="emblem" width="46" height="52" viewBox="0 0 46 52" aria-hidden="true">
    <path d="M23 2 43 12v26L23 50 3 39V13Z" stroke="currentColor" fill="none" strokeWidth="1.6" />
    <path d="m23 6 16 8v21l-16 10L7 36V15Z" stroke="currentColor" fill="none" strokeWidth=".8" />
    <circle cx="28" cy="18" r="4" fill="currentColor" />
    <path d="m9 30 9-11 6 7 4-3 9 8-14 8Z" fill="currentColor" />
    <path d="m14 31 9 4 10-4m-14-8 2 5" fill="none" stroke="#1b353a" strokeWidth="1.6" />
  </svg>;
}

function ClockBar() {
  const { s, tr } = useCopy();
  const { minute, speed, playing } = useSyncExternalStore(transport.subscribe, transport.snapshot);
  const display = (n: number) => n === lastMinute ? "24:00" : clock(n);
  const pct = (n: number) => 100 * n / lastMinute + "%";
  return <footer className="clock-bar"><div className="clock-day"><Icon name="sun" size={21} />{s.day(DAY)}</div>
    <strong className="clock">{display(minute)}</strong>
    <div className="transport">
      <button onClick={() => transport.seek(minute - 1)} disabled={minute === 0} aria-label={tr("后退一分钟", "Back one minute")}>−</button>
      <button className="play" onClick={transport.toggle} aria-label={playing ? s.pause : s.play}><Icon name={playing ? "pause" : "play"} /></button>
      <button onClick={() => transport.seek(minute + 1)} disabled={minute === lastMinute} aria-label={tr("前进一分钟", "Forward one minute")}>+</button>
    </div>
    <div className="rates">{[1, 4, 16].map(n => <button key={n} aria-pressed={n === speed} onClick={() => transport.rate(n)}>{n}×</button>)}</div>
    <div className="timeline"><div className="hours">{[0, 6, 12, 18, 24].map(h => <time key={h} style={{ left: pct(h * 60) }}>{String(h).padStart(2, "0")}:00</time>)}</div>
      <input aria-label={s.timeline} aria-valuetext={display(minute)} type="range" min={firstMinute} max={lastMinute} value={minute} onChange={e => transport.seek(+e.target.value)}
        style={{ background: "linear-gradient(to right,#d9b779 " + pct(minute) + ",#7d928e " + pct(minute) + ")" }} />
      <div className="marks">{MARKS.map((m, i) => {
        const offset = (i - (MARKS.length - 1) / 2) * 17;
        const label = clock(m.t) + " · " + ({ talk: s.legendTalk, agreement: s.legendAgreement, delivery: s.legendDelivery }[m.kind]);
        return <button key={m.ref} className={"mark " + m.kind} style={{ left: "calc(" + pct(m.t) + " + " + offset + "px)" }} title={label}
          aria-label={label} onClick={() => transport.seek(m.t)}><svg className="mark-foot" aria-hidden="true">
            <line x1="50%" y1="9" x2={32 - offset} y2="0" /></svg><Icon name={m.kind === "talk" ? "speaking" : m.kind} size={14} /></button>;
      })}</div></div></footer>;
}

function route() {
  const [page, id] = location.hash.slice(1).split("/");
  return {
    page: ["resident", "dialogue"].includes(page) ? page : "watch",
    id: RESIDENTS.find(r => r.id === id)?.id
  };
}
function Study({ lang, setLang }: { lang: Lang; setLang: (v: Lang) => void }) {
  const { s, tr } = useCopy();
  const [view, setView] = useState(route);
  const [selected, setSelected] = useState<ResidentId>(view.id ?? "ella");
  const [debug, setDebug] = useState(false);
  const { minute } = useSyncExternalStore(transport.subscribe, transport.snapshot);
  const [scale, setScale] = useState<Scale>("full");
  const changeScale = (v: Scale) => { setCamera(v); setScale(v); };
  useEffect(() => {
    const sync = () => setScale(cameraView.scale);
    window.addEventListener("viewer-zoom", sync);
    return () => window.removeEventListener("viewer-zoom", sync);
  }, []);
  useEffect(() => {
    const sync = () => {
      const next = route();
      setView(next);
      if (next.id) setSelected(next.id);
    };
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);
  useEffect(() => { document.documentElement.lang = lang === "zh" ? "zh-CN" : "en"; }, [lang]);
  const select = (id: ResidentId) => { location.hash = "resident/" + id; };
  const record = () => { location.hash = "dialogue"; };
  const items = LOG.filter(i => i.t <= minute && (debug || i.kind !== "draft"));
  return <main data-debug={debug} className={`table ${view.page === "watch" ? "is-watch" : "is-detail"}`}>
    {view.page === "watch" && <IslandCues minute={minute} debug={debug} select={select} record={record} />}
    <div className="edge-light" />
    <header className="mast"><a className="brand" href="#watch" aria-label={s.views[0]}><Emblem /><span><b>Living Island</b>
      <small>{tr("岛屿观察", "Island watch")}<i /> {s.demoData}</small></span></a>
      <div className="mast-tools">{view.page !== "watch" && <a className="map-return" href="#watch"><Icon name="back" />{s.fullIsland}</a>}
        <div className="switch"><button aria-pressed={!debug} onClick={() => setDebug(false)}><Icon name="eye" />{s.watch}</button>
          <button aria-pressed={debug} onClick={() => setDebug(true)}><Icon name="debug" />{s.debug}</button></div>
        <div className="switch languages">{(["zh", "en"] as const).map(l =>
          <button key={l} lang={l} aria-pressed={lang === l} onClick={() => setLang(l)}>{l === "zh" ? "中文" : "EN"}</button>)}</div></div></header>
    {view.page === "watch" && <WatchTools items={items} scale={scale} setScale={changeScale} selected={selected} select={select} record={record} />}
    {view.page === "resident" && <ResidentBoard id={selected} minute={minute} select={select} />}
    {view.page === "dialogue" && <RecordBoard items={items} select={select} />}
    <ClockBar />
  </main>;
}
function App() {
  const [lang, setLang] = useState<Lang>("zh");
  return <Language.Provider value={lang}><Study lang={lang} setLang={setLang} /></Language.Provider>;
}
createRoot(document.getElementById("root")!).render(<App />);
