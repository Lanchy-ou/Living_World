// Loading: file picker, drag-and-drop and the bundled examples all end in validateText.
// The text is parsed and checked as-is; it is never repaired or written back.
import v2SchemaText from "../api/generated/display-v2.schema.json?raw";
import v3SchemaText from "../api/generated/display-v3.schema.json?raw";
import terrainSchemaText from "../api/generated/terrain-v1.schema.json?raw";
import type { ReplayValidator } from "./validate.ts";
import { createReplayValidator } from "./validate.ts";

let validator: ReplayValidator | null = null;

export function getValidator(): ReplayValidator {
  validator ??= createReplayValidator({
    "display/0.2": JSON.parse(v2SchemaText) as object,
    "display/0.3": JSON.parse(v3SchemaText) as object,
  }, JSON.parse(terrainSchemaText) as object);
  return validator;
}

/** A bundled example, served from public/ and fetched only when it is opened. */
export interface BundledExample {
  readonly name: string;
  arrayBuffer(): Promise<ArrayBuffer>;
}

function bundledExample(name: string, url: string): BundledExample {
  return {
    name,
    async arrayBuffer(): Promise<ArrayBuffer> {
      const response = await fetch(url);
      if (!response.ok) throw new Error(`The bundled example could not be fetched (HTTP ${response.status}).`);
      return response.arrayBuffer();
    },
  };
}

export const EXAMPLE_NAME = "showcase-day1.json (recorded v2 example)";

/** The ACC-01 showcase replay (display/0.2). */
export const EXAMPLE_URL = `${import.meta.env.BASE_URL}examples/showcase-day1.json`;

export const exampleFile = bundledExample(EXAMPLE_NAME, EXAMPLE_URL);

export const CRAFT_EXAMPLE_NAME = "craft-scripted.json (scripted craft run, no model)";

/** The scripted M13 craft run (display/0.3): three script residents, no model calls. */
export const CRAFT_EXAMPLE_URL = `${import.meta.env.BASE_URL}examples/craft-scripted.json`;

export const craftExampleFile = bundledExample(CRAFT_EXAMPLE_NAME, CRAFT_EXAMPLE_URL);

export const mountainExampleFile = bundledExample("spring-ridge.json",
  `${import.meta.env.BASE_URL}examples/spring-ridge.json`);

/**
 * A bundled example as a File for the picker's path. That path reads only the name and
 * arrayBuffer(), so the fetch still happens on demand and a failed fetch reaches the viewer
 * as the same read error as for the first example.
 */
export function exampleAsFile(example: BundledExample): File {
  return Object.assign(new File([], example.name, { type: "application/json" }), {
    arrayBuffer: () => example.arrayBuffer(),
  });
}
