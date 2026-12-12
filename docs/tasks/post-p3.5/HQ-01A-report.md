# HQ-01A | Tidekeeper's cottage

An original scale model study for Copper Cove. [Task](HQ-01A.md) · [Plan](HQ-plan.md).

**My pick for further work is the Mid roof with individual tile faces.** The Close model earns its cost in a still of the window, door or flue. At the normal play distance most of the extra geometry is invisible. The stepped-strip experiment saved triangles but lost the pattern of laid tiles.

**VIS-10 is on the left and A on the right throughout.** Start at native scale with [Cycles and Ella](evidence/HQ-01A/cycles-scale.webp), [Three.js and Ella](evidence/HQ-01A/three-scale.webp), [Mid in Cycles](evidence/HQ-01A/cycles-mid.webp), [Mid in Three.js](evidence/HQ-01A/three-mid.webp) and [Copper Cove](evidence/HQ-01A/cove-close-day.webp). Each image compares assets in one renderer. Keep the same half when examining how the result changes between renderers.

## Looking before building

- [VIS-10's plate](evidence/VIS-10/plate-shore-cottage.webp) has an excellent three-colour read at distance. In [the resident view](evidence/VIS-10/shore_cottage.webp) I lose the short tile joints first. The narrow bar across the pane, flattened sill and bright spots on the shutters all compete for the same depth. The baseline code in `village/cottage.py` recolours a continuous town slope. At Mid the bevels alone cannot carry a row of shadows.
- [Ron Hoess's paperclay roof](https://thewonderofminiatures.home.blog/2013/01/24/roofs/) and [Pat Thomas's miniature shingles](https://thomasopenhouse.com/tips_shingles.html) helped with the order of construction. Set a gauge, back the joints with something dark, lift the first row and stagger the rest. Let individual toes move a little while the horizontal line stays true. This is the first area to inspect from above and in profile.
- [Javaria Ahmad's porcelain](https://www.ceramicsnow.org/artworks/javaria-ahmad-selected-works-2021-2024/) shows how cut slabs, repeated by hand, can keep precise corners and still look tender. Use the widest radius on the masonry arris, a small edge roll on the fired lip, a narrow plane of light on sawn wood.
- [Brian Nguyen's Blender house breakdown](https://80.lv/articles/creating-a-stylized-fantasy-house-in-blender-and-3dcoat) makes a case for solving the whole roof from several angles early. I want the gable and the back to stand up to a rotated view. [Felix Hernandez's tabletop photography](https://www.lensrentals.com/blog/2018/07/customer-stories-making-worlds-on-a-tabletop-with-felix-hernandez/) uses extended focus to hold a miniature together. Keep the depth readable by building reveals and overlaps under the shared camera.
- The plan identifies [Khazix0918's space elevator and Qingming studies](https://x.com/Khazix0918/status/2131543712190837060). I could not inspect the original X media or meshes. I used the plan's observations and [a secondary account](https://doc.gpt88.cc/ne/docs/blog/gpt-6-3-astra-qingming-blender-review/) as workflow prompts only. Test the big scale relationship in stills, revisit regular spacing, then inspect one lived-in detail from several directions. No imported artwork, traced shapes or external materials.

## Art brief

A fisher's house with a roof like overlapping blue-green scales. Preserve the broad gable, low orange ridge, left chimney, two pools of warm window light and centre entrance. Fit the original three-by-two plot, ground at zero, front along Blender −Y (glTF +Z). Keep the plate near 1.5 tiles, the ridge near 2.7 and the flue near 3.3. A one-tile resident should fit through the door with headroom.

From far away read blue, a narrow coral line and a pale stack. At street distance see each horizontal course, green shutters and a vermilion door inside a darker frame. At arm's length find the broken edges, pins, a planted sill and fishing gear. Repeat circles sparingly in the gable, door and ridge end. Limit irregularity to the cut edge, placement and pigment of individual parts. Leave the frame plumb. Use dry fired slip, limestone, honey boards and smaller patches of satin paint, warm glass and burnished brass.

The [design sheet](evidence/HQ-01A/blockout.webp) shows front, right side, street three-quarter and top in that order. These are exploratory massing views using HQ-00's studio and day lights. The elevations and plan are extra directions for design only. The eave nearly swallowed the opening heads from above. The final door light sits at 0.915 and the main sill at 0.426. The original opens its door inwards. I closed this one to give the hinges, latch and port a clear read. Its two shallow steps and box garden project beyond the plot like other trim. The wall lines stay on the centred 3 × 2 lot. Close extents including trim are X −1.683 to 1.683, Y 0 to 3.345 and Z −1.232 to 1.364.

## What changed between renders

I made the design decisions from low-sample tests and checked the retained builds again through the shared rig. The gallery uses the latter. Compare the right halves vertically at the same camera and daylight. The left half is always the matched baseline. Each row changes the assembly or its finish. These are art revisions, so they do not identify the individual effect of every detail within an assembly.

| Pass | Look at | Critique and next decision |
|---|---|---|
| 1 · assembly | [Close](evidence/HQ-01A/study-1-close.webp) · [roof](evidence/HQ-01A/study-1-roof.webp) | The separate tabs cast shadows but looked like a sheet of square stamps. Mortar cut straight into the top course. Nick the toes, collar the cap joints and fold an apron over the tiles. |
| 2 · roof | [Close](evidence/HQ-01A/study-2-close.webp) · [roof](evidence/HQ-01A/study-2-roof.webp) · [window](evidence/HQ-01A/study-2-window.webp) | I can count courses right to the verge. The unbroken shutter face, button on the door and flat sill now look unfinished. Split the joinery and give a single sill a purpose. |
| 3 · joinery | [Close](evidence/HQ-01A/study-3-close.webp) · [window](evidence/HQ-01A/study-3-window.webp) | The thin shadows under the louvres and the ring of pins work. I missed an inward bevel in the first pass. The step, sill ends and stones have squared notches where they should roll outwards. |
| 4 · edge profile | [Window](evidence/HQ-01A/study-4-window.webp) | Set an explicit round profile on the bevel and weight the normals towards the large faces. The flat surfaces hold, though the uniformly smooth finish still suggests plastic. |
| 5 · material | [Window](evidence/HQ-01A/study-5-window.webp) | Broader pigment variation plus a fine bump give the paint and wood a dry grain. The warm panes are still very empty. Keep the grain, make a stopped curtain edge, pick out a turn-button and put three cream fish on the planter. |
| 6 · fittings | [Window](evidence/HQ-01A/cycles-window-day.webp) · [chimney](evidence/HQ-01A/cycles-chimney-day.webp) | The latch, tiny eyes and turned bands on the hollow pot pay off up close. A little of the charm goes at Mid. I stopped here so the left sill and vertical siding could stay quiet. |

The [Mid study](evidence/HQ-01A/study-mid.webp) is a separate runtime test at 83.33 device pixels per tile. From top to bottom, the first pass used eight stepped strips per pitch. At 6,840 triangles the roof read like horizontal siding. I rebuilt it with open tile faces and four short returns per toe, dropped hidden backs, simplified circles and combined dry finishes. At 8,344 triangles the stagger came back, but the 0.005-tile joints broke into dots. The last two rows vary **only the gap**, from 0.005 to 0.012 tiles. A nominal one-pixel joint held together better at the same count. At this angle the far slope is almost edge-on, so the eave and ridge carry the silhouette.

## Construction and transfer

The [builder](../../../tools/blender/quality/hq01a/build.py) lays both pitches on a 45° deck. Eight courses alternate 15 whole pieces with 14 plus two halves. The 248 tiles have thickness 0.031, ordinary length 0.273 and exposure 0.20 along the pitch. The final course shortens under the ten barrel caps. A fillet supports the first course. The seeded variation acts on colour, toe cut, tilt and registration, leaving the bond intact. Small bevels are cut into the master geometry, then face areas weight the normals. The frame has cut infill, separate knees and casings, four shuttered windows, two loft lights, a layered threshold, a brick stack and a pierced pot. The planks and masonry overlap inside. This is an exterior miniature with a dark backing, no furnished interior or working mechanisms.

| Stop | Blender pieces / linked masters | VIS-10 triangles | A triangles | A GLB bytes | A material groups |
|---|---:|---:|---:|---:|---:|
| Close | 1,031 / 223 | 5,634 | 153,432 | 4,222,048 | 6 |
| Mid | 570 / 135 | 1,622 | 8,344 | 471,756 | 2 |
| Map | 37 / 18 | 146 | 620 | 37,872 | 2 |

At Close I kept the bevel geometry and split normals. In Blender the tiles and stones pick up position-dependent noise, while wood grain follows local axes. In the [packer](../../../tools/blender/quality/hq01a/pack.py), each primitive has indexed positions, normals and linear RGBA8 vertex pigment. Close bakes 24 short rays per shading point into the pigment for contacts and uses one embedded 512 × 512 RGB PNG normal map, `tooth.png`, shared across four finishes. Glass has a small constant emission. Mid retains the apron, ridge sections, planks, mullions and step but gives up louvres, individual flowers, floats and most hardware. Map rebuilds the mass with a silhouette cap, stack and blocks of colour for the openings. Neither smaller file has textures. No automatic decimation.

Linked masters avoid re-sculpting stock. The GLBs merge by finish. The HQ-00 grid clones the model and shares buffers, so the per-house draws still multiply. A production renderer could instance each finish group across lots. I did not alter the grid to simulate that saving.

## A and B | Looking at the same cottage

The [roof transfer](evidence/HQ-01A/transfer-close.webp) and [window transfer](evidence/HQ-01A/transfer-window.webp) are lossless, unscaled crops. Read down the right column. Top is the assembled Blender collection in Cycles. Middle is its packed GLB back in Cycles with the same lights, camera and sampling. Bottom is that GLB on the Three.js page. The left column repeats the reference with the corresponding renderer. The first transition isolates the export. The second changes the renderer as a whole, including its lighting implementation and tone mapping. It cannot tell us how much of the difference comes from any one shader setting.

- **A, offline.** The eave finally has a dark return underneath each scale. Its shadow breaks around the clipped tips. The terra-cotta collars wrap over the crest and the flue has a real throat. The dry surface goes a little chalky on the stack, and very close to the window the flower petals look folded and angular. The sill shadows, small hinge pins and offsets between frame, putty and pane are worth keeping.
- **Export loss.** The upper two crops have matching contours, including the fish eyes and the hanging leaf. The glaze loses its cloudy colour, the wood loses directional grain and the upper slate edges darken. The normal texture affects light, while the original broad noise also modulated the pigment. Baking contacts at vertices darkens some places twice when Cycles adds bounce and occlusion again. It also interpolates shadow across long flat faces. A small shared pigment map and a separate occlusion channel would be my next material test.
- **B, Chrome.** The slipped tile edges, setbacks, shutter slats and brass latch survive. The sunlit roof looks brighter and the window is a flatter yellow. The page uses ACES at 1.06 with hemisphere fill and PCF shadows. Cycles uses AgX and path-traced light. The amber pane is opaque and emissive in both. Close-up shadow edges can stipple and the foot of the house sits less firmly in the studio. In Copper Cove the point light at night makes my red door quite loud. The simpler VIS-10 house has a quieter palette, a nice open threshold and a much cheaper silhouette. At Map I struggle to prefer either one on detail alone.
- **Distance.** [Forced LOD at the Mid camera](evidence/HQ-01A/forced-mid.webp) holds light, camera, resolution and post fixed. Top to bottom are Close, Mid and Map geometry on both sides. At Mid the port loses its cross and the shutter becomes a panel, but the stagger survives. The Map roof correctly reads as a single mass at island scale and looks bare when forced closer.

### Full frames

Each half is 2,000 × 1,250. Studio pairs include Ella at the shared mark. Copper Cove replaces only the front cottage and leaves the second cottage for context. Compare left to right for the model, use the same column across lights for time of day. Auto-stop changes both viewing distance and LOD. Use the forced plate above to judge the LOD alone. The [shared rig](../../../tools/blender/quality/README.md) controls lighting, framing and resolution. Lens off throughout. Cycles uses OptiX, 64 samples, seed zero and denoising. The design sheet uses four CPU samples. Full frames use WebP compression for the repository allowance. The scale, Mid, transfer and forced crops are lossless.

| Stop | Cycles | Three.js studio | Three.js Copper Cove |
|---|---|---|---|
| Close | [day](evidence/HQ-01A/cycles-close-day.webp) · [dusk](evidence/HQ-01A/cycles-close-dusk.webp) · [night](evidence/HQ-01A/cycles-close-night.webp) | [day](evidence/HQ-01A/three-close-day.webp) · [dusk](evidence/HQ-01A/three-close-dusk.webp) · [night](evidence/HQ-01A/three-close-night.webp) | [day](evidence/HQ-01A/cove-close-day.webp) · [dusk](evidence/HQ-01A/cove-close-dusk.webp) · [night](evidence/HQ-01A/cove-close-night.webp) |
| Mid | [day](evidence/HQ-01A/cycles-mid-day.webp) · [dusk](evidence/HQ-01A/cycles-mid-dusk.webp) · [night](evidence/HQ-01A/cycles-mid-night.webp) | [day](evidence/HQ-01A/three-mid-day.webp) · [dusk](evidence/HQ-01A/three-mid-dusk.webp) · [night](evidence/HQ-01A/three-mid-night.webp) | [day](evidence/HQ-01A/cove-mid-day.webp) · [dusk](evidence/HQ-01A/cove-mid-dusk.webp) · [night](evidence/HQ-01A/cove-mid-night.webp) |
| Map | [day](evidence/HQ-01A/cycles-map-day.webp) · [dusk](evidence/HQ-01A/cycles-map-dusk.webp) · [night](evidence/HQ-01A/cycles-map-night.webp) | [day](evidence/HQ-01A/three-map-day.webp) · [dusk](evidence/HQ-01A/three-map-dusk.webp) · [night](evidence/HQ-01A/three-map-night.webp) | [day](evidence/HQ-01A/cove-map-day.webp) · [dusk](evidence/HQ-01A/cove-map-dusk.webp) · [night](evidence/HQ-01A/cove-map-night.webp) |

| Day inspection | A | B |
|---|---|---|
| Grey clay | [Cycles](evidence/HQ-01A/cycles-grey.webp) | [Three.js](evidence/HQ-01A/three-grey.webp) |
| Wire over grey | [Cycles](evidence/HQ-01A/cycles-wire.webp) | [Three.js](evidence/HQ-01A/three-wire.webp) |
| Roof | [Cycles](evidence/HQ-01A/cycles-roof-day.webp) | [Three.js](evidence/HQ-01A/three-roof-day.webp) |
| Ridge | [Cycles](evidence/HQ-01A/cycles-ridge-day.webp) | [Three.js](evidence/HQ-01A/three-ridge-day.webp) |
| Eaves | [Cycles](evidence/HQ-01A/cycles-eaves-day.webp) | [Three.js](evidence/HQ-01A/three-eaves-day.webp) |
| Window | [Cycles](evidence/HQ-01A/cycles-window-day.webp) | [Three.js](evidence/HQ-01A/three-window-day.webp) |
| Door and step | [Cycles](evidence/HQ-01A/cycles-door-day.webp) | [Three.js](evidence/HQ-01A/three-door-day.webp) |
| Chimney | [Cycles](evidence/HQ-01A/cycles-chimney-day.webp) | [Three.js](evidence/HQ-01A/three-chimney-day.webp) |

## C | First look at a grid

**CONTENDED. All timing values below are provisional and invalid for performance acceptance.** Other HQ work shared the RTX 3070 Laptop GPU. The coordinator will run the idle pass. I made one measurement run and draw no throughput or hardware-tier conclusions from it. Chrome 158.0.8127.108, ANGLE D3D11, 1,600 × 1,000 CSS, DPR 1.25. The [HQ-00 capture](../../../frontend/tests/quality-capture.py) holds a wide Map view, material, day, lens off and all copies in view. It takes a six-second animation-frame sample per cell with a warm shadow pass. Many readings bunch near 165 Hz. They include browser scheduling. No GPU timer was measured.

**CONTENDED timing evidence**. Triangles and calls are whole-frame totals including Ella and the floor. Load is one local GLB fetch and parse with ordinary caching. It omits compilation, upload and neighbours. Mean and p95 are in milliseconds. Treat even the ordering of these timings as provisional.

| Model | LOD | Copies | Triangles | Calls | Load ms | FPS | Mean ms | p95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| VIS-10 | close | 1 | 19,716 | 5 | 12.2 | 165.0 | 6.06 | 6.2 |
| VIS-10 | close | 12 | 81,690 | 16 | 35.4 | 164.8 | 6.07 | 6.1 |
| VIS-10 | close | 48 | 284,514 | 52 | 11.4 | 164.3 | 6.09 | 6.1 |
| VIS-10 | mid | 1 | 15,704 | 5 | 49.8 | 161.8 | 6.18 | 6.2 |
| VIS-10 | mid | 12 | 33,546 | 16 | 17.6 | 155.5 | 6.43 | 6.2 |
| VIS-10 | mid | 48 | 91,938 | 52 | 12.6 | 160.8 | 6.22 | 6.2 |
| VIS-10 | map | 1 | 14,228 | 5 | 48.7 | 164.8 | 6.07 | 6.1 |
| VIS-10 | map | 12 | 15,834 | 16 | 11.2 | 164.0 | 6.10 | 6.1 |
| VIS-10 | map | 48 | 21,090 | 52 | 12.5 | 165.0 | 6.06 | 6.1 |
| A | close | 1 | 167,514 | 10 | 143.7 | 164.7 | 6.07 | 6.2 |
| A | close | 12 | 1,855,266 | 76 | 141.8 | 165.0 | 6.06 | 6.1 |
| A | close | 48 | 7,378,818 | 292 | 141.0 | 77.7 | 12.87 | 18.3 |
| A | mid | 1 | 22,426 | 6 | 63.9 | 145.1 | 6.89 | 6.2 |
| A | mid | 12 | 114,210 | 28 | 18.2 | 157.5 | 6.35 | 6.2 |
| A | mid | 48 | 414,594 | 100 | 10.8 | 165.0 | 6.06 | 6.1 |
| A | map | 1 | 14,702 | 6 | 38.6 | 165.0 | 6.06 | 6.2 |
| A | map | 12 | 21,522 | 28 | 9.1 | 165.0 | 6.06 | 6.1 |
| A | map | 48 | 43,842 | 100 | 8.0 | 165.0 | 6.06 | 6.2 |

Buffer estimates were the same at 1, 12 and 48 copies of each asset. Rig totals count distinct geometry arrays and estimate texture bytes as RGBA8 with mipmaps. They exclude render targets and driver overhead. The studio already has resident textures. The extra 1,398,101 estimated bytes at Close come from the embedded normal map.

| Model | LOD | GLB bytes | Geometries | Textures | Geometry bytes | Texture bytes |
|---|---|---:|---:|---:|---:|---:|
| VIS-10 | close | 173,296 | 4 | 4 | 504,248 | 2,949,120 |
| VIS-10 | mid | 60,308 | 4 | 4 | 391,256 | 2,949,120 |
| VIS-10 | map | 13,200 | 4 | 4 | 344,160 | 2,949,120 |
| A | close | 4,222,048 | 9 | 5 | 4,015,724 | 4,347,221 |
| A | mid | 471,756 | 5 | 4 | 802,084 | 2,949,120 |
| A | map | 37,872 | 5 | 4 | 368,220 | 2,949,120 |

### Phase two proposal

Keep the existing 400,000 scene limit while testing. Forty-eight Mid houses alone cost 400,512 triangles. I would reserve the full Close mesh for an inspection state and test a **single** nearby cottage at full quality as an upper bound. First try a district with 1 Close, 12 Mid and 35 Map copies. I calculate 275,260 house triangles, leaving 124,740 for all other geometry. That mixed scene still needs measurement. Its 100 house draws before batching make per-finish instancing worth testing. I would aim for ten house draws across the three stops if the renderer can batch each finish group. If the rest of Copper Cove needs more space, drop the nearest cottage to Mid first. That releases 145,088 triangles without losing the roof bond. Use the 8,344-triangle, two-group Mid and 620-triangle, two-group Map as trial per-house ceilings and test transitions while panning. The shape change in the porthole and the disappearing garden are likely to pop.

No extra tool, package, add-on or MCP server is proposed. Linked parts plus headless renders and a read-back of the GLB made it possible to see which losses were in the asset itself. The existing Blender, browser and Pillow were sufficient.

## Reproduce

Run from this worktree in a shell with the key cleared. This uses the same seed and collection as the published GLBs. The first command writes the three Blender masters to scratch and the manifest and GLBs to the specimen directory. Direct the export to a second scratch folder to verify without changing the checkout.

```powershell
$env:DEEPSEEK_API_KEY = $null
$env:LIVING_WORLD_TMP = 'F:\li-tmp'
$env:UV_CACHE_DIR = 'F:\uv-cache'
$w = 'F:\li-tmp\hq\HQ-01A'
$env:TEMP = $env:TMP = $env:OPTIX_CACHE_PATH = $env:CUDA_CACHE_PATH = $w
$b = 'E:\Tools\blender-5.2.5-windows-x64\blender.exe'
$a = 'tools/blender/quality/hq01a'
$r = 'tools/blender/quality/rig/render.py'
$m = 'frontend/specimens/quality/hq01a'
& $b -b --factory-startup --python-exit-code 1 -P "$a/build.py" -- --seed 1212 --stage 6 --scratch "$w/publish" --export $m
& $b -b --factory-startup --python-exit-code 1 -P $r -- --input "$w/publish/close-6.blend" --collection Tidekeeper --out $w --task master --engine cycles --view close roof ridge eaves window door chimney
& $b -b --factory-startup --python-exit-code 1 -P $r -- --input "$m/close.glb" --out $w --task packed --engine cycles --view close window
```

For `master`, use each stop's own blend with `--view close`, `mid` or `map` and `--light day dusk night`. Use Close again with `--mode grey wire --view close`. For `baseline`, use the same cameras, modes and lights with `--input frontend/specimens/quality/baseline/manifest.json --task baseline`. Stage 0 builds the mass for `sketch.py -- "$w"`. Stages 1–5 expose the trial construction. The plates retain the actual trial files from the session, including early corner and cap treatments. For the original Mid strip and narrow-gap studies see commits `3a28432` and `b29812c`. Only stage 6 is the release specimen.

Serve the [comparison page](../../../frontend/quality.html) with the locked frontend as in HQ-00. With Vite on port 54281, these are the capture arguments. The measurement command is for the coordinator's separate idle pass, using a new output folder.

```powershell
$c = 'frontend/tests/quality-capture.py'
$url = 'http://127.0.0.1:54281'
python $c --url $url --candidate hq01a --out "$w/views" --images-only --view mid close map --mode material grey wire
python $c --url $url --candidate hq01a --out "$w/detail" --images-only --view roof ridge eaves door window chimney --context studio --light day --mode material
python $c --url $url --candidate hq01a --out "$w/force-close" --images-only --context studio --view mid --mode material --light day --lod close
python $c --url $url --candidate hq01a --out "$w/force-map" --images-only --context studio --view mid --mode material --light day --lod map
python $c --url $url --candidate hq01a --out "$w/idle" --timing-only
```

[plates.py](../../../tools/blender/quality/hq01a/plates.py) takes the scratch root and the evidence directory. `--set cycles`, `three` or `controls` packs the final frames. `--set rounds` needs the retained design and trial folders. The 61 WebPs use 12,421,740 bytes. The GLBs use 4,731,676 bytes including the texture. The [manifest](../../../frontend/specimens/quality/hq01a/manifest.json) is another 544 bytes.
