import { Glyph } from "../controls/glyphs.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import type { ReplayBundle } from "../replay/types.ts";
import { tickStamp } from "../watch/clock.ts";
import type { RecordThread, recordThreads } from "../watch/record.ts";
import { Entry } from "./Entry.tsx";
import type { People } from "./people.ts";
import { Letter } from "./parts.tsx";

/**
 * The full dialogue record (frontend-design-v0.2 §5.4): pair threads with their first and
 * last ticks, each broadcast apart, and the chosen thread's records in recorded order.
 */
export function DialogueRecord({ threads, selected, people, clock, language, onSelect }: {
  threads: ReturnType<typeof recordThreads>; selected: RecordThread | undefined; people: People;
  clock: ReplayBundle["clock"]; language: Language; onSelect: (key: string) => void;
}) {
  const copy = messages[language];
  const names = (thread: RecordThread) => thread.participants.map(id => people.get(id)!.name).join(" · ");
  const heard = (thread: RecordThread) =>
    thread.listeners.length === 0 ? copy.nobody : thread.listeners.map(id => people.get(id)!.name).join(", ");
  const span = ({ firstTick, lastTick }: RecordThread) => {
    const first = tickStamp(firstTick, clock, language).label;
    return firstTick === lastTick ? first : `${first} – ${tickStamp(lastTick, clock, language).label}`;
  };
  const row = (thread: RecordThread) => (
    <li key={thread.key}>
      <button type="button" className="thread" aria-current={thread === selected} data-thread={thread.key}
        onClick={() => onSelect(thread.key)}>
        <span className="thread-who">
          {thread.participants.map(id => <Letter key={id} person={people.get(id)!} />)}
          <b>{names(thread)}</b>
          {thread.broadcast && <span className="thread-to">{copy.toEveryone}</span>}
        </span>
        <span className="thread-facts">
          <span title={span(thread)}>{copy.tickSpan(thread.firstTick, thread.lastTick)}</span>
          <span>{copy.lineCount(thread.lineCount)}</span>
          <span><Glyph name="ear" size={14} />{copy.listeners} {heard(thread)}</span>
        </span>
      </button>
    </li>
  );
  return (
    <section className="detail-board record-board" aria-label={copy.dialogue}>
      <nav className="pair-side" aria-label={copy.threads}>
        <p className="mat-label"><Glyph name="cards" size={18} />{copy.dialogue}</p>
        <h3>{copy.pairRecord}</h3>
        {threads.pairs.length === 0 ? <p className="empty">{copy.noRecords}</p> :
          <ul className="thread-list">{threads.pairs.map(row)}</ul>}
        <h3>{copy.broadcasts}</h3>
        {threads.broadcasts.length === 0 ? <p className="empty">{copy.noRecords}</p> :
          <ul className="thread-list">{threads.broadcasts.map(row)}</ul>}
      </nav>
      <div className="record-side">
        {selected === undefined ? <p className="empty">{copy.noRecords}</p> : (
          <>
            <div className="pile-title">
              <h2>{selected.broadcast ? `${copy.broadcast} · ${names(selected)}` : names(selected)}</h2>
              <span>{span(selected)} · {copy.recordCount(selected.entries.length)}</span>
            </div>
            <dl className="party-list">
              <div><dt>{copy.participants}</dt><dd>{names(selected)}</dd></div>
              <div><dt>{copy.listeners}</dt><dd>{heard(selected)}</dd></div>
            </dl>
            <div className="stack" tabIndex={0} role="list" aria-label={copy.dialogue}>
              {selected.entries.map(entry => (
                <div role="listitem" key={entry.id}>
                  <Entry entry={entry} people={people} clock={clock} language={language} />
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </section>
  );
}
