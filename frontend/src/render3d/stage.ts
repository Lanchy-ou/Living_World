import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { ReplayBundle } from "../replay/types.ts";
import type { ReplayStore } from "../replay/store.ts";
import { MapCamera } from "./camera.ts";
import { describeFrame, lensStrength, motionClock, type FrameClock } from "./description.ts";
import { terrainField } from "./field.ts";
import { makeLens } from "./lens.ts";
import { clayMaterial } from "./material.ts";
import { disposeLibrary, makeProps } from "./props.ts";
import { buildGround, buildWater } from "./surface.ts";

export async function openStage(canvas: HTMLCanvasElement, overlay: HTMLElement, store: ReplayStore,
  bundle: ReplayBundle, signal: AbortSignal) {
  const library = (await new GLTFLoader().loadAsync(import.meta.env.BASE_URL + "clay/props.glb")).scene;
  if (signal.aborted) { disposeLibrary(library); return; }
  let renderer: THREE.WebGLRenderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "low-power" }); }
  catch (error) { disposeLibrary(library); throw error; }
  renderer.setPixelRatio(Math.min(1.5, window.devicePixelRatio));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.info.autoReset = false;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;

  const scene = new THREE.Scene();
  const sky = new THREE.Color();
  scene.background = sky;
  const field = terrainField(bundle.map.rows);
  const rig = new MapCamera(field);
  const clay = clayMaterial();
  const ground = buildGround(field, clay), water = buildWater(field);
  const props = makeProps(library, field, bundle.frames[0], clay, overlay);
  const lens = makeLens();
  const hemi = new THREE.HemisphereLight(), fill = new THREE.DirectionalLight(), sun = new THREE.DirectionalLight();
  fill.position.set(1, 0.7, 0.65);
  const span = Math.max(field.width, field.height, 8);
  sun.target.position.set(field.width / 2, 0, field.height / 2);
  sun.position.copy(sun.target.position).add(new THREE.Vector3(-0.4, 0.8, 0.5).multiplyScalar(span));
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -span * 0.75, right: span * 0.75,
    top: span * 0.75, bottom: -span * 0.75, near: 0.1, far: span * 3 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.009;
  scene.add(ground, water.mesh, props.root, hemi, fill, sun, sun.target);

  function light(day: number) {
    const twilight = 4 * day * (1 - day);
    hemi.color.set("#B1C6EF").lerp(new THREE.Color("#FFF7EE"), day);
    hemi.groundColor.set("#888BAC").lerp(new THREE.Color("#E4D4C9"), day);
    hemi.intensity = 0.94 + 0.51 * day;
    fill.color.set("#A2C6E8").lerp(new THREE.Color("#DEEFFF"), day);
    fill.intensity = 0.6 + 0.32 * day;
    sun.color.set("#B5CDF4").lerp(new THREE.Color("#FFF0DE"), day).lerp(new THREE.Color("#FFB786"), twilight);
    sun.intensity = 0.88 + 2.07 * day;
    sun.position.y = span * (0.8 - 0.35 * twilight);
    sky.set("#203347").lerp(new THREE.Color("#538A89"), day);
    water.light.value = day;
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
  let lastLevel: string | undefined;
  let animation = 0;
  const stats = { frames: 0, calls: 0, triangles: 0 };
  function draw(now: number) {
    const { currentTick: tick, playing, speed, bundle: current } = store.getState();
    if (current !== bundle) return;
    if (tick !== currentTick) {
      interpolate = playing && currentTick >= 0 && tick === currentTick + 1;
      tickStart = now;
      currentTick = tick;
      const frame = describeFrame(bundle.frames[tick], bundle.clock);
      props.update(frame);
      light(frame.day);
      water.tick(tick * bundle.clock.tick_minutes / 5);
      renderer.shadowMap.needsUpdate = true;
    }
    if (!playing) interpolate = false;
    const clock = motionClock(tick, now - tickStart, speed, interpolate);
    for (const update of subscribers) update(clock);
    if (rig.level !== lastLevel) {
      props.setDistance(rig.level === "Island");
      renderer.shadowMap.needsUpdate = true;
      lastLevel = rig.level;
    }
    const strength = lensStrength("Watch", rig.level, reduced.matches);
    renderer.info.reset();
    lens.draw(renderer, scene, rig.camera, strength);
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
    disposeLibrary(library);
    ground.geometry.dispose();
    clay.dispose();
    water.texture.dispose(); water.mesh.geometry.dispose(); water.mesh.material.dispose();
    sun.shadow.dispose(); lens.dispose(); renderer.dispose();
  }, {once: true});
  return { rig, field, scene, stats,
    onFrame(fn: (clock: FrameClock) => void) {
      subscribers.add(fn);
      return () => subscribers.delete(fn);
    },
    fadeScatter(poses: readonly THREE.Box3[]) {
      if (props.fadeScatter(poses)) renderer.shadowMap.needsUpdate = true;
    },
  };
}
export type IslandStage = NonNullable<Awaited<ReturnType<typeof openStage>>>;
