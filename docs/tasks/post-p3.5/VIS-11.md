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

## Handoff

### What changed

The [lands record](../../../frontend/specimens/clay/lands.record.json)
counts 338,991 triangles across 486 rows and 1,458 mesh nodes. All 477
prior rows and 1,431 prior nodes retain their transforms, index and vertex
streams. The 27 new copies each have minimum Y = 0, a single clay material,
colour and glaze. The four fir roots planted on ledges use the measured
0.65 local centre height shared by all three copies.

Three isolated workers supplied `canopy.py`, `ridge.py` and `brook.py`.
I integrated their modules, registered the nine pieces, built the complete
GLB, checked the numbers, assembled both boards and verified the results.
The only shared stage change lets a dev board include a vertical interval
above a ground tile when culling. Other boards keep zero rise.

### Commands and results

The final commands below passed with exit code 0. The checkout is
`F:\p35-w1\vis11\Living_World`. The environment used
`LIVING_WORLD_TMP=F:\li-tmp` with `DEEPSEEK_API_KEY` unset. Under that
root, C means `VIS-11-fern-falls`. The workers used `VIS-11A-canopy`,
`VIS-11B-ridge` and `VIS-11C-river`. Blender is
`E:\Tools\blender-5.2.5-windows-x64\blender.exe` and Chrome is
`C:\Program Files\Google\Chrome\Application\chrome.exe`.

- Each worker ran the unmodified lands builder twice in scratch with its
  own module registered, checked the exported coordinates and counts,
  ran the builder tests and Ruff on its module, and rendered the complete
  set of plates. Blender 5.2.5 LTS ran in background mode with
  `--factory-startup --python-exit-code 1 --python <scratch>/bench.py -- <scratch>/first/lands.glb <nodes>`.
  `python <scratch>/plates.py plates` assembled the WebPs from 54 neutral
  distance views and nine details.
- In the joined branch,
  `python tools/blender/lands/build.py --blender $blender --out <dir>`
  ran with `$C/first`, `$C/second` and `frontend/specimens/clay`.
  `python $C/verify.py lands first second` confirmed three identical
  GLBs, records and catalogues and compared the old streams with the
  baseline. Final GLB SHA-256 is
  `e6565999b6ff03a0368879ac4320e9fbaf3633a3c4e1991e3c7b8285ce11a369`.
  `python tools/blender/lands/test_build.py -v` passed 2/2 including
  synthetic rejection cases. No real piece was refused.
- `pnpm --dir frontend install --offline --frozen-lockfile` then
  `pnpm --dir frontend run` with `lint`, `typecheck`, `build`,
  `test:schema` and `test` passed. Schema checks passed 17 + 3 + 4.
  The full suite passed 324/324 with none skipped. Five existing warnings
  remain in generated files and the existing Vite chunk warning persists.
- Against a local Vite server, ran
  `python frontend/tests/kit-lands-capture.py --chrome $chrome --url http://127.0.0.1:5346 --out $C/publish --landforms valley --sheets scatter --quality 79 --measure`
  and the same command with `--valley --quality 85 --measure` in place
  of the sheet options. The latter checks ground coverage at every trail
  point. After shifting only the Wide trail framing, `python $C/wide.py`
  used the same capture sampler on both updated views and verified the
  previous Copper Cove Mid counts. The replacement Wide day capture and
  daylight and night measurements are used here.
- `python $C/controls.py` checked keyboard and pointer controls, the
  valley menu, a single canvas and a 390 × 844 viewport. `python $C/wheel.py`
  sampled the six pans above. `node $C/portable.mjs` built local
  single-file studies. `python $C/offlineall.py` checked both files in
  offline Chrome, including the 24 positions, camera tracking, terrain
  coverage, return to Wide and the narrow layout. No network requests
  or page errors occurred. The standalone HTML files stay in scratch.
- The worker ran the read-only `VIS-11C-river/trail.py` probe against the
  unchanged v2 kernel. `python $C/route-check.py` compared the browser
  positions to its exact input. The probe used no running service.
  To reproduce the path checks in a backend Python environment, set
  `backend/src` on the import path and run the following from the repository root.

```python
from pathlib import Path
import tomllib
from living_island.world.v2.engine.kernel import path
from living_island.world.v2.engine.state import StaticMap
from living_island.world.v2.protocol import Coord

cfg = tomllib.loads(Path("content/worlds/default.toml").read_text("utf8"))["map"]
points = [(13,17),(13,16),(12,16),(11,16),(10,16),(9,16),(9,15),(9,14),
          (10,14),(11,14),(12,14),(13,14),(13,13),(13,12),(12,12),(11,12),
          (10,12),(9,12),(9,11),(9,10),(10,10),(11,10),(11,9),(11,8)]

def fixture(cut=None):
    grass = set(points) - {cut}
    rows = tuple(tuple("grass" if (x, y) in grass else "rock" for x in range(24))
                 for y in range(24))
    return StaticMap(rows, {"grass": cfg["step_cost_grass"]},
                     cfg["walk_cost_budget_per_tick"], frozenset({"rock"}))

known = set(range(24 * 24))
route = tuple(Coord(x=x, y=y) for x, y in points)
for seq in (route, route[::-1]):
    assert path(fixture(), known, seq[0], seq[-1]).steps == seq[1:]
assert path(fixture(), known, route[0], Coord(x=10, y=8)) == "PATH_BLOCKED"
assert path(fixture((13, 13)), known, route[0], route[-1]) == "NO_PATH"
```

- `python $C/watch-check.py` tested the production build with Chinese
  `showcase-day1` and English `craft-scripted` at tick 1 across all
  three Watch stops. No kit loads or page errors occurred.
  `python $C/dist-check.py` matched the 1,242 production paths and
  hashes from the unchanged VIS-01 frontend. Evidence checks decoded
  all 24 WebPs totalling 2,485,604 bytes, matched every link and checked the 600,000-byte limit.
  `git diff --check` and `git diff --cached --check` passed.

### Deviations

The fir was simplified for repetition without changing its limits.
One fern exported a signed negative zero at ground level. The geometry
test now uses exact numeric equality for both signs of zero.
The first flat culling window exposed a gap below the lookout. The
corrected projection includes the full two or four units of possible
rise and the browser regression visits all 24 points.
The presentation offers separate landscape and trail views to preserve
the original composition while showing a route at human scale.

### Open questions

Should a future pack add a walkable approach with existing terrain costs?
Should hills change visibility or stamina? Those choices need separate
owner and engine decisions. The art grants no traversal of rock.

### Required fields

1. `base_commit` / `result_commit` — `2beedf399c6d65b5a3833ec9048eb9e95061232e` /
   `69e5c64e083b9afe22498683a149b2a3835b3838`. The following commit records this handoff.
2. `status` — `READY_FOR_REVIEW`. Gate 2 remains independent.
3. `scope_changed` — The owner asked whether the mountain could be
   climbed. I added a separate visual study and a disposable movement
   probe within Lane B. No rule or production change was authorized.
4. `human_interventions` — 1 question about access after the art selection.
5. `rework_rounds` — 0 external review rounds. Internal visual and
   technical corrections are described above.
6. `verification` — Gate 1 passed, including 324 frontend tests, 24 schema
   checks, 2 builder tests and the measurements above. `NOT_RUN` for the
   backend and contract CI suites on this art card, live or paid runs,
   PR CI, independent Gate 2 and owner acceptance.
7. `open_questions` — Art approval and the semantics of future terrain.
   No production promotion, PR or merge.

## Gate 2 review (Claude Opus, independent reviewer, 2026-12-12)

**Verdict: PASS.** Reviewed `481d778`, a clean merge of VIS-10 (`7c36e53`, Gate 2 PASS,
since merged as #112) into the executor's result `286d94b`; `git diff 2beedf3 286d94b`
equals `git diff 7c36e53 481d778`. The reviewer did not write this work.

| Command (review worktree at `481d778`) | Exit | Result |
| --- | --- | --- |
| `pnpm --dir frontend install --frozen-lockfile` | 0 | |
| `lint` / `typecheck` / `build` | 0 / 0 / 0 | 5 existing warnings in generated files; no kit names or kit GLBs in `dist/` |
| `run test:schema` / `run test` | 0 / 0 | 17 + 3 + 4; 324/324 |
| `python tools/blender/lands/test_build.py -v` | 0 | 2/2 |

- Scope: 47 files, all in the card's allowed list; no production, `render3d/`, backend,
  spec, ADR, lockfile or generated files; other cards unchanged; no other kit GLB changed.
- Additivity, scripted: lands nodes 1,431 → 1,458 with every old node byte-equal; catalogue
  rows 477 → 486 with the first 477 an exact prefix; record SHA-256 matches the GLB; the
  index sum 338,991 equals the record total. All nine new pieces have `_mid`/`_map`
  copies, minimum Y 0, fit in ±0.5 tile and meet plan §3 (fir 1,844/770/60 on the tree line,
  the rest at most 2,816/800/45).
- Deterministic (seeded `noise()`, no `Math.random` or clock reads). The `biomes/stage.ts`
  culling change keeps old bounds for every other board (default rise 0).
- Mutation checks: lowering the trail alpha (`valleyMarks.ts:94`) fails the trail test;
  removing `firspire` from the tree line fails the budget-line test.
- Evidence: 24 WebPs, 2,485,604 bytes, largest 225,592; two viewed and confirmed as real
  captures; the card's numbers match the committed JSON.

Nits (not blocking): the rise-aware culling in `biomes/stage.ts:175-182` has no node test
(only the capture sweep covers it); `kit-lands.test.mjs:497,519,522` uses a bare `477`;
`valleySurface.ts:28` patches the page's own clay material instance at runtime.

**For the owner:** `docs/plans/asset-expansion-plan-v0.1.md` §2 item 6 says this round
makes no relief ("flat first"). VIS-11 shows relief on its dev page only (labelled
non-replay; Watch and the world are unchanged), and its Deviations section does not
name §2 item 6. Relief in the real world is MT-01/MT-02's job, which waits for your
spec sign-off.
