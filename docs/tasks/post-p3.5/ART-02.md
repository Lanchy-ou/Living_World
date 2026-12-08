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

Status: `READY_FOR_REVIEW`. All nine components were taken through render, look, fix against
`main` at the same camera and clock. The owner approved the checkpoint on 2026-12-07. The
coordinator's verdict (owner: "continue as you advise") kept the direction, the fruit tree's
trunk, roots and apples and the spring as built, and asked for five changes. They are done
and listed under Checkpoint verdict below; the acceptance list was run again afterwards.
Gate 2 then asked for three look changes (owner: "rework as you advise"); they are done and
listed under Gate 2 rework.

### Checkpoint verdict

| Change asked | What was done |
| --- | --- |
| 1. Thumb prints too strong; the ground much calmer than the props | The ground sheet takes no print ridges and no pressing dents: only faint pores and the marks of its own tools (combed grass, scored rock plates, since replaced by cracks in the Gate 2 rework, the seam between clays). Its pigment drift is about a third of before. On props the ridges are less than half as high, cover about a fifth of the surface in place of about a third, and fade out below the Close stop (`look.prints`). |
| 2. Moss as stuck-on dots | The pressed cushions on rocks and on the cave are gone. Moss is painted with the occlusion bake: it grows where the short-reach occlusion finds a seam or hollow and in ragged noise patches on top faces, darker in the seams, and blends into the stone. The spring is unchanged. |
| 3. Fruit tree crown as bubble wrap; leaf pairs as horns | The crown is five large rolled lobes (was five hidden lobes under 30 puffs of similar size) with ten small puffs: seven along the outline the map camera sees edge-on and three in the front creases. One leaf paint covers the whole crown and the baked occlusion is 0.8 of full, so values change smoothly. The leaf pairs lie flat on the crown. Trunk, roots and apples are as at the checkpoint. The woodland broadleaf follows the same rule (a cap, three lobes, six puffs in the creases). |
| 4. Island barely changed; stepped coast | The coast and every cover edge are smooth hand-cut contours at Island (terrain field, ground tessellation and bank, see What changed), inside the flat-top rule: tile centres keep their height. The Island sheet shows it against `main`. |
| 5. Island boldness of the spring and the rock fields; the fruit tree's island copy | The island-distance copy of the spring has one saturated turquoise pool with a lower glaze, so it does not mirror the sky into a pale disc. Rocks are a cool slate, darker than the rocky ground, whose pigment is cooler too. `tree_fruit_map` is the fruit tree's island copy. |

### Gate 2 rework (round 2)

Gate 2 on `78f0486` passed everything except three look items (§2.1 rounded natural forms,
and "No implied rules": nothing may suggest construction). The work is on top of the
coordinator's merge of `main` (`78f0486`), in `9454252` and `57d9872`.

| Change asked | What was done |
| --- | --- |
| 1. Rocky ground reads as laid paving | The joint network is gone. The rock mark of the ground stamp is now a few long hairline cracks that open and close along their length, plus short ones in places, with no closed cells and no even-width seams. Under them the rock clay carries scattered grit (the pore channel at a second, turned scale, in tone and in relief) and a slow drift of value. Rock keeps its value step from grass: 23.6 apart by day at Island (21.1 before, 13.7 on `main`). |
| 2. The cave reads as a built stone hut | The arch of nine voussoirs and the keystone are removed, with the boulder skin that read as coursed masonry. The cave is one soft mound of pale kneaded clay that folds smoothly into a deep round mouth, dark to the back, with a damp foot, painted moss on its top and seven boulders of different sizes heaped against its shoulders and foot, three loose stones and four blades of grass. The mouth stays findable at Island by day and at night (Island sheet). |
| 3. The sea's blotches read as camouflage | The swell is broader and much fainter: its three drifting layers repeat over 27, 19 and 61 tiles (were 9.7, 6.1 and 37), its effect on value is 4 % (was 13 %), and the sheen is a thin, even gloss at well under half its former strength. The depth gradient, the meniscus line, the step with the tick and the night look are as before. |

Only the sheets named by Gate 2 were captured again: 2 rocks, 4 cave, 7 water, Island and
Island in greyscale. The other sheets are from the round before, so the sea, the cave and
the rocky ground in their backgrounds are the earlier ones. `legibility.py`, the frontend
commands and the type regeneration were run again; the numbers below are from this round.

One finding of this round is about the machine, not the branch. On the NVIDIA adapter a
still scene is not perfectly stable: about one frame in ten differs from the usual one in
4 to 80 pixels by one colour level, on `main` and on this branch alike (400 consecutive
frames read from the WebGL buffer at each stop). On the Intel adapter all 400 frames are
identical at every stop for both. See Determinism and the follow-ups.

### What changed

**Models (`tools/blender/props/`, `frontend/public/clay/props.glb`).** Every prop is now
built from the clay kit in `props/clay.py` (pressed pellets, rolled coils, per-vertex paint,
two-reach occlusion with a ground plane).

1. Trees: the fruit tree (five large lobes, small puffs along the outline, leaf pairs
   pressed flat), a broadleaf of a cap over three lobes with puffs in the creases
   (`tree_round_a`), a conifer of five scalloped skirts (`tree_pine_a`) and a cypress of
   upswept scales (`tree_pine_b`). Trunks have root toes and scored bark. The three woodland
   species use three green families, all darker and cooler than the orchard green.
2. Rocks: boulders of pressed stones with folded slate greys, damp feet, and moss grown
   in the seams and on top faces. Rocky ground is cracked clay with scattered grit, drawn in
   the ground material.
3. Spring (checkpoint): an earth bank, pale rim stones, a glazed pool tinted by depth.
4. Cave: a soft mound of pale clay that folds into a deep round mouth, with boulders heaped
   against its shoulders, loose stones, moss painted on its top and a few blades of grass.
5. Ground cover: tufts of bent blades, flowers with cupped two-tone petals and a bud, moss
   cushions with pale tips. Grass, beach, woods floor, rock and moss each have their own
   marks in the ground material.
6. Coast: a ribbed fan shell with growth bands and a smaller second shell, a grained fork
   of driftwood with pale broken ends. The bank is a rolled shoulder with a smooth outline.
7. Water: poured resin, clear over the sand at the bank, teal over the slope and a deeper
   blue offshore, with a pale meniscus line at the shore and a faint, broad swell.
8. Clay material and light: a 512 px stamp (prints, pores, pressing dents, kneaded pigment)
   sampled in world space at two scales (props show the prints near Close only; the ground
   takes pores alone), a `_glaze` attribute for wet surfaces, a cool sky
   and fill against a warm key, a rim light, shadows fitted to the view, grey-blue moonlight.
9. Residents: a figure material whose grain is fixed to the figure, and the new light. The
   resident GLB and its script are untouched (see Deviations).

**Renderer (`frontend/src/render3d/`).**

- `field.ts`: covers blend through a broad 4 x 4 kernel with per-tile corrections and a slow
  drift, so coasts and cover edges are hand-cut contours in place of tile steps. A tile
  centre still has its own cover, level ground on land and the full bed in the sea.
- `surface.ts`: the ground sheet is tessellated by need (one fan for a tile of one clay,
  4 x 4 cells elsewhere, 8 x 8 where the waterline crosses) without T-junctions, and carries
  cover weights. The water has a depth and offshore-distance field.
- `material.ts`: `clayMaterial`, `groundMaterial` (inlaid covers with a narrow seam and a
  shallow groove) and `figureMaterial` share one set of look uniforms.
- `props.ts`: three asset levels (sculpt, `_mid`, `_map`) and, below Island, only the scatter
  that the frame can show.
- `stage.ts`: the light rig, the view-fitted shadow map, and the calls above.

**Tools and tests.** `frontend/tests/art/` holds a dev-only capture page (`index.html`,
`harness.js`), `capture.py` (before/after sheets against `main`), `legibility.py` (greyscale
medians) and `perf.py`. New tests: `art-ground.test.mjs`, `art-props.test.mjs`.

### Technique note

- Form before scatter: each piece is a few rolled balls with thumb flats (`press`), uneven
  rolling (`lump`) and a ground contact (`floor`), then smaller pieces pressed onto the
  first by ray casting. Faces buried in a neighbour are dropped before export.
- Paint is per vertex and procedural: kneaded two-tone pigment, height and facing gradients,
  tool scores. Occlusion is baked at two reaches so seams and undersides both darken.
- The ground is one sheet of inlaid clays: smooth cover weights from the terrain field are
  nudged by slow noise and sharpened to a seam about two pixels wide at every distance.
- Detail that would shimmer far away fades with zoom (print ridges, pressing dents, pigment
  drift, the finer water sheen), so Island stays calm and legible. The ground carries no
  relief of its own beyond its tool marks.
- Moss is not a piece but a paint pass in the occlusion bake: pieces marked as taking moss
  get it where rays find a seam and in noise patches on top faces.
- Distance levels are Decimate copies made after the pigment bake, so they keep the paint.

### Evidence

Sheets are in [evidence/ART-02](evidence/ART-02/). Each has a before column (`main` at
`ce964b6`, same page, map, clock and camera) and an after column, at 1600 x 1000 (`-1600`)
and 1280 x 800 (`-1280`).

| Component | Sheet (rows: Close day, Close night, Mid day, Mid night) |
| --- | --- |
| 1 Trees | [1-trees-1600](evidence/ART-02/1-trees-1600.webp), [1280](evidence/ART-02/1-trees-1280.webp) |
| 2 Rocks and rocky ground | [2-rocks-1600](evidence/ART-02/2-rocks-1600.webp), [1280](evidence/ART-02/2-rocks-1280.webp) |
| 3 Spring | [3-spring-1600](evidence/ART-02/3-spring-1600.webp), [1280](evidence/ART-02/3-spring-1280.webp) |
| 4 Cave | [4-cave-1600](evidence/ART-02/4-cave-1600.webp), [1280](evidence/ART-02/4-cave-1280.webp) |
| 5 Ground cover and surfaces | [5-ground-cover-1600](evidence/ART-02/5-ground-cover-1600.webp), [1280](evidence/ART-02/5-ground-cover-1280.webp) |
| 6 Coast | [6-coast-1600](evidence/ART-02/6-coast-1600.webp), [1280](evidence/ART-02/6-coast-1280.webp) |
| 7 Water | [7-water-1600](evidence/ART-02/7-water-1600.webp), [1280](evidence/ART-02/7-water-1280.webp) |
| 8 Clay material and light | [8-clay-and-light-1600](evidence/ART-02/8-clay-and-light-1600.webp), [1280](evidence/ART-02/8-clay-and-light-1280.webp) |
| 9 Residents (plus a paint row) | [9-residents-1600](evidence/ART-02/9-residents-1600.webp), [1280](evidence/ART-02/9-residents-1280.webp) |
| Island: day, dusk, night, with residents | [island-1600](evidence/ART-02/island-1600.webp), [1280](evidence/ART-02/island-1280.webp) |
| Island in greyscale (after) | [island-grey-1600](evidence/ART-02/island-grey-1600.webp), [1280](evidence/ART-02/island-grey-1280.webp) |
| Stock 0, 2, 3 and 8 | [stock-1600](evidence/ART-02/stock-1600.webp), [1280](evidence/ART-02/stock-1280.webp) |
| Piles of 1, 2 and 3 | [piles-1600](evidence/ART-02/piles-1600.webp), [1280](evidence/ART-02/piles-1280.webp) |

Components 1 to 8 use the built-in `gallery` and `study` maps of the capture page, which
show every scatter kind near one camera. Island uses the 64 x 64 `dialogue.json` fixture.
The `checkpoint-*` sheets are the state at the checkpoint and are kept for the record.

### Acceptance results

**Legibility (§2.1).** Median greyscale at interior tile centres, objects and shadows
included, in the Island view of `dialogue.json`:

| Size, time | Version | woods | sea | moss | rock | grass | beach |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1600 x 1000, day | `main` | 88.1 | 79.0 | 131.1 | 171.3 | 185.0 | 219.0 |
| 1600 x 1000, day | this branch | 72.3 | 84.0 | 114.2 | 159.2 | 182.8 | 216.6 |
| 1600 x 1000, night | `main` | 35.8 | 35.0 | 57.9 | 85.1 | 98.0 | 146.4 |
| 1600 x 1000, night | this branch | 25.2 | 32.0 | 45.1 | 74.9 | 94.9 | 141.7 |
| 1280 x 800, day | `main` | 89.7 | 79.0 | 135.0 | 171.0 | 185.0 | 219.0 |
| 1280 x 800, day | this branch | 75.2 | 84.0 | 116.3 | 157.6 | 182.8 | 216.4 |
| 1280 x 800, night | `main` | 35.6 | 34.9 | 58.4 | 84.8 | 98.0 | 146.2 |
| 1280 x 800, night | this branch | 25.7 | 32.0 | 46.2 | 72.2 | 94.9 | 141.6 |

Woods are now the darkest class and the sea the second; the other four keep the order of
`main`. The closest pair is woods and sea: 11.7 apart by day at 1600 x 1000 (9.1 on `main`)
and 8.8 at 1280 x 800 (10.7 on `main`); at night 6.8 and 6.3 (0.8 and 0.7 on `main`). They
never read as each other, because the sea is flat and blue and the woods are textured
crowns. Rock and grass are 23.6 apart by day (13.7 on `main`); on the small `gallery` map
19.8 (10.9 on `main`). The spring, the cave mouth and every fruit tree, the empty one
included (stock 0 is the tree left of centre in the Island sheet), are findable at Island by
day and at night: the spring is a saturated turquoise pool in a pale ring, the cave a dark
mouth in a pale mound, the fruit trees the only yellow-green crowns.

**Apples and piles.** The stock sheet shows 0, 2, 3 and 8 apples; the pile sheet 1, 2 and
3. CV-T03 passes unchanged. The apples on the tree now share the mesh of the pile apple.

**Determinism.** Two runs of `tools/blender/build.py` gave the same hashes:
`props.glb` `e0a61606f0e85d1336464db62ae01b90b8d4995d1c55760dcca6de1c9afcef42` (46,541
triangles, 1,336,536 bytes; `main` 51,508 triangles, 1,201,808 bytes) and `residents.glb`
`b49d7e26f7b69475af828589cb4cd28bdfc44006d946420bce02a3e914c42280` (unchanged). The asset
record tests pass. The water moves only with the tick, and no input of the frame depends on
wall time. On the Intel adapter, fresh page loads of the same tick and camera gave identical
pixels at Island, Mid and Close (three loads each), and 400 consecutive frames of one still
page were identical at each stop. On the NVIDIA adapter the same reading finds several frame
states that differ in 4 to 80 pixels by one colour level, for `main` (Island and Close) and
for this branch (all three stops), so an exact comparison there fails now and then
whichever version is drawn.

**Budgets (§3.3).** `perf.py`, headed Chrome, 1600 x 1000, DPR 1, 165 Hz display (frame
rate is capped by the display). Triangles are the renderer's own count and include the
shadow pass. Residents are the three figures of each fixture, drawn by the capture page.
The machine has two adapters; the table is the Intel Iris Xe (`--chrome-arg=--force_low_power_gpu`).

| View | Version | Triangles | Draw calls | fps (Iris Xe) |
| --- | --- | --- | --- | --- |
| Island, `dialogue.json` (64 x 64, 3 residents) | `main` | 462,030 | 53 | 165.0 |
| Island, `dialogue.json` | this branch | 223,710 | 53 | 164.4 |
| Island, `replay.json` (12 x 6, 7 frames, 3 residents) | `main` | 65,472 | 21 | 165.2 |
| Island, `replay.json` | this branch | 48,169 | 21 | 165.2 |
| Mid, `dialogue.json` | `main` | 3,755,313 | 25 | 111.0 |
| Mid, `dialogue.json` | this branch | 239,531 | 23 | 150.7 |
| Close in the woods, `dialogue.json` | `main` | 3,725,965 | 22 | 94.0 |
| Close in the woods, `dialogue.json` | this branch | 273,985 | 18 | 123.0 |

The table is one run of the Gate 2 rework round, with other sessions at work on the
machine; the round before read 157.4 at Mid and 137.2 at Close for this branch (113.1 and
99.2 for `main`). `main` is over the 400,000 budget at Island on this map; this branch is
under it with residents. On the NVIDIA RTX 3070, which Chrome now picks by default on this
machine (the runs of the first handoff were on the Intel adapter), every row of both
versions ran at the 165 Hz cap in the round before; that run and the production-build run
were not repeated in this round. Each resident stays at most 14,200 triangles (GLB
unchanged). In the production build the bundled replay ran at 164.8 fps with at most
14,190 triangles at 16 ticks per second (round before).

**Debug's flat view.** Unchanged. No file under `frontend/src` outside `render3d/` changed.
`python frontend/tests/capture-clay.py --production` compares Debug pixel by pixel with the
FE-01 references. It passed at the first handoff. Chrome on this machine now uses the
NVIDIA adapter by default, which antialiases page text and shadows
differently from the adapter the references were made on, and the script then fails at the
first Debug frame, also for the commit that passed before (`93e0fde`, re-run to check).
Two checks stand in for it:

- The same comparison and the Watch checks of `capture-clay.py`, run through its own
  functions with Chrome asked for the Intel adapter (`--force_low_power_gpu`): Debug is
  pixel-equal to the FE-01 references at both sizes, and the Watch checks pass.
- On the NVIDIA adapter, Debug built from `main` and Debug built from this branch, captured
  back to back: 0 differing pixels at both sizes in the map, resident and events states.

I did not change `capture-clay.py` (an existing test outside this task) and did not commit
the FE-01 sheets it rewrites.

### Interface changes

Existing tests are unchanged. Each change below has a test.

| Module | Change | Test |
| --- | --- | --- |
| `field.ts` | `sample()` also returns `cover` (shares in the order of the new export `covers`). New exports `coverPigments` and `bank`. At a tile centre `sea` is at most 0.3 on land and at least 0.7 in the sea (was exactly 0 and 1); `y`, `symbol` and `rgb` at centres are as before. Rock and cave pigment `#94898b` became `#938e95`. | `art-ground.test.mjs`, CV-T02 |
| `surface.ts` | `buildGround` returns an indexed sheet of mixed cell sizes with `coverA` and `coverB` attributes and no `uv`. `buildWater(field, look)` needs the look uniforms of the clay material (was `buildWater(field)`); its texture has two channels. | `art-ground.test.mjs`, `art-props.test.mjs` |
| `material.ts` | `clayMaterial()` has the same signature; it now exposes `userData.look`. New exports `groundMaterial(clay, pigments)`, `figureMaterial(clay)` and the type `Look` (`stamp`, `sky`, `graze`, `dents`, `prints`). | `art-props.test.mjs` |
| `props.ts` | New `setView(rig)`; `setDistance(island)` is kept. Assets may have `_mid` copies; a missing copy falls back to the sculpt. | `art-props.test.mjs`, the existing scatter test |
| `stage.ts` | The stage object also exposes `clay`, for `figureMaterial(stage.clay)`. | covered by the capture page |

For FE-04: give resident meshes `figureMaterial(stage.clay)` (the neutral shirt takes a
clone with its accent colour), leave the face decal's own material, and set `castShadow`.
The capture page shows the wiring in `harness.js`.

### Commands and results

| Command | Result |
| --- | --- |
| `pnpm --dir frontend lint` | exit 0, 5 warnings in generated files, as on `main` |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0 |
| `pnpm --dir frontend run test:schema` | exit 0, 17 + 3 checks |
| `pnpm --dir frontend run test` | exit 0, 159 of 159 after the merge of `main` (5 of them new in this task) |
| `uv run --directory backend --locked python ../scripts/gen_types.py`, `gen_p3_inspection_types.py`, `gen_v2_inspection_types.py`, then `git diff --exit-code` | all exit 0, no diff |
| `python tools/blender/build.py --blender <Blender 5.2.5>` twice | exit 0, same hashes |
| `python frontend/tests/art/capture.py --chrome <chrome> --out docs/tasks/post-p3.5/evidence/ART-02` | exit 0, both sizes, no console errors; in the Gate 2 rework round with `--only 2-rocks 4-cave 7-water island` |
| `python frontend/tests/art/legibility.py --chrome <chrome> --grey <evidence folder>` | exit 0 |
| `python frontend/tests/art/perf.py --chrome <chrome>`, and again with `--chrome-arg=--force_low_power_gpu` | exit 0 (Gate 2 rework round: the Intel run only) |
| `python frontend/tests/capture-clay.py --chrome <chrome> --production` | exit 0 at the first handoff; exit 1 now on the NVIDIA adapter, for this branch and for the earlier passing commit alike; passes with the Intel adapter (see Debug's flat view). Not run again in the Gate 2 rework round: Gate 2 accepted the adapter difference, and no file outside `render3d/` changed |
| Backend checks (`ruff`, `mypy`, `lint-imports`, `pytest`) | `NOT_RUN`: no backend file changed, and the brief excludes backend pytest while FE-05 shares the machine |

The capture scripts need the dev server:
`pnpm --dir frontend exec vite --host 127.0.0.1 --port 5204 --strictPort`.

### Deviations

1. Component 9 changes no resident paint. The figures gain a material with grain fixed to
   the figure and the new light; `residents.glb` and `tools/blender/residents/` are
   untouched. A separate response for cloth and skin needs a per-vertex attribute from the
   resident script, which I judged too close to the signed CH-01 figures for this task.
2. The Watch stage does not draw residents yet (FE-04). Component 9 and the "with
   residents" measurements use the capture page, which places the figures itself.
3. The bank profile and the sea share at tile centres changed (table above). This stays
   inside "the shoreline bank"; heights elsewhere are unchanged.
4. Below Island the props draw only what the frame can show, and Mid uses `_mid` copies.
   This is a renderer change the card did not name; it is what brings Mid from 3.76 million
   triangles to about 0.24 million.
5. The checkpoint capture plan moved to `frontend/tests/art/checkpoint.json`; `sheets.json`
   is the final plan.
6. Evidence is 2.3 MB in 31 files.
7. `capture-clay.py --production` no longer passes on this machine's default adapter; the
   cause is the machine, not the branch (see Debug's flat view). Gate 2 on another machine,
   or with the Intel adapter, should see it pass.
8. The sheets and the greyscale medians were captured on the NVIDIA adapter (before and
   after columns alike); the frame rates in the table and the frame-identity result on the
   Intel one.
9. In the Gate 2 rework round only sheets 2, 4, 7, Island and Island in greyscale were
   captured again, as asked. The other sheets show the earlier sea, cave and rocky ground
   behind their subjects.
10. `perf.py` now brings the page to the front before each reading. On this shared desktop
    the Chrome window was hidden during two runs and the page then drew once a second.

### Open questions

1. The three checkpoint questions are answered by the verdict: the detail level stands with
   the five changes above, the ground takes no thumb prints, and the reeds and lily pads
   stay. Still my assumption: the five blades of grass on the cave are decoration of the
   same kind.
2. "Visible only at Close" for prints is implemented as a fade between 75 and 120 px per
   tile (Mid is 53 to 67, Close 123 to 154 at the two sizes). The spec has no number for it.
3. The conifer and the cypress keep their checkpoint-level forms (skirts and scales, no
   puffs); the verdict named the fruit tree crown, and I applied it to the broadleaf only.
4. The spec gives a triangle budget for Island only. Assumption: Mid and Close should stay in
   the same range; measured views are at or below 275,000.
5. The spec does not say whether water may move between ticks. Assumption: no, so that the
   same tick and camera give the same frame (CV-T13).
6. Closed by Gate 2: the scored plates of the rocky ground read as paving and are replaced
   by cracked clay with grit (Gate 2 rework, item 1).
7. `props.glb` grew by 0.13 MB (level copies and the glaze attribute). The spec has no
   transfer budget for assets.

Follow-ups outside this task (not changed here): on `dialogue.json` the placement hash
yields no `tuft_flower_w`; a coast prop can sit half over the bank; both belong to the
placement rules. `frontend/tests/capture-clay.py` compares frames exactly; on an NVIDIA
adapter a still Watch frame can differ from the next in a few pixels by one colour level
(`main` included), so its exact checks can fail there at random. A tolerance of one level
on a few pixels, or a pinned adapter, would make it stable; that script belongs to FE-01.

### Required fields

1. `base_commit` / `result_commit` = `ce964b60f8693883f1675b135482cb14017ac346` / `57d9872bfdb37b98d96863c8261b3c43ceda6aa2` (implementation and evidence of the Gate 2 rework, on top of the merge of `main` at `78f0486`; the following commit records this handoff). Earlier handoffs: `93e0fde` / `f6672b9` (first) and `cb3b56b` / `1084c5a` (checkpoint verdict).
2. `status` = `READY_FOR_REVIEW`.
3. `scope_changed` = no. The renderer changes in Deviations 3 and 4 stay inside the allowed files.
4. `human_interventions` = 4: the session was restarted once to switch the model (owner request), the owner approved the mandatory checkpoint, the coordinator relayed the owner's verdict with five changes, and the owner approved the Gate 2 rework.
5. `rework_rounds` = 2: the checkpoint verdict's five changes, made after the first handoff at `f6672b9`; then the three look changes of Gate 2 (`CHANGES_REQUESTED` on `78f0486`).
6. `verification` = the table under Commands and results; `NOT_RUN`: backend checks, and in the Gate 2 rework round `capture-clay.py`, the NVIDIA frame-rate run and the production-build run. `capture-clay.py` passes only with the Intel adapter on this machine.
7. `open_questions` = the seven items above (item 6 closed by Gate 2), none blocking.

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

## Gate 2 review (Claude Code, 2026-12-08)

Result: PASS after one Gate 2 rework round. Reviewed the implementation through `9454252`,
the sheets `57d9872` and the handoff `ffa3293`, against the card, frontend-design-v0.2 §2,
§3.2, §3.3 and §4.6, and the owner's checkpoint verdict.

- Round 1 (`1084c5a`, after `main` was merged as `78f0486`): the checkpoint verdict's five
  changes were done. CHANGES_REQUESTED on three look items under §2.1 and "No implied
  rules": rocky ground read as laid paving, the cave's voussoir arch and keystone read as a
  built doorway, and the sea's blotches read as camouflage at Mid. The owner approved the
  rework.
- Round 2: the rocky ground is cracked clay with grit, the cave is a soft mound with heaped
  boulders and a dark mouth, and the sea is a calm depth gradient with the shore line kept.
  Island findability of the spring, the cave mouth and the fruit trees holds by day and at
  night.
- Scope: only allowed files changed; `residents.glb` and its script are untouched; Debug's
  flat view is unchanged. The `capture-clay.py` pixel comparison differs only on this
  machine's NVIDIA adapter, for `main` too; it passes on the Intel adapter. Accepted as a
  machine difference.
- Budgets: Island on the 64 x 64 fixture with residents is about 224,000 triangles
  (`main` 462,000, over budget); Mid and Close are far below `main`.
- Independent checks on `ffa3293`: frontend lint (0 errors, the five existing warnings in
  generated files), typecheck, build, schema smoke, tests 159 of 159, type regeneration
  clean; two Blender builds give the committed hashes (`props.glb` `e0a61606…ef42`,
  `residents.glb` `b49d7e26…2280`).
- Open questions entered as OQ-ART-02-1 in `docs/spec/open-questions.md`. Open question 6
  (scored plates) is resolved by the rework; open question 3 (conifer forms) needs no
  decision.

Carried to FE-04: give resident meshes `figureMaterial(stage.clay)` (the neutral shirt
takes a clone with its accent colour), keep the face decal's own material, and set
`castShadow`; `harness.js` shows the wiring.

Status ACCEPTED for a pull request to `main`.
