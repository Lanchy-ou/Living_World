import { useState } from "react";
import { LOW_NEED, RESIDENTS, carryAt, lastSpoken, poseAt, type LogItem, type ResidentId } from "../../shared/scenario";
import positions from "../../../ui-cards/assets/anchors.json";
import { pigment, useCopy } from "./data";
import { actionMark, Icon } from "./icons";
import { Letter, MiniResident, Stack } from "./records";

export type Scale = keyof typeof positions;
export function MapPlate({ scale }: { scale: Scale }) {
  return <img className="map-plate" src={`/ui-cards/assets/${scale}.webp`} alt=""/>;
}
export function IslandCues({ minute, scale, select, record }: {
  minute: number; scale: Scale; select: (id: ResidentId) => void; record: () => void;
}) {
  const { s } = useCopy();
  const spoken = RESIDENTS.map(r => lastSpoken(r.id, minute)).filter((i): i is LogItem => !!i)
    .sort((a,b) => b.t - a.t)[0];
  return <>{RESIDENTS.map(r => {
    const [x,y] = positions[scale][r.letter as "E" | "M" | "R"];
    const action = poseAt(r.id, minute).action;
    const carry = carryAt(r.id, minute);
    const lowWater = r.needs.hydration < LOW_NEED;
    const description = [s.names[r.id], s.actions[action], lowWater && s.needs.hydration+" · "+s.low,
      carry.apples > 0 && s.apples+" ×"+carry.apples,
      carry.canteen && (carry.canteen === "full" ? s.canteenFull : s.canteenEmpty)].filter(Boolean).join(" / ");
    return <div className={`anchor anchor-${r.id}`} key={r.id} style={{ left: x+"%", top:y+"%", ...pigment(r.id) }}>
      <div className="pin"><button className="tag" onClick={() => select(r.id)} title={description} aria-label={description}>
        <Letter id={r.id}/><Icon name={actionMark[action]}/>
        {lowWater && <span className="low-pin"><Icon name="hydration"/>!</span>}
        {carry.apples > 0 && <Icon name="apple"/>}{carry.canteen && <Icon name="canteen"/>}
      </button>{spoken?.speaker === r.id && <button className="bubble" onClick={record}>
          <b>{s.names[r.id]} · {s.kind[spoken.kind]}</b><span>{s.texts[spoken.text]}</span></button>}</div>
    </div>;
  })}</>;
}
export function WatchTools({ items, scale, setScale, selected, select, record }: { items: LogItem[]; scale: Scale; selected: ResidentId;
  setScale: (scale: Scale) => void; select: (id: ResidentId) => void; record: () => void }) {
  const { s, tr } = useCopy();
  const [open, setOpen] = useState(true);
  const [history, setHistory] = useState(false);
  return <>
    <aside className={`watch-pile ${open ? "open" : ""}`}>
      <button className="pile-toggle" aria-expanded={open} onClick={() => setOpen(!open)}><Icon name="cards" size={21}/>
        {s.dialogue}<span>{items.length}</span><Icon name="down"/></button>
      {open && <>{items.length > 2 && <button className="older" aria-expanded={history} onClick={() => setHistory(!history)}>
        {history ? tr("收起较早记录", "Hide earlier cards") : tr("查看较早记录", "Show earlier cards")} · {items.length - 2}</button>}
        <Stack items={history ? items : items.slice(-2)} compact/><button className="read-pair" onClick={record}>
        {tr("艾拉与米娅", "Ella & Mia")}<Icon name="arrow"/></button></>}
    </aside>
    <div className="watch-hand"><span className="hand-caption">{s.residents}</span>
      <div>{RESIDENTS.map(r => <MiniResident key={r.id} id={r.id} selected={selected === r.id} onClick={() => select(r.id)}/>)}</div></div>
    <div className="zoom"><Icon name="zoom"/>{(["full","mid","close"] as const).map((v,i) =>
      <button key={v} aria-pressed={scale === v} onClick={() => setScale(v)}>{[s.fullIsland,s.midView,s.closeView][i]}</button>)}</div>
  </>;
}
