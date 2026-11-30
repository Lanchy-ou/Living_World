// Shared orthographic camera rig for every demo: fixed 45° pitch and fixed yaw, so the three
// art directions can be compared screenshot to screenshot. Pan, zoom-at-cursor, framing and
// smooth focus. Display math only.
import * as THREE from "three";

export const PITCH = THREE.MathUtils.degToRad(45);
export const YAW = THREE.MathUtils.degToRad(28);
const DIST = 120;

export type ViewLevel = "full" | "mid" | "close";
/** Visible world height (tile units) at each level; "full" is computed from the island. */
export const LEVEL_HEIGHT: Record<Exclude<ViewLevel, "full">, number> = { mid: 15, close: 6.5 };

export class OrthoRig {
  readonly camera: THREE.OrthographicCamera;
  readonly target = new THREE.Vector3(32, 0, 33);
  /** Visible world height in tile units. */
  height = 50;
  private goalTarget: THREE.Vector3 | null = null;
  private goalHeight: number | null = null;
  private w = 1;
  private h = 1;
  private readonly ray = new THREE.Raycaster();
  private readonly plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -0.15);
  minHeight = 4;
  maxHeight = 80;
  fullHeight = 50;
  fullTarget = new THREE.Vector3(32, 0, 33);

  constructor() {
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 400);
    this.apply();
  }

  get dir(): THREE.Vector3 {
    return new THREE.Vector3(Math.sin(YAW) * Math.cos(PITCH), Math.sin(PITCH), Math.cos(YAW) * Math.cos(PITCH));
  }

  setSize(w: number, h: number): void {
    this.w = Math.max(1, w);
    this.h = Math.max(1, h);
    this.apply();
  }

  get pxPerUnit(): number {
    return this.h / this.height;
  }

  apply(): void {
    const aspect = this.w / this.h;
    const hh = this.height / 2;
    this.camera.left = -hh * aspect;
    this.camera.right = hh * aspect;
    this.camera.top = hh;
    this.camera.bottom = -hh;
    this.camera.position.copy(this.target).addScaledVector(this.dir, DIST);
    this.camera.lookAt(this.target);
    this.camera.updateProjectionMatrix();
    this.camera.updateMatrixWorld();
  }

  /** Frames a set of world points (the island) and remembers it as the "full" view. */
  frame(points: THREE.Vector3[], margin = 1.08, offsetPx = 0): void {
    this.apply();
    const cam = this.camera;
    const inv = cam.matrixWorldInverse;
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    const v = new THREE.Vector3();
    for (const p of points) {
      v.copy(p).applyMatrix4(inv);
      minX = Math.min(minX, v.x); maxX = Math.max(maxX, v.x);
      minY = Math.min(minY, v.y); maxY = Math.max(maxY, v.y);
    }
    const aspect = this.w / this.h;
    const need = Math.max(maxY - minY, (maxX - minX) / aspect) * margin;
    // centre: convert the view-space centre back to a ground target
    const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
    const centre = new THREE.Vector3(cx, cy, 0).applyMatrix4(cam.matrixWorld);
    const ground = this.groundUnder(centre);
    this.fullHeight = need;
    this.fullTarget.copy(ground);
    // shift so a panel on the right does not cover the island centre
    if (offsetPx) this.fullTarget.addScaledVector(this.rightVector(), (offsetPx / this.h) * need);
  }

  private rightVector(): THREE.Vector3 {
    return new THREE.Vector3(Math.cos(YAW), 0, -Math.sin(YAW));
  }

  private groundUnder(viewPoint: THREE.Vector3): THREE.Vector3 {
    const dir = this.dir.negate();
    const r = new THREE.Ray(viewPoint.clone().addScaledVector(dir, -DIST), dir);
    const out = new THREE.Vector3();
    r.intersectPlane(this.plane, out);
    return out;
  }

  ndc(px: number, py: number): THREE.Vector2 {
    return new THREE.Vector2((px / this.w) * 2 - 1, -(py / this.h) * 2 + 1);
  }

  groundAt(px: number, py: number): THREE.Vector3 {
    this.ray.setFromCamera(this.ndc(px, py), this.camera);
    const out = new THREE.Vector3();
    this.ray.ray.intersectPlane(this.plane, out);
    return out;
  }

  raycaster(px: number, py: number): THREE.Raycaster {
    this.ray.setFromCamera(this.ndc(px, py), this.camera);
    return this.ray;
  }

  pan(dx: number, dy: number): void {
    this.cancelGoal();
    const a = this.groundAt(0, 0), b = this.groundAt(dx, dy);
    this.target.sub(b.sub(a));
    this.clampTarget();
    this.apply();
  }

  zoomAt(factor: number, px: number, py: number): void {
    this.cancelGoal();
    const before = this.groundAt(px, py);
    this.height = THREE.MathUtils.clamp(this.height / factor, this.minHeight, this.maxHeight);
    this.apply();
    const after = this.groundAt(px, py);
    this.target.add(before.sub(after));
    this.clampTarget();
    this.apply();
  }

  private clampTarget(): void {
    this.target.x = THREE.MathUtils.clamp(this.target.x, 4, 60);
    this.target.z = THREE.MathUtils.clamp(this.target.z, 6, 62);
  }

  cancelGoal(): void {
    this.goalTarget = null;
    this.goalHeight = null;
  }

  goTo(target: THREE.Vector3 | null, height: number | null, instant = false): void {
    if (instant) {
      if (target) this.target.copy(target);
      if (height) this.height = height;
      this.cancelGoal();
      this.apply();
      return;
    }
    this.goalTarget = target ? target.clone() : null;
    this.goalHeight = height;
  }

  /** Eases toward the goal. Returns true while moving. */
  step(dt: number): boolean {
    if (!this.goalTarget && this.goalHeight === null) return false;
    const k = 1 - Math.exp(-dt * 7);
    if (this.goalTarget) {
      this.target.lerp(this.goalTarget, k);
      if (this.target.distanceTo(this.goalTarget) < 0.01) { this.target.copy(this.goalTarget); this.goalTarget = null; }
    }
    if (this.goalHeight !== null) {
      this.height += (this.goalHeight - this.height) * k;
      if (Math.abs(this.height - this.goalHeight) < 0.01) { this.height = this.goalHeight; this.goalHeight = null; }
    }
    this.apply();
    return true;
  }

  level(): ViewLevel {
    if (this.height <= (LEVEL_HEIGHT.close + LEVEL_HEIGHT.mid) / 2) return "close";
    if (this.height <= (LEVEL_HEIGHT.mid + this.fullHeight) / 2) return "mid";
    return "full";
  }

  project(p: THREE.Vector3): { x: number; y: number; inside: boolean } {
    const v = p.clone().project(this.camera);
    return { x: ((v.x + 1) / 2) * this.w, y: ((1 - v.y) / 2) * this.h, inside: Math.abs(v.x) <= 1.05 && Math.abs(v.y) <= 1.05 };
  }
}
