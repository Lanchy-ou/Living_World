# Rebuilding clay assets

From the repository root, run `python tools/blender/build.py --blender /path/to/blender` with Blender 5.2.5. It writes `props.glb`, `residents.glb`, `library.glb` and `poses.glb` to `frontend/public/clay/`. For an independent rebuild, pass `--out DIRECTORY`. `--specimens-out DIRECTORY` (default `frontend/specimens/clay/`) is for the families that only the specimen gallery reads, the `biomes` and `town` of the asset expansion; no such family is built yet. Each family has a Python entry point accepting `--blender` and `--out`. A normal frontend build uses the checked-in files.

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
