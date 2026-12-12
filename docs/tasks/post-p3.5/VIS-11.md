# Task VIS-11 · Fern Falls

## Brief

| Field | Agreement |
| --- | --- |
| Task | VIS-11 · Forest, highlands, river and an uphill scale study |
| Baseline | [Asset plan §2–3](../../plans/asset-expansion-plan-v0.1.md) on main at `69a9ea808356b145ef6e62a2cb7c25f71c58781e`. The art base is [VIS-10](VIS-10.md) at `2beedf399c6d65b5a3833ec9048eb9e95061232e`. |
| Branch | `task/VIS-11-fern-falls` · Lane B, development only |
| Goal | Show a river reaching the lake from a forested ridge. Give the ground continuous relief. Show how a figure fits on a mountain trail and establish what the current engine can traverse. |
| Allowed | Lands sculpt modules, catalogue, builder tests and README, three generated lands files, the kit selector and valley page, dev kit culling, kit captures and tests, this card and WebPs. A disposable local kernel probe is read-only against project code. |
| Excluded | Engine changes, pack data, Watch, shared production materials, production files, dependencies, specs, live calls and new movement rules. |
| Acceptance | Reproduce the old meshes and rows. Check all new copies against their budgets, keep the banks continuous, verify the trail positions and exercise near-camera culling with relief. Preserve production output. |
| Verification | Two scratch Blender exports and the final export, six distance views per item, locked frontend checks, kit captures, an offline preview, synthetic movement probe and production smoke checks. |
| Deferred | The coordinator handles independent Gate 2. The owner decides on the art and any future terrain semantics. |

## Two views of the highlands

[![The stream flows between two wooded slopes below a snow ridge.](evidence/VIS-11/valley-wide-day.webp)](evidence/VIS-11/valley-wide-day.webp)

Run `pnpm --dir frontend dev` and open [the valley](../../../frontend/kits-valley.html)
at `/kits-valley.html`. **Wide** fits the mountain silhouette. **Close**,
**Mid** and **Map** use the usual stops. The [night overview](evidence/VIS-11/valley-wide-night.webp)
and [distance pairs](evidence/VIS-11/valley-stops.webp) use the same layout.
The tighter Mid view is available in [daylight](evidence/VIS-11/valley-day.webp)
and [moonlight](evidence/VIS-11/valley-night.webp).

The 42 × 42 board has 1,849 ground placements and 99 scenery instances at
seed 89. Forest borders touch grass. Banks separate grass from water.
The [ridge](evidence/VIS-11/valley-ridge.webp) and [waterfall](evidence/VIS-11/valley-falls.webp)
use the height of the shelf and the water line as anchors. The cascade is
static glazed clay. The first kit's tiles share one continuous height field
with slope normals. Turn **Ground detail** off and on to compare the same
relief with and without [forest litter](evidence/VIS-11/ground-grove.webp)
and [wet gravel](evidence/VIS-11/ground-bend.webp). Contact shade sits beneath
small props. Trees, ledges, peaks, logs and the waterfall cast shadows.

### Can a resident climb it?

[![Hana on the rising switchback below the snowy peaks.](evidence/VIS-11/trail-wide.webp)](evidence/VIS-11/trail-wide.webp)

Choose **Mountain trail** or open `/kits-valley.html?place=trail`.
The second board has 56 scenery instances and one scale figure. Drag
**Step** from 0 to 23. **Close** follows the figure. The four presets
show the [foot, two bends and lookout](evidence/VIS-11/trail-positions.webp).
The [lookout](evidence/VIS-11/trail-lookout.webp) stands below the rock faces.
Hana is a model placed at the sampled coordinates. The slider does not
issue movement commands.

The current [movement kernel](../../../backend/src/living_island/world/v2/engine/kernel.py)
uses a two-dimensional map. The [map validator](../../../backend/src/living_island/world/v2/engine/validate.py)
excludes a step cost for rock. A known rock target returned `PATH_BLOCKED`.
A walkable trail through the rocks is possible. Cutting one cell at (13, 13)
returned `NO_PATH`.

In the isolated probe all 24 × 24 cells were explored. The only grass cells
were the coordinates of the [trail](../../../frontend/src/kits/lands/valleyTrail.ts)
before adding the half-tile centre offset. All other cells were rock. The
[default settings](../../../content/worlds/default.toml) give grass cost 1
and movement budget 8. Actual `kernel.path` and `kernel.progress_movement`
calls traversed the route in both directions. Each direction produced 23
`resident_moved` events in groups of 8, 8 and 7. The ascent ended each group
at (10, 14), (10, 12) and (11, 8). The browser's 24 sample coordinates matched
the probe. Elevation from 0 to 3.87 tile units is a display choice.
The probe says nothing about slope cost, stamina, exploration, an agent's
choice of destination or climbing a cliff. The displayed landscape is an
art study around the route. It is absent from production maps and replays.

### Kit measurements

Open `/kits-lands.html?landform=valley&view=scatter` for the
[standalone day and night sheet](evidence/VIS-11/valley_scatter.webp).
Each Blender plate below contains a close study, then three-quarter and
top views at every distance on neutral clay. These are the exported
[catalogue](../../../frontend/specimens/clay/lands.catalogue.json) counts,
verified against the GLB. Each row has a one-tile source footprint. The
board scales instances for composition. The limit is 3,000 / 800 / 45,
with 70 at Map for a crowned tree.

| Plate | Near | Mid | Map | Owner question before any production use |
| --- | ---: | ---: | ---: | --- |
| [Fir](evidence/VIS-11/plate-firspire-a.webp) | 1,844 | 770 | 60 | Should this represent woods or a wood deposit? |
| [Bracken](evidence/VIS-11/plate-bracken-a.webp) | 1,872 | 762 | 40 | Does it only decorate the forest floor? |
| [Toadstools](evidence/VIS-11/plate-toadstools-a.webp) | 2,158 | 627 | 40 | Would a pack ever define an identifiable item here? |
| [Crag](evidence/VIS-11/plate-crag-a.webp) | 2,268 | 710 | 44 | Which recorded cells would block travel and sight? |
| [Ledge](evidence/VIS-11/plate-ledge-a.webp) | 2,470 | 620 | 44 | Should only a mapped trail permit access? |
| [Scree](evidence/VIS-11/plate-scree-a.webp) | 1,192 | 336 | 36 | Would it change entry cost or represent a deposit? |
| [Cascade](evidence/VIS-11/plate-cascade-a.webp) | 2,816 | 616 | 44 | Does a separate recorded spring ever occur here? |
| [Riffle](evidence/VIS-11/plate-riffle-a.webp) | 2,108 | 470 | 42 | Should there be a recorded ford? |
| [Iris](evidence/VIS-11/plate-iris-a.webp) | 2,168 | 616 | 40 | Would this be bank decoration only? |

No new piece has any of these effects. Production promotion requires an
owner-approved file and any relevant rule or pack changes.

### Browser measurements

Chrome on Intel Iris Xe, 1,600 × 1,000, DPR 1. Each observation measured
240 frame intervals with one forced shadow update. The last column gives
the lower average of the two lighting conditions. The standard reference
is at most 400,000 triangles and at least 60 fps. Timing describes these
static kit views on this machine.

| View | Ordinary triangles | With shadows | Lower fps |
| --- | ---: | ---: | ---: |
| Loose pieces · Close | 18,899 | 37,795 | 164.99 |
| Loose pieces · Mid | 5,530 | 11,057 | 165.01 |
| Loose pieces · Map | 392 | 782 | 164.99 |
| Valley · Close | 222,393 | 294,577 | 146.11 |
| Valley · Mid | 122,686 | 150,418 | 141.95 |
| Valley · Map | 37,333 | 39,475 | 145.06 |
| Valley · Wide | 159,828 | 187,560 | 132.44 |
| Trail · Wide | 165,878 | 199,542 | 136.08 |
| Trail · Close | 196,553 | 272,483 | 145.60 |
| Trail · Mid | 119,328 | 152,992 | 150.56 |
| Trail · Map | 48,908 | 62,792 | 164.97 |
| [Forest floor](evidence/VIS-11/valley-grove.webp) · Close | 223,177 | 295,361 | 139.93 |
| [River bend](evidence/VIS-11/valley-bend.webp) · Close | 222,393 | 294,577 | 145.60 |
| Ridge · Close | 223,177 | 295,361 | 145.57 |
| Waterfall · Close | 222,785 | 294,969 | 126.52 |

Switching on ground detail cost no additional triangles. In the same
Close daylight frame the forest went from 162.28 to 139.93 fps and the
bend from 164.34 to 145.60 fps. Switching back reproduced both detailed
frames pixel for pixel. The extra shader work has a measurable cost.

Six pans at a camera height of 10.75 tiles just before the switch to Mid
peaked at 376,505 triangles with shadows in the valley. Checking each
of the 24 steps at Close in the offline trail peaked at 272,483. The test
also bounds the visible ground lattice at 1.6 aspect, adds every scenery
instance and repeats all shadow casters. Its conservative Close totals
are 397,281 for Fern Falls and 385,267 for Mountain Trail with a full
15,000-triangle figure allowance in each pass. These bounds are separate
from the measured frame counts.
