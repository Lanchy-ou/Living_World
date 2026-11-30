import type { ReplayBundle } from "../../replay/types.ts";

const shirts = { ella: "#a4543b", mia: "#2e6464", ryan: "#5f7689" } as const;
type NamedFigure = keyof typeof shirts;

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
  const used = new Set(roster.filter(r => Object.hasOwn(shirts, r.id)).map(r => r.id[0].toUpperCase()));
  let nextTag = 0;
  let nextHue = 0;
  return roster.map(({ id, display_name }) => {
    if (Object.hasOwn(shirts, id)) {
      const asset = id as NamedFigure;
      return { asset, accent: shirts[asset], letter: id[0].toUpperCase() };
    }
    let letter = display_name.match(/\p{L}/u)?.[0].toUpperCase() ?? "";
    while (!letter || used.has(letter)) letter = alphabeticalTag(nextTag++);
    used.add(letter);
    const hue = (278 + nextHue++ * 137.508) % 360;
    return { asset: "neutral", accent: `hsl(${hue}, 36%, 44%)`, letter };
  });
}
