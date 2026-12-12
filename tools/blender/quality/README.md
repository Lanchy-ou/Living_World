# Shore cottage comparison studio

Use the repository root, the locked frontend and Blender 5.2.5. Keep scratch and GPU
caches in your own task folder. No model calls or dotenv files are needed.

## Add a candidate

Create `frontend/specimens/quality/hq01a/manifest.json` (substitute your own folder
and unique ID). Copy the [baseline manifest](../../../frontend/specimens/quality/baseline/manifest.json)
as a starting point. Set `id`, `title`, `approach`, and for each of `close`, `mid` and
`map` supply `{"file":"close.glb","triangles":1234}` with the real file name and exported
triangle count. Use relative files inside that folder. List textures as
`{"file":"wood.png","size":[1024,1024],"format":"PNG"}` even when embedded.
Use `footprint: [3,2]` and the baseline anchor. One tile is one unit. Centre the lot at
the origin with ground at Y=0 and street along +Z (Blender Z up, street along -Y).
Use ordinary glTF 2.0 materials and include all needed maps. The page finds manifests
by glob. No shared registration or production changes are needed.

## Render in Blender

Example in PowerShell, with the task name and path changed for your worktree.

```powershell
$env:DEEPSEEK_API_KEY = $null
$env:LIVING_WORLD_TMP = 'F:\li-tmp'
$env:UV_CACHE_DIR = 'F:\uv-cache'
$out = 'F:\li-tmp\hq\HQ-01A'
New-Item -ItemType Directory -Force -Path $out
$env:OPTIX_CACHE_PATH = $out
$env:TEMP = $env:TMP = $out
$b = 'E:\Tools\blender-5.2.5-windows-x64\blender.exe'
$rig = 'tools/blender/quality/rig/render.py'
& $b -b --factory-startup --python-exit-code 1 --python $rig -- --out $out --task HQ-01A --input frontend/specimens/quality/hq01a/manifest.json --engine eevee cycles --mode material grey wire --light day dusk night
& $b -b --factory-startup --python-exit-code 1 --python $rig -- --out $out --task master --input "$out/house.blend" --collection House --engine cycles --view close roof window
```

Pass a single GLB instead of a manifest to force its LOD at all cameras. Use the
same flags with each GLB and a separate task label to isolate simplification.
A named collection must contain just the house in world coordinates. The rig appends it to
a clean file. Use a different task label per run to retain earlier versions.
Output is `<out>/<task>/<engine>-<mode>-<view>-<light>.png`. The default is EEVEE
material by day at all views. To pair a render, repeat the same flags with
`--task baseline --input frontend/specimens/quality/baseline/manifest.json`.

Both rigs use [rig.json](../../../frontend/src/kits/quality/rig.json) at 2000 × 1250
pixels. All cameras are orthographic. Close, Mid and Map have Watch's 28° yaw,
45° pitch and heights 6.5, 15 and 56 tiles (the Copper Cove kit's full-island
`MAP_HEIGHT`). The target is raised 1.12 tiles above the lot, independent of bounds.
The six inspection views are `roof ridge eaves window door chimney`. Door includes
the threshold. Auto LOD uses Close for details. Ella stays in place for scale.

EEVEE uses 16 samples. Cycles uses GPU, 64 fixed samples, seed zero and denoising
(OptiX on RTX). Both use AgX. Watch day, dusk and night use 14:00, 20:30 and 23:00.
Blender matches light directions and linear tint/intensity ratios with a world sky
and soft sun lights. Three.js uses Watch daylight, directional and hemisphere lights,
PCF shadows, ACES exposure 1.06 and the optional Watch lens. These are different
renderers. Compare models within one renderer before comparing renderers.

## Inspect in Chrome

Run `pnpm --dir frontend exec vite --host 127.0.0.1 --port 5270 --strictPort`
and open [quality.html](http://127.0.0.1:5270/quality.html). Select the candidate,
then toggle with Baseline / Candidate. H hides the overlay. The viewport scales to
fit while the drawing buffer keeps the selected DPR at 1600 × 1000 reference size.
Use Studio for 1, 12 or 48 copies. Copper Cove replaces the front cottage in the
seeded VIS-10 layout, leaving the second cottage as context. The subject always
uses its own GLB materials, including the baseline. Grey and wire affect only the subject.

## Capture and measure

With the page served as above, use Chrome, Playwright and Pillow from the existing
environment. Replace the example ID with the exact value of your manifest's `id`.
Choose a new output folder for each trial. Do not commit these full sets.

```powershell
python frontend/tests/quality-capture.py --candidate hq01a --out "$out/runtime"
python frontend/tests/quality-capture.py --candidate hq01a --out "$out/detail" --images-only --view window roof --mode material --light day
python frontend/tests/quality-capture.py --candidate hq01a --out "$out/grid" --timing-only
```

The first command produces 81 studio pairs (9 views × 3 lights × 3 modes),
9 Copper Cove pairs (3 stops × 3 lights, material), and `measurements.json`.
The left half is the baseline. The right half is the candidate. Each half is a
lossless 2000 × 1250 capture, named by context, mode, view and light. The script
uses the paused canvas with reduced motion and no UI. Use `--candidate baseline`
for single frames. Use `--verify-identical` with a duplicate under a different
ID to fail on a nonzero RGB difference. Compare `rgbSha256` between runs, since
timings will vary. Use `--url http://127.0.0.1:PORT` for a different Vite port.
`--lens` and `--lod close|mid|map` change photos only. Map has no lens in Watch.

The grid holds the Map camera, day, material and lens off fixed, at 1600 × 1000
CSS pixels and DPR 1.25. Each model gets nine six-second animation-frame windows,
one per forced LOD × 1, 12 and 48 copies. All houses stay in view. Clones share
geometry and materials without merging draw calls across houses. Compare one axis
at a time. The FPS and mean / p95 frame times include browser scheduling and
refresh limits. They are not GPU timers. Calls and triangles are steady-state
renderer totals with Ella and the floor, after warming the cached shadow pass.
The model-only count comes from the manifest. Load time covers GLB fetch through
parse including dependent image loads, with normal browser caching. It excludes
shader compilation, neighbors, residents and upload. GLB bytes exclude external
textures. Approximate bytes count shared geometry arrays once and estimate RGBA8
material maps including mipmaps, excluding render targets and driver overhead.
The resident face decal uses direct linear sampling to keep tiny features stable.

The default measurement status is `CONTENDED`. Treat those numbers as provisional.
For the coordinator's final run, confirm the GPU is idle and run the last command
with `--idle-gpu` and a fresh output folder. The flag records that operator check.
Run one capture or Blender job at a time when memory is tight.

## Rebuild the reference

```powershell
python tools/blender/village/build.py --blender $b --out "$out/village"
python tools/blender/quality/rig/baseline.py "$out/village/village.glb"
```

The extractor checks the entire rebuilt file against the checked-in village kit,
then copies the original attribute and index bytes for each level.

To reproduce the repository previews, pass a complete automatic-LOD PNG folder
and the lossless runtime folder to
`python tools/blender/quality/rig/evidence.py --blender PATH --runtime PATH --out PATH`.
This keeps the full 2000 × 1250 frame, at WebP quality 82 (76 in the Cove), and
adds lossless 480 × 360 centre crops for the day material roof, window and door.
For pixel comparisons use the crops or the original lossless sets.

For the extra lossless LOD sheet, render the single GLBs into three folders
under the same `--out`, using `--task close`, `--task mid` and `--task map`.
Use EEVEE material by day with the four cameras `--view roof eaves window door`.
Give that output root to `evidence.py` as `--forced PATH`. Each row uses one
camera, with the same 1040 × 700 native pixels across Close, Mid and Map.
