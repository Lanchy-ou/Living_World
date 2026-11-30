import type { ReplayBundle } from "../replay/types.ts";
import { lineText } from "./eventView.ts";
import type { Spoken } from "./eventView.ts";

export function Dialogue({ bundle, tick }: { bundle: ReplayBundle; tick: number }) {
  const lines = new Map<string, Spoken>();
  const groups = new Map<string, Spoken[]>();
  const heard = new Map<string, string[]>();
  for (const e of bundle.events) {
    if (e.tick > tick) break;
    if (e.type === "utterance_heard") {
      const id = e.payload.utterance_id;
      const listeners = heard.get(id) ?? [];
      listeners.push(e.payload.listener_id);
      heard.set(id, listeners);
    }
    if (e.type !== "utterance_spoken") continue;
    lines.set(e.event_id, e);
    const key =
      e.payload.addressee_id === null
        ? e.event_id
        : JSON.stringify([e.actor_id, e.payload.addressee_id].sort());
    const group = groups.get(key) ?? [];
    group.push(e);
    groups.set(key, group);
  }
  if (!groups.size) return null;
  return (
    <section aria-label="Public dialogue">
      <h3>Public dialogue</h3>
      {[...groups].map(([id, group]) => {
        const first = group[0];
        const pair =
          first.payload.addressee_id === null
            ? "Broadcast"
            : [first.actor_id, first.payload.addressee_id].sort().join(" ↔ ");
        const listeners = [...new Set(group.flatMap((e) => heard.get(e.event_id) ?? []))];
        return (
          <details key={id}>
            <summary>
              {pair} · ticks {first.tick}–{group.at(-1)!.tick} · heard by {listeners.join(", ") || "nobody"}
            </summary>
            {group.map((e) => (
              <article key={e.event_id}>
                <p>
                  Tick {e.tick} · {lineText(e)}
                </p>
                {e.payload.in_reply_to !== null && (
                  <blockquote>Reply to {lineText(lines.get(e.payload.in_reply_to)!)}</blockquote>
                )}
                <small>Heard by {(heard.get(e.event_id) ?? []).join(", ") || "nobody"}</small>
              </article>
            ))}
          </details>
        );
      })}
    </section>
  );
}
