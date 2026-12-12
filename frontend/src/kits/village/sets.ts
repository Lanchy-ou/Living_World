import type { Kits, VillageRow } from "./rows.ts";

/** A resident standing on the tile grid, in tiles; `turn` 0 faces the front (-Y), 90 faces +X. */
export interface Standing { asset: string; x: number; y: number; z: number; turn: number }
/** A piece of either kit placed on the tile grid, on the catalogue's axes. */
export interface Placed { kit: "village" | "town"; node: string; x: number; y: number; z: number; turn: number }
/** A rectangle of river water, between tile edges: x0 <= x < x1 and y0 <= y < y1. */
export type Water = [x0: number, y0: number, x1: number, y1: number];
/** Pieces, residents and river water laid out together; tile edges are at whole numbers. */
export interface Board { pieces: Placed[]; residents: Standing[]; water: Water[] }

/** One thing on a kit sheet. */
export type Piece = { label: string } & (
  | { kind: "piece"; node: string }
  /** A building with residents standing outside its doorways (`<node>_door_<i>`). */
  | { kind: "house"; node: string; atDoor: string[] }
  | { kind: "resident"; resident: string }
  | { kind: "board"; board: Board });

export interface KitSet { id: string; title: string; pieces: Piece[] }

export const NAMES = ["ella", "hana", "leo", "mia", "ryan"];
const resident = (name: string): Piece => ({ kind: "resident", resident: name, label: "resident" });
/** The room a piece takes on a sheet's line, near enough to split a long list into sheets. */
const room = (row: VillageRow) => 0.88 * Math.max(1, row.footprint[0]) + 0.47 * row.footprint[1] + 0.6;
export const floatLine = (node: string) => node === "quay_pier" || node === "net_rack";
const BRIDGE = /^bridge_(timber|stone)_/;
function sheet(row: VillageRow) {
  if (row.node.startsWith("beacon_")) return "lighthouse";
  if (row.node.startsWith("roof_slate_") || row.node === "wall_board_gable_s2" || row.node === "wall_board_window") {
    return "cottage";
  }
  if (row.node === "beached_hull") return "strand";
  return row.group === "street" ? "market" : row.node.startsWith("wall_") ? "walls" : "trades";
}

/** The height of a crossing's deck at `x` along it: its walking line, between its points. */
export function deckAt(row: VillageRow, x: number) {
  const line = row.deck!;
  for (let i = 1; i < line.length; i++) {
    const [x0, z0] = line[i - 1], [x1, z1] = line[i];
    if (x <= x1) return x1 === x0 ? Math.max(z0, z1) : z0 + (z1 - z0) * Math.max(0, x - x0) / (x1 - x0);
  }
  return line.at(-1)![1];
}

/** Where a crossing of `span` water tiles is put so its water lies between whole tile edges. */
export const crossingX = (span: number) => span % 2 ? 0.5 : 0;

/**
 * Crossings over one river: each crosses it on its own row, the first furthest back, with a
 * resident walking on its deck and one on the near bank of the first.
 */
export function crossingBoard(rows: readonly VillageRow[], span: number): Board {
  const x = crossingX(span), count = rows.length, gap = 4;
  const pieces: Placed[] = [], residents: Standing[] = [];
  rows.forEach((row, k) => {
    const y = 0.5 + gap * (count - 1 - k) - gap * (count - 1) / 2;
    pieces.push({ kit: "village", node: row.node, x, y, z: 0, turn: 0 });
    residents.push({ asset: NAMES[k % NAMES.length], x: x + 0.15, y, z: deckAt(row, 0.15), turn: 90 });
  });
  const ys = pieces.map(piece => piece.y);
  residents.push({ asset: NAMES[count % NAMES.length], x: x - span / 2 - 1.6, y: ys[0] - 1, z: 0, turn: 90 });
  return { pieces, residents, water: [[x - span / 2, Math.min(...ys) - 2.5, x + span / 2, Math.max(...ys) + 2.5]] };
}

/** A bridge's modules alone, each at its own place on a river two tiles wide. */
function moduleBoard(nodes: readonly string[]): Board {
  const [end, over, between] = nodes;
  return {
    pieces: [{ kit: "village", node: end, x: -0.5, y: 3.5, z: 0, turn: 0 }, { kit: "village", node: over, x: 0.5, y: 0.5, z: 0, turn: 0 },
      { kit: "village", node: between, x: 1, y: -2.5, z: 0, turn: 0 }],
    residents: [{ asset: "ella", x: 2.6, y: 0.5, z: 0, turn: 270 }],
    water: [[0, -5, 2, 6]],
  };
}

/** Where a resident stands outside a doorway, facing out of the building. */
export function atDoor(asset: string, [x, y, z, turn]: readonly number[], origin = { x: 0, y: 0 }): Standing {
  const a = turn * Math.PI / 180;
  return { asset, x: origin.x + x + 0.3 * Math.sin(a), y: origin.y + y - 0.3 * Math.cos(a), z, turn };
}

/** A building whose yard is river water, on a river two tiles wide that runs past its yard. */
function riverBoard(row: VillageRow): Board {
  const [w, d] = row.footprint, at = { x: w % 2 ? 0.5 : 0, y: d % 2 ? 0.5 : 0 };
  const x0 = at.x + w / 2 - row.yard!;
  return {
    pieces: [{ kit: "village", node: row.node, ...at, z: 0, turn: 0 }],
    residents: row.doors!.map((door, i) => atDoor(NAMES[i % NAMES.length], door, at)),
    water: [[x0, at.y - d / 2 - 3, x0 + 2, at.y + d / 2 + 3]],
  };
}

/** Two whole pier sections meet at x = 1. All heights come from the landform kit.
 * The repeat fills a 12 x 8 tile rectangle at one street piece per two tiles. */
function quayBoard({ land }: Kits, repeat: boolean): Board {
  const level = (name: string) => land.covers.find(row => row.cover === name)!.level;
  const water = level("water"), grass = level("grass");
  const pieces: Placed[] = [], residents: Standing[] = [];
  const pier = (x: number, y: number) => pieces.push({ kit: "village", node: "quay_pier", x, y, z: water, turn: 0 });
  const rack = (x: number, y: number) => pieces.push({ kit: "village", node: "net_rack", x, y, z: grass, turn: 0 });
  if (repeat) {
    for (let y = -3.5; y <= 3.5; y++) {
      for (const x of [-6, -4, -2]) rack(x, y);
      for (const x of [0, 2, 4]) pier(x, y);
    }
  } else {
    rack(-2, 0.5);
    residents.push({ asset: "hana", x: -0.55, y: 1.25, z: level("bank"), turn: 28 });
    pier(0, -0.5);
    pier(2, -0.5);
  }
  return { pieces, residents, water: [[0, -16, 20, 16]] };
}

/**
 * The kit's sheets: every module and street piece alone beside a resident, the bridge
 * modules on a river, each building with a resident at its door, and the crossings of each
 * span over a river with residents on their decks.
 */
export function kitSets(kits: Kits): KitSet[] {
  const rows = kits.village, sets: KitSet[] = [];
  const single = rows.filter(row => (row.group === "module" || row.group === "street") && !BRIDGE.test(row.node)
    && !floatLine(row.node));
  for (const name of new Set(single.map(sheet))) {
    // A sheet's line must fit the Close stop, which shows about ten tiles across.
    const lines: VillageRow[][] = [[]];
    let used = 0;
    for (const row of single.filter(row => sheet(row) === name)) {
      if (used + room(row) > 7.8) { lines.push([]); used = 0; }
      lines.at(-1)!.push(row);
      used += room(row);
    }
    lines.forEach((line, i) => sets.push({
      id: lines.length > 1 ? `${name}_${i + 1}` : name, title: name,
      pieces: [...line.map((row): Piece => ({ kind: "piece", node: row.node, label: row.part })), resident("ella")],
    }));
  }
  for (const material of ["timber", "stone"]) {
    const nodes = rows.filter(row => row.node.startsWith(`bridge_${material}_`));
    sets.push({ id: `bridge_${material}`, title: `${material} bridge modules on a river`,
      pieces: [{ kind: "board", board: moduleBoard(nodes.map(row => row.node)), label: nodes.map(row => row.part).join(", ") }] });
  }
  for (const row of rows.filter(row => row.group === "house")) {
    const building: Piece = row.river ? { kind: "board", board: riverBoard(row), label: row.part }
      : { kind: "house", node: row.node, atDoor: row.doors!.map((_, i) => NAMES[i % NAMES.length]), label: row.part };
    sets.push({ id: row.node, title: `${row.part} (${row.material}, ${row.footprint.join(" x ")} tiles, ${row.roof} roof)`,
      pieces: [resident("leo"), building, resident("hana")] });
  }
  const crossings = rows.filter(row => row.group === "crossing");
  for (const span of [...new Set(crossings.map(row => row.span!))].sort()) {
    const over = crossings.filter(row => row.span === span);
    sets.push({ id: `crossings_s${span}`, title: `crossings over ${span} ${span > 1 ? "tiles" : "tile"} of river water`,
      pieces: [{ kind: "board", board: crossingBoard(over, span), label: over.map(row => row.part).join(", ") }] });
  }
  sets.push(
    { id: "quay", title: "Float line", pieces: [
      { kind: "board", board: quayBoard(kits, false), label: "Drying rack, Hana for scale, two joined piers" },
    ] },
    { id: "quay_repeat", title: "Float line, dense repeat", pieces: [
      { kind: "board", board: quayBoard(kits, true), label: "24 drying racks and 24 pier sections" },
    ] },
  );
  sets.push({ id: "harbour", title: "Harbour buildings and beached hull", pieces: [{
    kind: "board", label: "Lighthouse, cottage, beached hull with Hana for scale",
    board: {
      pieces: [
        { kit: "village", node: "harbour_beacon", x: -2, y: -1, z: 0, turn: 0 },
        { kit: "village", node: "shore_cottage", x: 1.5, y: 0, z: 0, turn: 0 },
        { kit: "village", node: "beached_hull", x: 1, y: -2.5, z: 0, turn: 0 },
      ],
      residents: [{ asset: "hana", x: -0.74, y: -2.29, z: 0, turn: 34 }],
      water: [[-18, -16, 18, -4]],
    },
  }] });
  return sets;
}
