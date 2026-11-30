import { isDelivery } from "../panels/eventView.ts";
import type { WorldEvent } from "../replay/types.ts";

const shapes = { talk: "circle", agreement: "diamond", delivery: "square" } as const;
interface Mark {
  id: string;
  tick: number;
  kind: keyof typeof shapes;
  shape: (typeof shapes)[keyof typeof shapes];
}

export function seekMarks(events: readonly WorldEvent[], tick: number, mode: "watch" | "debug"): Mark[] {
  const marks: Mark[] = [];
  for (const e of events) {
    if (mode === "watch" && e.tick > tick) break;
    const kind =
      e.type === "utterance_spoken"
        ? "talk"
        : e.type === "agreement_accepted"
          ? "agreement"
          : e.type === "item_transferred" && isDelivery(e)
            ? "delivery"
            : null;
    if (kind) marks.push({ id: e.event_id, tick: e.tick, kind, shape: shapes[kind] });
  }
  return marks;
}

// CSS pixels relative to the track. Each centre has a full hitSize-square target.
// Spill onto the next row only when the width cannot hold another target.
export function fanMarks(marks: readonly Mark[], lastTick: number, width: number, hitSize: number) {
  const perRow = Math.max(1, Math.floor(width / hitSize));
  const placed = [];
  for (let start = 0; start < marks.length; start += perRow) {
    const row = marks.slice(start, start + perRow);
    const anchors = row.map((m) => (lastTick === 0 ? 0 : (width * m.tick) / lastTick));
    const centres: number[] = [];
    let left = hitSize / 2;
    for (const anchor of anchors) {
      const x = Math.max(left, anchor);
      centres.push(x);
      left = x + hitSize;
    }
    let right = width - hitSize / 2;
    for (let i = centres.length - 1; i >= 0; i--) {
      centres[i] = Math.min(centres[i], right);
      right = centres[i] - hitSize;
    }
    const y = (start / perRow + 1) * hitSize;
    placed.push(
      ...row.map((mark, i) => ({
        ...mark,
        x: centres[i],
        y,
        leader: { from: { x: anchors[i], y: 0 }, to: { x: centres[i], y: y - hitSize / 2 } },
      })),
    );
  }
  return placed;
}
