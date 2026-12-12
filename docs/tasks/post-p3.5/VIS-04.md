# Task VIS-04 · Tideline

## Brief

| Field | Agreement |
| --- | --- |
| Task | VIS-04 · Build the three-piece shore |
| Baseline | `69a9ea808356b145ef6e62a2cb7c25f71c58781e` on main, branch `task/VIS-04-tideline` |
| Selection | Owner selected the coast and harbour from [VIS-01, card 3](https://github.com/Lanchy-ou/Living_World/blob/3da80b6ca9de3539bcc50cbb87d795cdd21d290f/docs/tasks/post-p3.5/VIS-01-proposal.md) |
| Goal | Add a shallow pool, forked rock and kelp to the full desert and wetland kit. Keep the existing shoreline and all earlier views. |
| Lane | B, development only. Reuse the biomes swatches and shared clay unchanged. [Expansion plan §§2–3](../../plans/asset-expansion-plan-v0.1.md). |
| Allowed | `tools/blender/lands/`, `frontend/specimens/clay/lands.{glb,record.json,catalogue.json}`, `frontend/kits-lands.html`, `frontend/src/kits/lands/`, `frontend/tests/kit-lands{.test.mjs,-capture.py}`, this card and `evidence/VIS-04/*.webp`. |
| Excluded | Production assets, Watch, shared renderer and clay, dependencies, engine, specifications, generated types, any new world fact or interaction. |
| Deliverables | Source sculpts, complete GLB and both builder manifests, a board and regression tests, six Blender views per piece, day and night browser sheets and measured limits. |
| Acceptance | Only full sand takes a pool. Check edges from both sides, four rotations, missing and oversized copies, and deterministic placement. Verify every old row and keep kit data out of production. |
| Verification | Build twice with Blender 5.2.5 and compare the final export. Run locked frontend checks, the kit capture script and a production Watch smoke test. |
| Deferred | The coordinator owns independent Gate 2. Owner visual acceptance and any production promotion remain separate. |

## The strand at low water

[![Four thumbprint pools along the beach, with red stacks and green kelp.](evidence/VIS-04/tideline.webp)](evidence/VIS-04/tideline.webp)

Open [the lands page](../../../frontend/kits-lands.html) on the Vite dev server
at `/kits-lands.html?landform=coast`. Select **Dense repeat** for the seam
and density check. **Desert** and **Wetland** retain their original sheets.

The pool takes the place of one existing interior sand swatch. Its rim rises
above the sand at Close and Mid. At Map only the coloured dip remains.
The stacks keep their split tips and a dark base band as the salt beads
disappear. The kelp reads as a fan around a light knot.

### The three exports

Each name opens a Blender plate with the actual Close, Mid and Map meshes.
The upper row shows a three-quarter view and the lower row looks straight
down. The orthographic heights are 6.5, 15 and 56 tiles. The Map inset enlarges
the same pixels four times. The larger image at left is an extra detail view.
Counts come from the [catalogue](../../../frontend/specimens/clay/lands.catalogue.json)
and were recounted from the GLB indices.

| Piece | Near / Mid / Map | Ceiling | Placement |
| --- | ---: | ---: | --- |
| [Thumbprint pool](evidence/VIS-04/plate-cover-tidepool-a.webp) · `cover_tidepool_a` | 392 / 112 / 24 | 400 / 120 / 24 | Four sand neighbours around the corner |
| [Split stack](evidence/VIS-04/plate-seastack-a.webp) · `seastack_a` | 2,756 / 718 / 40 | 3,000 / 800 / 45 | Scatter on sand |
| [Ribbon kelp](evidence/VIS-04/plate-kelp-a.webp) · `kelp_a` | 2,941 / 719 / 40 | 3,000 / 800 / 45 | Scatter on sand |

### Browser observations

Sheets open at full resolution. Each cell pairs the largest triangle count,
including the shadow redraw, with the lower of the two observed day and night
frame rates in fps. Chrome ran on Intel Iris Xe, 1600 × 1000, DPR 1. Each
observation covered 240 frame intervals on the static board. The standard
limits are 400,000 triangles and at least 60 fps.

| 16 × 16 board | Close | Mid | Map |
| --- | ---: | ---: | ---: |
| [Shore · seed 89](evidence/VIS-04/coast_map.webp) | 309,909 / 162.3 | 83,947 / 132.0 | 8,578 / 165.0 |
| [Dense repeat · seed 89](evidence/VIS-04/coast_repeat.webp) | 391,185 / 161.7 | 97,491 / 152.9 | 9,114 / 165.0 |
| [Wetland meets grass · seed 2](evidence/VIS-04/wetland_meet.webp) | 360,525 / 165.0 | 175,465 / 165.0 | 40,788 / 165.0 |

The first board has four pools, eight stacks and 22 kelp clumps with 17 groups
of the first kit's stones. Dense repeat has 12 pools, 12 stacks and 36 kelp
clumps. Its Close frame rises from 252,237 to 391,185 triangles on a shadow
refresh. Only 8,815 triangles remain in that frame. These measurements apply
to static specimens. They do not measure Watch playback or a populated island.
