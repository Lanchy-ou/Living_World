import { YAW, type Point, type TerrainField } from "./field.ts";
import type { ResidentPlacement } from "./residents/index.ts";

/**
 * The resident model's view of the terrain field. A landmark tile gives its stand point on
 * the tile edge facing the camera. The sleeper line runs along +X, so a sleeper's yaw is
 * π/2. The stand point is off the middle of that line, so the room for shared occupants is
 * the shorter distance from the stand point to an end of the line.
 */
export function residentPlacement(field: Pick<TerrainField, "landmarks">): ResidentPlacement {
  const marks = new Map(field.landmarks.map(mark => [mark.tile.x + "," + mark.tile.z, mark]));
  return {
    tileCenter: ({ x, y }) => ({ x: x + 0.5, z: y + 0.5 }),
    landmark({ x, y }) {
      const mark = marks.get(x + "," + y);
      if (!mark) return null;
      const { stand, sleeperLine } = mark;
      const reach = (end: Point) => Math.hypot(end.x - stand.x, end.z - stand.z);
      return { stand, sleeperYaw: Math.PI / 2, halfSpan: Math.min(reach(sleeperLine[0]), reach(sleeperLine[1])) };
    },
    cameraYaw: YAW,
  };
}
