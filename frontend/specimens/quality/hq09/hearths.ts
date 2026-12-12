// Fire is always hot, including its day plate. Keep the hue of the vertex
// gradient under moonlight instead of applying the night-window boost.
import * as T from "three";
import type { Lod } from "../../../src/kits/quality/stage.ts";
import { model, type Stock } from "../hq05/instances.ts";

export async function hearths(kit: Stock, names: string[], lod: Lod) {
  for (const name of new Set(names)) {
    if (!name.startsWith("structure_campfire_") || name.endsWith("_out")) continue;
    const lot = kit.catalogue.get(name)!;
    const { scene } = await model(lot.directory + lot.stops[lod].file);
    scene.traverse(node => {
      if (!(node instanceof T.Mesh) || node.material.name !== "Amber") return;
      const mat = node.material.clone() as T.MeshStandardMaterial;
      mat.name = name;
      if (name.endsWith("_burning")) mat.emissive.setRGB(.36, .12, .05);
      else mat.emissive.setRGB(.48, .112, .023);
      node.material = mat;
    });
  }
}
