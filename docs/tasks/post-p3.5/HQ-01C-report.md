# HQ-01C · Mackerel House

A fisher's cottage for Copper Cove. The design test is whether someone at Mid can
pick it out by its roof, then find evidence of the fisher's trade at the door.

**Start at Mid.** The baseline is on the left and C is on the right throughout.
The new roof still reads as overlapping scales in the game renderer. The extra
colour and contrast make this the first house my eye goes to in Copper Cove.

![Mid by day in Three.js, VIS-10 at left and Mackerel House at right](evidence/HQ-01C/three-material-mid-day.webp)

[Cycles Close](evidence/HQ-01C/cycles-material-close-day.webp) ·
[Three.js Close](evidence/HQ-01C/three-material-close-day.webp) ·
[Copper Cove](evidence/HQ-01C/cove-material-close-day.webp) ·
[At the door](evidence/HQ-01C/cycles-material-door-day.webp)

## Before modelling

The [VIS-10 plate](evidence/VIS-10/shore_cottage.webp) has an unusually good colour
signature. Keep the blue roof, warm ridge, green shutters and left stack. In
`town/roofs.py`, the tile section traverses a whole slope, with colour and a
change in height at alternate joints. The plate loses the joints long before the
eaves. In `village/cottage.py` the panes sit nearly flush against the boards.
`village/sculpt.py` uses a ratio to derive Mid. The plate shows the result most
clearly in the shutters, which lose their rails and turn into thin dashes.

- [Sheila Alessandrini's Cinque Terre](https://80.lv/articles/creating-stylized-italian-coastal-town-in-3d-using-substance-3d)
  and [Santeri Soininen's town](https://80.lv/articles/making-a-stylized-fantasy-town-in-blender-substance-3d-unreal-engine)
  suggest two useful tests. Make the openings large enough to leave quiet wall
  between them. Treat the top and bottom of the roof differently from its field.
- [Brian Nguyen's Blender house](https://80.lv/articles/creating-a-stylized-fantasy-house-in-blender-and-3dcoat)
  uses a trim sheet early in painting. Reserve space for a repeatable tile face
  and long grain, then give small surfaces their own directional marks.
- [Scale Model Studios](https://wepresent.wetransfer.com/stories/scale-model-studios-miniature-universes)
  use everyday objects to sell scale. [Erica Meade](https://www.minihouseontheline.com/about)
  tests proportions with paper mockups before a miniature shoot. Test this house
  in four projections, then check the stair rise beside Ella. Follow the
  [V&A's Aardman example](https://vanda-production-assets.s3.amazonaws.com/2026/03/20/09/51/10/d42590c8-65da-45be-9a46-a88b151bc30f/260316_0290_Aardman_Resource_A4_AW_R01%20%281%29.pdf#page=8)
  of packing character into ordinary handmade objects. A fisher would keep the
  floats close to hand.
- The [elevator](https://x.com/Khazix0918/status/2131536108823662964) and
  [riverside town](https://x.com/Khazix0918/status/2131535183144996911)
  are indexed in [the creator's feed](https://sopilot.net/rank/creators/Khazix0918?range=today&sort=growth&trend=7d).
  I could check captions only. I used the coordinator's visual notes in
  [HQ-plan](HQ-plan.md) for these two examples. Separate scales of detail,
  bevel glints and contact lines transfer directly. Atmospheric perspective
  would be a camera or lighting experiment outside this comparison.

## Art brief

Keep a centred three-by-two house with the door on the street axis. Pin a small
front gable against the long blue roof, with a round light like a ship's eye.
A squat, broad stone stack to port balances the exposed starboard gable.
Let the eaves kick up slightly at the ends like a boat's sheer. Repeat the
cut corners of a fish scale in the blue slates, let their blunt noses cast
short shadows and bind the top in red clay. Read this colour pattern first at Map.

At Mid, frame warm glass in cream and deep green, set the door apart in vermilion
and keep a dark line where the house sits on the paving. At Close, look for
cross-grain cuts, worn paint, gritty plaster, dabs of glaze on the tile edges
and small shifts in the lengths of the courses. Leave the wall faces quiet.
The fisherman gets a few bright floats and a planted sill. Keep the bevel on a
piece of painted wood narrower than the round on a stone of the same width.

## Designing for distance

The blockout views are [front](evidence/HQ-01C/block-front.webp),
[side](evidence/HQ-01C/block-side.webp), [three-quarter](evidence/HQ-01C/block-quarter.webp)
and [top](evidence/HQ-01C/block-top.webp). Left is VIS-10. Right is the colour
blockout. I raised the small roof by 0.08 tile after the first paper study
crowded the round window. The side study also exposed coplanar wall faces.
The gable now sits just inside the lower wall. These plates use the rig's
studio, lights, Close target, height and resolution. Only these design plates
add front, side and top projections. The final comparison uses the rig views
unchanged.

| Stop | Triangles per house | VIS-10 | GLB bytes | What remains |
| --- | ---: | ---: | ---: | --- |
| Close | 46,452 | 5,634 | 7,401,412 | Bevelled slates, banded ridge, shutter boards, brass tacks, hoop around the light, petals and cord |
| Mid | 6,692 | 1,622 | 1,666,668 | Two quads per field slate, full toes on the lowest course, intact silhouette, sill colours, fish, simple blooms and crossbars |
| Map | 540 | 146 | 40,344 | Solid roof planes, both ridges, two round lights, dark-framed gold openings, stack, door and threshold |

The lot is centred at the origin, three tiles by two, ground Y = 0, street +Z.
The lot is smaller than the complete mesh. At Close the eaves reach X = ±1.731
and the threshold reaches Z = 1.477. The stack reaches Y = 3.276. Allow for
the overhangs in a placement test. The camera targets stay fixed across models.

There are two glTF primitives at every stop, painted clay and warm glass.
`slip.py` paints a UV atlas in Blender with the bundled NumPy. Each long timber
is mapped along its grain. The sheet has four slate patches, timber, edge,
stone, glass, clay, metal, plaster and board strips with six pixels of bleed at
full size. The three embedded PNGs are sRGB wash, tangent-space normal and
packed roughness (green, with metallic zero). Close uses 1024², Mid uses a 2×2
box average at 512². Both materials reference the same wash image. Map uses
vertex colours only. No separate texture downloads.

`workshop.py` bevels in part space and weights the corner normals by face area.
The builder samples 20 fixed cosine-weighted rays per shaded vertex within
0.18 tile and bakes the result, a height wash and a ground gradient into
`COLOR_0`. This saves a second UV set. It can leave a darkened edge even when
a lamp shines into a recess. The warm panes have a fixed emission component.
There is no interior or time-dependent lamp switch. Map drops the rays as well
as the sheets. All stops are drawn directly from the same construction lines.

## Four render reviews

Each row holds the candidate against the same baseline at five denoised Cycles
samples. The captions are also in the WebP ImageDescription fields. Read down
the right halves to compare revisions, keeping the view and lighting fixed.

| Revision | Inspect the pair | What changed next |
| --- | --- | --- |
| [1 · first assembly](evidence/HQ-01C/round-1-close.webp) · `7411bc7` | [Roof](evidence/HQ-01C/round-1-roof.webp) · [window](evidence/HQ-01C/round-1-window.webp) · [door](evidence/HQ-01C/round-1-door.webp) | The slate courses read, but two empty wedges flank the small roof. The step corners look cut out. I ran more slates under the gable, set the rounded bevel profile explicitly and fixed the end of the ridge. I also seated the panes, added shutter boards and fastened the straps. |
| [2 · joinery](evidence/HQ-01C/round-2-close.webp) · `afb7cbb` | [Roof](evidence/HQ-01C/round-2-roof.webp) · [window](evidence/HQ-01C/round-2-window.webp) · [door](evidence/HQ-01C/round-2-door.webp) | Clean mitres revealed a second problem. The glass looked like yellow card and the orange ridge like plastic pipe. For the next pass I held geometry fixed at 72,396 triangles, connected the glass to the painted patch, darkened the slate heads and added grit to fired clay. |
| [3 · materials](evidence/HQ-01C/round-3-close.webp) · `1a26f8f` | [Roof](evidence/HQ-01C/round-3-roof.webp) · [window](evidence/HQ-01C/round-3-window.webp) · [door](evidence/HQ-01C/round-3-door.webp) | The glints separate the panes, but it could still be anyone's house. I added the fisher's sign, floats, life ring and a single planted sill. A single chamfer on narrow edges kept the additions affordable. |
| [4 · occupation](evidence/HQ-01C/round-4-close.webp) · `7263131` | [Roof](evidence/HQ-01C/round-4-roof.webp) · [window](evidence/HQ-01C/round-4-window.webp) · [door](evidence/HQ-01C/round-4-door.webp) | Leaves pierced the planter and the muntin stopped short. I lifted the leaf roots, limited droop, softened petals and lengthened the bar. Simplifying the tile returns, small bevels and porthole rims took Mid from 9,776 to 6,692 triangles. |

A final binary audit found 64 collapsed triangles on eight narrow half-slates.
Limiting the fillet to 43% of the local cut width left a straight section
between the corners. The final export has no collapsed triangles and no reversed
faces in any stop. Close was rendered again after that repair.

## A and B · what survives

The offline master and the runtime asset use the same meshes and maps. This
choice deliberately tests how far two ordinary glTF materials can go. There
is no extra offline sculpt. In each pair only the specimen changes. Follow one
column across lights to isolate illumination. Changing distance in auto mode
also changes the LOD, so those plates show the delivered experience. Only the
grid below holds framing fixed across all LODs.

| View | Cycles · 64 samples, OptiX denoised | Three.js · Chrome, lens off |
| --- | --- | --- |
| Close with Ella | [Grey](evidence/HQ-01C/cycles-grey-close-day.webp) · [wire](evidence/HQ-01C/cycles-wire-close-day.webp) · [day](evidence/HQ-01C/cycles-material-close-day.webp) · [dusk](evidence/HQ-01C/cycles-material-close-dusk.webp) · [night](evidence/HQ-01C/cycles-material-close-night.webp) | [Grey](evidence/HQ-01C/three-grey-close-day.webp) · [wire](evidence/HQ-01C/three-wire-close-day.webp) · [day](evidence/HQ-01C/three-material-close-day.webp) · [dusk](evidence/HQ-01C/three-material-close-dusk.webp) · [night](evidence/HQ-01C/three-material-close-night.webp) |
| Mid | [Grey](evidence/HQ-01C/cycles-grey-mid-day.webp) · [wire](evidence/HQ-01C/cycles-wire-mid-day.webp) · [day](evidence/HQ-01C/cycles-material-mid-day.webp) · [dusk](evidence/HQ-01C/cycles-material-mid-dusk.webp) · [night](evidence/HQ-01C/cycles-material-mid-night.webp) | [Grey](evidence/HQ-01C/three-grey-mid-day.webp) · [wire](evidence/HQ-01C/three-wire-mid-day.webp) · [day](evidence/HQ-01C/three-material-mid-day.webp) · [dusk](evidence/HQ-01C/three-material-mid-dusk.webp) · [night](evidence/HQ-01C/three-material-mid-night.webp) |
| Map | [Grey](evidence/HQ-01C/cycles-grey-map-day.webp) · [wire](evidence/HQ-01C/cycles-wire-map-day.webp) · [day](evidence/HQ-01C/cycles-material-map-day.webp) · [dusk](evidence/HQ-01C/cycles-material-map-dusk.webp) · [night](evidence/HQ-01C/cycles-material-map-night.webp) | [Grey](evidence/HQ-01C/three-grey-map-day.webp) · [wire](evidence/HQ-01C/three-wire-map-day.webp) · [day](evidence/HQ-01C/three-material-map-day.webp) · [dusk](evidence/HQ-01C/three-material-map-dusk.webp) · [night](evidence/HQ-01C/three-material-map-night.webp) |
| Day inspection | [Roof](evidence/HQ-01C/cycles-material-roof-day.webp) · [ridge](evidence/HQ-01C/cycles-material-ridge-day.webp) · [eaves](evidence/HQ-01C/cycles-material-eaves-day.webp) · [window](evidence/HQ-01C/cycles-material-window-day.webp) · [door and step](evidence/HQ-01C/cycles-material-door-day.webp) · [chimney](evidence/HQ-01C/cycles-material-chimney-day.webp) | [Roof](evidence/HQ-01C/three-material-roof-day.webp) · [ridge](evidence/HQ-01C/three-material-ridge-day.webp) · [eaves](evidence/HQ-01C/three-material-eaves-day.webp) · [window](evidence/HQ-01C/three-material-window-day.webp) · [door and step](evidence/HQ-01C/three-material-door-day.webp) · [chimney](evidence/HQ-01C/three-material-chimney-day.webp) |

**A.** Even in grey the steps between the courses, rolled edge of the pot
and depth of the sills read clearly. At the eaves the individual cut corners
throw small triangles of light on the timber. These are my strongest gains
over VIS-10. The quiet plaster helps the little round light stand out. There
are limits. The grain knot repeats, the firing specks recur at the same
points on the ridge caps, and the flashing is a heavy rectangular collar.
The zoomed flower heads still have facets. This is a painted miniature with
some conspicuously regular parts.

**B.** The ring, buoy stripes and hinge pins survive export. The runtime day
plate pushes the blues and vermilion harder and the shaded side of the
house falls darker. Compare the door reveal at night and the lower face of
the chimney cap. Cycles has indirect illumination and soft sun shadows.
The browser uses hemisphere fill and a 2048² PCF shadow map. It loses some
contact softness under the gutter and the step shadow has a harder boundary.
The two tone curves also differ (AgX and ACES Filmic at exposure 1.06).
These are plausible contributors to the differences, not isolated estimates
of each effect. The glass highlight stays painted in place and the panes
do not cast a pool of light onto the sill in Three.js.

| Copper Cove | Day | Dusk | Night |
| --- | --- | --- | --- |
| Close | [Day](evidence/HQ-01C/cove-material-close-day.webp) | [Dusk](evidence/HQ-01C/cove-material-close-dusk.webp) | [Night](evidence/HQ-01C/cove-material-close-night.webp) |
| Mid | [Day](evidence/HQ-01C/cove-material-mid-day.webp) | [Dusk](evidence/HQ-01C/cove-material-mid-dusk.webp) | [Night](evidence/HQ-01C/cove-material-mid-night.webp) |
| Map | [Day](evidence/HQ-01C/cove-material-map-day.webp) | [Dusk](evidence/HQ-01C/cove-material-map-dusk.webp) | [Night](evidence/HQ-01C/cove-material-map-night.webp) |

The other cottage stays in place. C has much more visual weight next to it.
The baseline's single broad blue shape is calmer in a group. At Mid I would
keep C's shingle rhythm and window recesses. At Map the door and short second
ridge make the difference. A full town of equally saturated roofs and doors
could compete with residents. Reserve the brightest trim for a few buildings.

## C · first grid measurements

**CONTENDED · provisional only.** The RTX 3070 Laptop GPU was shared by five HQ
tasks. The coordinator will measure on an idle GPU. None of the FPS or frame
intervals below is valid for a performance decision. A near-flat 165 Hz result
also suggests a refresh ceiling. No GPU timer was collected.

HQ-00 `e65bea7`, Chrome 158.0.8127.108, ANGLE D3D11. The rig used one six-second
window per row, 1600 × 1000 CSS, DPR 1.25, 2000 × 1250 pixels, forced LOD at
the Map camera, studio, day, lens off. All copies were in view. Triangles and
calls include Ella and the floor, after the shadow pass was cached. Each row
uses one GLB fetch and parse followed by shared clones. Load times on this
local uncached server exclude material compilation and GPU upload.

| Model | LOD | Copies | Triangles | Calls | Load ms | FPS¹ | Mean ms¹ | p95 ms¹ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| VIS-10 | Close | 1 | 19,716 | 5 | 5.7 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Close | 12 | 81,690 | 16 | 6.2 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Close | 48 | 284,514 | 52 | 5.7 | 164.8 | 6.07 | 6.20 |
| C | Close | 1 | 60,534 | 6 | 90.2 | 162.2 | 6.17 | 6.20 |
| C | Close | 12 | 571,506 | 28 | 104.1 | 165.0 | 6.06 | 6.20 |
| C | Close | 48 | 2,243,778 | 100 | 91.6 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Mid | 1 | 15,704 | 5 | 5.0 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Mid | 12 | 33,546 | 16 | 4.6 | 164.8 | 6.07 | 6.20 |
| VIS-10 | Mid | 48 | 91,938 | 52 | 6.0 | 165.0 | 6.06 | 6.20 |
| C | Mid | 1 | 20,774 | 6 | 33.7 | 165.0 | 6.06 | 6.20 |
| C | Mid | 12 | 94,386 | 28 | 34.3 | 165.0 | 6.06 | 6.20 |
| C | Mid | 48 | 335,298 | 100 | 29.5 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Map | 1 | 14,228 | 5 | 4.2 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Map | 12 | 15,834 | 16 | 4.0 | 165.0 | 6.06 | 6.20 |
| VIS-10 | Map | 48 | 21,090 | 52 | 3.7 | 165.0 | 6.06 | 6.20 |
| C | Map | 1 | 14,622 | 6 | 4.4 | 165.0 | 6.06 | 6.20 |
| C | Map | 12 | 20,562 | 28 | 4.5 | 165.0 | 6.06 | 6.20 |
| C | Map | 48 | 40,002 | 100 | 4.2 | 165.0 | 6.06 | 6.20 |

¹ CONTENDED. Browser frame intervals include scheduling. The raw run carries
the same status in `grid-CONTENDED/measurements.json`.

The rig reported the same geometry and texture footprint for 1, 12 and 48
copies of each model at a given LOD. These estimates count unique geometry
arrays and RGBA8 maps with mipmaps. They omit driver overhead and targets.

| Model | LOD | GLB bytes | Geometries | Textures | Geometry bytes | Texture bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| VIS-10 | Close | 173,296 | 4 | 4 | 504,248 | 2,949,120 |
| C | Close | 7,401,412 | 5 | 7 | 3,178,612 | 19,726,336 |
| VIS-10 | Mid | 60,308 | 4 | 4 | 391,256 | 2,949,120 |
| C | Mid | 1,666,668 | 5 | 7 | 974,900 | 7,143,424 |
| VIS-10 | Map | 13,200 | 4 | 4 | 344,160 | 2,949,120 |
| C | Map | 40,344 | 5 | 4 | 370,044 | 2,949,120 |

### Phase 2 proposal

Keep the Mid treatment for houses near the action. Budget the first mixed
trial at **one Close, twelve Mid and thirty-five Map**. That is 145,656
house triangles (46,452 + 80,304 + 18,900), 96 unbatched house draws and
20 MiB of extra atlas storage if the two painted sheets are shared across
the village. This leaves 254,344 triangles under the current 400,000 scene
limit for residents, landscape and other work. These are calculated targets
for a test, not an approved tier or a measured mixed scene.

Try instancing by primitive and LOD first. For this single repeated cottage
that could take the house draws down to six. Compare an atlas shared across
building variants before committing to a 7.4 MB Close file for each one.
In a real town, profile the lens on, camera motion across the stop boundaries,
shadow updates and the load spike. Test a smaller colour range between the
slates and a less abrupt transition to the smooth Map roof. Keep VIS-10 as
the fallback until the owner chooses a direction and the idle pass is in.

## Reproduction

Run from the repository root in PowerShell with Blender 5.2.5. The seed is 73.
An early four-thread repeat changed seven tangent components by about 0.0001.
Use one thread for the export. Two fresh exports of the repaired mesh matched
byte for byte, including all embedded PNGs and the manifest. The exporter
warns about the roughness and metallic inputs sharing a sampler. Both read
the same packed image. The checker decodes the embedded files.

```powershell
$env:DEEPSEEK_API_KEY = $null
$env:LIVING_WORLD_TMP = 'F:\li-tmp'
$env:UV_CACHE_DIR = 'F:\uv-cache'
$s = 'F:\li-tmp\hq\HQ-01C'
$env:TEMP = $env:TMP = $env:OPTIX_CACHE_PATH = $s
$b = 'E:\Tools\blender-5.2.5-windows-x64\blender.exe'
$a = 'tools/blender/quality/hq01c'
$m = 'frontend/specimens/quality/hq01c'
& $b -b --factory-startup -t 1 --python-exit-code 1 -P "$a/build.py" -- --out "$s/rebuild" --scratch "$s/rebuild" --seed 73
python "$a/check.py" $m "$s/rebuild"
& $b -b --factory-startup --python-exit-code 1 -P "$a/sketch.py" -- "$s/design"
$rig = 'tools/blender/quality/rig/render.py'
foreach ($model in 'baseline','hq01c') {
  $folder = if ($model -eq 'baseline') {'base'} else {'art'}
  $manifest = "frontend/specimens/quality/$model/manifest.json"
  & $b -b --factory-startup --python-exit-code 1 -P $rig -- --task $folder --out $s --input $manifest --engine cycles --view close mid map --mode material grey wire --light day
  & $b -b --factory-startup --python-exit-code 1 -P $rig -- --task $folder --out $s --input $manifest --engine cycles --view roof ridge eaves window door chimney --light day
  & $b -b --factory-startup --python-exit-code 1 -P $rig -- --task $folder --out $s --input $manifest --engine cycles --view close mid map --light dusk night
}
```

With the [HQ-00 studio](../../../tools/blender/quality/README.md) running on
its standard port, the capture commands are

```powershell
$capture = 'frontend/tests/quality-capture.py'
python $capture --candidate hq01c --out "$s/runtime" --images-only --view close mid map
python $capture --candidate hq01c --out "$s/detail" --images-only --context studio --mode material --light day --view roof ridge eaves window door chimney
python $capture --candidate hq01c --out "$s/grid-CONTENDED" --timing-only
python "$a/plates.py" $s 'docs/tasks/post-p3.5/evidence/HQ-01C' cycles three
```

This worktree lacked `frontend/node_modules`. To respect the installation
restriction I used a loopback server in scratch and added
`--url http://127.0.0.1:5293` to the three capture commands. The server reads
the actual HQ-00 HTML and TypeScript, enumerates the manifest glob, serves
CSS and JSON and uses Node 24.15.0 to strip types. It resolves Three 0.187.0
and the fonts from the existing pnpm store after checking SHA-512. No rig
file, model loader, shader or measurement function was edited. This tested
the page and asset in Chrome. The normal Vite build still needs CI coverage.
I would use the project's existing frozen lockfile for that check. I see no
need for a new package, Blender add-on or MCP server.

The [evidence folder](evidence/HQ-01C/) contains 71 WebPs, 14,550,178 bytes.
Source frames are 2000 × 1250 per side. Day stop plates and the longer
distance twilight and night plates are identical native-pixel lossless crops.
Other pairs are full-frame quality 89 WebPs. No image was rescaled or
sharpened. All 84 original browser halves matched the capture RGB hashes.
The four study rounds use the commits in the table and a scratch
`render_pre` handler setting five samples on both sides, then
`plates.py` with the `studies` selection. The 42 final Cycles PNGs use the
unmodified rig at 64 samples.
