import type { Vector2, Vector3 } from "three";
import { YAW, type TerrainField } from "./field.ts";

/** Read once when a Watch stage opens. Unrecognised options preserve the original image. */
export function readRenderOptions(search: string) {
  const query = new URLSearchParams(search);
  const high = query.get("quality") === "high";
  return { high, samples: high ? 4 : 2, blur: high ? 0.38 : 1 } as const;
}

const sin = Math.sin(YAW), cos = Math.cos(YAW);

/** Half-span of the visible ground and raised objects along one light-space axis. */
function extent(axis: Vector3, width: number, depth: number, height: number) {
  const across = axis.x * cos - axis.z * sin;
  const back = axis.x * sin + axis.z * cos;
  // At 45° each tile of rise also moves the visible footprint one tile toward us.
  return Math.abs(across) * width / 2 + Math.abs(back) * depth / 2
    + Math.abs(back + axis.y) * height + 0.25;
}

export function fitSun(high: boolean, target: Vector3, centre: Vector3, x: Vector3, y: Vector3,
  width: number, depth: number, size: Vector2, field: Pick<TerrainField, "minY" | "maxY">) {
  const reach = Math.hypot(width, depth) / 2 + 2.5;
  // Include the coast and the entire relief range. Following a hill changes the
  // target height, but must never rescale a shadow texel at a fixed zoom.
  const relief = Math.max(0, field.maxY) - Math.min(0, field.minY);
  const height = 3.5 + relief;
  const right = high ? extent(x, width, depth, height) : reach;
  const top = high ? extent(y, width, depth, height) : reach;
  const stepX = 2 * right / size.x, stepY = 2 * top / size.y;
  centre.copy(target);
  centre.addScaledVector(x, Math.round(centre.dot(x) / stepX) * stepX - centre.dot(x));
  centre.addScaledVector(y, Math.round(centre.dot(y) / stepY) * stepY - centre.dot(y));
  return { right, top, distance: high ? reach + relief * Math.SQRT2 : reach };
}
