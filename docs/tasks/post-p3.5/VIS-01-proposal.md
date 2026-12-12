# VIS-01 · A shore told twice

**Owner selection sheet · 12 December 2026 · Step 1 only**

Baseline `69a9ea8` · [Brief and verification](VIS-01.md) · [Eight build cards](#eight-build-cards)

At tick 216 Mia can describe the ridge. You can see it beside her. Nobody hears her.
The first half of this proposal gives an observer the means to check all three claims.
The second asks what a shoreline could look like if a whole village grew around it.

![Corkline Bay, an imagined clay harbour. The caption identifies this as a non-replay atlas study.](evidence/VIS-01/atlas.webp)

**Corkline Bay is a static Lane B composition.** Follow the pale marks from the foot of
the split rock, through the floats on the pier and the net, to the inlays in the broken
ring. Zoom out and the marks disappear. The fork, the suspended curve and the missing
wedge still tell you where you are.

**My first choices** are **VIS-02** for the observer and **VIS-04** for the world.
One makes a difficult moment legible using two streams we already have. The other
gets a shoreline out of three repeatable pieces. For a review focused on resident
cognition, put **VIS-05** next. All cards await selection. The pictures below are
studies, and nothing here ships in Watch.

## Island bible

- **Tone.** A small place worth watching closely. Leave the quiet between two
  attempts intact. Give a failed action a line in the record and a death a precise
  time. Let the observer draw conclusions.
- **Pigment.** Start with sand `#E2C99F`, grass `#8FA575` and shallows `#68C0BA`
  from the landform catalogue. Press dark teal `#256663` into the wet foot of a
  form. Spend coral `#EF5941` and shell `#FFF1C8` on small, paired details.
  The ruin gets one exception, an indigo centre that separates it from the water.
  Keep the big surfaces matte. Reserve glaze for a rim, water or a polished bead.
- **Hand.** Make a thumb-sized hollow, pinch one side and let a second colour
  show through the lip. Keep finger-wide sections, slightly bowed boards and
  compressed joins. The kit supplies vertex pigment, seam occlusion and glaze.
  The live shader supplies the fine clay stamp. A hard triangle edge alone says
  nothing about who made an object.
- **Distance.** Near rewards the eye with knots and salt flecks. At Mid, test
  the empty space under the sagging net and between the rock tips. At Map, keep
  one uneven outline, a dark foot and a single contrasting patch. Read the small
  original before the magnified inset. If the first thing you see is noise, take
  detail out of the far copy.
- **Voice.** A warm paper ground, ink for world records, handwriting for the
  resident's exact words. Font set ③ stays local. Preserve a resident's spelling
  and language when the interface changes. A gap in a source stays visible.

The palette and scale follow the [art references](art-references.md), the
[clay viewer plan](../../plans/clay-viewer-plan-v0.1.md) and
[viewer design §§2–9](../../spec/frontend-design-v0.2.md). The two lanes share
a visual language and have separate data sources.

## Band 1 · Polish the recorded island

**Lane A.** Four static page studies use actual local replay frames. They show the
English view for review. Watch starts in Chinese, and Debug keeps its current English
interface. Buttons in these plates describe proposed interactions. The crops reuse
the current camera image. Each page adds **0 mesh triangles** by design. The numbers
below are measured on the source frames, before the paper layout.

### VIS-02 · Three accounts at the same tick

![Mia's verbatim intention, reason and public statement on separate paper panels beside the ridge at tick 216.](evidence/VIS-01/own-words.webp)

Mia's intention names a waypoint. Her reason describes the ridge. Her public
statement asks for help. They differ in ways that matter. Keep the time on each
section, even when two rows happen to agree. A speech act at the same tick can
come from a different decision, so a shared tick alone never links the turns.

**What it needs.** Can the existing resident sheet open this comparison from
*Own words*? Read `self_reports` with the current set, clear and same-tick reason
rules. Read public lines independently through the dialogue model. No new fields,
speech bubbles or inspection dependency. LR-04 memory off, Close 216, **143,599**
triangles. The resident-card location keeps self-reports off the map.

### VIS-03 · Find the interruption

![A Debug event strip for Mia, with separate shapes and ordered event rows at tick 222.](evidence/VIS-01/event-index.webp)

A row of short bars shows how often an action failed. Choose the diamond at the
end and three selected events open in recorded order. Mia spoke at sequence 8,
her move failed at 9, and the death event at 13 records `DEPRIVATION`. The
three rows are a filtered view. The full event list stays available.

**What it needs.** Would a focusable strip beside Debug's event list help
investigation? Use public `events` for marks and the existing seek action. Leave
consolidation, recall and policy fallback out of this strip. They require separate
verified inspection evidence. The background reference is a Watch crop of tick
222, **179,137** triangles. Debug retains its flat map and can link to Watch at
the selected tick.

### VIS-05 · What the world kept, what Ella kept

![An ACC-01 event beside the selected memory revision with distinct dates and the shared turn.](evidence/VIS-01/memory-lens.webp)

On the left, the world records a sleep action starting at tick 131. On the
right, the end snapshot at 144 holds an intention written at 130. The shared
turn is `ella:t000088`, from the event's `payload.turn_id` and the intention's
`content.set_turn`. Record `m:ella:87` is present at store version 95 and has
zero recorded uses. The viewer can prove a link and still leave recall unclaimed.

**What it needs.** Should the optional Debug inspector open a comparison for a
selected record and its explicit source? Use the matched ACC-01 archive and the
existing verified revision reader. A source may be absent, indirect or one of
several. Show that state in the space where the second record would go. Do not
score agreement, infer a belief from an action or copy private material into
Watch. The illustrative ACC-01 Close crop at 131 drew **231,417** triangles.
Production can use a jump to the existing frame instead of a second renderer.

### VIS-06 · Follow Mia without giving away the ending

![A guided replay at 216 with three already visited beats, the full recorded statement and its empty listener set.](evidence/VIS-01/ridge-tour.webp)

Use four bookmarks in the [LR-04](LR-04.md) memory-off export. The full event
IDs share `lr04-five-off:` followed by the ten-digit tick and six-digit sequence.

| Tick / sequence | Open this record | Camera | Sampled triangles |
| --- | --- | --- | ---: |
| 161 / 10 | Mia addresses Noah. Show the original line. | Mid, follow Mia | 220,041 |
| 167 / 17 | `action_failed` with `PATH_BLOCKED` | Close | 143,115 |
| 216 / 9 | `utterance_spoken` with no matching hearing | Close | 143,599 |
| 222 / 13 | `resident_died` at (24, 22) | Close | 179,137 |

The ridge sequence in the pilot account spans 55 ticks of probing. The field
of failed moves is visible in VIS-03. Keep the camera on Mia and leave the exact
utterances intact. The death payload gives a broad cause. The diagnosis of thirst
belongs to the [pilot analysis](LR-04.md#who-died-when-and-why). The two arms
cannot establish that memory caused the outcome.

**What it needs.** May Watch offer an explicit, local opt-in tour for this exact
export? A next button seeks before revealing its caption. No future labels,
no newly written dialogue, no route prediction and no bundled pilot data.

## Band 2 · Two dev-only kits

**Lane B.** The next five pieces share the same tide mark. A pool is a shallow
impression in an existing sand tile. A pair of rock tips breaks the waterline.
The same dark pigment reappears on the pier posts. The place starts to feel
inhabited when a visitor can recognise the knots on shore from the floats offshore.

Each **piece name opens its Blender plate**. The left view is an extra detail
render. The six views on the right use the actual Near (kit Close), Mid and Map
meshes, three-quarter and straight down, on neutral clay. They are fixed central
crops of orthographic views 6.5, 15 and 56 tiles high at the same sampling scale.
The Map loupe enlarges the same pixels. The linked kit sheets use the live
Three.js shader, day and night. They are the better test of distance readability.

### VIS-04 · Tideline

[![The coast kit page at Close, Mid and Map, by day and at night.](evidence/VIS-01/kit-coast.webp)](evidence/VIS-01/kit-coast.webp)

| Piece and Blender plate | Near / Mid / Map | §3 ceiling | What it would need · owner question |
| --- | ---: | ---: | --- |
| [Thumbprint pool](evidence/VIS-01/plate-cover-tidepool-a.webp) · `cover_tidepool_a` | 392 / 112 / 24 | Ground 400 / 120 / 24 | Can it stay decorative? Would using it require recorded salinity and an explicit water-source rule? |
| [Split stack](evidence/VIS-01/plate-seastack-a.webp) · `seastack_a` | 2,756 / 718 / 40 | Scatter 3,000 / 800 / 45 | Should its dark base stay a visual anchor, or would a blocked tile need a terrain entry and recorded passability? |
| [Ribbon kelp](evidence/VIS-01/plate-kelp-a.webp) · `kelp_a` | 2,941 / 719 / 40 | Scatter 3,000 / 800 / 45 | Should it remain decoration? Would gathering require a pack deposit, a verb and recorded depletion states? |

Keep the swatch at a dual-grid corner surrounded by sand. Its wet middle dips below
the border. The Map copy spends all 24 triangles on a coloured hollow. Resist the
urge to add a raised lip at this distance. The fork matters more than the salt beads,
and the fan matters more than a leaf count.

### VIS-07 · Float line

![The kit's net rack and pier photographed beside the existing Hana figure for scale.](evidence/VIS-01/quay-detail.webp)

[Open the village sheet at all three distances, day and night.](evidence/VIS-01/kit-quay.webp)

| Piece and Blender plate | Near / Mid / Map | §3 ceiling | What it would need · owner question |
| --- | ---: | ---: | --- |
| [Rope pier](evidence/VIS-01/plate-quay-pier.webp) · `quay_pier` | 1,490 / 380 / 58 | Street 1,500 / 400 / 60 | Could this stay a shore prop? Would a walkable deck need recorded entrances and crossing rules? |
| [Drying rack](evidence/VIS-01/plate-net-rack.webp) · `net_rack` | 1,386 / 373 / 60 | Street 1,500 / 400 / 60 | Is the sagging net a village silhouette, or would a future pack need net items and recorded drying states? |

Both footprints are 2 × 1 tiles. Nine slightly bowed boards make a deck. Put the
coral and white floats on the high side so they read from above. The rack keeps
its open net at Near and a single weighted teal curve at Map. The far rack is
already at its ceiling. The pier has ten spare Near triangles.

## Band 3 · Wild, off the replay

### VIS-09 · The Sunken Court

| A dry gap in the ring by day | The same gap in moonlight |
| --- | --- |
| ![Static low-water study by day](evidence/VIS-01/court-day.webp) | ![Static low-water study by night](evidence/VIS-01/court-night.webp) |

[Open the complete biomes kit sheet with the two new stones.](evidence/VIS-01/kit-court.webp)
The closer pair above moves pebbles clear of the opening and turns the dial for
readability. Both pictures show the same fixed sandbar. The tide never moves.

| Piece and Blender plate | Near / Mid / Map | §3 ceiling | What it would need · owner question |
| --- | ---: | ---: | --- |
| [Broken sun](evidence/VIS-01/plate-sunring-a.webp) · `sunring_a` | 2,586 / 719 / 44 | Scatter 3,000 / 800 / 45 | Should the ring always stand dry in the atlas? Would revealing it at low tide need a world-owned tide state, visibility rule and display field? |
| [Tide dial](evidence/VIS-01/plate-tidedial-a.webp) · `tidedial_a` | 2,322 / 717 / 42 | Scatter 3,000 / 800 / 45 | Can the pointer stay fixed? Would a readable dial require a pack entry, inspection action and recorded observation? |

One of each costs **4,908 / 1,436 / 86** mesh triangles before any shadow pass.
One wedge is missing from the ring. A pointed hand on the dial echoes that shape.
A visitor can spot the relationship without a quest, a clock or an invented event.

### VIS-08 · Corkline Bay, an atlas spread

[Return to the composed Blender view.](evidence/VIS-01/atlas.webp) Start at the
water and move inland through a three-piece shore, two reusable street pieces and
the existing cottages and market. A detachable wild layer puts the court on the
far side of the bay. With that layer off, keep the empty sand. Give each chapter
a real scale bar and a close view. Let a visitor jump from a board to the exact
kit row and see which question keeps it out of Watch.

**What it needs.** Would the owner like a separate, plainly labelled atlas page
with these static arrangements? The first spread can omit any unselected family.
A future world using this geography would need approved terrain, content and
display decisions. No simulated tide, height field or route is proposed here.

The illustrated layout contains **418 placements of 44 distinct nodes**. Summing
the exported catalogue costs over those transforms gives **301,319 / 98,804 /
10,617** triangles if every placement takes the same distance copy. These are
geometry totals for the layout, including off-camera pieces. A renderer also
culls and draws shadows. A live combined scene still needs its own measurement.
The existing shop imports into Blender with 4,882 faces against 4,894 indexed
GLB triangles. The table keeps the full exported count. All 21 new meshes
matched their catalogue counts after import.

## Measurements and limits

All new geometry is project-original. The [expansion plan §§2–3](../../plans/asset-expansion-plan-v0.1.md)
sets the ceilings. Per-piece numbers come from the final catalogues, checked
against the indexed triangles in the GLBs. The [handoff](VIS-01.md#commands-and-results)
identifies the scratch exports and matching rebuilds. The whole file includes
every distance copy and, for two kits, existing pieces too.

**Chrome on Intel Iris Xe, 1600 × 1000, DPR 1.** For each cell below the first
number is the higher triangle count including shadow work, and the second is the
lower measured frame rate of the day and night views. Each static view sampled
240 animation-frame intervals at hour 14 or 23. Frame rate is 240 divided by
elapsed seconds, rounded to one decimal. The pages ran separately.

| Dev board | Near · tris / fps | Mid · tris / fps | Map · tris / fps |
| --- | ---: | ---: | ---: |
| Tideline | 309,909 / 163.6 | 83,933 / 162.3 | 8,572 / 165.0 |
| Float line | 219,713 / 164.3 | 128,737 / 165.0 | 58,638 / 165.0 |
| Sunken Court | 139,837 / 159.7 | 40,211 / 164.3 | 6,010 / 165.0 |

An ordinary Close frame on the coast drew 211,599 triangles. Redrawing shadows
took it to 309,909. That difference is why the combined atlas needs a live
test before anyone assigns it a density. The separate stock 256 × 256 stress
board contained none of the new stones. Its timings cannot qualify them.

**Unchanged production control.** The [ACC-01](ACC-01.md) showcase ran at
16 ticks/s at Island on the same adapter. Three six-second samples gave
144.2, 144.2 and 149.4 fps, at most 264,346 triangles, every tick in order.
The five named resident roots measured 14,200 (Ella), 13,268 (Mia), 11,700
(Ryan), 12,752 (Leo) and 13,220 (Hana), including shared geometry per figure.
The neutral root measured 7,636. No new resident geometry is proposed.
These are controls for future work. The static page studies do not qualify a
future production UI or the [QX-01 tiers](QX-01-report.md#4-the-two-tiers).

## Eight build cards

Order reflects expected observer or author value per effort. **Select** means the
owner can release that card as written. **Decide** means an additional choice
appears in the row. No implementation starts during VIS-01.

| Rank | Card | Lane | Effort | Before starting |
| ---: | --- | --- | --- | --- |
| 1 | VIS-02 · Own words | A | Small | Select the expanded section inside the existing card |
| 2 | VIS-03 · Event index | A | Small | Select the Debug-only view |
| 3 | VIS-04 · Tideline | B | Medium | Select the three purely decorative pieces |
| 4 | VIS-05 · Memory lens | A | Medium | Decide whether to show an explicitly dated end snapshot beside an earlier event |
| 5 | VIS-06 · Ridge tour | A | Medium | Decide whether to offer an export-specific tour and how the owner supplies the local file |
| 6 | VIS-07 · Float line | B | Medium | Select the two decorative display specimens |
| 7 | VIS-08 · Atlas | B | Medium | Decide which selected kits to include and approve a separate dev entry |
| 8 | VIS-09 · Sunken Court | B · wild | Medium | Decide whether ruins fit the island's visual vocabulary |

### Conditions shared by every card

Start from the reviewed main tip containing its dependencies, record that SHA
and use one isolated F: worktree on the named branch. Run selected cards in
sequence. Each allowlist also includes its own English task file
`docs/tasks/post-p3.5/<ID>.md` and small WebP captures in
`docs/tasks/post-p3.5/evidence/<ID>/`. Frontend paths below are relative to
`frontend/` unless they begin with `tools/`. No new dependencies, engine edits,
spec edits, generated-type edits or direct changes to shared clay or renderer
files. Any contract change needs a separate approved task first.

- **Gate 1.** Follow [AGENTS.md](../../../AGENTS.md) for touched packages. Run
  `pnpm --dir frontend install --frozen-lockfile`, lint, typecheck, build,
  `run test:schema` and `run test`. Test reachable positives, absences and
  boundary cases through the existing loader. Repeat the same selection or seed
  twice. Save the specified captures and record the observed counts. Keep
  `DEEPSEEK_API_KEY` unset and scratch under `F:\li-tmp`. No paid run.
- **A budget.** Zero new scene triangles and no second WebGL context. Check
  playback with `capture-showcase.py` and the FE-07 grid where applicable.
  Standard stays at most 400,000 triangles including shadow frames at every
  stop, at least 60 fps on Iris Xe at 1600 × 1000, DPR 1, 16 ticks/s for the
  Island replay test, at most 15,000 per resident. Keep the same replay and
  tick across mode changes. Chinese is the Watch default. Exercise English too,
  keyboard navigation, narrow layouts and reduced motion. Watch never exposes
  future actions or inspection-only material.
- **B budget.** Enforce the piece ceilings above and the same whole-frame
  ceiling and 60 fps target on the standard static boards. Include shadow
  redraws, repeated placements and the densest viewport. A missed stop is a
  finding for the owner. Keep `_mid` and `_map`, tile units, Y up, ground
  contact, instancing, baked seam shading, vertex pigment and `_glaze` on
  one clay material. Build twice with Blender 5.2.5 through the kit entry,
  compare all three outputs, then regenerate the allowed specimen files using
  the builder. Supply six Blender views per piece and a day/night kit sheet at
  all three stops. Check `dist` and Watch network requests for zero kit loads.
- **Boundary.** The [§2 item 5 decision](../../plans/asset-expansion-plan-v0.1.md#2-what-this-means-for-assets)
  requires owner agreement and a dedicated production file before a kit piece
  can enter Watch. Keep the grid flat. No new resource, animal, tide, weather,
  passability or action is authorised by selecting an art card.
  Finish each card with its own seven-field handoff. Independent Gate 2 and
  owner visual acceptance follow separately.

### 1 · VIS-02 · Read the three accounts

**Branch** `task/VIS-02-own-words` · **A** · No dependency beyond the existing viewer.

**Files** `src/shell/{ResidentCard,OwnWords}.tsx`, `src/watch/resident.ts`,
`src/i18n/watch.ts`, `src/styles/watch-detail.css`, `tests/watch-resident.test.mjs`,
`tests/watch-public-boundary.test.mjs`, `tests/capture-watch.py`.

**Build and accept.** Expand the existing *Own words* section in place. Put
public lines in a separately labelled section using the already admitted
dialogue rows. Preserve §5.3's portrait and four need cells. A set persists,
a clear removes it, a null leaves it alone. A reason vanishes on the next
tick. Two lines at one tick retain sequence order. Exercise a script resident
with no report, an empty rule template and a backward seek. No speech derived
from self-reports. Closing the sheet restores focus and camera.

**Budget and captures.** A budget. Capture open and collapsed at 216 in both
languages, the adjacent tick and a narrow empty state. Use existing fixtures
when the local pilot is unavailable. [Study](evidence/VIS-01/own-words.webp).

### 2 · VIS-03 · Index interruptions in Debug

**Branch** `task/VIS-03-event-index` · **A** · Independent.

**Files** `src/panels/{EventList,EventIndex}.tsx`, `src/panels/eventView.ts`,
`src/styles/drawer.css`, `tests/debug-mode.test.mjs`, `tests/capture-debug.py`.

**Build and accept.** Filter the existing event list by actor and by public
event type. Offer distinct shapes for speech, failure, stop and death. Group
crowded marks into a keyboard-openable list with an accessible name and exact
tick. Selecting it seeks once and opens the existing raw row. Preserve all
same-tick rows in sequence order and make the active filters visible.
Check empty and one-tick files, no actor, repeated events, the last tick and
a reload. Preserve the Watch seek marks and the current failure filter.

**Budget and captures.** A budget. Capture the busiest range, a same-tick
selection and a narrow keyboard view. [Study](evidence/VIS-01/event-index.webp).

### 3 · VIS-04 · Build the three-piece shore

**Branch** `task/VIS-04-tideline` · **B** · Reuse the biomes kit read-only.

**Files** `tools/blender/lands/**`, `specimens/clay/lands.{glb,record.json,catalogue.json}`,
`kits-lands.html`, `src/kits/lands/**`, `tests/kit-lands{.test.mjs,-capture.py}`.

**Build and accept.** Add the pool, split stack and kelp to the complete lands
kit alongside desert and wetland. Keep all old catalogue rows and views.
Place the pool only inside sand with its existing border levels. Test all four
turns against neighbouring swatches and both sides of a shoreline. Repeat a
fixed shore seed. Reject an over-budget copy with the existing builder and
check all three distance names. No green kelp should become a pickup.

**Budget and captures.** B budget. Pool 400 / 120 / 24 per tile, rock and plant
3,000 / 800 / 45 each. Capture the individual plates, the
[16 × 16 shore](evidence/VIS-01/kit-coast.webp), the densest repeat and an old
wetland edge with `kit-lands-capture.py`.

### 4 · VIS-05 · Compare event and memory

**Branch** `task/VIS-05-memory-lens` · **A** · Needs the snapshot decision and
a bound inspection archive. No dependency on the pilot tour.

**Files** `src/features/v2-inspection/{Viewer,MemoryLens}.tsx`,
`src/features/v2-inspection/memoryLens.ts`, `src/App.tsx`,
`src/styles/inspection.css`, `tests/v2-inspection.test.mjs`,
`tests/watch-public-boundary.test.mjs`, `tests/capture-showcase.py`.

**Build and accept.** Inside Debug, pass the loaded public events alongside
the already verified inspection. Let the observer choose the resident and
snapshot. Pair an intention with an action only when the resident and explicit
turn keys agree. Retain event ID, record ID, store version and all three times.
Use the existing attribution path for an adopted citation. A stored intention
alone earns no recall badge. Show multiple candidates, no direct link, missing
inspection and mismatched replay separately. Changing replay clears the pair.
Test two residents with the same tick, a later snapshot and an absent source.

**Budget and captures.** A budget. Capture the [Ella pair](evidence/VIS-01/memory-lens.webp),
a missing link, a refused archive and unchanged Watch on the same tick.
Keep the production Debug map flat. The plate uses a Watch crop for context.

### 5 · VIS-06 · Replay four ridge bookmarks

**Branch** `task/VIS-06-ridge-tour` · **A** · Needs agreement on the local
replay and tour entry. Use the four keys above, independently of VIS-03.

**Files** `src/shell/{WatchShell,RidgeTour}.tsx`, `src/watch/ridgeTour.ts`,
`src/i18n/watch.ts`, `src/styles/watch-detail.css`, `tests/ridge-tour.test.mjs`,
`tests/capture-watch.py`. If a digest is needed from the already loaded bytes,
`src/App.tsx` may pass it through after VIS-05 releases that file.

**Build and accept.** Bind the tour to the verified LR-04 off export digest in
the handoff. Load it locally. Reuse payload text and recorded listener joins.
Offer no tour for another file. Seek, then reveal the current caption. Going
back hides later stops again. Stop at the recorded death. Test cancel, load
replacement, no listener, reduced motion, a different export with the same
run name and no tour controls on ordinary replays. Use existing test fixtures
for the matching logic. No pilot export enters the repository.

**Budget and captures.** A budget. Use cached frame crops or plain tick links,
never simultaneous scenes. Capture [216](evidence/VIS-01/ridge-tour.webp),
the final frame and a backward seek in both languages.

### 6 · VIS-07 · Join a pier to a drying yard

**Branch** `task/VIS-07-float-line` · **B** · Uses town shapes read-only.

**Files** `tools/blender/village/**`, `specimens/clay/village.{glb,record.json,catalogue.json}`,
`kits-village.html`, `src/kits/village/**`, `tests/kit-village{.test.mjs,-capture.py}`.

**Build and accept.** Register both as instancable street pieces. Put two deck
sections end to end. Check the join, ground contact, all four turns and a clear
rack silhouette beside Hana. At Map keep the hanging curve. Preserve the
existing crossings and market layout. Add no navigation or harvesting flags.

**Budget and captures.** B budget, 1,500 / 400 / 60 each. Use
`kit-village-capture.py` for the [scale figure](evidence/VIS-01/quay-detail.webp),
two joined decks and the [full sheet](evidence/VIS-01/kit-quay.webp).

### 7 · VIS-08 · Bind the world expansion atlas

**Branch** `task/VIS-08-expansion-atlas` · **B** · Choose at least one new kit.
Only include approved, landed sets. The original town kit supplies the houses.

**Files** `kits-atlas.html`, `src/kits/atlas/**`, `tests/kit-atlas.test.mjs`,
`tests/kit-atlas-capture.py`. Use the existing Vite dev-only page convention.
Do not change the production input list.

**Build and accept.** Rebuild [Corkline Bay](evidence/VIS-01/atlas.webp) from
the kit catalogues as a seeded set of placements. Show a permanent non-replay
heading, scale, chapter list, chip legend and the selected piece's owner
question. A missing chapter leaves a complete layout. Test the single-kit
case, the all-selected case, zero uncovered seams and identical placement
lists for the same seed. No imports from the replay store. No atlas code or
kit file in the production output.

**Budget and captures.** B budget, no new mesh. Count instances plus every
pass and record peak triangles, calls and frame times. Capture each stop,
day and night, the seam behind the pier and a single-chapter layout.
If a camera is over budget, report the failing placement list before proposing
a density change.

### 8 · VIS-09 · Leave one wedge missing

**Branch** `task/VIS-09-sunken-court` · **B · wild** · Needs approval for a
static ruin study. If selected with VIS-08, land this kit before its chapter.

**Files** `tools/blender/biomes/**`, `specimens/clay/biomes.{glb,record.json,catalogue.json}`,
`kits-biomes.html`, `src/kits/biomes/**`, `tests/kit-biomes{.test.mjs,-capture.py}`.

**Build and accept.** Put the ring and fixed dial on a separate optional
sandbar board. Keep both out of standard scatter selection, island exports
and the ordinary stress mix. Check an open wedge at Map, a visibly stationary
pointer across hours, Y contact on all six copies and unchanged existing
seed layouts. Compare the production island rebuild in scratch against the
baseline. No timekeeping, submerged-state switch or weather.

**Budget and captures.** B budget, 3,000 / 800 / 45 each. Use
`kit-biomes-capture.py` for a [day/night sheet](evidence/VIS-01/kit-court.webp)
and dedicated dense placements. Retain the unmodified stock case as a control.
