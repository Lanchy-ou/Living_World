# Task ENV-01: Environment pass on the clay island

## Brief

```text
Task ID / title: ENV-01 — Clay island environment: legibility, budget, night, coast
Spec baseline (commit SHA): tip of task/ART-00-direction-b
Goal / non-goals:
  Goal: bring the SL-02 island from a style study to a usable observation map: every
  terrain class and landmark readable at the whole-island distance, a stated geometry
  budget met, a night palette, and a finished coast.
  Non-goals: residents (CH-01 owns them; leave the existing SL-02 resident code and
  meshes as they are); UI panels; production code; any change to the shared fixture.
Lane / depends on: viewer art, wave 2 (see ART-00); depends on SL-02.
Executor: Codex CLI, gpt-6.2 astra, reasoning effort high. Gate 2: Claude Code.
Allowed files:
  demos/visual-demos/style-slice-clay/**
  demos/visual-demos/src/demos/style-slice-clay/**
  docs/tasks/post-p3.5/ENV-01.md (Handoff only)
  docs/tasks/post-p3.5/evidence/ENV-01/**
  Forbidden: src/shared/**, style-slice/**, residents-clay/**, package.json, the
  lockfile, vite.config.ts.

Work items (from the SL-02 Gate 2 notes):
  1. Legibility at the whole-island distance: grass, sand, rock field, moss, woods and
     sea must differ in value, not only hue. The spring, the cave mouth and the three
     fruit trees must be findable at a glance. Check with a greyscale capture of the
     full view.
  2. Geometry budget: the full view is about 1.34 million triangles today. Target
     <= 400k triangles at the full view and >= 60 fps at 1600 x 1000 on this machine's
     integrated GPU (the SL-02 measurement setup), using instancing, merged geometry or
     distance LODs. Keep the close and portrait views visually unchanged or better.
  3. Night: a night palette and lighting driven by the fixture's daylight(t) (0 at
     night, 1 in daytime), with a time control on the page for 14:05, dusk (19:30) and
     night (22:00). Residents, tags and landmarks stay readable at night.
  4. Coast: finish the shoreline with a few clay props that fit beach and coastal rock
     tiles only (for example pebbles, driftwood, shells); nothing that suggests a new
     terrain rule, resource or obstacle.
  5. Moss: make damp_moss read as low damp ground cover, not as shrubs.
  6. The portrait tag must not overlap the face; place it outside the head or hide it.

Data fidelity (unchanged from SL-02): shared OrthoRig untouched; terrain at tile
  centres matches terrainAt(); flat island top; fruit from treeStock; residents from
  poseAt; full and picked trees share one mesh and seed.

Deliverables: updated build script, GLB and page; capture script extended with the
  greyscale full view and the three times of day at both sizes; a before/after sheet
  (SL-02 vs ENV-01) per view; measurements.json; README updated; evidence in
  docs/tasks/post-p3.5/evidence/ENV-01/.

Acceptance:
  Positive: budget and frame-rate targets met and measured; greyscale full view shows
    distinct values for the six classes; landmarks visible; night readable; coast props
    only on beach or coastal rock tiles (scripted check against terrainAt()).
  Negative: no console or page errors except a missing favicon; no external requests;
    diff only in allowed paths.
  Determinism: two Blender runs give the same GLB SHA-256; no Math.random.

Verification commands:
  pnpm --dir demos/visual-demos install --frozen-lockfile
  E:/Tools/blender-5.2.5-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python demos/visual-demos/style-slice-clay/blender/build_assets.py -- --render
  pnpm --dir demos/visual-demos exec tsc -p style-slice-clay/tsconfig.json --noEmit
  pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5193 --strictPort, then
  python demos/visual-demos/style-slice-clay/capture.py --base-url http://127.0.0.1:5193
  git diff --stat <base>..HEAD

Open risks / deferred decisions: stronger value contrast can lose the soft clay mood;
  show both in the before/after sheet and say which way you leaned.
```

## Handoff

### What changed

The island uses darker woodland crowns, low pressed moss, a lighter rock field and a pale sand rim. I favoured stronger value contrast at island distance and kept the rounded silhouettes and soft pigments close up. The pale lip and blue-green ripples mark the spring. The cave opening and all three orchard crowns are visible from the overview, including the tree with zero fruit. [SL-02 and ENV-01 side by side](evidence/ENV-01/1600x1000/compare-full.webp) · [Daylight in greyscale](evidence/ENV-01/1600x1000/full-grey.webp)

The overview swaps detailed scatter meshes for simplified copies with the same transforms and baked pigments. The detailed scatter returns at mid and close distance. The shoreline keeps its quarter-tile mesh and carries small fluted shells and forked driftwood aligned to the bank. [Mid comparison](evidence/ENV-01/1600x1000/compare-mid.webp) · [Close comparison](evidence/ENV-01/1600x1000/compare-close.webp) · [Shore detail](evidence/ENV-01/1600x1000/coast-detail.webp)

The three time presets use fixture daylight, resident positions and tree stock. Dusk extends and warms the shadows. Night uses cool fill to keep residents and landmarks visible. At the spring the portrait camera uses Ella's open side, and all portraits hide the tag. [Dusk overview](evidence/ENV-01/1600x1000/full-dusk.webp) · [Night overview](evidence/ENV-01/1600x1000/full-night.webp) · [Portrait comparison](evidence/ENV-01/1600x1000/compare-portrait.webp) · [Night portrait](evidence/ENV-01/1600x1000/portrait-night.webp)

### Commands and results

- `pnpm.cmd --dir demos/visual-demos install --frozen-lockfile --offline` exited 0. The local store supplied all 33 packages.
- Blender 5.2.5 ran the card's build command with `--render` twice on the final script. Both runs exited 0, exported the GLB and wrote both studio renders. Both SHA-256 values were `c55bebdc0e46d09fcac1bbc48ba873bb9a7e15806d7aac7f2ae8d6b780ac3ac6`. Blender reported a denied write to its user extension cache. All six resident body and face meshes matched the base GLB byte-for-byte across their vertex attributes and indices.
- `pnpm.cmd --dir demos/visual-demos exec tsc -p style-slice-clay/tsconfig.json --noEmit` exited 0. The page source scan found zero uses of `Math.random`.
- The card's Vite command served the demo on port 5193. `python demos/visual-demos/style-slice-clay/capture.py --base-url http://127.0.0.1:5193` exited 0 with zero external requests, page errors or unexpected console errors. All 36 evidence images decoded at the expected dimensions. Vite was stopped and a loopback connection check confirmed the port was closed.
- At each size the scripted scene checks passed for all 4,096 tile centres, all three resident positions at each time and orchard stocks of 3, 5 and 0, then 0, 0 and 0 when picked. All vertices of each coastal prop stayed in its source tile. Seven sticks and 14 shells landed on beach tiles, and nine shells landed on coastal rock.
- `git diff --stat c0dfc1f..HEAD` and the path audit cover the card's four allowed locations. The handoff is the only edit to this card.

Chrome 158.0.8127.88 used ANGLE D3D11 on Intel Iris Xe. Each FPS sample covers four seconds at DPR 1 with the lens on. The settled frame counts include the output pass and use cached shadows. [Measurements](evidence/ENV-01/measurements.json)

| Viewport | Full FPS | Close FPS | Full draw calls | Full triangles |
| --- | ---: | ---: | ---: | ---: |
| 1600 × 1000 | 135.75 | 101.85 | 42 | 368,963 |
| 1280 × 800 | 159.25 | 152.77 | 42 | 368,963 |

The daylight overview at 1600 × 1000 gave median greyscale values of 92 for woods, 124 for sea, 148 for moss, 173 for rock, 184 for grass and 218 for beach. The samples include objects and shadows at interior tile centres. At 1280 × 800 the closest medians were moss (146.5) and rock (152). The low continuous moss patch and scattered boulders provide additional shape cues at that size. [1280 × 800 greyscale](evidence/ENV-01/1280x800/full-grey.webp)

### Deviations

The dependency install used the frozen lockfile in offline mode to satisfy the wave's download restriction. The comparison sheets use the accepted SL-02 daylight captures at their matching viewport sizes.

### Open questions

None for ENV-01. Claude Code owns Gate 2.

### Gate 2 rework — terrain boundaries

At whole-island distance the moss followed the grid along its southern edge, and the western beach had a succession of square corners. Ground paint now follows the fixture's continuous moss, rock, woodland and island fields. Where a contour passes close to a tile centre, a local adjustment leaves enough room to feather its edge while giving the centre its original pigment. I kept the reviewed night palette and adjusted the shape of the transition.

The matched crops show the western beach and the full moss patch at native pixel size in daylight and at night. The moss has a curved lower edge and a shallow indentation toward Ryan. The grass–sand boundary follows the bays along the western coast. [1600 × 1000 before and after](evidence/ENV-01/1600x1000/compare-boundaries.webp) · [1280 × 800 before and after](evidence/ENV-01/1280x800/compare-boundaries.webp)

The scripted height and terrain check still covers all 4,096 tile centres. The capture also hashes their actual mesh RGB values, including the baked pigment variation and sandy bank tint. The float buffers before and after the change matched exactly, with SHA-256 `03eb8145b4ab797a417ed6064ac1e85b98353b3eceba246044ea2471147ad980`.

The Blender rebuild with `--render` exited 0 and reproduced the GLB hash above. The slice TypeScript check and the full Chrome capture on port 5193 both exited 0. The table above gives the rework timings. The refreshed evidence includes the day, dusk, night and greyscale overviews and both overview comparison sheets at each size. The browser reported zero errors or external requests. A connection check confirmed the server stopped.

### Required fields

1. `base_commit` / `result_commit` — `c0dfc1ff879575828a617b3c8eb9501d0dda3a4c` / `a829fb39ab25c4a30a3a61e574e97c48e14e4904` (implementation and evidence after Gate 2 rework).
2. `status` — `READY_FOR_REVIEW`.
3. `scope_changed` — no.
4. `human_interventions` — 0 during implementation.
5. `rework_rounds` — 3. The first addressed a 50.75 FPS overview, obscured evening portrait and submerged ripple marks. The second separated rock from moss, smoothed the close shoreline and seated the coastal props on the bank. The third addressed the Gate 2 terrain boundary finding and added an exact centre-colour check.
6. `verification` — Gate 1 passed as recorded above. Production frontend, backend and contract suites were `NOT_RUN` for this isolated demo.
7. `open_questions` — none.

## Gate 2 review (Claude Code, 2026-11-30)

Result: CHANGES REQUESTED (one item). Everything else passes.

Checked independently:
- Scope: `git diff --stat c0dfc1f 711d533` touches only the card's allowed paths.
- Determinism: a fresh Blender 5.2.5 build reproduced GLB SHA-256 `c55bebdc…ac3ac6`.
- `tsc -p style-slice-clay/tsconfig.json --noEmit` exits 0.
- Day, dusk, night, greyscale, comparison and coast captures were inspected. Value
  separation, landmark visibility (spring, cave, all three fruit trees), the night
  palette, coast props and the portrait tag all meet the card. The budget is met
  (368,963 triangles, about 160 fps at the full view).

Required change:
- Terrain colour boundaries now show tile-shaped staircases, most visibly the moss patch
  (a near-rectangle with stepped edges at the full view and at night) and parts of the
  grass/sand edge. The cause is the per-tile bilinear blend in `ground.ts`, which the new,
  stronger contrast exposes. Keep the tile-centre colours as they are, but make the
  boundaries read as soft, organic clay edges: for example blend over a wider kernel,
  warp the sample position with low-frequency noise, or use the continuous fields the
  fixture already defines (`islandField`, `inBlob`). Show the fix at the full view by
  day and by night, and keep the scripted tile-centre check passing.

Minor (optional): the rock field reads violet at night; a greyer stone would sit better.

## Gate 2 re-review (Claude Code, 2026-11-30)

Result: PASS. Status ACCEPTED. The terrain boundaries now follow the fixture's
continuous fields; at native size the moss patch and the western beach read as soft,
organic edges by day and by night, with no tile staircases. Tile-centre colours are
unchanged (recorded hash check). The slice typecheck passes and the page code has no
`Math.random`. The optional violet night rock was left as is; revisit it during
integration if it still reads violet next to the residents.
