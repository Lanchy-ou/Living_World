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

## Handoff

### Checkpoint verdict

The owner looked at the checkpoint sheets on 2026-12-08 and answered "全部按建议" (all as
recommended). The six points are recorded above; what was done for each:

| Point | What was done |
|---|---|
| 1. `poses.glb` size | Each figure has one head mesh, one face decal and (Ryan) one curl mesh; its five stances show them under their own transforms. Six figures: 5,561,216 bytes (5.56 MB), down from 8.51 MB. This is above the 4 to 5 MB that was estimated: see "Deviations". |
| 2. Site bands | Kept as proposed, in the catalogue's `when` and in `tools/blender/README.md`. Open question 1. |
| 3. Shelter size | The posts stand 1.2 tiles apart (were 0.92), the roof is 1.34 tiles wide. A lying resident (1.0 tile, Ryan 1.05) lies wholly between the posts. Open question 2 for the third sleeper. |
| 4. Night fire | Unchanged: painted glow only. Open question 3. |
| 5. Build stance | Reworked: one foot forward, the body leaning in, both hands on a post that stands on the ground in front, a loop of grass cord round the post at the hands. |
| 6. Flask and apples | Unchanged: only `gather` shows the flask. |

### What changed

**Structures (`tools/blender/library/`).** `structures.py` sculpts the campfire, the shelter
site and the shelter with the library kit. `catalogue.py` lists them and gives every row a
`group` (`deposit`, `item`, `structure`); `build.py` takes the budget from the group.
`items.grass_tuft` takes its number of stalks (default as before).

- Campfire: `structure_campfire_<state>` for `burning`, `embers`, `out`, and
  `<state>_pot` with the one unfired pot a fire can hold. A star fire: logs meeting at a bed
  of ash on scorched ground. Burning has clay flames and a painted glow on the ground;
  embers has the logs burnt short, red coals and no flame; out is grey ash, charred stubs
  and a cold dark ring. Nothing moves, emits light or uses particles.
- Shelter site: `structure_shelter_site_<stage>` for `marked` (the outline scratched in the
  turf and four post holes), `stocked` (branches, grass and cord lying inside it), `worked`
  (four posts standing, grass and cord waiting) and `nearly_done` (frame tied, lower half
  of the roof covered).
- Shelter: `structure_shelter_built`, four posts and a leaning grass roof, open on every
  side. `structure_shelter_built_sleepers` holds the places of one, two and three sleepers
  (`..._<count>_slot_<i>`).
- Triangles at Close: fire 1,316 to 3,300; site 1,264 / 5,768 / 4,760 / 5,820; shelter
  5,158. All have `_mid` and `_map` copies. `library.glb` is 4,128,944 bytes with 145,678
  triangles (was 2,519,852 bytes and 88,704); the catalogue has 69 rows (18 deposit, 39
  item, 12 structure).

**Posable sculpt (`tools/blender/residents/sculpt.py`).** Every point is tagged with its
body part (trunk, head, each arm, each leg), a stack of rings can take a hook that adds
rings, and the per-figure sculpt is a function (`figure`) that returns the unfinished
pieces. The standing build runs the same steps in the same order: `residents.glb` is
byte-identical to `main` and `unchanged.py` reports 43 unchanged, 0 changed.

**Poses (`tools/blender/poses/`, new family).** `rig.py` reads a skeleton from the standing
figure and holds the joint angles of each stance in `POSES`; a point turns about the
joints of its part by a share that rises smoothly across the joint, rings are added where
a joint bends, and the figure is put back on the ground. `sculpt.py` moves the points,
finishes the figure as the standing one is, and cuts the head off the body so the head can
be shared. `catalogue.py` lists the stances, their rules, anchors and held items;
`build.py` writes `poses.glb` and `poses.record.json` and refuses a figure over 15,000
triangles. `tools/blender/build.py` needed no change: it runs every `*/build.py`.

- Stances: `gather` (bent over, right hand at the ground, flask in the left), `strike`
  (hammer stone raised in the right hand, the piece in the left), `combine` (both hands
  together in front of the chest, head bowed), `build` (above) and `light` (crouched, a
  stick held low and forward at the fire).
- `cut` reuses `strike`: the raised hand holds the stone axe and the other hand holds
  nothing. It reads from the stance and the wood in front; the axe itself shows clearly
  from the tool side and only its head from the far side. Open question 6.
- 30 posed figures, 7,336 to 14,776 triangles each (largest `ella-gather`), 219,848
  triangles stored.
- Held items are keyed by rule in the record, so the gallery shows one rule's items at a
  time (stone and flint for `knap_flake`, the axe for `cut_wood_with_axe`, cord for
  `twist_cord`, the axe for `make_stone_axe`, post and cord for `mark_shelter_site`, a stick
  for `light_fire`).

**Gallery (`frontend/src/specimens/`).** New sets: `structure_campfire`,
`structure_shelter_site`, `structure_shelter` (labelled, beside a fruit tree and a
resident), `structures_campfire`, `structures_shelter` and `stances_ella` (unlabelled), and
`poses_<figure>` for the six figures. `crossings()` now measures from the hand anchor, counts
only the figure's own clay, and counts separately the points of an item that lie inside the
head.

**Tests and tools.** `frontend/tests/poses.test.mjs` (4 tests): record against the GLB and
the 8 MB line; five stances per figure within budget; the node contract; shared head, face
and curls per figure. `library.test.mjs`: a structures test, budgets and reach by group
(the shelter has its own reach limit), the not-scene test also forbids `poses.glb` and its
record outside `specimens/`, the gallery test covers sleepers and held items.
`asset-record.test.mjs` accepts the `figures` key. `library-capture.py` fails when a held
item has a point inside a head. `tools/blender/README.md` documents the structures and the
pose family; `tools/blender/residents/README.md` documents the node contract of a posed
figure.

### Evidence

[evidence/ART-04](evidence/ART-04/) holds 14 sheets and `report.json`, captured from the
final build with headless Chrome on the Intel Iris Xe adapter at 1600 x 1000.

- Structures, labelled: [structure_campfire](evidence/ART-04/structure_campfire.webp)
  ([greyscale](evidence/ART-04/structure_campfire-grey.webp)),
  [structure_shelter_site](evidence/ART-04/structure_shelter_site.webp),
  [structure_shelter](evidence/ART-04/structure_shelter.webp).
- Structures, unlabelled: [structures_campfire](evidence/ART-04/structures_campfire.webp)
  ([greyscale](evidence/ART-04/structures_campfire-grey.webp)),
  [structures_shelter](evidence/ART-04/structures_shelter.webp).
- Poses: [ella](evidence/ART-04/poses_ella.webp), [mia](evidence/ART-04/poses_mia.webp),
  [ryan](evidence/ART-04/poses_ryan.webp), [leo](evidence/ART-04/poses_leo.webp),
  [hana](evidence/ART-04/poses_hana.webp), [neutral](evidence/ART-04/poses_neutral.webp);
  unlabelled and in another order: [stances_ella](evidence/ART-04/stances_ella.webp).
- `report.json`: for each of 54 held items on the sheets, the points inside the figure. None is inside a
  head; the farthest point inside a body is 0.059 tile from the hand anchor (the grip).
- Edge cases looked at on the sheets: a pot in each fire state; one, two and three
  sleepers; the neutral figure and Ryan reach the ground in `gather` and hold the post in
  `build` (hands at 0.53 to 0.58 tile, the post top at 0.60 to 0.65); Hana's bun and
  Leo's tuft are clear of the raised arm in `strike`.

I judged the sheets myself; no reviewer has yet named the states and stances from the
unlabelled sheets. That is for Gate 2.

### Commands and results

| Command | Result |
|---|---|
| `python tools/blender/build.py --blender <Blender 5.2.5> --out <dir>`, twice | exit 0 both; the two runs give the same SHA-256 for all four GLB files, equal to the committed files |
| SHA-256 `library.glb` | `b9efdf12dc45cad5d68466912d9a6c60f8c331c10545cc7e5f1334aaf6d1bf82` |
| SHA-256 `poses.glb` | `01483e6cb5e37cfd214487823830fc0614dd71c3917b564cf1df028a62568eda` |
| SHA-256 `residents.glb` | `ed02be5ad04975d2f5cc1a7792142a27f8b97a54d94e468cd1212bea786a0bce`, as on `main` |
| SHA-256 `props.glb` | `e0a61606f0e85d1336464db62ae01b90b8d4995d1c55760dcca6de1c9afcef42`, as on `main` |
| `python tools/blender/residents/unchanged.py <main residents.glb> <rebuilt>` | 43 unchanged, 0 changed, 0 removed, 0 added |
| `pnpm --dir frontend lint` | exit 0; 0 errors, 5 warnings, all in generated files this task did not touch |
| `pnpm --dir frontend typecheck` | exit 0 |
| `pnpm --dir frontend build` | exit 0 |
| `pnpm --dir frontend run test:schema` | exit 0; 17 and 3 checks passed |
| `pnpm --dir frontend run test` (after the build) | exit 0; 189 tests, 189 pass |
| The three `gen_*_types.py` scripts, then `git diff --exit-code` | exit 0; no difference |
| `python frontend/tests/library-capture.py ... --only <the 12 ART-04 sets>` | exit 0; no page error, no item inside a head |
| Backend commands (Ruff, mypy, import-linter, pytest) | `NOT_RUN`: no backend file changed |

### Deviations

- `poses.glb` is 5.56 MB, not the 4 to 5 MB estimated at the checkpoint. The estimate
  assumed the head was more than half of every figure; that holds for Ella (7,752 of
  about 13,900) but not for Hana, Mia or Leo, whose bodies are 6,000 to 7,300 triangles.
  The file is under the card's 8 MB line. Going lower needs coarser bodies or compressed
  geometry, which needs a loader change outside this task.
- The card describes `build` as both arms up at a frame height of about one tile. The
  figures' arms do not reach above their heads, so by the owner's verdict the stance holds
  a post whose top is at about 0.6 tile, the height of the shelter's back posts.
- The shelter and its site are wider than one tile (reach 0.67 from the centre), by the
  owner's verdict. The library test gives the shelter its own reach limit (0.72); deposits
  and the campfire keep 0.56.
- A posed figure's clay is two nodes (`<pose>-clay` and the shared `<pose>-head-clay`),
  not one, by the owner's verdict. The shared head keeps the contact shading of the
  standing figure.
- The raised axe of `cut` is shown at 0.85 of its ground size; the other held items are at
  0.55 to 0.62. At 0.62 its head was hidden behind the figure's head from the far side.
- `crossings()` in the gallery changed its report: `reach` is now measured from the hand
  anchor for posed figures, and `head` is new. The ART-03 carried sets report the same
  `inside` and `reach` as before, plus `head`.

### Open questions

Written here only; `docs/spec/open-questions.md` is not edited by this task.

1. **Shelter site bands.** The content pack records `contents` and `work_done` (24 finishes
   the shelter) and fixes no bands. The library shows: marked = no contents and
   `work_done` 0; stocked = contents and `work_done` 0; worked = 1 to 15; nearly done = 16
   to 23. The owner accepted these on 2026-12-08 as the proposal. `stocked` shows the full
   set of materials whatever the contents are (a site holds up to 30 of any portable
   thing). The display envelope or the scene task has to carry or derive the band.
2. **Three sleepers.** One or two residents lie under the roof without touching. Three
   overlap in the present lying pose, whose arms are held out. `sleep_in_shelter` allows a
   sleeper at distance 0 to 1, so some may lie beside the shelter. Where a third sleeper
   lies is for the scene task.
3. **A real warm light for a burning fire at night.** Flames and glow are painted clay and
   dim with the stage light, so a fire does not look lit after dark, though the three
   states stay apart by shape and tone. For the scene task (FE-06); the stage light rig
   and the material were not touched.
4. **The shelter is wider than its tile.** It reaches about a sixth of a tile into the tile on
   each side. The scene task has to decide what stands there.
5. **Posts in line from the map camera.** A structure faces the map camera as sculpted, so
   each back post stands exactly behind a front post. In the `worked` stage the frame reads
   as two tall poles with a heap half way up. Moving the back posts inward by a tenth of a
   tile would show all four; I left the look the owner saw.
6. **`cut` shares the `strike` stance.** It reads from the stance and the wood. A stance of
   its own (both hands on the axe) would add about 0.9 MB to `poses.glb`.
7. **Which way a posed figure turns.** In `strike` the raised hand, and in `build` the
   post, are hidden by the body from some directions. The gallery shows every stance turned
   50 degrees from the observer. The scene task has to choose the turn, or accept it.
8. **`poses.glb` and `library.glb` are copied into `dist/clay/`.** Nothing in the
   production build fetches them (the not-scene test holds), but the deployed folder
   carries 9.7 MB that only the development gallery reads. `vite.config.ts` is read-only
   here.
9. **Flask and apples during a two-handed stance.** Only `gather` shows the flask; no
   stance shows carried apples. Accepted by the owner for now.
10. **Verbs without a stance of their own.** `combine` stands for all four combine rules
    and `light` for lighting and feeding a fire; the gallery shows `twist_cord`,
    `make_stone_axe` and `light_fire` items only. `bind_snaps`, `shape_pot` and
    `feed_fire` have no held item in the record yet.

### Required fields

1. `base_commit` / `result_commit`: `886950f` / `0080276` for the work; the commit that
   adds this Handoff follows it on `task/ART-04-structures-poses`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: yes, approved by the owner on 2026-12-08 through the coordinator: the
   shelter wider than its tile, the build stance changed from the card's description, the
   posed figure's clay split into body and shared head.
4. `human_interventions`: 2. The coordinator restarted the first turn to change the model;
   the owner gave the verdict at the mandatory checkpoint.
5. `rework_rounds`: 1, from the checkpoint verdict: the shelter size, the build stance and
   the shared head. Within it, the gallery's new check found held items inside the head in
   `combine` for Mia, Ryan and Leo; the hands were lowered.
6. `verification`: see "Commands and results". Frontend lint, typecheck, build,
   `test:schema` and `test` (189 of 189) exit 0; contract generation leaves no difference;
   two Blender builds agree for every GLB; `unchanged.py` reports 0 changed. `NOT_RUN`:
   backend commands (no backend change); naming the states and stances from the unlabelled
   sheets by a reviewer.
7. `open_questions`: the ten above. 1 to 4 and 7 are for the scene task (FE-06); 5, 6 and
   8 to 10 need a decision by the owner or the coordinator.

## Gate 2 review

Reviewer: Claude (coordinator), independent of the executor. Reviewed `e000f16`
merged locally with `main` at `081fb96`, in a separate worktree, on 2026-12-08.

**Verdict: PASS.**

| Check | Result |
|---|---|
| Locked installs, `lint`, `typecheck`, `build`, `test:schema` | exit 0 (lint: 0 errors, the 5 known warnings in generated files) |
| `pnpm --dir frontend run test` after the build | 189 pass, 0 fail |
| The three type generators, then `git status` | no change |
| `tools/blender/build.py`, two fresh builds | identical SHA-256 for all four GLBs, equal to the committed files: `library.glb` `b9efdf12...`, `poses.glb` `01483e6c...`; `residents.glb` and `props.glb` equal to `main` |
| `dist/` after the build | no script or page names `library.glb`, `poses.glb` or the specimen page |

Scope: every file is in the card's list. `residents/sculpt.py` was restructured to
be posable and the standing build stays byte-identical. The three scope changes in
the required fields (shelter width, build stance, split head) are the owner's
checkpoint verdict.

Look and naming: on the unlabelled sheets all three fire states (also at night and
in greyscale), the four site stages and the shelter are named. On `stances_ella`
(unlabelled, shuffled) light, strike, build, gather and combine are named at Mid;
the reworked build stance now reads apart from combine. One lying resident lies
wholly between the enlarged shelter's posts; two lie side by side.

Open questions entered in `docs/spec/open-questions.md` as OQ-ART-04-1 (the
handoff's items, with item 9 of the handoff settled by the owner). Coordinator
calls: `cut` may share `strike`, and the in-line posts stay as the owner saw them.
