import { useEffect, useRef, useState } from "react";
import { Glyph } from "../controls/glyphs.tsx";
import { messages, type Language } from "../i18n/watch.ts";
import type { ReplayBundle } from "../replay/types.ts";
import type { dialogueRecord } from "../watch/dialogue.ts";
import { Entry } from "./Entry.tsx";
import type { People } from "./people.ts";

/**
 * The dialogue card stack (frontend-design-v0.2 §5.1): the two newest public records up
 * to the current tick, newest at the bottom. Older records unfold above them.
 */
export function DialogueStack({ record, people, clock, language, onOpenRecord }: {
  record: ReturnType<typeof dialogueRecord>; people: People; clock: ReplayBundle["clock"]; language: Language;
  /** Open the full record at the thread of this entry (or at the newest thread). */
  onOpenRecord: (entryId: string | null) => void;
}) {
  const copy = messages[language];
  const [open, setOpen] = useState(true), [older, setOlder] = useState(false);
  const list = useRef<HTMLDivElement>(null);
  const { entries, latest } = record;
  const earlier = entries.length - latest.length;
  const shown = older ? entries : latest;
  const newest = entries.at(-1)?.id;
  useEffect(() => {
    // The newest record stays in view when the list grows or unfolds.
    const el = list.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [newest, older, open]);
  return (
    <aside className="watch-pile" aria-label={copy.dialogue} data-reserve="">
      <button type="button" className="pile-toggle" aria-expanded={open} onClick={() => setOpen(!open)}
        title={open ? copy.collapse : copy.expand}>
        <Glyph name="cards" size={20} />
        <span className="pile-title">{copy.dialogue}</span>
        <span className="pile-count" aria-label={copy.recordCount(entries.length)}>{entries.length}</span>
        <Glyph name="down" size={16} />
      </button>
      {open && (
        <>
          {earlier > 0 && (
            <button type="button" className="older" aria-expanded={older} onClick={() => setOlder(!older)}>
              {older ? copy.hideOlder : copy.showOlder(earlier)}
            </button>
          )}
          {entries.length === 0 ? <p className="empty">{copy.noRecords}</p> : (
            <div className="stack" ref={list} tabIndex={older ? 0 : undefined} role="list" aria-label={copy.dialogue}>
              {shown.map(entry => (
                <div role="listitem" key={entry.id}>
                  <Entry entry={entry} people={people} clock={clock} language={language} compact />
                </div>
              ))}
            </div>
          )}
          <button type="button" className="read-pair" onClick={() => onOpenRecord(newest ?? null)}>
            <span>{copy.openRecord}</span><Glyph name="arrow" size={16} />
          </button>
        </>
      )}
    </aside>
  );
}
