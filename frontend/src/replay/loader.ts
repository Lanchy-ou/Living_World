// Loading: file picker, drag-and-drop and the bundled example all end in validateText.
// The text is parsed and checked as-is; it is never repaired or written back.
import schemaText from "../api/generated/display-v2.schema.json?raw";
import type { ReplayValidator } from "./validate.ts";
import { createReplayValidator } from "./validate.ts";

let validator: ReplayValidator | null = null;

export function getValidator(): ReplayValidator {
  validator ??= createReplayValidator(JSON.parse(schemaText) as object);
  return validator;
}

export const EXAMPLE_NAME = "showcase-day1.json (recorded v2 example)";

/** The ACC-01 showcase replay, served from public/ and fetched only when the example is opened. */
export const EXAMPLE_URL = `${import.meta.env.BASE_URL}examples/showcase-day1.json`;

export const exampleFile = {
  name: EXAMPLE_NAME,
  async arrayBuffer(): Promise<ArrayBuffer> {
    const response = await fetch(EXAMPLE_URL);
    if (!response.ok) throw new Error(`The bundled example could not be fetched (HTTP ${response.status}).`);
    return response.arrayBuffer();
  },
};
