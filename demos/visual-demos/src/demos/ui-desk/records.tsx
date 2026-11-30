import { LOG, SESSION, clock, type LogItem } from "../../shared/scenario";
import { Icon, portrait, useWords } from "./objects";

function Terms({ item }: { item: LogItem }) {
  const { s } = useWords();
  const terms = item.terms!;
  return <span>{s.requestCard(s.names[terms.from], s.names[terms.to])} · {s.apples} ×{terms.quantity}</span>;
}

export function Entry({ item, detailed = false }: { item: LogItem; detailed?: boolean }) {
  const { s, label } = useWords();
  const { kind, speaker, addressee } = item;
  const parent = item.inReplyTo ? LOG.find(l => l.id === item.inReplyTo) : undefined;
  const broadcast = kind === "utterance" && !addressee;
  const record = kind === "agreement" || kind === "delivery";
  return <article className={`entry ${kind}`} data-entry={item.id}>
    <div className="entry-head"><time>{clock(item.t)}</time>
      {record ? <b className="seal"><Icon name={kind === "agreement" ? "agreement" : "delivery"}/>{s.kind[kind]}</b>
        : <><strong>{s.names[speaker]}</strong><span>{broadcast ? label("Broadcast", "公开发言") : s.kind[kind]}</span></>}
    </div>
    <p className={kind === "reply" || kind === "utterance" ? "hand voice" : "typed"}>{s.texts[item.text]}</p>
    {kind === "rule_utterance" && <div className="request"><Icon name="apple"/><b>{s.request}</b><Terms item={item}/></div>}
    {detailed && parent && <small>{s.replyTo(s.names[parent.speaker])} · {clock(parent.t)}</small>}
    {detailed && item.heardBy && <small>{s.heardBy} · {item.heardBy.map(id => s.names[id]).join(" / ")}</small>}
  </article>;
}

export function Notebook({ minute }: { minute: number }) {
  const { s, label } = useWords();
  const items = LOG.filter(item => item.kind !== "draft" && item.t <= minute);
  return <aside className="notebook">
    <i className="pencil" aria-hidden="true"/>
    <div className="book-heading"><Icon name="leaf"/><h2>{label("Field notebook", "观察手记")}</h2></div>
    <div className="notebook-feed">{items.map(item => <Entry key={item.id} item={item}/>)}{!items.length && <p>{s.notYet}</p>}</div>
    <a className="read-link" href="#dialogue">{label("Open pair record", "翻阅双人对话")}<Icon name="arrow"/></a>
  </aside>;
}

export function Dialogue({ minute, debug }: { minute: number; debug: boolean }) {
  const { s, label } = useWords();
  const [first, second] = SESSION.participants;
  const seen = LOG.filter(l => l.t <= minute);
  const pair = seen.filter(l => l.addressee && SESSION.participants.includes(l.speaker) && SESSION.participants.includes(l.addressee) && l.kind !== "delivery" && l.kind !== "draft");
  const independent = seen.filter(l => l.kind === "delivery" || (!l.addressee && l.kind === "utterance"));
  const failed = debug ? seen.filter(l => l.kind === "draft") : [];
  return <section className="spread">
    <div className="left-leaf">
      <div className="book-kicker"><Icon name="book"/>{label("Dialogue record", "对话记录")}</div>
      <h1>{s.names[first]} <i>&amp;</i> {s.names[second]}</h1>
      <div className="pair-photos">{SESSION.participants.map(id => <a href={`#resident/${id}`} className="photo" key={id}><img src={portrait(id)} alt={s.names[id]}/></a>)}</div>
      <dl className="people"><dt>{s.participants}</dt><dd>{SESSION.participants.map(id => s.names[id]).join(" / ")}</dd><dt>{s.listeners}</dt><dd>{SESSION.listeners.map(id => s.names[id]).join(" / ")}</dd></dl>
      <div className="separate"><h3>{label("Separate records", "独立记录")}</h3>
        {independent.map(item => <Entry key={item.id} item={item}/>)}
        {!independent.length && <p>{s.notYet}</p>}
      </div>
    </div>
    <div className="right-leaf">
      <div className="book-kicker"><span>{label("Pair thread", "双人往来")}</span><time>{clock(minute)}</time></div>
      <h2>{label("Conversation", "对话手记")}</h2>
      {pair.map(item => <Entry key={item.id} item={item} detailed/>)}
      {!pair.length && <p>{s.notYet}</p>}
      {failed.map(item => <div key={item.id} className="failure" data-failed><strong>{label("Speech the system recorded as failed", "系统记录为失败的发言")}</strong><p>{clock(item.t)} · {s.names[item.speaker]} → {s.names[item.addressee!]} · {s.texts[item.text]}</p></div>)}
    </div>
  </section>;
}
