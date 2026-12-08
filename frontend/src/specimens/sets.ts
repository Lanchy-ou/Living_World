/** One catalogue row of `clay/library.record.json` (tools/blender/library/catalogue.py). */
export interface CatalogueRow {
  node: string;
  archetype: string;
  material: string;
  state: string;
  /** Deposits: the kind of §5.8, what it holds and the ground it stands on. */
  kind?: string;
  holds?: string;
  terrain?: "grass" | "woods";
  /** Piles and carried items: the item mesh they place. */
  mesh?: string;
  triangles: { close: number; mid: number; map: number };
}

/** One thing standing on the plot, with the room it takes along the line, in tiles. */
export type Piece = { room: number; label: string } & (
  | { kind: "specimen"; node: string }
  | { kind: "pile"; node: string; mesh: string }
  | { kind: "carried"; node: string; mesh: string; resident: string; turn: number }
  /** A piece of the present scene, from props.glb or residents.glb, for scale or contrast. */
  | { kind: "prop"; name: string }
  | { kind: "tree" }
  | { kind: "resident"; resident: string });

export interface SpecimenSet {
  id: string;
  title: string;
  terrain: "grass" | "woods";
  pieces: Piece[];
}

const scale: Piece[] = [
  { kind: "tree", room: 1.7, label: "fruit tree" },
  { kind: "prop", name: "rock_a", room: 1.3, label: "rock_a" },
  { kind: "resident", resident: "ella", room: 0.8, label: "resident" },
];
const prop = (name: string, room: number): Piece => ({ kind: "prop", name, room, label: name });

/** The gallery's sets: every catalogue row with its states side by side and the present
 * props for scale, then the sheets that put look-alikes next to each other. */
export function specimenSets(rows: readonly CatalogueRow[]): SpecimenSet[] {
  const deposits = rows.filter(row => row.archetype === "deposit");
  const ground = rows.filter(row => row.state === "ground");
  const specimen = (row: CatalogueRow, room: number, label = row.state): Piece =>
    ({ kind: "specimen", node: row.node, room, label });
  const named = (node: string) => rows.find(row => row.node === node)!;
  const sets: SpecimenSet[] = [];
  for (const kind of new Set(deposits.map(row => row.kind!))) {
    const states = deposits.filter(row => row.kind === kind);
    sets.push({ id: "deposit_" + kind, title: `${kind} (holds ${states[0].holds})`, terrain: states[0].terrain!,
      pieces: [...states.map(row => specimen(row, 1.25)), ...scale] });
  }
  for (const item of ground) {
    const of = (state: string) => rows.find(row => row.mesh === item.node && row.state === state)!;
    const pile = of("pile"), carried = of("carried");
    sets.push({ id: item.node, title: `${item.archetype} (${item.material})`, terrain: "grass", pieces: [
      specimen(item, 0.8),
      { kind: "pile", node: pile.node, mesh: item.node, room: 0.9, label: "pile" },
      { kind: "carried", node: carried.node, mesh: item.node, resident: "ella", turn: 0, room: 0.9, label: "carried" },
      { kind: "carried", node: carried.node, mesh: item.node, resident: "neutral", turn: 90, room: 0.9, label: "carried, side" },
      ...scale.slice(0, 2),
    ] });
  }
  for (const state of ["full", "partial", "empty"]) {
    sets.push({ id: "deposits_" + state, title: `six deposits, ${state}`, terrain: "grass",
      pieces: deposits.filter(row => row.state === state).map(row => specimen(row, 1.25, row.kind)) });
  }
  sets.push({ id: "items_ground", title: "items on the ground", terrain: "grass",
    pieces: ground.map(row => specimen(row, 0.62, row.node.replace("item_", ""))) });
  sets.push({ id: "pair_cord", title: "cord: grass and vine", terrain: "grass",
    pieces: ["item_cord_grass", "item_cord_vine", "item_vine", "item_grass_tuft"].map(node => specimen(named(node), 0.7, node)) });
  sets.push({ id: "pair_pot", title: "pot: unfired and fired", terrain: "grass",
    pieces: ["item_unfired_pot", "item_clay_pot", "item_clay_lump"].map(node => specimen(named(node), 0.7, node)) });
  sets.push({ id: "pair_fruit", title: "fruit: rotten and fresh", terrain: "grass",
    pieces: [specimen(named("item_rotten_fruit"), 0.7, "item_rotten_fruit"), prop("apple", 0.7)] });
  sets.push({ id: "apart_stone", title: "stone and flint beside the present rocks", terrain: "grass", pieces: [
    specimen(named("deposit_stone_outcrop_full"), 1.25, "stone_outcrop"), prop("rock_a", 1.3), prop("rock_c", 1.3),
    prop("pebble", 0.8), specimen(named("deposit_flint_scatter_full"), 1.25, "flint_scatter"), prop("rock_b", 1.2)] });
  sets.push({ id: "apart_plants", title: "grass, deadwood and vine beside the present scatter", terrain: "grass", pieces: [
    specimen(named("deposit_grass_patch_full"), 1.25, "grass_patch"), prop("tuft", 0.6), prop("tuft_flower_y", 0.6),
    specimen(named("deposit_vine_tangle_full"), 1.25, "vine_tangle"), prop("moss_clump", 0.8),
    specimen(named("deposit_deadwood_full"), 1.25, "deadwood"), prop("coast_wood", 1.0)] });
  return sets;
}
