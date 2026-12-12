import { OrthographicCamera, PerspectiveCamera, Vector3, MathUtils } from "three";
import { YAW, type Point, type TerrainField } from "./field.ts";
import type { Distance } from "./description.ts";

const sin = Math.sin(YAW), cos = Math.cos(YAW), pitch = Math.SQRT1_2;
const direction = new Vector3(sin * pitch, pitch, cos * pitch);
const right = new Vector3(cos, 0, -sin);
const back = new Vector3(sin, 0, cos);

type CameraField = Pick<TerrainField, "width" | "height" | "land"> &
  ({ hasRelief: false } | Pick<TerrainField, "hasRelief" | "groundY" | "minY" | "maxY">);

/** World-to-stage coordinates use CSS pixels, independent of the backing-store DPR. */
export class MapCamera {
  readonly camera = new OrthographicCamera();
  readonly target = new Vector3();
  level: Distance = "Island";
  height = 1;
  followId: string | null = null;
  private widthPx = 1;
  private heightPx = 1;
  private fullHeight = 1;
  private readonly centre: Vector3;
  private readonly bounds;
  private readonly distance: number;
  private readonly land: readonly (Point & { y: number })[];
  private readonly lift: (x: number, z: number) => number;

  constructor(field: CameraField) {
    this.lift = field.hasRelief ? field.groundY : () => 0;
    this.land = field.land.map(({ x, z }) => ({ x, y: this.lift(x, z), z }));
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    let left = Infinity, rightEdge = -Infinity, near = -Infinity, far = Infinity;
    // At 45 degrees a unit of elevation shifts the projected depth by one tile.
    const points = this.land.length ? this.land :
      [{ x: 0.5, y: 0, z: 0.5 }, { x: field.width - 0.5, y: 0, z: field.height - 0.5 }];
    for (const {x, y, z} of points) {
      minX = Math.min(minX, x); maxX = Math.max(maxX, x);
      minZ = Math.min(minZ, z); maxZ = Math.max(maxZ, z);
      const u = cos * x - sin * z, v = sin * x + cos * z - y;
      left = Math.min(left, u); rightEdge = Math.max(rightEdge, u);
      near = Math.max(near, v); far = Math.min(far, v);
    }
    this.bounds = { minX, maxX, minZ, maxZ, worldW: rightEdge - left + 2,
      worldH: (near - far + 3.4) * pitch };
    this.centre = right.clone().multiplyScalar((left + rightEdge) / 2)
      .addScaledVector(back, (near + far) / 2 - 0.65);
    const rise = field.hasRelief ? Math.max(Math.abs(field.minY), Math.abs(field.maxY)) : 0;
    this.distance = Math.hypot(field.width, field.height) + rise + 32;
    this.camera.near = 0.1;
    this.camera.far = this.distance * 3;
  }

  resize(width: number, height: number) {
    this.widthPx = width;
    this.heightPx = height;
    // The small bundled example still needs three distinct, ordered zoom stops.
    this.fullHeight = Math.max(16, 1.12 * Math.max(this.bounds.worldH, this.bounds.worldW * height / width));
    if (this.level === "Island") this.stop("Island");
    else this.apply();
  }

  stop(level: Distance) {
    this.followId = null;
    this.level = level;
    this.height = level === "Island" ? this.fullHeight : level === "Mid" ? 15 : 6.5;
    if (level === "Island") this.target.copy(this.centre);
    this.apply();
  }

  get pxPerTile() { return this.heightPx / this.height; }

  private apply() {
    const half = this.height / 2, side = half * this.widthPx / this.heightPx;
    Object.assign(this.camera, { left: -side, right: side, top: half, bottom: -half });
    this.camera.position.copy(this.target).addScaledVector(direction, this.distance);
    this.camera.lookAt(this.target);
    this.camera.updateProjectionMatrix();
    this.camera.updateMatrixWorld();
  }

  private clamp() {
    const b = this.bounds;
    this.target.x = MathUtils.clamp(this.target.x, b.minX, b.maxX);
    this.target.z = MathUtils.clamp(this.target.z, b.minZ, b.maxZ);
    // A rectangular clamp alone can leave a disconnected or concave island offscreen.
    // Find the smallest shift that puts a recorded land centre inside the viewport.
    const halfH = this.height * 0.49, halfW = halfH * this.widthPx / this.heightPx;
    let best = Infinity, shiftU = 0, shiftV = 0;
    for (const p of this.land) {
      const x = p.x - this.target.x, z = p.z - this.target.z;
      const u = cos * x - sin * z, v = (sin * x + cos * z - p.y + this.target.y) * pitch;
      const du = u - MathUtils.clamp(u, -halfW, halfW);
      const dv = v - MathUtils.clamp(v, -halfH, halfH);
      if (du === 0 && dv === 0) return;
      const length = du * du + dv * dv;
      if (length < best) { best = length; shiftU = du; shiftV = dv; }
    }
    this.target.addScaledVector(right, shiftU).addScaledVector(back, shiftV / pitch);
  }

  private shift(dx: number, dy: number) {
    this.target.addScaledVector(right, dx).addScaledVector(back, dy / pitch);
    this.clamp();
    this.apply();
  }

  pan(dx: number, dy: number) {
    this.followId = null;
    this.shift(-dx / this.pxPerTile, -dy / this.pxPerTile);
  }

  zoom(factor: number, px = this.widthPx / 2, py = this.heightPx / 2) {
    this.followId = null;
    const oldScale = 1 / this.pxPerTile;
    this.height = MathUtils.clamp(this.height / factor, 6.5, this.fullHeight);
    const delta = oldScale - 1 / this.pxPerTile;
    this.level = this.height === this.fullHeight ? "Island" : this.height <= 10.75 ? "Close" : "Mid";
    this.shift((px - this.widthPx / 2) * delta, (py - this.heightPx / 2) * delta);
  }

  follow(id: string, position: Point) {
    if (id !== this.followId) return;
    this.focus(position);
  }

  focus(position: Point) {
    this.target.set(position.x, this.lift(position.x, position.z), position.z);
    this.clamp();
    this.apply();
  }

  project(x: number, y: number, z: number) {
    const point = new Vector3(x, y, z).project(this.camera);
    return { x: (1 + point.x) * this.widthPx / 2, y: (1 - point.y) * this.heightPx / 2,
      inside: Math.abs(point.x) <= 1 && Math.abs(point.y) <= 1 && Math.abs(point.z) <= 1 };
  }
}

/** FE-04 supplies an isolated resident portrait scene. There is no map lens in this pass. */
export function portraitCamera(aspect: number, centre: Vector3, subjectHeight: number) {
  const camera = new PerspectiveCamera(12, aspect, 0.01, 100);
  const distance = subjectHeight * 0.57 / Math.tan(Math.PI / 30);
  camera.position.copy(centre).addScaledVector(new Vector3(0.18, 0.12, 1).normalize(), distance);
  camera.lookAt(centre);
  camera.updateMatrixWorld();
  return camera;
}
