# HQ-04 · Cockle House

[Brief](HQ-04.md) · [Comparison protocol](HQ-plan.md)

**I would use the 7,338-triangle Mid as the starting point for a street.**
Its seven courses hold up beside Ella. The bent hood distinguishes the door
without needing the red paint that flared under the point light. Reserve
Close for a visit to the doorstep. Keep Map for the full island.

**Every plate reads left to right as VIS-10, C (Mackerel House), HQ-04.**
Compare one column at a time across lights or renderers.

**Rig fix re-capture.** These comparisons supersede the first HQ-04 set.
The merged HQ-00 rig matches the Gate 2 fix at `c3df133`. In Three.js
the VIS-10 column now uses Watch's `clayMaterial()` in material mode.
The old left column showed the GLB's plain matte finish. The corrected
grid also replaces the 165 Hz display intervals with GPU timer queries.

![Three.js at Mid by day. VIS-10, C, Cockle House](evidence/HQ-04/three-material-mid-day.webp)

[Copper Cove by day](evidence/HQ-04/cove-material-mid-day.webp) ·
[Cove at night](evidence/HQ-04/cove-material-close-night.webp) ·
[Cycles with Ella](evidence/HQ-04/cycles-material-close-day.webp) ·
[Three.js with Ella](evidence/HQ-04/three-material-close-day.webp) ·
[At the window](evidence/HQ-04/three-material-window-day.webp)

## Art brief

A fisher has propped the plank door open. Follow the curve over it up to a
little fan of amber glass under a bent copper hood. Carry the same shell
shape down to small impressions in the slates. Give the house the warmth of
a hand-painted clay miniature, with a clean line of shade between its parts.

At Map, keep VIS-10's broad blue-green triangle, clay ridge and pale stack.
At Mid the hood breaks the eave in the centre. The courses should read as
overlaps all the way to the rakes. Keep the warm dark boards and green
shutters quiet beside the other cottage. At Close, reward a look under the
hood and along the sill. Use small edge rolls, a little brass, grain that
follows the cut, a few flowers and fishing tackle left within reach.

### Looking at the three studies

- [A](HQ-01A-report.md) has the clearest construction at the eave. Use real
  laps, caps, returns and a layered reveal. Keep the baseline's open door.
  Aim for oiled wood that can take the Cove night lamp without turning red.
- [B](HQ-01B-report.md) puts pigment in a pressed shell and combs the wet
  clay. Bake the small relief on reusable stock, avoiding a unique unwrap
  and large texture allocation for each house.
- [C](HQ-01C-report.md) is the closest comparison. I like the small roof
  over the door at Mid. Its sharp change of colour between neighbouring
  slates competes with the beacon. Try a narrower range and a curved hood.
  Draw three versions over the same section so a change of distance leaves
  the big shapes in place.

## Building and looking again

The table tracks design revisions in daylight under the same HQ-00 Cycles
rig. Only the subject in the third column changes between rounds. Each
revision can change several parts of that subject. The separate binding
test below isolates two material effects.

| Pass and source | Inspect | What I saw and did next |
|---|---|---|
| 1 · fit · `7815747` | [Close](evidence/HQ-04/r1-close.webp) · [roof](evidence/HQ-04/r1-roof.webp) | The fan reads even from above. The apron floats over two courses like a loose card, the hood cuts a dark notch in the roof, and all the toes look punched from one die. Re-seat the apron on the pitch, fold a saddle around the barrel and vary the corner cuts. |
| 2 · flashing · `a98dbec` | [Close](evidence/HQ-04/r2-close.webp) · [roof](evidence/HQ-04/r2-roof.webp) | The fold ties the two slopes together. Staggering the stone joints helps, but the cowl has a hard highlight. The repeated white streaks in the temporary C finish read like shiny paint. Cut a shallower comb, press just a few tiles and break the highlight with roughness. |
| 3 · firing · `00e4baa` | [Close](evidence/HQ-04/r3-close.webp) · [roof](evidence/HQ-04/r3-roof.webp) | With the same geometry as pass 2 the shadows are still crisp and the little cockles are visible. The doorstep and two empty sills look like a shop display waiting to open. Give the owner tools, plants and something to turn on the sash. |
| 4 · fittings · `32ffd63` | [Close](evidence/HQ-04/r4-close.webp) · [window](evidence/HQ-04/r4-window.webp) · [Mid](evidence/HQ-04/r4-mid.webp) | I can read the knocker and the slats, but the pots look mechanically aligned. The glass is an empty yellow rectangle. At Mid the long ridge turns back into a pipe. Vary the pots, tie back a little linen and return the collars and clipped tile corners to Mid. |
| 5 · final · `003b3f7` | [Close](evidence/HQ-04/cycles-material-close-day.webp) · [window](evidence/HQ-04/cycles-material-window-day.webp) · [Mid](evidence/HQ-04/cycles-material-mid-day.webp) | The leaves sit below the latch and the fan repeats the impressed shell. The roof keeps its stagger without losing the blue mass. I stopped here. Adding ornaments to the left sill would fill the last resting place on the façade. |

The door swings inward about 40° on the right. That leaves a dark wedge
under the fan, visible in the three-quarter view. In the almost head-on
door study the leaf can still look closed because its backing is dark.
There is a shallow recess, no playable interior or moving hardware. The
3 × 2 lot is centred on the origin with ground Y = 0 and street +Z in
glTF. The fittings extend past the wall lines. Close bounds are X ±1.777,
Y 0 to 3.262 and Z −1.284 to 1.418 tiles. Check those clearances before
placing a row against a narrow lane.

## Construction and budgets

[Builder](../../../tools/blender/quality/hq04/build.py) ·
[Manifest](../../../frontend/specimens/quality/hq04/manifest.json) ·
[Binary checks](../../../tools/blender/quality/hq04/check.py)

| Stop | VIS-10 tris | C tris | HQ-04 tris / cap | Primitives | GLB bytes | House texture MiB |
|---|---:|---:|---:|---:|---:|---:|
| Close | 5,634 | 46,452 | 52,172 / 60,000 | 2 | 4,243,412 | 3.00 |
| Mid | 1,622 | 6,692 | 7,338 / 8,000 | 2 | 948,356 | 0.75 |
| Map | 146 | 540 | 584 / 700 | 2 | 42,056 | 0 |

**5,233,824 bytes** of GLBs including six embedded PNGs. Limits were
10 MB total, three draws and 4 MiB per stop. Texture figures use the
rig's RGBA8 estimate with mipmaps, subtracting the 2,949,120 bytes in
HQ-04's texture-free Map scene for Ella. VIS-10 now has its own clay
stamp. Glass and clay share one colour image on HQ-04.

- **A's construction.** Start with a dark deck and a first course that
  stands clear of the fascia. Alternate 14 widths with half starters.
  Each Close slate is a separate solid with a 0.031-tile lip, a 0.007
  nominal joint, about 0.22 exposure and 0.061 extra length on ordinary
  courses. Roll a small bevel around the toe. Fit the return, cap collars,
  metal saddle, shutter knees and deep frames in section. No A mesh or
  generator was copied.
- **B's surface work.** [kiln.py](../../../tools/blender/quality/hq04/kiln.py)
  draws new height fields and uses B's `relief.bake` to integrate local
  visibility, derive tangent normals and find curvature for pigment.
  Press a five-rib shell into one of four slate patches, comb along the
  fall, score a wave on a trim strip and leave pits in the fired pieces.
  The Close wash and normal are 512². Red occlusion, green roughness and
  zero metal share one 256² image. Mid halves each dimension. Contact
  between different pieces comes from short rays baked into vertex
  colour. The shared map sees only its own patch.
- **C's design and tools.** New parts are laid out with C's
  `workshop.Bench`, including its weighted normals and 20-ray contact
  bake. I reused `slip.image`, adapted the export and binary checks, and
  used C's existing half-size sheets as temporary material in passes 1–2.
  The published bake is original. The two early study manifests describe
  intended sheet sizes, so use the final manifest for texture accounting.
  B's `ablation.unbind` supplies the single-binding control.

### What the small maps buy

![Day roof field at original pixel size](evidence/HQ-04/slates.webp)

In the same 340 × 292 daylight patch of the Three.js roof, starting at
(1230, 550) in each frame, the mean spread between the largest and smallest
8-bit RGB channel was **56.9 / 68.1 / 45.3**. Standard deviation of display
luma (0.2126 R + 0.7152 G + 0.0722 B) was **11.8 / 31.2 / 25.3** respectively.
The plain baseline had measured 59.2 and 11.9. Watch clay brings out
fine grain and fingerprints on VIS-10, yet the large bands still run
unbroken across the roof. At Mid its light window bars also blend further
into the glass. The gap in mean channel spread between VIS-10 and HQ-04
falls from 13.9 to 11.6 levels. HQ-04 still has 2.14 times the local
luma variation of VIS-10 and less of it than C. This patch includes
seams. It cannot establish the visual weight of a whole street.

[Full eave](evidence/HQ-04/eaves-full.webp) ·
[Normal binding removed](evidence/HQ-04/eaves-normal.webp) ·
[AO binding removed](evidence/HQ-04/eaves-ao.webp).
Only the third column changes. Against full, removing the normal changed
96,848 of 107,640 pixels by 3.388 channel levels on average across the
whole patch. Removing the AO binding changed 27,493 pixels by only 0.107
levels on average. The full repeat matched every pixel. The patch is
390 × 276 at (1030, 140) in the eaves view. Keep the normal for the lip
and the shell. I would test omitting the horizon bake before spending
more texels on it. This saves bake work only while roughness still uses
the packed sheet. Colour, vertex contacts and geometry stay in both tests.

## A and B · Cycles and Three.js

All three models use their published GLBs in both renderers. Cycles
keeps the embedded finish on VIS-10. The Watch clay shader is specific
to the Three.js material views. Level A here is a 64-sample,
OptiX-denoised Cycles photograph of the deliverable. It
has no extra high-resolution offline mesh. HQ-00 holds every camera,
target, lamp preset and output dimension constant between subjects. Ella
stays at the studio mark. The lens is off. Use the material plates to vary
the light alone, or compare the day modes to change the surface alone.
The automatic stops change camera and mesh together.

| Studio | Cycles | Three.js |
|---|---|---|
| Close | [grey](evidence/HQ-04/cycles-grey-close-day.webp) · [wire](evidence/HQ-04/cycles-wire-close-day.webp) · [day](evidence/HQ-04/cycles-material-close-day.webp) · [dusk](evidence/HQ-04/cycles-material-close-dusk.webp) · [night](evidence/HQ-04/cycles-material-close-night.webp) | [grey](evidence/HQ-04/three-grey-close-day.webp) · [wire](evidence/HQ-04/three-wire-close-day.webp) · [day](evidence/HQ-04/three-material-close-day.webp) · [dusk](evidence/HQ-04/three-material-close-dusk.webp) · [night](evidence/HQ-04/three-material-close-night.webp) |
| Mid | [grey](evidence/HQ-04/cycles-grey-mid-day.webp) · [wire](evidence/HQ-04/cycles-wire-mid-day.webp) · [day](evidence/HQ-04/cycles-material-mid-day.webp) · [dusk](evidence/HQ-04/cycles-material-mid-dusk.webp) · [night](evidence/HQ-04/cycles-material-mid-night.webp) | [grey](evidence/HQ-04/three-grey-mid-day.webp) · [wire](evidence/HQ-04/three-wire-mid-day.webp) · [day](evidence/HQ-04/three-material-mid-day.webp) · [dusk](evidence/HQ-04/three-material-mid-dusk.webp) · [night](evidence/HQ-04/three-material-mid-night.webp) |
| Map | [grey](evidence/HQ-04/cycles-grey-map-day.webp) · [wire](evidence/HQ-04/cycles-wire-map-day.webp) · [day](evidence/HQ-04/cycles-material-map-day.webp) · [dusk](evidence/HQ-04/cycles-material-map-dusk.webp) · [night](evidence/HQ-04/cycles-material-map-night.webp) | [grey](evidence/HQ-04/three-grey-map-day.webp) · [wire](evidence/HQ-04/three-wire-map-day.webp) · [day](evidence/HQ-04/three-material-map-day.webp) · [dusk](evidence/HQ-04/three-material-map-dusk.webp) · [night](evidence/HQ-04/three-material-map-night.webp) |

| Daylight inspection | A | B |
|---|---|---|
| Roof | [Cycles](evidence/HQ-04/cycles-material-roof-day.webp) | [Three.js](evidence/HQ-04/three-material-roof-day.webp) |
| Ridge | [Cycles](evidence/HQ-04/cycles-material-ridge-day.webp) | [Three.js](evidence/HQ-04/three-material-ridge-day.webp) |
| Eaves | [Cycles](evidence/HQ-04/cycles-material-eaves-day.webp) | [Three.js](evidence/HQ-04/three-material-eaves-day.webp) |
| Window | [Cycles](evidence/HQ-04/cycles-material-window-day.webp) | [Three.js](evidence/HQ-04/three-material-window-day.webp) |
| Door and step | [Cycles](evidence/HQ-04/cycles-material-door-day.webp) | [Three.js](evidence/HQ-04/three-material-door-day.webp) |
| Chimney | [Cycles](evidence/HQ-04/cycles-material-chimney-day.webp) | [Three.js](evidence/HQ-04/three-material-chimney-day.webp) |

**Where it works.** The grey eave has many real edges and a readable
underside. In the ridge shot the caps have a thin line of light on either
side of each joint. The amber fan, louvres, studs and pot rims survive
in the browser. The off-centre plants help the repeated window frames.

**Where it falls short.** Chrome hardens the shadow under the copper
hood and almost blacks out the recess. There is visible stippling on
some narrow edges. Cycles gives a softer bounce under the sills and a
gentler red on the caps. HQ-00 uses AgX and path tracing there, ACES at
1.06, hemisphere fill and a 2048² PCF shadow map in Chrome. Those systems
change together, so this comparison cannot assign a fraction of the loss
to any one setting. The window highlights stay painted on, the curtains
look stiff and all the pots repeat the same little studs. Grazing light
shows facets in the hood and a heavy square collar under the chimney.
The cap flecks repeat. Ground shading and vertex AO can double up with
the path-traced shadows.

[Force Close](evidence/HQ-04/mid-close.webp) ·
[Force Mid](evidence/HQ-04/mid-mid.webp) ·
[Force Map](evidence/HQ-04/mid-map.webp) at the same Three.js Mid camera.
Only LOD changes. Mid spends 3,582 triangles on the roof assembly. The
shaped toes and collars are a better use of them than the shutter pins.
The curtains disappear and the shutter rails flatten. The Map blocks
lose their muntins, the round side light, the pot throat and all the
short tile joints. The hood and seven bands survive. Switching to Map
too early would expose that change immediately.

### Copper Cove in Three.js

| Front lot | Day | Dusk | Night |
|---|---|---|---|
| Close | [day](evidence/HQ-04/cove-material-close-day.webp) | [dusk](evidence/HQ-04/cove-material-close-dusk.webp) | [night](evidence/HQ-04/cove-material-close-night.webp) |
| Mid | [day](evidence/HQ-04/cove-material-mid-day.webp) | [dusk](evidence/HQ-04/cove-material-mid-dusk.webp) | [night](evidence/HQ-04/cove-material-mid-night.webp) |
| Map | [day](evidence/HQ-04/cove-material-map-day.webp) | [dusk](evidence/HQ-04/cove-material-map-dusk.webp) | [night](evidence/HQ-04/cove-material-map-night.webp) |

The rig changes only the front house. The second cottage and the beacon
stay on their existing renderer. In daylight I still notice the busier
roof first at Close. At Mid the two roofs sit closer in hue, and the
beacon keeps the brightest red. Dusk nearly hides the floats.

**The biggest correction is at night.** Both VIS-10 cottages now have
bright panes. In the front house's right window, a 16 × 16 patch at
(1040, 820) went from 94.5 to 223.0 mean display luma in the original
lossless Close frames. The old plate understated how much of the scene
is lit glass. The point light catches HQ-04's oak and step without
turning the door red, but its constant weak emission leaves the windows
dim beside the neighbour. I would test Watch's day/night response on
the hybrid panes before repeating this house down a street.

## C · cost of repeating this building

**IDLE at launch.** On the RTX 3070 Laptop GPU, 41 NVIDIA utilisation
readings over 30.274 seconds all showed 0% before the grid. Chrome
158.0.8127.108 used ANGLE D3D11. This is one laptop and one static
studio scene. The preflight cannot guarantee exclusive use for the run.

[The schedule](../../../tools/blender/quality/hq04/timing.py) calls the
HQ-00 capture driver's `show` and the bare page's `quality.measure()`.
Each of three passes shuffles the nine stop/count combinations with
seed 417. Within each combination, the three models rotate through
first, second and third place once each. Each measurement holds the
Map camera, 1600 × 1000 CSS, DPR 1.25, day, material and lens off.
The model is fetched and parsed once to warm it, then loaded again.

I verified both `--disable-gpu-vsync` and `--disable-frame-rate-limit`
in the launched browser. HQ-00 warms eight frames, reads back once,
then times batches of 16 with `EXT_disjoint_timer_query_webgl2` for
at least six seconds. The sun shadow is redrawn every frame. The old
6.06 ms result tracked the display interval and had cached shadows.
It is unsuitable for comparing GPU cost.

**81 measurement windows · 701,264 valid GPU samples · 0 discarded.**
The first three result columns show **median GPU ms (minimum–maximum)**
across the three window means. The final column gives median completed
frames per second in **VIS-10 / C / HQ-04** order. The latter includes
CPU and synchronisation time and does not predict displayed fps.

| Forced stop | Houses | VIS-10 ms | C ms | HQ-04 ms | Completed fps |
|---|---:|---:|---:|---:|---:|
| Close | 1 | 0.408 (0.370–0.445) | 0.501 (0.476–0.557) | 0.508 (0.503–0.573) | 2030.1 / 1653.9 / 1627.4 |
| Close | 12 | 0.475 (0.422–0.507) | 1.383 (1.053–1.659) | 1.569 (1.098–1.715) | 1774.9 / 678.8 / 602.4 |
| Close | 48 | 0.956 (0.751–1.052) | 4.707 (3.887–4.884) | 5.088 (4.102–5.630) | 937.3 / 207.5 / 192.9 |
| Mid | 1 | 0.365 (0.352–0.423) | 0.417 (0.376–0.442) | 0.526 (0.388–0.570) | 2210.6 / 1895.2 / 1572.5 |
| Mid | 12 | 0.470 (0.417–0.495) | 0.688 (0.578–0.742) | 0.694 (0.612–0.695) | 1773.6 / 1258.5 / 1262.0 |
| Mid | 48 | 0.738 (0.468–0.746) | 1.603 (0.977–1.656) | 1.569 (0.975–1.880) | 1190.7 / 585.9 / 600.4 |
| Map | 1 | 0.376 (0.360–0.389) | 0.382 (0.360–0.427) | 0.394 (0.393–0.505) | 2084.6 / 2077.9 / 1994.0 |
| Map | 12 | 0.412 (0.375–0.419) | 0.454 (0.452–0.482) | 0.497 (0.465–0.499) | 2025.8 / 1761.1 / 1696.6 |
| Map | 48 | 0.469 (0.432–0.499) | 0.648 (0.551–0.711) | 0.623 (0.580–0.747) | 1761.0 / 1363.4 / 1407.0 |

At 48 Mid houses, HQ-04's median was about 2.1 times VIS-10's. The
hybrid and C were separated by just 0.034 ms, small compared with their
ranges. All three slowed between the first and second passes there. A
spot check around row 40 read 89 °C and 930 MHz. The measurements cannot
separate clock changes from other activity. I would keep Mid as the
street trial and reserve Close for a small number of houses. At 48
Close houses the hybrid's window means spanned 1.528 ms and the median
within-window p95 reached 8.830 ms.

### Loads and scene totals

Triples below are **1 / 12 / 48 houses**. The timing columns give the
median of three within-window p95 GPU times and the median warm local
fetch + parse time. Load excludes shader compilation and upload. Counts
include both the colour and shadow passes. Ella and the floor contribute
27,370 triangles and five calls between them. Geometry arrays and
texture estimates count shared resources once at every copy count.
They exclude render targets, driver overhead and scene graph storage.
The Watch clay stamp adds 1,398,101 estimated bytes to VIS-10's studio
texture total above Ella's 2,949,120.

| Stop | House | p95 GPU ms | Load ms | Triangles | Calls | Geometry B | Textures B |
|---|---|---:|---:|---:|---:|---:|---:|
| Close | VIS-10 | 0.778 / 0.572 / 1.420 | 4.3 / 10.5 / 4.9 | 38,638 / 162,586 / 568,234 | 7 / 29 / 101 | 504,248 | 4,347,221 |
| Close | C | 0.950 / 1.466 / 7.819 | 126.3 / 97.1 / 99.7 | 120,274 / 1,142,218 / 4,486,762 | 9 / 53 / 197 | 3,178,612 | 19,726,336 |
| Close | HQ-04 | 0.975 / 1.623 / 8.830 | 63.5 / 51.5 / 62.9 | 131,714 / 1,279,498 / 5,035,882 | 9 / 53 / 197 | 3,622,516 | 6,094,848 |
| Mid | VIS-10 | 0.492 / 0.861 / 1.230 | 3.5 / 3.6 / 3.4 | 30,614 / 66,298 / 183,082 | 7 / 29 / 101 | 391,256 | 4,347,221 |
| Mid | C | 0.818 / 1.098 / 2.058 | 41.9 / 44.4 / 42.6 | 40,754 / 187,978 / 669,802 | 9 / 53 / 197 | 974,900 | 7,143,424 |
| Mid | HQ-04 | 0.944 / 1.103 / 2.080 | 31.1 / 32.8 / 32.5 | 42,046 / 203,482 / 731,818 | 9 / 53 / 197 | 1,055,104 | 3,735,552 |
| Map | VIS-10 | 0.726 / 0.803 / 0.702 | 12.9 / 3.8 / 4.3 | 27,662 / 30,874 / 41,386 | 7 / 29 / 101 | 344,160 | 4,347,221 |
| Map | C | 0.757 / 0.848 / 1.016 | 14.9 / 3.9 / 15.4 | 28,450 / 40,330 / 79,210 | 9 / 53 / 197 | 370,044 | 2,949,120 |
| Map | HQ-04 | 0.765 / 0.887 / 0.967 | 4.3 / 14.1 / 3.4 | 28,538 / 41,386 / 83,434 | 9 / 53 / 197 | 372,036 | 2,949,120 |

### Actual instancing trial

[instances.py](../../../tools/blender/quality/hq04/instances.py) uses the
same rig's build, stage, resource and benchmark functions on a second
canvas. Only the 48 house copies change between ordinary clones and two
`InstancedMesh` batches with the same materials and world matrices.
Each stop has three pairs, reversing the order for the middle pair.
The ordinary HQ-00 page still draws clones. The same timing flags, GPU
queries and shadow redraw apply. **IDLE at launch** with a peak of
2% over 42 readings in 30.729 seconds. All 76,352 samples across 18
windows were valid. Each timing is the median (range) of the three
window means in this separate trial.

| 48 HQ-04 copies | House triangles | Scene calls, clones → instances | Clones GPU ms | Instances GPU ms |
|---|---:|---:|---:|---:|
| Close | 2,504,256 | 197 → 9 | 4.434 (3.535–4.443) | 4.225 (3.925–4.246) |
| Mid | 352,224 | 197 → 9 | 1.593 (1.299–1.638) | 1.604 (1.508–1.609) |
| Map | 28,032 | 197 → 9 | 0.739 (0.670–0.748) | 0.683 (0.654–0.685) |

The colour pass alone still drops from 100 calls to six, including
96 → 2 for the houses. The shadow pass drops from 97 to three. The
triangle totals matched for every pair. Matrices add 6,144 bytes to
each HQ-04 geometry total above. Texture storage stays constant.

Outside the timing windows I compared the final frame readbacks. Of
2.5 million pixels, 348–350 differed at Close, 173 at Mid and 84 at Map.
The largest channel differences were 54 / 34 / 19. Instancing reliably
cuts submissions, but every pair of timing ranges overlaps. I would
budget for the measured draw reduction and assume no GPU speedup.

### A kit for a street

1. **Share the stock.** Give the tile, ridge, rough timber, boarding, wave,
   stone, patina and glass patches stable UV bounds and bleed. Share decoded
   images and materials by stop across buildings. Embedded copies in
   independently loaded GLBs will not guarantee that. Vary pigment and
   which pieces carry the stamp. Add a second cut for the repeating caps.
2. **Standardise the joints.** Make pitch and gauge inputs to a deck, edge
   return, half starter, ridge, valley, dormer saddle and flue assembly.
   Use the same opening measurements for the sash, sill, shutter, door and
   inner reveal. Keep fittings optional. Batch only identical geometry and
   material. Distinct whole houses need separate batches or a modular test.
3. **Author the silhouettes.** Keep bevels, a complete slate and drilled
   fittings for Close. At Mid keep the deck, full eave course, three returns
   per field toe, cap rhythm, hood, glass and opening depth. At Map draw
   stepped planes, light and shadow blocks and the identifying roof break.
   Check transitions in motion with a resident in front of each variant.
4. **Test a mixed district.** One Close, twelve Mid and thirty-five Map
   copies would use 160,668 house triangles, leaving 239,332 of the current
   400,000 for everything else. Six house draws would require identical
   stock per stop and instancing. This is arithmetic. Terrain, residents,
   moving shadows, mixed variants, upload and eviction remain to be measured.

## Reproduction

Run at the repository root with Blender 5.2.5 LTS and the existing host
Python, NumPy, Pillow, Playwright and Chrome. Use a fresh subdirectory of
the task scratch for a new trial. One Blender or browser job runs at a time.
The final rebuild and the independent repeat matched byte for byte for
each GLB and the manifest. Formatting the scripts preserved those hashes.
The exporter's multi-image sampler warning refers to the shared channels.
The binary checker verifies the AO and roughness binding and that the
colour image and sampler are shared.

```powershell
$env:DEEPSEEK_API_KEY = $null
$env:LIVING_WORLD_TMP = 'F:\li-tmp'
$env:UV_CACHE_DIR = 'F:\uv-cache'
$s = 'F:\li-tmp\hq\HQ-04'
$env:TEMP = $env:TMP = $env:OPTIX_CACHE_PATH = $env:CUDA_CACHE_PATH = $s
$env:PYTHONDONTWRITEBYTECODE = '1'
$b = 'E:\Tools\blender-5.2.5-windows-x64\blender.exe'
$a = 'tools/blender/quality/hq04'
$m = 'frontend/specimens/quality/hq04'
$r = 'tools/blender/quality/rig/render.py'
& $b -b --factory-startup -t 1 --python-exit-code 1 -P "$a/build.py" -- --out "$s/repeat" --scratch "$s/repeat" --seed 417
python "$a/check.py" $m "$s/repeat"
foreach ($id in 'baseline','hq01c','hq04') {
  $src = "frontend/specimens/quality/$id/manifest.json"
  & $b -b --factory-startup -t 4 --python-exit-code 1 -P $r -- --out $s --task $id --input $src --engine cycles --view close mid map --mode grey wire material --light day
  & $b -b --factory-startup -t 4 --python-exit-code 1 -P $r -- --out $s --task $id --input $src --engine cycles --view roof ridge eaves window door chimney --light day
  & $b -b --factory-startup -t 4 --python-exit-code 1 -P $r -- --out $s --task $id --input $src --engine cycles --view close mid map --light dusk night
}
```

Use the [HQ-00 page](../../../tools/blender/quality/README.md) in an
already provisioned frontend. The following assumes its default port.
The timing commands default to **CONTENDED**. For each separate job I
polled `nvidia-smi --id=0 --query-gpu=utilization.gpu --format=csv,noheader,nounits`
with a 700 ms wait between calls. Append `--idle-gpu` only after a full
30 seconds below 10% immediately before launching that job.

```powershell
$c = 'frontend/tests/quality-capture.py'
foreach ($id in 'hq01c','hq04') {
  $label = if ($id -eq 'hq01c') {'c'} else {'hybrid'}
  python $c --candidate $id --out "$s/$label" --images-only --view close mid map --mode material grey wire --light day
  python $c --candidate $id --out "$s/$label-light" --images-only --view close mid map --mode material --light dusk night
  python $c --candidate $id --out "$s/$label-detail" --images-only --context studio --view roof ridge eaves window door chimney --mode material --light day
}
python "$a/timing.py" --out "$s/grid"
python "$a/instances.py" --out "$s/instances"
python "$a/controls.py" --out "$s/controls"
$gallery = "$s/review"
New-Item -ItemType Directory -Force -Path $gallery
Copy-Item -Path "$s/controls/*.webp" -Destination $gallery
python "$a/plates.py" $s $gallery cycles three cove
```

For the historical plates, add `rounds` to the last command with the
retained `fit`, `fold`, `stamp` and `dress` folders. Their manifests and
GLBs came from the commits in the pass table with the same seed. Use
those labels as rig tasks for day material Close and roof in the first
three passes, Close, window and Mid in the fourth.

### Evidence handling and local checks

The [67 WebPs](evidence/HQ-04/) total **14,982,266 bytes**. Each subject
started at 2000 × 1250. All crops use identical coordinates across columns.
There is no resizing or sharpening. Studio material day at the three stops,
Mid and Map material across lights, Map grey and wire, the pass 4 Mid,
the field sample and the six controls are lossless. The other studio stop
plates use quality 89, the full inspection frames 84, the early design
studies 78 and the Cove 79 (88 at Map). Use the lossless sources for pixel
comparisons. The full PNGs and lossless Chrome pairs remain in scratch.

After merging `origin/task/HQ-00-quality-rig` at `9ab19d2` in `3016815`,
I checked the merged rig paths against `c3df133`. They matched.
`readModels` accepted all five manifests and their assets, including
HQ-04's three stops. Only VIS-10 selected `watchClay`. I ran the
HQ-00 Vite page for both sets of 30 pairs and the six controls.
The assembler verified 120 source RGB hashes, including equal VIS-10
pixels across the two runs. Against the first HQ-04 capture, **all 24
VIS-10 material views changed**. The six grey and wire views and all
30 views each of C and HQ-04 matched exactly. The binding measurements
also repeated. Comparing all 72 fresh Cycles PNGs to the originals,
70 had at most a one-level channel difference and the largest difference
was three levels. The Cycles rig and the source GLBs did not change.
All 67 plates were rebuilt and decoded at their previous dimensions.
The six Three.js grey and wire plates were byte-identical.

This checkout lacked installed frontend dependencies. I installed
nothing. The re-capture used Vite 8.3.6 on loopback port 54285 with the
actual manifest glob, environment-file loading disabled and a scratch
copy matching all 389 tracked frontend inputs. The offline runner used
version-matched local tools and a read-only resolver for cached packages,
including SHA-512-checked Three 0.187.0 and fonts. It replaced the first
capture's separate server on port 54284.

All five frontend checks passed via those tools. ESLint reported five
existing generated-file warnings. Both TypeScript projects built.
The production Vite build and licence step produced 1,215 font files
and seven licences. There were chunk-size and resolver deprecation
warnings. All 24 schema checks and 357 tests in 47 files passed, with no
skips. I ran the underlying checks directly and serialised the test files.
The stock pnpm wrappers on a freshly provisioned checkout remain a CI
cross-check. No additional tool, add-on or MCP server is proposed.
