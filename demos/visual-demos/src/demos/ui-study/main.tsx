import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { STRINGS, type Lang } from "../../shared/i18n";
import {
  DAY,
  MARKS,
  SESSION,
  START_TIME,
  clock,
  type ResidentId,
} from "../../shared/scenario";
import { Dialogue, ResidentCard, Watch } from "./observations";
import { Expressions, StyleBoard } from "./plates";
import { Icon, Time, label, routes, type View } from "./ui";
import "./study.css";

const start = SESSION.start - 5,
  end = SESSION.end + 5;
const routeNames = {
  zh: ["观察", "居民", "对话", "表情", "样式"],
  en: ["Watch", "Residents", "Dialogue", "Expressions", "Style board"],
};
const titles = {
  zh: ["岛屿观察", "居民档案", "果树旁的对话", "居民表情图谱", "材质与界面"],
  en: [
    "Island watch",
    "Resident profile",
    "Conversation by the fruit tree",
    "Resident expressions",
    "Materials & interface",
  ],
};
const subtitles = {
  zh: [
    "场次回放 · " + clock(start) + "–" + clock(end),
    "点击下方时间线可查看居民在该时刻的记录。",
    "发言按发生顺序排列。向后拖动时间线可回看早先的记录。",
    "CH-00 · 角色设定稿",
    "SL-02 · 取自黏土场景的画面",
  ],
  en: [
    "Session replay · " + clock(start) + "–" + clock(end),
    "Scrub the timeline to inspect this resident at another minute.",
    "Speech runs in time order. Scrub back to inspect an earlier record.",
    "CH-00 · Character design sheets",
    "SL-02 · Specimens cropped from the clay diorama",
  ],
};
function readView(): View {
  return routes.find((v) => v === location.hash.slice(1)) ?? "watch";
}
function App() {
  const [view, setView] = useState(readView);
  const [lang, setLang] = useState<Lang>("zh");
  const [selected, setSelected] = useState<ResidentId>("ella");
  const [minute, setMinute] = useState(START_TIME);
  const [debug, setDebug] = useState(false);
  const [playing, setPlaying] = useState(false);
  const s = STRINGS[lang],
    index = routes.indexOf(view);
  useEffect(() => {
    const update = () => setView(readView());
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  useEffect(() => {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.title = titles[lang][index] + " · Living Island";
  }, [lang, index]);
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(
      () => setMinute((t) => Math.min(end, t + 1)),
      1000,
    );
    return () => window.clearInterval(timer);
  }, [playing]);
  useEffect(() => {
    if (minute === end) setPlaying(false);
  }, [minute]);
  function togglePlay() {
    if (!playing && minute === end) setMinute(start);
    setPlaying(!playing);
  }
  function seek(t: number) {
    setMinute(t);
    setPlaying(false);
  }
  function openResident(id: ResidentId) {
    setSelected(id);
    location.hash = "resident";
  }
  const state = { lang, minute, selected, debug };
  return (
    <>
      <header className="mast">
        <a className="brand" href="#watch">
          <Icon name="island" />
          Living Island
        </a>
        <nav aria-label={s.demoNav}>
          {routes.map((v, i) => (
            <a
              href={"#" + v}
              key={v}
              aria-current={v === view ? "page" : undefined}
            >
              <Icon name={v} />
              {routeNames[lang][i]}
            </a>
          ))}
        </nav>
        <div className="locale">
          <Icon name="globe" />
          {(["zh", "en"] as const).map((l) => (
            <button
              key={l}
              lang={l}
              aria-pressed={l === lang}
              onClick={() => setLang(l)}
            >
              {l === "zh" ? "中文" : "EN"}
            </button>
          ))}
        </div>
      </header>
      <main>
        <div className="page-heading">
          <div>
            <h1>{titles[lang][index]}</h1>
            <p>{subtitles[lang][index]}</p>
          </div>
          <div className="page-tools">
            {(view === "watch" || view === "resident") && (
              <div className="segment">
                {([false, true] as const).map((v) => (
                  <button
                    key={String(v)}
                    aria-pressed={debug === v}
                    onClick={() => setDebug(v)}
                  >
                    {v ? s.debug : s.watch}
                  </button>
                ))}
              </div>
            )}
            <span className="fixture-label">
              <i />
              {s.demoData}
            </span>
          </div>
        </div>
        {view === "watch" && <Watch state={state} select={openResident} />}
        {view === "resident" && (
          <ResidentCard state={state} select={setSelected} />
        )}
        {view === "dialogue" && <Dialogue state={state} />}
        {view === "expressions" && <Expressions state={state} />}
        {view === "style" && <StyleBoard state={state} />}
      </main>
      <footer className="playback">
        <div className="clock-block">
          <small>
            {s.day(DAY)} · {s.daytime}
          </small>
          <Time t={minute} />
        </div>
        <div className="transport">
          <button
            disabled={minute === start}
            onClick={() => seek(minute - 1)}
            aria-label={label(lang, "上一分钟", "Previous minute")}
          >
            <Icon name="prev" />
          </button>
          <button
            className="play"
            onClick={togglePlay}
            aria-label={playing ? s.pause : s.play}
          >
            <Icon name={playing ? "pause" : "play"} />
          </button>
          <button
            disabled={minute === end}
            onClick={() => seek(minute + 1)}
            aria-label={label(lang, "下一分钟", "Next minute")}
          >
            <Icon name="next" />
          </button>
        </div>
        <div className="timeline">
          <div className="time-labels">
            <Time t={start} />
            <span>{s.timeline}</span>
            <Time t={end} />
          </div>
          <div className="time-track">
            <input
              aria-label={s.timeline}
              type="range"
              min={start}
              max={end}
              value={minute}
              onChange={(e) => seek(Number(e.target.value))}
              style={{
                background: `linear-gradient(to right,var(--forest) ${((minute - start) / (end - start)) * 100}%,var(--seam) 0)`,
              }}
            />
            <div className="marks">
              {MARKS.map((m) => (
                <button
                  key={m.ref}
                  className={"mark " + m.kind}
                  data-ref={m.ref}
                  style={{ left: ((m.t - start) / (end - start)) * 100 + "%" }}
                  onClick={() => seek(m.t)}
                  title={
                    clock(m.t) +
                    " · " +
                    s.kind[m.kind === "talk" ? "utterance" : m.kind]
                  }
                  aria-label={
                    clock(m.t) +
                    " · " +
                    s.kind[m.kind === "talk" ? "utterance" : m.kind]
                  }
                >
                  <i />
                </button>
              ))}
            </div>
          </div>
        </div>
        <div className="legend">
          {(["talk", "agreement", "delivery"] as const).map((k, i) => (
            <span key={k} className={k}>
              <i />
              {[s.legendTalk, s.legendAgreement, s.legendDelivery][i]}
            </span>
          ))}
        </div>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
