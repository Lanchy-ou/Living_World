import type { DialogueEntry, dialogueRecord } from "./dialogue.ts";

type Record = ReturnType<typeof dialogueRecord>;
export interface RecordThread {
  key: string;
  /** Two residents for a pair thread, the speaker alone for a broadcast. */
  participants: string[];
  broadcast: boolean;
  firstTick: number;
  lastTick: number;
  listeners: string[];
  lineCount: number;
  /** Lines, the agreements made from them and the deliveries between the pair, in order. */
  entries: DialogueEntry[];
}

const pairKey = (a: string, b: string) => JSON.stringify([a, b].sort());

/**
 * The full dialogue record as threads (frontend-design-v0.2 §5.4): one per pair of
 * residents, and each broadcast apart. An agreement joins the thread of its acceptance, a
 * delivery the thread of its two residents; a pair with deliveries only still gets a thread.
 */
export function recordThreads(record: Record) {
  const threads = new Map<string, RecordThread>();
  const home = new Map<string, RecordThread>();
  for (const { participants, firstTick, lastTick, lines, listeners } of record.threads) {
    const broadcast = participants.length === 1;
    const key = broadcast ? lines[0].id : pairKey(participants[0], participants[1]);
    const thread = { key, participants, broadcast, firstTick, lastTick, listeners, lineCount: lines.length, entries: [] };
    threads.set(key, thread);
    for (const line of lines) home.set(line.id, thread);
  }
  for (const entry of record.entries) {
    let thread: RecordThread;
    // Admission binds an agreement to its acceptance, a line spoken at the same tick.
    if (entry.kind === "talk") thread = home.get(entry.id)!;
    else if (entry.kind === "agreement") thread = home.get(entry.acceptanceId)!;
    else {
      const key = pairKey(entry.giver, entry.receiver);
      thread = threads.get(key) ?? { key, participants: [entry.giver, entry.receiver].sort(), broadcast: false,
        firstTick: entry.tick, lastTick: entry.tick, listeners: [], lineCount: 0, entries: [] };
      threads.set(key, thread);
    }
    thread.entries.push(entry);
    thread.firstTick = Math.min(thread.firstTick, entry.tick);
    thread.lastTick = Math.max(thread.lastTick, entry.tick);
  }
  const all = [...threads.values()];
  return { pairs: all.filter(t => !t.broadcast), broadcasts: all.filter(t => t.broadcast) };
}

/** The thread an entry is filed under. */
export function threadOf(threads: ReturnType<typeof recordThreads>, entryId: string) {
  return [...threads.pairs, ...threads.broadcasts].find(t => t.entries.some(e => e.id === entryId));
}
