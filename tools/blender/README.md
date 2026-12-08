# Rebuilding clay assets

From the repository root, run `python tools/blender/build.py --blender /path/to/blender` with Blender 5.2.5. Pass `--out DIRECTORY` for an independent rebuild. Each family has a Python entry point accepting those two options. A normal frontend build uses the checked-in files.

## Props

The GLB is a specimen library in tile units with Y up. All root origins are at ground contact. Blender bakes seam occlusion into vertex pigments. The renderer supplies the clay stamp and lighting. `props/clay.py` is the sculpting kit and `props/sculpt.py` builds the specimens with it. Every mesh carries a float vertex attribute `_glaze` (0 for matte clay, 1 for wet resin), which the clay material reads for water and glazed fruit.

- `tree_fruit` is one fixed orchard mesh. Its eight child apples (`apple_0` through `apple_7`) are revealed in order 4, 1, 6, 2, 7, 0, 5, 3. The child apples share the mesh of the independent `apple`, which fits the three transforms `pile_slot_0` through `pile_slot_2` under `ground_pile`.
- `spring`, `cave`, and `canteen` are independent models. The cave has its own floor and throat.
- Each scatter specimen has its sculpt at its bare name, a copy for the Mid stop ending in `_mid` and an island-distance copy ending in `_map`. `tree_fruit` has both copies too; `apple`, `cave` and `spring` have a `_map` copy and are drawn in full at Mid. The renderer falls back to the sculpt where a copy is absent. The scatter names are `tree_round_a`, `tree_pine_a`, `tree_pine_b`, `rock_a`, `rock_b`, `rock_c`, `pebble`, `tuft`, `tuft_flower_w`, `tuft_flower_y`, `moss_clump`, `coast_shell`, and `coast_wood`.

## Library

`library.glb` is the asset library of the frozen `starter-v1` content pack: the six deposit kinds and the twelve item archetypes, as clay specimens with the same conventions as the props (tile units, Y up, origins at ground contact, baked seam occlusion, the `_glaze` attribute). `library/build.py` builds it and writes `library.record.json`, which also holds the catalogue: one row per specimen with its pack, archetype or instance kind, state, node, script, triangles per distance copy and licence. `library/catalogue.py` lists the world ids, `library/deposits.py` and `library/items.py` hold the sculpts, and `library/kit.py` adds the shared shapes to `props/clay.py`.

The library is not the scene. No production module reads `library.glb`; only the development page `frontend/specimens.html` shows it (`pnpm --dir frontend dev`, then open `/specimens.html`). `frontend/tests/library-capture.py` photographs that page into contact sheets.

- The clay bank, the grass patch and the flint scatter have bare ground under them. It has no edge: towards its rim it takes the grass pigment of `frontend/src/render3d/field.ts` (`GRASS` in `library/kit.py`, to be changed together) and slips under the ground. All three stand on grass tiles in `starter-v1`.
- A deposit is `deposit_<kind>_<state>`, with `<state>` one of `full`, `partial` and `empty`. Each has a `_mid` and a `_map` copy. The build refuses a deposit above 6,000 triangles.
- An item is `item_<specimen>` with a `_map` copy; like the apple, it is drawn in full at Mid. `cord` has two specimens, `cord_grass` and `cord_vine`, because a cord takes its material from its fibre. The build refuses an item above 1,500 triangles.
- `item_<specimen>_pile` is an empty with three child transforms, `item_<specimen>_pile_slot_0` through `_slot_2`, for a ground pile of up to three of the item's mesh.
- `item_<specimen>_carry` is an empty holding the transform of the item's mesh under a resident's hand anchor `<asset>-apples-hand`.
