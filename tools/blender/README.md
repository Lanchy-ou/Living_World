# Rebuilding clay assets

From the repository root, run `python tools/blender/build.py --blender /path/to/blender` with Blender 5.2.5. It writes `props.glb`, `residents.glb`, `library.glb`, `poses.glb` and `island.glb` to `frontend/public/clay/`. For an independent rebuild, pass `--out DIRECTORY`. `--specimens-out DIRECTORY` (default `frontend/specimens/clay/`) is for the families that only the dev-only kit pages read, the `biomes`, `lands`, `town` and `village` kits of the asset expansion (see [Kits of the asset expansion](#kits-of-the-asset-expansion)); `SPECIMEN_FAMILIES` in `build.py` names them. Each family has a Python entry point accepting `--blender` and `--out`. A normal frontend build uses the checked-in files.

## Smooth clay study

With Blender 5.2.5, `python tools/blender/build.py --blender /path/to/blender --detail hi`
builds the five Watch families and their records in `frontend/specimens/clay/hi/`.
Use `--out DIRECTORY` for a separate high-detail build. Each of the five family
entry points also accepts `--detail hi` with its required `--out`. Omitting the
option still selects the production sculpts. The four landform and town kits
are outside the study and the high-detail command skips them.

Run `pnpm --dir frontend dev` and open `/smooth.html` for paired turntables or
`/smooth.html?view=island` for the recorded island. Only that page loads the
high-detail folder. The [study report](../../docs/tasks/post-p3.5/RQ-02-report.md)
links the crops and measurements.

## Props

The GLB is a specimen library in tile units with Y up. All root origins are at ground contact. Blender bakes seam occlusion into vertex pigments. The renderer supplies the clay stamp and lighting. `props/clay.py` is the sculpting kit and `props/sculpt.py` builds the specimens with it. Every mesh carries a float vertex attribute `_glaze` (0 for matte clay, 1 for wet resin), which the clay material reads for water and glazed fruit.

- `tree_fruit` is one fixed orchard mesh. Its eight child apples (`apple_0` through `apple_7`) are revealed in order 4, 1, 6, 2, 7, 0, 5, 3. The child apples share the mesh of the independent `apple`, which fits the three transforms `pile_slot_0` through `pile_slot_2` under `ground_pile`.
- `spring`, `cave`, and `canteen` are independent models. The cave has its own floor and throat.
- Each scatter specimen has its sculpt at its bare name, a copy for the Mid stop ending in `_mid` and an island-distance copy ending in `_map`. `tree_fruit` has both copies too; `apple`, `cave` and `spring` have a `_map` copy and are drawn in full at Mid. The renderer falls back to the sculpt where a copy is absent. The scatter names are `tree_round_a`, `tree_pine_a`, `tree_pine_b`, `rock_a`, `rock_b`, `rock_c`, `pebble`, `tuft`, `tuft_flower_w`, `tuft_flower_y`, `moss_clump`, `coast_shell`, and `coast_wood`.

## Library

`library.glb` is the asset library of the frozen `starter-v1` content pack: the six deposit kinds, the twelve item archetypes and the three structure archetypes, as clay specimens with the same conventions as the props (tile units, Y up, origins at ground contact, baked seam occlusion, the `_glaze` attribute). `library/build.py` builds it and writes `library.record.json`, which also holds the catalogue: one row per specimen with its pack, archetype or instance kind, state, node, script, triangles per distance copy and licence. `library/catalogue.py` lists the world ids, `library/deposits.py`, `library/items.py` and `library/structures.py` hold the sculpts, and `library/kit.py` adds the shared shapes to `props/clay.py`.

Watch draws the library and the poses only for a replay whose frames carry entity rows (display/0.3 with a pack beyond `compat-v1`, FE-06): it then fetches `library.glb`, `poses.glb` and their records from `frontend/public/clay/`, and any other replay fetches none of them. The development page `frontend/specimens.html` shows every catalogue row (`pnpm --dir frontend dev`, then open `/specimens.html`), and `frontend/tests/library-capture.py` photographs that page into contact sheets.

- The clay bank, the grass patch and the flint scatter have bare ground under them. It has no edge: towards its rim it takes the grass pigment of `frontend/src/render3d/field.ts` (`GRASS` in `library/kit.py`, to be changed together) and slips under the ground. All three stand on grass tiles in `starter-v1`.
- A deposit is `deposit_<kind>_<state>`, with `<state>` one of `full`, `partial` and `empty`. Each has a `_mid` and a `_map` copy. The build refuses a deposit above 6,000 triangles.
- An item is `item_<specimen>` with a `_map` copy; like the apple, it is drawn in full at Mid. `cord` has two specimens, `cord_grass` and `cord_vine`, because a cord takes its material from its fibre. The build refuses an item above 1,500 triangles.
- `item_<specimen>_pile` is an empty with three child transforms, `item_<specimen>_pile_slot_0` through `_slot_2`, for a ground pile of up to three of the item's mesh.
- `item_<specimen>_carry` is an empty holding the transform of the item's mesh under a resident's hand anchor `<asset>-apples-hand`.
- Every catalogue row has a `group`: `deposit`, `item` or `structure`.
- A structure is `structure_<archetype>_<state>` with a `_mid` and a `_map` copy, and its row says in `when` which recorded values show that state. The build refuses a structure above 6,000 triangles.
- `structure_campfire_<state>` has the three words of `fire_state` (`burning`, `embers`, `out`), each also as `<state>_pot` with the one unfired pot a fire can hold. Flames and glow are painted clay with a little glaze: nothing moves and nothing emits light.
- `structure_shelter_site_<stage>` has four stages: `marked` (no contents, `work_done` 0), `stocked` (contents, `work_done` 0), `worked` (`work_done` 1 to 15) and `nearly_done` (16 to 23, of the 24 that finish it). The content pack fixes no bands; these are a proposal recorded in the ART-04 handoff. `stocked` shows the full set of materials whatever the contents are.
- `structure_shelter_built` is four posts and a leaning grass roof, open on every side. It is wider than its tile (about 1.34 tiles from eave to eave), so that a resident, who is a tile long, lies wholly between the posts.
- `structure_shelter_built_sleepers` is an empty with the places where residents lie under the roof: child transforms `structure_shelter_built_sleepers_<count>_slot_<i>` for `<count>` sleepers, one to three, each the middle of a lying body with its turn. One or two lie clear of each other; three overlap in the present lying pose.

## Poses

`poses.glb` holds the five named residents and the neutral figure in the stances of the starter verbs: `gather`, `strike` (which also shows `cut`), `combine`, `build` and `light`. `poses/build.py` builds it and writes `poses.record.json`, whose `figures` rows list each posed figure with its verb, the rules it shows, its anchors, its triangles and the library items the gallery puts in its hands.

- A posed figure is the standing sculpt of `residents/sculpt.py` with its points moved, not a new sculpt. The residents sculpt tags every point with its body part; `poses/rig.py` reads the joints from the standing figure and holds the joint angles of each stance in `POSES`. A point turns about the joints of its part by a share that rises smoothly across the joint, and the bent figure is finished as the standing one is, so its contact shading is baked in the pose. To change a stance, change its angles; every figure gets it.
- The head does not bend. Each figure has one head mesh, one face decal and (Ryan) one mass of curls, cut from the standing figure, and its five stances show those same meshes under their own transforms. The record's `triangles` counts each stored mesh once (219,848); a row's `triangles` counts what that figure draws, head included, against the 15,000-triangle resident budget.
- `residents.glb` does not change when the poses do: `residents/build.py` and `poses/build.py` run the same sculpt, and the standing build adds no rings and moves no point.
- `python tools/blender/poses/build.py --blender <executable> --out <directory> --only ella` builds a subset for a quick look. The committed file holds all six figures.
- The node contract of a posed figure is in `residents/README.md`.
- Like the library, the poses are fetched only for a replay with entity rows: Watch then shows a resident in the stance of its active verb (display-envelope-v0.3 §6). The specimen gallery shows every stance (sets `poses_<figure>`).

## Island scatter

`island.glb` is the scatter Watch draws on the island (FE-07): the temperate pieces of the landform kit (`biomes`, ART-05) that the island uses, built again by the kit's own sculpts into a production file. `tools/blender/island/` imports the kit's modules read-only and changes none of them. Watch loads `island.glb` beside `props.glb`, which keeps the landmarks, the fruit trees and the ground items, and places its pieces by a seeded hash of the map alone (`islandScatter` in `frontend/src/render3d/field.ts`). `tools/blender/island/README.md` lists the pieces and the build.

## Kits of the asset expansion

Four kits are dev-only: the landform kits `biomes` (ART-05, round 1: temperate and snow) and `lands` (ART-08, round 2: desert and wetland), and the town kits `town` (ART-06 and ART-07, round 1) and `village` (ART-09, round 2: bridges, workshops and a market). They are libraries, not scenes. No production module reads their files, and Watch loads none of them; the island's scatter comes from `island.glb` (see [Island scatter](#island-scatter)), and the world has no buildings, so no town piece reaches Watch. A kit's piece reaches Watch only through a production file built from the kit's sculpts for that purpose, after the owner agrees (asset-expansion-plan-v0.1 §2 item 5). Their files are in `frontend/specimens/clay/`, outside `frontend/public/`, so the production build does not copy them. Each kit has its own development page at the frontend root (not linked from `index.html` nor listed in `vite.config.ts`), and only module folders under `frontend/src/kits/` read its files; a page names the files folder in its `data-files` attribute, so no module under `frontend/src/` names `specimens`. A test per kit checks all this. The generated large map demo `frontend/maps.html` (MAP-01, module folder `frontend/src/kits/map/`) builds a 256 x 256 map from `biomes` and `town`. Open a page with `pnpm --dir frontend dev`. Which scene task places town pieces in the world is not decided yet (ART-06 open question 2).

All four kits follow the props conventions (tile units, Y up, origins at ground contact, one material, vertex pigment and `_glaze`). Every piece has its sculpt at its node name and copies for the Mid and Map stops ending in `_mid` and `_map`, and is drawn as instances of its mesh. Each build writes a `*.record.json` with the five standard fields only and puts the kit's rows in its `*.catalogue.json`. It refuses a piece above the budget of asset-expansion-plan-v0.1 §3.

### Biomes

`python tools/blender/biomes/build.py --blender <executable> --out frontend/specimens/clay` writes `biomes.glb`, `biomes.record.json` and `biomes.catalogue.json`. The kit holds ground covers for temperate land and land under snow, the edge pieces between pairs of covers on the dual grid (a ground piece is centred on a tile corner and takes the covers of the four tiles that meet there), and the scatter that stands on them. `tools/blender/biomes/README.md` describes its files, the dual grid and the rule a viewer needs to pick and turn an edge piece.

The kit page is `frontend/kits-biomes.html` (module folder `frontend/src/kits/biomes/`, queries `view`, `landform`, `stop`, `hour`, `seed`, `at`, `bare`); its `stress` view fills a 256 x 256 field to check the budgets. `frontend/tests/kit-biomes.test.mjs` checks the kit and `frontend/tests/kit-biomes-capture.py` photographs the page into sheets.

### Lands

`python tools/blender/lands/build.py --blender <executable> --out frontend/specimens/clay` writes `lands.glb`, `lands.record.json` and `lands.catalogue.json`. The kit holds the ground covers of the desert and the wetland, the edges between them and to the land of `biomes`, and their scatter, on the dual grid and conventions of `biomes`, whose modules it loads read-only. `tools/blender/lands/README.md` describes its files and covers.

The kit page is `frontend/kits-lands.html` (module folder `frontend/src/kits/lands/`, which builds on the `biomes` page's layout and stage); it loads `biomes.glb` too, for the edges between the two kits. `frontend/tests/kit-lands.test.mjs` checks the kit and `frontend/tests/kit-lands-capture.py` photographs the page into sheets.

### Town

`python tools/blender/town/build.py --blender <executable> --out frontend/specimens/clay` writes `town.glb`, `town.record.json` and `town.catalogue.json`. The kit holds a pre-industrial small town: wall, roof and house-part modules on the tile grid, houses assembled from those modules and nothing else, and street pieces.

- `catalogue.py` holds the measures (a storey of 1.5 tiles, a doorway 0.62 x 1.3125, 45-degree roofs), the budgets and every piece; `walls.py`, `roofs.py`, `parts.py` and `street.py` hold the sculpts and their far forms for the Map copies; `houses.py` turns a house's entry into module placements and doorways with a seeded generator; `sculpt.py` is the Blender entry and `build.py` the host entry.
- A catalogue row says where a module stands (`stands`: `edge`, `corner`, `end`, `plate`, `roof`, `door` or `tile`) and carries `height`, `opening` or `mount` where a scene needs them. A house row carries its `modules` as `[node, x, y, z, turn]` and its `doors`; a placement maps to three.js as `position (x, z, -y)` and `rotation.y = turn` degrees.
- Roofs close over the footprints 2 x 2, 3 x 2, 4 x 2, 3 x 3 and 4 x 3, gabled or hipped, in thatch or tile. A hipped ridge has no tile over a square, `roof_<r>_ridge_single` over one tile (ART-07), and `roof_<r>_ridge_end` at each end of a longer ridge.

The kit page is `frontend/kits-town.html` (module folder `frontend/src/kits/town/`, queries `set`, `level`, `hour`, `height`, `piece`, `at`, `bare`); `assembly.ts` holds the same roof rule as `houses.py`, and `street.ts` lays out a seeded street scene. `frontend/tests/kit-town.test.mjs` checks the kit, including rays through placed modules for gaps, and `frontend/tests/kit-town-capture.py` photographs the page into sheets.

### Village

`python tools/blender/village/build.py --blender <executable> --out frontend/specimens/clay` writes `village.glb`, `village.record.json` and `village.catalogue.json`. The kit is round 2 of the same pre-industrial town: crossings (a timber footbridge and a stone arch bridge of one to three water tiles, and a ford), workshops (smithy, carpenter's shed, watermill, barn), an inn and a market. It imports the town kit read-only and reuses its modules and roof rule; new modules only where a building needs them.

- `village_catalogue.py` holds the measures, budgets and every row; it reads the landform kit's catalogue for the water and bank levels. `buildings.py` turns a building's entry into module placements, doorways and a yard, and a bridge's span into its placements, walking line and clear width. `crossings.py`, `trades.py`, `works.py` and `market.py` hold the sculpts and their far forms; `sculpt.py` is the Blender entry and `build.py` the host entry.
- A row has the town kit's shape plus `budget`; a crossing row also has `span`, `deck` and `width`, and a building row `yard` (and `river`) where it has a yard.

The kit page is `frontend/kits-village.html` (module folder `frontend/src/kits/village/`, queries `set`, `level`, `hour`, `height`, `piece`, `at`, `seed`, `bare`); it lays the landform kit's grass, bank and river covers under the pieces and shows a seeded 16 x 12 village. `frontend/tests/kit-village.test.mjs` checks the kit and `frontend/tests/kit-village-capture.py` photographs the page into sheets.
