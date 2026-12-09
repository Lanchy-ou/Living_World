import { frameEntities, type DisplayFrame, type EntityRow, type ReplayBundle } from "../../replay/types.ts";
import { isFrame } from "../entityRows.ts";
import { frameSpot, outsideFrame, type GroundPoint, type ResidentPlacement, type Tile } from "./placement.ts";

/** The stances of `clay/poses.glb` (tools/blender/poses/catalogue.py). */
export type Stance = "gather" | "strike" | "combine" | "build" | "light";

/**
 * The stance of an active action, by its verb (display-envelope-v0.3 §6). `cut` shares the
 * raised arm of `strike` (OQ-ART-04-1 item 6). `contribute` has no stance of its own
 * (OQ-DE-04-1 item 7): Watch draws it as `build`, the work on a shelter.
 */
const STANCES = new Map<string, Stance>([["gather", "gather"], ["strike", "strike"], ["cut", "strike"],
  ["combine", "combine"], ["build", "build"], ["light", "light"], ["contribute", "build"]]);
/** `contribute` settles no rule; it shows the post and cord of the stance it borrows. */
const BORROWED = new Map([["contribute", "mark_shelter_site"]]);

export interface Work {
  readonly stance: Stance;
  /**
   * The rule whose items the hands show. It is read from the `act_settled` row of the same
   * intent, which may lie after the current tick (OQ-DE-04-1 item 6). Null while the
   * recording has no such row: the stance then has empty hands.
   */
  readonly rule: string | null;
  /** Where the work is done, when the recording names a target that this frame shows. */
  readonly target: Target | null;
}
/** The middle of the target's tile, and whether a shelter frame stands there. */
export type Target = GroundPoint & { readonly frame: boolean };

/**
 * What the recording says about each action as a whole: the rule that settled it and the
 * thing it was aimed at. Built once per replay, on the first frame that needs it.
 */
export function workIndex(bundle: Pick<ReplayBundle, "events">) {
  let read: { rules: Map<string, string>; targets: Map<string, string> } | undefined;
  function index() {
    if (read) return read;
    read = { rules: new Map(), targets: new Map() };
    for (const event of bundle.events) {
      if (event.intent_id === null) continue;
      // An act that matched no rule settles with a null rule: it names no items.
      if (event.type === "act_settled" && event.payload.rule_id !== null && !read.rules.has(event.intent_id)) {
        read.rules.set(event.intent_id, event.payload.rule_id);
      }
      if (event.type === "action_started" && event.target_id !== null) read.targets.set(event.intent_id, event.target_id);
    }
    return read;
  }
  return {
    rule: (intentId: string) => index().rules.get(intentId) ?? null,
    target: (intentId: string) => index().targets.get(intentId) ?? null,
  };
}
export type WorkIndex = ReturnType<typeof workIndex>;

const centre = ({ x, y }: Tile): GroundPoint => ({ x: x + 0.5, z: y + 0.5 });

/** Where a recorded target is in this frame: an entity row, a fruit tree or a resident. */
function locate(frame: DisplayFrame, rows: readonly EntityRow[], id: string): Target | null {
  const row = rows.find(candidate => candidate.id === id);
  const found = row ?? frame.fruit_trees.find(tree => tree.id === id) ?? frame.residents.find(resident => resident.id === id);
  return found ? { ...centre(found.position), frame: row !== undefined && isFrame(row) } : null;
}

/** The work a resident's active action shows in one frame, or null for any other action. */
export function workOf(frame: DisplayFrame, action: DisplayFrame["residents"][number]["active_action"],
  index: WorkIndex): Work | null {
  const stance = action === null ? undefined : STANCES.get(action.action_type);
  if (action === null || stance === undefined) return null;
  const targetId = index.target(action.intent_id);
  return {
    stance, rule: index.rule(action.intent_id) ?? BORROWED.get(action.action_type) ?? null,
    target: targetId === null ? null : locate(frame, frameEntities(frame), targetId),
  };
}

/**
 * The sleeper slots of the shelter sculpt: `beds[n - 1][i]` is where the i-th of n
 * sleepers lies, in the sculpt's own axes (`u` to the observer's right, `v` toward the
 * camera) with the body's turn from the sculpt's facing.
 */
export type ShelterBeds = readonly (readonly { readonly u: number; readonly v: number; readonly turn: number }[])[];

/**
 * Who sleeps in a shelter in this frame, and where each lies (display-envelope-v0.3 §6):
 * a resident whose `sleep` settles as `sleep_in_shelter`, which the rule allows on the
 * shelter's tile or the one next to it. The recording does not name the shelter, so it is
 * the nearest one within that reach, the first row among equals. The sleepers of one
 * shelter take its slots in roster order (owner, 2026-12-09); one more than the sculpt
 * has slots for sleeps where it stands.
 */
export function shelterSleepers(frame: DisplayFrame, index: WorkIndex, beds: ShelterBeds, placement: ResidentPlacement) {
  const shelters = frameEntities(frame).filter(row => row.archetype_id === "shelter" && row.where.kind === "tile");
  const sleepers = new Map<EntityRow, string[]>();
  for (const { id, alive, position, active_action: action } of frame.residents) {
    if (!alive || action?.action_type !== "sleep" || index.rule(action.intent_id) !== "sleep_in_shelter") continue;
    const reach = (row: EntityRow) => Math.max(Math.abs(row.position.x - position.x), Math.abs(row.position.y - position.y));
    const shelter = shelters.find(row => reach(row) === 0) ?? shelters.find(row => reach(row) === 1);
    if (shelter) sleepers.set(shelter, [...sleepers.get(shelter) ?? [], id]);
  }
  const lying = new Map<string, { position: GroundPoint; yaw: number }>();
  const yaw = placement.cameraYaw, cos = Math.cos(yaw), sin = Math.sin(yaw);
  for (const [shelter, ids] of sleepers) {
    const middle = centre(shelter.position), slots = beds[Math.min(ids.length, beds.length) - 1] ?? [];
    slots.forEach(({ u, v, turn }, i) => lying.set(ids[i], {
      position: { x: middle.x + u * cos + v * sin, z: middle.z - u * sin + v * cos }, yaw: yaw + turn,
    }));
  }
  return lying;
}

/** How far from the camera line a figure turns when it works on its own tile, in order of use. */
const TURNS = [70, -70, 125, -125].map(degrees => degrees * Math.PI / 180);
/** How far to the side of the first the next workers of one tile stand, in tiles, in order of use. */
const SIDES = [0, 0.34, -0.34, 0.68, -0.68];

/**
 * Where a working figure stands and which way it faces. It goes to the edge of its own
 * tile nearest its target and faces it. A target on the figure's own tile is approached
 * from its side, a little behind it, turned between profile and three quarters so the
 * stance reads (OQ-ART-04-1 item 7). `nth` spreads several workers of one tile: round a
 * target of their own tile, side by side toward a target elsewhere, and round a frame.
 *
 * A shelter frame is wider than its tile, so a builder on its tile or next to it stands
 * outside the frame, at the edge nearest to where it came from, and faces in (owner,
 * 2026-12-09). From the frame's own tile that is a step past the tile's edge.
 */
export function workPlace(tile: Tile, target: Target, nth: number, placement: ResidentPlacement) {
  const own = placement.tileCenter(tile), dx = target.x - own.x, dz = target.z - own.z;
  const facing = (position: GroundPoint) => ({ position, yaw: Math.atan2(target.x - position.x, target.z - position.z) });
  if (dx === 0 && dz === 0) {
    if (target.frame) return facing(frameSpot(own, nth, placement.cameraYaw));
    const yaw = placement.cameraYaw + TURNS[nth % TURNS.length];
    return { position: { x: own.x - 0.5 * Math.sin(yaw), z: own.z - 0.5 * Math.cos(yaw) }, yaw };
  }
  const span = Math.max(Math.abs(dx), Math.abs(dz));
  if (target.frame && span === 1) return facing(outsideFrame(target, own, placement.cameraYaw, nth));
  const reach = Math.min(1, 0.45 / span), side = SIDES[nth % SIDES.length] / Math.hypot(dx, dz);
  return facing({ x: own.x + reach * dx - side * dz, z: own.z + reach * dz + side * dx });
}
