import { useState } from "react";
import { STRINGS, type Lang } from "../../shared/i18n";
import {
  LOG,
  SESSION,
  RESIDENTS,
  SELF_REPORT,
  SPOKEN,
  LOW_NEED,
  carryAt,
  clock,
  lastSpoken,
  poseAt,
  residentById,
  type LogItem,
  type ResidentId,
} from "../../shared/scenario";
import {
  Face,
  Icon,
  Tag,
  Terms,
  Time,
  Words,
  asset,
  authorText,
  kinds,
  label,
  type Study,
} from "./ui";

type Selection = (id: ResidentId) => void;
function Roster({ state, select }: { state: Study; select: Selection }) {
  const s = STRINGS[state.lang];
  return (
    <div className="roster">
      {RESIDENTS.map((r) => (
        <button key={r.id} className="roster-item" onClick={() => select(r.id)}>
          <Face resident={r} />
          <span>
            <strong>
              <Tag id={r.id} />
              {s.names[r.id]}
            </strong>
            <small>{s.actions[poseAt(r.id, state.minute).action]}</small>
          </span>
          <Icon name="next" />
        </button>
      ))}
    </div>
  );
}
const anchors = {
  full: { ella: [822, 434], mia: [852, 444], ryan: [744, 486] },
  close: { ella: [760, 330], mia: [896, 380], ryan: [408, 568] },
};
function IslandMap({ state, select }: { state: Study; select: Selection }) {
  const [scale, setScale] = useState<keyof typeof anchors>("full");
  const { lang, minute } = state;
  const s = STRINGS[lang];
  return (
    <div className="island-map">
      <div className="photo-plane">
        <img
          className="map-photo"
          src={asset("map-" + scale)}
          alt={label(lang, "黏土海岛场景", "Soft clay island diorama")}
        />
        {RESIDENTS.map((r) => {
          const [x, y] = anchors[scale][r.id];
          const words = lastSpoken(r.id, minute);
          const action = poseAt(r.id, minute).action;
          return (
            <div
              className={"map-point point-" + r.id}
              key={r.id}
              style={{
                left: (x / 1600) * 100 + "%",
                top: ((y - 64) / 936) * 100 + "%",
              }}
            >
              <button
                className="map-tag"
                onClick={() => select(r.id)}
                aria-label={s.names[r.id] + " · " + s.actions[action]}
                title={s.names[r.id] + " · " + s.actions[action]}
              >
                <Tag id={r.id} />
              </button>
              {action === "listening" && (
                <span className="map-listener">
                  <Icon name="listen" />
                  {s.actions[action]}
                </span>
              )}
              {words && (
                <div className="bubble">
                  <span>
                    {s.names[r.id]} · {s.kind[words.kind]}
                  </span>
                  <Words entry={words} lang={lang} />
                </div>
              )}
            </div>
          );
        })}
      </div>
      <div className="map-place">
        <Icon name="pin" />
        {s.place[SESSION.place]}
      </div>
      {state.debug && (
        <div className="map-debug">
          <b>{s.ids}</b>
          {RESIDENTS.map((r) => {
            const pose = poseAt(r.id, minute);
            return (
              <span key={r.id}>
                {r.letter} · {r.id} ({pose.x}, {pose.y})
              </span>
            );
          })}
        </div>
      )}
      <div className="map-zoom">
        {(["full", "close"] as const).map((v) => (
          <button
            key={v}
            aria-pressed={scale === v}
            onClick={() => setScale(v)}
          >
            {v === "full" ? s.fullIsland : s.closeView}
          </button>
        ))}
      </div>
    </div>
  );
}

function Recipient({ entry, lang }: { entry: LogItem; lang: Lang }) {
  const s = STRINGS[lang];
  return (
    <small className="heard">
      <Icon name="listen" />
      {s.heardBy} · {entry.heardBy?.map((id) => s.names[id]).join(" / ")}
    </small>
  );
}
function LogRow({
  entry,
  lang,
  compact = false,
}: {
  entry: LogItem;
  lang: Lang;
  compact?: boolean;
}) {
  const s = STRINGS[lang];
  const world = entry.kind === "agreement" || entry.kind === "delivery";
  const quoted = entry.inReplyTo && LOG.find((e) => e.id === entry.inReplyTo);
  return (
    <article
      className={"log-row " + entry.kind + (compact ? " compact" : "")}
      data-kind={entry.kind}
    >
      <div className="log-meta">
        <Icon name={kinds[entry.kind]} />
        <b>
          {entry.kind === "utterance"
            ? label(lang, "LLM 原话", "LLM speech")
            : s.kind[entry.kind]}
        </b>
        <Time t={entry.t} />
      </div>
      {world ? (
        <>
          <h3>
            {entry.kind === "agreement"
              ? label(lang, "承诺交付", "Promised transfer")
              : label(lang, "交付完成", "Transfer completed")}
          </h3>
          <Terms entry={entry} lang={lang} />
        </>
      ) : (
        <>
          <div className="speaker">
            <strong>{s.names[entry.speaker]}</strong>
            <small>
              {entry.addressee ? s.to(s.names[entry.addressee]) : s.toEveryone}
            </small>
          </div>
          {quoted && !compact && (
            <blockquote>
              <span>
                {s.replyTo(s.names[quoted.speaker])} · {clock(quoted.t)} ·{" "}
                {s.kind[quoted.kind]}
              </span>
              <Words entry={quoted} lang={lang} />
            </blockquote>
          )}
          <p>
            <Words entry={entry} lang={lang} />
          </p>
          {entry.kind === "rule_utterance" && (
            <div className="request-slip" data-kind="request">
              <b>
                <Icon name="request" />
                {label(lang, "请求条款", "Request terms")}
              </b>
              <Terms entry={entry} lang={lang} />
            </div>
          )}
          <Recipient entry={entry} lang={lang} />
        </>
      )}
    </article>
  );
}
export function Watch({ state, select }: { state: Study; select: Selection }) {
  const { lang, minute } = state;
  const s = STRINGS[lang];
  const visible = LOG.filter((e) => e.t <= minute && e.kind !== "draft");
  const latest = visible.slice(-2).reverse();
  const report = SELF_REPORT[state.selected];
  return (
    <div className="watch-layout">
      <div className="map-stack">
        <IslandMap state={state} select={select} />
        <section className="roster-section">
          <h2>
            {s.residents} <small>· {RESIDENTS.length}</small>
          </h2>
          <Roster state={state} select={select} />
        </section>
      </div>
      <aside className="public-rail panel">
        <div className="section-head">
          <Icon name="dialogue" />
          <h2>{label(lang, "公开记录", "Public record")}</h2>
        </div>
        <div className="session-line">
          <Icon name="pin" />
          {s.place[SESSION.place]}
        </div>
        <div className="rail-feed">
          {latest.map((e) => (
            <LogRow key={e.id} entry={e} lang={lang} compact />
          ))}
          {!visible.length && <p className="empty">{s.notYet}</p>}
        </div>
        <a href="#dialogue" className="rail-link">
          {s.dialogueDetail}
          <Icon name="right" />
        </a>
        <section className="watch-report">
          <div className="section-head">
            <Tag id={state.selected} />
            <h3>
              {s.names[state.selected]} ·{" "}
              {label(lang, "居民自述", "Own account")}
            </h3>
            {report && report.at <= minute && <Time t={report.at} />}
          </div>
          {report && report.at <= minute ? (
            <dl>
              {(["intent", "reason"] as const).map((k) => (
                <div key={k}>
                  <dt>{s[k]}</dt>
                  <dd>{authorText(report[k])}</dd>
                </div>
              ))}
            </dl>
          ) : (
            <p className="empty">{s.noSelfReport}</p>
          )}
          {state.debug && (
            <small>
              {label(
                lang,
                "引用记忆 · 未记录",
                "Cited memories · None recorded",
              )}
            </small>
          )}
        </section>
      </aside>
    </div>
  );
}

export function ResidentCard({
  state,
  select,
}: {
  state: Study;
  select: Selection;
}) {
  const { lang, minute, selected, debug } = state;
  const s = STRINGS[lang],
    r = residentById(selected),
    carry = carryAt(selected, minute);
  const report = SELF_REPORT[selected];
  const recent = SPOKEN.filter((e) => e.speaker === selected && e.t <= minute)
    .slice(-2)
    .reverse();
  return (
    <div className="resident-page">
      <aside className="identity panel">
        <div className="character-art">
          <img
            src={asset(
              selected === "ella" ? "clay-ella" : "portrait-" + selected,
            )}
            alt={s.names[selected]}
          />
        </div>
        <div className="identity-name">
          <Tag id={selected} />
          <h2>{s.names[selected]}</h2>
        </div>
        <p>
          {s[r.control]} · {s.actions[poseAt(selected, minute).action]}
        </p>
        <div className="picker">
          {RESIDENTS.map((p) => (
            <button
              key={p.id}
              aria-pressed={selected === p.id}
              onClick={() => select(p.id)}
            >
              {s.names[p.id]}
            </button>
          ))}
        </div>
      </aside>
      <div className="resident-record">
        <section className="panel condition">
          <h2>{s.condition}</h2>
          <div className="needs">
            {(Object.keys(r.needs) as (keyof typeof r.needs)[]).map((key) => (
              <div className="need" key={key}>
                <div>
                  {s.needs[key]} <b>{r.needs[key]}</b>
                </div>
                <meter
                  min="0"
                  max="100"
                  value={r.needs[key]}
                  aria-label={s.needs[key]}
                />
                {r.needs[key] < LOW_NEED && <small>{s.low}</small>}
              </div>
            ))}
          </div>
          <h3>{s.carrying}</h3>
          <div className="inventory" data-apples={carry.apples}>
            {carry.apples > 0 && (
              <span>
                <Icon name="apple" />
                {s.apples} ×{carry.apples}
              </span>
            )}
            {carry.canteen && (
              <span>
                <Icon name="bottle" />
                {carry.canteen === "full" ? s.canteenFull : s.canteenEmpty}
              </span>
            )}
            {!carry.apples && !carry.canteen && s.nothing}
          </div>
        </section>
        <section className="panel report">
          <div className="section-head">
            <Icon name="resident" />
            <h2>{label(lang, "居民自述", "Resident’s own account")}</h2>
            {report && report.at <= minute && <Time t={report.at} />}
          </div>
          {report && report.at <= minute ? (
            <dl>
              {(["intent", "reason"] as const).map((k) => (
                <div key={k}>
                  <dt>{s[k]}</dt>
                  <dd>{authorText(report[k])}</dd>
                </div>
              ))}
            </dl>
          ) : (
            <p className="empty">{s.noSelfReport}</p>
          )}
          {debug && (
            <p className="debug-note">
              {label(
                lang,
                "引用记忆 · 此演示未记录引用。",
                "Cited memories · No citations recorded in this fixture.",
              )}
            </p>
          )}
        </section>
      </div>
      <section className="panel recent">
        <h2>{label(lang, "最近的公开发言", "Recent public speech")}</h2>
        {recent.map((e) => (
          <LogRow key={e.id} entry={e} lang={lang} compact />
        ))}
        {!recent.length && <p className="empty">{s.noWords}</p>}
      </section>
    </div>
  );
}

export function Dialogue({ state }: { state: Study }) {
  const { lang, minute } = state,
    s = STRINGS[lang];
  const visible = LOG.filter((e) => e.t <= minute);
  const speech = SPOKEN.filter((e) => e.t <= minute);
  const world = visible.filter(
    (e) => e.kind === "agreement" || e.kind === "delivery",
  );
  const drafts = visible.filter((e) => e.kind === "draft");
  return (
    <div className="dialogue-page">
      <div className="session-strip">
        <strong>
          <Icon name="pin" />
          {s.place[SESSION.place]}
        </strong>
        <span>
          <Icon name="clock" />
          <Time t={SESSION.start} /> – <Time t={SESSION.end} />
        </span>
        <span>
          {s.participants}{" "}
          <b>{SESSION.participants.map((id) => s.names[id]).join(" / ")}</b>
        </span>
        <span>
          {s.listeners}{" "}
          <b>{SESSION.listeners.map((id) => s.names[id]).join(" / ")}</b>
        </span>
      </div>
      <div className="dialogue-columns">
        <section className="transcript panel">
          <h2>{label(lang, "公开发言", "Public speech")}</h2>
          {speech.map((e) => (
            <LogRow key={e.id} entry={e} lang={lang} />
          ))}
          {!speech.length && <p className="empty">{s.noWords}</p>}
        </section>
        <div className="outcomes">
          <section className="exchange panel">
            <h2>{label(lang, "交换记录", "Exchange record")}</h2>
            {world.map((e) => (
              <LogRow key={e.id} entry={e} lang={lang} />
            ))}
            {!world.length && <p className="empty">{s.notYet}</p>}
          </section>
          <section className="drafts">
            <div className="section-head">
              <Icon name="draft" />
              <h2>{label(lang, "观察者专属", "Observer only")}</h2>
            </div>
            {drafts.map((e) => (
              <article data-kind="draft" key={e.id}>
                <div className="log-meta">
                  <b>{s.kind.draft}</b>
                  <Time t={e.t} />
                </div>
                <small>
                  {s.names[e.speaker]} · {s.to(s.names[e.addressee!])}
                </small>
                <p>{authorText(e.text)}</p>
                <small>{s.draftSource}</small>
              </article>
            ))}
            {!drafts.length && (
              <p className="empty">
                {label(lang, "此刻没有草稿。", "No drafts at this minute.")}
              </p>
            )}
          </section>
        </div>
      </div>
    </div>
  );
}
