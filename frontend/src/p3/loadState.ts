import { createReplayLoadCoordinator, readReplayFile } from "../replay/loadCoordinator.ts";
import type { LoadResult, ReplayBundle, ReplayError } from "../replay/types.ts";
import type { LocalInspectionFile } from "./inspection.ts";

type ReplaySource = Pick<LocalInspectionFile, "name" | "arrayBuffer">;

export function createReplayWithSource(
  validateText: (text: string) => LoadResult,
  onLoad: (bundle: ReplayBundle, name: string, bytes: ArrayBuffer | null, source?: ReplaySource) => void,
  onError: (error: ReplayError, name: string) => void,
) {
  const sources = new WeakMap<ReplayBundle, { bytes: ArrayBuffer; file: ReplaySource }>();
  const request = createReplayLoadCoordinator({
    onLoad: (bundle, name) => {
      const source = sources.get(bundle);
      onLoad(bundle, name, source?.bytes ?? null, source?.file);
    },
    onError,
  });
  return {
    file: (file: ReplaySource) => request(file.name, async () => {
      let bytes: ArrayBuffer | null = null;
      const result = await readReplayFile({
        text: async () => {
          bytes = await file.arrayBuffer();
          return new TextDecoder().decode(bytes);
        },
      }, validateText);
      if (result.ok && bytes !== null) sources.set(result.bundle, { bytes, file });
      return result;
    }),
    example: request,
  };
}
