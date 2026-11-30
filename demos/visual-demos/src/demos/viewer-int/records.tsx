import { LOG, SESSION, clock, residentById, type ItemKind, type LogItem, type ResidentId } from "../../shared/scenario";
import { Icon, type Mark } from "./icons";
import { pigment, useCopy } from "./data";

export const entryMark: Record<ItemKind, Mark> = {
  utterance: "speaking", rule_utterance: "request", reply: "reply",
  agreement: "agreement", delivery: "delivery", draft: "failed",
};
export function Letter({ id }: { id: ResidentId }) {
  return <span className="letter" style={pigment(id)}>{residentById(id).letter}</span>;
}
export function Terms({ terms }: { terms: NonNullable<LogItem["terms"]> }) {
  const { s } = useCopy();
  return <div className="terms"><span><Icon name={terms.item}/><b>×{terms.quantity}</b> {s.specimens[terms.item]}</span>
    <span className="parties">{s.names[terms.from]} <Icon name="arrow"/> {s.names[terms.to]}</span></div>;
}
export function Entry({ item, small = false }: { item: LogItem; small?: boolean }) {
  const { s, tr } = useCopy();
  const { kind, speaker, addressee, heardBy, inReplyTo } = item;
  const title = { ...s.kind, utterance: tr("LLM 公开发言", "LLM speech"), reply: tr("LLM 原话回复", "LLM reply"),
    draft: tr("系统记录的发言失败", "Speech the system recorded as failed"),
    delivery: tr("独立转移凭证", "Transfer receipt") }[kind];
  const quoted = inReplyTo && LOG.find(line => line.id === inReplyTo);
  return <article className={`entry ${kind} ${small ? "compact" : ""}`} data-kind={kind} data-minute={item.t} style={pigment(speaker)}>
    <header><span className="type-icon"><Icon name={entryMark[kind]}/></span><strong>{title}</strong><time>{clock(item.t)}</time></header>
    <div className="entry-body">
      {(!item.terms || kind === "rule_utterance") && <div className="speaker"><Letter id={speaker}/>
        <b>{s.names[speaker]}</b><span>{addressee ? s.to(s.names[addressee]) : s.toEveryone}</span></div>}
      {quoted && !small && <div className="quote-link"><Icon name="reply"/>{s.kind[quoted.kind]} · {clock(quoted.t)} · {s.texts[quoted.text]}</div>}
      {(!item.terms || kind === "rule_utterance") &&
        <p className={kind === "utterance" || kind === "reply" ? "verbatim" : ""}>{s.texts[item.text]}</p>}
      {item.terms && <Terms terms={item.terms}/>}
    </div>
    {!small && <footer>{heardBy ? <><Icon name="ear"/>{s.heardBy} · {heardBy.map(id => s.names[id]).join(" / ")}</> :
      kind === "draft" ? tr("调试专用 · 未公开", "Debug only · never public") :
      kind === "agreement" ? tr("双方达成的承诺", "Promise between parties") :
      tr("世界记录 · 独立物品转移", "World record · independent transfer")}</footer>}
  </article>;
}
export function Stack({ items, compact = false }: { items: LogItem[]; compact?: boolean }) {
  const { tr } = useCopy();
  return <div className="stack" tabIndex={0} aria-label={tr("按时间排列的卡牌", "Cards in chronological order")}>
    {items.length ? items.map(item => <Entry key={item.id} item={item} small={compact}/>) :
      <p className="empty">{tr("此刻暂无记录", "No entries at this time")}</p>}
  </div>;
}
export function MiniResident({ id, onClick, selected = false }: { id: ResidentId; onClick: () => void; selected?: boolean }) {
  const { s } = useCopy();
  return <button className="mini" style={pigment(id)} onClick={onClick} data-resident={id} aria-current={selected || undefined}>
    <img src={`/viewer-int/assets/${id}-calm.webp`} alt=""/><span className="mini-name">{s.names[id]}</span><Letter id={id}/>
  </button>;
}

export function RecordBoard({ items, select }: { items: LogItem[]; select: (id: ResidentId) => void }) {
  const { s, tr } = useCopy();
  const pair = SESSION.participants;
  const pairItems = items.filter(i => pair.includes(i.speaker) && i.addressee && pair.includes(i.addressee));
  const listeners = SESSION.listeners.filter(id => items.some(i => i.heardBy?.includes(id)));
  const nearby = items.filter(i => i.addressee === null);
  const failed = items.filter(i => i.kind === "draft");
  return <section className="detail-board record-board">
    <div className="pair-side">
      <div className="mat-label"><Icon name="cards"/>{s.dialogue}</div>
      <h1>{pair.map(id => s.names[id]).join(" & ")}</h1>
      <div className="pair-hand">{pair.map(id => <MiniResident key={id} id={id} onClick={() => select(id)}/>)}</div>
      <dl className="party-list"><div><dt>{s.participants}</dt><dd>{pair.map(id => s.names[id]).join(" / ")}</dd></div>
        <div><dt>{s.listeners}</dt><dd>{listeners.map(id => s.names[id]).join(" / ") || "—"}</dd></div></dl>
      {nearby.map(i => <details className="aside-entry" key={i.id}><summary><Icon name="speaking"/>{tr("附近广播", "Nearby broadcast")}<time>{clock(i.t)}</time></summary><Entry item={i}/></details>)}
      {failed.map(i => <details className="aside-entry" key={i.id} open><summary><Icon name="failed"/>{tr("调试记录", "Debug record")}<time>{clock(i.t)}</time></summary><Entry item={i}/></details>)}
    </div>
    <div className="record-side"><header className="pile-title"><h2>{tr("双方记录", "Pair record")}</h2>
      <span>{pairItems.length} {tr("张牌", "cards")}</span></header><Stack items={pairItems}/></div>
  </section>;
}
