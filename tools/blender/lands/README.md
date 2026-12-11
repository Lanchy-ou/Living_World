# Landform kit, round 2 (`lands.glb`)

Desert and wetland: ground covers, the edges between them and to the land of the first
kit, and the scatter that stands on them. Like the first kit (`../biomes/`), it is a
library, not a scene: no production module reads it, and only the development page
`frontend/kits-lands.html` shows it.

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

Scatter, three seeded variants each, trees also in a small size:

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
