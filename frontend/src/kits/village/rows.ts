// The catalogues the village kit page reads: its own (tools/blender/village/village_catalogue.py),
// the round 1 town kit's and the landform kit's. Only the fields the page uses are typed.

/** A piece placed on the tile grid: [node, x, y, z, turn], on the catalogue's axes (x right,
 * y away from the front, z up), turn in degrees about z. */
export type Placement = [node: string, x: number, y: number, z: number, turn: number];
/** A doorway: [x, y, z, turn], the threshold and the way out of the building. */
export type Door = [x: number, y: number, z: number, turn: number];

/** One row of the village catalogue. */
export interface VillageRow {
  node: string;
  group: "module" | "house" | "crossing" | "street";
  part: string;
  material: string;
  stands: string;
  /** Tiles along and across. A crossing's runs along x over its span and a bank tile at each end. */
  footprint: [number, number];
  triangles: { close: number; mid: number; map: number };
  /** The line of asset-expansion-plan-v0.1 §3 the row is held to. */
  budget: "module" | "house" | "street";
  instancable: boolean;
  height?: number;
  /** A wall module's clear opening: [x0, x1, z0, z1] in the wall's frame. */
  opening?: [number, number, number, number];
  storeys?: number;
  roof?: "gable" | "hip" | "cone";
  /** Modules of either kit, as placed. */
  modules?: Placement[];
  doors?: Door[];
  /** A building's tiles at +x that are open ground beside its walls, and whether that ground is
   * river water (a mill's wheel turns in it). */
  yard?: number;
  river?: boolean;
  /** A crossing: the water tiles it spans, the line [x, z] along the middle of its deck from
   * one end to the other, and the deck's clear width. */
  span?: number;
  deck?: [number, number][];
  width?: number;
}

/** One row of the round 1 town catalogue. */
export interface TownRow {
  node: string;
  group: "module" | "house" | "street";
  part: string;
  material: string;
  footprint: [number, number];
  doors?: Door[];
}

/** One piece of the landform kit, and its catalogue. */
export interface LandRow {
  node: string;
  group: "cover" | "edge" | "scatter";
  kind: string;
  covers?: [string, string];
  mask?: number;
  slant?: number;
}
export interface LandCatalogue {
  covers: { cover: string; level: number }[];
  pieces: LandRow[];
}

/** What the page reads, with the names of the files the meshes come from. */
export interface Kits { village: VillageRow[]; town: TownRow[]; land: LandCatalogue }
