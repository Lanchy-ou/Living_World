# High in Watch

[Task and handoff](HQ-06.md) · [HQ-02 comparison](HQ-02-report.md) · [Native evidence](evidence/HQ-06/)

Open Watch with `?quality=high`, then load a replay. Remove that parameter and reload to return to Standard. This is a local presentation choice. It never changes the replay, camera controls, recorded entities or GPU preference. No setting is persisted.

## What High changes

| Watch | Standard | High |
| --- | --- | --- |
| Mid and Close band radius, CSS px | 1.5 and 2 | 0.57 and 0.76 |
| Linear RGBA16F target, requested samples | 2 | 4 |
| Sun map | 2048² PCF, square view bounds | Same map, projected view bounds, separately snapped axes |

Only `high` in the first `quality` parameter opts in. The stage reads the query once when it opens. Unknown values retain Standard. Island and reduced motion still draw straight to the canvas. Portraits keep their own camera and no lens. Debug remains separate. The original 1.5 DPR cap, scene colour, lighting, bias, contact shadows, scatter casters and asset files stay in place. No ambient occlusion pass.

**Keep the HQ-02 controls in development.** The published study needs them to isolate radius from samples and projection, and to reproduce its discarded controls. The study module only loads in development with an `hq-` key and without High. The physical material experiment now travels through that same parsed query and shared clay look. It cannot override High, and constructing a figure no longer reads the URL. The old fit remains a historical control. It snapped to the earlier square map before changing the camera bounds.

## Ella at the lower edge

[![Mid. Standard, High and High with reduced motion](evidence/HQ-06/ella-mid.webp)](evidence/HQ-06/ella-mid.webp)
[![Close. Standard, High and High with reduced motion](evidence/HQ-06/ella-close.webp)](evidence/HQ-06/ella-close.webp)

These are native 288 × 262 crops of the real Showcase resident at paused tick 33. The harness centres Ella and pans down 442 CSS px, placing her feet 20 CSS px above the lower border. At Mid the brow and the diagonal across the shirt are easier to separate. At Close the eyes and fingers read more clearly. The foreground conifer still overlaps a boot in all three pictures. High does not remove occluders.

| Stop | Standard | High | High, reduced motion |
| --- | ---: | ---: | ---: |
| Mid | 203.92 | 376.61 | 688.77 |
| Close | 153.03 | 220.95 | 304.82 |

Numbers are variance of the five-point Laplacian on RGB luma, as in HQ-02. Boxes in native pixels are [954,1042,1046,1140) and [900,917,1100,1145). High raises edge energy 85% and 44% in these two boxes. This compares combined options. Reduced motion also bypasses the offscreen target. The boxes contain some background, and aliasing can raise this measure.

## Pan stability

[Mid pan](evidence/HQ-06/pan-mid.webp) · [Close pan](evidence/HQ-06/pan-close.webp)

At the fixed 45° camera pitch, each tile of elevation moves the visible ground footprint one tile toward the camera. Project its width, depth and that rise onto each sun axis. Keep HQ-02's 3.5 tiles of object headroom and 0.25 of margin. Include the full recorded relief range and the coast so following a slope keeps the grid scale constant. Snap the centre on each axis using its own final span divided by 2048. Unit tests cover elevated corners, dusk, day, three zoom heights and relief. The photographs use flat Showcase terrain.

At tick 33 the camera looks at the first fruit tree. The four columns align the tree by undoing the 0, 4, 16 and 48 CSS px horizontal pans with integer crop offsets of 0, 5, 20 and 60 native pixels. No resampling. The same world point moved by the following **whole shadow texels** in the final sun matrix, within 1e-8 texel of integers.

| Stop | Fixed world span X × Y | +4 | +16 | +48 | Mean absolute edge drift in pixels, same order |
| --- | --- | --- | --- | --- | --- |
| Mid | 34.155 × 26.401 | (1, 3) | (4, 14) | (12, 43) | 0.23, 0.25, 0.29 |
| Close | 18.933 × 13.682 | (1, 3) | (3, 12) | (9, 36) | 0.27, 0.26, 0.30 |

The image check follows the upper edge of the cast shadow, clear of the crown. Take the first downward crossing of PIL luma 150 after row 60 in each crop column 267–302 at Mid and 316–384 at Close. Interpolate between rows and compare with column one of the sheet. Worst individual displacement was 0.72 px at Mid and 1.20 px at Close. The shadow stays attached. Filtering and screen-space shading still change some pixels as the camera moves.

## Static storage

Chrome 158.0.8127.108, WebGL 2 with ANGLE D3D11. The RTX 3070 Laptop at DPR 1.25 had a four-sample canvas. WebGL reported actual 2× Standard and 4× High multisample buffers for **both** RGBA16F and DEPTH_COMPONENT24. A fresh reduced-motion page allocated neither. Three r187 caps requests to device limits. The table estimates uncompressed MiB using eight bytes per colour sample and four per D24 sample, with a single resolved colour and depth pair plus the multisample pair. Sizes include no driver overhead or framebuffer compression.

| CSS canvas 1600 × 924 | Lens target size | Standard | High | Increment |
| --- | --- | ---: | ---: | ---: |
| DPR 1 | 1600 × 924 | 50.76 | 84.59 | 33.84 |
| DPR 1.25 | 2000 × 1155 | 79.31 | 132.18 | 52.87 |
| DPR 1.5 cap | 2400 × 1386 | 114.20 | 190.34 | 76.14 |

The existing 2048² single-sample sun map adds about 32 MiB for RGBA8 plus D24 to both columns. Browser-owned presentation buffers and scene textures are outside this estimate. A direct draw skips the lens. An already used target remains resident until resize or stage disposal. Neither setting adds scene passes, triangles or asset bytes. HQ-08 owns timing.

## Unflagged production parity

[Island](evidence/HQ-06/default-island.webp) · [Mid](evidence/HQ-06/default-mid.webp) · [Close](evidence/HQ-06/default-close.webp)

The sheets pair base and branch at tick 36. The test loads the production UI and unchanged Showcase through the file picker, paused with reduced motion. It checks all stops at ticks 36, 87 and 90, lens disabled, in a single browser process per adapter. Run order is base, branch, branch, base. It compares the full scene description and raw WebGL RGBA SHA-256 with zero tolerance. The summary hashes concatenate the nine binary frame digests in sorted `Stop-tick` order before hashing. DOM controls are outside the framebuffer.

- **Iris Xe, DPR 1** matched exactly in all 36 observations. All four runs gave `ec00a43c295491f676e97a12d655abe869254f60ba4a689321a1cb6f5de97f57`.
- **RTX 3070 Laptop, DPR 1.25** matched all 12 daylight observations exactly, combined digest `0463eb1580cda5e54a2dfcb0abe9b74f17f1e8a2254ff0905f69e30673e72a07`. The extended three-tick test did show the intermittent one-code variation already seen in HQ-02. The two base captures differed at 23 pixels at Close 87. Against the first base the branch captures also differed at Close 36 by 25 and 26 pixels of 2,310,000. All scenes matched. A separate tick 36 and 90 repeat matched the first base on both branch loads, with only the second base changing at Close 90. A DPR 1 control varied at Island 90 on one branch load. No tolerance was added. The repeatability limit remains on that adapter.

## Reproduction

Run from `frontend` using locked packages. Build BASE from `4ae5cd0` using `node node_modules/vite/bin/vite.js build --outDir BASE` before editing. Use new absolute scratch paths for the capitalised directory arguments. CHROME denotes the installed executable. The strict RTX multi-tick command can exit 1 on the variation described above. It preserves the captures.

```text
pnpm build
node tests/hq06-build.mjs FIXTURE
python -B tests/hq06-capture.py --chrome CHROME --base BASE --gpu low --out IRIS
python -B tests/hq06-capture.py --chrome CHROME --fixture FIXTURE --gpu high --out RTX
python -B tests/hq06-capture.py --chrome CHROME --base BASE --gpu high --out DAY --ticks 36
python -B tests/hq06-capture.py --chrome CHROME --base BASE --gpu high --out EXTENDED
python -B tests/hq06-evidence.py --parity IRIS --optics RTX --out SHEETS
```
