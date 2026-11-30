import { defaultLanguage, messages, type Language } from "../i18n/watch.ts";
import { CONDITIONS, type ConditionName } from "../panels/residentView.ts";
import type { ReplayBundle, ResidentFrame } from "../replay/types.ts";

export interface RecordedThresholds {
  urgent_satiety_below: number;
  urgent_hydration_below: number;
  urgent_stamina_below: number;
}

type DatedWords = { tick: number; text: string };

export function ownWords(reports: ReplayBundle["self_reports"], id: string, tick: number) {
  let intention: DatedWords | null = null;
  const reasons: DatedWords[] = [];
  for (const row of reports) {
    if (row.tick > tick) break;
    if (row.resident_id !== id) continue;
    if (row.intention !== null)
      intention = "set" in row.intention ? { tick: row.tick, text: row.intention.set } : null;
    if (row.tick === tick && row.reason !== null) reasons.push({ tick, text: row.reason });
  }
  return { treatment: "ownWords" as const, intention, reasons };
}

const displayFractions = { health: 0.3, hydration: 0.3, satiety: 0.3, stamina: 0.4 };

function lowNeed(
  key: ConditionName,
  value: number,
  bounds: ReplayBundle["condition_bounds"],
  recorded: RecordedThresholds | null,
): boolean {
  if (recorded !== null) return key !== "health" && value <= recorded[`urgent_${key}_below`];
  return value < bounds.min_value + (bounds.max_value - bounds.min_value) * displayFractions[key];
}

export function needDisplay(
  resident: ResidentFrame,
  bounds: ReplayBundle["condition_bounds"],
  recorded: RecordedThresholds | null,
  language: Language = defaultLanguage,
) {
  const copy = messages[language];
  const needs = CONDITIONS.map((key) => ({
    key,
    label: copy.need[key],
    value: resident[key],
    low: lowNeed(key, resident[key], bounds, recorded),
  }));
  const low = new Set(needs.filter((cell) => cell.low).map((cell) => cell.key));
  const expression =
    low.has("health") || low.has("hydration")
      ? "worried"
      : low.has("satiety")
        ? "hungry"
        : low.has("stamina")
          ? "tired"
          : "calm";
  return {
    needs,
    expression,
    expressionLabel: copy.expression[expression],
    caption: copy.basedOnNeeds,
    lowLabel: copy.low,
    thresholdLabel: recorded === null ? copy.displayConstant : copy.recordedThreshold,
  } as const;
}

// The caller selects an admitted roster row and recorded tick, and supplies the threshold source.
export function residentCard(
  bundle: ReplayBundle,
  resident: ReplayBundle["residents"][number],
  tick: number,
  thresholds: RecordedThresholds | null,
  language: Language = defaultLanguage,
) {
  const frame = bundle.frames[tick].residents.find((row) => row.id === resident.id)!;
  const copy = messages[language];
  const action = frame.active_action?.action_type ?? null;
  const actions: Readonly<Partial<Record<string, string>>> = copy.action;
  const actionLabel = !frame.alive
    ? copy.dead
    : action === null
      ? copy.noAction
      : Object.hasOwn(actions, action)
        ? actions[action]!
        : action;
  return {
    id: resident.id,
    name: resident.display_name,
    control: resident.control,
    controllerLabel: copy.control[resident.control],
    alive: frame.alive,
    action,
    actionLabel,
    fruitCount: frame.fruit_count,
    canteenServings: frame.canteen_servings,
    ...needDisplay(frame, bundle.condition_bounds, thresholds, language),
    ownWords: ownWords(bundle.self_reports, resident.id, tick),
  };
}
