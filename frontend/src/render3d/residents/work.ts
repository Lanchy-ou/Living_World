import type { DisplayFrame, ReplayBundle } from "../../replay/types.ts";
import { entitiesOf, type EntityRow } from "../entityRows.ts";
import type { GroundPoint, ResidentPlacement, Tile } from "./placement.ts";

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
  readonly target: GroundPoint | null;
}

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
function locate(frame: DisplayFrame, rows: readonly EntityRow[], id: string): GroundPoint | null {
  const found = rows.find(row => row.id === id) ?? frame.fruit_trees.find(tree => tree.id === id)
    ?? frame.residents.find(resident => resident.id === id);
  return found ? centre(found.position) : null;
}

/** The work a resident's active action shows in one frame, or null for any other action. */
export function workOf(frame: DisplayFrame, action: DisplayFrame["residents"][number]["active_action"],
  index: WorkIndex): Work | null {
  const stance = action === null ? undefined : STANCES.get(action.action_type);
  if (action === null || stance === undefined) return null;
  const targetId = index.target(action.intent_id);
  return {
    stance, rule: index.rule(action.intent_id) ?? BORROWED.get(action.action_type) ?? null,
    target: targetId === null ? null : locate(frame, entitiesOf(frame), targetId),
  };
}

/** How far from the camera line a figure turns when it works on its own tile, in order of use. */
const TURNS = [70, -70, 125, -125].map(degrees => degrees * Math.PI / 180);

/**
 * Where a working figure stands and which way it faces. It never leaves its recorded tile:
 * it goes to the edge nearest its target and faces it. A target on the figure's own tile
 * is approached from its side, a little behind it, turned between profile and three quarters
 * so the stance reads (OQ-ART-04-1 item 7); `nth` spreads several workers of one tile.
 */
export function workPlace(tile: Tile, target: GroundPoint, nth: number, placement: ResidentPlacement) {
  const own = placement.tileCenter(tile), dx = target.x - own.x, dz = target.z - own.z;
  if (dx === 0 && dz === 0) {
    const yaw = placement.cameraYaw + TURNS[nth % TURNS.length];
    return { position: { x: own.x - 0.5 * Math.sin(yaw), z: own.z - 0.5 * Math.cos(yaw) }, yaw };
  }
  const reach = 0.45 / Math.max(Math.abs(dx), Math.abs(dz));
  const position = { x: own.x + Math.min(1, reach) * dx, z: own.z + Math.min(1, reach) * dz };
  return { position, yaw: Math.atan2(target.x - position.x, target.z - position.z) };
}
