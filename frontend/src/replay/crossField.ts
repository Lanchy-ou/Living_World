// Validate the physical DTOs and display/0.2 and display/0.3 joins at the file boundary.
import { compareUtf8, formatEventId, mapHashOf, sha256Hex } from "./canon.ts";
import type { Terms } from "../api/generated/display-v3.ts";
import { frameEntities } from "./types.ts";
import type { EntityRow, ReplayBundle, ReplayError, WorldEvent } from "./types.ts";

class RuleError extends Error {
  readonly rule: string;
  constructor(rule: string, message: string) {
    super(`${rule}: ${message}`);
    this.rule = rule;
  }
}

interface Coord {
  x: number;
  y: number;
}
const inMap = (c: Coord, w: number, h: number): boolean => c.x < w && c.y < h;

function requireStrictlyAscending<T>(
  keys: T[],
  cmp: (a: T, b: T) => number,
  rule: string,
  what: string,
): void {
  for (let i = 1; i < keys.length; i++) {
    if (cmp(keys[i - 1] as T, keys[i] as T) === 0)
      throw new RuleError(rule, `duplicate ${what} ${JSON.stringify(keys[i])}`);
  }
  for (let i = 1; i < keys.length; i++) {
    if (cmp(keys[i - 1] as T, keys[i] as T) > 0)
      throw new RuleError(rule, `${what} must be sorted ascending`);
  }
}

const cmpTuple = (a: [number, number], b: [number, number]): number => a[0] - b[0] || a[1] - b[1];

// backend: ReplayClock._world_rules_1_1
function checkClock(b: ReplayBundle): void {
  const c = b.clock;
  if (1440 % c.tick_minutes !== 0) throw new RuleError("clock", "tick_minutes must divide 1440");
  if (!(c.day_start_hour < c.day_end_hour))
    throw new RuleError("clock", "day_start_hour must be below day_end_hour");
}

// backend: ReplayMap._grid_and_legend
function checkMap(b: ReplayBundle): void {
  const m = b.map;
  if (m.rows.length !== m.height)
    throw new RuleError("map", `expected ${m.height} rows, got ${m.rows.length}`);
  m.rows.forEach((row, y) => {
    if (row.length !== m.width)
      throw new RuleError("map", `row ${y} has length ${row.length}, expected ${m.width}`);
  });
  const expected = "~:sea .:beach ,:grass W:woods ^:rock S:spring C:cave F:fruit_tree M:damp_moss";
  const actual = m.terrain_legend.map((e) => `${e.symbol}:${e.terrain}`).join(" ");
  if (actual !== expected)
    throw new RuleError(
      "legend",
      "terrain_legend must be exactly the nine World Rules §1.2 pairs in order ~ . , W ^ S C F M",
    );
}

function checkMapHash(b: ReplayBundle): void {
  if (b.map_hash !== mapHashOf(b.map.rows))
    throw new RuleError("map_hash", "does not match rows joined with LF plus a final LF");
  if (b.terrain) {
    const { elevations, stamina_per_level } = b.terrain.relief;
    if (elevations.length !== b.map.height || elevations.some(row => row.length !== b.map.width))
      throw new RuleError("relief", "elevation dimensions must match the display map");
    // The engine hashes compact JSON with sorted keys, independent of file member order.
    const identity = { base: b.map_hash, relief: { elevations, stamina_per_level } };
    if (b.terrain.map_hash !== sha256Hex(JSON.stringify(identity)))
      throw new RuleError("map_hash", "differs from the base map and relief");
  }
}

function checkDeclaredResidents(b: ReplayBundle): void {
  requireStrictlyAscending(
    b.residents.map((r) => r.id),
    compareUtf8,
    "residents",
    "declared resident id",
  );
}

// backend: DisplayFrame._unique_and_sorted (runs per frame at parse time, before the bundle)
function checkFrameSorting(b: ReplayBundle): void {
  for (const f of b.frames) {
    requireStrictlyAscending(
      f.residents.map((r) => r.id),
      compareUtf8,
      "frame_sort",
      "resident id",
    );
    requireStrictlyAscending(
      f.fruit_trees.map((t) => t.id),
      compareUtf8,
      "frame_sort",
      "fruit tree id",
    );
    requireStrictlyAscending(
      f.corpses.map((c) => c.id),
      compareUtf8,
      "frame_sort",
      "corpse id",
    );
    requireStrictlyAscending(
      f.ground_fruit.map((g): [number, number] => [g.position.y, g.position.x]),
      cmpTuple,
      "frame_sort",
      "ground fruit (y, x)",
    );
  }
}

function checkFrameTicks(b: ReplayBundle): void {
  b.frames.forEach((f, i) => {
    if (f.tick !== i)
      throw new RuleError(
        "frame_ticks",
        `frame at index ${i} has tick ${f.tick}; ticks must be contiguous from 0`,
      );
  });
}

function checkEvents(b: ReplayBundle): void {
  let prev: WorldEvent | undefined;
  for (const e of b.events) {
    if (e.event_id !== formatEventId(b.run_id, e.tick, e.seq_in_tick))
      throw new RuleError("event_id", `invalid event identity ${e.event_id}`);
    if (prev && (prev.tick > e.tick || prev.tick === e.tick && prev.seq_in_tick >= e.seq_in_tick))
      throw new RuleError("event_order", `duplicate or unordered event ${e.event_id}`);
    prev = e;
  }
}

function checkEventRanges(b: ReplayBundle): void {
  const perTick = new Map<number, number>();
  for (const e of b.events) perTick.set(e.tick, (perTick.get(e.tick) ?? 0) + 1);
  let cursor = 0;
  for (const f of b.frames) {
    const { first_index: first, count } = f.event_range;
    if (first !== cursor)
      throw new RuleError(
        "event_range",
        `frame ${f.tick} first_index ${first}, expected cumulative prior count ${cursor}`,
      );
    const end = first + count;
    if (end > b.events.length)
      throw new RuleError("event_range", `frame ${f.tick} slice ends past the events`);
    for (const e of b.events.slice(first, end)) {
      if (e.tick !== f.tick)
        throw new RuleError(
          "event_range",
          `frame ${f.tick} slice holds ${e.event_id} of tick ${e.tick}`,
        );
    }
    const have = perTick.get(f.tick) ?? 0;
    if (count !== have)
      throw new RuleError(
        "event_range",
        `frame ${f.tick} count ${count} but the bundle has ${have} events at that tick`,
      );
    cursor = end;
  }
  if (cursor !== b.events.length)
    throw new RuleError(
      "event_range",
      `slices cover ${cursor} of ${b.events.length} events; every event must belong to exactly one frame`,
    );
}

function sameTerms(a: Terms | null, b: Terms): boolean {
  if (a === null || a.promisor_id !== b.promisor_id || a.promisee_id !== b.promisee_id || a.due_tick !== b.due_tick)
    return false;
  const x = a.what, y = b.what;
  switch (x.kind) {
    case "be_at": return y.kind === x.kind && x.position.x === y.position.x && x.position.y === y.position.y;
    case "contribute": return y.kind === x.kind && x.process_id === y.process_id && x.work_ticks === y.work_ticks;
    case "return_item": return y.kind === x.kind && x.item_id === y.item_id;
    case "give_item":
      if (y.kind !== x.kind) return false;
      return "item_id" in x.item ? "item_id" in y.item && x.item.item_id === y.item.item_id :
        "archetype_id" in y.item && x.item.archetype_id === y.item.archetype_id && x.item.quantity === y.item.quantity;
  }
}

function checkEventReferences(b: ReplayBundle): void {
  const actors = new Map(b.residents.map(r => [r.id, r.control]));
  const lines = new Map<string, Extract<WorldEvent, {type: "utterance_spoken"}>>();
  const prefix = b.run_id + ":";
  function tile(p: Coord) {
    if (p.x < 0 || p.y < 0 || !inMap(p, b.map.width, b.map.height))
      throw new RuleError("coords", "event coordinate outside the map");
  }
  for (const e of b.events) {
    for (const id of e.caused_by_event_ids) {
      const match = /^([0-9]{10,}):([0-9]{6,})$/.exec(id.slice(prefix.length));
      if (!id.startsWith(prefix) || !match || cmpTuple([Number(match[1]), Number(match[2])], [e.tick, e.seq_in_tick]) >= 0)
        throw new RuleError("causal_refs", "expected an earlier WAP event in this run");
    }
    if (e.actor_id !== null && !actors.has(e.actor_id))
      throw new RuleError("entity_refs", "unknown actor");
    switch (e.type) {
      case "utterance_spoken": {
        const p = e.payload;
        if (p.utterance_id !== e.event_id || e.actor_id === null ||
            (e.speech_origin === "rule") !== (actors.get(e.actor_id) === "rule") ||
            (e.speech_origin === "script") !== (actors.get(e.actor_id) === "script") ||
            e.target_id !== p.addressee_id || (p.addressee_id !== null && !actors.has(p.addressee_id)) ||
            (p.addressee_id === null && p.speech_act !== "statement") ||
            (p.speech_act === "propose") !== (p.terms !== null) ||
            (p.speech_act === "accept" || p.speech_act === "refuse") !== (p.in_reply_to !== null))
          throw new RuleError("utterance_refs", "invalid public utterance");
        if (p.in_reply_to !== null) {
          const asked = lines.get(p.in_reply_to);
          if (!asked || asked.payload.speech_act !== "propose" || asked.actor_id !== p.addressee_id ||
              asked.payload.addressee_id !== e.actor_id)
            throw new RuleError("utterance_refs", "reply must address its earlier proposal");
        }
        if (p.terms) {
          const t = p.terms;
          if (!(t.promisor_id === e.actor_id && t.promisee_id === p.addressee_id ||
                t.promisee_id === e.actor_id && t.promisor_id === p.addressee_id))
            throw new RuleError("utterance_refs", "roles differ from participants");
          if (t.what.kind === "be_at") {
            tile(t.what.position);
            if (t.due_tick === null) throw new RuleError("event_payload", "be_at requires a due tick");
          }
        }
        lines.set(e.event_id, e);
        break;
      }
      case "utterance_heard": {
        const spoken = lines.get(e.payload.utterance_id);
        if (!spoken || spoken.tick !== e.tick || spoken.actor_id !== e.target_id || e.actor_id !== e.payload.listener_id)
          throw new RuleError("utterance_refs", "hearing must identify its spoken line and listener");
        break;
      }
      case "agreement_accepted": {
        const p = e.payload;
        const acceptance = lines.get(p.acceptance_id);
        const proposal = lines.get(p.proposal_id);
        if (p.agreement_id !== e.event_id || !proposal || acceptance?.payload.speech_act !== "accept" ||
            acceptance.tick !== e.tick || acceptance.actor_id !== e.actor_id || acceptance.target_id !== e.target_id ||
            acceptance.payload.in_reply_to !== p.proposal_id ||
            !sameTerms(proposal.payload.terms, p.terms))
          throw new RuleError("agreement_refs", "agreement must match its proposal and acceptance");
        break;
      }
      case "item_transferred":
        for (const point of [e.payload.from, e.payload.to])
          if (point.kind === "held" && !actors.has(point.id)) throw new RuleError("entity_refs", "unknown holder");
        break;
      case "resident_moved": tile(e.payload.from); tile(e.payload.to); break;
      case "corpse_created":
      case "resident_died":
        tile(e.payload.position);
        if (!actors.has(e.payload.resident_id)) throw new RuleError("entity_refs", "unknown resident");
        break;
      case "act_settled":
        if ((e.payload.kind === "unmet") !== (e.payload.failed_check !== null))
          throw new RuleError("event_payload", "invalid failed check");
        break;
    }
  }
  const turns = new Set<string>(), calls = new Set<string>();
  let prev: ReplayBundle["self_reports"][number] | undefined;
  for (const r of b.self_reports) {
    if (actors.get(r.resident_id) !== "model" || r.tick >= b.frames.length - 1 ||
        (r.reason === null && r.intention === null) || turns.has(r.turn_id) || calls.has(r.call_id) ||
        (prev && (prev.tick > r.tick || prev.tick === r.tick && (compareUtf8(prev.resident_id, r.resident_id) > 0 ||
        prev.resident_id === r.resident_id && compareUtf8(prev.turn_id, r.turn_id) >= 0))))
      throw new RuleError("self_reports", "invalid report identity, order or contents");
    turns.add(r.turn_id); calls.add(r.call_id); prev = r;
  }
}

function checkFrames(b: ReplayBundle): void {
  const { width: w, height: h } = b.map;
  const declared = new Set(b.residents.map((r) => r.id));
  const fTiles = new Set<string>();
  b.map.rows.forEach((row, y) =>
    [...row].forEach((ch, x) => {
      if (ch === "F") fTiles.add(`${x},${y}`);
    }),
  );
  const treeKey = (t: { id: string; position: Coord }) => `${t.id}@${t.position.x},${t.position.y}`;
  const firstTrees = b.frames[0]?.fruit_trees ?? [];
  const base = firstTrees.map(treeKey);
  const basePositions = firstTrees.map((t) => `${t.position.x},${t.position.y}`);
  if (new Set(basePositions).size !== basePositions.length)
    throw new RuleError("trees", "two fruit trees share a position");
  if (basePositions.length !== fTiles.size || !basePositions.every((p) => fTiles.has(p)))
    throw new RuleError("trees", "fruit trees must correspond one-to-one to F tiles");
  const max = b.condition_bounds.max_value;
  for (const f of b.frames) {
    const ids = new Set(f.residents.map((r) => r.id));
    const missing = [...declared].filter((id) => !ids.has(id)).sort(compareUtf8);
    const extra = [...ids].filter((id) => !declared.has(id)).sort(compareUtf8);
    if (missing.length > 0 || extra.length > 0)
      throw new RuleError(
        "frame_residents",
        `frame ${f.tick} resident ids differ from declared (missing ${JSON.stringify(missing)}, undeclared ${JSON.stringify(extra)})`,
      );
    for (const r of f.residents) {
      if (!inMap(r.position, w, h))
        throw new RuleError("coords", `resident ${r.id} outside the map at ${f.tick}`);
      for (const name of ["satiety", "hydration", "stamina", "health"] as const) {
        if (r[name] > max)
          throw new RuleError("conditions", `${name} of ${r.id} exceeds ${max} at ${f.tick}`);
      }
    }
    const trees = f.fruit_trees.map(treeKey);
    if (trees.length !== base.length || trees.some((t, i) => t !== base[i]))
      throw new RuleError("trees", `frame ${f.tick} fruit tree ids or positions differ from tick 0`);
    for (const g of f.ground_fruit)
      if (!inMap(g.position, w, h))
        throw new RuleError("coords", `ground fruit outside the map at ${f.tick}`);
    if (f.ground_canteen !== null && !inMap(f.ground_canteen.position, w, h))
      throw new RuleError("coords", `ground canteen outside the map at ${f.tick}`);
    for (const c of f.corpses) {
      if (!declared.has(c.resident_id))
        throw new RuleError(
          "entity_refs",
          `corpse ${c.id} cites undeclared resident ${JSON.stringify(c.resident_id)}`,
        );
      if (!inMap(c.position, w, h))
        throw new RuleError("coords", `corpse ${c.id} outside the map at ${f.tick}`);
    }
  }
}

function checkNamespaces(b: ReplayBundle): void {
  const residents = new Set(b.residents.map((r) => r.id));
  const trees = new Set((b.frames[0]?.fruit_trees ?? []).map((t) => t.id));
  const corpses = new Set(b.frames.flatMap((f) => f.corpses.map((c) => c.id)));
  for (const e of b.events) if (e.type === "corpse_created") corpses.add(e.payload.corpse_id);
  const pairs: [Set<string>, Set<string>, string][] = [
    [residents, trees, "resident/fruit tree"],
    [residents, corpses, "resident/corpse"],
    [trees, corpses, "fruit tree/corpse"],
  ];
  for (const [a, c, label] of pairs) {
    const clash = [...a].filter((id) => c.has(id)).sort(compareUtf8);
    if (clash.length > 0)
      throw new RuleError("namespaces", `${label} ids collide: ${JSON.stringify(clash)}`);
  }
}

// display-envelope-v0.3 §2: row order and contents, then cross-field rules 1 to 5.
function checkEntities(b: ReplayBundle): void {
  const taken = new Set<string>(b.residents.map((r) => r.id));
  for (const t of b.frames[0].fruit_trees) taken.add(t.id);
  for (const f of b.frames) for (const c of f.corpses) taken.add(c.id);
  for (const e of b.events) if (e.type === "corpse_created") taken.add(e.payload.corpse_id);
  const identity = new Map<string, string>();
  for (const f of b.frames) {
    const rows = frameEntities(f);
    requireStrictlyAscending(rows.map((row) => row.id), compareUtf8, "entities", "entity row id");
    const byId = new Map<string, EntityRow>(rows.map((row) => [row.id, row]));
    const positions = new Map(f.residents.map((r) => [r.id, r.position]));
    for (const row of rows) {
      requireStrictlyAscending(row.descriptors.map((d) => d.property_id), compareUtf8, "entities",
        `descriptor of ${row.id}`);
      if ((row.quantity === null) === (row.kind === "item"))
        throw new RuleError("entities", `${row.id} must carry a quantity exactly when it is an item`);
      if (taken.has(row.id))
        throw new RuleError("entities", `row ${row.id} shares an id with a resident, tree or corpse`);
      const key = JSON.stringify([row.kind, row.archetype_id, row.material_id]);
      if ((identity.get(row.id) ?? key) !== key)
        throw new RuleError("entities", `row ${row.id} changes kind, archetype or material at ${f.tick}`);
      identity.set(row.id, key);
      if (row.archetype_id === "fruit_tree" ||
          (row.archetype_id === "fruit" || row.archetype_id === "canteen") && row.where.kind !== "in")
        throw new RuleError("entities", `row ${row.id} duplicates a 0.2 member at ${f.tick}`);
      const { x, y } = row.position;
      if (x < 0 || y < 0 || !inMap(row.position, b.map.width, b.map.height))
        throw new RuleError("coords", `row ${row.id} outside the map at ${f.tick}`);
      const same = (p: Coord | undefined) => p !== undefined && p.x === x && p.y === y;
      const place = row.where;
      if (place.kind === "tile" ? place.id !== `${x},${y}` :
          place.kind === "held" ? !same(positions.get(place.id)) :
          byId.get(place.id)?.kind !== "process" || !same(byId.get(place.id)?.position))
        throw new RuleError("entities", `row ${row.id} is not where its place says at ${f.tick}`);
    }
    if (rows.some((row) => row.archetype_id === "canteen") &&
        (f.ground_canteen !== null || f.residents.some((r) => r.canteen_servings !== null)))
      throw new RuleError("entities", `a canteen row leaves the 0.2 canteen members null at ${f.tick}`);
  }
}

/** Checks cross-field constraints after validating the generated schema. Returns null when all hold. */
export function checkCrossField(b: ReplayBundle): ReplayError | null {
  try {
    checkClock(b);
    for (const [name, value] of Object.entries(b.need_thresholds)) {
      if (value > b.condition_bounds.max_value)
        throw new RuleError("need_thresholds", `${name} exceeds condition_bounds.max_value`);
    }
    checkMap(b);
    checkFrameSorting(b);
    checkMapHash(b);
    checkDeclaredResidents(b);
    checkFrameTicks(b);
    checkEvents(b);
    checkEventRanges(b);
    checkEventReferences(b);
    checkFrames(b);
    checkNamespaces(b);
    checkEntities(b);
    return null;
  } catch (err) {
    if (err instanceof RuleError)
      return { kind: "cross_field", rule: err.rule, message: err.message, details: [err.message] };
    throw err;
  }
}
