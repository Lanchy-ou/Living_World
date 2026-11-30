import type { DisplayFrame, ResidentFrame } from "../../replay/types.ts";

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

/** Slots depend on frame occupants (including remains), in the validated roster order. */
export function frameSlots(frame: DisplayFrame, placement: ResidentPlacement) {
  const corpses = new Map(frame.corpses.map(c => [c.resident_id, c]));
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
    const landmark = placement.landmark(tile);
    const centre = landmark?.stand ?? placement.tileCenter(tile);
    const axis = landmark?.sleeperYaw ?? Math.PI / 2;
    const span = Math.min(.28, landmark?.halfSpan ?? .28);
    const offset = group.length === 1 ? 0 : span * (2 * index / (group.length - 1) - 1);
    const position = { x: centre.x + offset * Math.sin(axis), z: centre.z + offset * Math.cos(axis) };
    return { resident, tile, corpseId, position, sleeperYaw: landmark?.sleeperYaw };
  });
}
