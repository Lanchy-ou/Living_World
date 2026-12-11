# QX-01 report: render quality study (Watch, two GPUs)

Study for the owner, 2026-12-11. Card: [QX-01](QX-01.md). Nothing here changes Watch: every
lever sits behind a `qx-` query switch that is off by default
(`frontend/src/render3d/quality.ts`), and with no switch the picture is the same as main's,
pixel for pixel (§1). The sheets and numbers are in [evidence/QX-01](evidence/QX-01/); §10
lists them.

## Short answer

- **What makes Watch look rough is mostly four things, in this order:** the coarse far
  copies of the trees (flat-sided crowns at Island and Mid), tree shadows cast from those
  coarse copies (shadows with straight edges), the saw-tooth waterline at Mid and Close, and
  edges with only two antialiasing samples at Mid and Close. Pixel ratio and shadow-map size,
  the first pair the card asked for, matter less than any of these.
- **Standard tier (Iris Xe, inside today's budget):** shadow box fitted tightly to the view,
  a finer waterline, four antialiasing samples at Mid and Close. At most 386,206 triangles;
  66 to 119 fps on this display, 94 to 138 fps at the spec's pixel ratio 1. It removes the
  saw-tooth shoreline and smooths edges. It cannot fix the tree shapes or the tree shadows:
  those cost triangles the 400,000 budget does not have.
- **High tier (RTX 3070):** the standard tier, and pixel ratio 1.5, a 4096 shadow map,
  shadows cast from the trees as drawn, and copies one level finer at Island and Mid. About
  1,085,000 triangles at most; 146 to 165 fps on a display whose limit is 165; a frame uses
  3.5 to 4.1 ms, 0.3 to 0.8 ms more than today, and the 3070's utilisation does not rise.
  This is the tier in which the trees and their shadows turn round.
- **Ambient occlusion** adds depth to the woods and is the only lever that pushes the 3070
  (116 to 165 fps, full load at times). I recommend leaving it out of the first high tier;
  the sheets show it beside the tier so the owner can judge.
- **Three facts differ from what the card assumed** (§2): the shadow camera is already fitted
  to the view on main; this display runs at 125 percent, so Watch draws 1.56 times the
  pixels the spec's measurement assumes; and a page cannot choose the GPU here, while an
  ordinary Chrome window on this machine already draws on the RTX 3070.

## 1. How it was measured

- **Machine:** Intel Iris Xe and NVIDIA RTX 3070 Laptop GPU; the display is 2560 × 1440 at
  125 percent scale and 165 Hz. Chrome's `--force_low_power_gpu` and
  `--force_high_performance_gpu` select the adapter; each report records the adapter the
  page really got.
- **Page:** the production build of this branch, Watch on the showcase replay, 1600 × 1000
  CSS pixels. The canvas is 1600 × 924 of that. Unless a row says otherwise the page runs at
  device pixel ratio 1.25, as it does on this display, so "today" draws 2000 × 1155 pixels.
- **Sheets:** headless Chrome, Day (tick 36) and Night (tick 90), Island, Mid and Close at
  the five FE-07 places. Every cell is cut from the middle of the frame at the size it was
  drawn; nothing is scaled. The first column is always "today" (no switch).
- **Timings:** a headed Chrome window playing at 16 ticks per second, 6 seconds a sample,
  at Island, at the densest Mid place (42,37) and at the densest Close place (41,47). Every
  variant is sampled once per round and the rounds are repeated, so a busy spell on the
  machine shows as a spread between rounds.
  - **fps, median, 1%-low:** what the 165 Hz display shows. The range is the slowest and
    the fastest round. The median is the usual time between two frames; "1%-low" is the
    mean of the slowest 1 percent of frames. Chrome shows frames only on the display's
    beat, so the median moves in steps of 6.06 ms (6.1, 12.1, 18.2: 165, 82, 55 fps).
  - **work:** the time from the start of a frame until the GPU has finished it, measured by
    reading one pixel back at the end of every frame. It is the only number that can see
    below the display's beat, so it is the one to compare levers by, above all on the
    RTX 3070. It reads higher than 1000 / fps, because the readback stops page script and
    GPU from overlapping.
  - **triangles / draw calls:** the most in any frame of the sample, counted as FE-07
    counts them: every pass of a frame is included (the shadow map when it is drawn again,
    and the extra scene pass of the occlusion lever).
- **No switch equals main:** 22 frames (Island, five Mid and five Close places, Day and
  Night, Iris Xe, pixel ratio 1) from a build of main (`4d03632`) and from this branch with
  no switch are equal in every pixel (`same-as-main-low.json`).
- **The two GPUs draw the same picture:** all 616 sheet frames were compared between the
  adapters (`low-against-high.json`). The mean difference per colour channel is at most
  0.25 of 255 without occlusion and 0.55 with it, and at most 0.6 percent of a frame's
  pixels differ by more than 8. No lever looks different on one GPU.
- **Interference:** the checkpoint timings (`pair1-*`) were taken while other sessions ran
  captures on the Iris Xe, and read 20 to 40 percent slower than the final ones. The final
  timings were taken after the coordinator stopped GPU work elsewhere. I saw no other
  capture during them, but the Iris Xe still varies by about 10 percent between rounds, and
  more at Island for a few variants; the ranges show it. The script took three samples
  again because their window had stalled, and one kept sample holds a one-second stall
  (`occlusion + half size`, Island, Iris Xe: its 1%-low reads 1006 ms). Two runs
  of the same variant half an hour apart can differ by 15 percent (the standard tier: 66 to
  71 fps at Mid and Close in the first run, 74 to 83 in the second); both are given.

## 2. Three facts that differ from the card

### 2.1 The shadow camera is already fitted to the view

The card says the shadow camera covers the whole island at Mid and Close. It does not:
`stage.ts` `fitShadow` on main already centres the shadow box on the camera target and
sizes it to the frame's bounding circle plus 2.5 tiles, at every stop. That is about one
shadow texel per CSS pixel already. What is left to gain is a tighter box (the "tight fit"
switch: the box of the visible ground instead of its circle, 1.6 to 1.7 times finer on each
axis) and a larger map. Both sharpen the shadow's edge a little. Neither fixes what looks
rough about the shadows, which is the shape of the caster (§3.3).

### 2.2 The display runs at 125 percent

Watch caps the pixel ratio at 1.5 and takes the device's own below that. On this display
the device's ratio is 1.25, so Watch draws 2000 × 1155 pixels, 1.56 times the 1600 × 924
of the spec's measurement (CV-T09, "DPR 1"). The Iris Xe is limited by pixels, not by
triangles, so this matters:

| Iris Xe, no switch | Island | Mid (42,37) | Close (41,47) |
| --- | --- | --- | --- |
| Pixel ratio 1 (the spec's condition) | 141–163 fps | 112–136 fps | 109–120 fps |
| Pixel ratio 1.25 (this display, today; three runs) | 108–126 fps | 88–96 fps | 81–89 fps |
| Pixel ratio 1.5 (a 150 percent display, today) | 97–102 fps | 71 fps | 57–67 fps |

So the budget's "at least 60 fps on an integrated GPU" holds at ratio 1 and 1.25 with room,
and is at its limit at ratio 1.5, which is what Watch draws today on any display scaled
150 percent or more. A later task should either say which pixel ratio the budget is
measured at, or lower the cap on integrated GPUs (§7).

### 2.3 A page cannot choose the GPU

Watch asks for the low-power GPU (`powerPreference: "low-power"`). On this machine that
request changes nothing, and neither does asking for `"high-performance"` (`qx-gpu=high`):

| Chrome started | Page asks for low power | Page asks for high performance |
| --- | --- | --- |
| Headless, no flag (`adapter-default-report.json`) | Iris Xe | Iris Xe |
| Ordinary window, no flag (`adapter-headed-report.json`) | RTX 3070 | RTX 3070 |
| `--force_low_power_gpu` | Iris Xe | Iris Xe |
| `--force_high_performance_gpu` | RTX 3070 | RTX 3070 |

Chrome and Windows decide, per Chrome process, before the page runs. Two consequences:

- The card's sentence "today it draws on the Iris Xe" is true for the headless captures of
  FE-07 and the tests, but an ordinary Chrome window on this machine, started with no flag
  and a fresh profile, already drew Watch on the RTX 3070. The owner's own Chrome very
  likely does the same; `chrome://gpu` shows it ("GL_RENDERER").
- A high tier therefore reaches the 3070 without any change on this machine. On a machine
  where Chrome picks the integrated GPU, the ways to move it are outside the page: Windows
  Settings → System → Display → Graphics → Chrome → "High performance", or Chrome's
  `--force_high_performance_gpu` flag. Watch cannot do it, but it can see which adapter it
  was given and how fast frames come, and choose its tier from that (§5).

## 3. The levers, one at a time

Numbers are for the Iris Xe as "fps at Island / Mid / Close" on the display, and for the
RTX 3070 as work time, because the 3070 shows 165 fps, the display's limit, for every single
lever except occlusion. "Today" is 108–126 / 88–96 / 81–89 fps on the Iris Xe over three
runs (116–125 / 88–93 / 88 in the run the lever rows come from), with
14.6 / 16.7 / 16.4 ms of work; on the 3070 it is 3.8 / 3.5 / 3.3 ms of work, most of it page
script and fixed cost (four times the pixels add only 1 ms, §3.2). Triangles today:
264,346 / 351,382 / 346,579. §9 has every number.

### 3.1 GPU choice (lever 1)

Sheets: none of its own; every lever's sheets exist for both adapters (`-low-`, `-high-`).

| | Result |
| --- | --- |
| What it changes | Which adapter draws. The picture is the same on both (§1). |
| `powerPreference` | No effect on this machine in any of the four cases of §2.3. |
| Iris Xe | Today's picture at 81 to 126 fps on this display. |
| RTX 3070 | Today's picture at 165 fps, with 3.3 to 3.8 ms of a 6.06 ms frame used. |
| To implement | Nothing. Leave the request as it is. |

### 3.2 Pixel ratio (lever 2)

Sheets: `ratio-<gpu>-<stop>-<time>.webp` (today | ratio 1.5 | ratio 2, on this display) and
`ratio-hidpi-<gpu>-<stop>-day.webp` (a display with device ratio 2: today's cap of 1.5
against the device's own 2).

| Variant | Pixels drawn | Shows at Island | Shows at Mid and Close | Iris Xe fps | Iris Xe work ms | 3070 work ms |
| --- | --- | --- | --- | --- | --- | --- |
| ratio 1 | 1600 × 924 | softer thin grass and tree edges | softer edges and grain | 141–163 / 112–136 / 109–120 | 13.8 / 12.9 / 13.3 | 3.7 / 3.3 / 3.4 |
| today (1.25) | 2000 × 1155 | | | 116–125 / 88–93 / 88 | 14.6 / 16.7 / 16.4 | 3.8 / 3.5 / 3.3 |
| ratio 1.5 | 2400 × 1386 | slightly cleaner thin shapes | slightly smoother edges | 97–102 / 71 / 57–67 | 16.5 / 20.6 / 20.1 | 4.0 / 3.8 / 3.7 |
| ratio 2 | 3200 × 1848 | cleaner thin shapes | smooth edges, calm grain, sharper small detail | 51–72 / 41–44 / 36–42 | 21.1 / 28.7 / 30.0 | 4.4 / 4.1 / 4.5 |

- On this display ratio 1.5 and 2 draw more pixels than the display has and scale them
  down. That smooths edges and calms the grain; it is a moderate gain, clearest on thin
  shapes (grass blades, reeds, the leaf marks on crowns).
- On a display with device ratio 2 the same two rows apply: today's cap gives 2400 × 1386,
  the device's own gives 3200 × 1848, and there the gain is real sharpness.
- The Iris Xe pays for every pixel: ratio 1.5 falls under 60 fps at Close and ratio 2 to
  about 40. The 3070 pays about 1 ms for ratio 2.
- To implement: one line (the cap), chosen by tier. Small.

### 3.3 Shadows (lever 3)

Sheets: `shadow-<gpu>-…` (today | tight fit | tight fit + 4096 | drawn casters | drawn
casters + tight fit + 4096) and `filter-<gpu>-…` (today | VSM filter).

| Variant | What it changes | Shows at Island | Shows at Mid and Close | Triangles | Iris Xe fps | 3070 work ms |
| --- | --- | --- | --- | --- | --- | --- |
| tight fit | shadow box follows the visible ground, not its circle | nothing visible | slightly crisper shadow edges | 264,346 / 347,738 / 346,579 | 116–118 / 84–90 / 79–86 | 4.0 / 3.6 / 3.5 |
| tight fit + 4096 | and a 4096 map instead of 2048 | nothing visible | crisper again; the straight edges of the coarse casters show more | same | 88–95 / 71–75 / 61–67 | 3.7 / 3.5 / 3.4 |
| drawn casters | scatter casts its shadow from the copy that is drawn, not from the far copy | nothing (the far copy is the drawn copy) | Mid: fir shadows get their tiers. Close: crown shadows are round, tufts and flowers cast shadows | 264,346 / 496,186 / 576,657 | 101–114 / 86–89 / 82–84 | 3.9 / 3.5 / 3.5 |
| drawn casters + tight fit + 4096 | all three | nothing visible | the best shadows of the study: round, with a clean edge | 264,346 / 492,542 / 576,657 | 93–98 / 64–81 / 62–77 | 3.9 / 3.6 / 3.6 |
| VSM filter | three's other soft filter | softer, lighter shadows | softer; no gain over today's filter | 391,702 / 583,113 / 640,977 | 88–98 / 69–76 / 53–68 | 4.1 / 3.6 / 3.5 |

- **The shadows look rough because of what casts them, not because of the map.** Since
  FE-07 (§3.3 of the spec) scatter casts from its `_map` copy at every stop, to stay inside
  400,000 triangles. A `_map` tree is a few flat faces, so its shadow is a polygon. A sharper
  map only shows that polygon better. Casting from the drawn copy fixes it, and costs
  145,000 triangles at Mid and 230,000 at Close in the frames where the shadow map is drawn
  again, which the budget as counted today does not allow. On the Iris Xe the frame rate
  hardly moves (the Iris is limited by pixels), so the limit here is the budget's number,
  not the GPU.
- The drawn-casters switch is not in the card's list; the owner accepted it at the
  checkpoint.
- The tight fit is free on both GPUs and safe for the standard tier. The 4096 map costs the
  Iris Xe about 2 ms a frame while figures move, and the 3070 nothing measurable.
- three r187 has three filters: basic (hard), PCF (today's) and VSM. VSM counts
  more triangles in its shadow passes, is slower on the Iris Xe and looks no better here;
  not recommended.
- To implement: tight fit and map size are a few lines each (already written behind the
  switches). Drawn casters is one line in `props.ts` and a spec change (§7). Small.

### 3.4 Ambient occlusion (lever 4)

Sheets: `occlusion-<gpu>-…` (today | occlusion | occlusion + mild | occlusion + half size).
three's GTAO pass, no new dependency.

| Variant | Shows at Island | Shows at Mid | Shows at Close | Triangles | Iris Xe fps | 3070 work ms (fps) |
| --- | --- | --- | --- | --- | --- | --- |
| occlusion (strength 1, radius 0.5) | a darker foot under the woods | the woods gain depth: dark between crowns | contact shade under crowns and where props meet the ground; open meadow hardly changes | 438,824 / 632,487 / 661,897 | 33–34 / 30–36 / 31–32 | 8.1 / 10.0 / 11.8 (153–157 / 136–144 / 112–121) |
| occlusion + mild (0.6, radius 0.35) | fainter | fainter | fainter | same | 28–38 / 26–36 / 28–34 | 9.9 / 9.1 / 11.0 |
| occlusion + half size | as the first | as the first; at pixel ratio 1.25 a few dark specks at crown edges, none seen at ratio 1.5 and 2 | as the first | same | 23–52 / 60–65 / 56–62 | 4.8 / 4.2 / 4.3 (165) |

- It is the one lever that adds something the clay lacks today: shade where things touch.
  It reads best in the woods at Mid. In open ground it does little, because the
  models already carry baked contact shade (spec §2.1).
- It is by far the dearest lever. three's pass draws the whole scene a second time for
  surface directions (so the triangle count nearly doubles, as counted today) and then
  works on every pixel. The Iris Xe cannot afford it at any setting. On the 3070 the full
  size costs 4 to 8.5 ms at pixel ratio 1.25 and much more at ratio 2 (§4.2); half size costs
  about 1 ms.
- To implement: medium. The stock pass works as wired in `lens.ts`; production code would
  want the half-size setting, a check that markers and labels stay unshaded (they are DOM,
  so they do), and its own budget line.

### 3.5 Antialiasing (lever 5)

Sheets: `smoothing-<gpu>-…` (today | MSAA 4 | MSAA 8 | SMAA | FXAA).

At Island the lens is off and the canvas uses the browser's own antialiasing, so the MSAA
switch changes nothing there. At Mid and Close the scene is drawn into the lens's buffer,
which has two samples today.

| Variant | Shows at Mid and Close | Iris Xe fps (Mid / Close) | Iris Xe work ms | 3070 work ms |
| --- | --- | --- | --- | --- |
| MSAA 4 | visibly smoother outlines of crowns, trunks and rocks | 76–80 / 72–77 | 17.8 / 18.5 | 3.8 / 3.6 |
| MSAA 8 | hardly different from 4 | 55–63 / 55–60 | 21.1 / 21.5 | 3.7 / 3.6 |
| SMAA (replaces MSAA) | about as today; thin blades slightly worse | 68–74 / 67–74 | 17.7 / 18.2 | 3.8 / 3.6 |
| FXAA (replaces MSAA) | smooth outlines, but the whole picture and the clay grain soften | 86 / 82–85 | 15.5 / 16.3 | 3.6 / 3.5 |

- MSAA 4 is the clear choice: better edges for 1 to 2 ms on the Iris Xe and nothing
  measurable on the 3070. SMAA and FXAA also run at Island (62–76 and 83–90 fps on the Iris
  Xe) where they gain nothing over the canvas's own antialiasing. FXAA's stock shader logs
  a compile warning on both adapters (harmless, recorded in the reports).
- At pixel ratio 2 on this display the picture is already drawn at 2.56 times the display's
  pixels, and four samples add little there; §4.2 uses that.
- To implement: one number in `lens.ts`. Small.

### 3.6 Finer copies (lever 6)

Sheets: `detail-<gpu>-…` (today | finer copies). Island draws the `_mid` copies and Mid the
full sculpts; Close already draws the sculpts, so nothing changes there.

| Stop | Shows | Triangles | Iris Xe fps | 3070 work ms |
| --- | --- | --- | --- | --- |
| Island | the largest single gain of the study: crowns turn from flat-sided lumps into round puffs, firs get their tiers | 658,810 (today 264,346) | 90–94 | 3.9 |
| Mid | clear: firs change from flat cones to layered boughs, crowns gain their lobes | 629,887 (today 351,382) | 79–81 | 3.6 |
| Close | nothing | 346,579 | as today | 3.5 |

- This is what a larger triangle budget buys, and it is most of what "rough" means at
  Island and Mid.
- **The Iris Xe draws 650,000 triangles at 80 to 94 fps.** Its limit is pixels. The 400,000
  budget is what keeps the standard tier from this lever, not the reference GPU's speed. A
  weaker integrated GPU than the Iris Xe may differ; none was available.
- To implement: the table of which copy each stop draws, chosen by tier (already behind
  the switch). Small, plus the budget change (§7).

### 3.7 Clay grain (lever 7)

Sheets: `grain-<gpu>-…` (today | grain 1.5 | grain 2 | fine grain). The stamps are made at
run time in `material.ts`; no asset is involved.

| Variant | Shows at Close | Shows at Mid | Iris Xe fps (Mid / Close) | 3070 work ms |
| --- | --- | --- | --- | --- |
| grain 1.5, grain 2 (strength) | the ground's creases and the ridges on crowns read a little stronger | barely | 79–87 / 74–77 (1.5) | 3.6 / 3.4 |
| fine grain (strength 1.5, 0.6 of the size, 1024 stamp, sharper sampling) | a finer, denser texture; from this height it reads as slightly noisier, not as more clay | barely | 76–79 / 70–77 | 3.5 / 3.4 |

- Subtle in every variant, and nothing at Island. It is a matter of taste more than of
  quality; I leave it out of both tiers. If the owner likes "grain 1.5" in the sheets it is
  free to add.
- To implement: two constants. Small.

### 3.8 Depth of field (lever 8, optional)

Sheets: `focus-<gpu>-…` (today | depth focus). Today's lens blurs bands at the top and the
bottom of the frame. The switch blurs by real depth instead.

- The ground is flat and the camera's pitch is fixed, so distance from the focus line and
  position in the frame are nearly the same thing. The two pictures are hard to tell apart;
  only tall crowns near the frame's edges blur a little more.
- Cost: nothing at Mid and Close on either GPU; at Island the switch as written keeps the
  lens pass on (64–78 fps on the Iris Xe), which production code would not do.
- Not recommended: no visible gain.

### 3.9 Waterline (added in the study, accepted by the owner at the checkpoint)

Sheets: `shore-<gpu>-…` (today | shoreline 16).

| | Result |
| --- | --- |
| What it changes | The ground mesh has 8 cells along a tile side where it meets the water. The switch makes it 16. |
| Shows at Island | nothing |
| Shows at Mid and Close | today the waterline is a row of small steps, plain to see at Close; with 16 it is a smooth line |
| Triangles | 38,468 more in every frame: 302,814 / 389,850 / 385,047 |
| Iris Xe fps | 93–106 / 82–87 / 60–81; work 14.5 / 16.3 / 17.2 ms (today 14.6 / 16.7 / 16.4) |
| 3070 work ms | 4.1 / 3.6 / 3.5 |
| To implement | One constant in `surface.ts`. Small. It leaves about 10,000 triangles of room under 400,000 at the densest Mid place. |

The steps come from the ground mesh, not from the water: a finer or smoother water depth
field (`qx-water`, `qx-water-filter`) did not change them, so those two switches have no
sheets.

## 4. The two tiers

Sheets: `tiers-<gpu>-<stop>-<time>.webp` (today | standard | high | high + occlusion).
Numbers: §9.4, and the earlier runs of the same settings in §9.5.

### 4.1 Standard (Iris Xe, inside today's budget)

**Settings:** tight shadow fit, waterline at 16 cells, four antialiasing samples in the lens
buffer. Pixel ratio, shadow map, casters and copies stay as today.
(`?qx-shadow-fit=tight&qx-shore=16&qx-msaa=4`)

| | Island | Mid (42,37) | Close (41,47) |
| --- | --- | --- | --- |
| Triangles / draw calls | 302,814 / 101 | 386,206 / 73 | 385,047 / 42 |
| Iris Xe fps on this display, three runs | 94–103, 108–119, 104–109 | 69–71, 81–83, 77–80 | 66–69, 74–76, 69–72 |
| Iris Xe, today, same three runs | 116–125, 117–126, 108–117 | 88–93, 94–96, 90–93 | 88, 86–89, 81–83 |
| Iris Xe fps at pixel ratio 1 (today) | 136–138 (150–152) | 103–107 (117–130) | 94–100 (110–118) |
| Iris Xe median / 1%-low ms (last run) | 6.3 / 34 | 12.1 / 31 | 12.2 / 38 |
| Iris Xe work ms (today) | 14.9 (14.1) | 18.0 (16.7) | 19.4 (16.9) |
| RTX 3070 | 165 fps, 3.5 ms | 165 fps, 3.3 ms | 165 fps, 3.2 ms |

- **What the owner gets:** a smooth waterline, smoother outlines at Mid and Close, slightly
  crisper shadows. The trees' shapes and their shadows stay as they are.
- **What it costs:** 10 to 20 fps of the Iris Xe's 80 to 95 at Mid and Close (1 to 2.5 ms a
  frame). It stays above 60 fps in every round of every run, by 6 fps at the least on this
  display and by 34 at pixel ratio 1.
- **Its limits:** 13,794 triangles are left under 400,000 at the densest Mid place, so any
  later scatter has to be paid for. On a display scaled 150 percent or more, Watch draws at
  ratio 1.5, where today's picture is already at 57 to 71 fps at Mid and Close (§2.2); the
  standard tier would go under 60 there. If such displays matter, cap the standard tier's
  pixel ratio at 1.25.
- **A choice the owner may want:** the Iris Xe has the speed for finer copies at Island
  (90 to 94 fps at 658,810 triangles, §3.6), which is the biggest visible gain of the study.
  It is outside the standard tier only because of the 400,000 limit. Raising that limit for
  Island alone is a spec decision, not a technical problem on this GPU.

### 4.2 High (RTX 3070)

**Settings:** everything in standard, and: pixel ratio at least 1.5 (the device's own up to
2), a 4096 shadow map, scatter shadows cast from the drawn copy, and copies one level finer
(Island draws `_mid`, Mid draws the sculpts).
(`?qx-ratio=1.5&qx-shadow-fit=tight&qx-shadow-size=4096&qx-casters=drawn&qx-msaa=4&qx-detail=finer&qx-shore=16`)

| | Island | Mid (42,37) | Close (41,47) |
| --- | --- | --- | --- |
| Triangles / draw calls | 1,061,448 / 101 | 1,084,709 / 73 | 615,125 / 42 |
| RTX 3070 fps, two runs of three rounds | 163–165, 165 | 165, 146–165 | 163–165, 148–165 |
| RTX 3070 median / 1%-low ms (last run) | 6.1 / 14 | 6.1 / 6 | 6.1 / 16 |
| RTX 3070 work ms, two runs (today 3.4 / 3.2 / 3.2) | 3.5, 3.9 | 3.7, 4.1 | 4.0, 4.0 |
| Iris Xe fps | 64–65 | 46–48 | 43–46 |

- **What the owner gets:** round crowns and layered firs at Island and Mid, round shadows
  with a clean edge, the smooth waterline, smoother and slightly sharper edges everywhere.
  At Close the shapes themselves do not change (§6).
- **Margin:** the display's limit is 165 fps and the tier holds it or comes within 12
  percent of it in every round. A frame uses 3.5 to 4.1 ms of its 6.06 ms, 0.3 to 0.8 ms more
  than today. While playing, the 3070's utilisation read 37 percent (today 38 percent; the
  highest single reading 62 against 47) and its power 69 W against 50 W
  (`gpu-load-high.json`). That is a wide margin on the GPU. The frame itself has little to
  spare at 165 Hz for a reason that has nothing to do with the tier: today's Watch already
  uses 3.2 to 3.4 ms of the 6.06, most of it page script and fixed cost (four times the
  pixels, ratio 1 to ratio 2, adds only 1 ms).
- **Why not pixel ratio 2 on this display:** with ratio 2 the same tier read 111 to 165 fps
  at Mid and Close over three runs, once under the 120 aimed for (§9.5). Dropping to two
  antialiasing samples or a 2048 shadow map did not cure it. Ratio 2 draws 2.56 times the
  display's own pixels here and looks hardly better than 1.5; on a display whose own ratio
  is 2 it is the native size, and the tier's rule takes it; expect the ratio-2 numbers there
  (111 to 165 fps on this GPU), which a later task should measure on such a display.
- **On the Iris Xe** the tier runs at 43 to 65 fps. It is not for integrated GPUs.

### 4.3 High with ambient occlusion (the owner's choice)

**Settings:** the high tier, and the half-size occlusion pass at strength 0.8, radius 0.45
tiles. (`…&qx-ao=0.8&qx-ao-radius=0.45&qx-ao-res=0.5`)

| | Island | Mid (42,37) | Close (41,47) |
| --- | --- | --- | --- |
| Triangles / draw calls (as counted today) | 1,653,711 / 159 | 1,669,517 / 114 | 969,045 / 66 |
| RTX 3070 fps, two runs of three rounds | 165, 150–154 | 165, 127–140 | 131–165, 116–129 |
| RTX 3070 median / 1%-low ms (last run) | 6.1 / 6 | 6.1 / 6 | 6.1 / 20 |
| RTX 3070 work ms, two runs | 9.8, 10.7 | 5.6, 8.4 | 9.5, 9.1 |
| Iris Xe fps | 32–35 | 34–36 | 31–34 |

- **What it adds:** shade between the crowns and under them; the woods look deeper at Mid
  and Island. Open ground hardly changes. Compare the last two columns of the tier sheets.
- **What it costs:** the frame's work goes from 4 ms to 6 to 11 ms, past the display's
  6.06 ms beat, so the picture drops frames at times (116 fps at the lowest). The 3070's
  utilisation read 67 percent in the middle and 100 percent in a tenth of the readings,
  75 W. It still clears 60 fps by a wide margin and mostly clears 120, but it is the one
  setting in this report that pushes the 3070, which the owner said not to do.
- **My recommendation:** ship the high tier without it, and keep occlusion as a later
  option. If the owner wants the look, a cheaper pass than three's stock one is the way
  (one that reuses the depth already drawn instead of drawing the scene twice); that is new
  shader work, medium to large.

### 4.4 Left out of both tiers

Pixel ratio 2 below a device ratio of 2 (§4.2); the VSM filter, SMAA, FXAA, eight samples
and depth focus (no gain, §3); the clay grain variants (taste, §3.7); full-size occlusion
(cost, §3.4).

## 5. Choosing a tier at run time

A page cannot pick the GPU (§2.3), so the question is only which tier to draw on the GPU it
was given. I recommend both a detection and a setting:

- **Setting (always wins):** Auto, Standard, High, kept in the browser's local storage with
  the viewer's other preferences. It is the owner's way to force either tier, and the only
  honest answer for a machine Watch has never seen.
- **Auto, step 1, the adapter's name:** WebGL tells the page which adapter it got (the
  `WEBGL_debug_renderer_info` extension; the capture script reads the same string). Names
  with "NVIDIA", "GeForce", "RTX", "Radeon RX" or "Arc" are discrete GPUs; "Intel … Iris",
  "UHD" and unknown names are treated as integrated. Browsers may hide the name, so it can
  only be a first guess.
- **Auto, step 2, a short measurement:** start in Standard. If the name says discrete, switch
  to High and watch the frames for a few seconds of playback. Stay in High only if frames
  keep the display's beat (for example: fewer than 5 percent of frames miss it); otherwise
  drop to Standard for the session. Never climb again by itself, so the picture does not
  flip back and forth.
- **What must not differ between tiers:** anything a viewer reads as a fact. Both tiers draw
  the same places, pieces, markers and labels; the high tier only draws them finer. The
  study's switches keep to that.

Cost to implement: small to medium (a setting in the HUD's menu is outside `render3d` and
needs its own card; detection and the fallback are about a day with tests).

## 6. What would need new assets

Nothing in §3 or §4 needs a new file. These further gains do:

- **A better far copy of the trees.** The `_map` copies are what Island shows and what every
  shadow is cast from in the standard tier. A far copy with smooth shading and 2 to 3 times
  the triangles (or the same triangles with a baked normal map, see below) would bring part
  of §3.6's Island gain into the standard tier. It needs the kit and island Blender families
  to be rebuilt, and a higher far-copy budget.
- **A shadow copy.** A separate, rounded, very cheap caster for each tree (a few blobs,
  about 100 triangles) would give round shadows in the standard tier without the 145,000 to
  230,000 triangles of the drawn casters.
- **Baked normal maps.** The copies carry colour in their vertices and no textures. A normal
  map baked from the sculpt would make a `_mid` or `_map` copy shade like the sculpt at no
  triangle cost. It needs texture coordinates and a texture per piece, a material that reads
  them, and a larger download; it is a pipeline change, not a tweak.
- **Finer sculpts at Close.** Close already draws the finest copy there is, so no lever
  improves shapes at Close. The firs' boughs are flat-sided in the sculpt itself. More
  detail at Close means new sculpts and a higher Close budget (the high tier has the room).
- **Not assets:** the waterline, the clay grain and the water are made at run time.

## 7. Spec lines a later implementation task would change

This study edits no spec. If the owner takes the tiers, these lines need signed changes:

[frontend-design-v0.2](../../spec/frontend-design-v0.2.md):

- **§3.3, first bullet** ("Island view at 1600 × 1000, DPR 1: at most 400,000 triangles and
  at least 60 fps on an integrated GPU"): becomes the standard tier's budget. Add the high
  tier's budget beside it (a triangle limit near 1,200,000 without occlusion and a frame
  rate on a named discrete GPU), and say which tier a machine gets (§5).
- **§3.3, new line: pixel ratio.** The spec does not mention the cap of 1.5 at all, and the
  budget is measured at ratio 1 only. State the cap per tier, and either measure the
  standard tier at the cap too or lower the cap on integrated GPUs (§2.2).
- **§3.3, "Distance detail: simplified scatter at island distance, full detail at Mid and
  Close."** Today's code already draws the `_mid` copy at Mid (the line says "full
  detail"; §3.2 gives the Mid copy's cap). Replace with a table: standard draws `_map` /
  `_mid` / sculpt at Island / Mid / Close, high draws `_mid` / sculpt / sculpt.
- **§3.3, "The 400,000-triangle budget holds at every camera stop … includes frames in
  which the sun's shadow map is drawn again."** Keep for standard. Say how the high tier is
  counted, and how an occlusion pass is counted if it is adopted (it draws the scene a
  second time).
- **§3.3, "Scatter casts its shadow from its `_map` copy at every stop."** Standard only;
  high casts from the drawn copy.
- **§3.3 or §4.1, new line: waterline.** The ground mesh's cell size at the waterline
  (16 a tile side) and its 38,468 triangles, which leave about 14,000 under the limit at
  the densest Mid place.
- **§3.1, Lens:** add the antialiasing of the lens buffer (four samples), and the shadow
  map's size and fit per tier (the spec is silent on both today).
- **§5.1 or a new §5.7:** the tier setting (Auto, Standard, High) and the Auto rule.
- **§12, CV-T09** ("Budget at 1600 × 1000, DPR 1, reference GPU …"): one row per tier, each
  naming its GPU and pixel ratio.
- **§2.1** stays as it is unless the owner picks a grain variant.

[ADR 0015](../../adr/0015-frontend-rendering-v2.md), "Performance budget" (one budget, one
integrated GPU): accepted ADRs are not edited; a short new ADR would record two tiers and
why the page cannot choose the GPU.

## 8. What each tier costs to implement

The switches of this branch are a working reference; a later task turns the chosen ones into
tier settings and deletes the rest.

| Part | In tier | Work | Size |
| --- | --- | --- | --- |
| Tier object replacing the `qx-` switches (`quality.ts`) | both | one typed record per tier, read by the same six files | small |
| Tight shadow fit (`stage.ts`) | both | written; keep | small |
| Waterline at 16 cells (`surface.ts`) | both | written; keep; budget test updated | small |
| Lens buffer with four samples (`lens.ts`) | both | one number | small |
| Pixel ratio rule (`stage.ts`) | high | one line | small |
| 4096 shadow map (`stage.ts`) | high | one number | small |
| Casters from the drawn copy (`props.ts`) | high | one line; spec change | small |
| Finer copies (`props.ts`, `entities.ts`) | high | written; keep | small |
| Half-size occlusion (`lens.ts`) | high, optional | keep the GTAO path, drop SMAA, FXAA and depth focus | medium |
| Auto detection and fallback | both | adapter name, a few seconds of frame timing, tests | medium |
| Setting in the viewer's menu | both | HUD work outside `render3d`; its own card | medium |
| Budget checks | both | CV-T09 per tier; FE-07's Mid and Close sweep at each tier | medium |
| Spec and ADR text (§7) | both | owner signature | small |

Standard alone is about a day of work with its checks. High without occlusion adds about a
day, most of it the detection and the second budget check; occlusion adds another.

## 9. All numbers

1600 × 1000 CSS pixels at device pixel ratio 1.25 unless a table says otherwise, playing at 16
ticks per second, 6 seconds a sample. "fps" is the slowest and the fastest round; "median"
is the best round's and "1%-low" the worst round's. Rows named "candidate" are tier
settings that were tried and not recommended; the report files hold their switches.

### 9.1 Every lever, Iris Xe

**As the display shows it** (`timing-low-paced-report.json`, 2 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| ratio 1 | 141–163 · 6.1 / 19 | 112–136 · 6.1 / 33 | 109–120 · 6.1 / 28 |
| today | 116–125 · 6.1 / 22 | 88–93 · 12.0 / 59 | 88 · 12.0 / 33 |
| ratio 1.5 | 97–102 · 6.2 / 28 | 71 · 12.2 / 30 | 57–67 · 12.3 / 51 |
| ratio 2 | 51–72 · 12.1 / 69 | 41–44 · 24.1 / 49 | 36–42 · 24.2 / 73 |
| tight fit | 116–118 · 6.1 / 24 | 84–90 · 12.0 / 30 | 79–86 · 12.1 / 35 |
| tight fit + 4096 | 88–95 · 11.9 / 33 | 71–75 · 12.1 / 47 | 61–67 · 12.3 / 58 |
| drawn casters | 101–114 · 6.1 / 27 | 86–89 · 12.0 / 30 | 82–84 · 12.1 / 36 |
| drawn casters + tight fit + 4096 | 93–98 · 11.8 / 29 | 64–81 · 12.1 / 50 | 62–77 · 12.1 / 47 |
| VSM filter | 88–98 · 11.7 / 31 | 69–76 · 12.1 / 36 | 53–68 · 12.2 / 52 |
| occlusion | 33–34 · 30.2 / 70 | 30–36 · 30.1 / 79 | 31–32 · 30.3 / 67 |
| occlusion + mild | 28–38 · 24.3 / 79 | 26–36 · 24.6 / 79 | 28–34 · 30.3 / 79 |
| occlusion + half size | 23–52 · 18.1 / 1006 | 60–65 · 17.9 / 39 | 56–62 · 18.1 / 40 |
| MSAA 4 | 95–129 · 6.1 / 26 | 76–80 · 12.1 / 30 | 72–77 · 12.1 / 32 |
| MSAA 8 | 102–126 · 6.1 / 24 | 55–63 · 18.0 / 40 | 55–60 · 18.1 / 38 |
| SMAA | 62–76 · 12.1 / 38 | 68–74 · 12.2 / 36 | 67–74 · 12.2 / 36 |
| FXAA | 83–90 · 12.0 / 30 | 86 · 12.1 / 30 | 82–85 · 12.1 / 33 |
| finer copies | 90–94 · 12.0 / 27 | 79–81 · 12.1 / 31 | 72–80 · 12.1 / 35 |
| grain 1.5 | 92–113 · 6.2 / 30 | 79–87 · 12.1 / 33 | 74–77 · 12.1 / 32 |
| fine grain | 83–98 · 11.9 / 32 | 76–79 · 12.1 / 32 | 70–77 · 12.1 / 33 |
| shoreline 16 | 93–106 · 6.2 / 38 | 82–87 · 12.0 / 36 | 60–81 · 12.1 / 47 |
| depth focus | 64–78 · 12.1 / 41 | 77–82 · 12.1 / 33 | 75–79 · 12.1 / 33 |
| standard | 94–103 · 6.3 / 27 | 69–71 · 12.2 / 32 | 66–69 · 12.2 / 35 |
| candidate: ratio 2, every lever, full-size occlusion | 12–13 · 78.7 / 182 | 11–13 · 78.7 / 188 | 11–12 · 84.8 / 194 |
| candidate: ratio 2, every lever | 46–48 · 18.3 / 51 | 28–31 · 30.4 / 94 | 29–31 · 30.4 / 85 |

**Work time** (`timing-low-work-report.json`, 2 rounds)

| Variant | Island work / 1%-low ms | Mid work / 1%-low ms | Close work / 1%-low ms |
| --- | --- | --- | --- |
| ratio 1 | 13.8 / 22 | 12.9 / 20 | 13.3 / 21 |
| today | 14.6 / 26 | 16.7 / 30 | 16.4 / 30 |
| ratio 1.5 | 16.5 / 29 | 20.6 / 44 | 20.1 / 41 |
| ratio 2 | 21.1 / 39 | 28.7 / 70 | 30.0 / 78 |
| tight fit | 14.2 / 23 | 16.3 / 27 | 17.9 / 31 |
| tight fit + 4096 | 16.0 / 25 | 18.7 / 32 | 19.9 / 34 |
| drawn casters | 14.9 / 24 | 16.1 / 27 | 16.7 / 30 |
| drawn casters + tight fit + 4096 | 16.8 / 26 | 18.4 / 34 | 20.3 / 37 |
| VSM filter | 15.2 / 23 | 17.7 / 30 | 17.5 / 32 |
| occlusion | 31.9 / 78 | 36.2 / 92 | 35.7 / 96 |
| occlusion + mild | 33.7 / 83 | 33.2 / 80 | 35.3 / 96 |
| occlusion + half size | 22.0 / 44 | 21.4 / 46 | 22.3 / 46 |
| MSAA 4 | 14.6 / 22 | 17.8 / 31 | 18.5 / 33 |
| MSAA 8 | 14.3 / 23 | 21.1 / 42 | 21.5 / 43 |
| SMAA | 20.6 / 42 | 17.7 / 31 | 18.2 / 33 |
| FXAA | 17.2 / 29 | 15.5 / 26 | 16.3 / 27 |
| finer copies | 16.2 / 26 | 17.6 / 32 | 16.3 / 29 |
| grain 1.5 | 14.6 / 26 | 16.5 / 29 | 16.8 / 30 |
| fine grain | 15.0 / 23 | 17.5 / 31 | 18.2 / 46 |
| shoreline 16 | 14.5 / 23 | 16.3 / 29 | 17.2 / 33 |
| depth focus | 17.8 / 30 | 16.6 / 30 | 16.9 / 31 |
| standard | 15.3 / 25 | 17.7 / 32 | 18.4 / 32 |
| candidate: ratio 2, every lever, full-size occlusion | 81.6 / 358 | 87.6 / 387 | 93.1 / 413 |
| candidate: ratio 2, every lever | 26.5 / 64 | 35.9 / 96 | 37.4 / 91 |

### 9.2 Every lever, RTX 3070

**Work time, with the frame rate of the same samples** (`timing-high-work-report.json`, 2 rounds)

| Variant | Island fps · work / 1%-low ms | Mid fps · work / 1%-low ms | Close fps · work / 1%-low ms |
| --- | --- | --- | --- |
| ratio 1 | 161–165 · 3.7 / 22 | 165 · 3.3 / 6 | 165 · 3.4 / 5 |
| today | 163–165 · 3.8 / 14 | 165 · 3.5 / 5 | 165 · 3.3 / 5 |
| ratio 1.5 | 165 · 4.0 / 9 | 165 · 3.8 / 5 | 165 · 3.7 / 5 |
| ratio 2 | 165 · 4.4 / 6 | 165 · 4.1 / 6 | 165 · 4.5 / 7 |
| tight fit | 165 · 4.0 / 6 | 165 · 3.6 / 6 | 165 · 3.5 / 6 |
| tight fit + 4096 | 165 · 3.7 / 6 | 165 · 3.5 / 6 | 165 · 3.4 / 6 |
| drawn casters | 165 · 3.9 / 6 | 165 · 3.5 / 5 | 165 · 3.5 / 7 |
| drawn casters + tight fit + 4096 | 165 · 3.9 / 6 | 165 · 3.6 / 7 | 165 · 3.6 / 5 |
| VSM filter | 165 · 4.1 / 6 | 165 · 3.6 / 6 | 165 · 3.5 / 5 |
| occlusion | 153–157 · 8.1 / 13 | 136–144 · 10.0 / 14 | 112–121 · 11.8 / 18 |
| occlusion + mild | 138–141 · 9.9 / 14 | 150–155 · 9.1 / 13 | 124–126 · 11.0 / 15 |
| occlusion + half size | 164–165 · 4.8 / 11 | 164–165 · 4.2 / 12 | 165 · 4.3 / 7 |
| MSAA 4 | 165 · 3.5 / 5 | 165 · 3.8 / 8 | 165 · 3.6 / 5 |
| MSAA 8 | 165 · 4.3 / 8 | 165 · 3.7 / 6 | 165 · 3.6 / 5 |
| SMAA | 165 · 3.9 / 7 | 165 · 3.8 / 6 | 165 · 3.6 / 6 |
| FXAA | 165 · 3.9 / 7 | 165 · 3.6 / 5 | 165 · 3.5 / 7 |
| finer copies | 165 · 3.9 / 6 | 165 · 3.6 / 6 | 164–165 · 3.5 / 14 |
| grain 1.5 | 165 · 3.7 / 6 | 165 · 3.6 / 6 | 165 · 3.4 / 5 |
| fine grain | 165 · 3.3 / 4 | 165 · 3.5 / 5 | 165 · 3.4 / 5 |
| shoreline 16 | 165 · 4.1 / 10 | 165 · 3.6 / 7 | 165 · 3.5 / 7 |
| depth focus | 165 · 3.8 / 6 | 165 · 3.6 / 6 | 165 · 3.5 / 5 |
| standard | 164–165 · 3.9 / 11 | 163–165 · 3.8 / 5 | 165 · 3.5 / 7 |
| candidate: ratio 2, every lever, full-size occlusion | 77–81 · 16.1 / 27 | 63–66 · 18.5 / 34 | 55–56 · 20.5 / 48 |
| candidate: ratio 2, every lever | 161–164 · 5.2 / 12 | 163 · 5.7 / 12 | 159–165 · 5.4 / 22 |

**As the display shows it, first tier candidates** (`timing-high-paced-report.json`, 3 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 163–165 · 6.1 / 14 | 165 · 6.1 / 6 | 165 · 6.1 / 6 |
| standard | 165 · 6.1 / 6 | 165 · 6.1 / 6 | 165 · 6.1 / 6 |
| candidate: ratio 2, every lever, full-size occlusion | 105–107 · 11.9 / 14 | 75–88 · 12.1 / 30 | 54–59 · 18.1 / 36 |
| candidate: ratio 2, every lever | 165 · 6.1 / 6 | 128–146 · 6.1 / 21 | 127–137 · 6.1 / 23 |

### 9.3 Triangles and draw calls, every lever

**Most in any frame while playing; the same on both GPUs** (`timing-high-work-report.json`, 2 rounds)

| Variant | Island triangles / calls | Mid triangles / calls | Close triangles / calls |
| --- | --- | --- | --- |
| ratio 1 | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| today | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| ratio 1.5 | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| ratio 2 | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| tight fit | 264,346 / 101 | 347,738 / 73 | 346,579 / 42 |
| tight fit + 4096 | 264,346 / 101 | 347,738 / 73 | 346,579 / 42 |
| drawn casters | 264,346 / 101 | 496,186 / 77 | 576,657 / 42 |
| drawn casters + tight fit + 4096 | 264,346 / 101 | 492,542 / 73 | 576,657 / 42 |
| VSM filter | 391,702 / 128 | 583,113 / 99 | 640,977 / 57 |
| occlusion | 438,824 / 159 | 632,487 / 118 | 661,897 / 66 |
| occlusion + mild | 438,824 / 159 | 632,487 / 118 | 661,897 / 66 |
| occlusion + half size | 438,824 / 159 | 632,487 / 118 | 661,897 / 66 |
| MSAA 4 | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| MSAA 8 | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| SMAA | 264,350 / 105 | 351,385 / 80 | 346,582 / 45 |
| FXAA | 264,349 / 104 | 351,384 / 79 | 346,581 / 44 |
| finer copies | 658,810 / 101 | 629,887 / 77 | 346,579 / 42 |
| grain 1.5 | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| fine grain | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| shoreline 16 | 302,814 / 101 | 389,850 / 77 | 385,047 / 42 |
| depth focus | 264,347 / 102 | 351,382 / 77 | 346,579 / 42 |
| standard | 302,814 / 101 | 386,206 / 73 | 385,047 / 42 |
| candidate: ratio 2, every lever, full-size occlusion | 1,653,711 / 159 | 1,669,517 / 114 | 969,045 / 66 |
| candidate: ratio 2, every lever | 1,061,448 / 101 | 1,084,709 / 73 | 615,125 / 42 |

### 9.4 The tiers

**Iris Xe, as the display shows it** (`timing-tiers-low-paced-report.json`, 3 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 108–117 · 6.1 / 25 | 90–93 · 12.0 / 26 | 81–83 · 12.1 / 32 |
| standard | 104–109 · 6.3 / 34 | 77–80 · 12.1 / 31 | 69–72 · 12.2 / 38 |
| high | 64–65 · 12.4 / 37 | 46–48 · 18.4 / 49 | 43–46 · 24.0 / 53 |
| high + occlusion | 32–35 · 30.2 / 68 | 34–36 · 30.1 / 62 | 31–34 · 30.2 / 79 |

**Iris Xe, work time** (`timing-tiers-low-work-report.json`, 2 rounds)

| Variant | Island work / 1%-low ms | Mid work / 1%-low ms | Close work / 1%-low ms |
| --- | --- | --- | --- |
| today | 14.1 / 23 | 16.7 / 30 | 16.9 / 31 |
| standard | 14.9 / 23 | 18.0 / 32 | 19.4 / 34 |
| high | 21.0 / 37 | 27.4 / 65 | 30.1 / 64 |
| high + occlusion | 35.4 / 83 | 35.6 / 85 | 37.1 / 88 |

**RTX 3070, as the display shows it** (`timing-tiers-high-paced-report.json`, 3 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 164–165 · 6.1 / 11 | 165 · 6.1 / 6 | 165 · 6.1 / 7 |
| standard | 165 · 6.1 / 6 | 164–165 · 6.1 / 12 | 165 · 6.1 / 6 |
| high | 163–165 · 6.1 / 14 | 165 · 6.1 / 6 | 163–165 · 6.1 / 16 |
| high + occlusion | 165 · 6.1 / 6 | 165 · 6.1 / 6 | 131–165 · 6.1 / 20 |

**RTX 3070, work time** (`timing-tiers-high-work-report.json`, 2 rounds)

| Variant | Island work / 1%-low ms | Mid work / 1%-low ms | Close work / 1%-low ms |
| --- | --- | --- | --- |
| today | 3.4 / 16 | 3.2 / 5 | 3.2 / 5 |
| standard | 3.5 / 5 | 3.3 / 5 | 3.2 / 5 |
| high | 3.5 / 6 | 3.7 / 10 | 4.0 / 7 |
| high + occlusion | 9.8 / 14 | 5.6 / 22 | 9.5 / 24 |

**Triangles and draw calls** (`timing-tiers-high-work-report.json`, 2 rounds)

| Variant | Island triangles / calls | Mid triangles / calls | Close triangles / calls |
| --- | --- | --- | --- |
| today | 264,346 / 101 | 351,382 / 77 | 346,579 / 42 |
| standard | 302,814 / 101 | 386,206 / 73 | 385,047 / 42 |
| high | 1,061,448 / 101 | 1,084,709 / 73 | 615,125 / 42 |
| high + occlusion | 1,653,711 / 159 | 1,669,517 / 114 | 969,045 / 66 |

### 9.5 Earlier tier runs

**Iris Xe, standard, as the display shows it** (`timing-standard-low-paced-report.json`, 3 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 117–126 · 6.1 / 23 | 94–96 · 11.9 / 25 | 86–89 · 12.0 / 29 |
| standard | 108–119 · 6.1 / 24 | 81–83 · 12.1 / 31 | 74–76 · 12.1 / 32 |
| tight fit + shoreline 16 | 110–118 · 6.2 / 24 | 82–95 · 12.0 / 31 | 85–88 · 12.1 / 29 |

**Iris Xe, standard, work time** (`timing-standard-low-work-report.json`, 2 rounds)

| Variant | Island work / 1%-low ms | Mid work / 1%-low ms | Close work / 1%-low ms |
| --- | --- | --- | --- |
| today | 13.8 / 23 | 16.4 / 28 | 16.4 / 27 |
| standard | 15.4 / 24 | 17.5 / 31 | 17.6 / 33 |
| tight fit + shoreline 16 | 14.3 / 23 | 16.0 / 25 | 16.9 / 29 |

**Iris Xe, standard, page at device pixel ratio 1 (the spec's condition), as shown** (`timing-standard-low-dpr1-report.json`, 2 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 150–152 · 6.1 / 17 | 117–130 · 6.1 / 36 | 110–118 · 6.2 / 24 |
| standard | 136–138 · 6.1 / 18 | 103–107 · 6.3 / 24 | 94–100 · 11.6 / 32 |

**RTX 3070, high candidates, as the display shows it** (`timing-high-tier-paced-report.json`, 3 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 163–165 · 6.1 / 13 | 165 · 6.1 / 6 | 165 · 6.1 / 6 |
| candidate: ratio 2, every lever, half-size occlusion | 133–165 · 6.1 / 24 | 104–153 · 6.1 / 31 | 90–111 · 6.1 / 24 |
| candidate: ratio 1.5, every lever, full-size occlusion | 105–122 · 6.1 / 18 | 85–95 · 11.8 / 24 | 71–81 · 12.1 / 24 |
| high + occlusion (earlier run) | 150–154 · 6.1 / 18 | 127–140 · 6.1 / 20 | 116–129 · 6.1 / 18 |
| candidate: ratio 2, every lever | 150–165 · 6.1 / 14 | 111–119 · 6.1 / 30 | 114–116 · 6.1 / 25 |

**RTX 3070, high candidates, work time** (`timing-high-tier-work-report.json`, 2 rounds)

| Variant | Island work / 1%-low ms | Mid work / 1%-low ms | Close work / 1%-low ms |
| --- | --- | --- | --- |
| today | 3.1 / 20 | 3.3 / 5 | 3.2 / 4 |
| candidate: ratio 2, every lever, half-size occlusion | 11.6 / 16 | 12.0 / 46 | 14.0 / 31 |
| candidate: ratio 1.5, every lever, full-size occlusion | 13.4 / 29 | 15.0 / 44 | 17.2 / 51 |
| high + occlusion (earlier run) | 10.7 / 25 | 8.4 / 25 | 9.1 / 32 |
| candidate: ratio 2, every lever | 4.7 / 12 | 7.0 / 26 | 8.2 / 35 |

**RTX 3070, more high candidates, as the display shows it** (`timing-high-tier2-paced-report.json`, 3 rounds)

| Variant | Island fps · median / 1%-low ms | Mid fps · median / 1%-low ms | Close fps · median / 1%-low ms |
| --- | --- | --- | --- |
| today | 164–165 · 6.1 / 12 | 165 · 6.1 / 6 | 165 · 6.1 / 6 |
| candidate: ratio 2, every lever | 165 · 6.1 / 6 | 152–165 · 6.1 / 19 | 121–165 · 6.1 / 32 |
| candidate: ratio 2, every lever, MSAA 2 | 165 · 6.1 / 6 | 129–165 · 6.1 / 21 | 130–165 · 6.1 / 20 |
| high (earlier run) | 165 · 6.1 / 6 | 146–165 · 6.1 / 14 | 148–165 · 6.1 / 26 |
| candidate: ratio 2, MSAA 2, half-size occlusion | 113–133 · 6.1 / 20 | 99–111 · 6.1 / 24 | 87–100 · 6.1 / 24 |
| candidate: ratio 2, MSAA 2, 2048 shadow map | 165 · 6.1 / 8 | 133–142 · 6.1 / 18 | 134–145 · 6.1 / 20 |

**RTX 3070, more high candidates, work time** (`timing-high-tier2-work-report.json`, 2 rounds)

| Variant | Island work / 1%-low ms | Mid work / 1%-low ms | Close work / 1%-low ms |
| --- | --- | --- | --- |
| today | 3.4 / 16 | 3.3 / 6 | 3.2 / 4 |
| candidate: ratio 2, every lever | 4.8 / 13 | 5.0 / 25 | 6.4 / 25 |
| candidate: ratio 2, every lever, MSAA 2 | 6.1 / 20 | 4.7 / 23 | 5.0 / 29 |
| high (earlier run) | 3.9 / 11 | 4.1 / 21 | 4.0 / 20 |
| candidate: ratio 2, MSAA 2, half-size occlusion | 11.6 / 26 | 12.2 / 41 | 13.8 / 46 |
| candidate: ratio 2, MSAA 2, 2048 shadow map | 4.4 / 9 | 4.5 / 22 | 5.3 / 23 |

## 10. Evidence

All in [evidence/QX-01](evidence/QX-01/), 32 MB. `low` is the Iris Xe, `high` the RTX 3070.

| Files | What |
| --- | --- |
| `<group>-<low\|high>-<island\|mid\|close>-<day\|night>.webp` | Sheets. Groups: `ratio`, `shadow`, `filter`, `occlusion`, `smoothing`, `detail`, `grain`, `shore`, `focus`, `tiers`. Rows are the FE-07 places, columns the variants, first column today. |
| `ratio-hidpi-<low\|high>-<mid\|close>-day.webp` | Pixel ratio on a display whose own ratio is 2. |
| `low-report.json`, `high-report.json` | For every lever sheet: the switches of each variant, the adapter, the drawing buffer, triangles and draw calls of every frame, page errors. Their `standard` and `high` entries are the first tier candidates, whose sheets were replaced. |
| `tiers-low-report.json`, `tiers-high-report.json`, `hidpi-*-report.json` | The same for the tier sheets and the device-ratio-2 sheets. |
| `timing-low-paced`, `timing-low-work`, `timing-high-work`, `timing-high-paced` (`-report.json`) | Every lever's timings (§9.1, §9.2). In these files `high` is the first candidate (ratio 2, full-size occlusion). |
| `timing-tiers-<low\|high>-<paced\|work>-report.json` | The tiers as recommended (§9.4). |
| `timing-standard-low-*`, `timing-high-tier-*`, `timing-high-tier2-*` | Earlier tier runs (§9.5). |
| `gpu-load-high.json` | The 3070's utilisation, power and temperature while each tier played. |
| `adapter-default-report.json`, `adapter-headed-report.json` | Which adapter a page gets with no Chrome flag (§2.3). |
| `same-as-main-low.json` | No switch against main, 22 frames, every pixel equal. |
| `low-against-high.json` | Every sheet frame on the Iris Xe against the same frame on the 3070. |
| `pair1-*-report.json` | The checkpoint's timings for pixel ratio and shadows, taken under interference (§1). |

To repeat a capture, from `frontend/` after `pnpm build`:

```sh
python tests/qx01-capture.py --chrome <chrome.exe> --dist dist --out <folder> --prefix low \
  --gpu low --variants "today=;standard=qx-shadow-fit=tight&qx-shore=16&qx-msaa=4"
python tests/qx01-capture.py --chrome <chrome.exe> --dist dist --out <folder> --prefix t \
  --gpu high --only fps --fps-dsf 1.25 --samples 3 --variants "today=;…"   # add --cost for work time
```

To look at a variant by hand, add its switches to the Watch address, for example
`/?qx-shore=16&qx-msaa=4`. Without any `qx-` switch Watch is unchanged.
