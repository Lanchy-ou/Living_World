// Derive the viewer's read-only types from the generated replay contracts.
// Watch reads display/0.2 and display/0.3 (display-envelope-v0.3 §7). A 0.3 file is a 0.2 file
// with `entities` on every frame and a `script` control, so one type covers both versions as
// they were read: a 0.2 frame simply has no `entities`.
import type { DisplayReplay as WireReplayV2 } from "../api/generated/display-v2.ts";
import type {
  DisplayFrame as WireFrameV3,
  DisplayReplay as WireReplayV3,
  EntityRow as WireEntityRow,
  ResidentFrame as WireResidentFrame,
} from "../api/generated/display-v3.ts";

import type { TerrainReplay } from "../api/generated/terrain-v1.ts";

export type DeepReadonly<T> = T extends object
  ? { readonly [Key in keyof T]: DeepReadonly<T[Key]> }
  : T;

export type ReplayVersion = WireReplayV2["replay_schema_version"] | WireReplayV3["replay_schema_version"];

type WireDisplayFrame = Omit<WireFrameV3, "entities"> & { entities?: WireFrameV3["entities"] };

/** A validated display, with any matching terrain envelope attached at import. */
export type WireReplayBundle = Omit<WireReplayV3, "replay_schema_version" | "frames"> & {
  terrain?: Omit<TerrainReplay, "display">;
  replay_schema_version: ReplayVersion;
  frames: [WireDisplayFrame, ...WireDisplayFrame[]];
};

export type DisplayFrame = DeepReadonly<WireDisplayFrame>;
export type ReplayBundle = DeepReadonly<WireReplayBundle>;
export type ResidentFrame = DeepReadonly<WireResidentFrame>;
export type EntityRow = DeepReadonly<WireEntityRow>;
export type WorldEvent = ReplayBundle["events"][number];

const NO_ENTITIES: readonly EntityRow[] = [];

/** A frame's pack entity rows. A display/0.2 frame has none. */
export function frameEntities(frame: DisplayFrame): readonly EntityRow[] {
  return frame.entities ?? NO_ENTITIES;
}

/** Why a file was refused. The viewer never repairs data. */
export interface ReplayError {
  kind: "file_read" | "broken_json" | "unknown_version" | "schema" | "event_payload" | "cross_field";
  /** Rule slug for cross-field errors (same slugs as backend `contract/replay.py`). */
  rule?: string;
  message: string;
  details: string[];
}

export type LoadResult = { ok: true; bundle: WireReplayBundle } | { ok: false; error: ReplayError };
