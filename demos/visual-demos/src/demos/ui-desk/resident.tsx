import { RESIDENTS, SELF_REPORT, carryAt, clock, poseAt, residentById, type ResidentId } from "../../shared/scenario";
import { expression, Icon, portrait, useWords } from "./objects";

export function ResidentFile({ id, minute, debug }: { id: ResidentId; minute: number; debug: boolean }) {
  const { s, label } = useWords();
  const resident = residentById(id);
  const face = expression(resident);
  const carry = carryAt(id, minute);
  const report = SELF_REPORT[id];
  const keys = Object.keys(resident.needs) as (keyof typeof resident.needs)[];
  return <section className="file-drawer">
    <nav className="file-tabs" aria-label={s.residents}>{RESIDENTS.map(r => <a href={`#resident/${r.id}`} key={r.id} aria-current={r.id === id ? "page" : undefined}>{r.letter}　{s.names[r.id]}</a>)}</nav>
    <div className="file-paper">
      <div className="identity">
        <div className="book-kicker"><Icon name="file"/>{label("Resident file", "居民档案")}</div>
        <h1>{s.names[id]}</h1>
        <div className="portrait-print"><i className="clip"/><img src={portrait(id, face)} alt={s.names[id]}/><span>{label("Based on needs", "依据需求值")} · {s.moods[face]}</span></div>
        <div className="control-stamp">{resident.control === "llm" ? s.llm : s.rule}{debug && ` · ID ${id}`}</div>
      </div>
      <div className="file-values"><div className="book-kicker">{s.condition}<time>{clock(minute)}</time></div>
        <h2>{label("Observation sheet", "观察记录")}</h2>
        <div className="need-grid">{keys.map(key => <div className="need" key={key}><label>{s.needs[key]}</label><b>{resident.needs[key]}<small> /100</small></b><div className="gauge"><i style={{width: resident.needs[key] + "%"}}/></div></div>)}</div>
        <dl className="facts"><dt>{s.doing}</dt><dd>{s.actions[poseAt(id, minute).action]}</dd><dt>{s.carrying}</dt><dd data-apples={carry.apples}>{[carry.apples ? `${s.apples} ×${carry.apples}` : "", carry.canteen ? (carry.canteen === "full" ? s.canteenFull : s.canteenEmpty) : ""].filter(Boolean).join(" · ") || s.nothing}</dd></dl>
        <div className="report"><h3>{label("Resident’s own words", "居民自述")}</h3>
          {report && report.at <= minute ? <><time>{clock(report.at)}</time><dl><dt>{s.intent}</dt><dd className="hand">{s.texts[report.intent]}</dd><dt>{s.reason}</dt><dd className="hand">{s.texts[report.reason]}</dd></dl></> : <p>{s.noSelfReport}</p>}
        </div>
      </div>
    </div>
  </section>;
}
