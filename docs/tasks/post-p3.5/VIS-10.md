# Task VIS-10 · Copper Cove

## Brief

| Field | Agreement |
| --- | --- |
| Task | VIS-10 · Bring the coast and harbour together and improve the ground |
| Spec baseline | Main at `69a9ea808356b145ef6e62a2cb7c25f71c58781e` · [asset plan §2–3](../../plans/asset-expansion-plan-v0.1.md) |
| Branch | `task/VIS-10-copper-cove` on `192f58de43b40e4a107104252afa505821c6b153` |
| Dependencies | Lane B · [VIS-04](VIS-04.md) plus [VIS-07](VIS-07.md). The owner requested a larger coastal scene with better ground detail. |
| Goal | Make the landing, two cottages and beacon read as one place. Show the same view with and without the surface work. |
| Allowed | The lands and village sculpt modules, catalogues, READMEs and tests, their six specimen outputs, the two kit layouts and menus, the cove dev entry and styles, kit tests, lands capture script, this card and its WebPs. |
| Excluded | Shared clay and renderer changes, production assets, Watch, dependency changes, replay data, backend, specs and game logic. |
| Deliverables | Six pieces, eleven separately reusable components, a seeded diorama, Blender plates, two kit pages with new selections and browser comparisons. |
| Acceptance | Keep old rows and mesh streams stable. Check grounding, all three distances, piece budgets, day and night, repeatability, the detail toggle, a narrow screen and the last part of Close before Mid. Keep the kits out of the production build. |
| Verification | Repeat both Blender builds, compare records and geometry, run the locked frontend checks, capture in Chrome and inspect production Watch. |
| Deferred | Coordinator review, owner visual acceptance, reuse outside the kit and any world semantics. |

## Visit the cove

[![Two blue roofs, a striped beacon and a forked path to the pier.](evidence/VIS-10/cove-day.webp)](evidence/VIS-10/cove-day.webp)

Start `pnpm --dir frontend dev` in the task checkout. Open
[`/kits-cove.html`](../../../frontend/kits-cove.html). Choose **Cottage path**
or **Shell beach**, then switch **Ground detail** off and on. The camera stays
in place. Drag to pan or use the wheel to zoom. The [night view](evidence/VIS-10/cove-night.webp)
uses the same placement, with warm light at the windows and the top of the tower.
This is a non-replay study. Hana is a scale figure.

### Ground at the same camera position

[![The original lawn on the left and pressed grass and paving on the right.](evidence/VIS-10/ground-garden.webp)](evidence/VIS-10/ground-garden.webp)

[![The same beach before and after adding sand ripples and a damp edge.](evidence/VIS-10/ground-beach.webp)](evidence/VIS-10/ground-beach.webp)

A single seeded 1,728 × 1,728 RGBA texture covers the central 18 × 18 tiles.
It records tool height, pigment, the grass-to-water transition and the path.
The shader uses those values to catch light on combed grass, add fine grit and
shallow ripples, darken the wet edge and press irregular stones into the path.
The marks follow world coordinates across tile edges and soften through mipmaps
as the camera rises. The shore outline, glazed pools and cast shadows still
come from the meshes. The program is local to this board.

With ground detail on, the beach averaged 153.46 fps against 164.99 with it
off. The cottage path averaged 146.11 against 159.67. These are paired Close
day samples on one machine. Both pairs used identical triangle counts,
including the shadow update. The extra shading has a measurable cost.
Restoring the detail reproduced the original detailed frame pixel for pixel.

### Sculpt library

Each linked plate has a detail view and both three-quarter and top views
of the Near, Mid and Map meshes on neutral clay. The triangle counts come
from the [lands catalogue](../../../frontend/specimens/clay/lands.catalogue.json)
and [village catalogue](../../../frontend/specimens/clay/village.catalogue.json),
checked against the GLB indices. Near is called Close in the viewer.

| Blender plate and node | Near / Mid / Map | Use |
| --- | ---: | --- |
| [Harbour light](evidence/VIS-10/plate-harbour-beacon.webp) · `harbour_beacon` | 6,216 / 1,774 / 300 | Building · 2 × 2 |
| [Shore cottage](evidence/VIS-10/plate-shore-cottage.webp) · `shore_cottage` | 5,634 / 1,622 / 146 | Building · 3 × 2 |
| [Beached hull](evidence/VIS-10/plate-beached-hull.webp) · `beached_hull` | 1,354 / 372 / 46 | Street · 2 × 1 |
| [Slate reef](evidence/VIS-10/plate-reef-a.webp) · `reef_a` | 978 / 270 / 36 | Scatter |
| [Marram grass](evidence/VIS-10/plate-marram-a.webp) · `marram_a` | 1,056 / 288 / 32 | Scatter |
| [Shell drift](evidence/VIS-10/plate-shells-a.webp) · `shells_a` | 948 / 258 / 36 | Scatter |
| [Tower foot](evidence/VIS-10/plate-beacon-foot.webp) · `beacon_foot` | 1,232 / 240 / 48 | Beacon module |
| [Arched entrance](evidence/VIS-10/plate-beacon-entry.webp) · `beacon_entry` | 650 / 338 / 28 | Beacon module |
| [Banded shaft](evidence/VIS-10/plate-beacon-shaft.webp) · `beacon_shaft` | 1,428 / 300 / 60 | Beacon module |
| [Gallery](evidence/VIS-10/plate-beacon-gallery.webp) · `beacon_gallery` | 1,336 / 366 / 56 | Beacon module |
| [Lantern](evidence/VIS-10/plate-beacon-lantern.webp) · `beacon_lantern` | 744 / 280 / 48 | Beacon module |
| [Copper canopy](evidence/VIS-10/plate-beacon-cap.webp) · `beacon_cap` | 826 / 250 / 60 | Beacon module |
| [Board window](evidence/VIS-10/plate-wall-board-window.webp) · `wall_board_window` | 516 / 308 / 8 | Town module in village |
| [Short gable](evidence/VIS-10/plate-wall-board-gable-s2.webp) · `wall_board_gable_s2` | 80 / 47 / 3 | Town module in village |
| [Slate roof](evidence/VIS-10/plate-roof-slate-slope-s2.webp) · `roof_slate_slope_s2` | 224 / 134 / 6 | Town module in village |
| [Left verge](evidence/VIS-10/plate-roof-slate-gable-s2-l.webp) · `roof_slate_gable_s2_l` | 308 / 183 / 8 | Town module in village |
| [Right verge](evidence/VIS-10/plate-roof-slate-gable-s2-r.webp) · `roof_slate_gable_s2_r` | 308 / 183 / 8 | Town module in village |

The limits in the same order are 12,000 / 3,000 / 400 for an assembled
building, 1,500 / 400 / 60 per street piece or module and 3,000 / 800 / 45
per scatter. The last five rows expose existing town shapes in the village
kit. They are counted separately from the six new pieces. All 51 additional
meshes meet the ground at Y = 0 and use the kit clay with vertex pigment,
seam occlusion and glaze.

The individual browser sheets show the [harbour](evidence/VIS-10/harbour.webp),
[light](evidence/VIS-10/harbour_beacon.webp), [cottage](evidence/VIS-10/shore_cottage.webp),
[strand](evidence/VIS-10/strand.webp) and [coast scatter](evidence/VIS-10/coast_scatter.webp).

### Joined scene

At seed 89 the 36 × 36 board has 1,369 ground placements with view culling,
29 placements on grass, 33 on sand and 10 in the shallows including two
joined pier sections. Three tide pools, the stacks, kelp, pier and rack
come from the two earlier cards. The night study uses three unshadowed
lights. The resident remains within the 15,000 triangle limit at 13,220.

Chrome used Intel Iris Xe at 1,600 × 1,000, DPR 1. Each day and night
observation covered 240 frame intervals. The last column gives the lower
of the two averages. The standard target is at least 60 fps and at most
400,000 triangles. These samples cover a static kit scene.

| View | Ordinary frame | With shadow update | Lower fps |
| --- | ---: | ---: | ---: |
| [Harbour · Close](evidence/VIS-10/cove-stops.webp) | 185,158 | 313,859 | 118.91 |
| Harbour · Mid | 111,796 | 162,879 | 123.37 |
| Harbour · Map | 40,917 | 56,382 | 164.98 |
| [Shell beach · Close](evidence/VIS-10/cove-beach.webp) | 185,942 | 314,643 | 124.93 |
| [Cottage path · Close](evidence/VIS-10/cove-garden.webp) | 185,550 | 314,251 | 119.63 |
| [Lighthouse · Close](evidence/VIS-10/cove-lantern.webp) | 185,550 | 314,251 | 119.27 |

A separate sweep at a camera height of 10.75 tiles, still using Close
geometry, peaked at 390,691 triangles including shadows. Check this view
again before adding more objects. A larger island or a moving replay needs
its own measurement.
