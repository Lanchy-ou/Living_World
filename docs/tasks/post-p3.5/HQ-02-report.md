# HQ-02 · What actually softens the cottage?

[Task and handoff](HQ-02.md) · [Study plan](HQ-plan.md) · [Native crops](evidence/HQ-02/)

**Reduce tilt-shift strength and try four samples on the lens target first.**
At the top of the Mid view the chimney loses 69% of its daylight edge energy.
At the bottom Ella loses 82%. In the centre, turning blur off leaves the roof
ripples intact. Four samples smooth the bright ridge, but the blue surface
still lacks separate tile lips. Spend the next art pass on overlap, cut edges
and the recess around the windows.

**Performance status — CONTENDED (provisional).** The shared laptop reached
100% GPU utilisation. A later 31.5-second idle check also exceeded 10% on
multiple readings. No timing in this report is clean. The coordinator will
use HQ-00's capture and benchmark scripts on an idle GPU. The ranking here
uses the pictures, edge measurements and extra rendering work. A reliable
ranking per millisecond awaits that pass.

[![Chimney by day, dusk and night. Default, off, reduced radius.](evidence/HQ-02/lens-close.webp)](evidence/HQ-02/lens-close.webp)

## Reading the evidence

Each sheet starts with the unflagged canvas. Rows run day, dusk, night.
Open a link at native size. Compare each experimental column with the first.
The additional resolve and zero-sample columns isolate the effect of moving
Island off the canvas and removing MSAA. All crops are lossless WebP with
text in the gutters. The DPR trial shows the same CSS rectangle with more pixels.

| Comparison | Island | Mid | Close |
| --- | --- | --- | --- |
| Lens at the chimney | [island](evidence/HQ-02/lens-island.webp) | [mid](evidence/HQ-02/lens-mid.webp) | [close](evidence/HQ-02/lens-close.webp) |
| Resolution and target samples | [island](evidence/HQ-02/samples-island.webp) | [mid](evidence/HQ-02/samples-mid.webp) | [close](evidence/HQ-02/samples-close.webp) |
| Post AA and temporal AA | [island](evidence/HQ-02/edges-island.webp) | [mid](evidence/HQ-02/edges-mid.webp) | [close](evidence/HQ-02/edges-close.webp) |
| Sun shadow | [island](evidence/HQ-02/shadows-island.webp) | [mid](evidence/HQ-02/shadows-mid.webp) | [close](evidence/HQ-02/shadows-close.webp) |
| Contact and occlusion | [island](evidence/HQ-02/depth-island.webp) | [mid](evidence/HQ-02/depth-mid.webp) | [close](evidence/HQ-02/depth-close.webp) |
| Environment and material | [island](evidence/HQ-02/light-island.webp) | [mid](evidence/HQ-02/light-mid.webp) | [close](evidence/HQ-02/light-close.webp) |
| Tone and output transfer | [island](evidence/HQ-02/tone-island.webp) | [mid](evidence/HQ-02/tone-mid.webp) | [close](evidence/HQ-02/tone-close.webp) |
| Data texture sampling | [island](evidence/HQ-02/texture-island.webp) | [mid](evidence/HQ-02/texture-mid.webp) | [close](evidence/HQ-02/texture-close.webp) |
| Ella at the lower edge | Lens disabled | [Mid](evidence/HQ-02/ella-mid.webp) | [Close](evidence/HQ-02/ella-close.webp) |

### What is held fixed

The [test page](../../../frontend/tests/hq02-trial.mjs) calls the real
`openWatch` on the bundled Showcase replay. Only this harness adds the
unchanged `village.glb` cottage at (13.3, 36.4) and a standing copy of
Ella at (12.2, 38.15) as scale references. These are display specimens
outside recorded state. A house does not exist in the replay. Regular Watch
never loads the village. The test figure has no HUD, bobbing or additional
foot disc. Existing resident contact discs stay on the map.

- Chrome 158.0.8127.108, WebGL 2 via ANGLE D3D11. The viewport is
  1600 × 1000 CSS pixels. Watch occupies 1600 × 924. The verified RTX 3070
  Laptop adapter at DPR 1.25 draws 2000 × 1155, the verified Iris Xe at DPR
  1 draws 1600 × 924. Visual sheets use the RTX. A fixed drawing ratio of
  1.5 gives 2400 × 1386, the current cap. The harness reads the drawing
  buffer and actual multisample allocations in WebGL.
- Ticks 36, 87 and 90 are 12:00, 20:30 and 21:00. The daylight factors are
  1, 0.5 and 0. The camera keeps Watch's 28° yaw and 45° pitch. Island fits
  the map. Mid and Close show 15 and 6.5 tiles vertically. The harness selects
  `_map`, `_mid` and the sculpt respectively. These are different meshes.
  Only compare the same stop horizontally. The principal view, roof near
  the upper edge and figure near the lower edge each have a fixed target.
  A first peripheral framing clipped the chimney. I moved the whole matched
  roof series down to include its complete silhouette.
- [QX-01](QX-01-report.md) established the browser adapter selection, existing
  shadow fit, coarse casters and weak return from depth focus. [RQ-01](RQ-01-report.md)
  found depth focus could obscure a resident and a GTAO normal pass could
  break the geometry budget. [RQ-02](RQ-02-report.md) isolated geometry and
  normal errors. I keep their stock production assets and caster policy.
  This run adds a measured building and figure at the band edges, real dusk,
  fine window trim and a depth reuse path. There is no new sculpt, grade
  stack, finer scatter, HDRI or kit redirect.

## Lens

The original radius is 1.5 CSS px at Mid and 2 at Close, multiplied by DPR
and a smooth ramp starting 32% of frame height from the centre.
`?hq-off` sets only that radius to zero, preserving the two-sample half-float
target, linear resolve, tone map and colour conversion. Switching straight
to direct canvas shading would change AA too. `?hq-gentle` uses 38% of
the existing radius with the same ramp and exclusions. Both keep Island direct.

The metric is variance of the five-point Laplacian of encoded RGB luma
(0.2126, 0.7152, 0.0722) in a native rectangle, excluding a one-pixel border.
It measures local high frequencies, including aliasing. Compare within each
matched row. The fractions are relative to blur off. The building rectangle
contains chimney, ridge and part of the slope. The resident rectangle
contains the whole standing figure. The exact boxes are in
[the packer](../../../frontend/tests/hq02-evidence.py).

| Stop and region | Light | Default | Off | Gentle | Default retained | Gentle retained |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mid roof | day | 198.03 | 630.73 | 383.53 | 31.4% | 60.8% |
| Mid roof | dusk | 103.38 | 361.10 | 208.93 | 28.6% | 57.9% |
| Mid roof | night | 77.33 | 252.77 | 152.72 | 30.6% | 60.4% |
| Mid Ella | day | 516.59 | 2870.24 | 1255.04 | 18.0% | 43.7% |
| Mid Ella | dusk | 277.51 | 1432.11 | 667.73 | 19.4% | 46.6% |
| Mid Ella | night | 189.91 | 967.02 | 456.46 | 19.6% | 47.2% |
| Close roof | day | 212.79 | 481.81 | 346.44 | 44.2% | 71.9% |
| Close roof | dusk | 139.18 | 330.05 | 235.72 | 42.2% | 71.4% |
| Close roof | night | 87.30 | 207.10 | 144.14 | 42.2% | 69.6% |
| Close Ella | day | 484.30 | 1756.68 | 918.40 | 27.6% | 52.3% |
| Close Ella | dusk | 283.09 | 922.74 | 523.03 | 30.7% | 56.7% |
| Close Ella | night | 178.61 | 584.55 | 326.48 | 30.6% | 55.9% |

**Keep gentle.** It brings back mortar lines and the separation between the
boots, leaving a soft margin around the miniature. **Drop off as a default.**
It restores the most detail, including the jagged edge of the cap. Keep it as
an inspection control. In the central 2000 × 715 strip of the main view
the largest off or gentle difference was 13 pixels, at most one code value.
The centre already receives zero blur. The large losses in the table apply
to the periphery alone.

## Sampling and thin edges

[![Matched roof silhouette, before and after AA](evidence/HQ-02/ridge.webp)](evidence/HQ-02/ridge.webp)

I measured the dark blue edge between the chimney and right gable. In each
column the first falling crossing of luma 130 is located by linear interpolation.
The mean absolute second difference of that height reacts to alternating
steps along the diagonal. Lower means a smoother trace. This one daylight
edge includes 170 columns, or 204 at 1.5, with heights expressed in pixels
of the 1.25 image. Blurring can improve this metric, so also read the
window bar and Ella's strap. The four-sample canvas is already in use on
Island. Target MSAA applies to Mid and Close.

| Flag | Edge step | Verdict and visible effect |
| --- | ---: | --- |
| Default | 0.586 | Keep the direct Island path. Both GPUs really allocated 2 samples at Mid and Close. |
| `hq-msaa` | 0.272 | Keep. 4 actual samples, 54% lower step measure. Cleanest static trace with no history. |
| `hq-noaa` | 0.725 | Drop. Single-sample linear target. Stair steps return at the window and diagonal. |
| `hq-dpr` | 0.497 | Tier-only. The higher native density helps the fine bars. The buffer grows by 44% over 1.25 and 125% over 1. |
| `hq-smaa` | 0.317 | Drop. Three linear passes improve some edges but leave the top of the mullion uneven. |
| `hq-fxaa` | 0.349 | Drop. Smoother roof, softer lettering-sized details. Applied after ACES and sRGB encoding. The stock shader logged ANGLE gradient and initialisation warnings on both adapters. |
| `hq-taa` | 0.273 | Drop. Four jittered draws accumulated over four frames nearly tie MSAA in a still. Without motion vectors the previous three views remain visible during a pan. |

All three post AA trials replace target MSAA. Use the zero-sample control
when isolating their contribution. [Pan and settled destination](evidence/HQ-02/pan.webp)
compare the first frame after a 48 CSS px translation and five frames later.

## Shadows and occlusion

Look under the sill and where the feet meet the ground in
[Close](evidence/HQ-02/depth-close.webp). Compare the gable and the cast
shadow in [Mid](evidence/HQ-02/shadows-mid.webp). The normal sun uses a
2048-square PCF map, radius 2.4, depth bias −0.0004, normal bias 0.012.
Three r187's `WebGLShadowMap.js` replaces `PCFSoftShadowMap` with PCF and
issues a warning. That enum has no distinct result to time. The softer
trial therefore widens the working PCF kernel.

| Flag | Change | Verdict |
| --- | --- | --- |
| `hq-size` | 4096 square, same fit | Tier-only. A tighter contact at the corner and harder shadow from Ella. Four times the shadow pixels, with little improvement in the roof. |
| `hq-fit` | Project visible ground onto both sun axes, allow 3.5 tiles of height and a 0.25 margin | Keep for testing. Slightly cleaner edges without a larger allocation. The original fit already follows the view. Recheck texel stability while panning and bounds on relief before adopting it. |
| `hq-bias` | Lower normal bias to 0.003 alone | Drop. Darkens narrow joins but adds uneven dark marks on the lit clay. Little benefit at Island. |
| `hq-soft` | PCF radius 4.8 | Drop. Spreads the feet and the house shadow, weakening contact. |
| `hq-vsm` | Variance shadow mapping | Drop. Cleaner broad silhouette in places, weaker definition on the window, 419,606 peak triangles versus 292,316 here. Already over the owner limit. |
| `hq-resolve` | Run the two-sample linear target even on Island, radius zero there | Drop. Control for the depth passes. Island changes sample pattern and shading path. |
| `hq-contact` | March ten depth samples up to 0.22 tile toward the key | Drop. Gives the shutter and tunic a dark edge but can shade unrelated overlaps. Loses contacts outside the image. |
| `hq-sao`, `hq-sao-half` | Three SAO spiral over 0.4 tile, view-space derivative normals | Drop both. Shading below the windows is broad. Both lose the very small seams. |
| `hq-gtao`, `hq-gtao-half` | Three GTAO, depth normals, 0.4 tile radius, 0.45 thickness, fixed magic-square pattern | Drop full. Half is tier-only for a later option. It separates the boot soles and sill from their surroundings but introduces small dark fringes. Exclude both from the first High tier. |

**Depth reuse worked.** A resolved depth texture replaces the separate
normal draw from the earlier trials. Contact, SAO and GTAO each draw a mask
and a full-size, depth-weighted nine-tap composite before the lens. Half uses
1000 × 578 instead of 2000 × 1155 on the RTX and 800 × 462 instead of
1600 × 924 on Iris. The depth stays full size. Mask and resolve cost two
triangles at Mid and Close and three including the Island output pass.
Measured peaks were 292,319 triangles and 112 calls in each trial. These
are local peaks in the still life. They cannot certify the busiest map view.

For a measure of where the effect lands, the daylight Close window and Ella
crop is 256 × 279 pixels. Count pixels where any RGB channel changes by more
than 8 codes against the default. Contact affects 8.2%, SAO 7.5%, half SAO
7.3%, GTAO 14.5% and half GTAO 14.1%. A larger area can also mean more
unwanted shade. All three multiply the resolved colour, so they darken
direct illumination too. Transparent surfaces without depth writes inherit
the underlying depth. Bright halos, noisy thin edges and offscreen occluders
need attention before this could be a general lighting solution.

## Fill, colour and material

[![Unchanged cottage with Ella and fruit tree. Standard on the left and the physical material trial on the right.](evidence/HQ-02/cottage.webp)](evidence/HQ-02/cottage.webp)

The daylight [shutters](evidence/HQ-02/light-close.webp), dusk
[figure](evidence/HQ-02/tone-close.webp) and night
[ground](evidence/HQ-02/texture-island.webp) are the most useful checks.

| Flag | Change | Verdict |
| --- | --- | --- |
| `hq-sky` | Add a small generated PMREM fill, intensity 0.08 in daylight | Tier-only. Brings out the recessed side window and cool shoulder of the roof. Raising the entire shadow side also reduces separation from the trim. |
| `hq-replace` | Replace hemisphere with that environment at 0.30 in daylight | Drop. Broad daylight fill is close, but the fixed palette loses some moonlit separation. Keep the changing hemisphere. |
| `hq-agx` | AgX at the existing exposure | Drop. The wood, red tunic and green shutters look chalkier and less distinct at dusk. |
| `hq-neutral` | Neutral at the existing exposure | Drop. Rich ochre and deep teal, but the face and shaded timber become harder to read. |
| `hq-exposure` | ACES at 1.20 instead of 1.06 | Drop. Helps night a little and bleaches the pale ground by day. Keep ACES at 1.06. |
| `hq-linear` | Send linear values to the display as a negative control | Drop. Night boots and hair almost disappear. Keep one sRGB output transform. |
| `hq-stamp` | Intentionally treat the clay and ground data stamps as sRGB | Drop. Darkens the field and shifts the marks. These channels store heights, noise and masks. Leave them untagged. |
| `hq-aniso` | Reduce both stamps from 4× anisotropy to 1× | Drop as an upgrade. The complete daylight Mid and Close images matched and the Island maximum change was one code. There is no evidence here for a higher setting. Check an oblique textured roof separately. |
| `hq-mip` | Disable both mip chains, use linear minification | Drop. Grain breaks up the lawn at Island. Preserve the trilinear mip chain. |
| `hq-physical` | MeshPhysical in place of MeshStandard on props and figures | Tier-only for selectively glazed objects. The apple and red sill beads catch light. Broad roof shine emphasizes the continuous ripples. Leave general clay matte. |

The environment is a 256 × 128 linear equirectangular texture built once per
stage from Watch's sky, ground, fill and sun colours, with a broad bright strip.
Three prefilters it. Intensity falls to 19% at night. Only the original
hemisphere changes hue with the clock among these two sources. PMREM setup
is outside the frame samples. The fixture uses vertex pigments. A future
colour texture should decode from sRGB, with normal and roughness data kept
linear. This study did not test a candidate's UV layout or texture atlas.

The material trial uses the existing `_glaze` attribute, including 0.135
on the roof, 0.30–0.35 on fruit and 1 on spring resin. It masks clearcoat,
uses a red pigment proxy for Ella's shirt sheen and changes the very wet
roughness from 0.16 to 0.09. The [spring](evidence/HQ-02/resin.webp)
keeps its painted rings. The extra contrast at the lily pads is small.
The separate procedural sea stays untouched. No transmission pass.
The colour proxy could catch unrelated red patches. Use an authored cloth
mask before generalising it. This is one material package, so the comparison
does not assign the whole difference to clearcoat alone.

## Priority for the owner

The first two changes improve distinct parts of the image. Cost order below
uses the number of passes, target size and earlier studies until the idle
measurement is available. The tier proposals are hypotheses for that test.

| Rank | Visual gain | What it spends |
| ---: | --- | --- |
| 1 | Gentle band. Largest recoverable loss on figures and roof edges. | One existing uniform. Same target and pass. |
| 2 | Four lens samples. Most reliable diagonal improvement without trailing images. | More multisample storage and resolves at two stops. |
| 3 | Shadow fit. Modest improvement in contact without softening joinery. | Camera bounds calculation. No new texture. |
| 4 | Selective clearcoat and modest sky fill, judged individually. | Extra material lobes or environment lookups. No additional scene draw. |
| 5 | DPR 1.5 on High, then a 4096 sun map only if the selected asset warrants it. | Large pixel increases for small local improvements. |
| 6 | Half GTAO as an optional inspection look. | Full depth, quarter-area mask, full reconstruction. Lower priority than actual joints and baked contact. |
| 7 | Remaining variants. | No consistent gain across stops and light states. |

### Proposed lines for owner review

These are proposed additions to [frontend design v0.2](../../spec/frontend-design-v0.2.md).
The protocol, spec and defaults are unchanged.

- **§2.1 and §4.6.** Both tiers preserve matte pigment, baked occlusion, clock-driven
  hemisphere lighting, ACES exposure 1.06 and sRGB display output. Keep data
  textures untagged with mipmaps. High may use authored glaze for fruit and
  fired trim after a material review. Keep the roof matte unless the asset
  supplies real breaks. No first-tier screen-space occlusion.
- **§3.1.** Keep the tilt-shift band with 38% of the current radius at Mid and
  Close. Preserve the Island, portrait, Debug and reduced-motion exclusions.
  Keep all DOM overlays outside the pass. Retain canvas AA at Island.
- **§3.3.** Standard on Iris Xe uses native DPR up to 1.25, PCF 2048 and a
  two-sample lens target. Test four samples for promotion if the integrated
  tier clears playback at the cap. High on RTX 3070 Laptop uses four samples
  and a 1.5 drawing ratio. Test a fitted 2048 map first. Reserve 4096 for
  scenes with a demonstrated gain. Both keep the existing scatter casters
  and 400,000-triangle all-pass limit.
- **§12.** Repeat CV-T09 at 1600 × 1000 CSS pixels on the named GPUs at
  DPR 1 and 1.25 respectively, plus the proposed caps. Use six seconds at
  16 ticks/s, every stop and the busiest sampled views. Require at least
  60 fps, consecutive ticks and the all-pass geometry limit. Recheck CV-T13,
  T16 and T18, a relief pan, a fast stop change and the exact chosen asset
  and renderer together.

## Production parity

**No flag, no fixture, no tolerance.** I built the application before
the renderer edits at `a12a390` and again after them. An initial study
hook changed the generated bundle. I moved the hook behind the dev check
and repeated the build comparison. The final 1,243 paths and file contents
match exactly. SHA-256 of the sorted manifest (UTF-8 relative paths with
forward slashes, space, lowercase file SHA-256, LF) is
`5b4a44dd9c44ee7f6af1c96ab709be4b476e629d9d301614c567a8eae3318ae9`
on both. The production build ships no study code.

I loaded Showcase in the real Watch UI, selected all three zoom stops and
three ticks, and compared `watchScene` plus a direct read of the entire
WebGL RGBA buffer. DOM controls are outside this measurement. Each run
used the same browser process for both builds on one verified adapter.
The last column hashes the nine raw 32-byte frame digests concatenated in
ASCII order of frame key (e.g. `Close-day-main`).

| Unflagged pair | Exact frames | Common SHA-256 |
| --- | ---: | --- |
| Iris Xe base vs final | 9/9 | `139337b3cc2c793d0019ac4c7846c909b08e07d8de9c90b2b0ac5d7f19ad1d6e` |
| RTX base vs final | 9/9 | `2712753db7a883738d63ea36505aafb506efd87a41f1499d0c1822f03dc01d6a` |
| RTX final vs final repeat | 9/9 | `2712753db7a883738d63ea36505aafb506efd87a41f1499d0c1822f03dc01d6a` |

Earlier RTX checks under load varied. Decoded PNG comparisons found up
to 35 changed pixels per frame with a maximum channel difference of one.
Two raw comparisons matched 6/9 and 3/9. Even the same-build repeat then
matched only 6/9. The cause is unresolved. The final serial checks above
passed without a change to the identical production payload or any
relaxation of the comparison. The build result is stronger evidence of
isolation than assuming every GPU draw will always repeat bit for bit.

## Frame measurements · CONTENDED (provisional)

These are elapsed milliseconds from just before the Watch callback through
a synchronous one-pixel readback. They include CPU submission and waiting
for the GPU. They exclude browser compositing and startup. They measure
static views. They cannot establish playback fps or isolated GPU time.

Each entry runs **Island / Mid / Close** in that order. Each number is a
median of 48 intervals across three light settings. Per setting I discarded
four warmups and measured eight draws with cached shadows and eight with
the shadow map invalidated. Each adapter supplied 5,184 intervals. The
peak counts cover all passes and agree across adapters. The names below
take the prefix `?hq-` except for `default` and `ref1` through `ref6`,
which all use an empty query.

Capture resumed after an application restart and again after a RAM pause.
Across the seven unflagged controls the pooled median per run ranged from
2.50 to 38.80 ms on RTX and 9.90 to 11.55 ms on Iris (all CONTENDED).
The idle probe failed the below-10% rule for 30 consecutive seconds.
**Zero clean samples.** Do not subtract neighbouring rows or read the
RTX four-sample Close outlier as the cost of MSAA. For the coordinator's
idle pass, measure the change against interleaved defaults at each stop
and repeat after combining the shortlisted flags.

| Status | Case | RTX 3070 Laptop, ms | Iris Xe, ms | Peak triangles / draws |
| --- | --- | --- | --- | ---: |
| CONTENDED | default | 14.40 / 15.50 / 13.00 | 10.60 / 11.50 / 10.55 | 292,316 / 109 |
| CONTENDED | off | 14.95 / 17.65 / 16.30 | 11.00 / 11.60 / 10.50 | 292,316 / 109 |
| CONTENDED | gentle | 18.70 / 21.05 / 15.15 | 10.35 / 11.40 / 10.40 | 292,316 / 109 |
| CONTENDED | dpr | 19.20 / 21.55 / 20.85 | 14.90 / 20.00 / 20.00 | 292,316 / 109 |
| CONTENDED | msaa | 16.75 / 17.10 / 86.80 | 9.85 / 12.40 / 12.00 | 292,316 / 109 |
| CONTENDED | ref1 | 14.90 / 15.25 / 14.25 | 9.45 / 10.85 / 10.10 | 292,316 / 109 |
| CONTENDED | resolve | 14.70 / 15.35 / 14.30 | 11.80 / 10.90 / 10.35 | 292,317 / 110 |
| CONTENDED | noaa | 9.30 / 8.40 / 13.15 | 9.70 / 8.85 / 8.40 | 292,317 / 110 |
| CONTENDED | smaa | 17.00 / 18.15 / 17.50 | 13.65 / 12.30 / 11.70 | 292,320 / 113 |
| CONTENDED | fxaa | 18.60 / 15.80 / 14.25 | 11.10 / 10.20 / 10.00 | 292,319 / 112 |
| CONTENDED | taa | 16.15 / 15.25 / 13.90 | 11.75 / 10.90 / 10.45 | 292,318 / 111 |
| CONTENDED | ref2 | 34.30 / 40.00 / 40.35 | 9.70 / 10.75 / 10.50 | 292,316 / 109 |
| CONTENDED | size | 68.15 / 53.80 / 80.05 | 11.90 / 12.85 / 11.95 | 292,316 / 109 |
| CONTENDED | fit | 8.05 / 8.65 / 8.20 | 10.50 / 11.00 / 10.10 | 292,316 / 109 |
| CONTENDED | bias | 8.95 / 9.05 / 9.25 | 10.25 / 10.70 / 10.60 | 292,316 / 109 |
| CONTENDED | soft | 9.30 / 10.10 / 9.05 | 10.05 / 11.00 / 10.45 | 292,316 / 109 |
| CONTENDED | vsm | 8.35 / 8.45 / 10.45 | 10.70 / 13.15 / 12.90 | 419,606 / 136 |
| CONTENDED | ref3 | 10.00 / 10.50 / 9.30 | 10.55 / 12.30 / 12.30 | 292,316 / 109 |
| CONTENDED | contact | 13.15 / 12.10 / 10.20 | 15.75 / 14.15 / 13.60 | 292,319 / 112 |
| CONTENDED | sao | 19.75 / 19.90 / 14.90 | 16.30 / 15.15 / 14.35 | 292,319 / 112 |
| CONTENDED | sao-half | 13.25 / 11.80 / 14.55 | 16.60 / 14.90 / 14.00 | 292,319 / 112 |
| CONTENDED | gtao | 18.90 / 20.30 / 26.35 | 19.20 / 18.20 / 18.90 | 292,319 / 112 |
| CONTENDED | gtao-half | 18.25 / 17.30 / 17.50 | 15.00 / 13.35 / 13.75 | 292,319 / 112 |
| CONTENDED | ref4 | 2.30 / 2.75 / 2.60 | 10.00 / 9.75 / 9.90 | 292,316 / 109 |
| CONTENDED | sky | 1.90 / 2.70 / 3.30 | 11.00 / 12.20 / 11.60 | 292,316 / 109 |
| CONTENDED | replace | 2.00 / 2.20 / 2.25 | 11.75 / 19.65 / 11.50 | 292,316 / 109 |
| CONTENDED | agx | 5.25 / 3.10 / 3.20 | 10.70 / 11.60 / 10.65 | 292,316 / 109 |
| CONTENDED | neutral | 2.85 / 2.50 / 3.25 | 10.80 / 11.45 / 10.15 | 292,316 / 109 |
| CONTENDED | exposure | 2.70 / 2.70 / 3.30 | 9.40 / 11.55 / 10.45 | 292,316 / 109 |
| CONTENDED | ref5 | 5.25 / 3.55 / 3.20 | 10.25 / 11.95 / 10.55 | 292,316 / 109 |
| CONTENDED | linear | 5.15 / 2.60 / 2.50 | 10.15 / 11.40 / 10.30 | 292,316 / 109 |
| CONTENDED | stamp | 4.35 / 2.75 / 3.30 | 10.45 / 11.90 / 10.75 | 292,316 / 109 |
| CONTENDED | aniso | 2.60 / 2.65 / 2.85 | 10.00 / 11.05 / 10.35 | 292,316 / 109 |
| CONTENDED | mip | 3.45 / 3.15 / 3.10 | 10.40 / 11.35 / 10.50 | 292,316 / 109 |
| CONTENDED | physical | 3.65 / 2.50 / 2.60 | 10.75 / 12.25 / 10.80 | 292,316 / 109 |
| CONTENDED | ref6 | 2.80 / 2.50 / 2.50 | 9.95 / 11.45 / 10.40 | 292,316 / 109 |

## Reproduction

Use the locked frontend dependencies, the existing Chrome, Python
Playwright, Pillow and NumPy. No additional tool or network service is
needed. With the dev server, append one switch such as `/?hq-gentle`
before loading the replay. The flags affect the viewer only in dev. To
see the house and standing Ella, build the separate harness below. It
uses the dev renderer with minification, loads no Vite env files and
serves local assets only. The capture script checks the adapter, then
closes the browser and the local server on completion.

Run sequentially from `frontend/`. Here `CHROME` stands for the full
path to the executable. Replace capitalised directory names with absolute
paths in the task scratch folder. Keep the unmodified production build
from `a12a390` in `BASE` and use the same lockfile for both builds.

```text
node tests/hq02-build.mjs STUDY
python -B tests/hq02-capture.py --chrome CHROME --dist STUDY --out IRIS --gpu low --count 16
python -B tests/hq02-capture.py --chrome CHROME --dist STUDY --out RTX --gpu high --count 16 --photos
python -B tests/hq02-capture.py --chrome CHROME --dist STUDY --out DETAILS --gpu high --detail --cases default taa physical
python -B tests/hq02-evidence.py --timings IRIS
python -B tests/hq02-evidence.py --timings RTX
python -B tests/hq02-evidence.py --pack RTX SHEETS --detail DETAILS

pnpm build
python -B tests/hq02-capture.py --app --chrome CHROME --dist dist --against BASE --out CI-IRIS --gpu low --cases default
python -B tests/hq02-evidence.py --parity CI-IRIS/ref-base CI-IRIS/default
python -B tests/hq02-capture.py --app --chrome CHROME --dist dist --against BASE --out CI-RTX --gpu high --cases default ref-self
python -B tests/hq02-evidence.py --parity CI-RTX/ref-base CI-RTX/default
python -B tests/hq02-evidence.py --parity CI-RTX/default CI-RTX/ref-self
```

The committed harness includes the corrected peripheral framing. For the
archived captures I repeated `--photos --cases default off gentle` into
`optics` and supplied `--optics optics` at packing time. The packer checks
each WebP against the assembled RGB pixels and prints the lens and edge
measurements. The 30 sheets total 17,480,332 bytes. The timing summaries
check camera, drawing size, sample counts per light and WebGL errors.
They deliberately retain the CONTENDED label. The raw files, setup and
failed attempts are listed in the [handoff](HQ-02.md#handoff).
