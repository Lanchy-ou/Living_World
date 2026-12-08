import { Glyph } from "../controls/glyphs.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import { needThreshold } from "../panels/residentView.ts";
import type { WatchScene } from "../render3d/watch.ts";
import type { ReplayBundle } from "../replay/types.ts";
import { tickStamp } from "../watch/clock.ts";
import { activityIcon } from "../watch/cueModel.ts";
import { residentCard } from "../watch/resident.ts";
import { shirt, type People, type Person } from "./people.ts";
import { Letter, Portrait } from "./parts.tsx";
import { MiniCard } from "./Roster.tsx";

/** The face atlas has one row of five cells in this order (residents README). */
const cells = { calm: 0, happy: 1, hungry: 2, tired: 3, worried: 4 } as const;

/**
 * The resident card (frontend-design-v0.2 §5.3, §5.6): public state at the current tick.
 * The expression is a display of the recorded needs (§8.3) and says so.
 */
export function ResidentCard({ bundle, tick, person, people, scene, dead, language, onOpen }: {
  bundle: ReplayBundle; tick: number; person: Person; people: People; scene: WatchScene | undefined;
  dead: ReadonlySet<string>; language: Language; onOpen: (id: string) => void;
}) {
  const copy = messages[language];
  const card = residentCard(bundle, bundle.residents[person.index], tick, bundle.need_thresholds, language);
  const { need_thresholds: thresholds, condition_bounds: bounds } = bundle;
  const stamp = tickStamp(tick, bundle.clock, language);
  // A dead resident keeps the calm face, greyed: a body has no needs to show.
  const expression = card.alive ? cells[card.expression] : 0;
  const { intention, reasons } = card.ownWords;
  const others = [...people.values()].filter(other => other.id !== person.id);
  return (
    <section className="detail-board resident-board" aria-label={copy.resident} style={shirt(person)} data-resident={person.id}>
      <article className="resident-face" data-dead={!card.alive}>
        <header className="face-title">
          <Letter person={person} />
          <span>{card.controllerLabel}</span>
          <time title={copy.atTick(tick)}>{stamp.label}</time>
        </header>
        <figure className="cameo">
          <div><Portrait scene={scene} person={person} expression={expression} grey={!card.alive} tight={false}
            width={232} height={212} /></div>
        </figure>
        <h2 className="face-name">{card.name}</h2>
        <p className="face-note" data-expression={card.alive ? card.expression : "none"}>
          {card.alive ? copy.expressionCaption(card.expressionLabel) : copy.dead}
        </p>
        <div className="face-stats">
          <h3>{copy.needs}</h3>
          <div className="need-grid">
            {card.needs.map(({ key, label, value, low }) => {
              const threshold = needThreshold(key, thresholds);
              return (
                <div className="need" key={key} data-need={key} data-low={low}>
                  <span className="need-label"><Glyph name={key} size={15} />{label}</span>
                  <strong>{value}</strong>
                  <small>{copy.ofRange(bounds.max_value)}</small>
                  {low && <em>{card.lowLabel}</em>}
                  {threshold !== null && <small className="need-threshold" title={card.thresholdLabel}>≤ {threshold}</small>}
                </div>
              );
            })}
          </div>
          <p className="need-rule">
            {copy.lowRule(thresholds.urgent_satiety_below, thresholds.urgent_hydration_below, thresholds.urgent_stamina_below)}
          </p>
        </div>
        <footer className="face-action" data-action={card.action ?? "none"}>
          <Glyph name={card.action === null ? "wait" : activityIcon(card.action)} />
          <span>{copy.activity}</span><b>{card.actionLabel}</b>
        </footer>
      </article>
      <div className="resident-info">
        <section className="carried">
          <h3>{copy.carrying}</h3>
          <div className="carried-items">
            {card.fruitCount > 0 && <span className="token" data-item="fruit"><Glyph name="apple" /><b>{copy.fruitCount(card.fruitCount)}</b></span>}
            {card.canteenServings !== null && (
              <span className="token" data-item="canteen"><Glyph name="canteen" /><b>{copy.canteenServings(card.canteenServings)}</b></span>
            )}
            {card.fruitCount === 0 && card.canteenServings === null && <span className="token none">{copy.nothing}</span>}
          </div>
        </section>
        <section className="self-report" data-treatment="ownWords">
          <h3>{copy.ownWords}</h3>
          <dl>
            <div>
              <dt>{copy.intention}</dt>
              {intention === null ? <dd className="none">{copy.noIntention}</dd> :
                <dd><q>{intention.text}</q><time>{copy.sinceTick(intention.tick)}</time></dd>}
            </div>
            <div>
              <dt>{copy.reason}</dt>
              {reasons.length === 0 ? <dd className="none">{copy.noReason}</dd> :
                reasons.map((reason, i) => <dd key={i}><q>{reason.text}</q><time>{copy.atTick(reason.tick)}</time></dd>)}
            </div>
          </dl>
        </section>
        <section className="others">
          <h3>{copy.otherResidents}</h3>
          <div className="other-cards">
            {others.map(other => <MiniCard key={other.id} person={other} scene={scene} grey={dead.has(other.id)}
              current={false} language={language} onOpen={onOpen} />)}
          </div>
        </section>
      </div>
    </section>
  );
}
