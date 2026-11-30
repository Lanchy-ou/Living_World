import { createContext, useContext } from "react";
import { STRINGS, type Lang } from "../../shared/i18n";
import { LOW_NEED, type Resident, type ResidentId } from "../../shared/scenario";

export const Language = createContext<Lang>("zh");
export function useWords() {
  const lang = useContext(Language);
  return { s: STRINGS[lang], label: (en: string, zh: string) => lang === "zh" ? zh : en };
}

export function expression({ needs }: Resident) {
  if (needs.hydration < LOW_NEED) return "worried";
  if (needs.stamina < 40) return "tired";
  return "calm";
}

export function portrait(id: ResidentId, face = "calm") {
  return `./assets/${id}-${face}.webp`;
}

const paths = {
  apple: <><path d="M12 7c-3-2-7-2-8 2-2 5 2 13 6 12l2-1 3 1c4 0 7-8 6-12-1-3-6-4-9-2Zm0 0c0-3 2-5 4-6M12 6C9 6 7 4 7 2c3 0 5 1 5 4ZM6 11c-.5 2 0 4 1 5m1-1 .7 2m8-1 2-2m-3 4 2-2"/></>,
  island: <><path d="M2 17c3-2 6-4 10-3s6 1 10 4c-5 2-15 3-20-1Z M8 14V8m-3 3 3-6 3 6m4 4V5m-3 4 3-7 3 7m-6 3 3-6 4 6M5 21c5 2 10 1 14 0"/></>,
  desk: <><path d="m2 14 10-6 10 6-10 6-10-6Zm0 3 10 6 10-6M9 9l3-6 3 6"/></>,
  file: <><path d="M2 6h7l2 3h11v12H2zM5 3h10l2 3h3v3"/></>,
  book: <><path d="M2 4q5-2 10 1 5-3 10-1v15q-5-2-10 1-5-3-10-1zM12 5v15"/></>,
  leaf: <><path d="M3 22C8 16 12 10 21 2M6 18c-5-4-3-8-2-10 4 3 5 5 2 10Zm4-6C7 8 8 4 10 2c3 4 3 6 0 10Zm2-1c1-5 4-8 10-9-1 6-5 9-10 9Zm-4 5c4-5 8-5 12-4-4 5-7 6-12 4Z"/></>,
  arrow: <path d="M4 12h15m-6-6 6 6-6 6"/>,
  play: <path d="m8 4 11 8-11 8z" fill="currentColor"/>,
  pause: <path d="M8 5v14m8-14v14" strokeWidth="4"/>,
  talk: <path d="M3 4h18v12h-9l-6 5v-5H3z"/>,
  agreement: <path d="m12 2 10 10-10 10L2 12Z M8 12l3 3 5-6"/>,
  delivery: <><path d="m3 7 9-4 9 4v11l-9 4-9-4Zm0 0 9 4 9-4m-9 4v11M8 5l9 4"/></>,
  glass: <><circle cx="10" cy="10" r="7"/><path d="m15 16 6 6"/></>,
};
export type IconName = keyof typeof paths;
export function Icon({ name }: { name: IconName }) {
  return <svg className="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true">{paths[name]}</svg>;
}
