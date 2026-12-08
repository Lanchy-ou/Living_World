// The Watch icon set, ported from INT-01 (UI-02B): a 24-unit grid, a 1.9-unit stroke with
// round ends and a single ink. Each mark is an outline, so it reads at 16 px and in greyscale.
const marks = {
  satiety: "M3 12h18c-1 6-4 8-9 8s-8-2-9-8ZM7 9l2-4m3 4 2-6m3 6 2-4",
  hydration: "M12 2C10 6 5 11 5 15a7 7 0 0 0 14 0c0-4-5-9-7-13ZM9 15q0 3 3 3",
  stamina: "m14 2-10 12h7l-1 8 10-13h-7Z",
  health: "M8 3h8v5h5v8h-5v5H8v-5H3V8h5Z",
  apple: "M12 8c-6-5-12 1-8 9 2 5 5 4 8 3 4 2 7 1 9-5 2-7-3-10-9-7ZM12 8q0-6 6-6-1 5-6 6Z",
  canteen: "M9 3h6v4l3 3q3 4 1 9-1 2-5 2h-4q-6 0-6-6 0-5 5-8Zm0 4h6m-6 7h6",
  speaking: "M3 4h18v12H10l-6 5v-5H3Zm5 5h8",
  request: "M3 3h14l4 4v14H3Zm14 0v5h4M7 12h8m-3-3 3 3-3 3m-5 3h6",
  reply: "m10 3-8 7 8 7v-5c6 0 9 2 12 7-1-9-4-13-12-13Z",
  agreement: "m3 12 5-6h5l3 3-7 8Zm8-2 4-4h3l4 6-7 7-4-3",
  delivery: "m3 8 9-5 9 5v10l-9 4-9-4Zm0 0 9 4 9-4m-9 4v10m-4-17 9 4",
  ear: "M5 10a7 7 0 1 1 13 4c-2 3-4 2-5 6-2 3-6 1-6-2m2-8a3 3 0 1 1 6 0c0 2-2 2-3 4",
  sleep: "M3 6v14m0-5h18v5m-17-8h4V9H4Zm5 0h11v3",
  walk: "M11 5a2 2 0 1 0 4 0 2 2 0 0 0-4 0Zm-7 8 6-4 4 1 3 4h4m-9-4-3 6-5 5m6-7 5 3 1 5",
  gather: "M3 11h18l-3 10H6Zm4 0 5-8 5 8m-7 4v3m4-3v3",
  give: "M2 16h5l4-3h5q3 1 0 3l-4 1m-5-1 3 4h7l5-6M8 7h11m-4-4 4 4-4 4",
  eat: "M4 3v5q3 5 6 0V3M7 3v18M19 3q-5 3-5 10h5m0-10v18",
  drink: "M4 8h14l-2 13H6Zm8 0 3-5h6",
  rest: "M4 3v10h13v8M4 13v8m1-11h12",
  wait: "M5 3h14M5 21h14M7 3c0 6 2 7 5 9-3 2-5 3-5 9m10 0c0-6-2-7-5-9 3-2 5-3 5-9",
  drop: "M12 3v11m-5-5 5 5 5-5M4 20h16",
  act: "M12 3l9 9-9 9-9-9Zm0 6v6m-3-3h6",
  cards: "m4 5 8-3 2 4M3 6l4 14 3-1m0-12h11v15H10Zm4 5 3-2 2 3-3 2Z",
  sun: "M8 12a4 4 0 1 0 8 0 4 4 0 1 0-8 0Zm4-10v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2",
  moon: "M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5Z",
  eye: "M2 12q10-15 20 0-10 15-20 0Zm7 0a3 3 0 1 0 6 0 3 3 0 1 0-6 0Z",
  debug: "M7 8h10v8a5 5 0 0 1-10 0Zm1-4 2 4m6-4-2 4M3 11h4m10 0h4M3 17l4-2m10 0 4 2",
  arrow: "M4 12h15m-6-6 6 6-6 6",
  back: "M20 12H5m6-6-6 6 6 6",
  play: "m7 3 13 9-13 9Z",
  pause: "M8 4v16m8-16v16",
  stepBack: "M18 5 9 12l9 7ZM6 5v14",
  stepForward: "m6 5 9 7-9 7ZM18 5v14",
  first: "m21 5-8 7 8 7ZM11 5l-8 7 8 7Z",
  last: "m3 5 8 7-8 7ZM13 5l8 7-8 7Z",
  down: "m5 9 7 7 7-7",
  zoom: "M3 10V3h7m4 0h7v7m0 4v7h-7m-4 0H3v-7",
  plus: "M12 5v14M5 12h14",
  minus: "M5 12h14",
  follow: "M12 2v5m0 10v5M2 12h5m10 0h5M8 12a4 4 0 1 0 8 0 4 4 0 1 0-8 0Z",
  folder: "M3 6h6l2 3h10v10H3Z",
  cross: "M6 6l12 12M18 6 6 18",
} as const;

export type GlyphName = keyof typeof marks;

export function Glyph({ name, size = 16 }: { name: GlyphName; size?: number }) {
  return (
    <svg className="glyph" aria-hidden="true" focusable="false" width={size} height={size} viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <path d={marks[name]} />
    </svg>
  );
}

/** The product mark: an island under the sun, in a six-sided frame (INT-01). */
export function Emblem({ size = 40 }: { size?: number }) {
  return (
    <svg className="emblem" width={size} height={size * 52 / 46} viewBox="0 0 46 52" aria-hidden="true" focusable="false">
      <path d="M23 2 43 12v26L23 50 3 39V13Z" stroke="currentColor" fill="none" strokeWidth="1.6" />
      <path d="m23 6 16 8v21l-16 10L7 36V15Z" stroke="currentColor" fill="none" strokeWidth=".8" />
      <circle cx="28" cy="18" r="4" fill="currentColor" />
      <path d="m9 30 9-11 6 7 4-3 9 8-14 8Z" fill="currentColor" />
    </svg>
  );
}
