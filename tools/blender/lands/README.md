# Landform kit, round 2 (`lands.glb`)

Desert and wetland have ground covers, edges and scatter. Tideline and the
small shore scatter set add six decorations on sand. Fern Falls adds nine forest, mountain and river
pieces on the temperate terrain. The kit is available through
`frontend/kits-lands.html` during development. No production module reads it.

```sh
python tools/blender/lands/build.py --blender /path/to/blender --out frontend/specimens/clay
```

Blender 5.2.5. The build writes `lands.glb`, `lands.record.json` (the five standard fields)
and `lands.catalogue.json`, with LF line endings, and refuses a piece above its budget. Two
builds give the same bytes. `python tools/blender/build.py --blender /path/to/blender` runs
this build among the other families. `--only <groups or kinds>` builds a subset into a
scratch folder while sculpting; never write a subset over the committed files.

| File | Holds |
| --- | --- |
| `catalogue.py` | What the kit holds: covers, pairs, scatter kinds, `MAP_AIM`, node names. Budgets, shapes and stops are the first kit's. |
| `ground.py` | The look of every cover and how two covers meet, on the first kit's sheets and border rule. |
| `scatter.py` | The scatter sculpts, on the props clay kit and the first kit's crown and leaf helpers. |
| `coast.py` | The thumbprint pool, split stack and ribbon kelp, including their hand-shaped Map copies. |
| `strand.py` | Low reefs, marram grass and fluted shells on the coast scatter sheet. |
| `sculpt.py` | The Blender entry: builds every piece and its distance copies, exports the GLB. |
| `build.py` | The host entry: runs Blender, checks budgets, writes the record and the catalogue. |

The first kit's modules are loaded read-only (`importlib`, under other names); nothing here
changes them or `biomes.glb`.

## What the kit holds

Conventions, the dual grid, edge shapes, node names and distance stops are those of the
first kit; read its README. In short: a ground piece is centred on a tile corner and takes
the covers of the four tiles there; a swatch has one cover, an edge piece one of the listed
pairs; three covers at a corner have no piece, so a layout keeps them out.

| Landform | Covers (plain clay) |
| --- | --- |
| desert | `dune` (warm drifted sand, crests and ripples; not the beach `sand`), `hardpan` (red-brown baked clay in cracked plates), `gravel` (stony plain), `salt` (white crust in ridged polygons), `oasis` (still green spring water, sunk) |
| wetland | `marsh` (wet sedge green streaked with straw), `mud` (glazed dark mud), `bog` (dark still water, sunk), `peat` (dark brown, muted moss), `reedbed` (laid straw stems) |

Pairs: every two covers of a landform, and ten links to the first kit, the cover of this
kit first: `dune`–`sand`, `dune`–`grass`, `hardpan`–`earth`, `oasis`–`water`,
`oasis`–`bank`, `bog`–`water`, `bog`–`bank`, `marsh`–`grass`, `marsh`–`forest`,
`mud`–`bank`. A linked cover of the first kit is drawn with the first kit's look and clay,
so an edge piece of this kit meets a piece of `biomes.glb` without a seam; a test compares
the borders of both files at every stop.

The original scatter kinds have three seeded variants each. Trees also come in a small size.

| Landform | Kinds |
| --- | --- |
| desert | `palm` (date palm, tree line), `dryshrub` (open forked stems, leaf tufts), `succulent`, `desertboulder` (stacked flat-faced sandstone beds), `stones`, `deadbush`, `dunegrass` |
| wetland | `willow` (leaning trunk, trailing strands; tree line), `alder` (tree line), `cattail`, `tussock`, `lilypads` (on bog water, at its level), `stump`, `branch`, `sedge` |

Nothing in the kit is an animal, a resource the world does not have, or a building.

Budgets are plan §3, as in the first kit; `palm`, `willow` and `alder` are on the tree line.
`MAP_AIM` asks the decimation for less than the budget on small plants, and never more.

## Kit page

`pnpm --dir frontend dev`, then `/kits-lands.html`. Query: `view` (`map`, `meet`, `cover`,
`edge`, `edges`, `scatter`, `stress`), `landform` (`desert`, `wetland`), `stop` (`Close`,
`Mid`, `Map`, and `Field` for the stress view), `hour` (14 or 23), `seed`, `at=x,z`,
`bare=1`. The page loads `biomes.glb` too: the `meet` view and the edge cases of the links
draw pieces of both kits. The layouts are in `frontend/src/kits/lands/layout.ts`;
`frontend/tests/kit-lands-capture.py` photographs the page into the evidence sheets.

## Tideline (VIS-04)

Coast is a decorative Lane B study. `frontend/src/kits/lands/coast.ts` arranges
the existing sand and shallows of `biomes.glb` on a 16 × 16 board. After the dual grid
selects the ground, a pool can replace a full sand swatch. The border keeps the same
height, colour, glaze and upward normal at every turn. The pool has its own catalogue
kind so it cannot enter the ordinary sand variants or add a terrain symbol. The stack
and kelp stand on sand. All three are static, with no pickup, water source or obstacle.

| Node | Close / Mid / Map | Distance treatment |
| --- | --- | --- |
| `cover_tidepool_a` | 392 / 112 / 24 | Keep the wet hollow and use the first kit's sand border resolution at every stop. |
| `seastack_a` | 2,756 / 718 / 40 | Keep two unequal tips and a dark washed foot. |
| `kelp_a` | 2,941 / 719 / 40 | Five broad blades carry the fan at Map. |

Open `/kits-lands.html?landform=coast` for the Close view at seed 89. Use `view=repeat`
for the dense board of twelve pools, twelve stacks and thirty-six kelp fans. Use
`view=cover` or `view=scatter` for the named pieces on the table. Close, Mid, Map,
day and night work on both boards. The first two landforms keep their original views
and seeds.

From the repository root, run the budget rejection tests and the GLB and layout checks.
With Vite serving on port 5241, capture the two coast sheets and the original wetland
transition to the same output folder.

```sh
python tools/blender/lands/test_build.py
node --test frontend/tests/kit-lands.test.mjs
pnpm --dir frontend exec vite --host 127.0.0.1 --port 5241 --strictPort
# In a second terminal
python frontend/tests/kit-lands-capture.py --chrome /path/to/chrome --out /path/to/output --landforms coast --sheets map repeat --measure
python frontend/tests/kit-lands-capture.py --chrome /path/to/chrome --out /path/to/output --landforms wetland --sheets meet --measure
```

`--measure` records the adapter, ordinary triangle count, shadow redraw count,
actual peak and 240 animation-frame intervals at 1600 × 1000 and DPR 1. The report
gives both median interval and frame rate over the entire sample. The coast map
also writes a standalone Close daylight frame, `tideline.webp`.

## Small shore scatter (VIS-10)

Open `/kits-lands.html?landform=coast&view=scatter` to see the five coastal
scatter kinds together. The original Tideline and dense repeat boards retain
their placements and seeds. This pass adds three sand decorations in `strand.py`.
Each distance is sculpted separately from the same profiles, with fewer layers,
ribs or stems. All three fit a single tile and use the existing scatter budget.

| Node | Close / Mid / Map | Distance treatment |
| --- | --- | --- |
| `reef_a` | 978 / 270 / 36 | Three overlapping blue shelves retain their wet foot. Small ivory rings drop out at Map. |
| `marram_a` | 1,056 / 288 / 32 | The fine seed heads give way to four broad swept leaves. The desert's `dunegrass_a` is unchanged. |
| `shells_a` | 948 / 258 / 36 | Three fluted fans retain their pastel colours after the pebble chips disappear. |

Use the same Vite server and capture script with `--landforms coast --sheets scatter --measure`
to record the three day and night pairs. The scatter sheet is for scale and
lighting. Performance in a populated board needs its own measurement.

## Fern Falls and Mountain Trail (VIS-11)

Use `/kits-lands.html?landform=valley&view=scatter` for all nine pieces on
the table and `/kits-valley.html` for the assembled study. The development
server is `pnpm --dir frontend dev`. The [task card](../../../docs/tasks/post-p3.5/VIS-11.md)
links each Blender plate and the two boards.

| Module | Exports |
| --- | --- |
| `canopy.py` | `firspire_a`, `bracken_a`, `toadstools_a` |
| `ridge.py` | `crag_a`, `ledge_a`, `scree_a` |
| `brook.py` | `cascade_a`, `riffle_a`, `iris_a` |

All three modules use the shared clay sculpt and supply their own distance
copies. A ledge supports a tree at local height 0.65 at its centre. The
waterfall faces +Z after export. The river, banks and soil are first-kit
tiles with continuous relief on this board. The peak remains a separate
rock sculpture.

Choose **Mountain trail** or use `/kits-valley.html?place=trail`. Drag
**Step** through the scale positions, or choose **Close** to centre the
camera on the figure as the sample changes. The example path is from a
synthetic 2D fixture. It carries no navigation or stamina rule. Neither
page reads a replay or sends commands.

Run the usual `build.py` command above. With the development server running,
use `python frontend/tests/kit-lands-capture.py --chrome <browser> --url <server> --out <scratch> --landforms valley --sheets scatter --measure`
for the standalone sheet. Replace `--landforms valley --sheets scatter`
with `--valley` for both assembled studies and the raised-ground visibility check.
