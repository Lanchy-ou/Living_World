/** One catalogue row of `specimens/clay/library.record.json` (tools/blender/library/catalogue.py). */
export interface CatalogueRow {
  node: string;
  group: "deposit" | "item" | "structure";
  archetype: string;
  /** Deposits and items. */
  material?: string;
  state: string;
  /** Deposits: the kind of §5.8, what it holds and the ground it stands on. */
  kind?: string;
  holds?: string;
  terrain?: "grass" | "woods";
  /** Piles, carried items and the occupied shelter: the mesh they place or stand in. */
  mesh?: string;
  /** Piles and the occupied shelter: how many child transforms the node has. */
  slots?: number;
  triangles: { close: number; mid: number; map: number };
}

/** One posed figure of `specimens/clay/poses.record.json` (tools/blender/poses/catalogue.py). */
export interface PoseRow {
  node: string;
  figure: string;
  verb: string;
  /** The library items its rules put in the figure's hands, each under its own hold node. */
  holds: { node: string; mesh: string; rule: string }[];
  triangles: number;
}

/** One thing standing on the plot, with the room it takes along the line, in tiles. */
export type Piece = { room: number; label: string } & (
  | { kind: "specimen"; node: string }
  | { kind: "pile"; node: string; mesh: string }
  | { kind: "carried"; node: string; mesh: string; resident: string; turn: number }
  /** The shelter with residents lying at the first slots of its `_sleepers` node. */
  | { kind: "shelter"; node: string; slots: string; sleepers: string[] }
  /** A posed figure of poses.glb holding library items, turned by `turn` degrees, with an
   * optional library specimen standing `reach` tiles in front of it. */
  | { kind: "posed"; node: string; figure: string; turn: number; holds: { node: string; mesh: string }[];
      target?: { node: string; reach: number } }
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
/** A fruit tree and a resident, for the height of a structure. */
const tall: Piece[] = [scale[0], scale[2]];

/** The gallery's sets: every catalogue row with its states side by side and the present
 * props for scale, then the sheets that put look-alikes next to each other. */
export function specimenSets(rows: readonly CatalogueRow[], poses: readonly PoseRow[] = []): SpecimenSet[] {
  const deposits = rows.filter(row => row.group === "deposit");
  const structures = rows.filter(row => row.group === "structure");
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
  const of = (archetype: string) => structures.filter(row => row.archetype === archetype && !row.slots);
  const fires = of("campfire"), stages = of("shelter_site"), [shelter] = of("shelter");
  const occupied = structures.find(row => row.slots)!;
  const asleep = (sleepers: string[], label: string): Piece =>
    ({ kind: "shelter", node: shelter.node, slots: occupied.node, sleepers, room: 1.8, label });
  sets.push({ id: "structure_campfire", title: "campfire (fire_state, with and without an unfired pot)", terrain: "grass",
    pieces: [...fires.map(row => specimen(row, 1.0)), ...tall] });
  sets.push({ id: "structure_shelter_site", title: "shelter_site (contents and work_done of 24), then the shelter",
    terrain: "grass", pieces: [...stages.map(row => specimen(row, 1.5)), specimen(shelter, 1.5, "shelter"), ...tall] });
  sets.push({ id: "structure_shelter", title: "shelter (built; with sleepers)", terrain: "grass", pieces: [
    specimen(shelter, 1.8), asleep(["ella"], "one asleep"), asleep(["ryan", "mia"], "two asleep"),
    asleep(["leo", "hana", "neutral"], "three asleep"), ...tall] });
  // Without labels: the fire states and the building stages, to be named from their look.
  sets.push({ id: "structures_campfire", title: "campfire states", terrain: "grass",
    pieces: fires.map(row => specimen(row, 1.0)) });
  sets.push({ id: "structures_shelter", title: "shelter site stages and the shelter", terrain: "grass",
    pieces: [...stages, shelter].map(row => specimen(row, 1.7)) });
  // One sheet per figure: every stance with the items of one rule in hand, turned three
  // quarters to the observer, beside the standing figure.
  for (const figure of new Set(poses.map(row => row.figure))) {
    const posed = (verb: string, room: number, rule?: string, target?: { node: string; reach: number }): Piece[] => {
      const row = poses.find(candidate => candidate.figure === figure && candidate.verb === verb)!;
      const holds = row.holds.filter(item => item.rule === rule);
      return [{ kind: "posed", node: row.node, figure, turn: 50, holds, target, room,
        label: verb + (rule ? ` (${rule})` : "") }];
    };
    sets.push({ id: "poses_" + figure, title: `${figure} in the starter verbs`, terrain: "grass", pieces: [
      ...posed("gather", 1.5, undefined, { node: "deposit_stone_outcrop_full", reach: 0.62 }),
      ...posed("strike", 0.95, "knap_flake"),
      ...posed("strike", 1.5, "cut_wood_with_axe", { node: "deposit_deadwood_full", reach: 0.66 }),
      ...posed("combine", 0.9, "twist_cord"), ...posed("combine", 0.9, "make_stone_axe"),
      ...posed("build", 0.95, "mark_shelter_site"),
      ...posed("light", 1.5, "light_fire", { node: "structure_campfire_burning", reach: 0.62 }),
      { kind: "resident", resident: figure, room: 0.8, label: "standing" }] });
    // Without labels and in another order: the five stances of one figure, to be named from their look.
    if (figure === "ella") {
      sets.push({ id: "stances_" + figure, title: "five stances", terrain: "grass", pieces: [
        ...posed("light", 1.5, "light_fire", { node: "structure_campfire_burning", reach: 0.62 }),
        ...posed("strike", 0.95, "knap_flake"), ...posed("build", 0.95, "mark_shelter_site"),
        ...posed("gather", 1.5, undefined, { node: "deposit_stone_outcrop_full", reach: 0.62 }),
        ...posed("combine", 0.9, "twist_cord")] });
    }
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
