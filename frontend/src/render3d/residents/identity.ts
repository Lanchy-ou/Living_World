import type { ReplayBundle } from "../../replay/types.ts";
import { residentAccents } from "../../theme/watch.ts";

// The theme module is the one source of the accent colours and letters (§6.3).
type NamedFigure = keyof typeof residentAccents;

export interface ResidentDesign {
  readonly asset: NamedFigure | "neutral";
  readonly accent: string;
  readonly letter: string;
}

function alphabeticalTag(index: number): string {
  let tag = "";
  do {
    tag = String.fromCharCode(65 + index % 26) + tag;
    index = Math.floor(index / 26) - 1;
  } while (index >= 0);
  return tag;
}

export function rosterDesigns(roster: ReplayBundle["residents"]): ResidentDesign[] {
  const named = (id: string): id is NamedFigure => Object.hasOwn(residentAccents, id);
  const used = new Set<string>(roster.filter(r => named(r.id)).map(r => residentAccents[r.id as NamedFigure].letter));
  let nextTag = 0;
  let nextHue = 0;
  return roster.map(({ id, display_name }) => {
    if (named(id)) return { asset: id, accent: residentAccents[id].shirt, letter: residentAccents[id].letter };
    let letter = display_name.match(/\p{L}/u)?.[0].toUpperCase() ?? "";
    while (!letter || used.has(letter)) letter = alphabeticalTag(nextTag++);
    used.add(letter);
    const hue = (278 + nextHue++ * 137.508) % 360;
    // Dark enough for the white letter on every hue (the Watch letter tile, contrast 4.5).
    return { asset: "neutral", accent: `hsl(${hue}, 36%, 40%)`, letter };
  });
}
