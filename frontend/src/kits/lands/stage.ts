// The second landform kit's stage: the first kit's stage (the Watch scene's clay material,
// camera stops, light rig and instanced, culled kit pieces), imported read-only, with this
// kit's pieces added to the pieces it can draw. The first kit's file stays loaded too, so a
// sample where a landform meets temperate land draws from both kits.
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MAP_HEIGHT, openKitStage, type StageOptions, type Stop } from "../biomes/stage.ts";

export { MAP_HEIGHT, type Stop };

export async function openLandsStage(canvas: HTMLCanvasElement, options: StageOptions & { file: string }) {
  const [stage, lands] = await Promise.all([openKitStage(canvas, options),
    new GLTFLoader().loadAsync(import.meta.env.BASE_URL + options.files + options.file).then(gltf => gltf.scene)]);
  // The stage finds a piece's mesh by node name in its kit; the two kits share no name.
  stage.kit.add(...lands.children);
  return stage;
}
