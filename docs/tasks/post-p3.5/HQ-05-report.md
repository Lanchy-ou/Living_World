# HQ-05 · Cockle House and its neighbours

[Task card](HQ-05.md) · [Owner choice](HQ-04.md) · [Static ledger](#static-ledger) · [Inventory](#appendix--original-geometry-and-placements)

**The daylight rebuild matches HQ-04 at all three stops.** The new amber glass
brings back the original Cove's night brightness. All seven pilot subjects share
one set of maps. The two buildings that touch in the 16 × 12 village can now sit
side by side without the mill wall passing through the inn windows.

[![Copper Cove at Mid, original on the left and pilot on the right](evidence/HQ-05/cove-mid-day.webp)](evidence/HQ-05/cove-mid-day.webp)

## Which street?

The production Watch renderer consumes recorded 64 × 64 islands. None of the
three bundled replays places a town house. The independent VIS-10 Cove has
**two cottage lots and one beacon**, already including Cockle House.
The larger ART village has nine buildings and no Cockle House. The 12 × 12
town street has four. The appendix reads the real placement functions and
all replay ticks. It gives source files, geometry, transforms, counts and
calls, including the dormant states of Watch building-like props.

Adding three other house types to the Cove would move or invent lots. I kept
the board intact. On it I rebuilt the front cottage, harbour beacon, suspended
net rack and broken hull. The second cottage, both quay sections and all
scatter remain as they were. For three actual neighbouring buildings of
different types I used the inn, watermill and open market hall on the village's
west bank. Both sides use seed 89, the Cove's own seed. The standalone village
and street otherwise default to 9. The HQ-00 scale reference Ella and the
Cove's Hana appear on both sides. No replay, world placement or public asset
changed.

[![The same seed and river with the three west-bank lots replaced](evidence/HQ-05/village-mid-day.webp)](evidence/HQ-05/village-mid-day.webp)

### Read the plates

Each pair uses the original on the left and the candidate on the right.
The individual lot links in the ledger contain day, dusk and night rows with
Close, Mid and Map crops at their native scale. The following whole frames
preserve the HQ-00 orthographic heights of 6.5, 15 and 56 tiles and the
28° / 45° camera. The stage uses 1600 × 1000 CSS pixels, DPR 1.25, the
reduced-motion path and hours 14, 20.5 and 23. The Cove keeps its path inlay
and practical lights. The village uses its own layout on a river surround
extended to the frame. The centre Close views are crops of those streets.
Use the individual plates to inspect every door.

| Board · stop | Day | Dusk | Night |
|---|---|---|---|
| Cove · close | [day](evidence/HQ-05/cove-close-day.webp) | [dusk](evidence/HQ-05/cove-close-dusk.webp) | [night](evidence/HQ-05/cove-close-night.webp) |
| Cove · mid | [day](evidence/HQ-05/cove-mid-day.webp) | [dusk](evidence/HQ-05/cove-mid-dusk.webp) | [night](evidence/HQ-05/cove-mid-night.webp) |
| Cove · map | [day](evidence/HQ-05/cove-map-day.webp) | [dusk](evidence/HQ-05/cove-map-dusk.webp) | [night](evidence/HQ-05/cove-map-night.webp) |
| Village · close | [day](evidence/HQ-05/village-close-day.webp) | [dusk](evidence/HQ-05/village-close-dusk.webp) | [night](evidence/HQ-05/village-close-night.webp) |
| Village · mid | [day](evidence/HQ-05/village-mid-day.webp) | [dusk](evidence/HQ-05/village-mid-dusk.webp) | [night](evidence/HQ-05/village-mid-night.webp) |
| Village · map | [day](evidence/HQ-05/village-map-day.webp) | [dusk](evidence/HQ-05/village-map-dusk.webp) | [night](evidence/HQ-05/village-map-night.webp) |

## Controls

- [Daylight identity](evidence/HQ-05/identity.webp) shows the old and new
  Cockle. The audit compares every typed vertex and index stream, materials
  and all six embedded PNGs before removing the duplicated image bytes from
  each GLB. Separately, the full 2,000 × 1,250 RGB buffers matched exactly in
  all three studio views. Lossless plate, reduced Mid thumbnail. SHA-256
  prefixes in Close, Mid, Map order are `6502fd8362b423b6`,
  `7e81981353857786` and `6009d4301806a176`.
- [Door and night controls](evidence/HQ-05/threshold.webp) place the original
  beside HQ-04 and the kit. Head-on, the ajar leaf still reads nearly closed.
  The angled street view shows the gap. It retains its −0.69 radian hinge
  turn to preserve the approved silhouette. The later houses can use deeper
  reveals and two leaves. The threshold, front axis and step stay anchored.
- In the identical 920 × 730 night crop, 99th-percentile output luma was
  **222.2 → 178.1 → 223.1**. The crop includes part of the unchanged rear
  cottage. Respectively 15,312, 4,280 and 12,969 pixels exceeded 200.
  The study sets the window emission to 1.65 times linear (1, 0.42, 0.085)
  at night only. The beacon gallery uses 3.4 above height 2.8. Its shaft
  ports remain unlit. No Watch light or shader changed.

## Kit

| Part | Source and use |
|---|---|
| Stock | [kit.py](../../../tools/blender/quality/hq05/kit.py) extends HQ-01C's `Bench` with straight and sloping timber, bent cord, hoops, turned bodies, studs, linked assemblies and seeded pigments. HQ-04's `cottage.py` and `roof.py` assemble the reference directly in the same order. |
| Roof | [pitches.py](../../../tools/blender/quality/hq05/pitches.py) keeps HQ-01A's individual courses, ridge collars, verges and spaced supports. It adds tapered hip tiles, straw bundles, lean-to boards and a copper cap. The gable's rear can use the cheaper HQ-04 lap at Mid. |
| Openings | [joinery.py](../../../tools/blender/quality/hq05/joinery.py) assembles the original catalogue bays, stone and board walling, gables, posts, sashes, slatted shutters, planter, sill, paired doors, cart door, stone step, stack and cornice brackets. |
| Subjects | [seafront.py](../../../tools/blender/quality/hq05/seafront.py) carries the original lighthouse stripes, ring walk, floats and net knots, clinker strakes and missing rail. [west.py](../../../tools/blender/quality/hq05/west.py) adds a crescent inn sign, benches, a wheel and flour sacks, then a ten-post hip hall. Use the original `modules` and doors for bay positions. |
| Material | HQ-04's `kiln.py` supplies the sheet layout and calls HQ-01B's `relief.py` to bake normal and horizon information. HQ-01C's `slip.py` writes the images. The reference retains its double-sided materials. Glass stays a separate material. |
| Files | [publish.py](../../../tools/blender/quality/hq05/publish.py) and [packing.py](../../../tools/blender/quality/hq05/packing.py) write linked GLB nodes, part hashes, door transforms and a machine-readable [kit record](../../../frontend/specimens/quality/hq05/kit.json) with script, licence, seed, stops, SHA-256 and sizes. |

### Stop and clearance rules for this study

1. Start at Map. Keep the mass, roof break, door values, two-tone silhouette
   and the feature that explains the job, such as the wheel or lantern. Use
   coloured geometry and no textures. At Mid give the street-facing eaves real
   laps, retain deep frames and a recognizable sign or shutter. At Close add
   softened edges, collars, hinge pins, continuous seams and the small joinery.
   These are separate builds. The pilot meets the HQ-04 study targets of
   60,000 / 8,000 / 700 triangles and at most three unique primitives per lot.
2. The lot is a placement contract. Measure overhang separately. The front house
   has the approved Close X extent ±1.7765 and reaches 1.4185 towards the path.
   Preserve that free apron on the original lot. Never assume the 3 × 2
   footprint is the eave envelope. A new shared edge needs its own detail.
   At village X = −3 the inn's east openings are recessed, cornices cut back
   and both roofs shortened at the joint. The minimum separation of transformed
   mesh bounds is 0.001 tile at Close and Mid, 0.016 at Map. The binary audit
   checks both halves. The mill wheel can dip 0.18 below its axle-side ground.
3. Reuse the full trim cell along a piece. At Close the 512² layout has four
   128² tile moulds, a 512 × 64 wood strip, two 256 × 48 borders, 224 × 272
   boards, 144² glass and clay, 96 × 128 metal and 192 × 128 stone. Insets are
   five source pixels. This gives 118 usable samples across a typical 0.267
   tile shingle (about 442 samples per tile) and 502 along a two-tile beam
   (251 per tile). Mid halves both rates. Long pieces intentionally stretch a
   section. The sheet is shared trim, with no unique facade unwrap.
4. Budget **under 4 MiB for the entire kit**. Close uses 512² wash and normal
   plus 256² occlusion/roughness/metalness. Mid uses 256² and 128².
   Complete RGBA8 mip chains cost 3,145,724 + 786,428 = **3,932,152 bytes**
   together. Map adds zero. Six PNGs on disk cost 1,171,970 bytes. Every later
   builder compares its bake with these exact files and reuses their URIs.
   Loader-side material slots share the same Three textures, including ORM
   in three slots. Old clay stamps and render targets are outside this budget.

### Colour and repetition

Keep the brick family around `#c57856`, slate around `#47727b`, sea-green
paint `#447b70`, warm biscuit `#f0d8ae`, dark oak `#805238` and sparing
brass `#dba55d`. On the six original architectural and waterside subjects
beside Cockle, the upper daylight C95 is 145 and luma contrast reaches 65.2
codes. Use those as the scene envelope for this board. The new range is
101–124 and 38.3–53.0. Richness comes from more varied local values and a
cool rim against warm tile. Cockle gains contrast from 36.1 to 45.9 while
its C95 rises by one. These are display-space observations for this study. The night lantern is checked separately.

The master seed is 417. A stable hash of seed and lot name drives local wear
and the selection of tile casts. Linked brackets, posts and stanchions keep
fixed seeds so they can share geometry across buildings. At run time the
first copy retains the reference pigment. Further copies take a low-amplitude
warm or cool shift from the original field noise at their placed centres.
The rear cottage gets its own structural variant in HQ-07.

[instances.ts](../../../frontend/specimens/quality/hq05/instances.ts)
groups by every attribute and index byte, actual material and stop. A shared
part has one geometry and multiple local node transforms. Its final matrix
is the placed lot times the local matrix. Instances receive and cast with
the same group in both passes. Terrain gets spatial groups except at Map.
The controls replace each part with a separate mesh under the same fixture.
At 48 mixed Close lots this reduces 448 + 445 calls to 18 + 15 while
leaving 2,617,166 triangles. The batches save submissions. They cannot
make an all-Close array fit the production geometry limit.

## Whole-island projection

On the actual replays the pilot adds **zero** triangles, draws, GLB bytes
and texture bytes. There is no public or production path to these files.
For planning, use the real paused Watch counters from
[HQ-10 at 4b1d61f](https://github.com/Lanchy-ou/Living_World/blob/4b1d61f7f1a5b87cd6218603d9c7fe80b81c386a/docs/tasks/post-p3.5/HQ-10-report.md).
A conservative additive scenario draws one of each pilot subject in both
passes with no occlusion and no change to the existing ground. It creates
no placement in the app.

| Recorded scene | Measured starting triangles | Added C + S calls | Projected triangles with both passes | Incremental geometry files | Incremental sheet bytes |
|---|---:|---:|---:|---:|---:|
| Showcase 36 · Island | 262,220 | 12 + 12 | 267,836 | 180,488 | 0 |
| Craft 126 · Island | 276,102 | 12 + 12 | 281,718 | 180,488 | 0 |
| Showcase 36 · Mid | 196,119 | 14 + 14 | 265,331 | 3,218,476 | 786,428 |
| Craft 126 · Mid | 365,379 | 14 + 14 | 434,591 | 3,218,476 | 786,428 |

The forced Close Cove and village cost 583,370 and 615,514 triangles.
Their unchanged controls already cost 452,162 and 453,898. Selecting one
Close building over Mid surroundings in the five tested views yielded
220,486–293,810. Keep the 400,000 production cap including refreshed
shadows. Prioritize nearby buildings and lower the detail of the rest,
particularly on busy Craft frames. Even **one** Close Cockle plus six
Mid lots would add 158,880 triangles to a fully visible two-pass frame.
These are design tests in the dev folder. They do not qualify production
for a rule change or a performance pass.

## Rollout by file ownership

| Branch | Exclusive sources and assets | Contents |
|---|---|---|
| HQ-05 | `quality/hq05/` under tools and specimens | Shared sheets, common parts, reader, inventory and seven pilot lots |
| HQ-07 | `quality/hq07/`, with the final shared changes in `hq05/` | The second shore cottage and three east-bank occupations. Lock the common reader after this batch. |
| HQ-09 | `quality/hq09/` only | The four town buildings, remaining fixed market and crossing structures, Watch shelter sequence and campfire states. Overview pairs on recorded and dev islands. |
| HQ-11 | `quality/hq11/` only | Framing props, roads, ford, quay, foliage, boulders, carts, storage and smaller street furniture. |

Each card, report and evidence directory belongs to its own task. When the
reader is frozen, the last two builders can share the same input kit with
no generated file or registry in common. The overnight branches still
follow the requested serial order. New identifiers go in each batch's own
manifest. HQ-06 and HQ-10 own production opt-ins independently. HQ-08
combines the exact commits for timing only.

## Reproduce

Run from the repository root after the locked frontend setup. The paths below use POSIX
shell notation. Set `R` to a new scratch directory. In this run it was
`F:\li-tmp\hq\hq05`. Blender 5.2.5 LTS (5f2fd03c4701), Node 24.15.0,
pnpm 10.34.9, Python 3.13.5, NumPy 2.3.5, Pillow 12.0 and the installed Playwright
Chrome channel were used. The server binds loopback with Vite env files disabled.
No animation loop, lens, elapsed-frame query or GPU timer runs in this fixture.

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq05/build.py -- --out "$R/a" --scratch "$R/first"
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq05/build.py -- --out "$R/b" --scratch "$R/second"
python -B tools/blender/quality/hq05/check.py frontend/specimens/quality/hq05/ "$R/a"
python -B tools/blender/quality/hq05/check.py "$R/a" "$R/b"
python -B tools/blender/quality/hq05/capture.py --out "$R/verified" --kits hq05 --grid --focus cove/shore_cottage cove/harbour_beacon village/house_inn village/house_market_hall village/house_mill
python -B tools/blender/quality/hq05/ledger.py --input "$R/verified" --kit hq05 --out "$R/verified-ledger.md"
python -B tools/blender/quality/hq05/plates.py --input "$R/verified" --kit hq05 --out docs/tasks/post-p3.5/evidence/HQ-05
python -B tools/blender/quality/hq05/inventory.py --out "$R/appendix.md"
python -B tools/blender/quality/hq05/controls.py --input "$R/verified" --out docs/tasks/post-p3.5/evidence/HQ-05
pnpm --dir frontend exec tsc --ignoreConfig --noEmit --allowImportingTsExtensions --moduleResolution bundler --module esnext --target es2022 --strict --skipLibCheck --types vite/client specimens/quality/hq05/street.ts
```

For a live A/B inspection, serve the frontend locally and open
`/specimens/quality/hq05/street.html?kits=hq05&board=cove&lod=mid&light=day`.
Space switches sides. Change `board` to `village`, `street` or `studio` (add
`&subject=shore_cottage` for the studio). Add `&original` to start on the
old art. The HQ-00 picker also discovers the batch's first lot by its manifest.
Full-kit loads use `kit.json`. No production component imports this reader.

## Static ledger

Adapter: ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 Laptop GPU (0x0000249D) Direct3D11 vs_5_0 ps_5_0, D3D11). All figures below are counters or file sizes.

### Individual lots

Each name opens a matched plate. Read triples in Close / Mid / Map order. The primitive count is the unique mesh primitives in the file. C and S count colour and shadow draws **for that subject alone**, with repeated parts grouped. Triangle counts include every part transform per pass. The last columns compare old → new on the raw daylight Close masks (interior coverage above 250 of 255). C95 is the 95th percentile of max RGB minus min RGB, in 8-bit output codes. Contrast is the standard deviation of 0.2126 R + 0.7152 G + 0.0722 B in the same codes.

| Lot | Triangles | Primitives | C | S | GLB bytes | C95 | Contrast |
|---|---:|---:|---:|---:|---:|---:|---:|
| [shore_cottage](evidence/HQ-05/shore_cottage.webp) | 52,172 / 7,338 / 584 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 3,293,732 / 726,300 / 42,296 | 123 → 124 | 36.1 → 45.9 |
| [harbour_beacon](evidence/HQ-05/harbour_beacon.webp) | 19,636 / 4,784 / 460 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 1,047,824 / 292,400 / 16,076 | 136 → 113 | 54.1 → 53.0 |
| [net_rack](evidence/HQ-05/net_rack.webp) | 5,828 / 1,804 / 216 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 401,512 / 139,580 / 16,444 | 114 → 101 | 65.2 → 52.8 |
| [beached_hull](evidence/HQ-05/beached_hull.webp) | 2,558 / 1,326 / 172 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 222,184 / 146,352 / 11,000 | 145 → 110 | 43.8 → 38.3 |
| [house_inn](evidence/HQ-05/house_inn.webp) | 47,380 / 7,794 / 584 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 2,925,632 / 807,152 / 43,544 | 123 → 113 | 46.0 → 43.6 |
| [house_mill](evidence/HQ-05/house_mill.webp) | 36,792 / 6,228 / 384 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 2,285,892 / 610,120 / 26,512 | 123 → 109 | 47.8 → 48.7 |
| [house_market_hall](evidence/HQ-05/house_market_hall.webp) | 24,056 / 5,332 / 408 | 2 / 2 / 2 | 2 / 2 / 2 | 2 / 2 / 2 | 1,344,936 / 496,572 / 24,616 | 126 → 107 | 45.8 → 41.8 |

One of each in this batch costs 188,422 / 34,606 / 2,808 triangles per pass and 11,521,712 / 3,218,476 / 180,488 GLB bytes (14,920,676 bytes total).

### Complete scenes

Daylight, 2,000 × 1,250 drawing buffer. Measured at the named camera, including people and terrain. The first paint refreshes the sun. The second reuses its shadow. Subtraction isolates S. Kit bytes count the distinct new GLBs and the exact mip chain of the shared new sheets. Scene textures estimate all referenced maps including the original stage, in RGBA8 with mipmaps where enabled. Targets and driver overhead are separate. Mixed rows put the camera on the selected Close subject and keep the surroundings at Mid. Forced rows use one stop everywhere.

| View | Side | C triangles | S triangles | Sum | C + S calls | Kit GLB bytes | Kit texture bytes | Scene texture estimate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [cove · close](evidence/HQ-05/cove-close-day.webp) | original | 310,173 | 141,989 | 452,162 | 124 + 18 | 0 | 0 | 23,221,589 |
| [cove · close](evidence/HQ-05/cove-close-day.webp) | hq05 | 375,777 | 207,593 | 583,370 | 128 + 22 | 4,965,252 | 3,145,724 | 26,367,317 |
| [cove · mid](evidence/HQ-05/cove-mid-day.webp) | original | 168,309 | 64,371 | 232,680 | 195 + 18 | 0 | 0 | 23,221,589 |
| [cove · mid](evidence/HQ-05/cove-mid-day.webp) | hq05 | 179,420 | 75,482 | 254,902 | 199 + 22 | 1,304,632 | 786,428 | 24,008,021 |
| [cove · map](evidence/HQ-05/cove-map-day.webp) | original | 54,997 | 28,753 | 83,750 | 53 + 18 | 0 | 0 | 23,221,589 |
| [cove · map](evidence/HQ-05/cove-map-day.webp) | hq05 | 55,883 | 29,639 | 85,522 | 56 + 21 | 85,816 | 0 | 23,221,589 |
| [village · close](evidence/HQ-05/village-close-day.webp) | original | 296,862 | 157,036 | 453,898 | 95 + 31 | 0 | 0 | 16,143,701 |
| [village · close](evidence/HQ-05/village-close-day.webp) | hq05 | 377,670 | 237,844 | 615,514 | 99 + 35 | 6,556,460 | 3,145,724 | 19,289,429 |
| [village · mid](evidence/HQ-05/village-mid-day.webp) | original | 188,191 | 91,229 | 279,420 | 173 + 31 | 0 | 0 | 16,143,701 |
| [village · mid](evidence/HQ-05/village-mid-day.webp) | hq05 | 200,069 | 103,107 | 303,176 | 177 + 35 | 1,913,844 | 786,428 | 16,930,133 |
| [village · map](evidence/HQ-05/village-map-day.webp) | original | 100,032 | 63,078 | 163,110 | 59 + 31 | 0 | 0 | 16,143,701 |
| [village · map](evidence/HQ-05/village-map-day.webp) | hq05 | 100,498 | 63,544 | 164,042 | 62 + 34 | 94,672 | 0 | 16,143,701 |
| shore_cottage · mixed | original | 105,491 | 68,383 | 173,874 | 110 + 19 | 0 | 0 | 23,221,589 |
| shore_cottage · mixed | hq05 | 156,470 | 120,316 | 276,786 | 113 + 22 | 3,872,064 | 3,932,152 | 27,153,749 |
| harbour_beacon · mixed | original | 108,631 | 68,813 | 177,444 | 108 + 18 | 0 | 0 | 23,221,589 |
| harbour_beacon · mixed | hq05 | 130,152 | 90,334 | 220,486 | 112 + 22 | 2,060,056 | 3,932,152 | 27,153,749 |
| house_inn · mixed | original | 94,936 | 83,609 | 178,545 | 70 + 29 | 0 | 0 | 16,143,701 |
| house_inn · mixed | hq05 | 138,597 | 127,270 | 265,867 | 75 + 34 | 4,032,324 | 3,932,152 | 20,075,861 |
| house_market_hall · mixed | original | 88,311 | 95,452 | 183,763 | 65 + 31 | 0 | 0 | 16,143,701 |
| house_market_hall · mixed | hq05 | 114,690 | 121,831 | 236,521 | 69 + 35 | 2,762,208 | 3,932,152 | 20,075,861 |
| house_mill · mixed | original | 125,615 | 99,147 | 224,762 | 93 + 31 | 0 | 0 | 16,143,701 |
| house_mill · mixed | hq05 | 160,139 | 133,671 | 293,810 | 98 + 36 | 3,589,616 | 3,932,152 | 20,075,861 |

### Repeated parts

The batch cycles in kit order on the Map camera, forcing one stop. Totals cover the whole grid including the same floor and Ella. No motion or lens. A plain mesh per part and the grouped version submit the same triangles.

| Stop | Copies | C triangles | S triangles | Unbatched C + S calls | Grouped C + S calls | Kit groups | Shared texture bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| close | 1 | 66,254 | 65,460 | 6 + 3 | 6 + 3 | 2 | 3,145,724 |
| close | 12 | 330,078 | 329,284 | 109 + 106 | 18 + 15 | 14 | 3,145,724 |
| close | 48 | 1,308,980 | 1,308,186 | 448 + 445 | 18 + 15 | 14 | 3,145,724 |
| mid | 1 | 21,420 | 20,626 | 6 + 3 | 6 + 3 | 2 | 786,428 |
| mid | 12 | 71,734 | 70,940 | 109 + 106 | 18 + 15 | 14 | 786,428 |
| mid | 48 | 250,992 | 250,198 | 448 + 445 | 18 + 15 | 14 | 786,428 |
| map | 1 | 14,666 | 13,872 | 6 + 3 | 6 + 3 | 2 | 0 |
| map | 12 | 18,906 | 18,112 | 33 + 30 | 16 + 13 | 12 | 0 |
| map | 48 | 33,330 | 32,536 | 140 + 137 | 16 + 13 | 12 | 0 |

## Appendix · original geometry and placements

Regenerate with `python tools/blender/quality/hq05/inventory.py --out <scratch>/appendix.md` using Python 3.13 and Node 24. The audit checks GLB hashes against the records, reads the GLB index counts and runs the original layout and replay helpers without rendering.

Each listed node has **one primitive per stop**, costing **one colour and one sun-shadow call** per unbatched copy or per instance batch on a shadow refresh. Cached shadows add zero calls. A refresh repeats the listed triangle count for casters. These are whole-layout costs before camera culling. They exclude people, loose items, terrain and post-processing unless a row explicitly includes them.

Mesh bytes sum distinct index and attribute buffer views across all stops of one node. The files below also include metadata, unused variants and individual modules. No listed GLB carries textures. The shared clay stamp in `frontend/src/render3d/material.ts` uses 1,398,100 bytes once per stage (512² RGBA8 with all mip levels). Watch uses a second stamp of that size on the ground. The separate Cove stage adds one 1728² RGBA8 beach stamp (15,925,136 bytes with mipmaps).

| File | Builder | GLB bytes |
|---|---|---:|
| `frontend/public/clay/props.glb` | `tools/blender/props/build.py` | 1,336,536 |
| `frontend/public/clay/library.glb` | `tools/blender/library/build.py` | 4,128,944 |
| `frontend/specimens/clay/village.glb` | `tools/blender/village/build.py` | 4,950,524 |
| `frontend/specimens/clay/town.glb` | `tools/blender/town/build.py` | 3,017,176 |
| `frontend/specimens/clay/biomes.glb` | `tools/blender/biomes/build.py` | 5,837,632 |
| `frontend/specimens/clay/lands.glb` | `tools/blender/lands/build.py` | 11,328,592 |

Under `tools/blender/`, Watch landmarks come from `props/sculpt.py`, structures from `library/structures.py` and deposits from `library/deposits.py`. Town uses `town/houses.py` and `town/street.py`. Village uses `village/buildings.py` with `village/village_catalogue.py`, including `beacon.py` and `cottage.py` for the harbour, `crossings.py` for bridges and ford, `market.py` for the square, `quay.py` for rack and pier, and `hull.py` for the wreck.

### Watch · recorded 64 × 64 islands

The three counts are independent per-node maxima over every recorded tick in `showcase-day1` (0–144), `spring-ridge` (0–18), `craft-scripted` (0–126) under `frontend/public/examples/`. Each listed mesh is drawn individually. The apple row counts visible fruit on trees only. None of these Watch nodes appears in the Cove.

In `frontend/src/render3d/`, `field.ts` and `props.ts` place fruit trees at the recorded centres and shift spring and cave by −0.12 Z, scaling them by 0.78 and 0.64. Spring, cave and apple keep the Close sculpt at Mid. `entities.ts` centres sites and deposits on their recorded tile and turns them toward the camera. These are tile anchors without catalogue lots or door nodes. The shelter is open on all sides. `entityRows.ts` never selects a pot variant. Sleeper slots are transforms on the built shelter.

| Node | Triangles · Close / Mid / Map | Mesh bytes | Day1 / Ridge / Craft |
|---|---:|---:|---:|
| `spring` | 6,550 / 6,550 / 1,309 | 213,874 | 1 / 1 / 1 |
| `cave` | 6,388 / 6,388 / 1,022 | 195,380 | 1 / 1 / 1 |
| `tree_fruit` | 4,082 / 1,428 / 898 | 190,088 | 6 / 6 / 6 |
| `apple` | 394 / 394 / 78 | 13,512 | 7 / 6 / 11 |
| `deposit_clay_bank_full` | 2,978 / 1,340 / 416 | 124,164 | 0 / 1 / 1 |
| `deposit_clay_bank_partial` | 2,484 / 1,116 / 346 | 103,076 | 0 / 0 / 0 |
| `deposit_clay_bank_empty` | 2,236 / 1,006 / 312 | 92,644 | 0 / 0 / 0 |
| `deposit_grass_patch_full` | 4,076 / 1,834 / 570 | 185,520 | 0 / 2 / 2 |
| `deposit_grass_patch_partial` | 3,524 / 1,584 / 492 | 159,760 | 0 / 0 / 0 |
| `deposit_grass_patch_empty` | 3,478 / 1,564 / 486 | 157,648 | 0 / 0 / 0 |
| `deposit_stone_outcrop_full` | 3,156 / 1,419 / 441 | 135,496 | 0 / 1 / 1 |
| `deposit_stone_outcrop_partial` | 1,960 / 882 / 273 | 84,690 | 0 / 0 / 0 |
| `deposit_stone_outcrop_empty` | 1,210 / 544 / 169 | 52,618 | 0 / 0 / 0 |
| `deposit_flint_scatter_full` | 5,730 / 2,578 / 801 | 249,454 | 0 / 2 / 2 |
| `deposit_flint_scatter_partial` | 3,526 / 1,586 / 492 | 151,504 | 0 / 0 / 0 |
| `deposit_flint_scatter_empty` | 1,992 / 896 / 278 | 84,476 | 0 / 0 / 0 |
| `deposit_deadwood_full` | 2,968 / 1,334 / 414 | 129,336 | 0 / 2 / 2 |
| `deposit_deadwood_partial` | 1,400 / 630 / 196 | 60,756 | 0 / 0 / 0 |
| `deposit_deadwood_empty` | 814 / 366 / 111 | 35,266 | 0 / 0 / 0 |
| `deposit_vine_tangle_full` | 4,460 / 2,007 / 604 | 199,306 | 0 / 2 / 2 |
| `deposit_vine_tangle_partial` | 2,754 / 1,239 / 372 | 125,830 | 0 / 0 / 0 |
| `deposit_vine_tangle_empty` | 664 / 298 / 92 | 30,164 | 0 / 0 / 0 |
| `structure_campfire_burning` | 2,540 / 1,142 / 354 | 110,296 | 0 / 0 / 1 |
| `structure_campfire_embers` | 1,702 / 764 / 238 | 75,064 | 0 / 0 / 1 |
| `structure_campfire_out` | 1,316 / 591 / 184 | 57,466 | 0 / 0 / 0 |
| `structure_shelter_site_marked` | 1,264 / 568 / 176 | 55,088 | 0 / 0 / 1 |
| `structure_shelter_site_stocked` | 5,768 / 2,594 / 782 | 255,984 | 0 / 0 / 1 |
| `structure_shelter_site_worked` | 4,760 / 2,142 / 642 | 211,504 | 0 / 0 / 1 |
| `structure_shelter_site_nearly_done` | 5,820 / 2,618 / 770 | 257,088 | 0 / 0 / 1 |
| `structure_shelter_built` | 5,158 / 2,320 / 698 | 224,336 | 0 / 0 / 1 |

Craft ticks include `campfire_burning` 79–92, `campfire_embers` 93–95, `shelter_site_marked` 93–94, `shelter_site_stocked` 95–114, `shelter_site_worked` 115–117, `shelter_site_nearly_done` 118–119, `shelter_built` 120–126. Each site has one stage at a time. The following totals use one actual tick per replay.

| Replay · final tick | Meshes | Triangles per pass · Close / Mid / Map | Colour / shadow calls |
|---|---:|---:|---:|
| showcase-day1 · 144 | 14 | 39,794 / 23,870 / 8,187 | 14 / 14 |
| spring-ridge · 18 | 23 | 80,002 / 41,741 / 13,744 | 23 / 23 |
| craft-scripted · 126 | 30 | 87,524 / 46,425 / 14,910 | 30 / 30 |

### Development boards · all assembled buildings and street pieces

Counts run in order of Copper Cove, 16 × 12 village and 12 × 12 street, all at seed 89. This is Cove’s seed. The village and street pages default to 9. Watch places zero of every row below. Each board is independent. The generated MAP-01 demo, module galleries and the HQ studio grids are separate layouts.

Lots use catalogue tiles, including any yard. A zero dimension marks an edge or corner. Each door gives local X right, Y toward the back, Z up and outward turn in degrees. The GLB maps these to (X, Z, −Y) with +Z facing the street at turn zero. Props inside merged houses already contribute to their house geometry.

| Node | File | Lot | Door(s) | Triangles · Close / Mid / Map | Mesh bytes | Cove / Village / Street |
|---|---|---|---|---:|---:|---:|
| `house_smithy` | village | 4×2 | -0.5, -1, 0, 0 | 9,594 / 2,840 / 158 | 420,632 | 0 / 1 / 0 |
| `house_carpenter` | village | 4×2 | 0.5, -1, 0, 0 | 7,144 / 2,135 / 234 | 315,438 | 0 / 1 / 0 |
| `house_mill` | village | 4×2 | -0.5, -1, 0, 0 | 10,764 / 2,846 / 244 | 478,204 | 0 / 1 / 0 |
| `house_barn` | village | 4×3 | -0.5, -1.5, 0, 0<br>1.5, -1.5, 0, 0 | 7,734 / 2,316 / 194 | 304,104 | 0 / 1 / 0 |
| `house_inn` | village | 4×2 | -0.5, -1, 0.06, 0<br>-0.5, 1, 0.06, 180 | 10,630 / 2,827 / 394 | 490,786 | 0 / 1 / 0 |
| `house_market_hall` | village | 3×2 | -1, -1, 0, 0<br>0, -1, 0, 0<br>1, -1, 0, 0 | 6,026 / 1,803 / 272 | 259,246 | 0 / 1 / 0 |
| `harbour_beacon` | village | 2×2 | 0, -0.9, 0, 0 | 6,216 / 1,774 / 300 | 251,220 | 1 / 0 / 0 |
| `shore_cottage` | village | 3×2 | 0, -1, 0, 0 | 5,634 / 1,622 / 146 | 242,932 | 2 / 0 / 0 |
| `house_cottage` | town | 3×2 | 0, -1, 0, 0 | 9,848 / 2,845 / 130 | 419,618 | 0 / 1 / 1 |
| `house_townhouse` | town | 3×2 | 0, -1, 0.06, 0 | 11,202 / 2,832 / 260 | 509,684 | 0 / 1 / 1 |
| `house_workshop` | town | 4×3 | 0.5, -1.5, 0, 0 | 9,788 / 2,846 / 260 | 413,964 | 0 / 0 / 1 |
| `house_shop` | town | 2×2 | 1, -0.5, 0, 90 | 4,894 / 1,457 / 130 | 210,086 | 0 / 1 / 1 |
| `crossing_timber_s1` | village | 3×1 | — | 1,490 / 444 / 56 | 69,940 | 0 / 0 / 0 |
| `crossing_timber_s2` | village | 4×1 | — | 1,758 / 526 / 72 | 82,976 | 0 / 1 / 0 |
| `crossing_timber_s3` | village | 5×1 | — | 2,026 / 606 / 88 | 96,000 | 0 / 0 / 0 |
| `crossing_stone_s1` | village | 3×1 | — | 3,240 / 971 / 46 | 152,462 | 0 / 0 / 0 |
| `crossing_stone_s2` | village | 4×1 | — | 4,332 / 1,299 / 88 | 210,074 | 0 / 1 / 0 |
| `crossing_stone_s3` | village | 5×1 | — | 5,424 / 1,627 / 130 | 266,806 | 0 / 0 / 0 |
| `ford` | village | 3×1 | — | 1,024 / 380 / 14 | 42,188 | 0 / 1 / 0 |
| `stall_produce` | village | 2×1 | — | 736 / 380 / 20 | 41,776 | 0 / 1 / 0 |
| `trough` | village | 1×1 | — | 184 / 110 / 20 | 12,964 | 0 / 1 / 0 |
| `notice_board` | village | 1×1 | — | 152 / 90 / 20 | 10,252 | 0 / 1 / 0 |
| `market_cross` | village | 1×1 | — | 154 / 92 / 48 | 14,764 | 0 / 1 / 0 |
| `quay_pier` | village | 2×1 | — | 1,490 / 356 / 58 | 59,784 | 2 / 0 / 0 |
| `net_rack` | village | 2×1 | — | 1,386 / 373 / 54 | 58,238 | 1 / 0 / 0 |
| `beached_hull` | village | 2×1 | — | 1,354 / 372 / 46 | 48,872 | 1 / 0 / 0 |
| `well` | town | 1×1 | — | 804 / 378 / 28 | 39,420 | 0 / 1 / 1 |
| `stall` | town | 2×1 | — | 540 / 323 / 16 | 32,954 | 0 / 0 / 2 |
| `handcart` | town | 2×1 | — | 884 / 379 / 16 | 39,594 | 0 / 1 / 1 |
| `barrels` | town | 1×1 | — | 636 / 380 / 30 | 29,476 | 0 / 1 / 1 |
| `crates` | town | 1×1 | — | 450 / 270 / 30 | 55,780 | 0 / 0 / 1 |
| `bench` | town | 1×1 | — | 172 / 102 / 10 | 9,744 | 0 / 0 / 1 |
| `lamp_post` | town | 1×1 | — | 162 / 96 / 22 | 15,720 | 0 / 0 / 1 |
| `signpost` | town | 1×1 | — | 184 / 110 / 18 | 13,512 | 0 / 0 / 1 |
| `fence` | town | 1×0 | — | 176 / 105 / 14 | 11,770 | 0 / 0 / 3 |
| `fence_gate` | town | 1×0 | — | 216 / 129 / 14 | 13,154 | 0 / 0 / 1 |
| `fence_post` | town | 0×0 | — | 34 / 20 / 10 | 2,744 | 0 / 0 / 1 |
| `wall_low` | town | 1×0 | — | 344 / 206 / 6 | 19,776 | 0 / 0 / 4 |
| `wall_low_pier` | town | 0×0 | — | 132 / 79 / 10 | 7,966 | 0 / 0 / 4 |
| `road_paved` | town | 1×1 | — | 282 / 169 / 2 | 15,998 | 0 / 21 / 42 |
| `road_paved_edge` | town | 1×0 | — | 66 / 39 / 2 | 3,922 | 0 / 11 / 17 |
| `road_paved_corner` | town | 0×0 | — | 22 / 12 / 2 | 1,376 | 0 / 2 / 1 |
| `road_dirt` | town | 1×1 | — | 72 / 43 / 2 | 4,102 | 0 / 10 / 5 |
| `road_dirt_edge` | town | 1×0 | — | 32 / 18 / 2 | 2,232 | 0 / 15 / 7 |
| `road_dirt_corner` | town | 0×0 | — | 16 / 8 / 2 | 1,316 | 0 / 4 / 2 |

In `frontend/src/kits/`, `lands/coveLayout.ts` feeds `lands/cove.ts` and `biomes/stage.ts`. Each layer batches by node, including both cottages and both pier sections. `village/layout.ts` feeds `village/scene.ts`, which batches only pier and rack. `town/street.ts` feeds `town/scene.ts`, which places individual meshes. All three use the same stop in both passes. Cove ground receives shadows only.

| Scope | Copies | Triangles · Close / Mid / Map | Colour / shadow calls |
|---|---:|---:|---:|
| Cove · houses | 3 | 17,484 / 5,018 / 592 | 2 / 2 |
| Cove · all listed pieces | 7 | 23,204 / 6,475 / 808 | 5 / 5 |
| Village · houses | 9 | 77,836 / 21,901 / 2,016 | 9 / 9 |
| Village · all listed pieces | 82 | 96,456 / 30,649 / 2,498 | 82 / 82 |
| Street · houses | 4 | 35,732 / 9,980 / 780 | 4 / 4 |
| Street · all listed pieces | 100 | 56,390 / 22,075 / 1,244 | 100 / 100 |
| Cove · additional scatter | 65 | 93,189 / 32,300 / 2,349 | 11 / 11 |
| Cove · ground, colour only | 1,369 | 536,648 / 134,204 / 24,660 | 31 / 0 |
