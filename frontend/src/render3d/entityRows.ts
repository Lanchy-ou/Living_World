import type { DisplayFrame, ReplayBundle } from "../replay/types.ts";

/**
 * One row of `frames[].entities` (display-envelope-v0.3 §2): a thing of the pack that a
 * resident could perceive, with the descriptor words that resident would get and nothing
 * else. FE-06 keeps this interface until DE-04b's generated types land.
 */
export interface EntityRow {
  readonly id: string;
  readonly kind: "item" | "structure" | "process" | "feature";
  readonly archetype_id: string;
  readonly material_id: string | null;
  /** Units in the stack; not null exactly for an item. */
  readonly quantity: number | null;
  /** `tile` with "x,y", `held` with a resident ID, or `in` with a process row's ID. */
  readonly where: { readonly kind: "tile" | "held" | "in"; readonly id: string };
  readonly position: { readonly x: number; readonly y: number };
  readonly descriptors: readonly { readonly property_id: string; readonly value: string }[];
}

/** The rows of a frame. A display/0.2 frame has no `entities` member, so it has none. */
export const entitiesOf = (frame: DisplayFrame): readonly EntityRow[] =>
  (frame as DisplayFrame & { readonly entities?: readonly EntityRow[] }).entities ?? [];

/** Whether any frame of the file carries a row: only then does Watch need the library. */
export const hasEntities = (bundle: Pick<ReplayBundle, "frames">) =>
  bundle.frames.some(frame => entitiesOf(frame).length > 0);

/**
 * The files Watch fetches beyond the 0.2 scene, by their path under the base: the library,
 * the work stances and their records. Null for a replay without rows (every display/0.2
 * file and a compat run at 0.3), which fetches none of them.
 */
export const starterAssets = (bundle: Pick<ReplayBundle, "frames">) => hasEntities(bundle) ? {
  library: "clay/library.glb", catalogue: "clay/library.record.json",
  poses: "clay/poses.glb", stances: "clay/poses.record.json",
} as const : null;

/** A row's public word for one property, as recorded. */
export const word = (row: EntityRow, property: string) =>
  row.descriptors.find(descriptor => descriptor.property_id === property)?.value;

/** OQ-DE-04-1 item 3: the stock word a resident sees picks the deposit's look. */
const STOCK = new Map([["plenty", "full"], ["a little", "partial"], ["empty", "empty"]]);
/** Spec §5 (OQ-DE-04-1 item 5): the progress word, and for `started` whether anything lies in the site. */
const SITE = new Map([["nearly_done", "nearly_done"], ["halfway", "worked"]]);

/**
 * The library state a row on a tile is drawn in (spec §3 and §5), from its words alone.
 * `contents` is the number of rows inside it in the same frame. Undefined when the row's
 * words name no state: the scene then draws the neutral marker and guesses nothing.
 */
export function libraryState(row: EntityRow, contents: number): string | undefined {
  switch (row.archetype_id) {
    case "deposit": return STOCK.get(word(row, "stock_amount") ?? "");
    case "campfire": {
      const fire = word(row, "fire_state");
      // A pot in the fire is not perceivable, so the `_pot` variants are never drawn.
      return fire === "burning" || fire === "embers" || fire === "out" ? fire : undefined;
    }
    case "shelter_site": {
      const progress = word(row, "progress");
      return progress === "started" ? contents > 0 ? "stocked" : "marked" : SITE.get(progress ?? "");
    }
    case "shelter": return "built";
    default: return row.kind === "item" ? "ground" : undefined;
  }
}

/**
 * Whether a row's sculpt is a frame that fills its tile and more: the shelter site at
 * every stage and the shelter. A figure stands outside such a frame, never in it.
 */
export const isFrame = (row: EntityRow) => row.archetype_id === "shelter_site" || row.archetype_id === "shelter";

/** One catalogue row of `clay/library.record.json` (tools/blender/library/catalogue.py). */
export interface CatalogueRow {
  node: string;
  group: "deposit" | "item" | "structure";
  archetype: string;
  /** Deposits and items. */
  material?: string;
  state: string;
  /** Deposits: the kind of starter-content §5.8, what it holds and the ground it stands on. */
  kind?: string;
  holds?: string;
  terrain?: "grass" | "woods";
  /** Piles, carried items and the occupied shelter: the mesh they place or stand in. */
  mesh?: string;
  /** Piles and the occupied shelter: how many child transforms the node has. */
  slots?: number;
  triangles: { close: number; mid: number; map: number };
}

/** One posed figure of `clay/poses.record.json` (tools/blender/poses/catalogue.py). */
export interface PoseRow {
  node: string;
  figure: string;
  verb: string;
  /** The library items its rules put in the figure's hands, each under its own hold node. */
  holds: { node: string; mesh: string; rule: string }[];
  triangles: number;
}

/** How a row on a tile is drawn. */
export type Sculpt =
  /** A deposit, structure or process: one sculpt in the middle of its tile. */
  | { kind: "site"; node: string; state: string }
  /** An item stack: up to three copies of its sculpt at the slots of its pile node. */
  | { kind: "stack"; node: string; pile: string; copies: number }
  /** Nothing in the library stands for this row: the neutral marker (frontend-design D7). */
  | { kind: "marker" };

/**
 * Look-ups over the library catalogue. A row is matched by archetype, material and state;
 * a catalogue row without a material (the structures) matches any.
 */
export function libraryCatalogue(rows: readonly CatalogueRow[]) {
  const find = (row: EntityRow, state: string) => rows.find(candidate =>
    candidate.archetype === row.archetype_id && candidate.state === state &&
    (candidate.material === undefined || candidate.material === row.material_id));
  const form = (ground: CatalogueRow, state: string) =>
    rows.find(candidate => candidate.mesh === ground.node && candidate.state === state);
  return {
    /** The sculpt of a row that lies on a tile. */
    sculpt(row: EntityRow, contents: number): Sculpt {
      const state = libraryState(row, contents), found = state === undefined ? undefined : find(row, state);
      if (!found) return { kind: "marker" };
      if (found.group !== "item") return { kind: "site", node: found.node, state: found.state };
      // A stack shows one, two or three pieces; the row's quantity stays in its badge.
      return { kind: "stack", node: found.node, pile: form(found, "pile")!.node, copies: Math.min(3, row.quantity ?? 1) };
    },
    /** The shelter's sleeper slots: the node they hang under and how many sleepers it has slots for. */
    beds: (({ node, slots }) => ({ node, slots: slots! }))(
      rows.find(candidate => candidate.archetype === "shelter" && candidate.state === "occupied")!),
    /** A held item: its sculpt and the node that carries its transform under the hand anchor. */
    carried(row: EntityRow): { node: string; carry: string } | undefined {
      const ground = row.kind === "item" ? find(row, "ground") : undefined;
      return ground && { node: ground.node, carry: form(ground, "carried")!.node };
    },
  };
}
export type LibraryCatalogue = ReturnType<typeof libraryCatalogue>;
