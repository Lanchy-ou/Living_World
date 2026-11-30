# Style slice: gradient atlas + chiselled low poly

A small art-direction test, not product code. It uses demo data only.

- `blender/build_assets.py` models every asset in Blender (5.2 LTS) and exports `assets/slice.glb`.
  With `--render` it also writes check renders to `renders/`.
- `palette.json` holds the gradient atlas. The page builds the atlas at runtime, so colours can be
  tuned without re-exporting models.
- `../src/demos/style-slice/` holds the Three.js page. It places the GLB on the shared 64 × 64 demo
  island and offers full, mid, close and portrait views, a full/picked fruit-tree toggle, and five
  face decals.
- `capture.py` saves screenshots of every view with local Chrome through Playwright.

From the repository root:

```sh
E:/Tools/blender-5.2.5-windows-x64/blender.exe -b --factory-startup --python demos/visual-demos/style-slice/blender/build_assets.py -- --render
pnpm --dir demos/visual-demos dev          # then open http://127.0.0.1:5190/style-slice/
python demos/visual-demos/style-slice/capture.py
```
