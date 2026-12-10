# Task ART-09: Town kit, round 2 (bridges, workshops and a market)

Second town round of the [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md).
On 2026-12-10 the owner asked for more asset-library work running in parallel, which opens
the later rounds the plan §4 kept waiting. It runs beside [ART-08](ART-08.md) (landform
round 2), which owns other files.

Round 1 ([ART-06](ART-06.md), [ART-07](ART-07.md)) built the pre-industrial town kit in
`tools/blender/town/`. The generated map demo ([MAP-01](MAP-01.md)) reads its exact output,
and it has no bridge (MAP-01 open question 2: towns never sit on both sides of a river).
So this round is a new specimen family, `village`, and leaves the town family and its files
byte for byte as they are.

## Brief

```text
Task ID / title: ART-09 — Town kit, round 2: bridges, workshops and a market
Spec baseline (commit SHA): 4d03632 (main after FE-07, #102).
Executor: Claude Code session on Claude Fable 5.2 (look work).
  Gate 2: Claude Code (coordinator). Gate 3: the owner looks at the sheets.
Goal: more pieces for the same pre-industrial small town, in the same style, tile grid,
  budgets and file shape as ART-06, seen on a dev-only kit page. The new buildings reuse
  the round 1 modules (walls, roofs, `roofPlan`, `shellPlan`) where they fit; new modules
  only where a building needs them.
  Sources: asset-expansion-plan-v0.1 (all of it, §3 budgets); ART-06's and ART-07's cards,
  Handoffs and kit (tools/blender/town/**, frontend/src/kits/town/**), which this kit
  imports read-only; MAP-01's Handoff (open question 2); frontend-design-v0.2 §3.2, §3.3;
  tools/blender/README.md.
  1. Crossings: a timber footbridge and a stone arch bridge, each spanning 1, 2 and 3 tiles
     of river water with abutments on the banks, wide enough for a resident (1.0 tall) to
     walk across, plus a ford (stepping stones) for one tile. They sit on ART-05's river
     water and bank covers at the kit's ground level.
  2. Workshops and trades: a smithy (open forge, anvil, quench trough, chimney), a
     carpenter's shed (sawhorse, timber stack), a watermill (wheel on the river side) and
     a barn; each a whole assembled building whose footprint is a whole number of tiles
     from 2 x 2 to 4 x 3, doorways admitting a resident.
  3. An inn: two storeys, a hanging sign (no lettering), benches outside.
  4. A market set beyond round 1's stall and handcart: a covered market hall (open sides,
     about 3 x 2), a produce stall with crates of goods, a water trough, a notice board
     (blank), and a small square's centrepiece (a stone cross or a plain fountain basin).
  5. Distance detail: Close, `_mid` and `_map` meshes for every piece within plan §3
     (module, assembled house, street piece rows); identical pieces share one mesh and one
     material; the catalogue says which are instancable.
  6. Files: `tools/blender/village/**` builds `frontend/specimens/clay/village.glb`,
     `village.record.json` (the five standard fields only) and `village.catalogue.json`
     with ART-06's row shape (group module/house/street, material, footprint, doors,
     triangles per stop, instancable), plus a `crossing` group for bridges and ford with
     their span. `tools/blender/build.py` already lists `village` as a specimen family
     (the card commit).
  7. Kit page: `frontend/kits-village.html` with `frontend/src/kits/village/**`: each piece
     alone at the three stops by day and night; a 16 x 12 scene from a seeded layout with
     a river crossed by both bridges and the ford, the smithy and mill by the water, the
     inn and the market hall on a square, round 1 houses around them, residents from
     residents.glb for scale and one crossing a bridge.
Non-goals: any change to `tools/blender/town/**` or `frontend/specimens/clay/town.*` (they
  must stay byte-identical); interiors; lettering; lit lamps; Watch, Debug, the gallery,
  render3d, the MAP-01 page and its tests; world, content, backend; landform pieces
  (ART-08); animals, carts that move, boats.
Allowed files:
  - `tools/blender/village/**`;
  - `frontend/specimens/clay/village.{glb,record.json,catalogue.json}` (built only);
  - `frontend/kits-village.html`, `frontend/src/kits/village/**`;
  - `frontend/tests/kit-village.test.mjs` and capture scripts beside it;
  - `frontend/tests/kit-town.test.mjs`: only a one-line exemption for `src/kits/village/`
    in its check of who reads the town kit, if the village page imports town kit code
    (as MAP-01 did);
  - `docs/tasks/post-p3.5/ART-09.md`, new `docs/tasks/post-p3.5/evidence/ART-09/**`.
  Read-only: everything else. ART-08 edits `tools/blender/lands/**`,
  `frontend/src/kits/lands/**` and `kit-biomes.test.mjs` at the same time.
  No new dependencies; no third-party models, textures or generation services.
Acceptance:
  1. Every piece has a catalogue row and a kit-page view; a reviewer names each building
     and piece from the Mid sheet without labels; the scene reads as one town with round 1.
  2. A resident walks a bridge deck and stands in every doorway without clipping (sheet).
  3. Budgets: the test checks every catalogue row against plan §3.
  4. Negative: `town.glb` and every other committed GLB are unchanged; the production
     build has no village page or file; no module outside `src/kits/village/` names the
     village files (test).
  5. Determinism: two Blender 5.2.5 builds give the committed SHA-256; record and catalogue
     match the build.
  6. Day and Night sheets at Close, Mid and Map under `evidence/ART-09/`.
  7. All AGENTS.md frontend checks pass; backend and contract untouched.
Verification: `tools/blender/village/build.py` twice into fresh directories with
  `E:\Tools\blender-5.2.5-windows-x64\blender.exe`; the frontend commands of AGENTS.md.
```

## Working rules

- Commit on `task/ART-09-village-kit` and push after every working step. Do not open a PR
  or merge.
- Checkpoint: after the first Mid sheet of the two bridges and one workshop, tell the
  coordinator, who shows it to the owner. Stop there until the reply.
- Never hand-edit generated files; rebuild them. Code, comments and docs in English.
- When done, append a Handoff with the seven required fields, and tell the coordinator.

## Checkpoint 1 (2026-12-10): bridges, ford and smithy

Sheets: `evidence/ART-09/crossings_s1.webp`, `crossings_s2.webp`, `crossings_s3.webp` and
`house_smithy.webp` (Close, Mid and Map, by day and at night; Map also enlarged four times).
Made with `python frontend/tests/kit-village-capture.py --chrome <Chrome> --out
docs/tasks/post-p3.5/evidence/ART-09 --only crossings_s1 crossings_s2 crossings_s3 house_smithy`
against `pnpm --dir frontend exec vite --host 127.0.0.1 --port 5231 --strictPort`.

- Crossings: a timber footbridge (plank ramps, handrails, trestles between water tiles) and
  a stone arch bridge (one segmental arch per water tile, cutwaters between them, parapets,
  the road rising over each bank tile), at spans 1, 2 and 3, on ART-05's river water and
  bank covers. A resident stands on each deck.
- Ford: seven stepping stones over one water tile (catalogue only so far; its sheet comes
  with the street pieces).
- Smithy: a 3 x 2 stone, tile-roofed shop with an open bay and a door to the front, and a
  one-tile forge yard at its right gable: an open forge in the foot of a tall chimney stack,
  coals painted glowing, bellows, an anvil on a block and a quench trough. Footprint 4 x 2.
- Budgets hold (Close / Mid / Map triangles): `crossing_timber_s3` 2026 / 606 / 88,
  `crossing_stone_s3` 5424 / 1627 / 130, `ford` 1024 / 380 / 14, `house_smithy`
  9594 / 2840 / 158.
- Assumption to confirm (open question for the Handoff): assembled crossings are held to
  plan §3's house line (12000 / 3000 / 400) and the ford to the street line
  (1500 / 400 / 60); each catalogue row names its `budget`.
- Known to fix after the checkpoint: the anvil reads as a pot at Mid; the roof's verge
  pokes past the forge stack; the stone bridge's Map form is a plain slab with notches.

## Handoff

### Checkpoint verdict

The coordinator passed on the owner's verdict of 2026-12-10: the bridges, the ford and the
smithy are approved as they are, and the work carries on in the same style through the rest
of the card with no further checkpoint. Since the checkpoint, the smithy's front changed in
one way: its door moved from the end tile to the middle (window | door | window) and its bay
moved to the back. A test found that a stone corner's quoins, which reach 0.31 along the wall,
closed 0.12 of a doorway on the end tile; round 1 never puts a stone door there either. The
anvil now stands side-on to the camera. The other points listed at the checkpoint were left
as approved.

### What changed

**The kit (`tools/blender/village/`, a new family).** `tools/blender/build.py` already lists
`village`; it needed no change. The town kit is imported read-only (its `sculpt.py`, `shapes.py`,
`walls.py`, `street.py`, `houses.roof`, `catalogue` measures) and left byte for byte as it is.

- `village_catalogue.py` (pure data): measures, budgets, every module, building, crossing and
  street piece, and `rows()`. It reads the landform kit's catalogue for the water and bank
  levels. It is not called `catalogue.py`, because the town kit's modules import theirs by that
  name.
- `buildings.py` (pure Python): `plan(spec)` turns a building's entry into module placements
  and doorways (walls per storey, corners, gables, floor, the town kit's roof rule, chimneys,
  extras, and a `yard` of open tiles at +X); `hall(spec)` lays out the market hall; and
  `crossing(material, span)` gives a bridge's placements, its walking line and its clear width.
- `crossings.py` (the bridges and the ford), `trades.py` (the smithy's bay wall, forge, anvil
  and quench trough), `works.py` (the timber bay wall, sawhorse, timber stack, mill wheel,
  boarded walls, corner and gable), and `market.py` (the inn sign, the hall's post, plate and
  flagstone floor, and the street pieces). Each has a hand-built far form for its Map copy.
- `sculpt.py` builds every node in Blender, with town modules made by the town kit's own
  code. Mid copies are made by Decimate. Assembled pieces are welded and carry
  `<node>_door_<i>` empties. `build.py` writes `village.glb`, `village.record.json` (the five
  standard fields) and `village.catalogue.json`, and refuses a row over its budget.

**41 rows: 24 modules, 6 buildings, 7 crossings, 4 street pieces.** `village.glb` is
3,910,536 bytes with 108,474 triangles, one material and one mesh per node; every row is
`instancable`. A row has ART-06's shape plus `budget` (the plan §3 line it is held to). A
crossing row also has `span`, `deck` (the walking line [x, z]) and `width` (clear width). A
building row also has `yard` and `river` where it has a yard. An opening wall has `opening`
[x0, x1, z0, z1].

| Group | Pieces |
|---|---|
| Crossings | `crossing_timber_s1..s3` (plank ramps, handrails, a trestle between water tiles), `crossing_stone_s1..s3` (a segmental arch per water tile, cutwaters, parapets, the road rising over each bank tile), `ford` (seven stepping stones over one water tile) |
| Bridge modules | `bridge_timber_end`, `_deck`, `_trestle`; `bridge_stone_end`, `_arch`, `_pier` |
| Smithy | `house_smithy`: 3 x 2 stone and tile, plus a one-tile forge yard (4 x 2). `forge` is an open hearth in the foot of a chimney stack against the gable, with bellows; also `anvil`, `quench_trough` and `wall_stone_bay` |
| Carpenter's shed | `house_carpenter`: 3 x 2 timber frame and thatch, with an open bay (`wall_timber_bay`), plus a yard with `sawhorse` (a log half sawn, saw in the cut) and `timber_stack` (4 x 2) |
| Watermill | `house_mill`: 3 x 2, stone below and timber above, tile roof, plus a yard of river water where `mill_wheel` (undershot, on a stone pier) turns (4 x 2) |
| Barn | `house_barn`: 4 x 3, boarded walls two storeys high (a hayloft), thatch, cart door with leaves swung open, man's door, hay door in the gables. Modules: `wall_board`, `_upper`, `_door`, `_cart`, `_corner`, `_gable_s3` |
| Inn | `house_inn`: 4 x 2, two storeys of timber frame, tile roof, chimney, steps, front and back doors; `inn_sign` (a framed board on a bracket, painted with a tankard device, no lettering) and two of round 1's benches outside |
| Market | `house_market_hall`: 3 x 2, oak posts (`hall_post`) and braced plates (`hall_plate`) under a hipped tile roof on a flagstone floor (`floor_flags`), crates and barrels inside. Street pieces: `stall_produce` (trestle table, open crates of five kinds of produce, a canvas shade), `trough`, `notice_board` (blank papers), `market_cross` |

**Triangles, Close / Mid / Map.** Budgets: module and street 1,500 / 400 / 60; house
12,000 / 3,000 / 400.

| Piece | Close | Mid | Map |
|---|---|---|---|
| `house_smithy` | 9,594 | 2,840 | 158 |
| `house_carpenter` | 7,144 | 2,135 | 234 |
| `house_mill` | 10,764 | 2,846 | 244 |
| `house_barn` | 7,734 | 2,316 | 194 |
| `house_inn` | 10,630 | 2,827 | 394 |
| `house_market_hall` | 6,026 | 1,803 | 272 |
| `crossing_timber_s1` / `s2` / `s3` | 1,490 / 1,758 / 2,026 | 444 / 526 / 606 | 56 / 72 / 88 |
| `crossing_stone_s1` / `s2` / `s3` | 3,240 / 4,332 / 5,424 | 971 / 1,299 / 1,627 | 46 / 88 / 130 |
| `ford` | 1,024 | 380 | 14 |
| Largest street piece: `stall_produce` | 736 | 380 | 20 |
| Largest module: `forge` (Close), `bridge_timber_end` (Mid), `sawhorse` (Map) | 1,230 | 380 | 36 |

**Kit page (`frontend/kits-village.html`, `frontend/src/kits/village/`).** A dev-only page
on the Watch stage (`openStage`). The Watch field is hidden, and the ground is the landform
kit's own covers (grass, river bank and river water) laid on its dual grid by its rule. The
page's `data-*` attributes name the files folder and the three kits' files, so no module
under `src/` names them.

- `ground.ts`: `riverCovers` (water, a bank ring within one tile of it, grass) and `groundOf`,
  the landform kit's rule repeated (a test holds the two together).
- `sets.ts`: 18 sheets:
  - `walls_1..2`, `trades_1..3` and `market_1..2` show each module and street piece alone
    beside a resident;
  - `bridge_timber` and `bridge_stone` show the bridge modules on a river;
  - `house_<name>` shows each building with a resident outside every doorway, the mill on a
    river with its wheel in the water;
  - `crossings_s1..s3` show both bridges of each span, and the ford, over a river with a
    resident on each deck.
- `layout.ts`: `villageScene(kits, seed)`, the 16 x 12 village from a mulberry32 seed
  (default 9), shown as the sheet `village`.
  - A river two tiles wide runs north through it, narrows to one tile at the north, and runs
    on to the field's sea.
  - The stone bridge and the footbridge (span 2) and the ford cross it.
  - West of it, a paved square holds the market hall, the cross, the stall, the trough and
    the notice board. The inn faces it from the north, beside the mill, whose wheel turns in
    a bay of the river.
  - East of it stand the smithy (forge yard to the east), the barn and the carpenter's shed.
  - Round 1's townhouse and cottage (the two swap places with the seed) stand along the
    north edge, and its shop to the south-west. Also round 1's well, barrels, handcart, and
    paved and dirt roads, which keep off the lower bank.
  - Five residents: one on the stone bridge's deck, one on the inn's doorstep, one at the
    stall, one by the anvil, and one on the ford's stones.
- `scene.ts`, `main.ts`: queries `set`, `level` (`Close`, `Mid`, `Island` for Map), `hour`,
  `height`, `piece`, `at=x,y`, `seed`, `bare=1`.

**Tests (`frontend/tests/kit-village.test.mjs`, 11 tests).** They read the GLB and cast rays
through its meshes.

- The record has the five fields, and its SHA-256 and triangles match the file. Every mesh
  is a row at its three stops, and every other node is a catalogue doorway.
- Every piece the card lists is present. Bridges are made of their material's modules, with
  one deck or arch per water tile. The workshops' footprints are on the card's list, the inn
  has two storeys, and the market hall is 3 x 2 without walls.
- Every row is within its plan §3 line at Close, Mid and Map, and each group is held to the
  line the catalogue names. There is one material and one primitive per node.
- At every doorway of every building, nothing of the building is within a resident's body on
  the doorstep, over the step, and the opening is clear from the doorstep into the wall.
- Along every bridge's walking line, the deck is under a resident's feet across the
  resident's width, and nothing stands over it within a resident's height. The ford's stones
  stand at each step. Clear width exceeds a resident's width plus 0.1.
- The kit page's ground equals the landform kit's `groundOf`, with nothing undrawn, on the
  village and every river sheet.
- Every row has a view on the kit page.
- The village scene:
  - is the same for the same seed and varies between seeds;
  - holds every workshop, the inn, the market set, both bridges, the ford and round 1
    houses;
  - keeps buildings on whole tiles, inside 16 x 12, and on no other building or crossing;
  - has crossings that span water and land on dry tiles;
  - keeps buildings dry except the mill's river yard;
  - puts the smithy and the mill by the water, and the inn and the hall on the paved
    square;
  - has distinct residents, one of them on a bridge's deck.
- `town.glb` keeps round 1's SHA-256 (`46eb7246…`), and every other committed GLB matches
  its record.
- Only `src/kits/village/` names the village files. No module there names `specimens`.
  There is no village file in `public/` or in `dist/`, and `index.html` and the Vite config
  do not name the kits.

**Evidence (`docs/tasks/post-p3.5/evidence/ART-09/`).** One sheet per kit-page set (19 WebP
sheets). Each shows Close, Mid and Map, by day and at night, with Map also enlarged four
times without smoothing. `village.webp` frames its Close rows on the stone bridge.
Reproduce with:

```sh
pnpm --dir frontend exec vite --host 127.0.0.1 --port 5231 --strictPort
python frontend/tests/kit-village-capture.py --chrome <Chrome> --out docs/tasks/post-p3.5/evidence/ART-09 --only <sets>
python frontend/tests/kit-village-capture.py --chrome <Chrome> --out docs/tasks/post-p3.5/evidence/ART-09 --only village --at=2,0.5
```

### Commands and results

- `python tools/blender/village/build.py --blender E:\Tools\blender-5.2.5-windows-x64\blender.exe --out <fresh dir>`,
  twice into two fresh scratch folders: both exit 0. Both `village.glb` files have SHA-256
  `a1d1735fb68f2ebb5c20386bdefab0eb4359461d3c9d8dc5f72e72647b3471b5`, the committed one;
  each catalogue and record is identical to the committed ones.
- `pnpm --dir frontend install --frozen-lockfile`: exit 0.
- `pnpm --dir frontend lint`: exit 0, 0 errors. The 5 warnings are the existing unused
  `eslint-disable` lines in generated files; none is in this task's files.
- `pnpm --dir frontend typecheck`: exit 0.
- `pnpm --dir frontend build`: exit 0 (the existing chunk-size notice only).
- `pnpm --dir frontend run test:schema`: exit 0 (17 + 3 + 4 checks).
- `pnpm --dir frontend run test` after the build: exit 0, 288 tests, 288 pass, 0 fail
  (11 of them `kit-village.test.mjs`).
- `git diff --stat 2a51266 HEAD -- tools/blender/town frontend/specimens/clay/town.* frontend/public "*.glb"`:
  only `village.glb` is added. Backend, contract, `tools/blender/town/**`, the town files and
  every other GLB are untouched.

### Deviations

- **Executor.** The brief names a Claude Fable 5.2 session; this session ran on Claude Opus
  5.5.
- **Budget line for crossings.** Plan §3 has no line for a crossing. Assembled bridges are
  held to the assembled-building line (12,000 / 3,000 / 400), and the ford, one piece, to the
  street line (1,500 / 400 / 60). Each row names its line in `budget`, and the test checks
  it. This is the open question below.
- **Yards.** The smithy, the carpenter's shed and the mill are 3 x 2 buildings with a one-tile
  yard at +X, so their footprints are 4 x 2. The forge, the sawhorse and timber stack, and
  the mill wheel stand in the yard; the mill's yard is river water. This keeps the forge and
  the wheel in view and within the card's 2 x 2 to 4 x 3.
- **The inn is 4 x 2 and timber-framed on both storeys.** A 4 x 2 inn with a stone ground
  storey was 13,524 triangles at Close, over the house line, so its ground storey is timber
  frame too (10,630).
- **The barn is two storeys of boards** (a hayloft). One storey read as a thatched cottage at
  Mid.
- **The kit page draws the buildings as assembled meshes.** It does not reassemble them from
  `roofPlan` and `shellPlan` at run time. The buildings are built from round 1's modules and
  its roof rule in `buildings.py`, which calls `houses.roof` from the town kit.
- **The doorway test lets things stand within 0.05 inside the wall face.** A door stands ajar
  inside its doorway, as in round 1, and its hinge edge is there.
- `frontend/tests/kit-town.test.mjs` is unchanged. The village page imports no town kit
  code.

### Open questions

1. Which plan §3 line holds a crossing? Assembled bridges are held to the house line and the
   ford to the street line (see Deviations). If the owner sets a crossing line, only
   `BUDGET` and the rows' `budget` change.
2. A building's wall that stands on a bank tile (the mill's east wall, by the bay) stands at
   grass level, 0.03 over the bank's surface. The landform kit's rule puts a bank on every
   tile within one tile of water. A generator that puts buildings by rivers may want a rule
   for this; it is not visible at the camera stops.
3. MAP-01's open question 2 (towns on both sides of a river) can now use the crossings. Wiring
   them into the map generator is MAP-01's work, not this task's.

### Required fields

1. `base_commit` / `result_commit`: `2a51266` / `f77d864` (this line is filled in by the next commit, which changes only the card)
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no
4. `human_interventions`: 1. At the checkpoint, the owner approved the bridges, the ford and
   the smithy, and the work carried on.
5. `rework_rounds`: 1. Before the checkpoint, the smithy's forge was moved out of its dark bay
   into a yard so that it reads at Mid. After it, the test caught the stone quoins closing
   part of a doorway on an end tile, so the smithy's door moved to the middle.
6. `verification`: two Blender builds with the same SHA-256 as the committed file; `lint`,
   `typecheck`, `build`, `test:schema` and `test` all exit 0 (288/288 tests). Backend and
   contract checks are `NOT_RUN`, as backend and contract are untouched.
7. `open_questions`: the budget line for crossings; buildings on bank tiles; wiring the
   crossings into MAP-01.

## Gate 2 review

Reviewer: Claude Code (coordinator session), which wrote the card and wrote none of the kit.
Reviewed `c0dbf4f`, merged with `main` at `4d03632` (no conflict) in a separate worktree.

**Verdict: PASS.**

Checks run by the reviewer:

- `python tools/blender/village/build.py --blender <Blender 5.2.5> --out <fresh dir>`, twice:
  both exit 0, and both `village.glb` files have the committed SHA-256 `a1d1735f…71b5`. The
  record and catalogue equal the committed files apart from line endings (the build writes
  CRLF on Windows; the committed files are LF).
- `pnpm --dir frontend install --frozen-lockfile`, `lint`, `typecheck`, `build`,
  `run test:schema`, `run test`: all exit 0; 288 tests, 288 pass.
- `frontend/dist/clay/` holds only the production families; no village or kit file.
- The diff touches only the card's allowed files, plus the `SPECIMEN_FAMILIES` line in
  `tools/blender/build.py` that the coordinator added with the card. No town file, no other
  GLB, no backend or contract file.

Read: the card's acceptance against the Handoff, `village_catalogue.py`, `buildings.py`,
`build.py`, the kit page modules and `kit-village.test.mjs`; all 19 evidence sheets, with
`village`, `crossings_s2` and `house_smithy` at full size.

Nits (no change needed for this task):

1. `scene.ts` lines 176 and 178 fall back to the Close geometry when a level copy is missing
   (`shape(…, name + suffix) ?? shape(…, name)!`). Every row has all three copies, so the
   fallback cannot be reached. The town and biomes pages carry the same pattern from round 1.
2. The built JSON files are written with the platform's line endings; writing them with
   `newline="\n"` would make a Windows rebuild byte-identical.
3. Open question 1 (a budget line for crossings) needs an owner answer before a later task
   leans on it; holding bridges to the house line is a reasonable reversible choice.

## Gate 3

The owner signed ART-09 on 2026-12-10 after seeing the village, inn, mill, barn and market
sheets, and accepted the reversible budget choice of open question 1: an assembled bridge is
held to the assembled-building line (12,000 / 3,000 / 400) and the ford to the street line
(1,500 / 400 / 60). Open questions 2 (buildings on bank tiles) and 3 (crossings in the map
generator) stay open for later tasks.
