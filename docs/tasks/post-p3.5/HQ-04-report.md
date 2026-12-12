# HQ-04 · Cockle House

[Brief](HQ-04.md) · [Comparison protocol](HQ-plan.md)

**I would use the 7,338-triangle Mid as the starting point for a street.**
Its seven courses hold up beside Ella. The bent hood distinguishes the door
without needing the red paint that flared under the point light. Reserve
Close for a visit to the doorstep. Keep Map for the full island.

**Every plate reads left to right as VIS-10, C (Mackerel House), HQ-04.**
Compare one column at a time across lights or renderers.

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
rig's RGBA8 estimate with mipmaps, subtracting the same studio's
2,949,120 bytes for Ella. Glass and clay share one colour image.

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
8-bit RGB channel was 59.2 / 68.1 / 45.3. Standard deviation of display
luma (0.2126 R + 0.7152 G + 0.0722 B) was 11.9 / 31.2 / 25.3 respectively.
The hybrid has quieter colour than C but still carries over twice the
baseline's light-dark variation here. This patch includes seams. It
describes local contrast, not the visual weight of an entire village.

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

All three models use their published GLBs in both renderers. Level A here
is a 64-sample, OptiX-denoised Cycles photograph of the deliverable. It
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
beacon keeps the brightest red. Dusk nearly hides the floats. At night
the point light catches the oak and step without making the door the
brightest part of the island. The neighbour's windows get much brighter.
The hybrid glass has constant weak emission. A shared day/night material
would be worth testing in a later viewer task.

## C · cost of repeating this building

**CONTENDED throughout.** No 30-second idle qualification. Chrome
158.0.8127.108, ANGLE D3D11, RTX 3070 Laptop GPU. The coordinator's idle
pass remains necessary. The measurements below cover a studio grid,
not a populated island. No production tier decision follows from them.

HQ-00 held the Map camera at 1600 × 1000 CSS, DPR 1.25, day, lens off.
Each cell forces one stop, warms the shadow cache and measures six seconds
of animation-frame intervals. Every row of the ordinary grid rounded to
165.0 fps, mean 6.06 ms and p95 6.20 ms. The apparent refresh ceiling
makes the timing a poor discriminator. Load covers one local fetch and
parse with no-store responses. It excludes shader compilation and upload.
Triples are **1 / 12 / 48** copies. All scene totals include Ella and the
floor (14,082 triangles, four calls).

| Model | Stop | Scene triangles | Scene calls | Load ms · CONTENDED |
|---|---|---:|---:|---:|
| VIS-10 | Close | 19,716 / 81,690 / 284,514 | 5 / 16 / 52 | 11.3 / 4.2 / 4.1 |
| VIS-10 | Mid | 15,704 / 33,546 / 91,938 | 5 / 16 / 52 | 4.2 / 3.5 / 3.5 |
| VIS-10 | Map | 14,228 / 15,834 / 21,090 | 5 / 16 / 52 | 3.8 / 4.0 / 4.0 |
| HQ-04 | Close | 66,254 / 640,146 / 2,518,338 | 6 / 28 / 100 | 55.4 / 68.9 / 60.7 |
| HQ-04 | Mid | 21,420 / 102,138 / 366,306 | 6 / 28 / 100 | 32.6 / 27.3 / 24.4 |
| HQ-04 | Map | 14,666 / 21,090 / 42,114 | 6 / 28 / 100 | 6.3 / 5.3 / 4.1 |

### Actual instancing trial

[instances.py](../../../tools/blender/quality/hq04/instances.py) calls the
same rig's build, stage and resource functions on a second canvas. It
measures 48 clones, then replaces only those copies with two
`InstancedMesh` batches, using the original world matrices and materials.
The camera, canvas, light, stop and renderer stay fixed. This is a separate
probe. The ordinary HQ-00 page still uses clones.

| 48 houses | House tris | Scene draws, clones → instances | Scene geometry bytes, clones → instances | Scene texture bytes | GPU ms, clones → instances · CONTENDED |
|---|---:|---:|---:|---:|---:|
| Close | 2,504,256 | 100 → 6 | 3,622,516 → 3,628,660 | 6,094,848 | 2.281 → 2.726 |
| Mid | 352,224 | 100 → 6 | 1,055,104 → 1,061,248 | 3,735,552 | 1.775 → 1.522 |
| Map | 28,032 | 100 → 6 | 372,036 → 378,180 | 2,949,120 | 1.124 → 1.699 |

The house draws alone go from 96 to 2. Matrix storage adds 6,144 bytes.
Geometry and texture estimates count shared arrays and images once,
excluding driver overhead and render targets. Scene triangles matched for
every pair. Final frame readbacks differed in 348 / 173 / 84 of 2.5 million
pixels, with peak channel differences of 54 / 34 / 19. The frames are
very close but not byte-identical. GPU times average eight separate warmed
draws with `EXT_disjoint_timer_query_webgl2` outside the six-second
windows. Those windows again rounded to 165.0 fps and 6.06 / 6.20 ms
mean / p95. The GPU readings go both ways. Fewer draws are established.
A speedup is unproven.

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

```powershell
$c = 'frontend/tests/quality-capture.py'
foreach ($id in 'hq01c','hq04') {
  $label = if ($id -eq 'hq01c') {'c'} else {'hybrid'}
  python $c --candidate $id --out "$s/$label" --images-only --view close mid map --mode material grey wire --light day
  python $c --candidate $id --out "$s/$label-light" --images-only --view close mid map --mode material --light dusk night
  python $c --candidate $id --out "$s/$label-detail" --images-only --context studio --view roof ridge eaves window door chimney --mode material --light day
}
python $c --candidate hq04 --out "$s/grid-CONTENDED" --timing-only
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

The [67 WebPs](evidence/HQ-04/) total **14,683,098 bytes**. Each subject
started at 2000 × 1250. All crops use identical coordinates across columns.
There is no resizing or sharpening. Studio material day, all Mid and Map
material lights, Map grey and wire, the pass 4 Mid, the field sample and
the six controls are lossless. The other studio stop plates use quality 89,
the full inspection frames 84, the early design studies 78 and the Cove
79 (88 at Map). Use the lossless crops for pixel comparisons. Original
PNGs and lossless Chrome pairs remain in scratch. The assembler checked
all 120 Chrome halves against the capture logs, including matching
baseline RGB between the C and hybrid runs.

This checkout had no frontend dependencies. I installed nothing. For the
main browser set and timings, the scratch loopback server on port 54284
expanded the actual page's manifest glob, served its TypeScript via Node
24.15.0 type stripping and resolved Three 0.187.0 and fonts from the
SHA-512-checked pnpm store. After an initial failed fetch I ran the
server and capture under a single scratch runner. A second run through
Vite 8.3.6 on port 54285 loaded the real manifest glob and matched all
six studio day RGB hashes for the baseline and hybrid stops. The material
and LOD controls ran through Vite. The rig and page files are unchanged.

I ran the five frontend checks with the existing version-matched tools
and read-only resolution of missing packages from the cache. The scratch
build used an isolated copy of the tracked sources, the repository Vite
config and a cache resolver for Three and font files. The first successful
bundle left unresolved font URLs, so I excluded that output, resolved the
imports and verified a new build with 1,215 font assets and seven licences.
Lint had five existing generated-file warnings, typecheck passed, all 24
schema checks passed and all 353 Node tests passed on the new build.
There were also chunk-size and cache-resolution warnings. The ordinary
pnpm scripts on a freshly installed tree remain a CI cross-check.
No additional tool, add-on or MCP server is proposed.
