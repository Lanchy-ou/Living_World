import { createContext, useContext, type CSSProperties } from "react";
import { STRINGS, type Lang } from "../../shared/i18n";
import { LOG, LOW_NEED, residentById, type Resident, type ResidentId } from "../../shared/scenario";

export const Language = createContext<Lang>("zh");
export function useCopy() {
  const lang = useContext(Language);
  return { lang, s: STRINGS[lang], tr: (zh: string, en: string) => lang === "zh" ? zh : en };
}
export const firstMinute = LOG[0].t - 5;
export const lastMinute = LOG[LOG.length - 1].t + 5;
export function pigment(id: ResidentId) {
  return { "--shirt": residentById(id).look.shirt } as CSSProperties;
}
export function expression({ needs }: Resident) {
  if (needs.health < LOW_NEED || needs.hydration < LOW_NEED) return "worried";
  if (needs.satiety < LOW_NEED) return "hungry";
  if (needs.stamina < 40) return "tired";
  return "calm";
}
export function portrait(id: ResidentId) {
  return `/ui-cards/assets/${id}-${expression(residentById(id))}.webp`;
}
