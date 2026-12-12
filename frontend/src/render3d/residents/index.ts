import { frameEntities, type EntityRow, type ReplayBundle, type WorldEvent } from "../../replay/types.ts";
import { rosterDesigns, type ResidentDesign } from "./identity.ts";
import { hasEntities } from "../entityRows.ts";
import { frameSlots, standAt, type GroundPoint, type ResidentPlacement, type Tile } from "./placement.ts";
import { shelterSleepers, workIndex, workOf, workPlace, type ShelterBeds, type Stance, type WorkIndex } from "./work.ts";

export type { GroundPoint, ResidentPlacement, Tile } from "./placement.ts";

export interface ResidentView {
  readonly id: string;
  readonly design: ResidentDesign;
  readonly tile: Tile;
  readonly position: GroundPoint;
  readonly yaw: number;
  readonly pose: "upright" | "walking" | "sleeping" | "dead";
  readonly bob: number;
  /** Fraction of a recorded segment, for foot placement on relief. */
  readonly stride?: { readonly t: number; readonly from: GroundPoint; readonly to: GroundPoint };
  readonly corpseId: string | null;
  readonly greyed: boolean;
  readonly tag: string;
  readonly handApples: number;
  readonly canteenServings: number | null;
  readonly bubbleId: string | null;
  /** The work stance of the active action's verb, while the figure is at rest (display/0.3). */
  readonly stance: Stance | null;
  /** The rule whose items a stance holds; null for empty hands. */
  readonly rule: string | null;
  /** The held entity row a standing figure shows in its hand: the one it has held least long. */
  readonly carried: EntityRow | null;
  /** Conservative ground disc, including the full length of a horizontal figure. */
  readonly footprint: GroundPoint & { readonly radius: number };
}

const sameTile = (a: Tile, b: Tile) => a.x === b.x && a.y === b.y;
type Move = Extract<WorldEvent, { type: "resident_moved" }>["payload"];

/** A broken chain may slide between snapshots but gives no evidence for a stride. */
function route(before: Tile, now: Tile, moves: readonly Move[]): Tile[] | null {
  const path = [before];
  for (const { from, to } of moves) {
    if (!sameTile(from, path[path.length - 1])) break;
    path.push(to);
  }
  if (path.length === moves.length + 1 && sameTile(path[path.length - 1], now)) {
    return path.filter((tile, i) => i === 0 || !sameTile(path[i - 1], tile));
  }
  return null;
}

interface Step {
  from: GroundPoint;
  to: GroundPoint;
  yaw: number;
}
interface Line { tick: number; id: string }
type Slot = ReturnType<typeof frameSlots>[number];
interface Beat extends Slot {
  steps: Step[];
  animateStride: boolean;
  lastYaw: number;
  socialYaw: number | null;
  line: Line | null;
  /** The stance and, where the frame shows the target, the place and facing of the work. */
  work: { stance: Stance; rule: string | null; position: GroundPoint; yaw: number | null } | null;
  /** The tick since which each row this resident holds has been in its hands. */
  held: ReadonlyMap<string, number>;
  carried: EntityRow | null;
  /** The shelter slot a sleeper lies in. */
  bed: { position: GroundPoint; yaw: number } | null;
}

function direction(from: GroundPoint, to: GroundPoint): number {
  return Math.atan2(to.x - from.x, to.z - from.z);
}

function tickEvents(bundle: ReplayBundle, tick: number) {
  const { first_index, count } = bundle.frames[tick].event_range;
  const moves = new Map<string, Move[]>();
  const turns = new Map<string, string>();
  const lines = new Map<string, Line>();
  for (let i = first_index; i < first_index + count; i++) {
    const event = bundle.events[i];
    switch (event.type) {
      case "resident_moved": {
        const id = event.actor_id;
        if (id !== null) {
          const path = moves.get(id) ?? [];
          path.push(event.payload);
          moves.set(id, path);
        }
        break;
      }
      case "utterance_spoken": {
        // The import boundary binds the public speaker, addressee and same-tick hearings.
        const id = event.actor_id!;
        lines.set(id, { tick, id: event.payload.utterance_id });
        if (event.payload.addressee_id !== null) turns.set(id, event.payload.addressee_id);
        break;
      }
      case "utterance_heard":
        turns.set(event.payload.listener_id, event.target_id!);
        break;
    }
  }
  return { moves, turns, lines };
}

function buildBeat(bundle: ReplayBundle, tick: number, previous: ReadonlyMap<string, Beat> | undefined,
                   placement: ResidentPlacement, index: WorkIndex | null, beds: ShelterBeds) {
  const events = tickEvents(bundle, tick);
  const frame = bundle.frames[tick], rows = frameEntities(frame);
  const slots = frameSlots(frame, placement);
  const positions = new Map(slots.map(slot => [slot.resident.id, slot.position]));
  const result = new Map<string, Beat>();
  const workers = new Map<string, number>();
  const sleepers = index ? shelterSleepers(frame, index, beds, placement) : null;
  for (const slot of slots) {
    const id = slot.resident.id;
    const prior = previous?.get(id);
    // A living resident at work stands by its target; the others keep their slot.
    const doing = index && slot.corpseId === null ? workOf(frame, slot.resident.active_action, index) : null;
    let work: Beat["work"] = null;
    if (doing) {
      const key = `${slot.tile.x},${slot.tile.y}`, nth = workers.get(key) ?? 0;
      const place = doing.target ? workPlace(slot.tile, doing.target, nth, placement) : null;
      if (place) workers.set(key, nth + 1);
      work = { stance: doing.stance, rule: doing.rule, position: place?.position ?? slot.position, yaw: place?.yaw ?? null };
    }
    const rest = work?.position ?? slot.position;
    const held = new Map<string, number>();
    let carried: EntityRow | null = null;
    for (const row of rows) {
      if (row.where.kind !== "held" || row.where.id !== id) continue;
      const since = prior?.held.get(row.id) ?? tick;
      held.set(row.id, since);
      if (carried === null || since >= held.get(carried.id)!) carried = row;
    }
    const before = prior?.tile ?? slot.tile;
    const chain = prior ? route(before, slot.tile, events.moves.get(id) ?? []) : [slot.tile];
    const animateStride = !!bundle.terrain && chain !== null;
    const adjacent = Math.max(Math.abs(slot.tile.x - before.x), Math.abs(slot.tile.y - before.y)) === 1;
    const path = chain ?? (adjacent ? [before, slot.tile] : [slot.tile]);
    const steps: Step[] = [];
    let from = prior?.work?.position ?? prior?.position ?? slot.position;
    for (let i = 1; i < path.length; i++) {
      const to = i === path.length - 1 ? rest : standAt(path[i], placement);
      const yaw = direction(placement.tileCenter(path[i - 1]), placement.tileCenter(path[i]));
      steps.push({ from, to, yaw });
      from = to;
    }
    let lastYaw = prior?.lastYaw ?? 0;
    if (steps.length) lastYaw = steps[steps.length - 1].yaw;
    else if (prior && !sameTile(prior.tile, slot.tile)) {
      lastYaw = direction(placement.tileCenter(prior.tile), placement.tileCenter(slot.tile));
    }
    const targetId = events.turns.get(id);
    const target = targetId === undefined ? undefined : positions.get(targetId);
    let socialYaw = null;
    if (target && (slot.position.x !== target.x || slot.position.z !== target.z)) {
      const angle = direction(slot.position, target) - placement.cameraYaw;
      socialYaw = placement.cameraYaw + .55 * Math.atan2(Math.sin(angle), Math.cos(angle));
    }
    const latest = events.lines.get(id) ?? prior?.line;
    const line = latest && tick - latest.tick <= 3 ? latest : null;
    result.set(id, { ...slot, steps, animateStride, lastYaw, socialYaw, line, work, held, carried, bed: sleepers?.get(id) ?? null });
  }
  return result;
}

function sample(beat: Beat, design: ResidentDesign, fraction: number, reducedMotion: boolean): ResidentView {
  const { resident, corpseId } = beat;
  const sleeping = resident.active_action?.action_type === "sleep";
  const walking = corpseId === null && !sleeping && fraction < 1 && beat.steps.length > 0;
  const pose = corpseId !== null ? "dead" : sleeping ? "sleeping" : walking ? "walking" : "upright";
  const lying = pose === "dead" || pose === "sleeping";
  let position = beat.position;
  let yaw = beat.lastYaw;
  let bob = 0;
  let stride: ResidentView["stride"];
  if (walking) {
    const along = fraction * beat.steps.length;
    const index = Math.floor(along);
    const segment = beat.steps[index];
    const t = along - index;
    position = {
      x: segment.from.x + t * (segment.to.x - segment.from.x),
      z: segment.from.z + t * (segment.to.z - segment.from.z),
    };
    yaw = segment.yaw;
    if (!reducedMotion) {
      if (beat.animateStride) stride = { t, from: segment.from, to: segment.to };
      bob = .035 * Math.abs(Math.sin(2 * Math.PI * t));
    }
  }
  // A figure takes its stance once it has arrived. Speech does not turn a working figure.
  const work = pose === "upright" ? beat.work : null;
  if (work) position = work.position;
  yaw = (lying ? beat.sleeperYaw : undefined) ?? work?.yaw ?? (work ? null : beat.socialYaw) ?? yaw;
  // A sleeper of a shelter lies in its slot.
  if (pose === "sleeping" && beat.bed) ({ position, yaw } = beat.bed);
  return {
    id: resident.id, design, tile: beat.tile, position, yaw, pose, bob, ...(stride && { stride }),
    corpseId, greyed: pose === "dead", tag: design.letter + (pose === "dead" ? " ×" : ""),
    handApples: Math.min(resident.fruit_count, 2), canteenServings: resident.canteen_servings,
    bubbleId: beat.line?.id ?? null, stance: work?.stance ?? null, rule: work?.rule ?? null,
    carried: lying || work ? null : beat.carried,
    footprint: { ...position, radius: lying ? .75 : .28 },
  };
}

/** One sampler per admitted replay and placement. Omit the fraction for a settled/seek frame.
 * A forward beat takes [0, 1). History is memoised only through the furthest requested tick.
 * `beds` are the shelter sculpt's sleeper slots; a replay without entity rows has no use for them.
 */
export function createResidentModel(bundle: ReplayBundle, placement: ResidentPlacement, beds: ShelterBeds = []) {
  const roster = rosterDesigns(bundle.residents);
  const designs = new Map(bundle.residents.map((r, i) => [r.id, roster[i]]));
  const beats: Map<string, Beat>[] = [];
  // Stances belong to a file with entity rows; any other replay keeps the display/0.2 picture.
  const index = hasEntities(bundle) ? workIndex(bundle) : null;
  return (tick: number, fraction = 1, reducedMotion = false): ResidentView[] => {
    for (let t = beats.length; t <= tick; t++) {
      beats.push(buildBeat(bundle, t, beats[t - 1], placement, index, beds));
    }
    return Array.from(beats[tick].values(), beat =>
      sample(beat, designs.get(beat.resident.id)!, fraction, reducedMotion));
  };
}
