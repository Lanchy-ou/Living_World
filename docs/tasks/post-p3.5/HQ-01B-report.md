# HQ-01B · Tern House

A sculpt and bake study for Copper Cove. Original design, seed 7309.
The reference is the unmodified VIS-10 fisher cottage at `a12a390`.

![Copper Cove with the VIS-10 reference on the left and Tern House on the right](evidence/HQ-01B/cove-close-day.webp)

**Keep the sculpted roof for Mid.** Its baked joints are legible on a
9,294-triangle house. For a crowded island the limiting trade-offs are the
extra 16 MiB of texture memory per unique Mid set and the 460,194 scene
triangles with 48 Mid copies. All timing is **CONTENDED**, pending the
coordinator's idle run.

## Looking before cutting

- [Denise Brown, Anglian Potters, p. 22](https://www.anglianpotters.org.uk/wp-content/uploads/2023/05/AP-Summer-2022-for-website.pdf#page=22)
  uses different knife tips and wipes wash off the faces. Wide, dull impressions can
  coexist with very narrow cuts. Leave pigment down in the cuts. Let the flats rest.
- [T. Carson's model roof](https://www.scalemodelbuildings.co/smp/tutorials/shake_roof.html)
  has ordered courses and a dark ground between shakes. Keep that dark reveal and
  lift the leading edge, even on one continuous slab.
- [Tatyana Merkulova's roof](https://80.lv/articles/creating-a-cozy-little-house-in-blender-unreal-engine)
  and [Outskirts](https://80.lv/articles/outskirts-enviroonment-breakdown)
  demonstrate the division between sculpted relief, repeatable baked detail and
  pieces that still need to break the outline. Keep the ridge and gable returns solid.
- [Quackles3D's Blender miniatures](https://80.lv/articles/cute-blender-made-miniature-3d-dioramas-by-quackles3d)
  use local texture masks. Put the satin finish only where the potter burnished it.
  [Nikon's diorama example](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/focus-shift-the-basics-stacking-focus)
  is a reminder to inspect sharpness at both the doorstep and the far ridge.
- The HQ plan's readings of the [space elevator](https://x.com/Khazix0918/status/2131536108823662964)
  and [Qingming town](https://x.com/Khazix0918/status/2131535183144996911)
  suggest testing the seam at three scales. X would not serve the originals here.
  I used the supplied visual notes and the author's [earlier Blender walkthrough](https://threadnavigator.com/thread/2097201246973366417/)
  on inspecting an element from several angles before repeating it. No inference
  about the two shots' exact toolchain, time or real-time performance.

## Design

A little fisher's house made as a slab-built souvenir. Keep the original three by
two plan, central entry, two shuttered eyes, blue roof and chimney on the left.
Give the cap a shallow saddle, like a piece lifted from the drying board. Cut
overlapping scales like the tips of seabird feathers into each slope. End the run
with a rolled ridge and a small gull balancing the stack. An arch over a vermilion
door echoes the round gable light. The dark space inside a frame counts as a shape.

Warm biscuit slip over scored boarding, chalk on the joinery, sea-green shutters,
iron red fired clay on the door and chimney, dark umber structural wood. Leave
stony flats on the footing, bright rims on the honey panes and a few rubbed
brass points. Restrict irregularity to thumb pressure, course ends, short comb
marks and variations in glaze. Keep the larger joinery square. A pair of floats
and a planted sill tell us someone lives here. No extra scenery on the base.

## Looking at the rig renders

Read the plates left to right. The uncontrolled design sketches stay in scratch.
The study starts with a [blockout](evidence/HQ-01B/block.webp) under the shared rig.

1. [First cut](evidence/HQ-01B/round1.webp), source `a04f1fc`. At 45 degrees the
   step, flower box and shutter bars separate. The blue slope no longer reads as
   ripples. At the [chimney](evidence/HQ-01B/round1-chimney.webp), the bottom bricks visibly poke through the
   next tile. The nearest brick ends have open fins. The ridge resembles a pipe
   and the lower step could still be plastic. The side sketch also showed slivers
   of daylight under the rake. Extend the gable skin, give the stack a folded
   apron and mitres, taper the rolls, try a shell impression in the toe.
2. [Second cut](evidence/HQ-01B/round2.webp), source `824cff1`. The new flashing covers the clay
   fragments. The diamond border and little stamped fans work at two different
   distances. The vertical folded corners still show a notch and the flue is
   polygonal in its own view. The soft, plain biscuit on the landing does not
   belong next to all that cut and combed detail. A little of the pressure and
   grain of the roof should travel down to the door. In the
   [window view](evidence/HQ-01B/round2-window.webp) the highlights look
   like stuck-on strips and the same knot appears on both shutters.


3. [Third cut](evidence/HQ-01B/round3.webp). The amber panes now sit behind the
   muntins, and a wave scored across the lower tread is rubbed away in the
   walking line. Flipping one shutter stamp helps. The shell on the keystone
   relates to the roof without introducing another colour. At the inspection
   distance the [inner edge of the porthole](evidence/HQ-01B/round3-door.webp)
   breaks up. The nested, flattened
   balls intersect along an irregular polygon. The cap still looks extruded.
   The first Chrome roof test also shows a very dark edge where the receiver
   and the normal texture both supply the slope.
4. [Final firing](evidence/HQ-01B/cycles-close.webp), source `f75c44c`. Turn
   the light in concentric seats on a shared axis, put the cap on a curved
   chart with twin scores and shallow throwing marks, and reference the baked
   normal to the smooth slab. The ring reads cleanly enough to count the studs.
   The cap has a stronger rhythm than I wanted in the ridge view. I would
   keep the two score lines but break up the regular throwing marks in another
   study. The blocky green flashing also draws more attention than it deserves.

## From a mould to a mesh

All coordinates are in tiles. The board wall sits on the centred 3 by 2 lot.
Only the footing trim, windows, steps and roof extend past it. Blender uses
Z up and negative Y towards the street. The writer rotates that to positive
Y up with the street at positive Z and the footing at zero.

- Each pitch is one sculpted surface on a backing slab. A staggered knife
  follows the toe of the next course. Thirteen widths across and seven courses
  give alternating half tiles against the verge. Pressure curves the ends, cuts
  back to the joint floor and raises a lip. These lips have depth and cast a
  shadow, but there is no removable tile or empty space underneath one. The
  ridge, apron, turned flue, door and projecting trim have actual profiles.
- The sculpt is a set of dense height grids, in Blender units, with registered
  pigment samples. High geometry and the bake both use these arrays. Quiet
  surfaces and the rear slope use a coarser sample of the same fields in the
  Cycles mesh. Baking in the mould's UV coordinates avoids projection through a
  neighbouring lip. This is a direct numerical bake, without a ray cage or
  Blender's selected-to-active operator. The high mesh uses true displacement,
  pigment and roughness, with Cycles supplying shadows.
- The gradients give the tangent normal. Smoothed normal divergence makes a
  signed curvature image, used to keep darker slip in cuts. Sixteen azimuths
  of horizon integration out to 0.16 tile give local AO. This sees neither
  adjacent charts nor the shadow under the planter. The game renderer must
  supply those contacts. On curved and arched pieces this local chart frame
  approximates the final surface metric.
- Each GLB has one indexed primitive and three embedded RGB PNGs. Slip is
  sRGB. Tangent normals and the packed red AO, green roughness and blue zero
  metal channels are linear. Curvature stays upstream in the colour bake.
  Atlas gutters are eight pixels on the 2048 master. Some small accents use
  constant swatches. The eaves, doors, boards, stone, bricks, glass, shutters,
  cap and roof have dedicated relief. This deliberately retains some quiet
  faces alongside very busy ones.
- Close traces each tile width with 12 intervals. Mid uses four and keeps
  paired edge strips on every course. It trades most bevel loops, studs,
  stems and the full sash details for squarer profiles. Map keeps the bowed
  slopes, cap, stack, window blocks, door arch and step but gets the courses
  entirely from the texture. Squared stock has separate face normals, with
  bevel normals from a rounded box projection at Close. There is no automatic
  decimator. All three meshes share the mould design, not a triangle ratio.

## A to B

[Close transfer](evidence/HQ-01B/transfer-close.webp) and
[Mid transfer](evidence/HQ-01B/transfer-mid.webp) show, from the left, the
reference, the 6,714,708-triangle high mesh, the game mesh in grey and that
same mesh with its bake. All four are Cycles daylight. Compare the last two
for finish alone. Compare the second and fourth for the total cost of
transferring the sculpt to a game asset. Neither comparison changes renderer.

[Mid controls](evidence/HQ-01B/mid-controls.webp) isolate the maps in Chrome.
Read baseline, full B, B without the normal texture, B without the AO binding.
Each removal is relative to full B. The code changes one material reference
in memory, keeping the UVs, index buffer, colour, roughness and even image
bytes fixed. Restoring the full asset reproduced every RGB pixel of the first
full frame. The fixed 140 by 50 roof patch starts at (913, 545) in the
2000 by 1250 candidate half. Mean absolute channel differences in 8-bit
display RGB were 8.31 without normals (6,813 of 7,000 pixels changed) and
1.74 without AO (5,231 changed). Colour alone still describes much of the
overlap. The normal supplies the bright lip against the dark joint. AO adds
a thinner dark line, especially at the head of a tile.

In the same patch, swapping high for baked Mid in Cycles changed RGB by 3.24
levels on average. This describes one well-lit, nearly face-on patch. It says
nothing about a grazing view, the loss of the ends of bricks, or the value
of one aesthetic over another.

| Daylight view | Cycles sculpt | Three.js game mesh | What to look for |
| --- | --- | --- | --- |
| Roof | [A](evidence/HQ-01B/cycles-roof.webp) | [B](evidence/HQ-01B/runtime-roof.webp) | The shell and swept marks survive. The seams are sharper and noisier in Chrome. |
| Ridge | [A](evidence/HQ-01B/cycles-ridge.webp) | [B](evidence/HQ-01B/runtime-ridge.webp) | The gull and collars keep their profile. The grooves in the roll lose self-shadow. |
| Eaves | [A](evidence/HQ-01B/cycles-eaves.webp) | [B](evidence/HQ-01B/runtime-eaves.webp) | The strip holds the scallop. The narrow vertical cuts have no independent silhouette. |
| Window | [A](evidence/HQ-01B/cycles-window.webp) | [B](evidence/HQ-01B/runtime-window.webp) | The sash still stands proud. Hinge pins and leaves are more faceted. |
| Entry | [A](evidence/HQ-01B/cycles-door.webp) | [B](evidence/HQ-01B/runtime-door.webp) | The frame, step and floats read. Grain gets harder and the small highlights alias. |
| Chimney | [A](evidence/HQ-01B/cycles-chimney.webp) | [B](evidence/HQ-01B/runtime-chimney.webp) | Baked joints end on a straight corner. Only the high form cuts into that outline. |

For each pair, left is the unchanged VIS-10 model and right changes only the
subject to Tern House. The two linked columns are separate renderer studies.
The daylight rig in Chrome uses ACES, direct lights, hemisphere fill and a
shadow map. It cannot reproduce the diffuse bounce, soft area of contact or
AgX response in the path-traced images. The colours look more saturated,
the cast shadow is harder and the marks can sparkle along the oblique cut.
No lens, depth blur, local retouch or exposure correction was used.

## Distance and time of day

| Stop | Grey | Wire | Day | Dusk | Night | Copper Cove |
| --- | --- | --- | --- | --- | --- | --- |
| Close | [grey](evidence/HQ-01B/grey-close-day.webp) | [wire](evidence/HQ-01B/wire-close-day.webp) | [day](evidence/HQ-01B/material-close-day.webp) | [dusk](evidence/HQ-01B/material-close-dusk.webp) | [night](evidence/HQ-01B/material-close-night.webp) | [lot](evidence/HQ-01B/cove-close-day.webp) |
| Mid | [grey](evidence/HQ-01B/grey-mid-day.webp) | [wire](evidence/HQ-01B/wire-mid-day.webp) | [day](evidence/HQ-01B/material-mid-day.webp) | [dusk](evidence/HQ-01B/material-mid-dusk.webp) | [night](evidence/HQ-01B/material-mid-night.webp) | [lot](evidence/HQ-01B/cove-mid-day.webp) |
| Map | [grey](evidence/HQ-01B/grey-map-day.webp) | [wire](evidence/HQ-01B/wire-map-day.webp) | [day](evidence/HQ-01B/material-map-day.webp) | [dusk](evidence/HQ-01B/material-map-dusk.webp) | [night](evidence/HQ-01B/material-map-night.webp) | [lot](evidence/HQ-01B/cove-map-day.webp) |

Within a row, change surface or light separately. The three rows are the
intended camera and LOD presets together. Ella stays in the studio frames.
Mid is the strongest case for this approach. The short shadows under individual
tile lips replace the continuous ripples on the original. The door
has its own silhouette and the two window sills are different. By night the
amber reads as pigment. There is no emissive glass in this material contract.
At Map the large blue and red shapes work, but losing the round pot, crossbars
and bird makes the switch noticeable. The quieter baseline competes less
with residents and is substantially cheaper.


## Level C first look

**CONTENDED · provisional.** One HQ-00 pass on Chrome 158.0.8127.108,
ANGLE D3D11, RTX 3070 Laptop GPU. Other HQ work used the same GPU. None of
the fps, frame-time or load-time observations establish a performance limit.
The coordinator owns the later idle pass. No GPU timer query was collected.

The rig holds the whole grid in the Map camera by day with the lens off,
at 1600 by 1000 CSS pixels, DPR 1.25. It forces one LOD at a time for at
least six seconds. Load measures fetch through parse in the browser, subject
to caching. It excludes shader compilation and upload. Frame intervals are
browser animation-frame intervals. The complete baseline and B readings
are in `CONTENDED/measurements.json` in task scratch.

| LOD | VIS-10 triangles | B triangles | GLB bytes | Each of 3 maps | Geometry bytes | Texture bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Close | 5,634 | 65,742 | 21,293,800 | 2048² | 2,376,136 | 70,057,984 |
| Mid | 1,622 | 9,294 | 5,031,288 | 1024² | 704,488 | 19,726,336 |
| Map | 146 | 1,228 | 1,231,212 | 512² | 406,684 | 7,143,424 |

GLBs total **27,556,300 bytes**. Geometry and texture columns are studio
scene estimates for B, constant across counts. There are four geometries
and seven textures at every grid size. The reference has four and four.
Clones share arrays and images. Texture bytes assume RGBA8 with mipmaps
and exclude targets and driver overhead. B adds 64, 16 and 4 MiB of texture
storage respectively over the reference. Forty-eight different cottages
with unique maps would have very different memory behaviour.

| LOD | Copies | VIS-10 scene tris | B scene tris | Calls each | CONTENDED load ms | CONTENDED fps | CONTENDED mean ms | CONTENDED p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Close | 1 | 19,716 | 79,824 | 5 | 734.8 | 158.01 | 6.33 | 6.2 |
| Close | 12 | 81,690 | 802,986 | 16 | 719.6 | 110.72 | 9.03 | 12.2 |
| Close | 48 | 284,514 | 3,169,698 | 52 | 516.4 | 89.24 | 11.21 | 18.2 |
| Mid | 1 | 15,704 | 23,376 | 5 | 275.7 | 165.00 | 6.06 | 6.1 |
| Mid | 12 | 33,546 | 125,610 | 16 | 516.3 | 157.33 | 6.36 | 6.2 |
| Mid | 48 | 91,938 | 460,194 | 52 | 482.8 | 141.02 | 7.09 | 12.2 |
| Map | 1 | 14,228 | 15,310 | 5 | 236.5 | 164.50 | 6.08 | 6.2 |
| Map | 12 | 15,834 | 28,818 | 16 | 115.4 | 165.00 | 6.06 | 6.1 |
| Map | 48 | 21,090 | 73,026 | 52 | 113.0 | 164.16 | 6.09 | 6.2 |

The last four columns apply to B. Each house adds one draw. Ella and floor
account for 14,082 triangles and four calls, and the cached shadow pass is
outside these steady-state totals. The quality page uses clones, so no
instancing savings are assumed.

### Recommendation

Keep B as an art candidate. In [Copper Cove at dusk](evidence/HQ-01B/cove-mid-dusk.webp)
and [at night](evidence/HQ-01B/cove-mid-night.webp) the existing local light
picks out the doorstep. In daylight the front roof reads much more strongly
than its neighbour. I like the hierarchy for a landmark. Repeating it at this
contrast on every building would distract from the residents.

For phase 2 I would test one Close house, eleven Mid and thirty-six Map as
a provisional allocation for 48 visible lots. That is 212,184 house triangles
plus 14,082 in this studio, leaving 173,734 of the current 400,000 for the rest
of the scene. A homogeneous 48-Mid block already exceeds that limit before
terrain. Test a second Mid around 5,000 triangles by simplifying rear joinery,
the flue and the flowers first. Keep the course strips and shadow gap around
the window. Aim for a shared 1024 atlas per group of cottages, vary the hue
and stamped details on the instance, and load the 2048 version only for the
featured lot. These are proposed trials. Measure substitutions, streaming
and many unique roofs in the actual game before setting production budgets.
The phase 1 rig has no mixed-LOD measurement.

No new tool is required for this version. I would use the same native Blender
and NumPy path again. The most useful next comparison is an atlas shared by
several shapes to see how quickly the repeated knots and shell stamps give
the mould away.


## Reproduction and evidence key

The committed review set is 59 WebPs, 11,894,432 bytes. The four-camera design
sketches were made before the rig was available. They are retained in scratch at
`design/block-{front,side,angle,top}.png`, with `design/block.blend`. The published
blockout reuses that collection under HQ-00. All published photographs come from
HQ-00. The first three rounds are historical photographs. The generator now
builds the final form. Use the saved `clay1`, `clay2` and `press3` masters for those
rounds. Round 3 supersedes the unused `clay3` draft whose tread faced down.

The rig renders at 2000 by 1250 per subject. All full-frame plates keep this
sampling. The round notes occupy a separate strip below the images. WebP
quality is 87 for overview pairs and 80 for the Cove. For pixel comparisons
the day studio stops, all other Mid and Map studio stops, transfer and controls
use lossless identically positioned crops. The 90 full-resolution lossless
Chrome pairs are in scratch. The rig's Ella provides scale. Day, dusk and night
are 14:00, 20:30 and 23:00. The design previews used five samples. The fixed
Cycles evidence used 64 samples, AgX and OptiX denoising. No rig code changed
on this lane.

From repository root with the plan environment, Blender 5.2.5 and the
existing host Python, use the following in PowerShell. Point `$s` to the
scratch folder and `$b` to Blender. No model service is involved.

```powershell
$env:DEEPSEEK_API_KEY = $null
$env:LIVING_WORLD_TMP = 'F:\li-tmp'
$env:UV_CACHE_DIR = 'F:\uv-cache'
$s = 'F:\li-tmp\hq\HQ-01B'
$env:TMP = $env:TEMP = $env:OPTIX_CACHE_PATH = $env:CUDA_CACHE_PATH = $s
$b = 'E:\Tools\blender-5.2.5-windows-x64\blender.exe'
$d = 'tools/blender/quality/hq01b'
$r = 'tools/blender/quality/rig/render.py'
$f = 'frontend/specimens/quality/hq01b'
& $b -b --factory-startup -t 6 --python-exit-code 1 --python "$d/build.py" -- --out "$s/fired"
& $b -b --factory-startup --python-exit-code 1 --python "$d/relief.py"
& $b -b --factory-startup -t 4 --python-exit-code 1 --python $r -- --out $s --task firedA --input "$s/fired/high.blend" --collection Tern --engine cycles --view close mid roof ridge eaves door window chimney
& $b -b --factory-startup -t 4 --python-exit-code 1 --python $r -- --out $s --task firedB --input "$f/manifest.json" --engine cycles --view close mid --mode grey material
& $b -b --factory-startup -t 4 --python-exit-code 1 --python $r -- --out $s --task baseline --input frontend/specimens/quality/baseline/manifest.json --engine cycles --view close mid roof ridge eaves door window chimney
```

Only copy `close.glb`, `mid.glb`, `map.glb` and `manifest.json` from a default
build to the specimen folder. A second build to `replica` reproduced those
four files and all four PNGs byte for byte. The embedded images are named in
the manifest. The large editable scene is `fired/high.blend`, collection `Tern`.
Repeat the firedA command with the historical master and matching task label
to reproduce a round. The retained pairs use block/close, round1/close and
chimney, round2/close and window, round3/close and door.

Start [HQ-00](../../../tools/blender/quality/README.md) with the locked frontend
and point `$url` at its local address. This run used port 5272 with an existing
Vite and read-only cached package resolution. Standard rig commands work with
the installed project dependencies. Split studio and Cove so each has an
independent record.

```powershell
$url = 'http://127.0.0.1:5272'
$driver = 'frontend/tests/quality-capture.py'
python $driver --candidate hq01b --url $url --out "$s/runtime" --images-only --context studio
python $driver --candidate hq01b --url $url --out "$s/cove" --images-only --context cove --mode material --view close mid map
python "$d/ablation.py" $url "$s/controls"
python $driver --candidate hq01b --url $url --out "$s/CONTENDED" --timing-only
python "$d/plates.py" $s "$s/publish"
```

After a desktop restart the studio capture resumed at the missing views.
One of 43 earlier files was empty. All three night ridge modes were captured
again under `ridge` and copied into `runtime`. That folder now holds all 81
studio pairs. Only the resumed subsets have capture JSON. The assembler
uses day detail views and the stop matrix.
All review plates live [here](evidence/HQ-01B/).

