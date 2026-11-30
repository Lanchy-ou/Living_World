// DEMO DATA ONLY. A fixed, hand-made scenario shared by every art-direction demo (A, B, C).
// It mirrors the shapes of the real replay (64x64 map, nine terrains, residents with four
// needs, utterances, agreements, transfers) but it is not a recorded run and never touches
// the world engine. Everything here is deterministic: no Math.random.

export const DEMO_LABEL = "演示数据 · Demo data";

export const MAP_W = 64;
export const MAP_H = 64;

export type Terrain = "sea" | "beach" | "grass" | "woods" | "rock" | "spring" | "cave" | "fruit_tree" | "damp_moss";
export const TERRAIN_SYMBOL: Record<Terrain, string> = {
  sea: "~", beach: ".", grass: ",", woods: "W", rock: "^", spring: "S", cave: "C", fruit_tree: "F", damp_moss: "M",
};

// ---------------------------------------------------------------------------------------
// Deterministic noise
// ---------------------------------------------------------------------------------------

export function hash2(x: number, y: number, seed: number): number {
  let n = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(seed | 0, 1442695041)) | 0;
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  n ^= n >>> 16;
  return (n >>> 0) / 4294967296;
}

export function valueNoise(x: number, y: number, seed: number): number {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi, seed), b = hash2(xi + 1, yi, seed), c = hash2(xi, yi + 1, seed), d = hash2(xi + 1, yi + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

// ---------------------------------------------------------------------------------------
// Island layout. Coordinates are in tiles; tile (x, y) covers [x, x+1) x [y, y+1).
// The continuous field gives the coastline its shape; the logical grid samples it at tile
// centres, so the drawn surface and the logical map always agree.
// ---------------------------------------------------------------------------------------

/** 0 at the island centre, 0.8 at the shoreline, above 1 in deep water. */
export function islandField(x: number, y: number): number {
  const dx = (x - 32) / 25, dy = (y - 33) / 21;
  return Math.sqrt(dx * dx + dy * dy)
    + (valueNoise(x * 0.16, y * 0.16, 1) - 0.5) * 0.3
    + (valueNoise(x * 0.45, y * 0.45, 2) - 0.5) * 0.1;
}
export const SHORE = 0.8;
export const BEACH_START = 0.68;

export interface Blob { x: number; y: number; rx: number; ry: number; seed: number }
export function inBlob(x: number, y: number, b: Blob): number {
  const dx = (x - b.x) / b.rx, dy = (y - b.y) / b.ry;
  return Math.sqrt(dx * dx + dy * dy) + (valueNoise(x * 0.35, y * 0.35, b.seed) - 0.5) * 0.45;
}

export const WOODS: Blob[] = [
  { x: 22, y: 26, rx: 6, ry: 4.5, seed: 7 },
  { x: 44.5, y: 35, rx: 4.2, ry: 5.8, seed: 8 },
];
export const ROCKS: Blob = { x: 34, y: 21.5, rx: 5, ry: 2.4, seed: 5 };
export const COAST_ROCKS: Blob = { x: 12.5, y: 33, rx: 1.6, ry: 3.2, seed: 9 };
export const MOSS: Blob = { x: 25, y: 40, rx: 3.2, ry: 2, seed: 6 };

export const CAVE = { id: "cave-1", x: 34, y: 22 };
export const SPRING = { id: "spring-1", x: 40, y: 27 };
export const FRUIT_TREES = [
  { id: "tree-1", x: 30, y: 31 },
  { id: "tree-2", x: 39, y: 41 },
  { id: "tree-3", x: 20, y: 35 },
] as const;
export const GROUND_APPLES = { x: 35, y: 37, quantity: 3 };

export function terrainAt(tx: number, ty: number): Terrain {
  const x = tx + 0.5, y = ty + 0.5;
  if (tx === SPRING.x && ty === SPRING.y) return "spring";
  if (tx === CAVE.x && ty === CAVE.y) return "cave";
  if (FRUIT_TREES.some((t) => t.x === tx && t.y === ty)) return "fruit_tree";
  const d = islandField(x, y);
  if (d >= SHORE) return "sea";
  if (inBlob(x, y, COAST_ROCKS) < 1 && d > 0.6) return "rock";
  if (d >= BEACH_START) return "beach";
  if (inBlob(x, y, ROCKS) < 1) return "rock";
  if (inBlob(x, y, MOSS) < 1) return "damp_moss";
  if (WOODS.some((w) => inBlob(x, y, w) < 1)) return "woods";
  return "grass";
}

/** The demo map as replay-style rows (`map.rows`). */
export const MAP_ROWS: string[] = Array.from({ length: MAP_H }, (_, ty) =>
  Array.from({ length: MAP_W }, (_, tx) => TERRAIN_SYMBOL[terrainAt(tx, ty)]).join(""),
);

// ---------------------------------------------------------------------------------------
// Residents
// ---------------------------------------------------------------------------------------

export type ResidentId = "ella" | "mia" | "ryan";
export type Control = "llm" | "rule";
export type Mood = "calm" | "happy" | "hungry" | "tired" | "worried";
export const MOODS: Mood[] = ["calm", "happy", "hungry", "tired", "worried"];

export interface Resident {
  id: ResidentId;
  letter: string;
  control: Control;
  /** Satiety, hydration, stamina, health; 0-100, higher is better. Fixed for the demo. */
  needs: { satiety: number; hydration: number; stamina: number; health: number };
  /** Expression used on the map and in the panels. A demo setting, not read from the needs. */
  demoMood: Mood;
  look: { hair: "short" | "side_braid" | "short_curly"; shirt: string; hairColor: string; skin: string };
}

export const RESIDENTS: Resident[] = [
  {
    id: "ella", letter: "E", control: "llm",
    needs: { satiety: 62, hydration: 24, stamina: 68, health: 94 },
    demoMood: "calm",
    look: { hair: "short", shirt: "#A4543B", hairColor: "#3A2A23", skin: "#E7BE9C" },
  },
  {
    id: "mia", letter: "M", control: "rule",
    needs: { satiety: 70, hydration: 60, stamina: 80, health: 98 },
    demoMood: "happy",
    look: { hair: "side_braid", shirt: "#2E6464", hairColor: "#241D1A", skin: "#D8A983" },
  },
  {
    id: "ryan", letter: "R", control: "llm",
    needs: { satiety: 55, hydration: 65, stamina: 38, health: 95 },
    demoMood: "tired",
    look: { hair: "short_curly", shirt: "#5F7689", hairColor: "#6A4630", skin: "#EBC7A8" },
  },
];
export const residentById = (id: ResidentId): Resident => RESIDENTS.find((r) => r.id === id) as Resident;
export const LOW_NEED = 30;

// ---------------------------------------------------------------------------------------
// Time. The demo shows day 2, minutes 0..1440 (one tick = 10 minutes in the real world).
// ---------------------------------------------------------------------------------------

export const DAY = 2;
export const DAY_MINUTES = 1440;
export const START_TIME = 845; // 14:05, after the agreement and before the delivery
export const NIGHT: [number, number][] = [[0, 360], [1200, 1440]];
export const isNight = (t: number): boolean => NIGHT.some(([a, b]) => t >= a && t < b);
/** 0 at night, 1 in full day, with dawn and dusk ramps. */
export function daylight(t: number): number {
  const ramp = (a: number, b: number, v: number) => Math.min(1, Math.max(0, (v - a) / (b - a)));
  return Math.min(ramp(330, 420, t), 1 - ramp(1140, 1230, t));
}
export const clock = (t: number): string => {
  const m = Math.max(0, Math.min(DAY_MINUTES - 1, Math.round(t)));
  return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
};

// ---------------------------------------------------------------------------------------
// Movement and activity keyframes. Positions are tile centres; between keys the resident
// walks in a straight line. `action` holds from its key until the next key.
// ---------------------------------------------------------------------------------------

export type Action = "sleeping" | "walking" | "gathering" | "talking" | "listening" | "giving" | "eating" | "drinking" | "resting" | "waiting";
interface Key { t: number; x: number; y: number; action: Action; face?: ResidentId | [number, number] }

const KEYS: Record<ResidentId, Key[]> = {
  ella: [
    { t: 0, x: 29, y: 27, action: "sleeping" },
    { t: 380, x: 29, y: 27, action: "walking" },
    { t: 440, x: 31, y: 32, action: "gathering", face: [30, 31] },
    { t: 790, x: 31, y: 32, action: "walking" },
    { t: 800, x: 32, y: 32, action: "talking", face: "mia" },
    { t: 855, x: 32, y: 32, action: "giving", face: "mia" },
    { t: 865, x: 32, y: 32, action: "walking" },
    { t: 905, x: 39, y: 28, action: "drinking", face: [40, 27] },
    { t: 935, x: 39, y: 28, action: "resting" },
    { t: 1230, x: 39, y: 28, action: "sleeping" },
  ],
  mia: [
    { t: 0, x: 36, y: 38, action: "sleeping" },
    { t: 390, x: 36, y: 38, action: "walking" },
    { t: 450, x: 34, y: 35, action: "resting" },
    { t: 780, x: 34, y: 35, action: "walking" },
    { t: 805, x: 33, y: 32, action: "talking", face: "ella" },
    { t: 860, x: 33, y: 32, action: "waiting", face: "ella" },
    { t: 870, x: 33, y: 32, action: "resting" },
    { t: 900, x: 33, y: 32, action: "walking" },
    { t: 950, x: 35, y: 36, action: "resting" },
    { t: 1260, x: 35, y: 36, action: "sleeping" },
  ],
  ryan: [
    { t: 0, x: 25, y: 32, action: "sleeping" },
    { t: 400, x: 25, y: 32, action: "walking" },
    { t: 470, x: 28, y: 36, action: "resting" },
    { t: 790, x: 28, y: 36, action: "walking" },
    { t: 815, x: 31, y: 35, action: "listening", face: "ella" },
    { t: 870, x: 31, y: 35, action: "walking" },
    { t: 940, x: 27, y: 37, action: "resting" },
    { t: 1250, x: 27, y: 37, action: "sleeping" },
  ],
};

export interface Pose { x: number; y: number; action: Action; heading: number; moving: boolean }

function keyIndex(keys: Key[], t: number): number {
  let i = 0;
  while (i + 1 < keys.length && keys[i + 1].t <= t) i++;
  return i;
}

function tileAt(id: ResidentId, t: number): { x: number; y: number } {
  const keys = KEYS[id];
  const i = keyIndex(keys, t);
  const k = keys[i], next = keys[i + 1];
  if (k.action !== "walking" || !next) return { x: k.x, y: k.y };
  const p = Math.min(1, Math.max(0, (t - k.t) / (next.t - k.t)));
  return { x: k.x + (next.x - k.x) * p, y: k.y + (next.y - k.y) * p };
}

/** Where a resident is at minute `t`, in tile units (tile centre = integer + 0.5). */
export function poseAt(id: ResidentId, t: number): Pose {
  const keys = KEYS[id];
  const i = keyIndex(keys, t);
  const k = keys[i];
  const next = keys[i + 1];
  const at = tileAt(id, t);
  let x = at.x, y = at.y, moving = false, heading = 0;
  if (k.action === "walking" && next) {
    const p = (t - k.t) / (next.t - k.t);
    moving = p > 0 && p < 1;
    heading = Math.atan2(next.x - k.x, next.y - k.y);
  } else if (k.face) {
    const target = typeof k.face === "string" ? tileAt(k.face, t) : { x: k.face[0], y: k.face[1] };
    heading = Math.atan2(target.x - x, target.y - y);
  } else {
    const prev = keys[i - 1];
    heading = prev ? Math.atan2(k.x - prev.x, k.y - prev.y) : 0;
    if (prev && prev.x === k.x && prev.y === k.y) heading = 0;
  }
  return { x: x + 0.5, y: y + 0.5, action: moving ? "walking" : (k.action === "walking" ? "resting" : k.action), heading, moving };
}

// ---------------------------------------------------------------------------------------
// Conversation, agreement and transfer. One session; six items to show.
// ---------------------------------------------------------------------------------------

export type ItemKind = "utterance" | "rule_utterance" | "reply" | "agreement" | "delivery" | "draft";
export interface LogItem {
  id: string;
  t: number;
  kind: ItemKind;
  speaker: ResidentId;
  addressee: ResidentId | null;
  /** Text key in the scenario text table. */
  text: string;
  inReplyTo?: string;
  heardBy?: ResidentId[];
  terms?: { item: "apple"; quantity: number; from: ResidentId; to: ResidentId };
}

export const SESSION = {
  id: "s-1", place: "tree-1", start: 820, end: 860,
  participants: ["ella", "mia"] as ResidentId[], listeners: ["ryan"] as ResidentId[],
};

export const LOG: LogItem[] = [
  { id: "u-1", t: 820, kind: "utterance", speaker: "ella", addressee: null, text: "line1", heardBy: ["mia", "ryan"] },
  { id: "u-2", t: 830, kind: "rule_utterance", speaker: "mia", addressee: "ella", text: "line2", heardBy: ["ella", "ryan"],
    terms: { item: "apple", quantity: 2, from: "ella", to: "mia" } },
  { id: "u-3", t: 840, kind: "reply", speaker: "ella", addressee: "mia", text: "line3", inReplyTo: "u-2", heardBy: ["mia", "ryan"] },
  { id: "a-1", t: 841, kind: "agreement", speaker: "ella", addressee: "mia", text: "line4",
    terms: { item: "apple", quantity: 2, from: "ella", to: "mia" } },
  { id: "d-1", t: 850, kind: "draft", speaker: "ella", addressee: "ryan", text: "line6" },
  { id: "g-1", t: 860, kind: "delivery", speaker: "ella", addressee: "mia", text: "line5",
    terms: { item: "apple", quantity: 2, from: "ella", to: "mia" } },
];

/** Items that were said aloud (never drafts), for bubbles on the map. */
export const SPOKEN = LOG.filter((l) => l.kind === "utterance" || l.kind === "rule_utterance" || l.kind === "reply");
export const BUBBLE_MINUTES = 30;
export function lastSpoken(id: ResidentId, t: number): LogItem | null {
  let found: LogItem | null = null;
  for (const l of SPOKEN) if (l.speaker === id && l.t <= t && t - l.t <= BUBBLE_MINUTES) found = l;
  return found;
}

/** Timeline marks. Drafts are never on the timeline: they were not said. */
export const MARKS: { t: number; kind: "talk" | "agreement" | "delivery"; ref: string }[] = [
  { t: 820, kind: "talk", ref: "u-1" },
  { t: 830, kind: "talk", ref: "u-2" },
  { t: 840, kind: "talk", ref: "u-3" },
  { t: 841, kind: "agreement", ref: "a-1" },
  { t: 860, kind: "delivery", ref: "g-1" },
];

/** Self-reports. Only Ella gave one in this demo. */
export const SELF_REPORT: Partial<Record<ResidentId, { intent: string; reason: string; at: number }>> = {
  ella: { intent: "intent", reason: "reason", at: 840 },
};

// ---------------------------------------------------------------------------------------
// Carried items and fruit-tree stock over time
// ---------------------------------------------------------------------------------------

export interface Carry { apples: number; canteen: null | "empty" | "full" }
export function carryAt(id: ResidentId, t: number): Carry {
  if (id === "ella") {
    const apples = t < 600 ? 0 : t < 760 ? 1 : t < 860 ? 2 : 0;
    return { apples, canteen: t < 920 ? "empty" : "full" };
  }
  if (id === "mia") return { apples: t < 860 ? 0 : 2, canteen: null };
  return { apples: 0, canteen: null };
}

export function treeStock(id: string, t: number): number {
  if (id === "tree-1") return t < 600 ? 5 : t < 760 ? 4 : 3;
  if (id === "tree-2") return 5;
  return 0;
}
