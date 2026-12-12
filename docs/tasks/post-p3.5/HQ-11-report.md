# HQ-11 · Float line

[Task](HQ-11.md) · [Shared kit](HQ-05-report.md) · [Previous batch](HQ-09-report.md) · [54 paired plates](#static-ledger) · [Whole-scene costs](#complete-scenes) · [Craft counters](#watch-counters)

Copper Cove now has the two houses, harbour light, net rack and hull from the
building batches, both pier lengths, all 65 shore and land scatter placements
and 42 individual flags in the worn path. The water, tide pools, coastline,
terrain shading, residents and original path impression stay in place.

[![Copper Cove in daylight. Original left and four combined batches right](evidence/HQ-11/cove-mid-day.webp)](evidence/HQ-11/cove-mid-day.webp)

**Mid costs 236,638 triangles on a fresh shadow**, up 3,958 from the original
and down 24,864 from the HQ-07 building rollout with the earlier shore.
The camera submits 203 colour and 26 shadow calls, compared with 195 and 18
originally. The 42 flags use one group. At Map the paired totals are 83,750
and 87,380 triangles. Keep this board at Mid and promote the nearest detail
when the user goes in for a look.

[![The same two streets at night](evidence/HQ-11/cove-mid-night.webp)](evidence/HQ-11/cove-mid-night.webp)

## What is in the batch

| Group | Lots | Design and fit |
|---|---:|---|
| [Pier](evidence/HQ-11/quay_pier.webp) and [ford](evidence/HQ-11/ford.webp) | 2 | Nine slats meet the next two-tile length at a level end. Five floats and a coil pick up the colours of the net rack. The seven stones keep their original centres, elevations and varying widths. |
| [Cargo](evidence/HQ-11/barrels.webp) and [cart](evidence/HQ-11/handcart.webp) | 3 | Three stave-built casks, three strapped crates and a cart with six-spoke wheels. The wheel pair and stack poses follow the town originals. |
| [Street furniture](evidence/HQ-11/bench.webp) | 3 | Bench, two-arm sign and unlit market lamp. The lantern has no window emission. |
| [Boundaries](evidence/HQ-11/fence_gate.webp) | 5 | Fence, gate, end post, wall and pier. The left-hand post owns the joint. The leaf opens 20° about the original pin. |
| [Stone](evidence/HQ-11/road_paved.webp) and [earth](evidence/HQ-11/road_dirt.webp) | 6 | Courses, staggered ends, kerbs, corners and matching wheel grooves. At Map the pressed road becomes a level colour strip. |
| [Temperate woodland](evidence/HQ-11/broadleaf_a.webp) and [open land](evidence/HQ-11/flowers_c.webp) | 25 | Every scatter kind in the public island GLB. Three broadleaf trees, five conifers, two bushes, six rock groups and nine grass, rush and flower forms. |
| [Cove additions](evidence/HQ-11/seastack_a.webp) | 7 | The smaller yellow-green broadleaf, berry bush, fluted shells, kelp, marram, reef shelves and paired fins with a common tide line. |
| [Dynamic fruit tree](evidence/HQ-11/fruit.webp), [spring](evidence/HQ-11/spring.webp) and [cave](evidence/HQ-11/cave.webp) | 3 | Five picking lobes, open water with broken ripples and a recessed brow. The display owns fruit visibility and the placement of each landmark. |

All 162 GLBs together take **7,611,644 bytes**. No new sheets were added.
The six HQ-05 sheets cost 3,145,724 bytes at Close and 786,428 at Mid,
3,932,152 bytes when both are present (RGBA8 including mip levels). Map
uses vertex colour. Each non-Map prop points back to those exact PNGs.
A fresh factory build matched every GLB and both manifests byte for byte.

The hand-worked forms follow C, the separate courses, ties, joinery and
fittings follow A, and the surface grain follows B. The sculpting tools
inherit the HQ-04 finish through HQ-05. The forms here use the original
[street](../../../tools/blender/town/street.py), [ford](../../../tools/blender/village/village_catalogue.py),
[shore](../../../tools/blender/lands/strand.py), [coast](../../../tools/blender/lands/coast.py),
[temperate](../../../tools/blender/biomes/scatter.py) and
[landmark](../../../tools/blender/props/sculpt.py) designs for profiles,
axes and colour families. This batch adds its own small lofts, blades and
graded relief under `hq11/`. Earlier kit code stays unchanged.

Close has individual petals, folded shoots, foot rocks and tide marks.
Mid keeps a few legible clusters, bent stalks and the main colour bands.
Map redraws canopies, tufts and stacks as simple masses. Seed 417 and
the lot name control variation. Street instances keep the same position
tint rule as the pilot. Watch keeps its original choice, angle and scale
per instance. The tallest colour spread on the 54 daylight Close masks
is 130 on the sea stack. The largest luminance deviation is 61.1 on
white flowers. Both lie inside the pilot limits of 145 and 65.2.

## Checks at the source positions

- The 32 scatter forms and three landmarks are fitted about zero.
  All 105 exported bounds match the original full-detail envelopes to
  within 0.000001 tile. Each is one opaque primitive. Island trees cost
  288 or 356 triangles at Mid, below the 500 in
  [§3.2](../../spec/frontend-design-v0.2.md). Scatter shadow geometry
  stays at Map. Landmark children keep the ordinary renderer behaviour.
- Each stop carries 27 matching sockets. The audit tests tyre contact
  and width, wall and fence joints, hinge reach, the buoy transforms and
  lantern material. The 3,213 contact rays sample the seven ford treads, both
  pier ends and road edges and grooves. No step or end moved vertically.
- The [beach observer](../../../tools/blender/quality/hq11/anchors.py)
  records the press's actual square brush calls in memory. Both executions
  at seed 89 produced the same RGBA bytes, SHA-256
  `136f27f9030fd4edf1458cc80d4384bda97a0913110a3d8bfd5f758bc5665e8d`.
  The dev viewer seats one linked sett on each of the 42 marks using five
  ground rays per mark. The press owns the centre, width, length, direction
  and ink. The existing surface supplies the height and slope. No new route
  or collision rule is implied.
- In the first Map study a single crown hid six apples completely. Five
  lobes restore all eight. Removing one fruit now changes 11–16 pixels at
  Map, compared with 12–16 originally. At Close the first apple still
  overlaps foliage more than the old one (488 vs 614 pixels). See the
  [separate slot diagnostic](#apple-visibility). Ordinary tree plates
  isolate the wood and crown.

## Streets

| Board · stop | Day | Dusk | Night |
|---|---|---|---|
| Cove · close | [day](evidence/HQ-11/cove-close-day.webp) | [dusk](evidence/HQ-11/cove-close-dusk.webp) | [night](evidence/HQ-11/cove-close-night.webp) |
| Cove · mid | [day](evidence/HQ-11/cove-mid-day.webp) | [dusk](evidence/HQ-11/cove-mid-dusk.webp) | [night](evidence/HQ-11/cove-mid-night.webp) |
| Cove · map | [day](evidence/HQ-11/cove-map-day.webp) | [dusk](evidence/HQ-11/cove-map-dusk.webp) | [night](evidence/HQ-11/cove-map-night.webp) |
| Village · close | [day](evidence/HQ-11/village-close-day.webp) | [dusk](evidence/HQ-11/village-close-dusk.webp) | [night](evidence/HQ-11/village-close-night.webp) |
| Village · mid | [day](evidence/HQ-11/village-mid-day.webp) | [dusk](evidence/HQ-11/village-mid-dusk.webp) | [night](evidence/HQ-11/village-mid-night.webp) |
| Village · map | [day](evidence/HQ-11/village-map-day.webp) | [dusk](evidence/HQ-11/village-map-dusk.webp) | [night](evidence/HQ-11/village-map-night.webp) |
| Street · close | [day](evidence/HQ-11/street-close-day.webp) | [dusk](evidence/HQ-11/street-close-dusk.webp) | [night](evidence/HQ-11/street-close-night.webp) |
| Street · mid | [day](evidence/HQ-11/street-mid-day.webp) | [dusk](evidence/HQ-11/street-mid-dusk.webp) | [night](evidence/HQ-11/street-mid-night.webp) |
| Street · map | [day](evidence/HQ-11/street-map-day.webp) | [dusk](evidence/HQ-11/street-map-dusk.webp) | [night](evidence/HQ-11/street-map-night.webp) |

The town and river layouts show pieces that are absent from Copper Cove.
All 1,074 street, isolated and repeat cases used the same camera and light
on each side. The [mixed checks](#complete-scenes) enable a Close type
over Mid neighbours, including every instance of that type. The heaviest
of 15 was 281,942 triangles at the market lamp. Forcing Close over all
lots reaches 647,932 in the Cove, 1,086,264 in the river village and
865,080 in town. Even the old forced Cove reaches 452,162. These are
stress frames for deciding how much to load at Close. No shipping view
uses these layouts or these new GLBs.

The repeat grid takes the first 1, 12 or 48 lots in manifest order.
Because the batch contains 54 lots, it never reaches the last six. All
54 have isolated comparisons at three lights and stops. Keep the
[static figures](#static-ledger) separate from HQ-08's mixed trials.

## Craft replay

[![Craft around the fire, original and HQ-09 with HQ-11](evidence/HQ-11/island-79-mid.webp)](evidence/HQ-11/island-79-mid.webp)

| Tick | Map | Full Mid survey | Mid work area |
|---|---|---|---|
| 79 | [Day](evidence/HQ-11/island-79-island.webp) | [16 panels](evidence/HQ-11/island-79-mosaic.webp) | [Fire](evidence/HQ-11/island-79-mid.webp) |
| 126 | [Night](evidence/HQ-11/island-126-island.webp) | [16 panels](evidence/HQ-11/island-126-mosaic.webp) | [Shelter](evidence/HQ-11/island-126-mid.webp) |

[Close sequence through shelter completion](evidence/HQ-11/island-work.webp)

The separate page starts the validated Craft recording in Watch. HQ-09
supplies the live fire and shelter stages. HQ-11 swaps geometry and
material on the existing draw objects while paused. The 891 planted
instances use 24 of the 25 public scatter shapes. At tick 0 Island has
869 in both draw lists after fading, plus six fruit trees, one spring
and one cave. The page checks each submitted matrix against its seeded
field transform and verifies that the two layers share the buffer.
At tick 126 Close uses 35 colour instances and 49 shadow casters.
Clipping, ground heights, fruit state, cover, residents, placements,
the 28° yaw and the 0.78 and 0.64 landmark scales stay with Watch.

All **55** original → candidate → original pairs restored the original
RGB bytes and counters on Iris Xe. The normal 127-tick sweep, with
one paused comparison per stop, peaked at 274,522 / 288,330 / 270,260
triangles for Island / Mid / Close including shadows. The 32 Mid
survey panels peaked at 304,638 on (2, 2) in daylight. The separate
Wide stress case holds the Island projection and forces Mid detail
everywhere. It reached 501,612 against 702,461 originally. Use native
clipping in actual views. These data cannot certify the 16-tick/s
playback requirement in [§3.3](../../spec/frontend-design-v0.2.md).

## Review

Check the coastal grass under low light, the amount of lichen and
the first fruit's partial overlap. Keep the new art on the comparison
pages while deciding which objects deserve Close geometry at once.
There are no changes to public assets, renderer code, protocol, world
rules, placements or selection. No specification change is needed to
run these isolated studies.

## Reproduce

Run from the repository root after the locked frontend setup. The paths below use POSIX
shell notation. Set `R` to a new scratch directory. In this run it was
`F:\li-tmp\hq\hq11`. Blender 5.2.5 LTS (5f2fd03c4701), Node 24.15.0,
pnpm 10.34.9, Python 3.13.5, NumPy 2.3.5, Pillow 12.0 and the installed Playwright
Chrome channel were used. The server binds loopback with Vite env files disabled.
No animation loop, lens, elapsed-frame query or GPU timer runs in this fixture.

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq11/build.py -- --out "$R/a" --scratch "$R/first"
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq11/build.py -- --out "$R/b" --scratch "$R/second"
python -B tools/blender/quality/hq05/check.py frontend/specimens/quality/hq11/ "$R/a"
python -B tools/blender/quality/hq05/check.py "$R/a" "$R/b"
python -B tools/blender/quality/hq05/capture.py --out "$R/verified" --kits hq05 hq07 hq09 hq11 --boards cove village street --grid --focus cove/quay_pier cove/seastack_a cove/broadleaf_small_a cove/kelp_a cove/reef_a cove/net_rack cove/shore_cottage village/ford village/handcart street/lamp_post street/fence_gate street/barrels street/crates street/bench street/signpost
python -B tools/blender/quality/hq05/ledger.py --input "$R/verified" --kit hq11 --out "$R/verified-ledger.md"
python -B tools/blender/quality/hq05/plates.py --input "$R/verified" --kit hq11 --out docs/tasks/post-p3.5/evidence/HQ-11 --boards cove village street --quality 91
python -B tools/blender/quality/hq11/anchors.py
python -B tools/blender/quality/hq11/contacts.py
python -B tools/blender/quality/hq11/fruit.py --input "$R/fruit" --out docs/tasks/post-p3.5/evidence/HQ-11
python -B tools/blender/quality/hq11/tables.py --input "$R/verified" --fruit "$R/fruit" --out "$R/verified-complete.md"
python -B tools/blender/quality/hq09/island.py --kit hq11 --out "$R/watch"
python -B tools/blender/quality/hq09/sweep.py --kit hq11 --out "$R/watch"
python -B tools/blender/quality/hq09/proof.py --input "$R/watch" --out docs/tasks/post-p3.5/evidence/HQ-11 --table "$R/watch-ledger.md" --quality 87
pnpm --dir frontend exec tsc --ignoreConfig --noEmit --allowImportingTsExtensions --moduleResolution bundler --module esnext --target es2022 --strict --skipLibCheck --types vite/client specimens/quality/hq05/street.ts specimens/quality/hq07/fixture.ts specimens/quality/hq09/fixture.ts specimens/quality/hq09/island.ts specimens/quality/hq11/fixture.ts specimens/quality/hq11/scatter.ts
```

For a live A/B inspection, serve the frontend locally and open
`/specimens/quality/hq05/street.html?kits=hq05,hq07,hq09,hq11&board=cove&lod=mid&light=day`.
Space switches sides. Change `board` to `village`, `street` or `studio` (add
`&subject=quay_pier` for the studio). Add `&original` to start on the
old art. The HQ-00 picker also discovers the batch's first lot by its manifest.
Full-kit loads use `kit.json`. No production component imports this reader.

For a studio fruit test use `&subject=tree_fruit&fruit`. For Craft use
`/specimens/quality/hq11/island.html?tick=79&level=Mid`. Space switches
sides. The counter study uses the ordinary unbatched Watch entity layer,
the three native stops, paused motion and no lens. The two diagnostic
pages never send commands to the simulation.

## Static ledger

Adapter — ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 Laptop GPU (0x0000249D) Direct3D11 vs_5_0 ps_5_0, D3D11). All figures below are counters or file sizes.

### Individual lots

Each name opens a matched plate. Read triples in Close / Mid / Map order. The primitive count is the unique mesh primitives in the file. C and S count colour and shadow draws **for that subject alone**, with repeated parts grouped. Triangle counts include every part transform per pass. The last columns compare old → new on the raw daylight Close masks (interior coverage above 250 of 255). C95 is the 95th percentile of max RGB minus min RGB, in 8-bit output codes. Contrast is the standard deviation of 0.2126 R + 0.7152 G + 0.0722 B in the same codes.

| Lot | Triangles | Primitives | C | S | GLB bytes | C95 | Contrast |
|---|---:|---:|---:|---:|---:|---:|---:|
| [quay_pier](evidence/HQ-11/quay_pier.webp) | 7,396 / 1,132 / 146 | 2 / 2 / 1 | 2 / 2 / 1 | 2 / 2 / 1 | 486,432 / 90,904 / 10,324 | 115 → 105 | 50.6 → 47.6 |
| [ford](evidence/HQ-11/ford.webp) | 1,372 / 364 / 56 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 147,284 / 44,000 / 6,792 | 51 → 50 | 26.8 → 45.9 |
| [handcart](evidence/HQ-11/handcart.webp) | 4,148 / 880 / 200 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 214,576 / 53,348 / 13,496 | 64 → 87 | 47.5 → 47.8 |
| [barrels](evidence/HQ-11/barrels.webp) | 7,176 / 612 / 96 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 507,700 / 45,600 / 3,936 | 93 → 105 | 35.0 → 36.6 |
| [crates](evidence/HQ-11/crates.webp) | 5,608 / 564 / 60 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 389,536 / 68,840 / 5,840 | 89 → 107 | 39.4 → 42.5 |
| [bench](evidence/HQ-11/bench.webp) | 816 / 120 / 96 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 60,508 / 15,776 / 7,844 | 91 → 107 | 32.5 → 46.3 |
| [lamp_post](evidence/HQ-11/lamp_post.webp) | 800 / 176 / 48 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 57,480 / 20,796 / 4,764 | 65 → 62 | 60.7 → 47.6 |
| [signpost](evidence/HQ-11/signpost.webp) | 1,076 / 208 / 64 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 77,092 / 23,368 / 5,768 | 81 → 106 | 40.4 → 43.8 |
| [fence](evidence/HQ-11/fence.webp) | 1,160 / 160 / 24 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 82,388 / 19,696 / 2,972 | 63 → 84 | 30.2 → 31.1 |
| [fence_gate](evidence/HQ-11/fence_gate.webp) | 1,408 / 196 / 24 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 100,592 / 24,088 / 3,112 | 66 → 90 | 31.2 → 35.4 |
| [fence_post](evidence/HQ-11/fence_post.webp) | 204 / 36 / 12 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 16,188 / 6,200 / 2,156 | 63 → 105 | 40.2 → 30.4 |
| [wall_low](evidence/HQ-11/wall_low.webp) | 584 / 132 / 12 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 41,728 / 17,504 / 2,120 | 43 → 62 | 28.9 → 42.4 |
| [wall_low_pier](evidence/HQ-11/wall_low_pier.webp) | 188 / 60 / 12 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 15,196 / 9,040 / 2,160 | 60 → 65 | 35.4 → 39.7 |
| [road_paved](evidence/HQ-11/road_paved.webp) | 2,196 / 628 / 12 | 2 / 2 / 1 | 2 / 2 / 1 | 2 / 2 / 1 | 99,076 / 51,208 / 2,112 | 40 → 44 | 14.1 → 25.7 |
| [road_paved_edge](evidence/HQ-11/road_paved_edge.webp) | 132 / 36 / 12 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 10,872 / 6,192 / 2,116 | 39 → 46 | 25.5 → 29.1 |
| [road_paved_corner](evidence/HQ-11/road_paved_corner.webp) | 56 / 16 / 16 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 5,516 / 3,700 / 2,352 | 36 → 48 | 26.0 → 37.4 |
| [road_dirt](evidence/HQ-11/road_dirt.webp) | 304 / 32 / 12 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 24,412 / 3,492 / 2,112 | 68 → 82 | 7.8 → 16.8 |
| [road_dirt_edge](evidence/HQ-11/road_dirt_edge.webp) | 172 / 16 / 8 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 19,444 / 2,856 / 1,624 | 65 → 75 | 11.9 → 38.3 |
| [road_dirt_corner](evidence/HQ-11/road_dirt_corner.webp) | 55 / 4 / 2 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 7,848 / 2,304 / 1,460 | 60 → 80 | 12.1 → 29.4 |
| [broadleaf_a](evidence/HQ-11/broadleaf_a.webp) | 1,556 / 288 / 64 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 127,092 / 25,440 / 2,872 | 66 → 70 | 44.8 → 45.1 |
| [broadleaf_c](evidence/HQ-11/broadleaf_c.webp) | 1,556 / 288 / 64 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 127,092 / 25,324 / 2,872 | 53 → 57 | 43.1 → 44.5 |
| [broadleaf_small_a](evidence/HQ-11/broadleaf_small_a.webp) | 1,556 / 288 / 64 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 127,104 / 25,340 / 2,888 | 79 → 77 | 46.0 → 49.6 |
| [broadleaf_small_b](evidence/HQ-11/broadleaf_small_b.webp) | 1,556 / 288 / 64 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 127,104 / 25,116 / 2,888 | 69 → 72 | 46.4 → 47.0 |
| [bush_a](evidence/HQ-11/bush_a.webp) | 724 / 130 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 57,796 / 13,112 / 2,096 | 76 → 84 | 47.3 → 45.8 |
| [bush_b](evidence/HQ-11/bush_b.webp) | 724 / 130 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 57,628 / 13,112 / 2,096 | 58 → 64 | 44.6 → 44.3 |
| [bush_c](evidence/HQ-11/bush_c.webp) | 932 / 210 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 75,624 / 20,932 / 2,096 | 85 → 81 | 46.1 → 47.3 |
| [conifer_a](evidence/HQ-11/conifer_a.webp) | 1,664 / 356 / 52 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 111,436 / 23,880 / 2,668 | 52 → 39 | 31.4 → 33.8 |
| [conifer_b](evidence/HQ-11/conifer_b.webp) | 1,664 / 356 / 52 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 111,828 / 23,828 / 2,668 | 47 → 58 | 31.7 → 34.5 |
| [conifer_c](evidence/HQ-11/conifer_c.webp) | 1,664 / 356 / 52 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 111,384 / 23,604 / 2,668 | 43 → 31 | 29.9 → 31.3 |
| [conifer_small_a](evidence/HQ-11/conifer_small_a.webp) | 1,664 / 356 / 52 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 111,672 / 23,948 / 2,680 | 56 → 50 | 34.9 → 33.2 |
| [conifer_small_b](evidence/HQ-11/conifer_small_b.webp) | 1,664 / 356 / 52 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 111,620 / 23,672 / 2,684 | 44 → 40 | 31.7 → 31.9 |
| [tree_fruit](evidence/HQ-11/tree_fruit.webp) | 1,396 / 288 / 192 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 106,508 / 25,976 / 6,716 | 91 → 89 | 43.9 → 52.5 |
| [boulder_a](evidence/HQ-11/boulder_a.webp) | 848 / 176 / 24 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 50,456 / 14,384 / 2,996 | 45 → 42 | 36.1 → 45.4 |
| [boulder_b](evidence/HQ-11/boulder_b.webp) | 708 / 140 / 24 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 43,292 / 11,588 / 2,996 | 62 → 43 | 42.3 → 46.8 |
| [boulder_c](evidence/HQ-11/boulder_c.webp) | 708 / 140 / 24 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 43,064 / 11,584 / 2,992 | 62 → 39 | 39.2 → 49.9 |
| [rocks_a](evidence/HQ-11/rocks_a.webp) | 700 / 180 / 36 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 42,400 / 15,024 / 3,836 | 29 → 40 | 37.0 → 42.3 |
| [rocks_b](evidence/HQ-11/rocks_b.webp) | 840 / 216 / 36 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 49,624 / 17,756 / 3,832 | 48 → 41 | 35.4 → 47.7 |
| [rocks_c](evidence/HQ-11/rocks_c.webp) | 700 / 180 / 36 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 41,836 / 15,188 / 3,832 | 47 → 39 | 34.8 → 47.0 |
| [reef_a](evidence/HQ-11/reef_a.webp) | 1,644 / 240 / 36 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 112,580 / 16,832 / 2,292 | 40 → 29 | 47.6 → 45.2 |
| [seastack_a](evidence/HQ-11/seastack_a.webp) | 1,896 / 696 / 40 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 104,640 / 54,136 / 2,324 | 144 → 130 | 48.3 → 51.3 |
| [shells_a](evidence/HQ-11/shells_a.webp) | 1,584 / 420 / 36 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 127,236 / 36,736 / 3,836 | 96 → 94 | 33.8 → 37.2 |
| [reeds_a](evidence/HQ-11/reeds_a.webp) | 838 / 182 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 88,504 / 23,228 / 3,828 | 75 → 96 | 41.7 → 35.3 |
| [reeds_b](evidence/HQ-11/reeds_b.webp) | 838 / 182 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 88,448 / 23,228 / 3,828 | 83 → 99 | 43.2 → 39.8 |
| [reeds_c](evidence/HQ-11/reeds_c.webp) | 838 / 182 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 87,496 / 23,228 / 3,828 | 83 → 94 | 41.9 → 38.8 |
| [tallgrass_a](evidence/HQ-11/tallgrass_a.webp) | 468 / 98 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 54,248 / 14,328 / 3,832 | 77 → 80 | 44.8 → 51.9 |
| [tallgrass_b](evidence/HQ-11/tallgrass_b.webp) | 822 / 154 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 101,296 / 20,156 / 3,836 | 77 → 76 | 47.1 → 46.7 |
| [tallgrass_c](evidence/HQ-11/tallgrass_c.webp) | 468 / 98 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 54,756 / 14,328 / 3,836 | 63 → 65 | 45.6 → 47.8 |
| [flowers_a](evidence/HQ-11/flowers_a.webp) | 1,296 / 258 / 40 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 183,152 / 25,984 / 5,420 | 132 → 126 | 57.9 → 61.1 |
| [flowers_b](evidence/HQ-11/flowers_b.webp) | 1,296 / 258 / 40 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 183,096 / 26,260 / 5,420 | 136 → 125 | 52.2 → 58.2 |
| [flowers_c](evidence/HQ-11/flowers_c.webp) | 1,296 / 258 / 40 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 182,648 / 26,040 / 5,420 | 131 → 120 | 52.0 → 53.1 |
| [marram_a](evidence/HQ-11/marram_a.webp) | 822 / 154 / 32 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 101,156 / 20,240 / 3,808 | 106 → 93 | 62.3 → 54.8 |
| [kelp_a](evidence/HQ-11/kelp_a.webp) | 1,560 / 252 / 40 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 88,612 / 21,944 / 4,432 | 84 → 71 | 44.8 → 45.0 |
| [spring](evidence/HQ-11/spring.webp) | 2,906 / 986 / 168 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 237,048 / 88,204 / 9,320 | 81 → 69 | 37.0 → 41.6 |
| [cave](evidence/HQ-11/cave.webp) | 3,260 / 934 / 186 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 208,532 / 71,924 / 8,556 | 56 → 66 | 59.6 → 59.7 |

One of each in this batch costs 79,507 / 15,446 / 2,746 triangles per pass and 6,001,876 / 1,394,516 / 215,252 GLB bytes (7,611,644 bytes total).

### Apple visibility

At the original eight attachment points, hide one apple at a time. Each cell counts changed colour pixels from a new draw with the same cached shadows. The all-on image must restore exactly. The [full tree](evidence/HQ-11/fruit.webp) tests visibility independently of the replay’s stock.

| Stop | Side | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| close | original | 614 | 801 | 809 | 810 | 799 | 806 | 799 | 804 |
| close | hq11 | 488 | 759 | 809 | 795 | 799 | 799 | 799 | 796 |
| mid | original | 122 | 162 | 160 | 160 | 157 | 160 | 162 | 160 |
| mid | hq11 | 128 | 151 | 160 | 160 | 157 | 160 | 162 | 160 |
| map | original | 12 | 13 | 13 | 13 | 15 | 15 | 16 | 14 |
| map | hq11 | 11 | 13 | 13 | 13 | 16 | 15 | 16 | 14 |

### Copper Cove impressions

The Cove uses a single linked stone from the paved road file, or the whole Map master. Load the file once and share its three sheets with the rest of the street. The following numbers are **already included** in the next table. Triangle counts here are submitted for the group on each pass when in view.

| Detail | Marks | Triangles each | Group triangles | C + S calls | Distinct GLB bytes |
|---|---:|---:|---:|---|---:|
| close | 42 | 124 | 5,208 | 1 + 1 | 99,076 |
| mid | 42 | 28 | 1,176 | 1 + 1 | 51,208 |
| map | 42 | 12 | 504 | 1 + 1 | 2,112 |

### Complete scenes

Daylight at 2,000 × 1,250. C is a colour pass with a cached shadow, S the additional work with a refreshed sun. The renderer counts people, foreground and terrain. The GLB column counts distinct candidate files at the requested stops, including the path once. Texture bytes cover the shared sheets and the full scene estimate respectively. They exclude targets and driver allocation. Forced frames use one stop across the board. Mixed views select one Close type with Mid surroundings, including Mid path stones.

| View | Side | C triangles | S triangles | Sum | C + S calls | Kit GLB bytes | Kit texture bytes | Scene texture estimate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [cove · close](evidence/HQ-11/cove-close-day.webp) | original | 310,173 | 141,989 | 452,162 | 124 + 18 | 0 | 0 | 23,221,589 |
| [cove · close](evidence/HQ-11/cove-close-day.webp) | hq11 | 408,058 | 239,874 | 647,932 | 132 + 26 | 8,814,304 | 3,145,724 | 26,367,317 |
| [cove · mid](evidence/HQ-11/cove-mid-day.webp) | original | 168,309 | 64,371 | 232,680 | 195 + 18 | 0 | 0 | 23,221,589 |
| [cove · mid](evidence/HQ-11/cove-mid-day.webp) | hq11 | 170,288 | 66,350 | 236,638 | 203 + 26 | 2,233,956 | 786,428 | 24,008,021 |
| [cove · map](evidence/HQ-11/cove-map-day.webp) | original | 54,997 | 28,753 | 83,750 | 53 + 18 | 0 | 0 | 23,221,589 |
| [cove · map](evidence/HQ-11/cove-map-day.webp) | hq11 | 56,812 | 30,568 | 87,380 | 58 + 23 | 160,068 | 0 | 23,221,589 |
| [village · close](evidence/HQ-11/village-close-day.webp) | original | 296,862 | 157,036 | 453,898 | 95 + 31 | 0 | 0 | 16,143,701 |
| [village · close](evidence/HQ-11/village-close-day.webp) | hq11 | 605,874 | 480,390 | 1,086,264 | 106 + 44 | 24,032,208 | 3,145,724 | 19,289,429 |
| [village · mid](evidence/HQ-11/village-mid-day.webp) | original | 188,191 | 91,229 | 279,420 | 173 + 31 | 0 | 0 | 16,143,701 |
| [village · mid](evidence/HQ-11/village-mid-day.webp) | hq11 | 229,718 | 132,756 | 362,474 | 186 + 44 | 5,971,136 | 786,428 | 16,930,133 |
| [village · map](evidence/HQ-11/village-map-day.webp) | original | 100,032 | 63,078 | 163,110 | 59 + 31 | 0 | 0 | 16,143,701 |
| [village · map](evidence/HQ-11/village-map-day.webp) | hq11 | 103,214 | 66,260 | 169,474 | 70 + 42 | 365,728 | 0 | 16,143,701 |
| [street · close](evidence/HQ-11/street-close-day.webp) | original | 282,054 | 116,970 | 399,024 | 71 + 29 | 0 | 0 | 16,143,701 |
| [street · close](evidence/HQ-11/street-close-day.webp) | hq11 | 510,336 | 354,744 | 865,080 | 78 + 36 | 12,859,524 | 3,145,724 | 19,289,429 |
| [street · mid](evidence/HQ-11/street-mid-day.webp) | original | 179,127 | 82,655 | 261,782 | 136 + 29 | 0 | 0 | 16,143,701 |
| [street · mid](evidence/HQ-11/street-mid-day.webp) | hq11 | 214,316 | 117,844 | 332,160 | 143 + 36 | 2,994,128 | 786,428 | 16,930,133 |
| [street · map](evidence/HQ-11/street-map-day.webp) | original | 98,778 | 61,824 | 160,602 | 51 + 29 | 0 | 0 | 16,143,701 |
| [street · map](evidence/HQ-11/street-map-day.webp) | hq11 | 101,178 | 64,224 | 165,402 | 56 + 34 | 207,928 | 0 | 16,143,701 |
| quay_pier · mixed | original | 104,231 | 66,639 | 170,870 | 106 + 18 | 0 | 0 | 23,221,589 |
| quay_pier · mixed | hq11 | 116,206 | 78,878 | 195,084 | 112 + 26 | 2,629,484 | 3,932,152 | 27,153,749 |
| seastack_a · mixed | original | 110,381 | 74,561 | 184,942 | 93 + 18 | 0 | 0 | 23,221,589 |
| seastack_a · mixed | hq11 | 107,216 | 72,350 | 179,566 | 101 + 26 | 2,284,460 | 3,932,152 | 27,153,749 |
| broadleaf_small_a · mixed | original | 88,960 | 65,547 | 154,507 | 89 + 18 | 0 | 0 | 23,221,589 |
| broadleaf_small_a · mixed | hq11 | 88,362 | 68,886 | 157,248 | 96 + 26 | 2,335,720 | 3,932,152 | 27,153,749 |
| kelp_a · mixed | original | 121,241 | 79,925 | 201,166 | 105 + 18 | 0 | 0 | 23,221,589 |
| kelp_a · mixed | hq11 | 116,822 | 75,506 | 192,328 | 113 + 26 | 2,300,624 | 3,932,152 | 27,153,749 |
| reef_a · mixed | original | 105,847 | 70,035 | 175,882 | 83 + 18 | 0 | 0 | 23,221,589 |
| reef_a · mixed | hq11 | 112,392 | 77,582 | 189,974 | 90 + 26 | 2,329,704 | 3,932,152 | 27,153,749 |
| net_rack · mixed | original | 107,484 | 65,384 | 172,868 | 120 + 18 | 0 | 0 | 23,221,589 |
| net_rack · mixed | hq11 | 112,426 | 70,374 | 182,800 | 127 + 26 | 2,495,888 | 3,932,152 | 27,153,749 |
| shore_cottage · mixed | original | 105,491 | 68,383 | 173,874 | 110 + 19 | 0 | 0 | 23,221,589 |
| shore_cottage · mixed | hq11 | 147,338 | 111,184 | 258,522 | 117 + 26 | 4,801,388 | 3,932,152 | 27,153,749 |
| ford · mixed | original | 83,388 | 91,873 | 175,261 | 79 + 31 | 0 | 0 | 16,143,701 |
| ford · mixed | hq11 | 111,784 | 133,740 | 245,524 | 83 + 43 | 6,074,420 | 3,932,152 | 20,075,861 |
| handcart · mixed | original | 97,689 | 91,734 | 189,423 | 85 + 31 | 0 | 0 | 16,143,701 |
| handcart · mixed | hq11 | 124,812 | 136,024 | 260,836 | 93 + 44 | 6,132,364 | 3,932,152 | 20,075,861 |
| lamp_post · mixed | original | 128,257 | 82,721 | 210,978 | 72 + 29 | 0 | 0 | 16,143,701 |
| lamp_post · mixed | hq11 | 163,474 | 118,468 | 281,942 | 79 + 36 | 3,030,812 | 3,932,152 | 20,075,861 |
| fence_gate · mixed | original | 94,653 | 82,742 | 177,395 | 57 + 29 | 0 | 0 | 16,143,701 |
| fence_gate · mixed | hq11 | 126,424 | 119,056 | 245,480 | 61 + 36 | 3,070,632 | 3,932,152 | 20,075,861 |
| barrels · mixed | original | 72,226 | 82,911 | 155,137 | 55 + 29 | 0 | 0 | 16,143,701 |
| barrels · mixed | hq11 | 107,384 | 124,408 | 231,792 | 60 + 36 | 3,456,228 | 3,932,152 | 20,075,861 |
| crates · mixed | original | 97,060 | 82,835 | 179,895 | 60 + 29 | 0 | 0 | 16,143,701 |
| crates · mixed | hq11 | 134,938 | 122,888 | 257,826 | 65 + 36 | 3,314,824 | 3,932,152 | 20,075,861 |
| bench · mixed | original | 125,002 | 82,725 | 207,727 | 71 + 29 | 0 | 0 | 16,143,701 |
| bench · mixed | hq11 | 160,088 | 118,540 | 278,628 | 77 + 36 | 3,038,860 | 3,932,152 | 20,075,861 |
| signpost · mixed | original | 103,033 | 82,729 | 185,762 | 63 + 29 | 0 | 0 | 16,143,701 |
| signpost · mixed | hq11 | 138,596 | 118,712 | 257,308 | 68 + 36 | 3,047,852 | 3,932,152 | 20,075,861 |

### Repeated parts

The batch cycles in kit order on the Map camera, forcing one stop. Totals cover the whole grid including the same floor and Ella. No motion or lens. A plain mesh per part and the grouped version submit the same triangles.

| Stop | Copies | C triangles | S triangles | Unbatched C + S calls | Grouped C + S calls | Kit groups | Shared texture bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| close | 1 | 21,478 | 20,684 | 8 + 5 | 6 + 3 | 2 | 3,145,724 |
| close | 12 | 45,830 | 45,036 | 21 + 18 | 18 + 15 | 14 | 3,145,724 |
| close | 48 | 82,449 | 81,655 | 64 + 61 | 55 + 52 | 51 | 3,145,724 |
| mid | 1 | 15,214 | 14,420 | 8 + 5 | 6 + 3 | 2 | 786,428 |
| mid | 12 | 18,662 | 17,868 | 21 + 18 | 18 + 15 | 14 | 786,428 |
| mid | 48 | 26,686 | 25,892 | 64 + 61 | 55 + 52 | 51 | 786,428 |
| map | 1 | 14,228 | 13,434 | 5 + 2 | 5 + 2 | 1 | 0 |
| map | 12 | 14,920 | 14,126 | 18 + 15 | 17 + 14 | 13 | 0 |
| map | 48 | 16,322 | 15,528 | 54 + 51 | 53 + 50 | 49 | 0 |

## Static sweep of Craft

Every endpoint in the scripted display, with the sun map refreshed. The camera resets to the
island centre, then targets the recorded work site, or the fire when no shelter stands.
The same pose is used on both sides. Each row gives the peak on that side.

| Stop | Art | Ticks | Peak tick | C triangles | S triangles | Peak combined | Calls C + S at peak | Above 400k |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Island | original | 127 | 104 | 186,841 | 99,865 | 286,706 | 84 + 73 | 0 |
| Island | hq11 | 127 | 104 | 180,749 | 93,773 | 274,522 | 84 + 73 | 0 |
| Mid | original | 127 | 104 | 261,821 | 102,046 | 363,867 | 62 + 67 | 0 |
| Mid | hq11 | 127 | 118 | 203,663 | 84,667 | 288,330 | 61 + 66 | 0 |
| Close | original | 127 | 104 | 186,744 | 89,591 | 276,335 | 46 + 43 | 0 |
| Close | hq11 | 127 | 118 | 182,650 | 87,610 | 270,260 | 45 + 42 | 0 |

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
| 0 · Island | hq11 | 173,769 | 86,793 | 260,562 | 64 + 53 | 14,813,816 | 107,520 | 251,354 |
| 0 · Mid | original | 188,982 | 79,104 | 268,086 | 36 + 44 | 14,813,816 | 0 | — |
| 0 · Mid | hq11 | 139,537 | 65,991 | 205,528 | 36 + 44 | 15,600,244 | 760,784 | 185,604 |
| 0 · Close | original | 122,776 | 54,340 | 177,116 | 12 + 24 | 14,813,816 | 0 | — |
| 0 · Close | hq11 | 117,916 | 48,494 | 166,410 | 12 + 24 | 17,959,540 | 2,940,692 | 142,876 |
| 79 · Island | original | 182,287 | 95,311 | 277,598 | 79 + 68 | 14,813,816 | 0 | — |
| 79 · Island | hq11 | 176,515 | 89,539 | 266,054 | 80 + 69 | 14,813,816 | 122,852 | 251,558 |
| 79 · Mid | original | 252,220 | 97,101 | 349,321 | 58 + 62 | 14,813,816 | 0 | — |
| 79 · Mid | hq11 | 197,403 | 81,121 | 278,524 | 59 + 63 | 15,600,244 | 863,576 | 297,974 |
| 79 · Close | original | 183,112 | 84,186 | 267,298 | 41 + 36 | 14,813,816 | 0 | — |
| 79 · Close | hq11 | 176,066 | 79,350 | 255,416 | 42 + 37 | 17,959,540 | 3,196,164 | 180,649 |
| 93 · Island | original | 182,425 | 95,449 | 277,874 | 82 + 71 | 14,813,816 | 0 | — |
| 93 · Island | hq11 | 176,713 | 89,737 | 266,450 | 83 + 72 | 14,813,816 | 132,500 | 251,100 |
| 93 · Mid | original | 259,427 | 99,258 | 358,685 | 61 + 65 | 14,813,816 | 0 | — |
| 93 · Mid | hq11 | 202,527 | 83,137 | 285,664 | 62 + 66 | 15,600,244 | 890,840 | 331,534 |
| 93 · Close | original | 182,810 | 85,657 | 268,467 | 45 + 42 | 14,813,816 | 0 | — |
| 93 · Close | hq11 | 175,640 | 80,600 | 256,240 | 46 + 43 | 17,959,540 | 3,240,920 | 186,041 |
| 95 · Island | original | 182,683 | 95,707 | 278,390 | 79 + 68 | 14,813,816 | 0 | — |
| 95 · Island | hq11 | 176,517 | 89,541 | 266,058 | 80 + 69 | 14,813,816 | 140,460 | 251,278 |
| 95 · Mid | original | 260,277 | 100,108 | 360,385 | 58 + 62 | 14,813,816 | 0 | — |
| 95 · Mid | hq11 | 201,993 | 82,603 | 284,596 | 59 + 63 | 15,600,244 | 944,988 | 333,164 |
| 95 · Close | original | 186,138 | 88,985 | 275,123 | 42 + 39 | 14,813,816 | 0 | — |
| 95 · Close | hq11 | 178,028 | 82,988 | 261,016 | 43 + 40 | 17,959,540 | 3,472,868 | 194,175 |
| 115 · Island | original | 186,581 | 99,605 | 286,186 | 83 + 72 | 14,813,816 | 0 | — |
| 115 · Island | hq11 | 180,453 | 93,477 | 273,930 | 83 + 72 | 14,813,816 | 120,200 | 251,007 |
| 115 · Mid | original | 260,965 | 101,190 | 362,155 | 61 + 66 | 14,813,816 | 0 | — |
| 115 · Mid | hq11 | 203,105 | 84,109 | 287,214 | 61 + 66 | 15,600,244 | 866,620 | 330,961 |
| 115 · Close | original | 185,332 | 88,179 | 273,511 | 45 + 42 | 14,813,816 | 0 | — |
| 115 · Close | hq11 | 177,978 | 82,938 | 260,916 | 45 + 42 | 17,959,540 | 3,307,720 | 183,228 |
| 118 · Island | original | 186,709 | 99,733 | 286,442 | 83 + 72 | 14,813,816 | 0 | — |
| 118 · Island | hq11 | 180,467 | 93,491 | 273,958 | 83 + 72 | 14,813,816 | 120,840 | 251,184 |
| 118 · Mid | original | 261,441 | 101,666 | 363,107 | 61 + 66 | 14,813,816 | 0 | — |
| 118 · Mid | hq11 | 203,663 | 84,667 | 288,330 | 61 + 66 | 15,600,244 | 905,932 | 332,988 |
| 118 · Close | original | 186,392 | 89,239 | 275,631 | 45 + 42 | 14,813,816 | 0 | — |
| 118 · Close | hq11 | 182,650 | 87,610 | 270,260 | 45 + 42 | 17,959,540 | 3,654,636 | 192,868 |
| 126 · Island | original | 181,539 | 94,563 | 276,102 | 76 + 65 | 14,813,816 | 0 | — |
| 126 · Island | hq11 | 175,345 | 88,369 | 263,714 | 76 + 65 | 14,813,816 | 119,824 | 251,316 |
| 126 · Mid | original | 255,967 | 96,586 | 352,553 | 53 + 59 | 14,813,816 | 0 | — |
| 126 · Mid | hq11 | 198,931 | 80,329 | 279,260 | 53 + 59 | 15,600,244 | 932,864 | 335,122 |
| 126 · Close | original | 180,554 | 83,401 | 263,955 | 37 + 34 | 14,813,816 | 0 | — |
| 126 · Close | hq11 | 180,370 | 85,330 | 265,700 | 37 + 34 | 17,959,540 | 3,856,704 | 205,573 |
| 79 · Wide | original | 572,403 | 130,058 | 702,461 | 79 + 68 | 14,813,816 | 0 | — |
| 79 · Wide | hq11 | 388,915 | 112,697 | 501,612 | 80 + 69 | 15,600,244 | 863,576 | 253,683 |
| 126 · Wide | original | 570,769 | 128,424 | 699,193 | 76 + 65 | 14,813,816 | 0 | — |
| 126 · Wide | hq11 | 387,075 | 110,857 | 497,932 | 76 + 65 | 15,600,244 | 932,864 | 253,654 |

Each panorama uses the following native Mid panels. Rows count individual views.
Tiles are numbered from the top left. Empty sea still draws water.

| Tick · x · y | Old C + S triangles | New C + S triangles | Old C + S calls | New C + S calls | Changed px |
|---|---:|---:|---:|---:|---:|
| 79 · 0 · 0 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 79 · 0 · 1 | 87,476 + 8,656 | 85,642 + 2,108 | 7 + 11 | 7 + 11 | 1,341 |
| 79 · 0 · 2 | 92,809 + 9,559 | 89,722 + 2,958 | 13 + 17 | 13 + 17 | 26,285 |
| 79 · 0 · 3 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 79 · 1 · 0 | 104,304 + 5,107 | 97,208 + 3,848 | 18 + 17 | 18 + 17 | 52,324 |
| 79 · 1 · 1 | 147,749 + 79,015 | 112,918 + 66,199 | 26 + 53 | 26 + 54 | 169,652 |
| 79 · 1 · 2 | 189,596 + 90,108 | 146,528 + 75,952 | 27 + 55 | 27 + 56 | 531,912 |
| 79 · 1 · 3 | 97,180 + 8,752 | 89,872 + 6,535 | 18 + 22 | 18 + 22 | 20,045 |
| 79 · 2 · 0 | 114,938 + 6,582 | 105,320 + 5,280 | 17 + 19 | 17 + 19 | 96,800 |
| 79 · 2 · 1 | 219,953 + 97,721 | 168,747 + 81,848 | 30 + 60 | 30 + 61 | 675,665 |
| 79 · 2 · 2 | 291,405 + 88,838 | 225,589 + 79,049 | 60 + 53 | 61 + 54 | 606,707 |
| 79 · 2 · 3 | 132,167 + 10,327 | 112,942 + 7,812 | 19 + 20 | 19 + 20 | 208,413 |
| 79 · 3 · 0 | 84,594 + 2,216 | 84,594 + 1,076 | 2 + 3 | 2 + 3 | 0 |
| 79 · 3 · 1 | 97,229 + 10,257 | 93,234 + 7,873 | 14 + 22 | 14 + 22 | 45,175 |
| 79 · 3 · 2 | 99,180 + 63,836 | 92,804 + 55,960 | 17 + 42 | 17 + 43 | 59,718 |
| 79 · 3 · 3 | 84,594 + 1,848 | 84,594 + 722 | 2 + 3 | 2 + 3 | 0 |
| 126 · 0 · 0 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 126 · 0 · 1 | 87,476 + 8,656 | 85,642 + 2,108 | 7 + 11 | 7 + 11 | 1,345 |
| 126 · 0 · 2 | 92,809 + 9,559 | 89,722 + 2,958 | 13 + 17 | 13 + 17 | 26,280 |
| 126 · 0 · 3 | 84,594 + 0 | 84,594 + 0 | 2 + 0 | 2 + 0 | 0 |
| 126 · 1 · 0 | 104,304 + 5,107 | 97,208 + 3,848 | 18 + 17 | 18 + 17 | 52,315 |
| 126 · 1 · 1 | 147,749 + 76,593 | 112,918 + 63,571 | 26 + 48 | 26 + 48 | 169,221 |
| 126 · 1 · 2 | 189,596 + 88,474 | 146,528 + 74,112 | 27 + 52 | 27 + 52 | 531,437 |
| 126 · 1 · 3 | 97,180 + 9,146 | 89,872 + 6,929 | 18 + 23 | 18 + 23 | 20,041 |
| 126 · 2 · 0 | 114,938 + 6,582 | 105,320 + 5,280 | 17 + 19 | 17 + 19 | 96,723 |
| 126 · 2 · 1 | 219,953 + 95,299 | 168,747 + 79,220 | 30 + 55 | 30 + 55 | 674,937 |
| 126 · 2 · 2 | 289,771 + 87,204 | 223,749 + 77,209 | 57 + 50 | 57 + 50 | 610,701 |
| 126 · 2 · 3 | 132,167 + 11,115 | 112,942 + 8,600 | 19 + 22 | 19 + 22 | 208,171 |
| 126 · 3 · 0 | 84,594 + 2,216 | 84,594 + 1,076 | 2 + 3 | 2 + 3 | 0 |
| 126 · 3 · 1 | 97,229 + 10,257 | 93,234 + 7,873 | 14 + 22 | 14 + 22 | 45,171 |
| 126 · 3 · 2 | 99,180 + 60,622 | 92,804 + 52,540 | 17 + 36 | 17 + 36 | 59,693 |
| 126 · 3 · 3 | 84,594 + 2,242 | 84,594 + 1,116 | 2 + 4 | 2 + 4 | 0 |
