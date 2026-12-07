# Task ART-02: Component quality pass

Inserted before wave 2 of the [clay viewer plan](../../plans/clay-viewer-plan-v0.1.md) by the
owner on 2026-12-07: the art comes first. FE-05 runs beside this task; FE-04 starts after this
task merges, from the new `main`.

## Brief

```text
Task ID / title: ART-02 — Component quality pass
Spec baseline (commit SHA): ce964b60f8693883f1675b135482cb14017ac346 (main after FE-02)
Goal / non-goals:
  Goal: raise the material and form quality of every scene component so that the clay
  diorama reads as a crafted miniature at Mid and Close, and stays clear at Island. The
  owner's judgement on 2026-12-07: the look is pleasant but bland; the components
  themselves need more quality. Work inside frontend-design-v0.2 §2.1, §2.2, §3.2, §3.3
  and §4.6; read ART-00.md, ENV-01.md, CH-01.md, FE-01.md, FE-02.md (Gate 2 records
  included) and art-references.md first. INT-01 (demos/visual-demos/src/demos/viewer-int/)
  is the current look. Study captures are kept at the local tag viewer-studies-2026-11-30,
  e.g. `git show viewer-studies-2026-11-30:docs/tasks/post-p3.5/evidence/INT-01/1600x1000-zh-full-1405.webp`.
  Components, each judged at Close and Mid by day and at night, and at Island:
    1. Trees: tree_fruit (apples included), tree_round_a, tree_pine_a, tree_pine_b and
       their _map copies. Lobed crowns with secondary forms, trunk and root flare, value
       variation inside a crown, woods that do not read as one uniform blob.
    2. Rocks: rock_a, rock_b, rock_c, pebble, the rocky ground they sit on.
    3. Spring: stones, water body, rim.
    4. Cave: mound, mouth, throat depth, surrounding rocks.
    5. Ground cover: tuft, tuft_flower_w, tuft_flower_y, moss_clump; the grass, beach,
       woods and rock ground surfaces (value, pigment variation, grain, transitions).
    6. Coast: coast_shell, coast_wood, the rolled clay bank, the shoreline lip.
    7. Water: clear resin tinted by depth, shoreline lip and a readable edge line, gentle
       surface life; no fog band that hides the coast.
    8. Clay material: grain, ridge stamp, baked contact occlusion, warm muted pigments,
       light response (key, fill, rim) so forms read; night keeps landmarks findable (§2.1).
    9. Residents: material and paint quality only (clay grain, cloth versus skin response,
       contact shadow). Silhouettes, proportions, faces and node layout stay as FE-02
       built them.
  Working method: render, look, fix. Compare every change against the current main in
  side-by-side captures at the same camera and clock. Prefer form and material detail over
  more scatter; keep the budgets.
  Checkpoint (one, mandatory): after the fruit tree, one rock family and the spring are at
  the new quality, commit, write a "Checkpoint" section at the end of this card with
  before/after sheets (docs/tasks/post-p3.5/evidence/ART-02/checkpoint-*.webp, Close and
  Mid, day and night) and a short list of the techniques used, push, and stop. Continue
  only after the coordinator replies with the owner's verdict.
  Non-goals: terrain heights or any relief beyond the shoreline bank (§2.1 "No implied
  rules"; the owner decides relief later, as a spec change); prop placement rules and which
  terrain gets which props; resident shapes and faces; the DOM overlay, Watch and Debug UI;
  camera stops and the lens rules; new dependencies.
Lane / depends on: clay viewer, inserted before FE-04; FE-01, FE-02, FE-03 merged. Runs
  beside FE-05. Blender 5.2.5 is at E:\Tools\blender-5.2.5-windows-x64\blender.exe (pass
  the path, never hard-code it). Chrome for captures is at
  C:\Program Files\Google\Chrome\Application\chrome.exe; FE-01's
  frontend/tests/capture-clay.py shows the capture pattern. Dev server port 5204.
Executor: Claude Code session on Claude Fable 5.2 (owner decision, 2026-12-07).
  Gate 2: the coordinating Claude Code session, which writes no code for this task.
Allowed files / forbidden dependencies:
  tools/blender/** (the residents sculpt and face paint change only for material quality,
    each change listed in the handoff)
  frontend/public/clay/** only through the Blender scripts, with the asset record updated
  frontend/src/render3d/** except frontend/src/render3d/residents/placement.ts and
    identity.ts; public module interfaces stay compatible, or each change is listed in the
    handoff with a test
  frontend/tests/** new files; existing tests change only where an owned module's API or a
    recorded asset value changes, each change listed in the handoff
  docs/tasks/post-p3.5/evidence/ART-02/** (small webp captures; keep the total small)
  this card (Checkpoint and Handoff only)
  Forbidden (FE-05 owns): frontend/src/panels/**, frontend/src/render/**,
  frontend/src/debug/**, frontend/src/features/**, frontend/src/p3/**,
  frontend/src/controls/CameraControls.tsx,
  frontend/src/styles/{map,resident,drawer,inspection,responsive}.css. Also forbidden:
  frontend/src/watch/**, frontend/src/theme/**, frontend/src/i18n/**, frontend/src/shell/**,
  App.tsx, main.tsx, frontend/package.json and the lockfile, frontend/src/replay/**,
  generated files, backend/**, demos/**, docs/spec/**, docs/spec/open-questions.md.
  No third-party models, textures or generation services (§3.2). Public references may be
  studied, never copied.
Deliverables: rebuilt props.glb and residents.glb (if touched) with records, renderer
  material and lighting changes, before/after sheets for every component, a short technique
  note, and a performance report.
Acceptance (positive, negative, edge, determinism):
  - Before/after sheets for components 1 to 9 at Close and Mid, by day and at night, and an
    Island view, at 1600 x 1000 and 1280 x 800.
  - §2.1 legibility holds: terrain classes differ in value (report greyscale medians as
    ENV-01 did); the spring, the cave mouth and every fruit tree, empty ones included, are
    findable at Island by day and at night.
  - Apples: the reveal order and the pile slots still work (0, 2, 3 and 8 apples; pile of 1
    to 3).
  - Determinism: two Blender builds give the same SHA-256 for every GLB; the asset record
    test passes. Same tick and camera give the same frame (CV-T13).
  - Budgets (§3.3): at most 400,000 triangles at Island and each resident at most 15,000;
    report triangles, draw calls and fps at Island on the longest committed fixture with
    residents, 1600 x 1000, DPR 1, against the current main on the same machine.
  - Debug's flat view is unchanged.
Verification commands: the AGENTS.md frontend and contract commands; the double Blender
  build; the capture script at both sizes.
Open risks / deferred decisions:
  - If a quality goal needs relief, a new dependency or a spec change, stop at that item,
    report the proposal with a capture, and keep going with the rest.
  - Spec gaps: FE-05 runs at the same time, so this task does not edit
    docs/spec/open-questions.md. Record each gap under Open questions in the Handoff with
    the smallest reversible assumption; Gate 2 enters it.
```

## Handoff

## Checkpoint (2026-12-07)

Status: stopped at the mandatory checkpoint, waiting for the owner's verdict. Implementation
commit `9e9cd25`; the fruit tree, the rock family (`rock_a`, `rock_b`, `rock_c`, `pebble`) and
the spring are resculpted. The other components still have their `main` meshes; they already
show the new material and light, because those are shared.

### Sheets

Left column `main` (`ce964b6`), right column this branch, same harness page, map, clock
(14:00 and 23:00) and camera, 1600 × 1000, DPR 1. The Close and Mid sheets are native-pixel
crops; the Island sheet is at half size.

- [Fruit tree, Close, day and night](evidence/ART-02/checkpoint-tree-close-1600.webp) (an
  empty tree and a tree with 8 apples)
- [Rock family, Close, day and night](evidence/ART-02/checkpoint-rocks-close-1600.webp)
- [Spring, Close, day and night](evidence/ART-02/checkpoint-spring-close-1600.webp)
- [All three at Mid, day and night](evidence/ART-02/checkpoint-mid-1600.webp)
- [Island, day and night](evidence/ART-02/checkpoint-island-1600.webp) (the 64 × 64 map of
  `frontend/tests/fixtures/display-v2/dialogue.json`; supporting view, not asked for here)

The Close and Mid sheets use a small study map defined in the harness, so that every
component sits inside one Close frame. Reproduce with the dev server on port 5204 and
`python frontend/tests/art/capture.py --chrome <chrome> --out docs/tasks/post-p3.5/evidence/ART-02`.

### Techniques

Material and light (renderer, all components):

- Thumb prints at miniature scale. The stamp is a tileable 512 px height field with print
  ridges (a flow and one whorl, only where the clay was "handled"), pores, broad pressing
  dents and a kneaded pigment channel. It is sampled in world space on three planes at two
  scales, the broad one turned so the repeats never line up. On `main` the stamp was finer
  than a pixel and did not show.
- A glaze channel: the vertex attribute `_glaze` lowers roughness, removes the stamp and
  adds a sky reflection. The spring water and the apples use it.
- Light rig: cool sky fill under a warm key, a rim light from behind the scene, and
  grazing scatter that follows the daylight. Night is grey-blue moonlight; rocks no longer
  turn violet (ENV-01's open remark).
- The shadow map covers only what the camera shows and moves by whole texels, so Close and
  Mid get sharp contact shadows instead of 21 texels per tile.

Sculpting (Blender, `tools/blender/props/clay.py` and `sculpt.py`):

- Forms are built from rolled pellets with thumb flats (soft pressed planes), uneven rolling
  and a floor to sit on. Faces buried inside a neighbour are removed, which pays for the
  extra forms.
- Occlusion is baked at two reaches (seams between pieces, then undersides) and includes the
  ground, so every piece darkens at its foot.
- Pigment is painted per vertex from position and facing: sunlit crown tops yellower and
  the heart of the crown a cool olive, two greys folded in layers on stone, moss where
  rain would sit, a damp dark foot.
- Fruit tree: five main lobes with thirty smaller puffs pressed over them, a trunk with
  root toes and tool-scored bark, three limbs under the crown, leaf pairs at the outline.
  Apples have a blush, a stem, a leaf and a light glaze. The reveal order and the eight
  slots are unchanged.
- Rocks: each specimen is two or three lumps pressed together with a leaning companion and
  moss cushions; the pebble is a handful of three.
- Spring: a pressed bank of damp earth, pale rim stones of uneven size (a few stacked),
  a glazed water sheet tinted by depth around an off-centre source, rolled ripple rings,
  two lily pads and a clump of reeds.

### Measurements and checks

- Island on the 64 × 64 fixture map, no residents: 423,222 triangles on `main`, 353,565
  now, 43 draw calls both. Whole-island detail at Mid: 3.73 million on `main`, 2.89 million
  now. `props.glb`: 51,508 triangles before, 47,673 now. No fps comparison yet; one headed
  spot check at Mid gave about 96 fps against 108 on `main`.
- Two `tools/blender/build.py` runs gave the same SHA-256 for both GLBs (`props.glb`
  `ac85de16…60fe`); `residents.glb` is unchanged (`b49d7e26…2280`).
- `pnpm --dir frontend lint`, `typecheck`, `build` and `test` pass (140 of 140). The
  contract commands, the 1280 × 800 captures, the apple and pile cases and the greyscale
  medians are not run yet; they belong to the final handoff.

### Not done, and known issues

- Components 1 (other trees), 4, 5, 6, 7 and 9 are untouched, and so are the tile-shaped
  terrain edges and the stepped coast visible on the Island sheet.
- The new spring and rocks are less bold than the old ones at Island on the large map; the
  pale rim and the rock field still show, but they need a second look with the ground work.
- The fruit tree and its apples have no island-distance copy yet. Detail meshes are drawn
  for the whole island at Mid and Close, as on `main`; I plan view-limited instances and a
  middle level before raising the woods trees.
- The pressing dents on the ground are faded at Island so they do not read as relief. They
  are still faintly visible there.

### Questions for the owner

1. Is this the right level and kind of detail (pressed puffs, thumb prints, moss cushions)
   to carry over to the woods trees, cave, ground cover and coast?
2. Are the thumb-print ridges on the ground the right strength at Close, or should the
   ground stay calmer than the props?
3. The spring now has reeds and lily pads. They are decoration inside the landmark. If they
   could be read as a resource, I will remove them.
