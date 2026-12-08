import type { GlyphName } from "../controls/glyphs.tsx";
import { defaultLanguage, messages, type Language } from "../i18n/watch.ts";
import type { Spoken } from "../panels/eventView.ts";
import { CONDITIONS, isLowNeed } from "../panels/residentView.ts";
import type { ReplayBundle } from "../replay/types.ts";
import { lineContent } from "./dialogue.ts";

/** The part of a displayed resident (FE-02's view) that a map cue reads. */
export interface CueSubject {
  readonly id: string;
  readonly tag: string;
  readonly greyed: boolean;
  readonly bubbleId: string | null;
}

const activityIcons: Readonly<Partial<Record<string, GlyphName>>> = {
  move_to: "walk", gather: "gather", pick_up: "gather", eat: "eat", drink: "drink", fill: "drink",
  sleep: "sleep", rest: "rest", talk: "speaking", give: "give", drop: "drop", wait: "wait",
};
/** The icon of a recorded action type. A type without its own icon gets the general one. */
export const activityIcon = (action: string): GlyphName => activityIcons[action] ?? "act";
const needIcons = { satiety: "satiety", hydration: "hydration", stamina: "stamina", health: "health" } as const;

const spokenById = new WeakMap<ReplayBundle["events"], Map<string, Spoken>>();
function spoken(events: ReplayBundle["events"], id: string): Spoken {
  let lines = spokenById.get(events);
  if (!lines) {
    lines = new Map();
    for (const e of events) if (e.type === "utterance_spoken") lines.set(e.payload.utterance_id, e);
    spokenById.set(events, lines);
  }
  return lines.get(id)!;
}

/**
 * The cue group of each displayed resident at a recorded tick (frontend-design-v0.2 §5.2):
 * tag, activity, low needs, carried items and the bubble. Every value is a recorded one.
 */
export function residentCues(bundle: ReplayBundle, tick: number, subjects: readonly CueSubject[],
  language: Language = defaultLanguage) {
  const copy = messages[language];
  const actions: Readonly<Partial<Record<string, string>>> = copy.action;
  const names = new Map(bundle.residents.map(r => [r.id, r.display_name]));
  const frames = new Map(bundle.frames[tick].residents.map(r => [r.id, r]));
  return subjects.map(({ id, tag, greyed: dead, bubbleId }) => {
    const frame = frames.get(id)!, name = names.get(id)!;
    const action = dead ? null : frame.active_action?.action_type ?? null;
    const activity = action === null ? null : {
      action, icon: activityIcon(action), label: actions[action] ?? action,
    };
    const low = dead ? [] : CONDITIONS.filter(key => isLowNeed(key, frame[key], bundle.need_thresholds))
      .map(key => ({ key, icon: needIcons[key], label: copy.lowNeed(copy.need[key]) }));
    const items = [];
    if (frame.fruit_count > 0) items.push({
      kind: "fruit" as const, icon: "apple" as const, count: frame.fruit_count, label: copy.fruitCount(frame.fruit_count),
    });
    if (frame.canteen_servings !== null) items.push({
      kind: "canteen" as const, icon: "canteen" as const, count: frame.canteen_servings,
      label: copy.canteenServings(frame.canteen_servings),
    });
    const line = bubbleId === null || dead ? null : lineContent(spoken(bundle.events, bubbleId), language);
    // The bubble is a short form of the record: the words, or for a typed line its act.
    const bubble = line && {
      id: line.id, tick: line.tick, speaker: name, act: line.act, actLabel: line.actLabel, origin: line.origin,
      treatment: line.words.treatment,
      text: line.words.treatment === "verbatim" ? line.words.text
        : line.words.treatment === "template" ? copy.templateText[line.act] : null,
      templateLabel: line.words.treatment === "template" ? line.words.label : null,
    };
    const label = [name, dead ? copy.dead : activity?.label, ...low.map(l => l.label), ...items.map(i => i.label)]
      .filter(Boolean).join(" · ");
    return { id, name, tag, dead, activity, low, items, bubble, label };
  });
}
export type ResidentCue = ReturnType<typeof residentCues>[number];
