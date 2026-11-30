# Clay residents

Open `http://127.0.0.1:5194/residents-clay/` to inspect Ella, Mia and Ryan. Drag a figure, use the angle slider or select **Rotate** to turn the lineup. **Expressions** frames the same three heads with five paint variants each. **Map scale** holds the residents in place and uses the shared 45° OrthoRig at visible heights of 15 and 6.5 tiles.

## Rebuild

Run from the repository root with Blender 5.2.5, the existing pnpm store, Python with Pillow and Playwright, and local Chrome. On Windows, use `pnpm.cmd` if PowerShell blocks the pnpm script.

```sh
pnpm --dir demos/visual-demos install --frozen-lockfile --offline
E:/Tools/blender-5.2.5-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python demos/visual-demos/residents-clay/blender/build_residents.py
python demos/visual-demos/residents-clay/blender/compare.py
pnpm --dir demos/visual-demos exec tsc -p residents-clay/tsconfig.json --noEmit
```

On another platform, substitute the local Blender executable in the build command. The comparison script accepts `--blender PATH` and also checks the `BLENDER` environment variable and the system path.

The builder uses sheet pixels for section widths and depths, then scales the sculpts to approximately 1, 1 and 1.05 tile units. `HEAD_SIZE` adjusts the heads, hair and face surfaces together. The exported GLB has one named root per resident, vertex pigments with baked seam occlusion, and an individually UV-mapped face surface on each fixed head. The page adds the SL-02 clay stamp at render time.

The five transparent decal tiles run left to right in calm, happy, hungry, tired and worried order. To change the paint, edit `blender/face-paint.js`, run the following command, then rebuild the GLB. The browser uses the strips embedded in the GLB. The checked-in PNGs are the Blender build inputs.

```sh
python demos/visual-demos/residents-clay/blender/bake_paint.py
```

To check deterministic export, run the Blender build twice and hash `residents-clay/assets/residents-clay.glb` after each run with SHA-256.

## Compare silhouettes

`compare.py` imports the exported GLB into a fresh Blender scene and renders transparent, orthographic front, profile and back views at the CH-00 sheets’ pixel density. Ella faces left in profile. Mia and Ryan face right. The intermediate frames are in the ignored `residents-clay/build/orthographic/` directory.

Pillow isolates each reference figure in its standing-view window using a 45-level maximum RGB-channel difference from the sampled warm paper. Rendered pixels enter the mask at 50% alpha. Both masks align at the feet and horizontal bounding-box center, with one uniform height scale that preserves width differences. The reported intersection over union includes gaps between limbs. Each comparison sheet shows the drawing first and the exported mesh second. The command exits unsuccessfully if any score falls below 0.85.

## Capture the running page

```sh
pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5194 --strictPort
```

In a second terminal, run the following from the repository root.

```sh
python demos/visual-demos/residents-clay/capture.py
```

The capture uses a 1280 × 820 CSS-pixel viewport, exercises the turntable and checks that each resident has five distinct rendered portraits. It records the lineup, both map distances, the expression grid and Mia's turnaround. The capture fails on page errors, unexpected HTTP errors or external network requests. Stop Vite after capture. Both scripts write their selected images to the [CH-01 evidence folder](../../../docs/tasks/post-p3.5/evidence/CH-01/) by default.
