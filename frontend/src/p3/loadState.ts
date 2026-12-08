import { createReplayLoadCoordinator, readReplayFile } from "../replay/loadCoordinator.ts";
import type { LoadResult, ReplayBundle, ReplayError } from "../replay/types.ts";
import type { LocalInspectionFile } from "./inspection.ts";

export function createReplayWithSource(
  validateText: (text: string) => LoadResult,
  onLoad: (bundle: ReplayBundle, name: string, bytes: ArrayBuffer | null) => void,
  onError: (error: ReplayError, name: string) => void,
) {
  const bytesForBundle = new WeakMap<ReplayBundle, ArrayBuffer>();
  const request = createReplayLoadCoordinator({
    onLoad: (bundle, name) => onLoad(bundle, name, bytesForBundle.get(bundle) ?? null),
    onError,
  });
  return {
    file: (file: Pick<LocalInspectionFile, "name" | "arrayBuffer">) => request(file.name, async () => {
      let bytes: ArrayBuffer | null = null;
      const result = await readReplayFile({
        text: async () => {
          bytes = await file.arrayBuffer();
          return new TextDecoder().decode(bytes);
        },
      }, validateText);
      if (result.ok && bytes !== null) bytesForBundle.set(result.bundle, bytes);
      return result;
    }),
    example: request,
  };
}
