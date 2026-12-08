# Task ART-04: Asset library — structures and starter-verb poses

Second Tier A task of the [asset library plan](../../plans/asset-library-plan-v0.1.md)
(accepted by the owner on 2026-12-08). It adds the three starter-v1 structures with their
states to the library built by ART-03, and posed residents for the starter verbs that the
present poses cannot show.

## Brief

```text
Task ID / title: ART-04 — Asset library: structures and starter-verb poses
Spec baseline (commit SHA): 886950f (main after ART-03, ACC-01 and CH-03)
Executor: Claude Code session on Claude Fable 5.2 (look work, plan §6.5).
Goal / non-goals:
  Goal: clay specimens of the campfire, the shelter site and the shelter in every state
  the recorded world can show, and every named resident and the neutral figure in five
  verb poses, reviewed in the ART-03 gallery. Sources: asset-library-plan-v0.1 §2–§4;
  starter-content-v0.1 §2.1 (`fire_state` words), §2.2 (verbs), §5.4 (the campfire,
  shelter_site and shelter archetypes), §5.5 (verb rules), §5.6 (fire and shelter
  rules), §5.9 (what each item is for); frontend-design-v0.2 §2.1, §3.2, §3.3;
  tools/blender/README.md, tools/blender/library/ and tools/blender/residents/README.md
  (scene contract); ART-03's and CH-03's handoffs.
  1. Structures, in the library family and `library.glb`, one catalogue row per state:
     - campfire: burning, embers and out — the three `fire_state` words (more than 3
       fuel ticks, 1 to 3, 0). An out fire exists only while its spill is blocked, so it
       reads as a cold hearth, not as ash on bare ground. Each state also with one
       unfired pot standing in it (capacity is one pot). Flames are static clay shapes:
       no animation, no particles, no emissive light that would change the stage light.
     - shelter_site: marked and empty; holding materials (branches, grass, cord in the
       site, not yet built); worked; nearly done. The site's look depends only on what
       the recorded data can carry (contents and `work_done` of `work_required` 24).
       Propose the work bands for the stages and write them as an open question.
     - shelter: built, empty; and in the gallery with one and with three residents lying
       in it (existing lying pose, CH-03 figures), to show it holds sleepers and how many
       fit before they overlap. It does not block movement and is not opaque, so it must
       not read as a closed hut a resident disappears into.
     Budget: each structure state at most 6,000 triangles at Close, with `_mid` and
     `_map` copies as the ART-03 deposits.
  2. Poses. Five verb poses for each of `ella`, `mia`, `ryan`, `leo`, `hana` and
     `neutral`: gather (reaching down to a deposit or pile), strike (a held stone raised
     over a held or grounded item), combine (both hands together at chest height, as when
     twisting cord or binding an axe), build (both arms up at a frame height of about one
     tile) and light (crouched, one hand low and forward at a fire). `cut` with an axe
     may reuse strike if it reads; if not, add it and say so.
     - Built from the resident sculpt with joint parameters, not by hand-moving
       vertices, so every figure gets every pose from one definition. The standing
       figures must not change: `residents.glb` keeps its SHA-256 and `unchanged.py`
       reports 0 changed nodes.
     - Output: a new `frontend/public/clay/poses.glb` with `poses.record.json` (SHA-256,
       triangles, licence) from a new family or a new build step, registered like the
       others. Node contract per posed figure, documented in the residents README:
       `<id>-<verb>` root, its clay body, face decal sharing the figure's atlas, the head
       anchor, and the hand anchors the verb needs (the held item's hand, and the
       canteen and apple hands where they stay visible). Soles or knees on Y=0, front +Z.
     - Budget: each posed figure at most 15,000 triangles with its canteen. Report the
       file size; if `poses.glb` would exceed 8 MB, stop and report before going on.
  3. Gallery. Extend `frontend/specimens.html` with the structures (all states, day and
     night, the three stops, beside a resident and a fruit tree for scale) and a pose
     sheet: each figure in each pose holding the matching library item (stone and flint
     for strike, cord or axe parts for combine, a branch for build, a branch at the fire
     for light, nothing for gather beside a deposit). A held item must not cross the
     body or the face.
  4. Library is not scene (plan §2.1). Watch never loads `library.glb` or `poses.glb`;
     extend the ART-03 test so no module outside `specimens/` references either file.
  Non-goals: any change to the Watch scene, to `props.glb` or `residents.glb`; display
  envelope or replay changes (DE-04, FE-06); new residents; animation between poses;
  Tier C studies.
Lane / depends on: asset library, Tier A, after ART-03 (merged).
Allowed files / forbidden dependencies:
  - tools/blender/library/** and tools/blender/README.md.
  - tools/blender/residents/** only to make the sculpt posable and to document the pose
    contract; the standing build must stay byte-identical. A new tools/blender/poses/**
    family if the build is kept separate.
  - tools/blender/build.py only if a new family is not found by itself.
  - frontend/public/clay/library.glb, library.record.json, poses.glb and
    poses.record.json (built by the scripts only).
  - frontend/specimens.html, frontend/src/specimens/**.
  - frontend/tests/asset-record.test.mjs (extend for poses.glb), frontend/tests/library*
    .test.mjs, new frontend/tests/poses*.test.mjs and capture scripts.
  - docs/tasks/post-p3.5/ART-04.md, docs/tasks/post-p3.5/evidence/ART-04/**.
  - Read-only: everything else, including frontend/src/render3d/**, vite.config.ts,
    residents.glb and props.glb.
  - No new dependencies. No third-party models, textures or generation services.
  - Do not edit docs/spec/, docs/adr/, docs/product/ or docs/spec/open-questions.md;
    write spec gaps as open questions in the handoff.
Deliverables: structures in the library and catalogue; poses.glb and its record; the
  gallery sheets; tests; evidence (webp); the handoff.
Acceptance (positive, negative, edge, determinism):
  - Positive: every structure state has its catalogue row and gallery view and is named
    by a reviewer from the Mid sheet without labels (burning, embers and out are told
    apart, also at night and in greyscale); every pose is named from a Mid sheet of one
    figure without labels.
  - Negative: Watch and Debug are unchanged (their tests pass untouched); residents.glb
    and props.glb keep their SHA-256; the production build has no specimen page and
    fetches neither library file.
  - Edge: a pot in each fire state; three sleepers in a shelter; the shortest figure
    (neutral) and the tallest (Ryan) reach the build frame and the ground in gather;
    Hana's bun and Leo's tuft stay clear of raised arms.
  - Determinism: two builds give the committed SHA-256 for every GLB.
Verification commands: AGENTS.md frontend and contract commands; two Blender builds and
  their SHA-256; unchanged.py on residents.glb; the gallery captures.
Open risks / deferred decisions:
  - Fire light: a burning fire at night may call for a warm light on the ground. The
    stage light rig is read-only here; paint the glow into the clay and write the light
    question down.
  - Shelter site bands imply how much work a look stands for; keep them few and say what
    each means in recorded terms.
```

## Working rules

- One mandatory checkpoint: when the campfire (three states), the shelter site (its
  stages) and the shelter have first sheets, and Ella has first builds of the five poses,
  stop and report with the gallery sheets and the poses.glb size estimate for all six
  figures. The coordinator shows them to the owner and relays the verdict before the rest.
- Blender: `E:\Tools\blender-5.2.5-windows-x64\blender.exe`. Chrome:
  `C:\Program Files\Google\Chrome\Application\chrome.exe` (`--force_low_power_gpu` selects
  the Intel Iris Xe).
- Preview port 5208 for the dev server.
- Run the frontend tests after `pnpm --dir frontend build`: one ACC-01 test reads `dist/`
  when it exists.
- Commit on `task/ART-04-structures-poses`; push; do not open a PR or merge.
- Append the Handoff with the seven required fields when done.

## Checkpoint (2026-12-08): first sheets, waiting for the owner's verdict

State at the mandatory checkpoint. This is not the Handoff; the work is not finished.

- Built: the campfire (burning, embers, out; each with an unfired pot), the shelter site
  (marked, stocked, worked, nearly done) and the shelter, in `library.glb` with catalogue
  rows; the resident sculpt is posable; Ella has the five verb poses in `poses.glb`.
- The committed `poses.glb` holds Ella only (1.77 MB, 71,204 triangles). It is a checkpoint
  build, not the deliverable.
- `residents.glb` and `props.glb` keep their SHA-256; `unchanged.py` reports 43 unchanged
  nodes and 0 changed. Two builds of every family give the same SHA-256.
- Sheets: `evidence/ART-04/` (`structure_campfire`, `structure_shelter_site`,
  `structure_shelter`, the unlabelled `structures_campfire` and `structures_shelter`, the
  greyscale fire sheets and `poses_ella`).
- Frontend lint, typecheck, build and 189 unit tests pass. Not yet done: Mia, Ryan, Leo,
  Hana and neutral in the committed pose file, the pose sheets of those figures, the
  hand-crossing check for held items, the READMEs and the Handoff.

### Size of `poses.glb` for all six figures: over the 8 MB line

A trial build of all six figures (30 posed figures, each a whole mesh of its own) is
8,511,628 bytes with 343,832 triangles. Every posed figure is within 15,000 triangles
(largest: `ella-gather`, 14,776). The card says to stop and report above 8 MB.

Proposed way down, not built yet: the head (skull, ears and hair) does not bend, and it is
more than half of a figure's triangles. One head mesh per figure, placed by each pose with a
transform, would bring the file to an estimated 4 to 5 MB. Cost: a posed figure's clay
becomes two nodes (`<id>-<verb>-clay` for the body and a shared head mesh under
`<id>-<verb>-head-clay`), and the head keeps the contact shading of the standing figure.
Ryan's curls are already shared this way.

### Questions for the owner and the coordinator

1. `poses.glb` size: share the heads (about 4 to 5 MB), or accept about 8.5 MB.
2. Shelter site work bands (proposal, in the catalogue's `when`): marked = no contents and
   `work_done` 0; stocked = contents and `work_done` 0; worked = 1 to 15; nearly done = 16
   to 23. The stocked look shows the full set of materials whatever the contents are.
3. Shelter form: four posts and a leaning grass roof, open on every side, so a sleeper is
   seen from the map camera. Two sleepers fit under the roof without touching. Three overlap
   in the present lying pose, whose arms are held out; the catalogue has places for one, two
   and three. A sleeper at the back is partly under the eave from the map camera.
4. Fire at night: the flames and the painted glow are clay, so they dim with the stage light
   at night. Burning, embers and out stay apart by shape and tone, but a fire does not look
   lit after dark. A warm light or an unlit material for flames needs a change outside this
   task (the stage light rig and material are read-only here).
5. Build pose: the arms cannot reach above the head of these figures, so a beam held
   overhead would pass through the hair. The pose holds a branch upright as a post, hands at
   about 0.89 of a tile, the body turned to the post.
6. Canteen and apples in a pose: only `gather` keeps the flask (left hand). The other verbs
   use both hands, so a carried flask or apples are not shown during them.

### Owner verdict on the checkpoint (2026-12-08)

The owner's words, relayed by the coordinator: "全部按建议" (all as recommended).

1. `poses.glb`: one head mesh per figure, shared by its poses and placed by a transform.
   Target about 4 to 5 MB for six figures. The node contract goes in the residents README.
2. Shelter site bands: accepted as proposed. They stay an open question in the Handoff.
3. Shelter: a little larger, so that one lying figure is wholly inside the posts. Placing a
   third sleeper belongs to the later scene task; an open question.
4. Night fire: the painted glow stays. A real warm light for a burning fire at night is an
   open question for the scene task (FE-06). The stage light and material are not touched.
5. Build pose: reworked. The body leans forward, both hands steady an upright post and a
   loop of cord sits at the hands. It must read apart from combine at Mid.
6. Canteen and apples hidden in the two-handed poses (all but gather): accepted.
