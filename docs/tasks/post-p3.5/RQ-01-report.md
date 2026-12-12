# RQ-01 · A clay island in Watch

[Task and handoff](RQ-01.md) · [Capture manifest and pixel comparisons](evidence/RQ-01/captures.json) · [Timing index](evidence/RQ-01/index.json)

## Recommendation

**Choose High for the RTX 3070.** Keep the softened terrain boundaries, grouped
stones and tufts, thinner forest edges and directional light in both looks.
Those do most of the work at Island and Mid. Give High the shallow-water shelf
and spend its remaining geometry budget on the shoreline. At Close the added
detail is easiest to see on the sand and the clay crowns. At Island
the cool tint on the far shore separates the two sides of the map.

| Look | Query to append to Watch | Peak triangles at Island / Mid / Close |
| --- | --- | ---: |
| High | `?rq-ground&rq-scatter&rq-forest&rq-light&rq-water&rq-press&rq-clay&rq-air&rq-finish` | 300,479 / 389,568 / 379,632 |
| Standard | `?rq-ground&rq-scatter&rq-forest&rq-light&rq-economy` | 262,010 / 351,100 / 341,164 |

**High on the RTX 3070.** At native DPR the paced runs delivered
123.38–165.00 / 99.17–165.00 / 119.50–165.00 fps in stop order.
At DPR 1.25 the high result was 90.57 / 102.50 / 138.72 fps. The separate
readback probe took 6.0 / 3.7 / 3.6 ms per frame against the unflagged
4.6 / 4.7 / 3.9 ms. The faster Mid and Close samples should not be interpreted
as a speedup. The less elaborate Coast trial took 10.9 ms at Island in the same probe.

**Standard on Iris Xe.** Across three native DPR runs the ranges were
139.70–147.00 / 113.33–121.26 / 100.33–120.38 fps. Keep the original water
and lens sampling, reduce the shadow resolution and use a single projection
for the ground stamp. This preserves the colour, silhouette and lighting
cues without the extra shoreline geometry or a new fullscreen pass at Island.
There are still little steps in the Close shoreline. Both looks retain the
angular shadow silhouettes of the inexpensive tree casters. The resident tags
still dominate the figures at Island. Neither look changes those UI cues.

**Before and after at the spring.** The warm patch at night comes from the
existing recorded campfire. The study changes the surrounding surface and light.

| Main | High |
| --- | --- |
| [![Original island](evidence/RQ-01/craft-day-island-before.webp)](evidence/RQ-01/craft-day-island-before.webp) | [![High island](evidence/RQ-01/craft-day-island-high.webp)](evidence/RQ-01/craft-day-island-high.webp) |
| [![Original spring at night](evidence/RQ-01/craft-night-close-before.webp)](evidence/RQ-01/craft-night-close-before.webp) | [![High spring at night](evidence/RQ-01/craft-night-close-high.webp)](evidence/RQ-01/craft-night-close-high.webp) |

| Iris Xe default | Iris Xe Standard |
| --- | --- |
| [![Original meadow](evidence/RQ-01/craft-day-mid-iris-before.webp)](evidence/RQ-01/craft-day-mid-iris-before.webp) | [![Standard meadow](evidence/RQ-01/craft-day-mid-iris-standard.webp)](evidence/RQ-01/craft-day-mid-iris-standard.webp) |

## Compare at the same tick

Each link opens a full frame. Start with Craft at Mid for the meadow and rock,
Craft at Close for the residents and ground, then Showcase at Close for the
water and fingertip marks. Day is tick 36 and night is tick 90. The last column
lets the owner compare both candidates on one GPU against the same main capture.

**Unflagged check.** I [compared the final unflagged build with main](evidence/RQ-01/captures.json)
on the RTX before WebP encoding.
All 12 bare WebGL canvases matched exactly, as did the scene and overlay state.
The complete browser page differed in four comparisons. At most 62 pixels
changed in a frame. The largest channel delta was 195 in a two-pixel difference
at Craft Mid by day. As in [CV-T13](../../../frontend/tests/capture-watch.py),
page rasterization is reported separately. A zero-difference claim applies
only to the scene.

| Recording and camera | RTX 3070 | Iris Xe | RTX 3070 cross-check |
| --- | --- | --- | --- |
| Craft · day · Island | [main](evidence/RQ-01/craft-day-island-before.webp) → [high](evidence/RQ-01/craft-day-island-high.webp) | [default](evidence/RQ-01/craft-day-island-iris-before.webp) → [standard](evidence/RQ-01/craft-day-island-iris-standard.webp) | [standard](evidence/RQ-01/craft-day-island-standard.webp) |
| Craft · day · Mid | [main](evidence/RQ-01/craft-day-mid-before.webp) → [high](evidence/RQ-01/craft-day-mid-high.webp) | [default](evidence/RQ-01/craft-day-mid-iris-before.webp) → [standard](evidence/RQ-01/craft-day-mid-iris-standard.webp) | [standard](evidence/RQ-01/craft-day-mid-standard.webp) |
| Craft · day · Close | [main](evidence/RQ-01/craft-day-close-before.webp) → [high](evidence/RQ-01/craft-day-close-high.webp) | [default](evidence/RQ-01/craft-day-close-iris-before.webp) → [standard](evidence/RQ-01/craft-day-close-iris-standard.webp) | [standard](evidence/RQ-01/craft-day-close-standard.webp) |
| Craft · night · Island | [main](evidence/RQ-01/craft-night-island-before.webp) → [high](evidence/RQ-01/craft-night-island-high.webp) | [default](evidence/RQ-01/craft-night-island-iris-before.webp) → [standard](evidence/RQ-01/craft-night-island-iris-standard.webp) | [standard](evidence/RQ-01/craft-night-island-standard.webp) |
| Craft · night · Mid | [main](evidence/RQ-01/craft-night-mid-before.webp) → [high](evidence/RQ-01/craft-night-mid-high.webp) | [default](evidence/RQ-01/craft-night-mid-iris-before.webp) → [standard](evidence/RQ-01/craft-night-mid-iris-standard.webp) | [standard](evidence/RQ-01/craft-night-mid-standard.webp) |
| Craft · night · Close | [main](evidence/RQ-01/craft-night-close-before.webp) → [high](evidence/RQ-01/craft-night-close-high.webp) | [default](evidence/RQ-01/craft-night-close-iris-before.webp) → [standard](evidence/RQ-01/craft-night-close-iris-standard.webp) | [standard](evidence/RQ-01/craft-night-close-standard.webp) |
| Showcase · day · Island | [main](evidence/RQ-01/showcase-day-island-before.webp) → [high](evidence/RQ-01/showcase-day-island-high.webp) | [default](evidence/RQ-01/showcase-day-island-iris-before.webp) → [standard](evidence/RQ-01/showcase-day-island-iris-standard.webp) | [standard](evidence/RQ-01/showcase-day-island-standard.webp) |
| Showcase · day · Mid | [main](evidence/RQ-01/showcase-day-mid-before.webp) → [high](evidence/RQ-01/showcase-day-mid-high.webp) | [default](evidence/RQ-01/showcase-day-mid-iris-before.webp) → [standard](evidence/RQ-01/showcase-day-mid-iris-standard.webp) | [standard](evidence/RQ-01/showcase-day-mid-standard.webp) |
| Showcase · day · Close | [main](evidence/RQ-01/showcase-day-close-before.webp) → [high](evidence/RQ-01/showcase-day-close-high.webp) | [default](evidence/RQ-01/showcase-day-close-iris-before.webp) → [standard](evidence/RQ-01/showcase-day-close-iris-standard.webp) | [standard](evidence/RQ-01/showcase-day-close-standard.webp) |
| Showcase · night · Island | [main](evidence/RQ-01/showcase-night-island-before.webp) → [high](evidence/RQ-01/showcase-night-island-high.webp) | [default](evidence/RQ-01/showcase-night-island-iris-before.webp) → [standard](evidence/RQ-01/showcase-night-island-iris-standard.webp) | [standard](evidence/RQ-01/showcase-night-island-standard.webp) |
| Showcase · night · Mid | [main](evidence/RQ-01/showcase-night-mid-before.webp) → [high](evidence/RQ-01/showcase-night-mid-high.webp) | [default](evidence/RQ-01/showcase-night-mid-iris-before.webp) → [standard](evidence/RQ-01/showcase-night-mid-iris-standard.webp) | [standard](evidence/RQ-01/showcase-night-mid-standard.webp) |
| Showcase · night · Close | [main](evidence/RQ-01/showcase-night-close-before.webp) → [high](evidence/RQ-01/showcase-night-close-high.webp) | [default](evidence/RQ-01/showcase-night-close-iris-before.webp) → [standard](evidence/RQ-01/showcase-night-close-iris-standard.webp) | [standard](evidence/RQ-01/showcase-night-close-standard.webp) |

## What makes the island look rough

These are native-size crops from the unmodified production build of main. Select a crop to
see its whole frame. Each is a different part of the problem. In particular, the shader
already stamps the ground, and the woods already contain broadleaf trees.

| Crop from main | What to look for |
| --- | --- |
| [![Open field](evidence/RQ-01/crop-meadow.webp)](evidence/RQ-01/craft-day-mid-before.webp) | **Open ground.** The tiny comb marks disappear by Mid. There is almost no change of value across the space between clumps, so the field loses scale. |
| [![Rock strip](evidence/RQ-01/crop-rock.webp)](evidence/RQ-01/craft-day-mid-before.webp) | **Rock.** The recorded rock strip really is long and narrow. A smooth grey fill, gaps between boulders and parallel edges make it resemble a paved lane. |
| [![Eastern woods](evidence/RQ-01/crop-woods.webp)](evidence/RQ-01/craft-day-island-before.webp) | **Canopy.** Closely packed full-size trees form one mass. At Island, the coarse crowns turn individual pines into repeated triangles. |
| [![Night edge](evidence/RQ-01/crop-edge.webp)](evidence/RQ-01/showcase-night-mid-before.webp) | **Woodland boundary.** Tall trees come right to a hard dark cut in the grass. At night the shaded ground and tree bases almost merge. |
| [![Flowers and grass](evidence/RQ-01/crop-scatter.webp)](evidence/RQ-01/craft-day-close-before.webp) | **Meadow scatter.** Isolated, similarly scaled tufts compete with the small flowers. There is little sense of a patch with a centre and a fringe. |
| [![At the spring](evidence/RQ-01/crop-contact.webp)](evidence/RQ-01/craft-day-close-before.webp) | **Contact.** The deposit emerges straight out of unchanged lawn. At the residents' feet the short, evenly filled shadows provide little separation from that same lawn. |
| [![Sand sheet](evidence/RQ-01/crop-sand.webp)](evidence/RQ-01/showcase-day-close-before.webp) | **Beach.** Sand has hardly any distinction between the bank, the upper beach and the treeline. |
| [![Inshore water](evidence/RQ-01/crop-resin.webp)](evidence/RQ-01/showcase-day-close-before.webp) | **Water.** Most of the visible shallows have already reached the same teal. The existing swell is too broad and faint to describe the water surface here. |
| [![Waterline](evidence/RQ-01/crop-bank.webp)](evidence/RQ-01/showcase-day-close-before.webp) | **Shore.** A thin bright lip traces the little straight segments of the ground mesh. Increasing contrast alone would emphasize them. |
| [![Tree shadows](evidence/RQ-01/crop-shadow.webp)](evidence/RQ-01/showcase-night-mid-before.webp) | **Cast shadows.** The silhouette on the sand has straight sides even where the lit crown is round. A softer filter can reduce the contrast of a corner but cannot supply missing geometry. |

## What the switches do

Use the bare parameter names below, joined by `&` after `?`. Each works alone.
These are experiments in the renderer. There is no quality menu, saved setting or GPU
selection in Watch.

| Switch | Change | Boundary |
| --- | --- | --- |
| `rq-ground` | Bake a broad wash from smooth fields at different scales. Darken and cool the water margin, modulate the greens near rock and woods, and soften the seam between ground clays. | The map seeds the wash. Only current recorded tile deposits tint its wear channel. Neither replay has a path cover. No trail is inferred from residents' travel. |
| `rq-press` | Cross the original comb with a second world-space impression, catch light on stone chips and fade fine sand ripples with distance. | Takes the idea of separate height and pigment marks from VIS-10. Uses the existing stamp and shader normals. No displaced geometry. |
| `rq-scatter` | Give neighbouring grass tiles a shared chance of tufts, pair some with smaller companions and group stones around larger boulders. | Uses the production pieces and original exclusions. The dirt and stones stay on their own cover. |
| `rq-forest` | Vary local species preference, size and pigment. Thin and shorten perimeter trees as the wood opens into grass. | Pigment follows position even when instance slots change. Retain the fruit-tree exclusions and the landmark glades. |
| `rq-light` | Lower the warm key, reduce the fill, cool the sky, warm the ground bounce and strengthen blue moonlight. Tighten the shadow box, reduce normal bias and spread the filter. | Takes daylight and twilight from the existing recorded-clock blend. Keeps the resident contact discs. |
| `rq-water` | Use shore distance for a longer turquoise shelf, a broken foam line, a soft contact edge and finer moving normals. | The depth field is the recorded map's coastline. Motion uses the replay tick. |
| `rq-clay` | Add wrapped backlight and a soft edge response, deepen the print normal at Close. | Matte regions only. Retain the existing `_glaze` reflection. |
| `rq-air` | Reconstruct distance and height from orthographic depth. Add cool aerial perspective strongest at Island, attenuate it high on crowns and darken the corners gently. | This is camera treatment. No recorded weather or new terrain. |
| `rq-finish` | Tight shadow fit, larger shadow map, finer waterline and more lens samples. | Keeps the original scatter levels and far-copy shadow casters. |
| `rq-economy` | Reduce the shadow target and filter radius, disable anisotropic stamp filtering and sample the ground grain from above. | Same camera, full drawing buffer and geometry. This stretches marks over the bank. Use separately from Finish. |
| `rq-focus` | Use depth around the centre of the ground for the miniature lens. | Same lens exclusions including Island and reduced motion. |
| `rq-grade` | Try Neutral tone mapping with a daylight-dependent colour grade and a lift in the shadows. | Map only. The baseline uses ACES. |
| `rq-smaa` | Use Three's morphological edge smoothing in place of multisampling the lens target. | The DOM is outside the pass. |
| `rq-ao` | Try half-size GTAO with a map-seeded denoiser on the discrete GPU. | Study only. Includes the extra normal pass in the counts. |

All trials use the same flat replay surface. VIS-11 highlights how much contact and
continuous slopes matter. MT-01 binds heights to a run and MT-02 shares the drawn sheet
with placement. Neither bundled recording supplies that layer. A production port should
apply these colours to MT-02's sheet and check the height reconstruction on recorded
slopes. Do not transplant this branch over that work.

## What to leave out

For a direct comparison use the [original](evidence/RQ-01/detail-default.webp)
and [High](evidence/RQ-01/detail-high.webp) crops of the same trees at
[Showcase Close](evidence/RQ-01/detail.json). The ranking is a visual judgement
informed by the [separate trials](#measurements-by-switch). At the display
limit differences in rendering time are hard to resolve.

| Rank | Candidate | Gain for the cost |
| --- | --- | --- |
| 1 | [Depth focus](evidence/RQ-01/detail-focus.webp) | Blurring the nearer pine draws the eye to the fruit. The effect also obscures detail where a resident can stand. It needs a depth texture. At Island it adds a fullscreen triangle even though the blur is disabled there. Keep the band lens for normal use. |
| 2 | [SMAA](evidence/RQ-01/detail-smaa.webp) | A small improvement on some thin silhouettes. It leaves the angular shadows and replaces lens multisampling. The measured difference at Island is four triangles. No clear speed advantage over the existing lens. |
| 3 | [Neutral and grade](evidence/RQ-01/detail-grade.webp) | The yellow crowns and orange beach gain saturation, at the expense of the chalky surface. At DPR 1.25 the Close window delivered 114.00 fps against 157.35 for default. Keep ACES. |
| 4 | [Half-size GTAO](evidence/RQ-01/detail-ao.webp) | Overlapping crowns gain a little separation. The normals pass pushes the totals to 438,824 / 632,487 / 661,897 triangles even alone. Exclude it at all stops. |

**What I tried on Iris first.** Lean combines `rq-ground`, `rq-scatter`,
`rq-forest` and `rq-light`. Coast adds `rq-water` to Lean. Coast has the
better shallows but its worst Island run fell to [47.64 fps](evidence/RQ-01/iris-check.json).
Dropping water by itself still left a [54.45 fps](evidence/RQ-01/lean-a.json)
Island window. Standard adds `rq-economy` to Lean. Of those three packages
only Standard stayed above the throughput floor across the repetitions. These
runs do not isolate water as the cause of the slow windows.

## How to read the measurements

I used [QX-01's method](QX-01-report.md#1-how-it-was-measured) and the same
`showcase-day1.json` recording for timings. Chrome ran a production build on
loopback, forced with `--force_high_performance_gpu` or `--force_low_power_gpu`.
The harness checks the WebGL renderer on every load. The adapters are the NVIDIA
GeForce RTX 3070 Laptop GPU and Intel Iris Xe. The headed probe without
viewport emulation returned 2560 × 1440 at DPR 1. The second RTX series at
1.25 covers the scale previously seen in QX-01. The 800 × 600 screen in the
headless metadata is Chrome's virtual screen, separate from the screenshot viewport.

- **Playback** uses 1600 × 1000 CSS pixels, 16 ticks/s, six seconds from the start per
  stop. Island fits the map. Mid targets (42,37) and Close (41,47), the same crowded
  places as QX-01. These are fixed test views, not a sweep of every pan position.
  Screenshots instead frame the residents at the spring and the wooded coast.
- **Throughput** is rendered frames divided by elapsed seconds, the measure used in
  the [CV-T09 budget harness](../../../frontend/tests/capture-showcase.py).
  The median and fifth percentile are computed across the reciprocal animation-frame
  intervals, with nearest rank for the fifth percentile. The interval histogram in each
  JSON file retains stalls. At this refresh rate a missed refresh can halve the
  instantaneous rate. The budget applies to throughput. Lower-tail rates are reported
  separately to show hitching.
- **Geometry** is the largest renderer count of a frame, including refreshed shadows
  and postprocessing. Air adds a fullscreen triangle at Island. The normal pass makes
  GTAO much more expensive even with its render target halved on each axis.
- **Work** is a separate [synchronous run](evidence/RQ-01/work.json) on the RTX.
  Reading a pixel ends each frame and waits for the GPU. Its median milliseconds include
  page work and exclude browser compositing. Use this to compare looks when display
  pacing hides the cost. Do not mix its FPS with the paced table.
- Each isolated flag gets a window per tested DPR. Both recommended looks have
  repeated native-scale runs. These are short observations on a shared laptop. Changes
  smaller than the variation between repetitions are unresolved. In particular, do
  not sum single-flag differences to predict the cost of a package.

### What the budget does and does not establish

The two recommendations pass the study's throughput and geometry thresholds
in every measured window. Neither delivers an uninterrupted 60 fps in every
window. Standard's lowest fifth percentiles were 81.97 / 55.25 / 54.95 fps
on Iris. High's lowest at native scale were 54.95 / 54.64 / 41.49 on RTX.

For **tick continuity**, the [first Standard run](evidence/RQ-01/economy-a.json)
at Close had a 163.6 ms interval and the observer saw a jump to tick 22.
The [High repeat](evidence/RQ-01/rtx-repeat.json) at Close had jumps to
43 and 59. The other recommended windows showed consecutive transitions.
Gaps also affected defaults on both GPUs and some isolated and rejected
trials. The `skipped` arrays give the tick seen after each gap. The
[Iris ground trial](evidence/RQ-01/iris.json) in particular had a 4030.2 ms
interval and averaged 41.18 fps at Island. Its
[repeat](evidence/RQ-01/iris-check.json) delivered 131.83. The data cannot
separate contention from renderer costs. Repeat on an idle machine and check
the full camera grid on the integrated terrain before signing production
CV-T09. This study makes no claim of passing that broader check.

### Reproduction

**Where the code lives.** Only this report, the card and the evidence are on main.
The study code, the `?rq-*` and `?qx-*` flags and the scripts named below
(`tests/rq01-capture.py`, `tests/rq01-evidence.py`, `tests/qx01-capture.py`) exist
only on the branch `task/RQ-01-render-look-study`: study commit `1cb70b1`, handoff
commit `6fa8692`. Check out that branch to reproduce; keep it until a look is ported.

Use the locked install and the browser prerequisites of QX-01. Set
`LIVING_WORLD_TMP` to the scratch directory and remove the provider key before
launch. For main, export the tracked frontend sources, public directory, HTML and
build configuration from the baseline in [captures.json](evidence/RQ-01/captures.json)
to a clean scratch directory. Use the same locked dependencies and Vite to build
that copy. The commands below run from the study's `frontend` directory. Substitute
the path to that production build for `<main-dist>`. Chrome's path can be supplied
with `--chrome`. Run each window in the foreground and keep GPU work serial.
The local server asks the OS for an available port. If Chrome reports
`ERR_UNSAFE_PORT`, repeat that command to allocate a different port.

```sh
pnpm build
python -B tests/rq01-capture.py shots main --dist <main-dist>
python -B tests/rq01-capture.py shots looks --cases default,high,coast
python -B tests/rq01-capture.py shots low-looks --gpu low --cases default,coast
python -B tests/rq01-capture.py shots final-rtx --cases default,standard
python -B tests/rq01-capture.py shots final-low --gpu low --cases standard
python -B tests/rq01-capture.py detail detail --cases default,focus,smaa,grade,ao,high
python -B tests/rq01-capture.py timing optics-1 --cases default,light,air,focus,grade,smaa,ao,finish
python -B tests/rq01-capture.py timing optics-125 --dpr 1.25 --cases finish,ao,smaa,grade,focus,air,light,default
python -B tests/rq01-capture.py timing terrain-1 --cases ground,press,scatter,forest,water,clay,coast,high,full
python -B tests/rq01-capture.py timing iris --gpu low --cases default,ground,scatter,forest,water,light,coast
python -B tests/rq01-capture.py timing terrain-125 --dpr 1.25 --cases full,high,coast,clay,water,forest,scatter,press,ground,air,finish
python -B tests/rq01-capture.py timing revision-1 --cases finish,air
python -B tests/rq01-capture.py timing iris-repeat --gpu low --cases coast,default
python -B tests/rq01-capture.py timing iris-check --gpu low --cases ground,light,coast
python -B tests/rq01-capture.py timing rtx-repeat --cases default,high,coast
python -B tests/rq01-capture.py work work --cases default,coast,high
python -B tests/rq01-capture.py timing lean-a --gpu low --cases lean
python -B tests/rq01-capture.py timing lean-rtx --cases lean,high
python -B tests/rq01-capture.py timing lean-b --gpu low --cases lean
python -B tests/rq01-capture.py timing lean-125 --dpr 1.25 --cases lean
python -B tests/rq01-capture.py timing lean-c --gpu low --cases lean
python -B tests/rq01-capture.py timing economy-a --gpu low --cases economy,standard
python -B tests/rq01-capture.py timing economy-rtx --cases economy,standard
python -B tests/rq01-capture.py timing economy-b --gpu low --cases standard
python -B tests/rq01-capture.py timing economy-125 --dpr 1.25 --cases standard,economy
python -B tests/rq01-capture.py timing economy-c --gpu low --cases standard
python -B tests/rq01-capture.py work economy-work --cases standard
python -B tests/rq01-evidence.py --out <fresh-output-directory>
```

The first optics build preceded the ground work. The air and finish shots exposed
a seabed outline in the fog and a coarse bank. The final results replace those
two isolated measurements with runs of the corrected build. The harness records
the full query in every variant. The evidence packer names each package by that
query, so the two earlier Standard candidates appear as Coast and Lean. `full`
adds the grade, depth focus, SMAA and GTAO to High as a stress test.
SMAA takes precedence over lens MSAA in that test.
No package or adapter setting changes the unflagged view.

## Proposed text for owner review

The following is a proposed amendment to
[frontend-design-v0.2](../../spec/frontend-design-v0.2.md). No specification
or ADR has been edited. This proposal retains the owner's geometry limit
for **both** tiers, including the frames that refresh the sun map.

| Location | Proposed replacement or addition |
| --- | --- |
| §2.1 Material and daylight | Retain the existing matte clay, baked occlusion and glazed surfaces. Use warm directional daylight, cool skylight, ground bounce and blue moonlight. High adds a soft matte rim, stronger Close-only print relief and fine ground impressions. Both tiers retain ACES. |
| §3.1 Lens, after the existing exclusions | Use a two-sample lens target in Standard and four samples in High. High also applies a subtle vignette and distance and height tint to the map. The tilt-shift blur keeps its existing stops and reduced-motion rule. Elements drawn in the DOM stay outside all passes. |
| §3.3 First bullet and every-stop budget | At 1600 × 1000 CSS pixels and DPR 1, at Island, Mid and Close, Standard on Iris Xe and High on RTX 3070 Laptop each require at least 60 rendered frames per second during recorded playback at 16 ticks per second. Each tier allows at most 400,000 triangles in any frame, counting every pass including refreshed shadows. Report higher pixel ratios separately. |
| §3.3 Distance detail and scatter shadows | Both tiers draw the existing `_map`, `_mid` and sculpt at Island, Mid and Close respectively. Both cast from `_map`. Fit the shadow camera to the visible volume. Use a 1024-square map in Standard and 4096-square in High. Standard projects grain from above on the ground and omits anisotropic stamp filtering. Keep the existing drawing-buffer DPR cap. No screen-space ambient occlusion. |
| §4.1 Deterministic island and ground | Keep the map clays, terrain centres and bank. Blend cover edges. Use the map hash for broad pigment variation, with cooler water margins and darker wood and rock margins. The sole run-dependent ground treatment is a local tint beneath a deposit on a recorded tile in the current frame. It vanishes with that row. Do not draw paths from travel. |
| §4.1 Woods bullet | Use mixed conifer and broadleaf stands. Thin and shorten trees at edges. Vary shade by tile. Keep the low undergrowth, landmark clearances and excluded sculpts. |
| §4.1 Rock and grass bullet | Group boulders and small stones on rock. Cluster and vary the size of grass and flowers. Keep the existing bush, moss, beach and reed placement restrictions and the overlap fade. |
| §4.1 Shoreline and water addition | Sample the bank with 8 cells per tile side at the waterline in Standard and 16 in High. Standard keeps the existing resin. High extends the shallow gradient and anchors a soft foam line to the shore. Advance the normals only with the recorded tick. |
| §4.6 Lighting | Apply the existing one-hour daylight interpolation to the key, fill, bounce and rim, as well as to water and the High distance tint. |
| §5.1 Controls addition | Offer Standard and High as display settings. Start in Standard unless the observer selects High. Neither setting requests a different adapter. |
| §12 CV-T09 | Measure each tier at the stops and reference conditions of §3.3 on a named replay. In each six-second sample record throughput, median and fifth-percentile FPS, peak triangles and whether every tick was shown in order. Recheck the places with the most geometry after changing scatter. |
| §12 CV-T13, CV-T16 and CV-T18 | Run the existing determinism, day/night recognition and lens checks on both tiers. Include a seek that removes a deposit and a coast view that extends beyond the seabed. |

Compared with [the earlier tier proposal](QX-01-report.md#7-spec-lines-a-later-implementation-task-would-change),
High spends geometry on the waterline and keeps the same scatter copies as
Standard. The Mid peak already approaches the ceiling. The [QX-01 measurements](QX-01-report.md)
show why the finer trees and drawn-copy shadows would require revisiting it.
Check both tiers at the drawing-buffer cap before promising performance at
that scale. The budget here is for DPR 1.

The proposed setting is a production decision. This study implements query switches only.
The markup, tier selection, and broader qualification of cameras and maps would belong
to the implementation task. No change to the replay boundary, fixed camera, D8 or D9.

[ADR 0015](../../adr/0015-frontend-rendering-v2.md) has one affected decision,
**Performance budget**. Record the following in a successor decision, preserving the
accepted ADR. “Standard on Iris Xe and High on RTX 3070 Laptop share the all-pass,
all-stop budget of §3.3. Both draw identical recorded content. Tier selection changes
presentation only and cannot select the browser's GPU.” All other decisions stand.

## Measurements by switch

Each cell gives **throughput · median · fifth-percentile FPS · peak triangles**.
A bare name denotes one `rq-` switch. Standard, Coast, Lean, High and Full are combinations.
Rows labelled repeat or check are separate observations. Use the linked JSON for
intervals, elapsed time, camera, adapter, draw calls and tick continuity.

### RTX 3070 · native DPR 1

[optics-1](evidence/RQ-01/optics-1.json) · [terrain-1](evidence/RQ-01/terrain-1.json) · [rtx-repeat](evidence/RQ-01/rtx-repeat.json) · [lean-rtx](evidence/RQ-01/lean-rtx.json) · [economy-rtx](evidence/RQ-01/economy-rtx.json)

| Trial | Island | Mid | Close |
| --- | ---: | ---: | ---: |
| default | 163.34 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| light | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 347,738 | 165.00 · 163.93 · 161.29 · 346,579 |
| air | 165.00 · 163.93 · 161.29 · 264,347 | 165.00 · 163.93 · 161.29 · 351,382 | 161.68 · 163.93 · 161.29 · 346,579 |
| focus | 164.67 · 163.93 · 161.29 · 264,347 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| grade | 165.00 · 163.93 · 161.29 · 264,347 | 165.00 · 163.93 · 161.29 · 351,382 | 162.50 · 163.93 · 161.29 · 346,579 |
| smaa | 165.00 · 163.93 · 163.93 · 264,350 | 165.00 · 163.93 · 161.29 · 351,385 | 165.00 · 163.93 · 161.29 · 346,582 |
| ao | 165.00 · 163.93 · 161.29 · 438,824 | 165.00 · 163.93 · 161.29 · 632,487 | 165.00 · 163.93 · 161.29 · 661,897 |
| finish | 164.33 · 163.93 · 161.29 · 302,814 | 164.17 · 163.93 · 161.29 · 386,206 | 165.00 · 163.93 · 161.29 · 385,047 |
| ground | 164.33 · 163.93 · 161.29 · 264,346 | 162.34 · 163.93 · 163.93 · 351,382 | 163.33 · 163.93 · 161.29 · 346,579 |
| press | 164.83 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 133.67 · 163.93 · 55.56 · 346,579 |
| scatter | 163.51 · 163.93 · 161.29 · 266,356 | 164.83 · 163.93 · 163.93 · 356,620 | 164.83 · 163.93 · 163.93 · 346,676 |
| forest | 163.83 · 163.93 · 161.29 · 260,000 | 165.00 · 163.93 · 161.29 · 349,506 | 165.00 · 163.93 · 161.29 · 341,067 |
| water | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 163.93 · 351,382 | 165.00 · 163.93 · 163.93 · 346,579 |
| clay | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 163.93 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| coast | 164.00 · 163.93 · 161.29 · 262,010 | 164.83 · 163.93 · 161.29 · 351,100 | 114.67 · 163.93 · 54.95 · 341,164 |
| **high** | 123.38 · 163.93 · 54.95 · 300,479 | 99.17 · 163.93 · 54.64 · 389,568 | 119.50 · 163.93 · 41.49 · 378,974 |
| full | 132.00 · 163.93 · 55.25 · 512,259 | 110.55 · 163.93 · 41.32 · 712,645 | 134.70 · 163.93 · 81.97 · 728,069 |
| default repeat | 164.84 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| **high repeat** | 165.00 · 163.93 · 161.29 · 300,479 | 165.00 · 163.93 · 161.29 · 389,568 | 155.17 · 163.93 · 161.29 · 379,632 |
| coast repeat | 165.00 · 163.93 · 161.29 · 262,010 | 164.50 · 163.93 · 161.29 · 351,100 | 165.00 · 163.93 · 161.29 · 341,164 |
| lean (lean-rtx) | 164.67 · 163.93 · 161.29 · 262,010 | 165.00 · 163.93 · 161.29 · 351,100 | 165.00 · 163.93 · 161.29 · 341,164 |
| **high (lean-rtx)** | 165.00 · 163.93 · 161.29 · 300,479 | 165.00 · 163.93 · 161.29 · 389,568 | 165.00 · 163.93 · 161.29 · 379,632 |
| economy (economy-rtx) | 164.67 · 163.93 · 161.29 · 264,346 | 164.33 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| **standard (economy-rtx)** | 162.84 · 163.93 · 161.29 · 262,010 | 165.01 · 163.93 · 161.29 · 351,100 | 165.00 · 163.93 · 161.29 · 341,164 |

### RTX 3070 · comparison DPR 1.25

[optics-125](evidence/RQ-01/optics-125.json) · [terrain-125](evidence/RQ-01/terrain-125.json) · [lean-125](evidence/RQ-01/lean-125.json) · [economy-125](evidence/RQ-01/economy-125.json)

| Trial | Island | Mid | Close |
| --- | ---: | ---: | ---: |
| finish | 165.00 · 163.93 · 161.29 · 302,814 | 165.00 · 163.93 · 161.29 · 386,206 | 160.34 · 163.93 · 161.29 · 385,047 |
| ao | 162.67 · 163.93 · 161.29 · 438,824 | 164.00 · 163.93 · 163.93 · 632,487 | 154.84 · 163.93 · 82.64 · 661,897 |
| smaa | 165.00 · 163.93 · 161.29 · 264,350 | 165.00 · 163.93 · 161.29 · 351,385 | 165.00 · 163.93 · 161.29 · 346,582 |
| grade | 164.83 · 163.93 · 161.29 · 264,347 | 137.53 · 163.93 · 54.95 · 351,382 | 114.00 · 163.93 · 54.95 · 346,579 |
| focus | 153.19 · 163.93 · 82.64 · 264,347 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| air | 165.00 · 163.93 · 161.29 · 264,347 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| light | 148.85 · 163.93 · 82.64 · 264,346 | 164.67 · 163.93 · 161.29 · 347,738 | 165.00 · 163.93 · 161.29 · 346,579 |
| default | 146.85 · 163.93 · 82.64 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 157.35 · 163.93 · 161.29 · 346,579 |
| full | 104.62 · 163.93 · 33.11 · 512,259 | 72.76 · 161.29 · 33.00 · 712,645 | 106.00 · 163.93 · 41.15 · 728,069 |
| **high** | 90.57 · 163.93 · 41.15 · 300,479 | 102.50 · 163.93 · 41.15 · 389,568 | 138.72 · 163.93 · 81.97 · 379,632 |
| coast | 165.00 · 163.93 · 161.29 · 262,010 | 165.00 · 163.93 · 161.29 · 351,100 | 129.11 · 163.93 · 54.95 · 341,164 |
| clay | 147.33 · 163.93 · 82.64 · 264,346 | 137.89 · 163.93 · 54.95 · 351,382 | 120.67 · 163.93 · 54.95 · 346,579 |
| water | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| forest | 165.00 · 163.93 · 161.29 · 260,000 | 165.00 · 163.93 · 161.29 · 349,506 | 165.00 · 163.93 · 163.93 · 341,067 |
| scatter | 165.00 · 163.93 · 161.29 · 266,356 | 165.00 · 163.93 · 161.29 · 356,620 | 165.00 · 163.93 · 161.29 · 346,676 |
| press | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| ground | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |
| lean (lean-125) | 164.84 · 163.93 · 161.29 · 262,010 | 165.00 · 163.93 · 161.29 · 351,100 | 165.00 · 163.93 · 161.29 · 341,164 |
| **standard (economy-125)** | 164.83 · 163.93 · 161.29 · 262,010 | 165.00 · 163.93 · 161.29 · 351,100 | 165.00 · 163.93 · 161.29 · 341,164 |
| economy (economy-125) | 165.00 · 163.93 · 161.29 · 264,346 | 165.00 · 163.93 · 161.29 · 351,382 | 165.00 · 163.93 · 161.29 · 346,579 |

### Iris Xe · native DPR 1

[iris](evidence/RQ-01/iris.json) · [iris-repeat](evidence/RQ-01/iris-repeat.json) · [iris-check](evidence/RQ-01/iris-check.json) · [lean-a](evidence/RQ-01/lean-a.json) · [lean-b](evidence/RQ-01/lean-b.json) · [lean-c](evidence/RQ-01/lean-c.json) · [economy-a](evidence/RQ-01/economy-a.json) · [economy-b](evidence/RQ-01/economy-b.json) · [economy-c](evidence/RQ-01/economy-c.json)

| Trial | Island | Mid | Close |
| --- | ---: | ---: | ---: |
| default | 119.21 · 163.93 · 55.25 · 264,346 | 109.50 · 161.29 · 54.95 · 351,382 | 93.41 · 83.33 · 54.95 · 346,579 |
| ground | 41.18 · 82.64 · 54.95 · 263,938 | 107.62 · 161.29 · 55.25 · 351,382 | 78.76 · 82.64 · 41.32 · 346,579 |
| scatter | 94.74 · 83.33 · 54.95 · 266,356 | 86.90 · 82.64 · 54.64 · 356,620 | 82.00 · 82.64 · 41.32 · 346,676 |
| forest | 105.85 · 161.29 · 55.25 · 260,000 | 88.25 · 82.64 · 54.35 · 349,506 | 83.67 · 82.64 · 41.32 · 340,409 |
| water | 110.88 · 163.93 · 54.95 · 264,346 | 86.33 · 82.64 · 41.49 · 351,382 | 79.59 · 82.64 · 41.32 · 346,579 |
| light | 99.80 · 84.03 · 54.95 · 264,346 | 83.33 · 82.64 · 41.32 · 347,738 | 76.93 · 82.64 · 41.15 · 346,579 |
| coast | 83.75 · 82.64 · 41.32 · 262,010 | 84.66 · 82.64 · 41.32 · 351,100 | 103.57 · 158.73 · 54.95 · 341,164 |
| coast repeat | 117.55 · 163.93 · 55.56 · 262,010 | 113.16 · 161.29 · 55.25 · 351,100 | 108.17 · 161.29 · 54.95 · 341,164 |
| default repeat | 137.36 · 163.93 · 81.30 · 264,346 | 114.55 · 161.29 · 55.25 · 351,382 | 108.06 · 161.29 · 54.95 · 346,579 |
| ground check | 131.83 · 163.93 · 81.30 · 264,346 | 108.67 · 161.29 · 54.95 · 351,382 | 103.00 · 158.73 · 54.64 · 346,579 |
| light check | 137.89 · 163.93 · 81.97 · 264,346 | 111.56 · 161.29 · 55.25 · 347,738 | 101.67 · 158.73 · 54.95 · 346,579 |
| coast check | 47.64 · 54.95 · 23.64 · 262,010 | 80.17 · 82.64 · 41.15 · 351,100 | 99.00 · 157.49 · 41.49 · 341,164 |
| lean (lean-a) | 54.45 · 54.95 · 27.40 · 262,010 | 66.93 · 82.64 · 33.00 · 351,100 | 102.23 · 158.73 · 54.64 · 341,164 |
| lean (lean-b) | 129.33 · 163.93 · 80.65 · 262,010 | 106.06 · 161.29 · 55.25 · 351,100 | 62.31 · 55.25 · 33.00 · 341,164 |
| lean (lean-c) | 123.16 · 163.93 · 80.65 · 262,010 | 106.29 · 161.29 · 54.95 · 351,100 | 99.33 · 84.03 · 54.64 · 341,164 |
| economy (economy-a) | 164.67 · 163.93 · 161.29 · 264,346 | 122.05 · 163.93 · 80.65 · 351,382 | 118.00 · 161.29 · 55.56 · 346,579 |
| **standard (economy-a)** | 140.55 · 163.93 · 81.97 · 262,010 | 119.71 · 163.93 · 80.65 · 351,100 | 116.60 · 161.29 · 81.30 · 341,164 |
| **standard (economy-b)** | 139.70 · 163.93 · 81.97 · 262,010 | 113.33 · 161.29 · 55.25 · 351,100 | 100.33 · 83.33 · 54.95 · 341,164 |
| **standard (economy-c)** | 147.00 · 163.93 · 81.97 · 262,010 | 121.26 · 161.29 · 80.65 · 351,100 | 120.38 · 161.29 · 80.65 · 341,164 |

### Synchronous frame work on RTX 3070 at DPR 1

Median milliseconds to pixel readback from [work.json](evidence/RQ-01/work.json) and [economy-work.json](evidence/RQ-01/economy-work.json).

| Look | Island | Mid | Close |
| --- | ---: | ---: | ---: |
| default | 4.600 | 4.700 | 3.900 |
| coast | 10.900 | 5.500 | 3.600 |
| high | 6.000 | 3.700 | 3.600 |
| standard | 3.700 | 3.600 | 3.500 |
