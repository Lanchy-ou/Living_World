// Runtime validation of a replay file: JSON parse, the version gate, Ajv2020 against that
// version's generated schema, then its cross-field rules. The file is never repaired or modified.
import Ajv2020 from "ajv/dist/2020.js";
import type { ValidateFunction } from "ajv/dist/2020.js";
import type { TerrainReplay } from "../api/generated/terrain-v1.ts";
import { checkCrossField } from "./crossField.ts";
import type { LoadResult, ReplayError, ReplayVersion, WireReplayBundle } from "./types.ts";

const MAX_DETAILS = 8;

export interface ReplayValidator {
  validateText(text: string): LoadResult;
  validateValue(value: unknown): LoadResult;
}

const fail = (error: ReplayError): LoadResult => ({ ok: false, error });

/** The generated standalone schema of each version Watch reads. */
export type ReplaySchemas = Readonly<Record<ReplayVersion, object>>;

// Separate instances keep each generated schema's local definitions independent.
function compile<T>(schema: object): ValidateFunction<T> {
  const ajv = new Ajv2020({ strict: true, inlineRefs: false, allErrors: false });
  // Pydantic emits discriminator mappings as annotations. oneOf validates each variant.
  ajv.addKeyword("discriminator");
  return ajv.compile<T>(schema);
}

export function createReplayValidator(schemas: ReplaySchemas, terrainSchema?: object): ReplayValidator {
  const roots = new Map<unknown, ValidateFunction>();
  for (const [version, schema] of Object.entries(schemas)) {
    roots.set(version, compile(schema));
  }
  // The terrain envelope embeds the complete 0.3 display schema. Compile it only on demand.
  let terrainRoot: ValidateFunction<TerrainReplay> | undefined;
  function validateValue(value: unknown): LoadResult {
    const file = typeof value === "object" && value !== null ? value as Record<string, unknown> : undefined;
    const version = file?.replay_schema_version;
    const isTerrain = file !== undefined && "terrain_schema_version" in file;
    if (isTerrain && terrainSchema && !terrainRoot) {
      terrainRoot = compile<TerrainReplay>(terrainSchema);
    }
    const root = isTerrain ? terrainRoot : roots.get(version);
    if (root === undefined) {
      const message =
        typeof version !== "string"
          ? "Missing or invalid replay version."
          : version === "0.1"
            ? "This replay uses the retired 0.1 display format. Open it in the archived viewer. For a v2 run, use a new v2 display export."
            : `Unsupported replay version ‘${version}’. This viewer supports display/0.2 and display/0.3.`;
      return fail({ kind: "unknown_version", message, details: [] });
    }
    if (!root(value)) {
      const errors = root.errors ?? [];
      const details = errors
        .slice(0, MAX_DETAILS)
        .map((e) => `${e.instancePath === "" ? "(root)" : e.instancePath}: ${e.message ?? "invalid"}`);
      return fail({
        kind: "schema",
        message: `The file is not a valid ReplayBundle (${details[0] ?? "schema error"})`,
        details,
      });
    }
    let bundle: WireReplayBundle;
    if (isTerrain) {
      const { display, ...terrain } = value as TerrainReplay;
      bundle = { ...display, terrain };
    } else {
      bundle = value as WireReplayBundle;
    }
    const crossField = checkCrossField(bundle);
    if (crossField !== null) return fail(crossField);
    return { ok: true, bundle };
  }

  return {
    validateValue,
    validateText(text: string): LoadResult {
      let parsed: unknown;
      try {
        parsed = JSON.parse(text);
      } catch (err) {
        const detail = err instanceof Error ? err.message : String(err);
        return fail({ kind: "broken_json", message: "The file is not valid JSON", details: [detail] });
      }
      return validateValue(parsed);
    },
  };
}
