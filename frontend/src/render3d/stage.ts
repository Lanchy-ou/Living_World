import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { ReplayBundle } from "../replay/types.ts";
import type { ReplayStore } from "../replay/store.ts";
import { MapCamera } from "./camera.ts";
import { describeFrame, lensStrength, motionClock, type FrameClock } from "./description.ts";
import { coverPigments, terrainField } from "./field.ts";
import { groundStudy } from "./groundStudy.ts";
import { makeLens } from "./lens.ts";
import { clayMaterial, groundMaterial } from "./material.ts";
import { CASTERS, disposeLibrary, makeProps, type QuantityLabels } from "./props.ts";
import { quality } from "./quality.ts";
import { study } from "./study.ts";
import { buildGround, buildWater } from "./surface.ts";

export async function openStage(canvas: HTMLCanvasElement, overlay: HTMLElement, store: ReplayStore,
  bundle: ReplayBundle, signal: AbortSignal, wording: QuantityLabels) {
  // Landmarks and ground items come from the props; the scatter is the island's kit pieces.
  const files = ["clay/props.glb", "clay/island.glb"].map(path => new GLTFLoader().loadAsync(import.meta.env.BASE_URL + path));
  let library: THREE.Group, kit: THREE.Group;
  try { [library, kit] = (await Promise.all(files)).map(file => file.scene); }
  catch (error) {
    // One file failed: free whichever scene still arrives.
    for (const file of files) void file.then(loaded => disposeLibrary(loaded.scene), () => {});
    throw error;
  }
  const discard = () => { disposeLibrary(library); disposeLibrary(kit); };
  if (signal.aborted) { discard(); return; }
  let renderer: THREE.WebGLRenderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: quality.gpu }); }
  catch (error) { discard(); throw error; }
  renderer.setPixelRatio(quality.ratio(window.devicePixelRatio));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = quality.shadow.filter;
  renderer.shadowMap.autoUpdate = false;
  renderer.info.autoReset = false;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;

  const scene = new THREE.Scene();
  const sky = new THREE.Color();
  scene.background = sky;
  const field = terrainField(bundle.map.rows);
  const rig = new MapCamera(field);
  const wash = study.ground ? groundStudy(bundle.map.rows, field.seed) : undefined;
  const clay = clayMaterial(), sheet = groundMaterial(clay, coverPigments, wash);
  const look = clay.userData.look;
  const ground = buildGround(field, sheet), water = buildWater(field, look);
  const props = makeProps(library, kit, field, bundle.frames[0], clay, overlay, wording);
  const lens = makeLens(field.seed);
  const hemi = new THREE.HemisphereLight(), fill = new THREE.DirectionalLight();
  const rim = new THREE.DirectionalLight(), sun = new THREE.DirectionalLight();
  fill.position.set(1, 0.7, 0.65);
  // The rim comes from behind the subject, opposite the fixed camera, and lifts far edges.
  rim.position.set(-0.45, 0.5, -0.74);
  sun.castShadow = true;
  sun.shadow.camera.layers.enable(CASTERS);
  sun.shadow.mapSize.set(quality.shadow.size, quality.shadow.size);
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.012;
  sun.shadow.radius = quality.shadow.radius;
  scene.add(ground, water.mesh, props.root, hemi, fill, rim, sun, sun.target);

  const towardSun = new THREE.Vector3(), aim = new THREE.Matrix4();
  const axisX = new THREE.Vector3(), axisY = new THREE.Vector3(), centre = new THREE.Vector3();
  const corner = new THREE.Vector3();
  let shadowKey = "";
  // The shadow map covers what the camera shows, so a close view gets fine contact shadows.
  // Its centre moves by whole texels, which keeps the edges still while panning.
  function fitShadow() {
    const depth = rig.height * Math.SQRT2, width = rig.height * rig.camera.right / rig.camera.top;
    const reach = Math.hypot(width, depth) / 2 + 2.5;
    aim.lookAt(towardSun, centre.set(0, 0, 0), THREE.Object3D.DEFAULT_UP);
    axisX.setFromMatrixColumn(aim, 0); axisY.setFromMatrixColumn(aim, 1);
    centre.copy(rig.target);
    let halfX = reach, halfY = reach;
    if (quality.shadow.tight) {
      // QX-01: the box, seen from the sun, of everything the frame can show: its rectangle
      // swept along the view direction from the sea bed (-0.6) to the tallest crown (3.2).
      const e = rig.camera.matrixWorld.elements, side = rig.camera.right, half = rig.camera.top;
      let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      for (const a of [-side, side]) for (const b of [-half, half]) for (const level of [-0.6, 3.2]) {
        const along = (level - b * e[5]) / e[9];
        corner.set(a * e[0] + b * e[4] + along * e[8], level, a * e[2] + b * e[6] + along * e[10]);
        const x = corner.dot(axisX), y = corner.dot(axisY);
        minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y);
      }
      halfX = (maxX - minX) / 2; halfY = (maxY - minY) / 2;
      centre.addScaledVector(axisX, (minX + maxX) / 2).addScaledVector(axisY, (minY + maxY) / 2);
    }
    const texelX = 2 * halfX / sun.shadow.mapSize.x, texelY = 2 * halfY / sun.shadow.mapSize.y;
    centre.addScaledVector(axisX, Math.round(centre.dot(axisX) / texelX) * texelX - centre.dot(axisX));
    centre.addScaledVector(axisY, Math.round(centre.dot(axisY) / texelY) * texelY - centre.dot(axisY));
    const key = [centre.x, centre.y, centre.z, reach, towardSun.y].join();
    if (key === shadowKey) return;
    shadowKey = key;
    sun.target.position.copy(centre);
    sun.position.copy(centre).addScaledVector(towardSun, reach + 8);
    Object.assign(sun.shadow.camera, { left: -halfX, right: halfX, top: halfY, bottom: -halfY,
      near: 0.1, far: 2 * reach + 16 });
    sun.shadow.camera.updateProjectionMatrix();
    renderer.shadowMap.needsUpdate = true;
  }

  const tint = (night: string, day: string, t: number) => new THREE.Color(night).lerp(new THREE.Color(day), t);
  function light(day: number) {
    const twilight = 4 * day * (1 - day);
    // Cool sky light fills the shadows of a warm key. Moonlight stays grey-blue, not violet.
    hemi.color.copy(tint("#93A8C4", "#D5E3F6", day));
    hemi.groundColor.copy(tint("#59646F", "#D8C3AA", day));
    hemi.intensity = 0.7 + 0.3 * day;
    fill.color.copy(tint("#8FB0CF", "#DCE9F7", day));
    fill.intensity = 0.26 + 0.14 * day;
    rim.color.copy(tint("#A9C3E4", "#FFF1DC", day));
    rim.intensity = 0.5 + 0.55 * day;
    sun.color.copy(tint("#C4D4EC", "#FFEBD0", day)).lerp(new THREE.Color("#FFB786"), twilight);
    sun.intensity = 1.2 + 2.2 * day;
    towardSun.set(-0.5, 0.74 - 0.3 * twilight, 0.45).normalize();
    sky.copy(tint("#203347", "#538A89", day));
    look.sky.value.copy(tint("#5B7C9E", "#CFE6F2", day));
    // Scatter is warm under the sun and a faint grey-blue under the moon.
    look.graze.value.setRGB(0.035, 0.05, 0.075).lerp(new THREE.Color(0.19, 0.085, 0.043), day);
    water.light.value = day;
    if (study.light) {
      hemi.color.copy(tint("#94B8FF", "#B4D8FF", day));
      hemi.groundColor.copy(tint("#786888", "#FFBA82", day));
      hemi.intensity = 0.54 + 0.13 * day;
      fill.intensity = 0.14;
      rim.color.copy(tint("#8BCBFF", "#FFCF90", day));
      rim.intensity = 0.85 + 0.32 * day;
      sun.color.copy(tint("#9EBFFE", "#FFE3B9", day)).lerp(new THREE.Color("#FF935C"), twilight);
      sun.intensity = 1.7 + 3.65 * day;
      towardSun.set(-0.78, 0.7 - 0.2 * twilight, 0.21).normalize();
      sun.shadow.normalBias = 0.007;
    }
    lens.day.value = day;
  }

  function resize() {
    const {clientWidth: w, clientHeight: h} = canvas;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const size = renderer.getDrawingBufferSize(new THREE.Vector2());
    lens.resize(size.x, size.y);
    rig.resize(w, h);
  }
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();

  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const subscribers = new Set<(clock: FrameClock) => void>();
  let currentTick = -1, tickStart = 0, interpolate = false;
  let selection = store.getState().selectedResidentId;
  const unsubscribe = store.subscribe(() => {
    const next = store.getState().selectedResidentId;
    if (selection !== next) { rig.followId = null; selection = next; }
  });
  let animation = 0, strength = 0;
  const stats = { frames: 0, calls: 0, triangles: 0 };
  function paint() {
    renderer.info.reset();
    if (study.grade) {
      renderer.toneMapping = THREE.NeutralToneMapping;
      renderer.toneMappingExposure = 1.24;
    }
    lens.draw(renderer, scene, rig.camera, strength);
  }
  function draw(now: number) {
    const { currentTick: tick, playing, speed, bundle: current } = store.getState();
    if (current !== bundle) return;
    if (tick !== currentTick) {
      interpolate = playing && currentTick >= 0 && tick === currentTick + 1;
      tickStart = now;
      currentTick = tick;
      const frame = describeFrame(bundle.frames[tick], bundle.clock);
      wash?.update(bundle.frames[tick]);
      props.update(frame);
      light(frame.day);
      water.tick(tick * bundle.clock.tick_minutes / 5);
      shadowKey = "";
    }
    fitShadow();
    if (!playing) interpolate = false;
    const clock = motionClock(tick, now - tickStart, speed, interpolate);
    for (const update of subscribers) update(clock);
    if (props.setView(rig)) renderer.shadowMap.needsUpdate = true;
    look.dents.value = THREE.MathUtils.clamp((rig.pxPerTile - 12) / 60, 0.15, 1);
    look.prints.value = THREE.MathUtils.clamp((rig.pxPerTile - 75) / 45, 0, 1);
    if (study.clay && rig.level !== "Close") look.prints.value = 0;
    strength = lensStrength("Watch", rig.level, reduced.matches);
    paint();
    props.project(rig);
    stats.frames++;
    stats.calls = renderer.info.render.calls;
    stats.triangles = renderer.info.render.triangles;
    canvas.dataset.level = rig.level;
    canvas.dataset.tick = String(tick);
    canvas.dataset.lens = String(strength);
    animation = requestAnimationFrame(draw);
  }
  animation = requestAnimationFrame(draw);

  canvas.addEventListener("pointerdown", e => {
    if (e.button === 0) canvas.setPointerCapture(e.pointerId);
  }, {signal});
  canvas.addEventListener("pointermove", e => {
    if (canvas.hasPointerCapture(e.pointerId) && e.buttons) rig.pan(e.movementX, e.movementY);
  }, {signal});
  canvas.addEventListener("wheel", e => {
    e.preventDefault();
    const box = canvas.getBoundingClientRect();
    rig.zoom(Math.exp(-e.deltaY * 0.0015), e.clientX - box.left, e.clientY - box.top);
  }, {passive: false, signal});
  signal.addEventListener("abort", () => {
    cancelAnimationFrame(animation);
    unsubscribe();
    observer.disconnect();
    props.dispose();
    discard();
    ground.geometry.dispose();
    sheet.dispose();
    wash?.texture.dispose();
    clay.dispose();
    water.texture.dispose(); water.mesh.geometry.dispose(); water.mesh.material.dispose();
    sun.shadow.dispose(); lens.dispose(); renderer.dispose();
  }, {once: true});
  return { rig, field, scene, stats, clay,
    onFrame(fn: (clock: FrameClock) => void) {
      subscribers.add(fn);
      return () => subscribers.delete(fn);
    },
    fadeScatter(poses: readonly THREE.Box3[]) {
      if (props.fadeScatter(poses)) renderer.shadowMap.needsUpdate = true;
    },
    /** The observer's motion preference: no lens, no bob. The view has no camera easing. */
    reducedMotion: () => reduced.matches,
    /** A figure moved or changed: draw the sun's shadow map again with the next frame. */
    invalidateShadows() { renderer.shadowMap.needsUpdate = true; },
    /** Full-detail geometry of a prop, for a layer that draws carried items. */
    specimen: props.specimen,
    reword: props.reword,
    keepClear: props.keepClear,
    badgeBoxes: () => props.badgeBoxes(rig),
    fadedScatter: props.faded,
    /**
     * Draw an isolated scene (a resident portrait) at `width` x `height` CSS pixels and copy
     * it into a 2D canvas. The scene is drawn in a corner of the map's own buffer, copied,
     * and the map is painted again in the same task, so it never reaches the screen. The
     * clay look is set to daylight for the copy: a portrait does not follow the map's clock.
     */
    capture(subject: THREE.Scene, camera: THREE.Camera, width: number, height: number, into: HTMLCanvasElement) {
      const ratio = renderer.getPixelRatio(), w = Math.round(width * ratio), h = Math.round(height * ratio);
      if (w > canvas.width || h > canvas.height) return;
      const pending = renderer.shadowMap.needsUpdate;
      const graze = look.graze.value.clone(), prints = look.prints.value, dents = look.dents.value;
      look.graze.value.setRGB(0.19, 0.085, 0.043);
      look.prints.value = 0;
      look.dents.value = 1;
      renderer.shadowMap.needsUpdate = false;
      renderer.setViewport(0, 0, width, height);
      renderer.setScissor(0, 0, width, height);
      renderer.setScissorTest(true);
      if (study.grade) {
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.06;
      }
      renderer.render(subject, camera);
      into.width = w;
      into.height = h;
      into.getContext("2d")!.drawImage(canvas, 0, canvas.height - h, w, h, 0, 0, w, h);
      renderer.setScissorTest(false);
      renderer.setViewport(0, 0, canvas.clientWidth, canvas.clientHeight);
      look.graze.value.copy(graze);
      look.prints.value = prints;
      look.dents.value = dents;
      renderer.shadowMap.needsUpdate = pending;
      paint();
    },
  };
}
export type IslandStage = NonNullable<Awaited<ReturnType<typeof openStage>>>;
