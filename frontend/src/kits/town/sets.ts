/** One row of `specimens/clay/town.catalogue.json` (tools/blender/town/catalogue.py). */
export interface KitRow {
  node: string;
  group: "module" | "house" | "street";
  part: string;
  material: string;
  /** Where the piece stands: a tile, a tile edge, a footprint corner, a wall plate or a roof. */
  stands: "tile" | "edge" | "corner" | "plate" | "roof";
  /** Tiles along and across. */
  footprint: [number, number];
  triangles: { close: number; mid: number; map: number };
  instancable: boolean;
}

/** One thing on a kit sheet, with the room it takes along the sheet's line, in tiles. */
export type Piece = { room: number; label: string } & (
  | { kind: "piece"; node: string }
  /** A house with residents standing outside its doorways (`<node>_door_<i>`). */
  | { kind: "house"; node: string; atDoor: string[] }
  | { kind: "resident"; resident: string });

export interface KitSet { id: string; title: string; pieces: Piece[] }

const resident = (name: string): Piece => ({ kind: "resident", resident: name, room: 0.9, label: "resident" });

/** The kit's sheets: the modules of each material side by side, then each house. */
export function kitSets(rows: readonly KitRow[]): KitSet[] {
  const piece = (row: KitRow): Piece =>
    ({ kind: "piece", node: row.node, room: Math.max(1, row.footprint[0]) + 0.45, label: row.part });
  const modules = rows.filter(row => row.group === "module");
  const sets: KitSet[] = [];
  for (const material of new Set(modules.map(row => row.material))) {
    const parts = modules.filter(row => row.material === material);
    const roof = parts.every(row => row.stands === "roof");
    sets.push({ id: (roof ? "roof_" : "walls_") + material, title: `${material} modules`,
      pieces: [...parts.map(piece), resident("ella")] });
  }
  for (const row of rows.filter(row => row.group === "house")) {
    sets.push({ id: row.node, title: `${row.part} (${row.material}, ${row.footprint.join(" x ")} tiles)`, pieces: [
      resident("leo"),
      { kind: "house", node: row.node, atDoor: ["ella"], room: row.footprint[0] + 1.6, label: row.part },
      resident("hana"),
    ] });
  }
  return sets;
}
