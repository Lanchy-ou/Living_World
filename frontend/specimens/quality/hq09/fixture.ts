import { hearths } from "./hearths.ts";
import { daylight } from "../../../src/render3d/description.ts";
import { fireMaterial } from "../../../src/render3d/material.ts";
import type { Layout } from "../hq05/boards.ts";
import { model } from "../hq05/instances.ts";

const fires = new WeakMap<Layout["clay"], ReturnType<typeof fireMaterial>>();

export async function prepare({ set, kit, places, library, root, finishes, clay }: Layout) {
  if (set.board !== "studio") return;
  if (set.subject?.startsWith("crossing_")) {
    // Show the base of the piers without changing any span or its deck datum.
    root.children[0].position.y -= .095;
    root.children[1].position.y -= .095;
  }
  if (!places.some(p => p.source.startsWith("structure_"))) return;
  if (set.variant !== "original") await hearths(kit, places.map(p => p.source), set.lod);
  if (!library.getObjectByName("structure_shelter_built")) {
    library.add((await model("/clay/library.glb")).scene);
  }
  const day = daylight(0, { tick_minutes: 10, start_hour: { day: 14, dusk: 20.5, night: 23 }[set.light],
    day_start_hour: 6, day_end_hour: 20 } as Parameters<typeof daylight>[1]);
  if (!fires.has(clay)) fires.set(clay, fireMaterial(clay));
  const fire = fires.get(clay)!;
  fire.userData.glow.value = .12 + .88 * (1 - day);
  for (const state of ["burning", "embers"]) finishes.set("structure_campfire_" + state, fire);
}
