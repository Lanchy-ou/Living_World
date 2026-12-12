# Village kit

Build the complete dev kit with Blender 5.2.5 from the repository root.

```sh
python tools/blender/village/build.py --blender /path/to/blender --out frontend/specimens/clay
```

The build writes `village.glb`, `village.catalogue.json` and `village.record.json`.
The [Blender overview](../README.md#village) covers the buildings, crossings
and market. The kit page loads both generations of town pieces and the
landform kit for the river and its banks. Watch has no dependency on these files.

## Float line

Use `pnpm --dir frontend dev`, open `/kits-village.html` and choose **quay**
or **quay_repeat** from Set. The former puts Hana beside a drying rack and a
pair of joined pier sections. The latter fills 12 × 8 tiles with 24 racks and
24 pier sections in two instance batches. These are decorative street pieces.
The seeded village and its crossing and market sheets do not place them.

- `quay_pier` spans two tiles along X and one across. Place the next section two
  tiles along local X with the same turn. The outside plank edges meet at ±1
  and the rope dips on the far side. The Mid copy has its own grooved panel to
  retain both end profiles after simplification.
- `net_rack` has the same footprint. Its legs sit on the ground. The open
  diamond net becomes a two-sided, weighted curve at Map.

`quay.py` uses the shared town shapes and the clay kit's pigment and contact
bake. Catalogue axes are X right, Y away from the camera and Z up. The GLB
uses Y up. Each piece has one mesh per stop and uses the street limit of
1,500 / 400 / 60 triangles. The record lists the whole kit.

With Vite running on port 5231, Playwright, Pillow and Chrome installed,
capture both sheets and the static board measurements with

```sh
python frontend/tests/kit-village-capture.py --chrome /path/to/chrome --out /path/to/evidence --only quay quay_repeat --measure --quality 60
```

Each day and night sample spans 240 frame intervals at 1600 × 1000, DPR 1.
The script requests a fresh shadow map during the sample. Check the reported
GPU, instance counts, peak triangles and elapsed time in `report.json`.

## Harbour buildings

Choose **harbour** to see the lighthouse, cottage and broken hull together on
the bank with Hana for scale. **harbour_beacon**, **shore_cottage** and
**strand** show them separately. The **lighthouse** and **cottage** sheets
show the new modules. Earlier village, market, crossing and quay layouts
keep their existing placements.

- `harbour_beacon` stacks six modules on a 2 × 2 footprint. Its entrance
  faces −Y. The two painted bands and amber panes have their own Mid geometry
  because collapsing rings loses the pigment changes. On the village sheet the lantern uses
  vertex colour alone. The separate Copper Cove night study adds warm light.
- `shore_cottage` uses a 3 × 2 boarded shell, the barn doorway, town floor,
  chimney and ridge, plus short gables, shuttered windows and blue tile slopes.
  Its ridge runs along X and the doorway faces −Y.
- `beached_hull` is a stationary street prop in a 2 × 1 footprint, with a
  broken rail and the high end toward +X. The board gives it no action.

For the four day and night sheets, use the capture command above with
`--only harbour harbour_beacon shore_cottage strand`.
