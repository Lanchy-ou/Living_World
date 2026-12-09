import type { SpeechAct, SpeechOrigin, Terms } from "../api/generated/display-v3.ts";
import { defaultLanguage, messages, type Language } from "../i18n/watch.ts";
import { isDelivery, type Spoken } from "../panels/eventView.ts";
import type { ReplayBundle } from "../replay/types.ts";

export function termsSlip(terms: Terms, language: Language = defaultLanguage) {
  const copy = messages[language];
  const what = terms.what;
  let obligation: string;
  switch (what.kind) {
    case "give_item": {
      const item = what.item;
      obligation = copy.give_item(
        "item_id" in item ? item.item_id : `${item.quantity} × ${item.archetype_id}`,
      );
      break;
    }
    case "return_item":
      obligation = copy.return_item(what.item_id);
      break;
    case "be_at":
      obligation = copy.be_at(what.position.x, what.position.y);
      break;
    case "contribute":
      obligation = copy.contribute(what.process_id, what.work_ticks);
      break;
  }
  const due = terms.due_tick === null ? null : copy.due(terms.due_tick);
  return {
    treatment: "terms" as const,
    ...terms,
    obligation,
    due,
    text: [`${terms.promisor_id} → ${terms.promisee_id}`, obligation, due].filter(Boolean).join(" · "),
  };
}

type Words =
  | { treatment: "verbatim"; text: string }
  | { treatment: "template"; label: string; text: string }
  | { treatment: "actOnly" };

interface LineContent {
  id: string;
  tick: number;
  seq: number;
  speaker: string;
  addressee: string | null;
  origin: SpeechOrigin;
  act: SpeechAct;
  actLabel: string;
  terms: ReturnType<typeof termsSlip> | null;
  words: Words;
}

// Shared by the record, reply insets and the map bubble renderer.
export function lineContent(line: Spoken, language: Language = defaultLanguage): LineContent {
  const copy = messages[language];
  const { text, terms, speech_act: act } = line.payload;
  const slip = terms && termsSlip(terms, language);
  let words: Words;
  if (text !== "") words = { treatment: "verbatim", text };
  else if (line.speech_origin === "model") words = { treatment: "actOnly" };
  else
    words = {
      treatment: "template",
      // A script resident's line is the script's, never a model's (display-envelope-v0.3 §4).
      label: line.speech_origin === "script" ? copy.scriptTemplate : copy.template,
      text: [copy.templateText[act], slip?.text].filter(Boolean).join(" · "),
    };
  return {
    id: line.event_id,
    tick: line.tick,
    seq: line.seq_in_tick,
    speaker: line.actor_id!,
    addressee: line.payload.addressee_id,
    origin: line.speech_origin,
    act,
    actLabel: copy.act[act],
    terms: slip,
    words,
  };
}

interface PublicLine extends LineContent {
  kind: "talk";
  listeners: string[];
  reply: { treatment: "reply"; line: LineContent } | null;
}
interface Agreement {
  kind: "agreement";
  treatment: "agreement";
  id: string;
  tick: number;
  seq: number;
  label: string;
  proposalId: string;
  acceptanceId: string;
  terms: ReturnType<typeof termsSlip>;
}
interface Delivery {
  kind: "delivery";
  treatment: "delivery";
  id: string;
  tick: number;
  seq: number;
  label: string;
  giver: string;
  receiver: string;
  itemId: string;
  archetypeId: string;
  quantity: number;
}
export type DialogueEntry = PublicLine | Agreement | Delivery;

interface Thread {
  participants: string[];
  firstTick: number;
  lastTick: number;
  lines: PublicLine[];
  listeners: string[];
}

// Admission guarantees chronological rows, earlier reply targets and same-tick hearings.
export function dialogueRecord(
  events: ReplayBundle["events"],
  tick: number,
  language: Language = defaultLanguage,
) {
  const entries: DialogueEntry[] = [];
  const lines = new Map<string, PublicLine>();
  const threads = new Map<string, Thread>();
  for (const e of events) {
    if (e.tick > tick) break;
    switch (e.type) {
      case "utterance_spoken": {
        const content = lineContent(e, language);
        const target = e.payload.in_reply_to;
        const line: PublicLine = {
          ...content,
          kind: "talk",
          listeners: [],
          reply: target === null ? null : { treatment: "reply", line: lines.get(target)! },
        };
        entries.push(line);
        lines.set(line.id, line);
        const participants = line.addressee === null ? [line.speaker] : [line.speaker, line.addressee].sort();
        const key = line.addressee === null ? line.id : JSON.stringify(participants);
        const thread = threads.get(key) ?? {
          participants,
          firstTick: line.tick,
          lastTick: line.tick,
          lines: [],
          listeners: [],
        };
        thread.lastTick = line.tick;
        thread.lines.push(line);
        threads.set(key, thread);
        break;
      }
      case "utterance_heard":
        lines.get(e.payload.utterance_id)!.listeners.push(e.payload.listener_id);
        break;
      case "agreement_accepted":
        entries.push({
          kind: "agreement",
          treatment: "agreement",
          id: e.event_id,
          tick: e.tick,
          seq: e.seq_in_tick,
          proposalId: e.payload.proposal_id,
          acceptanceId: e.payload.acceptance_id,
          label: messages[language].promiseMade(e.tick),
          terms: termsSlip(e.payload.terms, language),
        });
        break;
      case "item_transferred":
        if (isDelivery(e))
          entries.push({
            kind: "delivery",
            treatment: "delivery",
            id: e.event_id,
            tick: e.tick,
            seq: e.seq_in_tick,
            label: messages[language].handover,
            giver: e.payload.from.id,
            receiver: e.payload.to.id,
            itemId: e.payload.item_id,
            archetypeId: e.payload.archetype_id,
            quantity: e.payload.quantity,
          });
        break;
    }
  }
  for (const thread of threads.values())
    thread.listeners = [...new Set(thread.lines.flatMap((line) => line.listeners))];
  return { entries, latest: entries.slice(-2), threads: [...threads.values()] };
}
