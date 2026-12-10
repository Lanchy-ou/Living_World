import { shellPlan, type Placement } from "./assembly.ts";
import { streetScene } from "./street.ts";

/** One row of `town.catalogue.json` (tools/blender/town/catalogue.py). */
export interface KitRow {
  node: string;
  group: "module" | "house" | "street";
  part: string;
  material: string;
  /** Where the piece stands: a tile, a tile edge, a footprint corner, a wall's cut end, a
   * wall plate, a roof or the ground before a door. */
  stands: "tile" | "edge" | "corner" | "end" | "plate" | "roof" | "door";
  /** Tiles along and across. */
  footprint: [number, number];
  triangles: { close: number; mid: number; map: number };
  instancable: boolean;
  /** A wall's height in tiles. */
  height?: number;
  /** A doorway's or a shop front's clear width and height. */
  opening?: [number, number];
  /** A roof piece's height against its mount line (see the catalogue). */
  mount?: number;
  /** A house: its storeys, its seed, its roof form and its modules as [node, x, y, z, turn]. */
  storeys?: number;
  seed?: number;
  roof?: "gable" | "hip";
  modules?: Placement[];
  /** A house's doorways as [x, y, z, turn]: the threshold, and the way out of the house. */
  doors?: [number, number, number, number][];
}

/** A resident standing in an assembly, in tiles; `turn` 0 faces the front (-Y). */
export interface Standing { asset: string; x: number; y: number; z: number; turn: number }

/** One thing on a kit sheet. */
export type Piece = { label: string } & (
  | { kind: "piece"; node: string }
  /** A house with residents standing outside its doorways (`<node>_door_<i>`). */
  | { kind: "house"; node: string; atDoor: string[] }
  | { kind: "resident"; resident: string }
  /** Pieces placed on the tile grid, as a house or a street is assembled. */
  | { kind: "assembly"; modules: Placement[]; residents: Standing[] });

export interface KitSet { id: string; title: string; pieces: Piece[] }

/** The seed of the street scene on the kit page. */
export const STREET_SEED = 9;
const resident = (name: string): Piece => ({ kind: "resident", resident: name, label: "resident" });
/** The room a piece takes on a sheet's line, near enough to split a long list into sheets. */
const room = (row: KitRow) => 0.88 * Math.max(1, row.footprint[0]) + 0.47 * row.footprint[1] + 0.6;
const sheet = (row: KitRow) => row.group === "street" ? "street"
  : row.node.startsWith("wall_") ? "walls_" + row.material
    : row.node.startsWith("roof_") ? "roofs_" + row.material : "parts";

/**
 * The kit's sheets: every module and street piece alone beside a resident, each house with a
 * resident at its door, the roofs assembled over every listed footprint, and the street scene.
 */
export function kitSets(rows: readonly KitRow[], seed = STREET_SEED): KitSet[] {
  const sets: KitSet[] = [];
  const pieces = rows.filter(row => row.group !== "house");
  for (const name of new Set(pieces.map(sheet))) {
    // A sheet's line must fit the Close stop, which shows about ten tiles across.
    const lines: KitRow[][] = [[]];
    let used = 0;
    for (const row of pieces.filter(row => sheet(row) === name)) {
      if (used + room(row) > 7.8) { lines.push([]); used = 0; }
      lines.at(-1)!.push(row);
      used += room(row);
    }
    lines.forEach((line, i) => sets.push({
      id: lines.length > 1 ? `${name}_${i + 1}` : name, title: name.replace("_", ", "),
      pieces: [...line.map((row): Piece => ({ kind: "piece", node: row.node, label: row.part })), resident("ella")],
    }));
  }
  for (const row of rows.filter(row => row.group === "house")) {
    sets.push({ id: row.node, title: `${row.part} (${row.material}, ${row.footprint.join(" x ")} tiles, ${row.roof} roof)`, pieces: [
      resident("leo"),
      { kind: "house", node: row.node, atDoor: ["ella"], label: row.part },
      resident("hana"),
    ] });
  }
  // Roofs over every listed footprint, on bare walls: gabled and hipped over all five.
  const shells: [number, number, boolean][][] = [
    [[2, 2, false], [3, 2, false]], [[4, 2, false], [3, 3, false]], [[4, 3, false], [2, 2, true]], [[3, 2, true], [4, 2, true]],
    [[3, 3, true], [4, 3, true]]];
  for (const [roof, wall] of [["thatch", "stone"], ["tile", "timber"]] as const) {
    shells.forEach((line, i) => sets.push({
      id: `footprints_${roof}_${i + 1}`, title: `${roof} roofs over ${wall} walls`,
      pieces: line.map(([w, d, hip]): Piece => ({
        kind: "assembly", modules: shellPlan(rows, w, d, wall, roof, hip), residents: [],
        label: `${w} x ${d}, ${hip ? "hipped" : "gabled"}`,
      })),
    }));
  }
  // The lean-to against two tiles of wall, with two residents standing under its front beam:
  // a resident stands under the whole roof.
  sets.push({ id: "lean_to", title: "lean-to with residents under its roof", pieces: [
    { kind: "assembly", label: "lean-to", residents: [
      { asset: "leo", x: -0.3, y: -0.8, z: 0, turn: 0 }, { asset: "hana", x: 0.35, y: -0.78, z: 0, turn: 340 }],
    modules: [["wall_timber", -0.5, 0, 0, 0], ["wall_timber", 0.5, 0, 0, 0], ["lean_to", 0, 0, 0, 0]] },
    resident("ella")] });
  const street = streetScene(rows, seed);
  sets.push({ id: "street_scene", title: `street scene, ${street.size} x ${street.size} tiles, seed ${seed}`,
    pieces: [{ kind: "assembly", modules: street.placements, residents: street.residents, label: "street" }] });
  return sets;
}
