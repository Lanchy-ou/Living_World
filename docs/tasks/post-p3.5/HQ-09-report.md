# HQ-09 · The square, the crossings and the Craft island

[Task](HQ-09.md) · [Inventory and shared parts](HQ-05-report.md) · [First rollout](HQ-07-report.md) · [Lot-by-lot evidence](#static-ledger) · [Watch counters](#watch-counters)

The village now has all nine buildings at three authored stops. The town
street has all four. The recorded 64 × 64 island uses a different set of
structures. It gets the exact fire or shelter stage in the recording,
including both together when they coexist.

[![River village after both building batches, original on the left](evidence/HQ-09/village-mid-day.webp)](evidence/HQ-09/village-mid-day.webp)

## Whole island

On the 127 frozen Craft ticks **no normal stop exceeded 400,000 triangles**.
The highest refresh at a recorded work area cost 361,151 at Mid.
A separate Mid survey of the entire island reached 380,183 on panel (2, 2).
This is static geometry evidence. [§3.3](../../spec/frontend-design-v0.2.md)
also requires playback at 16 recorded ticks per second. That remains untested here.

| Matched Watch frames | Island / Map | Whole island at Mid | Native Mid |
|---|---|---|---|
| Tick 79 · fire in daylight | [Map](evidence/HQ-09/island-79-island.webp) | [4 × 4 mosaic](evidence/HQ-09/island-79-mosaic.webp) | [Fire](evidence/HQ-09/island-79-mid.webp) |
| Tick 126 · shelter at night | [Map](evidence/HQ-09/island-126-island.webp) | [4 × 4 mosaic](evidence/HQ-09/island-126-mosaic.webp) | [Shelter](evidence/HQ-09/island-126-mid.webp) |

[![The shelter by night, with the same residents and terrain on both sides](evidence/HQ-09/island-126-mid.webp)](evidence/HQ-09/island-126-mid.webp)

On the [Close strip](evidence/HQ-09/island-work.webp), follow the materials
from a marked site beside the embers to a stocked site, four posts, lower
courses and the finished cover. The `stocked` sculpt shows representative
supplies as in the current library. The presence of contents selects that
state. Quantities and unseen contents are never inferred from the drawing.
A pot is never selected. The recording removes the fire after the embers,
so the [cold hearth](evidence/HQ-09/structure_campfire_out.webp) appears on
the studio board only.

The [island page](../../../frontend/specimens/quality/hq09/island.ts)
validates the bundled display, loads it through ReplayStore, and opens the
normal Watch stage. Each matched pair uses its real visible mesh transforms,
point lights, scatter masking, terrain, residents and shadows. Only the
matching structure meshes are hidden for the new side. Neither the stage
implementation nor the replay is edited. The canvas omits shell and DOM
badges. At tick 0 there is nothing to replace.

- Iris Xe, Chrome, 1,600 × 1,000, DPR 1, paused and reduced motion. All 55
  off → dressed → off controls restored the exact original RGB and draw
  counts. In the two mosaics, the only raw panel with a changed pixel
  was (2, 2), which contains the work site. The in-page study also asserts that the reported Watch scene
  state stays unchanged. Each control is checked before WebP encoding.
- Full Mid uses 16 adjacent 15-tile-high cameras per tick. Their centres
  span the camera plane without clamping the outer sea panels back to shore.
  The joined image is cropped to the Island extent (49.792 tiles vertically)
  and reduced once. Read costs per panel in the final tables.
- The two **Wide** rows ask what a single frame covering that extent would
  cost if every object used Mid. Both sides already exceed the production
  ceiling in this diagnostic view. Keep normal Island LOD for a single
  full-frame overview. No production stop or spec change is required.

## Town and river details

The [town street](evidence/HQ-09/street-mid-day.webp) shows the four
plans together. The shop still opens on the east side at (1, −0.5), facing
90°. Look for the two ranks of jars, shallow striped shade, the cottage's
stone sill and bank of pots, the townhouse gallery and the workshop's
open lean-to. The last projection retains the catalogue's (2, 0.5, 0, 90°)
seat beyond the main 4 × 3 wall plan. Measured eaves reach x = 3.1352.
The townhouse threshold stays at height 0.06.

[![Town and square at dusk, original beside HQ-09](evidence/HQ-09/street-mid-dusk.webp)](evidence/HQ-09/street-mid-dusk.webp)

In the market, a well with a winch and bucket, the cross, drinking trough,
notice board and both stall designs keep their original poses. The eight
stripes now have individual scallops. The awnings leave the produce visible.
The honey stripe and the red stripe identify the two stalls at Mid.

Both bridge families cover all three spans. Tied pickets and repeated
masonry arches are linked parts. The bank ramps follow the original deck
knots. The walking surface is continuous beneath the timber seams and the
paving joints. [The deck audit](../../../tools/blender/quality/hq09/audit.py)
intersects the exported geometry along three traces per bridge at every stop.

- 10,044 probes. No missing surface. All knot heights agree to 0.000001 tile.
  The recessed bed reaches 0.015 below the design surface on timber and 0.012
  below it on stone. The resident's three possible stances on the two-span
  stone bridge all land at 0.44. Short nosings keep the changes of slope flush.
- Widths remain 0.74 and 0.78 tiles clear respectively. The studio floor
  and scale reference sit 0.095 lower in bridge studies to expose the arches.
  All board, resident, bank and bridge placements remain untouched.
- All six empty sleeper nodes, including float rotations and omitted zero
  translations, match `library.glb` at each stop. The place is anchored at
  one tile. The shelter extends over that tile as in
  [the source](../../../tools/blender/library/structures.py). The posts stand
  at ±0.6 across, with heights 1.0 and 0.6. Its four open sides stay clear.
  The nearly complete shelter and the finished one share the rear two
  courses. Bright coals use a separate emission setting from house windows.

## Selection and budgets

Each of 24 lots fits the kit's 60,000 / 8,000 / 700 triangle allowances and
at most three unique primitives. A byte-for-byte second build reproduced
the 72 GLBs (22,436,112 bytes), two manifests and all six shared sheets. No new sheets are
needed. At most 3,932,152 RGBA8 bytes cover both textured stops, including
all mips. Map uses vertex colour alone. The seeded variation in HQ-05
applies to these lots. Construction stages keep the same post positions,
warm grass and branch layout.

C95 and luma spread are measured on the masked daylight Close subject.
The pilot scene envelope is 145 and 65.2 codes. The finished batch peaks
at 136 on the flame and 62.4 on the produce stall. The red stall's spread
fell from 66.6 to 61.9 and the produce stall's from 70.0 to 62.4 after
reducing contrast on the cloth. Values below compare with the legacy
assets, measured again in this rig.

| Development board | All Map | All Mid | All Close stress |
|---|---:|---:|---:|
| Copper Cove, same as HQ-07 | 85,894 | 261,502 | 637,474 |
| Village, all 9 houses, 5 market pieces and 2 crossings | 167,814 | 342,124 | 974,832 |
| Street, 4 houses, well and 2 stalls | 162,986 | 291,654 | 661,780 |

Totals include the colour and sun passes, residents and ground at the
locked HQ camera. The 12 studies putting the selected lot at Close with
Mid neighbours peak at **299,381** for the townhouse. Keep the forced Close
boards for inspecting joinery. Use a selective detail policy for dense scenes.
The 48-site cyclic grid reduces Close and Mid calls from 341 to 71 with
the same triangles. Reuse helps submission cost, while changing distance
detail controls triangle count. HQ-08 owns all timing.

## Paired boards

Each image reads original left, cumulative HQ-05 + HQ-07 + HQ-09 right.
The static ledger below links every subject at all three stops and lights.
The 58 WebPs total 16,134,898 bytes under the overnight 20 MB allowance.

| Board · stop | Day | Dusk | Night |
|---|---|---|---|
| Cove · close | [day](evidence/HQ-09/cove-close-day.webp) | [dusk](evidence/HQ-09/cove-close-dusk.webp) | [night](evidence/HQ-09/cove-close-night.webp) |
| Cove · mid | [day](evidence/HQ-09/cove-mid-day.webp) | [dusk](evidence/HQ-09/cove-mid-dusk.webp) | [night](evidence/HQ-09/cove-mid-night.webp) |
| Cove · map | [day](evidence/HQ-09/cove-map-day.webp) | [dusk](evidence/HQ-09/cove-map-dusk.webp) | [night](evidence/HQ-09/cove-map-night.webp) |
| Village · close | [day](evidence/HQ-09/village-close-day.webp) | [dusk](evidence/HQ-09/village-close-dusk.webp) | [night](evidence/HQ-09/village-close-night.webp) |
| Village · mid | [day](evidence/HQ-09/village-mid-day.webp) | [dusk](evidence/HQ-09/village-mid-dusk.webp) | [night](evidence/HQ-09/village-mid-night.webp) |
| Village · map | [day](evidence/HQ-09/village-map-day.webp) | [dusk](evidence/HQ-09/village-map-dusk.webp) | [night](evidence/HQ-09/village-map-night.webp) |
| Street · close | [day](evidence/HQ-09/street-close-day.webp) | [dusk](evidence/HQ-09/street-close-dusk.webp) | [night](evidence/HQ-09/street-close-night.webp) |
| Street · mid | [day](evidence/HQ-09/street-mid-day.webp) | [dusk](evidence/HQ-09/street-mid-dusk.webp) | [night](evidence/HQ-09/street-mid-night.webp) |
| Street · map | [day](evidence/HQ-09/street-map-day.webp) | [dusk](evidence/HQ-09/street-map-dusk.webp) | [night](evidence/HQ-09/street-map-night.webp) |

## Reproduce

Run from the repository root after the locked frontend setup. The paths below use POSIX
shell notation. Set `R` to a new scratch directory. In this run it was
`F:\li-tmp\hq\hq09`. Blender 5.2.5 LTS (5f2fd03c4701), Node 24.15.0,
pnpm 10.34.9, Python 3.13.5, NumPy 2.3.5, Pillow 12.0 and the installed Playwright
Chrome channel were used. The server binds loopback with Vite env files disabled.
No animation loop, lens, elapsed-frame query or GPU timer runs in this fixture.

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq09/build.py -- --out "$R/a" --scratch "$R/first"
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq09/build.py -- --out "$R/b" --scratch "$R/second"
python -B tools/blender/quality/hq05/check.py frontend/specimens/quality/hq09/ "$R/a"
python -B tools/blender/quality/hq05/check.py "$R/a" "$R/b"
python -B tools/blender/quality/hq05/capture.py --out "$R/verified" --kits hq05 hq07 hq09 --boards cove village street --grid --focus village/house_shop village/house_cottage village/house_townhouse street/house_workshop village/crossing_stone_s2 village/crossing_timber_s2 village/market_cross village/stall_produce village/trough village/notice_board street/stall street/well
python -B tools/blender/quality/hq05/ledger.py --input "$R/verified" --kit hq09 --out "$R/verified-ledger.md"
python -B tools/blender/quality/hq05/plates.py --input "$R/verified" --kit hq09 --out docs/tasks/post-p3.5/evidence/HQ-09 --boards cove village street --quality 90
python -B tools/blender/quality/hq09/audit.py
python -B tools/blender/quality/hq09/island.py --kit hq09 --out "$R/watch"
python -B tools/blender/quality/hq09/sweep.py --kit hq09 --out "$R/watch"
python -B tools/blender/quality/hq09/proof.py --input "$R/watch" --out docs/tasks/post-p3.5/evidence/HQ-09 --table "$R/watch-ledger.md" --quality 87
pnpm --dir frontend exec tsc --ignoreConfig --noEmit --allowImportingTsExtensions --moduleResolution bundler --module esnext --target es2022 --strict --skipLibCheck --types vite/client specimens/quality/hq05/street.ts specimens/quality/hq07/fixture.ts specimens/quality/hq09/fixture.ts specimens/quality/hq09/island.ts
```

For a live A/B inspection, serve the frontend locally and open
`/specimens/quality/hq05/street.html?kits=hq05,hq07,hq09&board=cove&lod=mid&light=day`.
Space switches sides. Change `board` to `village`, `street` or `studio` (add
`&subject=house_shop` for the studio). Add `&original` to start on the
old art. The HQ-00 picker also discovers the batch's first lot by its manifest.
Full-kit loads use `kit.json`. No production component imports this reader.

For the recorded pairs use
`/specimens/quality/hq09/island.html?tick=79&level=Mid`. Use Island,
Mid or Close. Space toggles the replacement with the same paused state.
The replay files stay under `frontend/public/` unmodified.

## Static sweep of Craft

Every endpoint in the scripted display, with the sun map refreshed. The camera resets to the
island centre, then targets the recorded work site, or the fire when no shelter stands.
The same pose is used on both sides. Each row gives the peak on that side.

| Stop | Art | Ticks | Peak tick | C triangles | S triangles | Peak combined | Calls C + S at peak | Above 400k |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Island | original | 127 | 104 | 186,841 | 99,865 | 286,706 | 84 + 73 | 0 |
| Island | hq09 | 127 | 104 | 186,435 | 99,459 | 285,894 | 84 + 73 | 0 |
| Mid | original | 127 | 104 | 261,821 | 102,046 | 363,867 | 62 + 67 | 0 |
| Mid | hq09 | 127 | 118 | 260,463 | 100,688 | 361,151 | 61 + 66 | 0 |
| Close | original | 127 | 104 | 186,744 | 89,591 | 276,335 | 46 + 43 | 0 |
| Close | hq09 | 127 | 118 | 190,504 | 93,351 | 283,855 | 45 + 42 | 0 |

## Watch counters

Adapter — ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x000046A6) Direct3D11 vs_5_0 ps_5_0, D3D11).
C denotes the colour draw with a cached shadow. S is the extra work on a forced shadow refresh.
The bytes column covers visible-scene textures, including private clay and ground stamps, water RG8,
resident maps and the dressing. It excludes render targets, driver allocation and shadow storage.
The GLB column counts only additional selected art. Baseline Watch files remain loaded in the test page.

Common GLBs, in bytes — island 1,237,348, props 1,336,536, residents 1,879,080, library 4,128,944, poses 5,561,216. Total 14,143,124.

| Tick · view | Art | C triangles | S triangles | C + S | C + S calls | Texture bytes | Kit GLB bytes | Changed px |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Island | original | 179,455 | 92,479 | 271,934 | 64 + 53 | 14,813,816 | 0 | — |
| 0 · Island | hq09 | 179,455 | 92,479 | 271,934 | 64 + 53 | 14,813,816 | 0 | 0 |
| 0 · Mid | original | 188,982 | 79,104 | 268,086 | 36 + 44 | 14,813,816 | 0 | — |
| 0 · Mid | hq09 | 188,982 | 79,104 | 268,086 | 36 + 44 | 14,813,816 | 0 | 0 |
| 0 · Close | original | 122,776 | 54,340 | 177,116 | 12 + 24 | 14,813,816 | 0 | — |
| 0 · Close | hq09 | 122,776 | 54,340 | 177,116 | 12 + 24 | 14,813,816 | 0 | 0 |
| 79 · Island | original | 182,287 | 95,311 | 277,598 | 79 + 68 | 14,813,816 | 0 | — |
| 79 · Island | hq09 | 182,201 | 95,225 | 277,426 | 80 + 69 | 14,813,816 | 15,332 | 178 |
| 79 · Mid | original | 252,220 | 97,101 | 349,321 | 58 + 62 | 14,813,816 | 0 | — |
| 79 · Mid | hq09 | 252,190 | 97,071 | 349,261 | 59 + 63 | 15,600,244 | 102,792 | 1,474 |
| 79 · Close | original | 183,112 | 84,186 | 267,298 | 41 + 36 | 14,813,816 | 0 | — |
| 79 · Close | hq09 | 183,988 | 85,062 | 269,050 | 42 + 37 | 17,959,540 | 255,472 | 7,784 |
| 93 · Island | original | 182,425 | 95,449 | 277,874 | 82 + 71 | 14,813,816 | 0 | — |
| 93 · Island | hq09 | 182,399 | 95,423 | 277,822 | 83 + 72 | 14,813,816 | 24,980 | 333 |
| 93 · Mid | original | 259,427 | 99,258 | 358,685 | 61 + 65 | 14,813,816 | 0 | — |
| 93 · Mid | hq09 | 259,327 | 99,158 | 358,485 | 62 + 66 | 15,600,244 | 130,056 | 2,316 |
| 93 · Close | original | 182,810 | 85,657 | 268,467 | 45 + 42 | 14,813,816 | 0 | — |
| 93 · Close | hq09 | 183,494 | 86,341 | 269,835 | 46 + 43 | 17,959,540 | 300,228 | 10,717 |
| 95 · Island | original | 182,683 | 95,707 | 278,390 | 79 + 68 | 14,813,816 | 0 | — |
| 95 · Island | hq09 | 182,203 | 95,227 | 277,430 | 80 + 69 | 14,813,816 | 32,940 | 513 |
| 95 · Mid | original | 260,277 | 100,108 | 360,385 | 58 + 62 | 14,813,816 | 0 | — |
| 95 · Mid | hq09 | 258,793 | 98,624 | 357,417 | 59 + 63 | 15,600,244 | 184,204 | 3,969 |
| 95 · Close | original | 186,138 | 88,985 | 275,123 | 42 + 39 | 14,813,816 | 0 | — |
| 95 · Close | hq09 | 185,882 | 88,729 | 274,611 | 43 + 40 | 17,959,540 | 532,176 | 19,029 |
| 115 · Island | original | 186,581 | 99,605 | 286,186 | 83 + 72 | 14,813,816 | 0 | — |
| 115 · Island | hq09 | 186,139 | 99,163 | 285,302 | 83 + 72 | 14,813,816 | 12,680 | 271 |
| 115 · Mid | original | 260,965 | 101,190 | 362,155 | 61 + 66 | 14,813,816 | 0 | — |
| 115 · Mid | hq09 | 259,905 | 100,130 | 360,035 | 61 + 66 | 15,600,244 | 105,836 | 1,942 |
| 115 · Close | original | 185,332 | 88,179 | 273,511 | 45 + 42 | 14,813,816 | 0 | — |
| 115 · Close | hq09 | 185,832 | 88,679 | 274,511 | 45 + 42 | 17,959,540 | 367,028 | 8,766 |
| 118 · Island | original | 186,709 | 99,733 | 286,442 | 83 + 72 | 14,813,816 | 0 | — |
| 118 · Island | hq09 | 186,153 | 99,177 | 285,330 | 83 + 72 | 14,813,816 | 13,320 | 528 |
| 118 · Mid | original | 261,441 | 101,666 | 363,107 | 61 + 66 | 14,813,816 | 0 | — |
| 118 · Mid | hq09 | 260,463 | 100,688 | 361,151 | 61 + 66 | 15,600,244 | 145,148 | 4,664 |
| 118 · Close | original | 186,392 | 89,239 | 275,631 | 45 + 42 | 14,813,816 | 0 | — |
| 118 · Close | hq09 | 190,504 | 93,351 | 283,855 | 45 + 42 | 17,959,540 | 713,944 | 21,861 |
| 126 · Island | original | 181,539 | 94,563 | 276,102 | 76 + 65 | 14,813,816 | 0 | — |
| 126 · Island | hq09 | 181,031 | 94,055 | 275,086 | 76 + 65 | 14,813,816 | 12,304 | 669 |
| 126 · Mid | original | 255,967 | 96,586 | 352,553 | 53 + 59 | 14,813,816 | 0 | — |
| 126 · Mid | hq09 | 255,731 | 96,350 | 352,081 | 53 + 59 | 15,600,244 | 172,080 | 6,683 |
| 126 · Close | original | 180,554 | 83,401 | 263,955 | 37 + 34 | 14,813,816 | 0 | — |
| 126 · Close | hq09 | 188,224 | 91,071 | 279,295 | 37 + 34 | 17,959,540 | 916,012 | 33,883 |
| 79 · Wide | original | 572,403 | 130,058 | 702,461 | 79 + 68 | 14,813,816 | 0 | — |
| 79 · Wide | hq09 | 572,373 | 130,028 | 702,401 | 80 + 69 | 15,600,244 | 102,792 | 178 |
| 126 · Wide | original | 570,769 | 128,424 | 699,193 | 76 + 65 | 14,813,816 | 0 | — |
| 126 · Wide | hq09 | 570,533 | 128,188 | 698,721 | 76 + 65 | 15,600,244 | 172,080 | 741 |

Each panorama uses the following native Mid panels. Rows count individual views.
Tiles are numbered from the top left. Empty sea still draws water.

| Tick · x · y | Old C + S triangles | New C + S triangles | Old C + S calls | New C + S calls | Changed px |
|---|---:|---:|---:|---:|---:|
| 79 · 0 · 0 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 79 · 0 · 1 | 87,476 + 8,656 | 87,476 + 8,656 | 7 + 11 | 7 + 11 | 0 |
| 79 · 0 · 2 | 92,809 + 9,559 | 92,809 + 9,559 | 13 + 17 | 13 + 17 | 0 |
| 79 · 0 · 3 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 79 · 1 · 0 | 104,304 + 5,107 | 104,304 + 5,107 | 18 + 17 | 18 + 17 | 0 |
| 79 · 1 · 1 | 147,749 + 79,015 | 147,749 + 78,985 | 26 + 53 | 26 + 54 | 0 |
| 79 · 1 · 2 | 189,596 + 90,108 | 189,596 + 90,078 | 27 + 55 | 27 + 56 | 0 |
| 79 · 1 · 3 | 97,180 + 8,752 | 97,180 + 8,752 | 18 + 22 | 18 + 22 | 0 |
| 79 · 2 · 0 | 114,938 + 6,582 | 114,938 + 6,582 | 17 + 19 | 17 + 19 | 0 |
| 79 · 2 · 1 | 219,953 + 97,721 | 219,953 + 97,691 | 30 + 60 | 30 + 61 | 0 |
| 79 · 2 · 2 | 291,405 + 88,838 | 291,375 + 88,808 | 60 + 53 | 61 + 54 | 1,472 |
| 79 · 2 · 3 | 132,167 + 10,327 | 132,167 + 10,327 | 19 + 20 | 19 + 20 | 0 |
| 79 · 3 · 0 | 84,594 + 2,216 | 84,594 + 2,216 | 2 + 3 | 2 + 3 | 0 |
| 79 · 3 · 1 | 97,229 + 10,257 | 97,229 + 10,257 | 14 + 22 | 14 + 22 | 0 |
| 79 · 3 · 2 | 99,180 + 63,836 | 99,180 + 63,806 | 17 + 42 | 17 + 43 | 0 |
| 79 · 3 · 3 | 84,594 + 1,848 | 84,594 + 1,848 | 2 + 3 | 2 + 3 | 0 |
| 126 · 0 · 0 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 126 · 0 · 1 | 87,476 + 8,656 | 87,476 + 8,656 | 7 + 11 | 7 + 11 | 0 |
| 126 · 0 · 2 | 92,809 + 9,559 | 92,809 + 9,559 | 13 + 17 | 13 + 17 | 0 |
| 126 · 0 · 3 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 126 · 1 · 0 | 104,304 + 5,107 | 104,304 + 5,107 | 18 + 17 | 18 + 17 | 0 |
| 126 · 1 · 1 | 147,749 + 76,593 | 147,749 + 76,357 | 26 + 48 | 26 + 48 | 0 |
| 126 · 1 · 2 | 189,596 + 88,474 | 189,596 + 88,238 | 27 + 52 | 27 + 52 | 0 |
| 126 · 1 · 3 | 97,180 + 9,146 | 97,180 + 9,146 | 18 + 23 | 18 + 23 | 0 |
| 126 · 2 · 0 | 114,938 + 6,582 | 114,938 + 6,582 | 17 + 19 | 17 + 19 | 0 |
| 126 · 2 · 1 | 219,953 + 95,299 | 219,953 + 95,063 | 30 + 55 | 30 + 55 | 0 |
| 126 · 2 · 2 | 289,771 + 87,204 | 289,535 + 86,968 | 57 + 50 | 57 + 50 | 6,669 |
| 126 · 2 · 3 | 132,167 + 11,115 | 132,167 + 11,115 | 19 + 22 | 19 + 22 | 0 |
| 126 · 3 · 0 | 84,594 + 2,216 | 84,594 + 2,216 | 2 + 3 | 2 + 3 | 0 |
| 126 · 3 · 1 | 97,229 + 10,257 | 97,229 + 10,257 | 14 + 22 | 14 + 22 | 0 |
| 126 · 3 · 2 | 99,180 + 60,622 | 99,180 + 60,386 | 17 + 36 | 17 + 36 | 0 |
| 126 · 3 · 3 | 84,594 + 2,242 | 84,594 + 2,242 | 2 + 4 | 2 + 4 | 0 |

## Static ledger

Adapter: ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 Laptop GPU (0x0000249D) Direct3D11 vs_5_0 ps_5_0, D3D11). All figures below are counters or file sizes.

### Individual lots

Each name opens a matched plate. Read triples in Close / Mid / Map order. The primitive count is the unique mesh primitives in the file. C and S count colour and shadow draws **for that subject alone**, with repeated parts grouped. Triangle counts include every part transform per pass. The last columns compare old → new on the raw daylight Close masks (interior coverage above 250 of 255). C95 is the 95th percentile of max RGB minus min RGB, in 8-bit output codes. Contrast is the standard deviation of 0.2126 R + 0.7152 G + 0.0722 B in the same codes.

| Lot | Triangles | Primitives | C | S | GLB bytes | C95 | Contrast |
|---|---:|---:|---:|---:|---:|---:|---:|
| [house_shop](evidence/HQ-09/house_shop.webp) | 19,852 / 4,576 / 476 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 1,273,384 / 475,860 / 33,796 | 125 → 114 | 41.0 → 46.4 |
| [house_cottage](evidence/HQ-09/house_cottage.webp) | 36,308 / 4,972 / 344 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 2,572,508 / 520,996 / 26,740 | 96 → 106 | 44.9 → 53.9 |
| [house_townhouse](evidence/HQ-09/house_townhouse.webp) | 49,848 / 6,674 / 536 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 3,161,208 / 705,468 / 40,192 | 123 → 114 | 47.3 → 46.1 |
| [house_workshop](evidence/HQ-09/house_workshop.webp) | 45,060 / 6,532 / 344 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 3,373,984 / 714,508 / 26,768 | 95 → 105 | 59.8 → 58.6 |
| [stall](evidence/HQ-09/stall.webp) | 6,396 / 1,068 / 84 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 393,380 / 109,176 / 7,196 | 135 → 125 | 58.4 → 61.9 |
| [stall_produce](evidence/HQ-09/stall_produce.webp) | 6,428 / 1,068 / 84 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 396,272 / 109,188 / 7,212 | 129 → 108 | 59.8 → 62.4 |
| [well](evidence/HQ-09/well.webp) | 5,134 / 1,050 / 164 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 354,908 / 94,112 / 7,292 | 67 → 127 | 51.4 → 39.6 |
| [trough](evidence/HQ-09/trough.webp) | 496 / 72 / 72 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 35,848 / 10,444 / 6,356 | 65 → 68 | 58.0 → 40.2 |
| [notice_board](evidence/HQ-09/notice_board.webp) | 980 / 252 / 84 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 75,980 / 28,032 / 7,232 | 75 → 97 | 61.5 → 40.3 |
| [market_cross](evidence/HQ-09/market_cross.webp) | 784 / 304 / 200 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 60,440 / 29,104 / 7,140 | 50 → 62 | 42.5 → 46.4 |
| [crossing_timber_s1](evidence/HQ-09/crossing_timber_s1.webp) | 6,236 / 780 / 276 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 374,124 / 87,744 / 20,072 | 64 → 97 | 41.0 → 39.5 |
| [crossing_timber_s2](evidence/HQ-09/crossing_timber_s2.webp) | 8,096 / 924 / 300 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 452,188 / 99,336 / 20,336 | 64 → 98 | 39.4 → 41.3 |
| [crossing_timber_s3](evidence/HQ-09/crossing_timber_s3.webp) | 9,956 / 1,068 / 324 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 529,812 / 110,936 / 20,604 | 64 → 99 | 39.1 → 42.5 |
| [crossing_stone_s1](evidence/HQ-09/crossing_stone_s1.webp) | 6,584 / 712 / 220 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 478,668 / 86,460 / 17,560 | 60 → 63 | 32.0 → 43.5 |
| [crossing_stone_s2](evidence/HQ-09/crossing_stone_s2.webp) | 9,560 / 1,028 / 260 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 573,248 / 97,904 / 17,676 | 60 → 63 | 32.0 → 41.6 |
| [crossing_stone_s3](evidence/HQ-09/crossing_stone_s3.webp) | 12,536 / 1,344 / 300 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 667,836 / 109,356 / 17,796 | 60 → 63 | 33.6 → 41.3 |
| [structure_campfire_burning](evidence/HQ-09/structure_campfire_burning.webp) | 3,416 / 1,112 / 268 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 255,472 / 102,792 / 15,332 | 157 → 136 | 42.7 → 53.6 |
| [structure_campfire_embers](evidence/HQ-09/structure_campfire_embers.webp) | 1,682 / 704 / 164 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 142,232 / 70,204 / 12,268 | 99 → 122 | 46.2 → 43.3 |
| [structure_campfire_out](evidence/HQ-09/structure_campfire_out.webp) | 1,366 / 580 / 120 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 113,824 / 54,884 / 9,196 | 55 → 75 | 40.4 → 31.5 |
| [structure_shelter_site_marked](evidence/HQ-09/structure_shelter_site_marked.webp) | 1,968 / 528 / 224 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 157,996 / 59,852 / 12,712 | 78 → 62 | 34.7 → 17.2 |
| [structure_shelter_site_stocked](evidence/HQ-09/structure_shelter_site_stocked.webp) | 5,532 / 1,170 / 376 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 389,944 / 114,000 / 20,672 | 94 → 97 | 45.4 → 38.0 |
| [structure_shelter_site_worked](evidence/HQ-09/structure_shelter_site_worked.webp) | 5,260 / 1,082 / 200 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 367,028 / 105,836 / 12,680 | 95 → 101 | 39.9 → 42.1 |
| [structure_shelter_site_nearly_done](evidence/HQ-09/structure_shelter_site_nearly_done.webp) | 9,932 / 1,640 / 214 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 713,944 / 145,148 / 13,320 | 93 → 105 | 45.5 → 49.0 |
| [structure_shelter_built](evidence/HQ-09/structure_shelter_built.webp) | 12,828 / 2,084 / 190 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 916,012 / 172,080 / 12,304 | 91 → 104 | 36.4 → 40.3 |

One of each in this batch costs 266,238 / 41,324 / 5,824 triangles per pass and 17,830,240 / 4,213,420 / 392,452 GLB bytes (22,436,112 bytes total).

### Complete scenes

Daylight, 2,000 × 1,250 drawing buffer. Measured at the named camera, including people and terrain. The first paint refreshes the sun. The second reuses its shadow. Subtraction isolates S. Kit bytes count the distinct new GLBs and the exact mip chain of the shared new sheets. Scene textures estimate all referenced maps including the original stage, in RGBA8 with mipmaps where enabled. Targets and driver overhead are separate. Mixed rows put the camera on the selected Close subject and keep the surroundings at Mid. Forced rows use one stop everywhere.

| View | Side | C triangles | S triangles | Sum | C + S calls | Kit GLB bytes | Kit texture bytes | Scene texture estimate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [cove · close](evidence/HQ-09/cove-close-day.webp) | original | 310,173 | 141,989 | 452,162 | 124 + 18 | 0 | 0 | 23,221,589 |
| [cove · close](evidence/HQ-09/cove-close-day.webp) | hq09 | 402,829 | 234,645 | 637,474 | 130 + 24 | 7,022,496 | 3,145,724 | 26,367,317 |
| [cove · mid](evidence/HQ-09/cove-mid-day.webp) | original | 168,309 | 64,371 | 232,680 | 195 + 18 | 0 | 0 | 23,221,589 |
| [cove · mid](evidence/HQ-09/cove-mid-day.webp) | hq09 | 182,720 | 78,782 | 261,502 | 201 + 24 | 1,811,316 | 786,428 | 24,008,021 |
| [cove · map](evidence/HQ-09/cove-map-day.webp) | original | 54,997 | 28,753 | 83,750 | 53 + 18 | 0 | 0 | 23,221,589 |
| [cove · map](evidence/HQ-09/cove-map-day.webp) | hq09 | 56,069 | 29,825 | 85,894 | 57 + 22 | 111,716 | 0 | 23,221,589 |
| [village · close](evidence/HQ-09/village-close-day.webp) | original | 296,862 | 157,036 | 453,898 | 95 + 31 | 0 | 0 | 16,143,701 |
| [village · close](evidence/HQ-09/village-close-day.webp) | hq09 | 550,158 | 424,674 | 974,832 | 104 + 42 | 22,995,480 | 3,145,724 | 19,289,429 |
| [village · mid](evidence/HQ-09/village-mid-day.webp) | original | 188,191 | 91,229 | 279,420 | 173 + 31 | 0 | 0 | 16,143,701 |
| [village · mid](evidence/HQ-09/village-mid-day.webp) | hq09 | 219,543 | 122,581 | 342,124 | 184 + 42 | 5,758,436 | 786,428 | 16,930,133 |
| [village · map](evidence/HQ-09/village-map-day.webp) | original | 100,032 | 63,078 | 163,110 | 59 + 31 | 0 | 0 | 16,143,701 |
| [village · map](evidence/HQ-09/village-map-day.webp) | hq09 | 102,384 | 65,430 | 167,814 | 69 + 41 | 329,728 | 0 | 16,143,701 |
| [street · close](evidence/HQ-09/street-close-day.webp) | original | 282,054 | 116,970 | 399,024 | 71 + 29 | 0 | 0 | 16,143,701 |
| [street · close](evidence/HQ-09/street-close-day.webp) | hq09 | 413,432 | 248,348 | 661,780 | 76 + 34 | 11,129,372 | 3,145,724 | 19,289,429 |
| [street · mid](evidence/HQ-09/street-mid-day.webp) | original | 179,127 | 82,655 | 261,782 | 136 + 29 | 0 | 0 | 16,143,701 |
| [street · mid](evidence/HQ-09/street-mid-day.webp) | hq09 | 194,063 | 97,591 | 291,654 | 141 + 34 | 2,620,120 | 786,428 | 16,930,133 |
| [street · map](evidence/HQ-09/street-map-day.webp) | original | 98,778 | 61,824 | 160,602 | 51 + 29 | 0 | 0 | 16,143,701 |
| [street · map](evidence/HQ-09/street-map-day.webp) | hq09 | 99,970 | 63,016 | 162,986 | 55 + 33 | 141,984 | 0 | 16,143,701 |
| house_shop · mixed | original | 74,290 | 90,266 | 164,556 | 47 + 30 | 0 | 0 | 16,143,701 |
| house_shop · mixed | hq09 | 101,366 | 133,457 | 234,823 | 52 + 42 | 6,555,960 | 3,932,152 | 20,075,861 |
| house_cottage · mixed | original | 73,918 | 79,210 | 153,128 | 54 + 26 | 0 | 0 | 16,143,701 |
| house_cottage · mixed | hq09 | 117,922 | 131,312 | 249,234 | 61 + 35 | 7,809,948 | 3,932,152 | 20,075,861 |
| house_townhouse · mixed | original | 92,924 | 84,176 | 177,100 | 73 + 29 | 0 | 0 | 16,143,701 |
| house_townhouse · mixed | hq09 | 150,978 | 148,403 | 299,381 | 80 + 40 | 8,214,176 | 3,932,152 | 20,075,861 |
| house_workshop · mixed | original | 114,347 | 89,597 | 203,944 | 59 + 29 | 0 | 0 | 16,143,701 |
| house_workshop · mixed | hq09 | 157,459 | 136,119 | 293,578 | 64 + 35 | 5,279,596 | 3,932,152 | 20,075,861 |
| crossing_stone_s2 · mixed | original | 105,019 | 94,262 | 199,281 | 92 + 31 | 0 | 0 | 16,143,701 |
| crossing_stone_s2 · mixed | hq09 | 138,835 | 131,113 | 269,948 | 101 + 42 | 6,233,780 | 3,932,152 | 20,075,861 |
| crossing_timber_s2 · mixed | original | 104,311 | 92,461 | 196,772 | 92 + 31 | 0 | 0 | 16,143,701 |
| crossing_timber_s2 · mixed | hq09 | 132,635 | 129,753 | 262,388 | 100 + 42 | 6,111,288 | 3,932,152 | 20,075,861 |
| market_cross · mixed | original | 107,100 | 91,291 | 198,391 | 86 + 31 | 0 | 0 | 16,143,701 |
| market_cross · mixed | hq09 | 134,670 | 123,061 | 257,731 | 94 + 42 | 5,789,772 | 3,932,152 | 20,075,861 |
| stall_produce · mixed | original | 102,491 | 91,585 | 194,076 | 83 + 31 | 0 | 0 | 16,143,701 |
| stall_produce · mixed | hq09 | 132,784 | 127,941 | 260,725 | 92 + 42 | 6,045,520 | 3,932,152 | 20,075,861 |
| trough · mixed | original | 98,678 | 91,303 | 189,981 | 75 + 31 | 0 | 0 | 16,143,701 |
| trough · mixed | hq09 | 124,730 | 123,005 | 247,735 | 84 + 42 | 5,783,840 | 3,932,152 | 20,075,861 |
| notice_board · mixed | original | 119,208 | 91,291 | 210,499 | 96 + 31 | 0 | 0 | 16,143,701 |
| notice_board · mixed | hq09 | 148,155 | 123,309 | 271,464 | 104 + 42 | 5,806,384 | 3,932,152 | 20,075,861 |
| stall · mixed | original | 125,465 | 83,089 | 208,554 | 70 + 29 | 0 | 0 | 16,143,701 |
| stall · mixed | hq09 | 150,623 | 108,247 | 258,870 | 75 + 34 | 2,904,324 | 3,932,152 | 20,075,861 |
| well · mixed | original | 115,637 | 83,081 | 198,718 | 69 + 29 | 0 | 0 | 16,143,701 |
| well · mixed | hq09 | 134,207 | 101,675 | 235,882 | 73 + 34 | 2,880,916 | 3,932,152 | 20,075,861 |

### Repeated parts

The batch cycles in kit order on the Map camera, forcing one stop. Totals cover the whole grid including the same floor and Ella. No motion or lens. A plain mesh per part and the grouped version submit the same triangles.

| Stop | Copies | C triangles | S triangles | Unbatched C + S calls | Grouped C + S calls | Kit groups | Shared texture bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| close | 1 | 33,934 | 33,140 | 10 + 7 | 7 + 4 | 3 | 3,145,724 |
| close | 12 | 199,700 | 198,906 | 60 + 57 | 22 + 19 | 18 | 3,145,724 |
| close | 48 | 546,558 | 545,764 | 172 + 169 | 37 + 34 | 33 | 3,145,724 |
| mid | 1 | 18,658 | 17,864 | 10 + 7 | 7 + 4 | 3 | 786,428 |
| mid | 12 | 42,354 | 41,560 | 60 + 57 | 22 + 19 | 18 | 786,428 |
| mid | 48 | 96,730 | 95,936 | 172 + 169 | 37 + 34 | 33 | 786,428 |
| map | 1 | 14,558 | 13,764 | 6 + 3 | 6 + 3 | 2 | 0 |
| map | 12 | 17,046 | 16,252 | 30 + 27 | 21 + 18 | 17 | 0 |
| map | 48 | 25,730 | 24,936 | 112 + 109 | 36 + 33 | 32 | 0 |
