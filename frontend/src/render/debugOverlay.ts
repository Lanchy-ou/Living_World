// Debug overlay for the flat Canvas view (frontend-design-v0.2 §5.5): a terrain grid, the
// zero-based tile coordinates along the map edges and each resident's ID with its recorded
// tile. Pure data like `buildScene`: it restates the layout and the frame's recorded positions.
import type { Layout, Viewport } from "./camera.ts";
import type { Sprite } from "./scene.ts";

/** Candidate spacings, in tiles, for grid lines and coordinate labels. */
const STEPS = [1, 2, 5, 10, 20, 50, 100] as const;
/** Grid lines closer than this (screen pixels) would hide the terrain. */
export const MIN_GRID_PX = 6;
/** Coordinate labels closer than this (screen pixels) would overlap. */
export const MIN_LABEL_PX = 22;

export interface GridLine {
  /** "x" lines are vertical at a column boundary; "y" lines horizontal at a row boundary. */
  axis: "x" | "y";
  /** Tile boundary index: the line lies between tile index-1 and tile index. */
  index: number;
  /** Screen position of the line (x for vertical lines, y for horizontal ones). */
  at: number;
  from: number;
  to: number;
  /** Every tenth boundary is drawn stronger. */
  major: boolean;
}

export interface OverlayText {
  kind: "column" | "row" | "resident";
  text: string;
  /** Centre of the text on screen. */
  x: number;
  y: number;
  /** The resident a "resident" text names, else null. */
  residentId: string | null;
  /** The tile the text names: the column or row index, or the resident's recorded tile. */
  tileX: number | null;
  tileY: number | null;
}

export interface DebugOverlay {
  /** Tiles between drawn grid lines. */
  gridStep: number;
  /** Tiles between coordinate labels. */
  labelStep: number;
  lines: GridLine[];
  texts: OverlayText[];
}

function stepFor(tilePx: number, minPx: number): number {
  return STEPS.find((s) => s * tilePx >= minPx) ?? STEPS[STEPS.length - 1];
}

/**
 * The overlay for one drawn frame. `sprites` are the scene's sprites for the same frame and
 * layout; resident and corpse sprites carry the recorded tile, which the ID text restates.
 */
export function debugOverlay(
  map: { width: number; height: number },
  layout: Layout,
  view: Viewport,
  sprites: readonly Sprite[],
): DebugOverlay {
  const { tile, offsetX, offsetY } = layout;
  const gridStep = stepFor(tile, MIN_GRID_PX);
  const labelStep = stepFor(tile, MIN_LABEL_PX);
  const left = Math.max(0, offsetX);
  const top = Math.max(0, offsetY);
  const right = Math.min(view.width, offsetX + map.width * tile);
  const bottom = Math.min(view.height, offsetY + map.height * tile);
  const lines: GridLine[] = [];
  const texts: OverlayText[] = [];

  for (let i = 0; i <= map.width; i += gridStep) {
    const at = offsetX + i * tile;
    if (at >= 0 && at <= view.width) lines.push({ axis: "x", index: i, at, from: top, to: bottom, major: i % 10 === 0 });
  }
  for (let j = 0; j <= map.height; j += gridStep) {
    const at = offsetY + j * tile;
    if (at >= 0 && at <= view.height) lines.push({ axis: "y", index: j, at, from: left, to: right, major: j % 10 === 0 });
  }

  // Column numbers run along the top edge of the visible map, row numbers down its left edge.
  for (let x = 0; x < map.width; x += labelStep) {
    const cx = offsetX + (x + 0.5) * tile;
    if (cx < left || cx > right) continue;
    texts.push({ kind: "column", text: String(x), x: cx, y: top + 8, residentId: null, tileX: x, tileY: null });
  }
  for (let y = 0; y < map.height; y += labelStep) {
    const cy = offsetY + (y + 0.5) * tile;
    if (cy < top || cy > bottom) continue;
    texts.push({ kind: "row", text: String(y), x: left + 10, y: cy, residentId: null, tileX: null, tileY: y });
  }

  for (const s of sprites) {
    if (s.residentId === null) continue;
    const mark = s.kind === "corpse" ? "×" : "";
    texts.push({
      kind: "resident",
      text: `${s.residentId}${mark} (${s.tileX},${s.tileY})`,
      x: s.rect.x + s.rect.w / 2,
      y: s.rect.y + s.rect.h + 7,
      residentId: s.residentId,
      tileX: s.tileX,
      tileY: s.tileY,
    });
  }
  return { gridStep, labelStep, lines, texts };
}
