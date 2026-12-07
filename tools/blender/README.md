# Rebuilding clay assets

From the repository root, run `python tools/blender/build.py --blender /path/to/blender` with Blender 5.2.5. Pass `--out DIRECTORY` for an independent rebuild. Each family has a Python entry point accepting those two options. A normal frontend build uses the checked-in files.

## Props

The GLB is a specimen library in tile units with Y up. All root origins are at ground contact. Blender bakes seam occlusion into vertex pigments. The renderer supplies the clay stamp and lighting. `props/clay.py` is the sculpting kit and `props/sculpt.py` builds the specimens with it. Every mesh carries a float vertex attribute `_glaze` (0 for matte clay, 1 for wet resin), which the clay material reads for water and glazed fruit.

- `tree_fruit` is one fixed orchard mesh. Its eight child apples (`apple_0` through `apple_7`) are revealed in order 4, 1, 6, 2, 7, 0, 5, 3. The child apples share the mesh of the independent `apple`, which fits the three transforms `pile_slot_0` through `pile_slot_2` under `ground_pile`.
- `spring`, `cave`, and `canteen` are independent models. The cave has its own floor and throat.
- Each scatter specimen has its sculpt at its bare name, a copy for the Mid stop ending in `_mid` and an island-distance copy ending in `_map`. `tree_fruit` has both copies too; `apple`, `cave` and `spring` have a `_map` copy and are drawn in full at Mid. The renderer falls back to the sculpt where a copy is absent. The scatter names are `tree_round_a`, `tree_pine_a`, `tree_pine_b`, `rock_a`, `rock_b`, `rock_c`, `pebble`, `tuft`, `tuft_flower_w`, `tuft_flower_y`, `moss_clump`, `coast_shell`, and `coast_wood`.
