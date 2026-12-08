import { Glyph, type GlyphName } from "../controls/glyphs.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import type { ReplayBundle } from "../replay/types.ts";
import { tickStamp } from "../watch/clock.ts";
import type { DialogueEntry, lineContent, termsSlip } from "../watch/dialogue.ts";
import type { People } from "./people.ts";
import { Letter } from "./parts.tsx";

type Line = ReturnType<typeof lineContent>;
type Slip = ReturnType<typeof termsSlip>;
interface Shared { people: People; language: Language }

/** A lined slip with the recorded terms: who owes whom, what, and by when (§5.4). */
function TermsSlip({ terms, people, language }: Shared & { terms: Slip }) {
  const copy = messages[language];
  return (
    <div className="terms" data-treatment="terms">
      <span className="terms-label">{copy.terms}</span>
      <span className="terms-parties">
        <span title={copy.promisor}>{people.get(terms.promisor_id)!.name}</span>
        <Glyph name="arrow" size={14} />
        <span title={copy.promisee}>{people.get(terms.promisee_id)!.name}</span>
      </span>
      <span className="terms-what">{terms.obligation}</span>
      {terms.due !== null && <span className="terms-due">{terms.due}</span>}
    </div>
  );
}

/**
 * The words of a line in their treatment: a quote, a labelled template, or nothing. A
 * template line names its act only: its terms follow on their own slip.
 */
function Words({ line, language }: { line: Line; language: Language }) {
  const { words } = line;
  if (words.treatment === "verbatim")
    return <p className="words" data-treatment="verbatim"><q>{words.text}</q></p>;
  if (words.treatment === "template") return (
    <p className="words" data-treatment="template">
      <span className="template-label">{words.label}</span>{messages[language].templateText[line.act]}
    </p>
  );
  // An empty model line shows its act (in the header) and its terms only.
  return null;
}

function lineIcon(line: Line, reply: boolean): GlyphName {
  return reply ? "reply" : line.act === "propose" ? "request" : "speaking";
}

/** One record of the dialogue stack or the full record, in its §5.4 treatment. */
export function Entry({ entry, people, language, clock, compact = false }: Shared & {
  entry: DialogueEntry; clock: ReplayBundle["clock"]; compact?: boolean;
}) {
  const copy = messages[language];
  const stamp = tickStamp(entry.tick, clock, language);
  const time = <time title={copy.atTick(entry.tick)}>{stamp.label}</time>;
  const size = compact ? " compact" : "";
  if (entry.kind === "agreement") {
    return (
      <article className={"entry agreement" + size} data-treatment="agreement" data-entry={entry.id}>
        <header><span className="type-icon"><Glyph name="agreement" /></span><strong>{copy.agreement}</strong>{time}</header>
        <div className="entry-body">
          <p className="stamp">{entry.label}</p>
          <TermsSlip terms={entry.terms} people={people} language={language} />
        </div>
      </article>
    );
  }
  if (entry.kind === "delivery") {
    const giver = people.get(entry.giver)!, receiver = people.get(entry.receiver)!;
    return (
      <article className={"entry delivery" + size} data-treatment="delivery" data-entry={entry.id}>
        <header><span className="type-icon"><Glyph name="delivery" /></span><strong>{entry.label}</strong>{time}</header>
        <div className="entry-body">
          <dl className="receipt">
            <div><dt>{copy.giver}</dt><dd><Letter person={giver} />{giver.name}</dd></div>
            <div><dt>{copy.receiver}</dt><dd><Letter person={receiver} />{receiver.name}</dd></div>
            <div><dt>{copy.item}</dt><dd>{entry.quantity} × {entry.archetypeId} <span className="item-id">{entry.itemId}</span></dd></div>
          </dl>
        </div>
      </article>
    );
  }
  const speaker = people.get(entry.speaker)!;
  const source = entry.reply?.line;
  return (
    <article className={"entry talk" + size} data-treatment={entry.words.treatment} data-origin={entry.origin}
      data-entry={entry.id}>
      <header>
        <span className="type-icon"><Glyph name={lineIcon(entry, source !== undefined)} /></span>
        <strong>{entry.actLabel}</strong>{time}
      </header>
      <div className="entry-body">
        <p className="speaker">
          <Letter person={speaker} /><b>{speaker.name}</b>
          <span>{entry.addressee === null ? copy.toEveryone : copy.to(people.get(entry.addressee)!.name)}</span>
        </p>
        {source && (
          <blockquote className="quote-link" data-treatment="reply">
            <span className="quote-who"><Glyph name="reply" size={14} />{copy.reply} {people.get(source.speaker)!.name} · {source.actLabel}</span>
            <Words line={source} language={language} />
            {source.terms && <TermsSlip terms={source.terms} people={people} language={language} />}
          </blockquote>
        )}
        <Words line={entry} language={language} />
        {entry.terms && <TermsSlip terms={entry.terms} people={people} language={language} />}
      </div>
      <footer>
        <Glyph name="ear" size={15} />
        {entry.listeners.length === 0 ? <span className="heard-by">{copy.nobody}</span> : (
          <>
            <span>{copy.listeners}</span>
            <span className="heard-by">{entry.listeners.map(id => people.get(id)!.name).join(", ")}</span>
          </>
        )}
      </footer>
    </article>
  );
}
