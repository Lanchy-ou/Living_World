# Soft clay island

Open `/style-slice-clay/` on the local demo server. Island, Mid and Close use the shared orthographic camera. Drag to pan and scroll to zoom. Portrait frames Ella from a three-quarter angle and hides the map tags. At the spring it uses the open side of her face so the woods clear the sightline.

The **Day 2** controls select 14:05, 19:30 or 22:00. The fixture supplies daylight, resident positions and fruit stock at that minute. The mid and close presets follow Ella when the time changes. A manually positioned map holds its framing. Fruit picked hides the existing apples. The expression control repaints the original face decals.

## Environment

The island uses a pale sand rim, sage meadow, low moss cushions, a muted purple-grey rock field and deep woodland crowns. The coastal forked sticks and fluted shells fit within their source tiles. The spring has a pale stone rim and two ripple arcs over a glazed blue-green centre. The dark cave mouth and three lobed orchard crowns keep their silhouettes across the day.

The terrain mesh samples `terrainAt()` at every tile centre. The bank rolls down to sea level along the shared island field. Blender bakes seam occlusion into the vertex pigments, then makes simplified copies of the repeated trees, rocks, pebbles and tufts. The overview draws those copies with the same instance transforms and pigments. Moving closer restores the detailed meshes. The overview budget is 400,000 submitted triangles and 60 FPS at 1600 × 1000 on Intel Iris Xe.

## Rebuild

From the repository root, use the existing pnpm store and the local Blender 5.2.5 executable.

```sh
pnpm --dir demos/visual-demos install --frozen-lockfile --offline
E:/Tools/blender-5.2.5-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python demos/visual-demos/style-slice-clay/blender/build_assets.py -- --render
pnpm --dir demos/visual-demos exec tsc -p style-slice-clay/tsconfig.json --noEmit
```

The build writes `assets/slice-clay.glb`. The optional `--render` adds botanical and resident studio renders to `renders/`. Compare the GLB SHA-256 across two builds to check determinism.

## Capture and measure

```sh
pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5193 --strictPort
```

In another terminal, run the capture with local Chrome, Python, Playwright and Pillow.

```sh
python demos/visual-demos/style-slice-clay/capture.py --base-url http://127.0.0.1:5193
```

The default destination is `renders/`. Use `--out PATH` to change it. Each size includes all four views at the three times, a greyscale daylight overview, a shoreline detail, four paired comparisons against the archived SL-02 captures, and the original expression and fruit studies. The time-of-day frames and comparisons use lossless WebP.

`measurements.json` records the Chrome version, GPU, four-second animation-frame samples at DPR 1 with the lens on, and settled frame geometry counts including the output pass. It also records console and network issues, checks the full footprint of each coastal prop, tests tile centres, resident positions and fruit counts against the fixture, and reports median 8-bit greyscale values sampled at interior tile centres in the daylight overview. The medians include the drawn objects and shadows at those pixels.
