import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { ReplayBundle } from "../replay/types.ts";
import type { ReplayStore } from "../replay/store.ts";
import type { Distance } from "./description.ts";
import { makeFigures } from "./figures.ts";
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
 * The Watch scene: FE-01's stage with FE-02's residents in it. It draws recorded state
 * only. The DOM layer reads positions from `onLayout`; it gives back only its panels' boxes (`reserve`).
 */
export async function openWatch(canvas: HTMLCanvasElement, overlay: HTMLElement, store: ReplayStore,
  bundle: ReplayBundle, signal: AbortSignal, wording: QuantityLabels) {
  const loading = new GLTFLoader().loadAsync(import.meta.env.BASE_URL + "clay/residents.glb");
  // A failure is reported by the await below; this only keeps it from being unhandled first.
  loading.catch(() => {});
  const stage = await openStage(canvas, overlay, store, bundle, signal, wording);
  if (!stage) {
    void loading.then(file => disposeLibrary(file.scene), () => {});
    return;
  }
  const library = (await loading).scene;
  if (signal.aborted) { disposeLibrary(library); return; }

  const designs = rosterDesigns(bundle.residents);
  const sample = createResidentModel(bundle, residentPlacement(stage.field));
  const figures = makeFigures({
    library, apple: stage.specimen("apple"), clay: stage.clay, field: stage.field,
    roster: bundle.residents.map(({ id }, i) => ({ id, design: designs[i] })),
  });
  stage.scene.add(figures.root);
  const { rig } = stage;
  const listeners = new Set<(frame: SceneFrame) => void>();
  let views: ResidentView[] = [], last: SceneFrame | undefined, panels: readonly ScreenBox[] = [];
  stage.onFrame(clock => {
    views = sample(clock.tick, clock.fraction, stage.reducedMotion());
    if (figures.apply(views)) stage.invalidateShadows();
    stage.fadeScatter(figures.boxes());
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
        fadedScatter: stage.fadedScatter(), pxPerTile: rig.pxPerTile,
        camera: { x, y, z, height: rig.height, level: rig.level, followId: rig.followId },
      };
    },
  };
}
export type WatchScene = NonNullable<Awaited<ReturnType<typeof openWatch>>>;
