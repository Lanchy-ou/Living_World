// Loading: file picker, drag-and-drop and the bundled example all end in validateText.
// The text is parsed and checked as-is; it is never repaired or written back.
import exampleText from "../../tests/fixtures/display-v2/replay.json?raw";
import schemaText from "../api/generated/display-v2.schema.json?raw";
import type { ReplayValidator } from "./validate.ts";
import { createReplayValidator } from "./validate.ts";

let validator: ReplayValidator | null = null;

export function getValidator(): ReplayValidator {
  validator ??= createReplayValidator(JSON.parse(schemaText) as object);
  return validator;
}

export const EXAMPLE_NAME = "replay.json (recorded v2 example)";

export const exampleFile = new File([exampleText], EXAMPLE_NAME, {type: "application/json"});
