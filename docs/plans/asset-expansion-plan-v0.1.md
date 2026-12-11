# Asset expansion plan v0.1 (large maps and towns)

Status: accepted by the owner on 2026-12-09 ("Go as proposed"). Proposed by Claude Code the
same day after a discussion with the owner. It extends the
[asset library plan](asset-library-plan-v0.1.md); every rule in its §2 still holds. Nothing
here changes a frozen spec, the world engine or the Watch scene.

Progress (2026-12-11): round 1 is merged, ART-06 (#96) and ART-05 (#97), both signed at
Gate 3 on 2026-12-09. On 2026-12-10 the owner opened the later rounds of §4 and brought the
kits into use. Merged since: ART-07 (#99, town kit follow-ups), MAP-01 (#101, a dev-only
generated map), FE-07 (#102, Watch's island scatter from the landform kit, with the §2
item 5 amendment), ART-09 (#103, town kit round 2) and ART-08 (#104, landform kit round 2).
Open: the open questions the cards leave, for example which scene task places town pieces (ART-06) and crossings in the map
generator (ART-09). See the [post-P3.5 card index](../tasks/post-p3.5/README.md).

## 1. Direction (owner, 2026-12-09)

The island is a demo. Later worlds are large maps: generated maps with many landforms, maps
built around a theme, and small towns. The owner wants the asset library built ahead of
that work, while there is capacity to spend.

We take the idea of large generated maps with varied landforms, not the look of any
existing game. Everything stays in the project's own clay style (ART-02).

## 2. What this means for assets

1. **Kits, not single pieces.** A generated map is assembled from kits. A landform kit has
   ground covers, the edges between covers, and scatter (trees, bushes, rocks, plants) in
   several variants each. A town kit has building modules (walls, corners, doors, windows,
   roofs) that assemble into many houses, plus street pieces.
2. **Every piece has a far version and can be repeated many times.** The island's whole
   scene budget is 400,000 triangles. A large map can show thousands of trees at once, so
   each piece ships Close, Mid and Map (far) meshes, and identical pieces share one mesh and
   material so a viewer can draw them as instances.
3. **Pieces fit the tile grid.** One tile is one unit, as in the present viewer. A
   building's footprint is a whole number of tiles. A doorway admits a resident (residents
   are built to height 1.0).
4. **Rule-free things now, rule-bound things later.** Ground, plants, rocks, buildings and
   street pieces look the same whatever rules arrive, so they are built now as library
   assets. Animals, weather and boats move and act on residents; they stay Tier C sketches
   until their rules exist.
5. **Library is not scene.** Kits are seen only on dev-only kit pages, as the specimen
   gallery is. Nothing here adds terrain symbols to the map legend or changes
   the map. Watch draws a kit's piece only through a production file built from the kit's
   sculpts for that purpose, after the owner agrees. The first such use is FE-07: the
   temperate scatter of the landform kit, built into `frontend/public/clay/island.glb` by
   `tools/blender/island/`, with the kit's clays of sand, grass and forest floor in the
   island's ground. Fallen logs are not used, because on the island they could be read as
   deadwood, a resource. The town kit and the snow landform stay off Watch: the world has
   no buildings and no snow, and Watch must not show facts that do not exist. The kit
   pages and their files stay dev-only. Any other use of a kit in a world is a later world
   and spec change that needs the owner.
6. **Flat first.** The world is a flat tile grid. Height (hills, cliffs, terraces) is a
   world and frontend-design change; this round makes no relief.

## 3. Starting budgets (to be checked by the stress page)

| Piece | Close | Mid | Map |
| --- | --- | --- | --- |
| Scatter (tree, bush, rock, plant) | ≤ 3,000 | ≤ 800 | ≤ 45; a tree ≤ 70; the bare winter tree ≤ 110 |
| Ground swatch or edge piece, per tile | ≤ 400 | ≤ 120 | ≤ 24 |
| Building module (wall, roof, door) | ≤ 1,500 | ≤ 400 | ≤ 60 |
| Assembled house (2×2 to 4×3 tiles) | ≤ 12,000 | ≤ 3,000 | ≤ 400 |
| Street piece | ≤ 1,500 | ≤ 400 | ≤ 60 |

ART-05 builds a stress page that fills a 256 × 256 tile field with the kit at the plan's
densities and reports triangles drawn and frame time per camera stop. If a stop cannot
hold, the task proposes new numbers; the owner decides.

**Scatter at Map (owner's decision, 2026-12-09).** The starting budget was ≤ 150. The ART-05
stress page showed that scatter, not ground, fills the Map stop: with trees at 150 a forest
view drew 759,042 triangles against the island budget of 400,000. The owner accepted the
task's proposal: at Map a tree keeps about 70 triangles, other scatter 45, and the bare
winter tree, whose thin boughs break apart with fewer, 110. The kit's build and its test
check these limits.

## 4. Tasks

| Task | Scope | Executor |
| --- | --- | --- |
| ART-05 | Landform kit round 1: temperate (grassland, forest, river and sea edges, rocks) and snow, scatter variants, and the stress page | Claude Code, Fable 5.2 |
| ART-06 | Town kit round 1: pre-industrial small town (timber frame, stone walls, thatch and tile roofs), modules, 3 to 4 assembled houses, street pieces | Claude Code, Fable 5.2 |

The two own disjoint files (§5) and run at the same time. Each passes Gate 1 and Gate 2;
the owner signs each kit's look at Gate 3. Later rounds (more landforms, desert, wetland,
markets, workshops, interiors, a town's residents) wait for the owner after round 1.

## 5. Files

Both families are registered as specimen families in `tools/blender/build.py`, so their
files go to `frontend/specimens/clay/` and the production build never copies them.

| | ART-05 | ART-06 |
| --- | --- | --- |
| Blender scripts | `tools/blender/biomes/**` | `tools/blender/town/**` |
| Files | `frontend/specimens/clay/biomes.{glb,record.json,catalogue.json}` | `frontend/specimens/clay/town.{glb,record.json,catalogue.json}` |
| Kit page | `frontend/kits-biomes.html`, `frontend/src/kits/biomes/**` | `frontend/kits-town.html`, `frontend/src/kits/town/**` |
| Tests | `frontend/tests/kit-biomes.test.mjs` | `frontend/tests/kit-town.test.mjs` |

A `*.record.json` keeps the five standard fields only, so `asset-record.test.mjs` covers it
without change; the kit's rows go in its `*.catalogue.json`. Kit pages may import the
existing clay material, lighting and stage code read-only. No task edits `frontend/src/render*`,
`frontend/src/specimens/**`, the library, poses, props or residents.

## 6. Owner decisions (2026-12-09)

1. The direction in §1 and the rules in §2: accepted.
2. Two kits in parallel now: accepted.
3. Town era: pre-industrial small town, as proposed.
4. Contrasting landform: snow. The owner left the choice between snow and desert open;
   Claude chose snow because the island already has sand and coast, so snow tests the kit
   against the most different palette. The owner may swap it before ART-05's Gate 3.

FE-07 amendment signed by the owner on 2026-12-10 (§2 item 5).
