import { LOW_NEED, RESIDENTS, SELF_REPORT, carryAt, clock, poseAt, residentById, type ResidentId } from "../../shared/scenario";
import { expression, pigment, portrait, useCopy } from "./data";
import { Icon, actionMark } from "./icons";
import { Letter, MiniResident } from "./records";

export function ResidentBoard({ id, minute, select }: { id: ResidentId; minute: number; select: (id: ResidentId) => void }) {
  const { s, tr } = useCopy();
  const resident = residentById(id);
  const action = poseAt(id, minute).action;
  const carry = carryAt(id, minute);
  const report = SELF_REPORT[id];
  return <section className="detail-board resident-board" style={pigment(id)}>
    <div className="resident-face">
      <header className="face-title"><Letter id={id}/><span>{tr("居民牌", "Resident card")}</span><Icon name="cards"/></header>
      <div className="cameo"><div><img src={portrait(id)} alt={s.names[id]}/></div></div>
      <h1>{s.names[id]}</h1><div className="control-type">{s[resident.control]}</div>
      <p className="face-note">{tr("表情依据需求数值", "Expression based on needs")} · {s.moods[expression(resident)]}</p>
      <section className="face-stats"><div className="rule-heading"><h2>{tr("需求数值", "Needs")}</h2><span>/ 100</span></div>
        <div className="need-grid">{(["satiety","hydration","stamina","health"] as const).map(key =>
          <div key={key} className={resident.needs[key] < LOW_NEED ? "need low" : "need"}>
            <span>{s.needs[key]}</span><strong><Icon name={key}/>{resident.needs[key]}</strong>
            {resident.needs[key] < LOW_NEED && <em>{s.low}</em>}
          </div>)}</div></section>
      <footer><Icon name={actionMark[action]}/>{s.actions[action]}</footer>
    </div>
    <div className="resident-info">
      <section><h2>{s.carrying}</h2><div className="inventory">
        {carry.apples > 0 && <span><Icon name="apple"/>{s.specimens.apple} <b>×{carry.apples}</b></span>}
        {carry.canteen && <span><Icon name="canteen"/>{carry.canteen === "full" ? s.canteenFull : s.canteenEmpty}</span>}
        {!carry.apples && !carry.canteen && <span>{s.nothing}</span>}</div></section>
      <section className="self-report"><div className="rule-heading"><h2>{tr("居民自述", "Resident’s own words")}</h2>
        {report && report.at <= minute && <time>{clock(report.at)}</time>}</div>
        {report && report.at <= minute ? <dl>{(["intent","reason"] as const).map(key =>
          <div key={key}><dt>{s[key]}</dt><dd>“{s.texts[report[key]]}”</dd></div>)}</dl> : <p>{s.noSelfReport}</p>}</section>
      <div className="other-cards">{RESIDENTS.filter(r => r.id !== id).map(r => <MiniResident id={r.id} key={r.id} onClick={() => select(r.id)}/>)}</div>
    </div>
  </section>;
}
