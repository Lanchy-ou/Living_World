import type { Layout } from "../hq05/boards.ts";

export async function prepare({ set, root }: Layout) {
  // Let the studio inspect the submerged sides. Keep the real bank and water in the village.
  if (set.board === "studio" && set.subject === "ford") {
    root.children[0].position.y -= .16;
    root.children[1].position.y -= .16;
  }
}
