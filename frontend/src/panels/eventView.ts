// Event list helpers. The resident filter is a fixed field mapping, never text matching, and
// summaries only restate payload fields: the viewer never explains why something happened.
import type { Filters } from "../replay/store.ts";
import type { ReplayBundle, WorldEvent } from "../replay/types.ts";
import type { Terms } from "../api/generated/display-v2.ts";

export function eventInvolvesResident(event: WorldEvent, id: string): boolean {
  if (event.actor_id === id || event.target_id === id) return true;
  if (event.type === "item_transferred")
    return [event.payload.from, event.payload.to].some((place) => place.kind === "held" && place.id === id);
  return "resident_id" in event.payload && event.payload.resident_id === id;
}

export function isFailureEvent(event: WorldEvent): boolean {
  return (
    event.type === "action_failed" ||
    event.type === "action_stopped" ||
    (event.type === "act_settled" && event.payload.kind !== "applied")
  );
}

export function failureCode(event: WorldEvent): string | null {
  if (event.type === "action_failed") return event.payload.failure_code;
  if (event.type === "action_stopped") return event.payload.reason ?? event.payload.by;
  if (event.type === "act_settled" && event.payload.kind !== "applied")
    return event.payload.failed_check ?? event.payload.kind;
  return null;
}

export function filterEvents(bundle: ReplayBundle, filters: Filters): WorldEvent[] {
  return bundle.events.filter(
    (e) =>
      (filters.residentId === null || eventInvolvesResident(e, filters.residentId)) &&
      (!filters.failuresOnly || isFailureEvent(e)),
  );
}

const coord = ({ x, y }: { x: number; y: number }): string => `(${x},${y})`;

export function describeTerms(t: Terms): string {
  const w = t.what;
  let obligation: string;
  switch (w.kind) {
    case "give_item":
      obligation =
        "give " + ("item_id" in w.item ? w.item.item_id : `${w.item.quantity} × ${w.item.archetype_id}`);
      break;
    case "return_item":
      obligation = "return " + w.item_id;
      break;
    case "be_at":
      obligation = "be at " + coord(w.position);
      break;
    case "contribute":
      obligation = `contribute ${w.work_ticks} ticks to ${w.process_id}`;
      break;
  }
  return (
    `${t.promisor_id} → ${t.promisee_id} · ${obligation}` +
    (t.due_tick === null ? "" : ` · due tick ${t.due_tick}`)
  );
}

export type Spoken = Extract<WorldEvent, { type: "utterance_spoken" }>;

export function lineText(line: Spoken): string {
  const p = line.payload;
  const words =
    p.text !== "" ? `“${p.text}”` : line.speech_origin === "model" ? "Empty text" : "Rule template";
  return [line.actor_id, line.speech_origin, words, p.speech_act, p.terms && describeTerms(p.terms)]
    .filter(Boolean)
    .join(" · ");
}

export function isDelivery(event: Extract<WorldEvent, { type: "item_transferred" }>): boolean {
  const p = event.payload;
  return p.via === "give" && p.from.kind === "held" && p.to.kind === "held";
}

export function summarize(event: WorldEvent): string {
  const { type, payload: p } = event;
  switch (type) {
    case "utterance_spoken":
      return lineText(event);
    case "utterance_heard":
      return `${p.listener_id} heard ${p.utterance_id}`;
    case "agreement_accepted":
      return `Agreement · ${describeTerms(p.terms)} · proposal ${p.proposal_id} · acceptance ${p.acceptance_id}`;
    case "item_transferred":
      return `${isDelivery(event) ? "Delivered" : p.via} ${p.quantity} × ${p.archetype_id} · ${p.from.kind} ${p.from.id} → ${p.to.kind} ${p.to.id}`;
    case "resident_moved":
      return `${coord(p.from)} → ${coord(p.to)}`;
    case "action_started":
      return `${p.verb ?? p.action} started · duration ${p.duration_ticks ?? "open"}`;
    case "action_failed":
      return `${p.verb ?? p.action} failed · ${p.failure_code}`;
    case "action_stopped":
      return `${p.verb ?? p.action} stopped by ${p.by} ${p.reason ?? ""}`.trim();
    case "action_succeeded":
      return `${p.action} succeeded`;
    case "act_settled":
      return `${p.verb} · ${p.kind} ${p.failed_check ?? ""}`.trim();
    case "resident_died":
      return `${p.resident_id} died at ${coord(p.position)} (${p.cause})`;
    case "corpse_created":
      return `${p.corpse_id} at ${coord(p.position)}`;
  }
}
