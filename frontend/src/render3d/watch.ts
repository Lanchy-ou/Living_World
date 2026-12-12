import type * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { frameEntities, type ReplayBundle } from "../replay/types.ts";
import type { ReplayStore } from "../replay/store.ts";
import { daylight, type Distance } from "./description.ts";
import { makeEntityLayer, shelterBeds } from "./entities.ts";
import { libraryCatalogue, starterAssets, type CatalogueRow, type PoseRow } from "./entityRows.ts";
import { makeFigures, type WorkKit } from "./figures.ts";
import { residentPlacement } from "./placement.ts";
import { disposeLibrary, type QuantityLabels, type ScreenBox } from "./props.ts";
import { rosterDesigns } from "./residents/identity.ts";
import { createResidentModel, type ResidentView } from "./residents/index.ts";
import { openStage } from "./stage.ts";

/** What one drawn frame shows, for the DOM layer that sits on the map. */
export interface SceneFrame {
  tick: number;
  /** Stage size in CSS pixels. */
  width: number;
  height: number;
  pxPerTile: number;
  level: Distance;
  followId: string | null;
  /** The head of each displayed resident on the stage, in roster order. */
  heads: { id: string; x: number; y: number; inside: boolean }[];
  /** Stage boxes of the quantity badges in view. */
  badges: ScreenBox[];
}

/**
 * The library and the work stances, fetched only for a replay whose frames carry entity
 * rows (display/0.3 with a pack beyond `compat-v1`). Any other replay fetches nothing here.
 */
async function loadStarter(bundle: ReplayBundle) {
  const paths = starterAssets(bundle);
  if (!paths) return undefined;
  const base = import.meta.env.BASE_URL;
  const record = async <Row>(path: string) => {
    const response = await fetch(base + path);
    if (!response.ok) throw new Error(`${path} could not be fetched (HTTP ${response.status}).`);
    return (await response.json() as [Row])[0];
  };
  const gltf = (path: string) => new GLTFLoader().loadAsync(base + path);
  const scenes = [gltf(paths.library), gltf(paths.poses)] as const;
  try {
    const [library, poses, catalogue, stances] = await Promise.all([...scenes,
      record<{ specimens: CatalogueRow[] }>(paths.catalogue), record<{ figures: PoseRow[] }>(paths.stances)]);
    return { library: library.scene, poses: poses.scene, catalogue: catalogue.specimens, stances: stances.figures,
      dispose() { disposeLibrary(library.scene); disposeLibrary(poses.scene); } };
  } catch (error) {
    // One file failed: free whichever scene still arrives.
    for (const scene of scenes) void scene.then(file => disposeLibrary(file.scene), () => {});
    throw error;
  }
}

/**
 * The Watch scene: FE-01's stage with FE-02's residents in it and, for a file that has
 * them, FE-06's pack entities. It draws recorded state only. The DOM layer reads positions
 * from `onLayout`; it gives back only its panels' boxes (`reserve`).
 */
export async function openWatch(canvas: HTMLCanvasElement, overlay: HTMLElement, store: ReplayStore,
  bundle: ReplayBundle, signal: AbortSignal, wording: QuantityLabels) {
  const loading = new GLTFLoader().loadAsync(import.meta.env.BASE_URL + "clay/residents.glb");
  const loadingStarter = loadStarter(bundle);
  // A failure is reported by the awaits below; these only keep it from being unhandled first.
  loading.catch(() => {});
  loadingStarter.catch(() => {});
  const discard = () => {
    void loading.then(file => disposeLibrary(file.scene), () => {});
    void loadingStarter.then(files => files?.dispose(), () => {});
  };
  const stage = await openStage(canvas, overlay, store, bundle, signal, wording);
  if (!stage) { discard(); return; }
  let library: THREE.Group;
  try { library = (await loading).scene; }
  catch (error) { discard(); throw error; }
  let starter: Awaited<typeof loadingStarter>;
  try { starter = await loadingStarter; }
  catch (error) { disposeLibrary(library); throw error; }
  if (signal.aborted) { disposeLibrary(library); starter?.dispose(); return; }

  const designs = rosterDesigns(bundle.residents);
  const catalogue = starter && libraryCatalogue(starter.catalogue);
  const sample = createResidentModel(bundle, residentPlacement(stage.field),
    starter && catalogue ? shelterBeds(starter.library, catalogue) : undefined);
  const sculpt = (node: string) => (starter!.library.getObjectByName(node) as THREE.Mesh).geometry;
  const work: WorkKit | undefined = starter && catalogue && {
    poses: starter.poses, stances: starter.stances, sculpt,
    carried(row) {
      const found = catalogue.carried(row);
      return found && { node: found.node, shape: sculpt(found.node), at: starter.library.getObjectByName(found.carry)! };
    },
  };
  const figures = makeFigures({
    library, apple: stage.specimen("apple"), clay: stage.clay, field: stage.field,
    roster: bundle.residents.map(({ id }, i) => ({ id, design: designs[i] })), work,
  });
  const entities = starter && catalogue &&
    makeEntityLayer({ library: starter.library, catalogue, clay: stage.clay, field: stage.field,
      instancing: stage.instancing });
  stage.scene.add(figures.root);
  if (entities) stage.scene.add(entities.root);
  const { rig } = stage;
  const listeners = new Set<(frame: SceneFrame) => void>();
  let views: ResidentView[] = [], last: SceneFrame | undefined, panels: readonly ScreenBox[] = [];
  let entityTick = -1;
  stage.onFrame(clock => {
    if (entities) {
      // Rows change on whole ticks; the camera stop picks the copies of each sculpt.
      let changed = entities.setLevel(rig.level);
      if (clock.tick !== entityTick) {
        entityTick = clock.tick;
        changed = entities.update(frameEntities(bundle.frames[clock.tick]), daylight(clock.tick, bundle.clock)) || changed;
      }
      if (changed) stage.invalidateShadows();
    }
    views = sample(clock.tick, clock.fraction, stage.reducedMotion());
    if (figures.apply(views)) stage.invalidateShadows();
    stage.fadeScatter(entities ? [...figures.boxes(), ...entities.boxes()] : figures.boxes());
    const followed = rig.followId === null ? undefined : views.find(view => view.id === rig.followId);
    if (followed) rig.follow(followed.id, followed.position);
    const heads = figures.heads(rig), reach = 0.3 * rig.pxPerTile;
    // The quantity badges keep clear of the heads, like the cues (§5.2).
    stage.keepClear(heads.filter(head => head.inside).map(({ x, y }) =>
      ({ left: x - reach, right: x + reach, top: y - reach, bottom: y + reach })), panels);
    last = {
      tick: clock.tick, width: canvas.clientWidth, height: canvas.clientHeight,
      pxPerTile: rig.pxPerTile, level: rig.level, followId: rig.followId,
      heads, badges: stage.badgeBoxes(),
    };
    for (const listener of listeners) listener(last);
  });
  signal.addEventListener("abort", () => {
    figures.dispose();
    disposeLibrary(library);
    entities?.dispose();
    starter?.dispose();
  }, { once: true });

  return {
    stage, designs,
    /** The replay this scene draws. A view of another replay must not read it. */
    bundle,
    /** The settled residents of a recorded tick: what cues and cards describe. */
    settled: (tick: number) => sample(tick),
    /** Called after each frame's poses and camera are final, before it is drawn. */
    onLayout(listener: (frame: SceneFrame) => void) {
      listeners.add(listener);
      if (last) listener(last);
      return () => { listeners.delete(listener); };
    },
    /** The interface panels over the map, in stage pixels: no quantity badge is shown under one. */
    reserve(boxes: readonly ScreenBox[]) { panels = boxes; },
    /**
     * Keep a resident centred until the observer pans, zooms or selects again. Following
     * from the whole-island stop first moves to the middle stop, where a centre can move.
     */
    follow(id: string | null) {
      if (id !== null && rig.level === "Island") rig.stop("Mid");
      rig.followId = id;
    },
    /** Paint a roster row's portrait into a 2D canvas (expression cell 0 to 4). */
    portrait(index: number, expression: number, grey: boolean, tight: boolean, into: HTMLCanvasElement,
      width: number, height: number) {
      const { scene, camera } = figures.portrait(index, expression, grey, width / height, tight);
      stage.capture(scene, camera, width, height, into);
    },
    /** The scene's state as data, for browser checks and captures. */
    describe() {
      const { x, y, z } = rig.target;
      return {
        tick: last?.tick ?? -1, figures: figures.describe(), heads: last?.heads ?? [],
        entities: entities?.describe() ?? null,
        fadedScatter: stage.fadedScatter(), pxPerTile: rig.pxPerTile,
        camera: { x, y, z, height: rig.height, level: rig.level, followId: rig.followId },
      };
    },
  };
}
export type WatchScene = NonNullable<Awaited<ReturnType<typeof openWatch>>>;
