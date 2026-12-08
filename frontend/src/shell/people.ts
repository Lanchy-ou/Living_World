import type { CSSProperties } from "react";
import { rosterDesigns, type ResidentDesign } from "../render3d/residents/identity.ts";
import type { ReplayBundle } from "../replay/types.ts";

export interface Person {
  /** Roster row, which is also the portrait index. */
  index: number;
  id: string;
  name: string;
  control: ReplayBundle["residents"][number]["control"];
  design: ResidentDesign;
}

/** The roster as the Watch interface names and colours it: recorded names, design letters. */
export function rosterPeople(bundle: ReplayBundle): Map<string, Person> {
  const designs = rosterDesigns(bundle.residents);
  return new Map(bundle.residents.map(({ id, display_name, control }, index) =>
    [id, { index, id, name: display_name, control, design: designs[index] }]));
}
export type People = ReturnType<typeof rosterPeople>;

/** A resident's accent colour, for the letter tile and the bands that carry it. */
export const shirt = (person: Person) => ({ "--shirt": person.design.accent }) as CSSProperties;
