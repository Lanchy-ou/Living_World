import type { ReactNode } from "react";
import { STRINGS, type Lang } from "../../shared/i18n";
import {
  type LogItem,
  type Resident,
  type ResidentId,
  clock,
  residentById,
} from "../../shared/scenario";

export type View = "watch" | "resident" | "dialogue" | "expressions" | "style";
export const routes: View[] = [
  "watch",
  "resident",
  "dialogue",
  "expressions",
  "style",
];
export type Study = {
  lang: Lang;
  minute: number;
  selected: ResidentId;
  debug: boolean;
};
export const label = (lang: Lang, zh: string, en: string) =>
  lang === "zh" ? zh : en;
export const asset = (file: string) => `/ui-study/assets/${file}.webp`;
export const authorText = (key: string) => (
  <span lang="zh-CN">{STRINGS.zh.texts[key]}</span>
);

const paths = {
  island: (
    <>
      <path d="M2 16c4-2 5-6 8-6s4 4 7 3l5 3c-4 3-14 4-20 0Z" />
      <path d="M4 20c4 2 11 3 16 0M12 11V6m0 1c-1-4 2-5 4-5 0 3-1 5-4 5Z" />
    </>
  ),
  watch: (
    <>
      <path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z" />
      <circle cx="12" cy="12" r="3" />
    </>
  ),
  resident: (
    <>
      <circle cx="12" cy="8" r="4" />
      <path d="M4 21v-2c0-7 16-7 16 0v2" />
    </>
  ),
  dialogue: (
    <>
      <path d="M3 4h15v11H9l-5 4v-4H3z" />
      <path d="M20 8h1v12h-5" />
    </>
  ),
  expressions: (
    <>
      <rect x="3" y="3" width="18" height="18" rx="7" />
      <path d="M7 9h1m8 0h1m-9 5q4 5 8 0" />
    </>
  ),
  style: (
    <>
      <rect x="3" y="3" width="7" height="7" rx="2" />
      <circle cx="17" cy="6.5" r="3.5" />
      <path d="m6.5 14 4 7h-8Z" />
      <rect x="14" y="14" width="7" height="7" rx="2" />
    </>
  ),
  talk: <path d="M3 4h18v13H10l-6 4v-4H3z" />,
  template: (
    <>
      <path d="m8 5-5 7 5 7m8-14 5 7-5 7M14 5l-4 14" />
    </>
  ),
  request: (
    <>
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <path d="M7 9h10M7 14h5" />
    </>
  ),
  reply: <path d="m9 5-6 6 6 6m-5-6h10c5 0 7 2 7 8" />,
  agreement: (
    <>
      <path d="m10 8 2-2a5 5 0 0 1 7 7l-3 3m-2 0-2 2a5 5 0 0 1-7-7l3-3m0 8 8-8" />
    </>
  ),
  delivery: (
    <>
      <path d="m3 7 9-4 9 4-9 4-9-4Zm0 1v9l8 4v-9m10 0-5 6-2-2" />
    </>
  ),
  draft: (
    <>
      <rect x="4" y="10" width="16" height="11" rx="2" />
      <path d="M8 10V7a4 4 0 1 1 8 0v3m-4 5v2" />
    </>
  ),
  right: <path d="M4 12h16m-6-6 6 6-6 6" />,
  apple: (
    <>
      <path d="M12 7c-8-6-13 8-4 14l4-1 4 1c9-6 4-20-4-14Zm0-1c0-3 3-4 5-4" />
    </>
  ),
  bottle: (
    <>
      <path d="M9 3h6v4l3 3v10H6V10l3-3zM9 6h6" />
    </>
  ),
  pin: (
    <>
      <path d="M12 21S4 13 4 9a8 8 0 0 1 16 0c0 4-8 12-8 12Z" />
      <circle cx="12" cy="9" r="2" />
    </>
  ),
  play: <path d="m7 4 13 8-13 8Z" fill="currentColor" />,
  pause: <path d="M8 4v16m8-16v16" strokeWidth="4" />,
  prev: <path d="m15 5-7 7 7 7" />,
  next: <path d="m9 5 7 7-7 7" />,
  clock: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 6v6l4 2" />
    </>
  ),
  globe: (
    <>
      <circle cx="12" cy="12" r="9" />
      <ellipse cx="12" cy="12" rx="4" ry="9" />
      <path d="M4 12h16" />
    </>
  ),
  listen: (
    <>
      <path d="M6 12c-2-11 14-12 13-2 0 4-5 5-6 9-1 4-7 3-7-1m4-7c-1-5 6-6 5-1" />
    </>
  ),
} satisfies Record<string, ReactNode>;

export type IconName = keyof typeof paths;
export function Icon({ name }: { name: IconName }) {
  return (
    <svg
      className="icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.65"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {paths[name]}
    </svg>
  );
}
export const kinds: Record<LogItem["kind"], IconName> = {
  utterance: "talk",
  rule_utterance: "template",
  reply: "reply",
  agreement: "agreement",
  delivery: "delivery",
  draft: "draft",
};
export function Face({ resident }: { resident: Resident }) {
  return (
    <img
      alt=""
      className="face"
      src={asset(resident.id + "-" + resident.demoMood)}
    />
  );
}
export function Tag({ id }: { id: ResidentId }) {
  return <span className={"tag " + id}>{residentById(id).letter}</span>;
}
export function Time({ t }: { t: number }) {
  return <time>{clock(t)}</time>;
}
export function Words({ entry, lang }: { entry: LogItem; lang: Lang }) {
  if (entry.kind === "rule_utterance" && entry.terms) {
    return (
      <>
        {STRINGS[lang].request} · {STRINGS[lang].apples} ×{entry.terms.quantity}
      </>
    );
  }
  return authorText(entry.text);
}
export function Terms({ entry, lang }: { entry: LogItem; lang: Lang }) {
  const terms = entry.terms;
  if (!terms) return null;
  const s = STRINGS[lang];
  return (
    <span className="terms">
      <span>
        {s.names[terms.from]} → {s.names[terms.to]}
      </span>
      <strong>
        <Icon name={terms.item} />
        {s.apples} ×{terms.quantity}
      </strong>
    </span>
  );
}
