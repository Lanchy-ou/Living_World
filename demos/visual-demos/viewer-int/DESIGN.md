# Living Island · Island watch

Open the [viewer on port 5198](http://127.0.0.1:5198/viewer-int/). It opens paused at 14:05 on day two. Drag the island to pan, use the wheel to zoom around the pointer, or select a distance to reframe. A resident's letter or roster portrait opens their file. The foot of the dialogue pile opens the pair record. The clock, language and Watch/Debug selection carry through those views.

## What carries over from the studies

| Source | Retained | Integration decision |
| --- | --- | --- |
| ENV-01 | The sculpted island, clumped scatter, continuous terrain paint, resin shoreline, studio lighting and edge lens | Render the GLB live. Use its map meshes for the overview and detailed meshes nearer the ground. Reserve the residents' recorded walking paths when placing scenery. |
| CH-01 | Three clay bodies, face paint strips, Ella's flask and sling, Mia's plait and Ryan's curls | Use the neutral paint cell on the map. The original five-cell strips are embedded in the resident GLB. Only the labelled detail portrait interprets needs. |
| UI-02B | Letter pins, outlined state symbols, miniature hand, chronological pile, portrait anatomy and transfer receipt | Project pins from the models. Put the two newest records in reading order, with earlier history available above them. Give details a pale paper backdrop, a quieter header and a narrow paper edge. |
| UI-02A | A resident's own writing and the world's printed record have different voices | Use handwriting for spoken lines and self-reports, type for templates, times and values, a stamped band for agreements and a perforated edge for transfers. |

The Chinese and English views use the same card hierarchy. The resident file reads from identity and portrait through the four needs to the current action. The needs rule, in priority order, selects worried for health or hydration below 30, hungry for satiety below 30, tired for stamina below 40, and calm otherwise. The caption identifies this as an expression based on needs. Neutral roster portraits stay recognisable throughout the day.

## Clock, body and camera

Playback advances by elapsed time at 1, 4 or 16 fixture minutes per second and stops at 24:00. Stepping and scrubbing pause the clock. The renderer samples fractional minutes for movement. React receives the completed minute for records, inventory and clock text. On the day ruler, the five printed event marks fan out horizontally with fine lines back to their times. Each seeks its exact minute.

The root follows `poseAt(id, t)` at ground height. Only a walking pose bobs, with a maximum rise of 0.035 tile. Talking, listening and giving retain 55% of the angular difference between the map camera and the recorded heading. Sleeping turns the body onto its back and centres its length on the tile. The contact shadow sits beneath the pose. Two copies of the ENV apple attach at the hand according to `carryAt`. The CH-01 canteen stays on Ella throughout, and the file and pin description report its recorded fill state. Each fruit tree reveals its recorded count in a spread across its crown. The ground pile holds the fixture's three apples.

Scatter exclusion uses the meshes' horizontal extents and a resident clearance of 0.28 tile when upright or 0.75 when sleeping. Tree 1 is rooted at local (0.03, 0.97) within its fruit-tree tile to clear Ella's morning walk. The collision check includes the radius of its full crown. No resident path or fixture tile changes. At mid and close, the camera follows Ella until the observer pans or zooms manually.

`daylight(t)` controls the hemisphere, directional lights, water and sky. The warm lateral light peaks during the dawn and dusk ramps. Ripples and walking phase use the fixture minute, so pausing also pauses the water. Static shadows refresh when the light height, stock or geometry level changes. Moving figures and hand-held fruit use the resident's contact shadow.

## Keeping the cue attached to its resident

The renderer projects each transformed head, including its sleeping orientation. It reserves a square of radius 0.30 tile at camera scale around every visible head, and reserves the actual screen bounds of the controls and pile. A letter, icons and optional current speech bubble form one measured group. The latest audible line wins the bubble. A rule-generated line carries its template label.

In fixture order, each group tries a position just above its head, then below, then to the side. Ella and Ryan prefer the left and Mia the right. If those positions are occupied, the search extends vertically in 24 px increments. Candidates fit within the viewport and leave at least 4 px between reserved rectangles. A fine leader joins the selected group to the rim of its head. An offscreen head or a group without a free position has no pin. All three groups remain visible at all 61 checked minutes, in both languages, at both sizes and at all three distances.

## Records

The Ella–Mia record uses the two participants. The nearby broadcast opens separately. The listener list uses recorded hearing through the selected minute. A reply cites its source, and Mia's labelled template is paired with a structured item, quantity and direction. The 14:20 delivery has its own receipt and timestamp. Ella's self-report appears from 14:00 under her own-words heading. Debug adds tile coordinates, resident IDs, the grid and the 14:10 system-recorded speech failure. Public marks and bubbles use the fixture's public sources.

## Local type

All packages declare SIL OFL 1.1. The byte counts sum unique files referenced by the imported stylesheets, including their WOFF alternatives. WOFF2 is the available payload across all Unicode ranges. Both counts exclude package documentation, previews and unused weights. A browser requests only the ranges used by visible text.

| Role | Package | Version | Weight | Referenced bytes | WOFF2 bytes |
| --- | --- | --- | --- | ---: | ---: |
| Own words · Chinese | cn-fontsource-xiaolai-sc-regular | 1.0.2 | 400 | 13,419,164 | 13,419,164 |
| Own words · Latin | @fontsource/shantell-sans | 5.3.0 | 400 | 115,472 | 47,168 |
| Records and headings · Chinese | @fontsource/noto-serif-sc | 5.3.1 | 400, 700 | 14,554,884 | 6,440,864 |
| Records and numbers · Latin | @fontsource/courier-prime | 5.3.0 | 400 | 33,020 | 18,640 |
| Interface · Chinese | @fontsource/noto-sans-sc | 5.3.1 | 400 | 5,499,404 | 2,410,448 |
| Interface · Latin | @fontsource/nunito | 5.3.0 | 400, 700 | 72,864 | 32,544 |
| Headings · Latin | @fontsource/fraunces | 5.3.0 | 600 | 40,608 | 18,096 |
| **Total** | | | | **33,735,416** | **22,386,924** |

## Capture critique

The first detail captures left the landscape directly behind inventory and participant text. A full-stage pale sheet now leaves only a trace of landscape around those records. The close capture also prompted a check of Ella's sculpted sling. The final model uses the original flask, with the temporary duplicate removed.

At whole-island distance, the letter and outlined action carry identity and activity more clearly than the figures' faces. At mid distance, the scene shows all three people exchanging places around the meeting. The close series shows the apples switching hands and the camera following Ella away, where the model's shape reads well. Looking down at this pitch still hides some face paint under hair. The resident file supplies the face-on expression.

At 1280 × 800, the latest speech bubble occupies more room than the figures it identifies. Showing one audible line and keeping history in the foldable pile leaves room to track the pair through the handoff. The full-day ruler compresses the conversation into a small span. Its fanned marks can be selected independently, while the stack supplies the order and exact timestamps. The light detail treatment and softer file styling remain owner defaults for SPEC-01.

## Reproduce

From the repository root, serve the demo with `pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5198 --strictPort`, then run `python demos/visual-demos/viewer-int/capture.py` with local Chrome, Playwright and Pillow. The capture checks land clearance, props, camera controls, playback endpoints, repeated frames, cue bounds, record order, errors and request origins. The three playback sheets photograph the clock running at 4×. The six-second performance sample counts rendered frames at 16× and includes the delivery. [Captures and measurements](../../../docs/tasks/post-p3.5/evidence/INT-01/)
