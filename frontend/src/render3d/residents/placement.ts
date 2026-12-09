import { frameEntities, type DisplayFrame, type ResidentFrame } from "../../replay/types.ts";
import { isFrame } from "../entityRows.ts";

export type Tile = ResidentFrame["position"];
export interface GroundPoint { readonly x: number; readonly z: number }

/** World X/Z in tile units, +Z down the map. Angles in radians from +Z toward +X. */
export interface ResidentPlacement {
  readonly tileCenter: (tile: Tile) => GroundPoint;
  /** A camera-side stand point and an in-tile edge through it, for sharing and lying. */
  readonly landmark: (tile: Tile) => {
    readonly stand: GroundPoint;
    readonly sleeperYaw: number;
    readonly halfSpan: number;
  } | null;
  readonly cameraYaw: number;
}

export function standAt(tile: Tile, placement: ResidentPlacement): GroundPoint {
  return placement.landmark(tile)?.stand ?? placement.tileCenter(tile);
}

/**
 * Half the width and depth of a shelter frame, in tiles, along its sculpt's own axes: `u`
 * to the observer's right and `v` toward the camera, since a sculpt faces the map camera.
 * The frame is wider than its tile.
 */
export const FRAME = { halfWidth: 0.7, halfDepth: 0.52 } as const;
/** From a frame's edge to the middle of a figure standing outside it. */
const CLEAR = 0.2;

/** A point of a sculpt's axes on the map. */
function fromSculpt(centre: GroundPoint, u: number, v: number, yaw: number): GroundPoint {
  return { x: centre.x + u * Math.cos(yaw) + v * Math.sin(yaw), z: centre.z - u * Math.sin(yaw) + v * Math.cos(yaw) };
}

/**
 * Where a figure coming from `from` stands at a frame: outside it, on the line from the
 * frame's centre to `from`, with room for its body.
 */
export function outsideFrame(centre: GroundPoint, from: GroundPoint, yaw: number): GroundPoint {
  const dx = from.x - centre.x, dz = from.z - centre.z;
  const u = dx * Math.cos(yaw) - dz * Math.sin(yaw), v = dx * Math.sin(yaw) + dz * Math.cos(yaw);
  const t = Math.min((FRAME.halfWidth + CLEAR) / Math.abs(u), (FRAME.halfDepth + CLEAR) / Math.abs(v));
  return { x: centre.x + t * dx, z: centre.z + t * dz };
}

/**
 * Where the figures of a frame's own tile stand: outside its camera-side edge first, where
 * the roof hides nothing, then outside its two ends.
 */
export function frameSpot(centre: GroundPoint, nth: number, yaw: number): GroundPoint {
  const front = FRAME.halfDepth + CLEAR, end = FRAME.halfWidth + CLEAR;
  const [u, v] = [[-0.35, front], [0.35, front], [-end, 0], [end, 0]][nth % 4];
  return fromSculpt(centre, u, v, yaw);
}

/**
 * A tile that a deposit, a structure or a process stands on in this frame (display/0.3)
 * has its middle taken, as a landmark tile has: a resident there stands on the tile's
 * camera-side edge, and a sleeper lies along that edge. A landmark is tall and the
 * figure stands in front of it; these sculpts are low, so the figure stands on the half
 * of the edge that is off the camera's line and leaves the sculpt in view. A shelter
 * frame is wider than its tile: the figure stands outside its camera-side edge.
 */
function besideEntity(tile: Tile, placement: ResidentPlacement, frame: boolean) {
  const centre = placement.tileCenter(tile);
  if (frame) {
    const yaw = placement.cameraYaw;
    return { stand: fromSculpt(centre, -0.2, FRAME.halfDepth + CLEAR, yaw), sleeperYaw: yaw + Math.PI / 2, halfSpan: 0.28 };
  }
  const stand = { x: centre.x - Math.tan(placement.cameraYaw) * 0.5, z: centre.z + 0.5 };
  // The edge line starts at 0.04 of the tile, as a landmark's does.
  return { stand, sleeperYaw: Math.PI / 2, halfSpan: stand.x - (centre.x - 0.46) };
}

/** Slots depend on frame occupants (including remains), in the validated roster order. */
export function frameSlots(frame: DisplayFrame, placement: ResidentPlacement) {
  const corpses = new Map(frame.corpses.map(c => [c.resident_id, c]));
  // The tiles a deposit, a structure or a process stands on, and whether it is a frame.
  const taken = new Map<string, boolean>();
  for (const row of frameEntities(frame)) {
    if (row.where.kind === "tile" && row.kind !== "item") taken.set(row.where.id, isFrame(row) || taken.get(row.where.id) === true);
  }
  const groups = new Map<string, string[]>();
  const occupants = frame.residents.flatMap(resident => {
    const corpse = resident.alive ? undefined : corpses.get(resident.id);
    if (!resident.alive && !corpse) return [];
    const tile = corpse?.position ?? resident.position;
    const key = `${tile.x},${tile.y}`;
    const group = groups.get(key) ?? [];
    groups.set(key, group);
    const index = group.push(resident.id) - 1;
    return [{ resident, corpseId: corpse?.id ?? null, tile, group, index }];
  });
  return occupants.map(({ resident, corpseId, tile, group, index }) => {
    const sculpt = taken.get(`${tile.x},${tile.y}`);
    const landmark = placement.landmark(tile) ?? (sculpt === undefined ? null : besideEntity(tile, placement, sculpt));
    const centre = landmark?.stand ?? placement.tileCenter(tile);
    const axis = landmark?.sleeperYaw ?? Math.PI / 2;
    const span = Math.min(.28, landmark?.halfSpan ?? .28);
    const offset = group.length === 1 ? 0 : span * (2 * index / (group.length - 1) - 1);
    const position = { x: centre.x + offset * Math.sin(axis), z: centre.z + offset * Math.cos(axis) };
    return { resident, tile, corpseId, position, sleeperYaw: landmark?.sleeperYaw };
  });
}
