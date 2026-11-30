// Runtime validation of a replay file: JSON parse, Ajv2020 against the generated schema,
// payload/type agreement, then the cross-field rules. The file is never repaired or modified.
import Ajv2020 from "ajv/dist/2020.js";
import type { ValidateFunction } from "ajv/dist/2020.js";
import type { DisplayReplay } from "../api/generated/display-v2.ts";
import { checkCrossField } from "./crossField.ts";
import type { LoadResult, ReplayError } from "./types.ts";

const MAX_DETAILS = 8;

export interface ReplayValidator {
  validateText(text: string): LoadResult;
  validateValue(value: unknown): LoadResult;
}

const fail = (error: ReplayError): LoadResult => ({ ok: false, error });

export function createReplayValidator(schema: object): ReplayValidator {
  const ajv = new Ajv2020({ strict: true, inlineRefs: false, allErrors: false });
  // Pydantic emits discriminator mappings as annotations. oneOf validates each variant.
  ajv.addKeyword("discriminator");
  ajv.addSchema(schema, "replay");
  const root = ajv.getSchema("replay") as ValidateFunction;
  function validateValue(value: unknown): LoadResult {
    const version =
      typeof value === "object" && value !== null
        ? (value as Record<string, unknown>)["replay_schema_version"]
        : undefined;
    if (version !== "display/0.2") {
      const message =
        typeof version !== "string"
          ? "Missing or invalid replay version."
          : version === "0.1"
            ? "This replay uses the retired 0.1 display format. Open it in the archived viewer. For a v2 run, use a new v2 display export."
            : `Unsupported replay version ‘${version}’. This viewer supports display/0.2.`;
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
    const bundle = value as DisplayReplay;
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
