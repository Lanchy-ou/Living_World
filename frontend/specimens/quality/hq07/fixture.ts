import type { Layout } from "../hq05/boards.ts";

// Both original and candidate reach past the top of the studio frame.
// Raise the aim on the two-storey barn, leaving its pivot and projection alone.
export function prepare({ set, origin }: Layout) {
  if (set.board === "studio" && set.subject === "house_barn") origin.y = .57;
}
