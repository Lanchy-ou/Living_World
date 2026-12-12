# HQ-07 · The second cottage and the east bank

[Task](HQ-07.md) · [Pilot kit and inventory](HQ-05-report.md) · [Individual plates and measured costs](#static-ledger)

**All three building lots in Copper Cove now use the kit.** The rear house
keeps the second VIS-10 cottage's turn, windows, doorway and chimney. Its
ridge fish, flat canopy, warm shutters and buoy line distinguish it from
Cockle House. The larger village now has six of its nine buildings in the
new set. All four town houses remain one batch because three of them also
stand in that village.

[![Copper Cove at Mid by day, existing board then the complete harbour buildings](evidence/HQ-07/cove-mid-day.webp)](evidence/HQ-07/cove-mid-day.webp)

[![Copper Cove at Mid by night, matched light and view](evidence/HQ-07/cove-mid-night.webp)](evidence/HQ-07/cove-mid-night.webp)

## Four finished lots

| Lot | What to look for |
|---|---|
| [Rear cottage](evidence/HQ-07/rear_cottage.webp) | The tile colours echo the front house. The hood and the broad opening below it also read when the vane disappears at Map. Both cottage lights keep the original position and the kit's night glass. |
| [Smithy](evidence/HQ-07/house_smithy.webp) | The anvil, water trough and outside forge occupy the east yard. The brick throat steps out under the verge. The flue clears the roof. Its dark rim and the hearth remain distinct at Map. |
| [Carpenter](evidence/HQ-07/house_carpenter.webp) | A bench and shavings sit in the deep front bay beside a single hinged leaf. Look along the exposed end grain to the trestle and tied lumber. The smaller stops keep the bench, log and pile. |
| [Barn](evidence/HQ-07/house_barn.webp) | The cart opening and smaller door stay separate. A loft pulley, two loft doors and a wheat plaque identify the trade. The loft, canopy, cart opening and ridge carry the distant read. |

[![Six new buildings at the village river crossing](evidence/HQ-07/village-mid-day.webp)](evidence/HQ-07/village-mid-day.webp)

The current art and the cumulative HQ-05 + HQ-07 version use the original
placement functions at seed 89. Each full frame and each studio pair share
a fixed camera, hour, 1600 × 1000 viewport and 1.25 DPR. The studio plate for
the high barn raises **both** targets 0.57 tile to include the ridge without
changing scale. The drawing buffer shows at least 57 pixels above the ridge
and 75 below the model in both Close masks. The stage uses the HQ-00
projection and no band lens. The native studio crops include the full scale figure when the subject reaches her.
The 18 full pairs are below.

| Board · stop | Day | Dusk | Night |
|---|---|---|---|
| Cove · close | [day](evidence/HQ-07/cove-close-day.webp) | [dusk](evidence/HQ-07/cove-close-dusk.webp) | [night](evidence/HQ-07/cove-close-night.webp) |
| Cove · mid | [day](evidence/HQ-07/cove-mid-day.webp) | [dusk](evidence/HQ-07/cove-mid-dusk.webp) | [night](evidence/HQ-07/cove-mid-night.webp) |
| Cove · map | [day](evidence/HQ-07/cove-map-day.webp) | [dusk](evidence/HQ-07/cove-map-dusk.webp) | [night](evidence/HQ-07/cove-map-night.webp) |
| Village · close | [day](evidence/HQ-07/village-close-day.webp) | [dusk](evidence/HQ-07/village-close-dusk.webp) | [night](evidence/HQ-07/village-close-night.webp) |
| Village · mid | [day](evidence/HQ-07/village-mid-day.webp) | [dusk](evidence/HQ-07/village-mid-dusk.webp) | [night](evidence/HQ-07/village-mid-night.webp) |
| Village · map | [day](evidence/HQ-07/village-map-day.webp) | [dusk](evidence/HQ-07/village-map-dusk.webp) | [night](evidence/HQ-07/village-map-night.webp) |

## Kit changes

- **Open bays and doors.** The earlier doorway only had clearance for two
  shallow leaves. `joinery.py` adds deeper returns and a back wall, a single
  leaf and a wider opening angle for the cart pair. Boards can take a local
  paint colour. Both the open bench bay and the original doors stay on the
  supplied module centres.
- **Thatch.** `pitches.py` uses separate irregular bundles, a ragged eave,
  crossed ridge binding and a less dense back face. Mid separates the rows
  into broader sheaves. Map keeps the stepped profile and ridge. No pass
  uses a decimator. The largest lot, the barn, is 49,632 / 7,008 / 212
  triangles with 2 / 2 / 1 unique primitives.
- **Attachments.** `packing.py`, `publish.py` and `check.py` retain extra
  named transforms beside the door nodes. [The batch audit](../../../tools/blender/quality/hq07/audit.py)
  checks all seven against source modules, including the cart bay, chimney
  and the five work-yard fittings. For both cottages it reads the live
  `coveLayout` transforms, expands every linked part and projects the
  vertices on world Z. A rotated box leaves only 0.000085 tile at Close.
  The actual vertices leave at least **0.321048 / 0.314177 / 0.480011**
  tiles along Z. Neither lot moved.
- **Framing.** The shared `boards.ts` and `street.ts` load a fixture only
  from a selected batch. [HQ-07's fixture](../../../frontend/specimens/quality/hq07/fixture.ts)
  owns the studio adjustment. `capture.py` now rejects a studio mask touching
  the canvas edge. The initial two-storey barn capture demonstrated why that test is needed. The common reader and sheets can stay read-only in later batches.
- **No sheet growth.** The earlier six textures still occupy 3,932,152
  RGBA8 mip bytes all together. A separate build reproduced all 21 earlier
  GLBs and both HQ-05 records exactly. On the daylight Close masks of the
  four new lots, C95 is 104–115 and contrast 44.2–60.6 output codes. The
  original two thatched roofs were more muted. The new roofs stay inside
  the pilot scene's 145 / 65.2 envelope.

## Whole-street interpretation

The unchanged Cove has three buildings and four structural beach pieces.
The kit supplies the three buildings, the hull and the rack. Both original
pier segments and all 65 scatter placements remain visible. The five kit
subjects alone account for 112,880 / 20,174 / 1,764 triangles per pass
before culling and 10 / 10 / 8 shared groups. The complete Cove at Mid
submits **261,502** triangles including the shadow refresh. At Map it
submits **85,894**. Terrain chunks and shadow work are included in the
measured rows below.

The stress boards use a single stop everywhere. At Close both boards exceed
400,000 even with original art. The nine mixed selections keep one subject
at Close over a Mid board. Their refresh totals range from **197,611 to
309,007**, peaking at the mill. The village Mid view reaches 320,302 with
all six kit buildings. A production policy would still need moving frames
and a wider camera sweep. No Watch path has changed.

## Remaining work and estimates

These estimates are for storage and geometry planning. Use the next
batch's actual plate ledger when available.

| Batch | Group | Estimate and basis |
|---|---|---|
| HQ-09 | Four town houses, six market structures, six bridge spans, eight recorded structure states | 24 subjects, 72 GLBs. The four town houses at this batch's mean would cost 140,566 / 20,776 / 1,100 triangles per pass. For the 20 smaller structures, allowing one pilot rack each gives another 116,560 / 36,080 / 4,320. About 23 MB of GLBs together at the same file sizes. |
| HQ-11 | Cove scatter, quay, stepping stones, road cells and edges, walls, fencing, storage and street furniture, plus Watch scatter | About 30 board assets before additional Watch variants. A rack per item projects about 17 MB and 175k / 54k / 6.5k triangles for 30 unique items. Keep frequent road and vegetation pieces much lighter. The six sheet files are already paid for. |

The town quarter can use the existing bays but needs a shop with its entry
on the side and its counter to the front. Use the exact sleeping slots for
the Watch shelter and one recorded site stage at a time. Keep structural
bridges separate from the ford. HQ-11 can read the same materials without
editing an earlier branch's generated files.

## Reproduce

Run from the repository root after the locked frontend setup. The paths below use POSIX
shell notation. Set `R` to a new scratch directory. In this run it was
`F:\li-tmp\hq\hq07`. Blender 5.2.5 LTS (5f2fd03c4701), Node 24.15.0,
pnpm 10.34.9, Python 3.13.5, NumPy 2.3.5, Pillow 12.0 and the installed Playwright
Chrome channel were used. The server binds loopback with Vite env files disabled.
No animation loop, lens, elapsed-frame query or GPU timer runs in this fixture.

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq07/build.py -- --out "$R/a" --scratch "$R/first"
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq07/build.py -- --out "$R/b" --scratch "$R/second"
python -B tools/blender/quality/hq05/check.py frontend/specimens/quality/hq07/ "$R/a"
python -B tools/blender/quality/hq05/check.py "$R/a" "$R/b"
python -B tools/blender/quality/hq05/capture.py --out "$R/verified" --kits hq05 hq07 --grid --focus cove/shore_cottage cove/rear_cottage cove/harbour_beacon village/house_barn village/house_carpenter village/house_smithy village/house_inn village/house_mill village/house_market_hall
python -B tools/blender/quality/hq05/ledger.py --input "$R/verified" --kit hq07 --out "$R/verified-ledger.md"
python -B tools/blender/quality/hq05/plates.py --input "$R/verified" --kit hq07 --out docs/tasks/post-p3.5/evidence/HQ-07
python -B tools/blender/quality/hq07/audit.py
blender -b --factory-startup -t 1 --python-exit-code 1 -P tools/blender/quality/hq05/build.py -- --out "$R/pilot" --scratch "$R/control"
python -B tools/blender/quality/hq05/check.py frontend/specimens/quality/hq05 "$R/pilot"
pnpm --dir frontend exec tsc --ignoreConfig --noEmit --allowImportingTsExtensions --moduleResolution bundler --module esnext --target es2022 --strict --skipLibCheck --types vite/client specimens/quality/hq05/street.ts specimens/quality/hq07/fixture.ts
```

For a live A/B inspection, serve the frontend locally and open
`/specimens/quality/hq05/street.html?kits=hq05,hq07&board=cove&lod=mid&light=day`.
Space switches sides. Change `board` to `village`, `street` or `studio` (add
`&subject=rear_cottage` for the studio). Add `&original` to start on the
old art. The HQ-00 picker also discovers the batch's first lot by its manifest.
Full-kit loads use `kit.json`. No production component imports this reader.

## Static ledger

Adapter: ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 Laptop GPU (0x0000249D) Direct3D11 vs_5_0 ps_5_0, D3D11). All figures below are counters or file sizes.

### Individual lots

Each name opens a matched plate. Read triples in Close / Mid / Map order. The primitive count is the unique mesh primitives in the file. C and S count colour and shadow draws **for that subject alone**, with repeated parts grouped. Triangle counts include every part transform per pass. The last columns compare old → new on the raw daylight Close masks (interior coverage above 250 of 255). C95 is the 95th percentile of max RGB minus min RGB, in 8-bit output codes. Contrast is the standard deviation of 0.2126 R + 0.7152 G + 0.0722 B in the same codes.

| Lot | Triangles | Primitives | C | S | GLB bytes | C95 | Contrast |
|---|---:|---:|---:|---:|---:|---:|---:|
| [rear_cottage](evidence/HQ-07/rear_cottage.webp) | 32,686 / 4,922 / 332 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 2,057,244 / 506,684 / 25,900 | 123 → 115 | 36.1 → 44.3 |
| [house_smithy](evidence/HQ-07/house_smithy.webp) | 33,016 / 4,566 / 296 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 2,082,552 / 470,476 / 23,576 | 125 → 111 | 40.5 → 44.2 |
| [house_carpenter](evidence/HQ-07/house_carpenter.webp) | 25,232 / 4,280 / 260 | 3 / 3 / 2 | 3 / 3 / 2 | 3 / 3 / 2 | 1,841,036 / 469,056 / 21,016 | 95 → 106 | 62.0 → 59.2 |
| [house_barn](evidence/HQ-07/house_barn.webp) | 49,632 / 7,008 / 212 | 2 / 2 / 1 | 2 / 2 / 1 | 2 / 2 / 1 | 3,559,448 / 734,616 / 16,492 | 94 → 104 | 54.4 → 60.6 |

One of each in this batch costs 140,566 / 20,776 / 1,100 triangles per pass and 9,540,280 / 2,180,832 / 86,984 GLB bytes (11,808,096 bytes total).

### Complete scenes

Daylight, 2,000 × 1,250 drawing buffer. Measured at the named camera, including people and terrain. The first paint refreshes the sun. The second reuses its shadow. Subtraction isolates S. Kit bytes count the distinct new GLBs and the exact mip chain of the shared new sheets. Scene textures estimate all referenced maps including the original stage, in RGBA8 with mipmaps where enabled. Targets and driver overhead are separate. Mixed rows put the camera on the selected Close subject and keep the surroundings at Mid. Forced rows use one stop everywhere.

| View | Side | C triangles | S triangles | Sum | C + S calls | Kit GLB bytes | Kit texture bytes | Scene texture estimate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [cove · close](evidence/HQ-07/cove-close-day.webp) | original | 310,173 | 141,989 | 452,162 | 124 + 18 | 0 | 0 | 23,221,589 |
| [cove · close](evidence/HQ-07/cove-close-day.webp) | hq07 | 402,829 | 234,645 | 637,474 | 130 + 24 | 7,022,496 | 3,145,724 | 26,367,317 |
| [cove · mid](evidence/HQ-07/cove-mid-day.webp) | original | 168,309 | 64,371 | 232,680 | 195 + 18 | 0 | 0 | 23,221,589 |
| [cove · mid](evidence/HQ-07/cove-mid-day.webp) | hq07 | 182,720 | 78,782 | 261,502 | 201 + 24 | 1,811,316 | 786,428 | 24,008,021 |
| [cove · map](evidence/HQ-07/cove-map-day.webp) | original | 54,997 | 28,753 | 83,750 | 53 + 18 | 0 | 0 | 23,221,589 |
| [cove · map](evidence/HQ-07/cove-map-day.webp) | hq07 | 56,069 | 29,825 | 85,894 | 57 + 22 | 111,716 | 0 | 23,221,589 |
| [village · close](evidence/HQ-07/village-close-day.webp) | original | 296,862 | 157,036 | 453,898 | 95 + 31 | 0 | 0 | 16,143,701 |
| [village · close](evidence/HQ-07/village-close-day.webp) | hq07 | 460,990 | 321,252 | 782,242 | 100 + 37 | 14,039,496 | 3,145,724 | 19,289,429 |
| [village · mid](evidence/HQ-07/village-mid-day.webp) | original | 188,191 | 91,229 | 279,420 | 173 + 31 | 0 | 0 | 16,143,701 |
| [village · mid](evidence/HQ-07/village-mid-day.webp) | hq07 | 208,632 | 111,670 | 320,302 | 179 + 37 | 3,587,992 | 786,428 | 16,930,133 |
| [village · map](evidence/HQ-07/village-map-day.webp) | original | 100,032 | 63,078 | 163,110 | 59 + 31 | 0 | 0 | 16,143,701 |
| [village · map](evidence/HQ-07/village-map-day.webp) | hq07 | 100,680 | 63,726 | 164,406 | 64 + 36 | 155,756 | 0 | 16,143,701 |
| shore_cottage · mixed | original | 105,491 | 68,383 | 173,874 | 110 + 19 | 0 | 0 | 23,221,589 |
| shore_cottage · mixed | hq07 | 159,770 | 123,616 | 283,386 | 115 + 24 | 4,378,748 | 3,932,152 | 27,153,749 |
| rear_cottage · mixed | original | 91,396 | 68,383 | 159,779 | 90 + 19 | 0 | 0 | 23,221,589 |
| rear_cottage · mixed | hq07 | 127,174 | 106,546 | 233,720 | 95 + 24 | 3,361,876 | 3,932,152 | 27,153,749 |
| harbour_beacon · mixed | original | 108,631 | 68,813 | 177,444 | 108 + 18 | 0 | 0 | 23,221,589 |
| harbour_beacon · mixed | hq07 | 133,452 | 93,634 | 227,086 | 114 + 24 | 2,566,740 | 3,932,152 | 27,153,749 |
| house_barn · mixed | original | 83,365 | 96,647 | 180,012 | 71 + 31 | 0 | 0 | 16,143,701 |
| house_barn · mixed | hq07 | 133,008 | 154,294 | 287,302 | 74 + 38 | 6,412,824 | 3,932,152 | 20,075,861 |
| house_carpenter · mixed | original | 68,782 | 67,087 | 135,869 | 67 + 25 | 0 | 0 | 16,143,701 |
| house_carpenter · mixed | hq07 | 94,296 | 103,315 | 197,611 | 71 + 31 | 4,959,972 | 3,932,152 | 20,075,861 |
| house_smithy · mixed | original | 93,836 | 95,138 | 188,974 | 81 + 30 | 0 | 0 | 16,143,701 |
| house_smithy · mixed | hq07 | 132,288 | 137,275 | 269,563 | 86 + 37 | 5,200,068 | 3,932,152 | 20,075,861 |
| house_inn · mixed | original | 94,936 | 83,609 | 178,545 | 70 + 29 | 0 | 0 | 16,143,701 |
| house_inn · mixed | hq07 | 139,605 | 133,904 | 273,509 | 75 + 35 | 5,706,472 | 3,932,152 | 20,075,861 |
| house_mill · mixed | original | 125,615 | 99,147 | 224,762 | 93 + 31 | 0 | 0 | 16,143,701 |
| house_mill · mixed | hq07 | 166,773 | 142,234 | 309,007 | 99 + 38 | 5,263,764 | 3,932,152 | 20,075,861 |
| house_market_hall · mixed | original | 88,311 | 95,452 | 183,763 | 65 + 31 | 0 | 0 | 16,143,701 |
| house_market_hall · mixed | hq07 | 115,698 | 130,394 | 246,092 | 69 + 37 | 4,436,356 | 3,932,152 | 20,075,861 |

### Repeated parts

The batch cycles in kit order on the Map camera, forcing one stop. Totals cover the whole grid including the same floor and Ella. No motion or lens. A plain mesh per part and the grouped version submit the same triangles.

| Stop | Copies | C triangles | S triangles | Unbatched C + S calls | Grouped C + S calls | Kit groups | Shared texture bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| close | 1 | 46,768 | 45,974 | 12 + 9 | 7 + 4 | 3 | 3,145,724 |
| close | 12 | 435,780 | 434,986 | 127 + 124 | 12 + 9 | 8 | 3,145,724 |
| close | 48 | 1,700,874 | 1,700,080 | 496 + 493 | 12 + 9 | 8 | 3,145,724 |
| mid | 1 | 19,004 | 18,210 | 12 + 9 | 7 + 4 | 3 | 786,428 |
| mid | 12 | 76,410 | 75,616 | 127 + 124 | 12 + 9 | 8 | 786,428 |
| mid | 48 | 263,394 | 262,600 | 496 + 493 | 12 + 9 | 8 | 786,428 |
| map | 1 | 14,414 | 13,620 | 6 + 3 | 6 + 3 | 2 | 0 |
| map | 12 | 17,382 | 16,588 | 25 + 22 | 11 + 8 | 7 | 0 |
| map | 48 | 27,282 | 26,488 | 88 + 85 | 11 + 8 | 7 | 0 |
