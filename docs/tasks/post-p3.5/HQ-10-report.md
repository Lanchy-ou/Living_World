# Watch instancing and shadow draws

[Task](HQ-10.md) · [High option](HQ-06-report.md) · [Native evidence](evidence/HQ-10/)

Use `?instancing=on` to batch repeated props and structures. `?quality=high&instancing=on` enables both options. Remove the keys and reload to restore the default. The stage reads the options once per opening. Experimental HQ-02 flags stay out of this path.

**Measured effect.** At Island, Showcase went from 97 calls to 79 and Craft from 141 to 103. At Close the fruit-tree shot saved zero calls. With 200 identical two-primitive houses, the house draws fell from 400 to two in each pass. The same triangles reached both passes in every controlled pair. The 400,000-triangle budget still constrains delivery.

[![Copper Cove Mid, separate copies and instances](evidence/HQ-10/cove-mid.webp)](evidence/HQ-10/cove-mid.webp)

## What is actually in Watch

Watch renders the landmarks, fruit trees with individually visible apples and ground items from `props.glb`. Display/0.3 also has library structures, construction stages, deposits, markers, fires and stacks. These now share the batcher. The pre-existing scatter keeps its separate coarse shadow copies, culling and resident fading. Figure poses, held items, portraits, lamps, DOM badges, recorded identifiers and the selection model stay separate.

The authored Copper Cove board and the HQ-04 cottage are dev assets. No village file enters the production bundle or a replay. To measure the current village, the test places its existing assets, placement and clay inlay on an isolated Watch stage. It leaves the camera, renderer, sun, lights, shadow pass and real drawing code in place. Its terrain uses the same instancing on both sides. The test changes the **72 prop placements** (29 grass, 33 sand, 10 reef, 16 distinct models) from separate meshes to Watch batches. The original standalone Copper Cove demo already groups many pieces. These numbers compare two ways to render its content in Watch.

## How grouping works

1. Keep the existing source hierarchy and choose each sculpt's geometry for the active stop. A source under a hidden parent contributes nothing. Group the visible primitive meshes by the actual geometry and ordered material identities. Assets with two material primitives contribute two groups. Shared geometry at different LODs remains shareable.
2. Each group has two lists of instance matrices. One receives shadows in the colour pass. One casts on the existing sun-only layer. Three r187 calls `intersectsFrustum` before uploading instance data in each pass. The group runs the original per-mesh test in that pass's frustum. An off-camera house can still cast a visible shadow. A small crop avoids drawing all the island's high-detail geometry.
3. Rebuild membership on a new placement, changed fruit stock or LOD. Retain buffers while capacity suffices. Compact the visible list on a view change and skip matrix uploads for unchanged members. Invalidate the bounds on a change. Release retired instance buffers, keeping ownership of shared material and geometry with the original library.
4. A matrix carries sixteen float32 values, 64 bytes per copy per pass per primitive. For 200 two-primitive houses the two lists hold 51,200 bytes of matrices at full capacity. The original GLBs, materials and textures are shared. This path retains the source transforms and performs per-instance culling on the CPU. HQ-08 measures the resulting trade-off.

## Renderer counters

Chrome 158.0.8127.108 on RTX 3070 Laptop via ANGLE D3D11, drawing 2000 × 1155 at DPR 1.25. Both halves use Standard with reduced motion and a paused replay. `stage.stats` copies Three's `renderer.info.render` after each full paint with automatic resets disabled. The harness invalidates the sun, records both passes, then takes the adjacent cached-shadow draw. The latter is colour alone. Their difference is the sun pass. The script checks adjacent frame numbers, GL errors, state agreement, unchanged triangles per pass and non-increasing calls per pass. It collects no rendering times.

The table gives **colour + shadow** draws, then totals and combined triangles including shadows. The two replays contain their usual full scenes. Showcase uses tick 36 with closer views at fruit tree 1. Craft uses tick 126 with its built shelter. Copper Cove uses the established harbour focus and day lighting, with the development board in place of the replay geometry.

| Scene and stop | Separate | Instanced | Total calls | Triangles both ways |
| --- | ---: | ---: | ---: | ---: |
| Showcase Island | 54 + 43 | 45 + 34 | 97 → 79 | 262,220 |
| Showcase Mid | 28 + 30 | 28 + 27 | 58 → 55 | 196,119 |
| [Showcase Close](evidence/HQ-10/showcase-close.webp) | 14 + 16 | 14 + 16 | 30 → 30 | 125,505 |
| Craft Island | 76 + 65 | 57 + 46 | 141 → 103 | 276,102 |
| [Craft Mid](evidence/HQ-10/craft-mid.webp) | 55 + 59 | 53 + 43 | 114 → 96 | 365,379 |
| Craft Close | 37 + 37 | 37 + 34 | 74 → 71 | 268,076 |
| [Copper Cove Island](evidence/HQ-10/cove-island.webp) | 103 + 72 | 47 + 16 | 175 → 63 | 30,974 |
| [Copper Cove Mid](evidence/HQ-10/cove-mid.webp) | 103 + 72 | 47 + 16 | 175 → 63 | 211,754 |
| [Copper Cove Close](evidence/HQ-10/cove-close.webp) | 96 + 72 | 47 + 16 | 168 → 63 | 758,847 |

The Close board is over budget in both cases. The board retains its large terrain batches. All six replay samples fit, with Craft Mid using 365,379 triangles. These are snapshots. They cannot certify every replay or view. With High and instancing together a further Showcase smoke test gave 45 + 34, 29 + 26 and 15 + 16 calls. High's fitted shadow bounds and active lens change the work. Those values are excluded from the controlled comparison.

## Stress scenes

Force each LOD in turn, with a fixed Island camera and either 8 × 6 or 20 × 10 houses in view. The shared receiving floor contributes one colour call and two triangles. There is no figure on this test grid. The original HQ-04 studio also had Ella, accounting for three more colour calls and one more shadow call in its 197 → 9 comparison. Here the same 48-house change is 193 → 5.

| Asset and copies | Separate | Instanced | Total calls | Map triangles | Mid triangles | Close triangles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Village cottage × 48](evidence/HQ-10/village-48-mid.webp) | 49 + 48 | 2 + 1 | 97 → 3 | 14,018 | 155,714 | 540,866 |
| [Village cottage × 200](evidence/HQ-10/village-200-island.webp) | 201 + 200 | 2 + 1 | 401 → 3 | 58,402 | 648,802 | 2,253,602 |
| [HQ-04 × 48](evidence/HQ-10/hq04-48-mid.webp) | 97 + 96 | 3 + 2 | 193 → 5 | 56,066 | 704,450 | 5,008,514 |
| [HQ-04 × 200](evidence/HQ-10/hq04-200-mid.webp) | 401 + 400 | 3 + 2 | 801 → 5 | 233,602 | 2,935,202 | 20,868,802 |

Calls are identical across the three forced stops in each row. The original village cottage has one primitive and 146 / 1,622 / 5,634 triangles per copy. Cockle House has two primitives and 584 / 7,338 / 52,172 triangles. Both 200-house grids fit the triangle budget only at Map. A mixed-LOD street or tighter visibility bounds remain necessary.

## Image and input checks

**Unflagged parity.** [Island](evidence/HQ-10/default-island.webp) · [Mid](evidence/HQ-10/default-mid.webp) · [Close](evidence/HQ-10/default-close.webp). Production builds of HQ-06 and this branch were loaded in order base, branch, branch, base. Each used the real file input with reduced motion, paused playback and zero lens. The HQ-06 comparator requires exact scene agreement and raw WebGL RGBA SHA-256 equality. The full-frame sheets show the first pair at tick 36.

- Iris Xe, DPR 1 matched **60/60** observations. Showcase ticks 36/87/90 gave `ec00a43c295491f676e97a12d655abe869254f60ba4a689321a1cb6f5de97f57` on all four loads. Craft ticks 36/126 gave `03426c906e7fdfa67eaa0ebfa9d6d6c3034c1c909a7cdf2839a5048c63536621` on all four. These are hashes of the ordered binary frame digests.
- On RTX 3070 Laptop, DPR 1.25, **each final daylight pair matched exactly** on all three stops. Base 1 and branch 1 had digest `0463eb1580cda5e54a2dfcb0abe9b74f17f1e8a2254ff0905f69e30673e72a07`. Branch 2 and base 2 had `69eb93b6701f8c1d061ada1325d9dbb77eada5db3644b2b566e1eea36f794b37`. The stricter four-load assertion exited 1. Comparing the two base loads, Island was exact, Mid changed at 21 pixels and Close at 26, by one code at most. The two branch loads showed the same changes. Earlier daylight, two-tick, tick-zero and DPR 1 controls also saw sparse one-code differences, including between base loads. All scene descriptions matched. As in HQ-02 and HQ-06, exact repeatability across fresh RTX contexts remains unresolved.

**Opt-in comparison.** An instance matrix is applied in the vertex shader and opaque submissions regroup. The enabled path is visually close, with sparse differences at edges. On the 2,310,000-pixel frames, any RGB component changed by more than eight codes in 0 / 0 / 3 pixels on Showcase and 0 / 2 / 12 on Craft (Island / Mid / Close). Copper Cove gave 0 / 31 / 312 pixels, with a worst single change of 154 at Close. The HQ-04 200-house grid gave 87 / 149 / 256. These are descriptive counts for the optional path only. The default parity threshold stays zero.

**Selection.** Watch selects residents by recorded identity, with no building ray picker. The browser check selects the first resident, follows it, checks its head is in view, changes to the second resident and verifies that follow releases. The resulting camera, resident data and entity descriptions matched on both replays. The node suite also compares the transforms of every visible site and stack against the plain hierarchy at three ticks and each stop, plus grouping, independent caster culling, disposal, stock-only changes and pile removal.

## Reproduce

From `frontend`, use the locked packages and installed Chrome, Playwright, Pillow and NumPy. Build BASE first at `37d9679` with `node node_modules/vite/bin/vite.js build --outDir BASE`. Use absolute fresh scratch paths in place of capitals. The static harness copies existing village assets and reads the three HQ-04 GLBs using `git show` at `399222f` into FIXTURE. This requires that pinned history.

```text
pnpm build
node tests/hq06-build.mjs FIXTURE tests/hq10-scene.mjs
python -B tests/hq10-capture.py --fixture FIXTURE --out STATIC --chrome CHROME
python -B tests/hq06-capture.py --base BASE --out IRIS --gpu low --chrome CHROME
python -B tests/hq06-capture.py --base BASE --out CRAFT --gpu low --chrome CHROME --replay craft-scripted.json --ticks 36 126
python -B tests/hq06-capture.py --base BASE --out RTX --gpu high --chrome CHROME --ticks 36
python -B tests/hq10-evidence.py --static STATIC --parity IRIS --out SHEETS
```
