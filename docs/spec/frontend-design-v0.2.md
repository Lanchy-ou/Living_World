# Living Island — Frontend Design Spec v0.2 (clay diorama viewer)

> **Frozen (owner, Gate 3, 2026-11-30), task SPEC-01**, after the independent review
> SPEC-01R. The owner decided D1–D9 on 2026-11-30 (section 14). This spec governs the
> production viewer for v2 runs; any change goes through the change-request steps.
>
> **Relation to earlier specs.** `frontend-design-v0.1.md` (pixel-art Canvas viewer) and
> `p1-replay-frontend-v0.1.md` are not edited. For v2 runs this spec replaces v0.1 §1–§6 and
> §8 and P1 FE-04, §4.1, §4.3 and §4.4 as listed in section 13; P1 §4.2 (playback) is kept.
> The replay wire format, version handling, validation and the Watch/inspection boundary are
> specified in `display-envelope-v0.2.md` (DE-02), which replaces the interface contract's
> replay and event rules for v2 runs; this spec only says how those recorded values are shown.
> The rendering decision is ADR 0015, which supersedes ADR 0005.
>
> **Sources.** Owner decisions in `docs/tasks/post-p3.5/ART-00.md`, `ART-01.md` and the owner
> decisions in `DE-01.md`; accepted studies SL-02, CH-00, CH-01, ENV-01, UI-01, UI-02A, UI-02B
> and the integration study INT-01 (cards and evidence under `docs/tasks/post-p3.5/`; INT-01's
> notes and token source at `demos/visual-demos/viewer-int/` on branch
> `task/INT-01-integrated-viewer`, accepted revision `724ce2c`); the review `SPEC-01R.md`;
> reference notes in `art-references.md`. INT-01 ran on a hand-made fixture, not on a
> recorded run; where it supplied values the envelope does not record, this spec says so.

**Goal:** a viewer in which an observer can, at a glance, see the island, where each resident
is and what they are doing, and then read exactly what residents said, what they agreed and
what actually happened, in time order, without the viewer adding any rule, fact or
interpretation that the run did not record (except the labelled display rules of §8).

## 1. Principles

1. **Observation tool first.** The island is the hero; the interface is quiet by default and
   shows detail on demand. It is not a game HUD.
2. **Exact meaning.** Residents' own words, world records, promises and physical transfers
   never look alike, and colour is never the only cue (§6.3).
3. **Read-only.** The viewer displays recorded values. It computes no legality, outcome or
   resource change, predicts nothing and fills no gap (§9).
4. **One design everywhere.** Map figures, portraits and expression art come from one
   character design per resident (CH-00 sheets, CH-01 models).
5. **Judge the running view.** Concept art and Blender renders inform; only captures of the
   running viewer at real sizes decide acceptance (§12).

## 2. Visual direction: soft clay diorama

Chosen by the owner on 2026-11-30 (ART-00) after comparing SL-01 and SL-02; environment
refined in ENV-01, residents in CH-01.

### 2.1 World

- **Shapes:** rounded, inflated forms without hard facets. Trees are soft puffs or lobed
  crowns on short trunks; rocks are smooth pebbles and boulders; the cave is a soft mound
  with a deep rounded mouth; the coast is a rolled clay bank.
- **Material:** matte modelling clay with a fine grain and ridge stamp, baked contact
  occlusion, slightly warm, muted pigments. Water reads as clear resin tinted by depth, with a
  lip at the shoreline.
- **Legibility at island distance:** the terrain classes differ in value, not only hue
  (ENV-01 measured greyscale medians, woods 92 → beach 218). The spring, the cave mouth and
  every fruit tree, including an empty one, are findable at a glance, by day and at night.
- **Daylight** follows the recorded clock (§4.6).
- **No implied rules.** **Amended by CR-MT-02 (2026-12-12), signed by the owner 2026-12-12**. Without relief data the island top is flat
  and the bank at the shoreline is the only relief. With `terrain/0.1`, Watch draws recorded heights (§4.1). Props appear only
  on terrain where they cannot be mistaken for a resource, obstacle or new terrain (ENV-01 coast props: beach and coastal rock only).

### 2.2 Residents

- Models: CH-01 `residents-clay.glb`, built by a deterministic Blender script from the CH-00
  sheets (silhouette IoU ≥ 0.85 in front, side and back).
- Proportions: head about one third of the height, as in the sheets (D3). Head size stays a
  single build parameter.
- Identity cues: Ella short dark-brown hair, rust shirt, strap; Mia side braid over the right
  shoulder with a yellow tie, teal tunic and belt; Ryan chestnut curls, grey-blue shirt with a
  stand collar, about 5% taller. At the mid distance (about 20–30 px tall) residents are told
  apart by silhouette, colour and letter tag.
- Faces: a separate decal surface on a fixed head; five painted moods per resident (calm,
  happy, hungry, tired, worried) keep one face. Which mood the card shows is decided by §8.1;
  map figures and small portraits use the neutral face.
- At the 45° map pitch hair hides most of the face, so expressions are shown in the card and
  map state uses pose, icons and tags (§5.2).
- Residents without a CH design (other runs) get a neutral clay figure with a distinct shirt
  colour and letter (D7).
- Carried items (§4.3): the canteen is a separate node of the resident asset, not sculpted on
  the body. INT-01 kept the flask sculpted on Ella; the production asset splits it out.

## 3. Rendering approach

Three.js (WebGL 2) with an orthographic map camera; text and controls are DOM elements
layered above the canvas so they are never blurred or scaled. See ADR 0015.

### 3.1 Cameras

- **Map camera:** orthographic, fixed pitch 45° and yaw 28°, no rotation (D5). Continuous zoom between the whole island and
  a close view; named stops Island (fits the island), Mid (15 tiles high) and Close (6.5 tiles high). Pan is clamped so the
  island stays in view. Zooming at a point keeps that point under the cursor. Follow is opt-in per resident and ends when
  the observer pans, zooms or changes selection (v0.1 §4 rules). **Amended by CR-MT-02 (2026-12-12), signed by the owner 2026-12-12**.
  Only **Follow Ella uphill** opens in Close with the camera following Ella. Imports open at Island with follow off, even for the same file.
- **Portrait camera:** a long-lens perspective view at low pitch for the resident card,
  framing one resident; other residents are hidden in that view.
- **Lens:** a tilt-shift blur whose strength follows distance: on at Mid and Close, off at
  Island (D8), off in Debug, in the portrait and under `prefers-reduced-motion`. Text and
  markers are never blurred.

### 3.2 Assets and pipeline

- Every model is built by a deterministic Blender 5.2 script in the repository and exported
  as GLB; two builds give the same SHA-256. No third-party models, no generation services.
- Colours come from runtime palettes or baked vertex pigments where possible.
- An asset record lists each GLB with its script, SHA-256, triangle count and licence
  (project original); a test checks the committed GLB hashes against the record.
- The island's scatter is drawn from `island.glb`, a production file built by its own
  Blender family (`tools/blender/island/`) from the temperate sculpts of the landform kit
  (ART-05), which it imports read-only. It holds only the pieces Watch places. A tree's
  Mid copy keeps at most 500 triangles there (the kit's keep up to 800); every other
  copy is the kit's. Watch never loads a dev-only kit file (`biomes.glb`, `town.glb`).

### 3.3 Budgets

- Island view at 1600 × 1000, DPR 1: at most 400,000 triangles and at least 60 fps on an
  integrated GPU (reference: Intel Iris Xe, Chrome), while playing at the fastest production
  speed, 16 recorded ticks per second (§5.1). Measured with a named recorded replay (CV-T09).
- Fixture evidence: INT-01 measured 316,125 triangles, 48 draw calls and 133 fps with the clay
  residents, cards and lens while advancing 16 fixture minutes per second. That is slower than
  16 ticks per second on a ten-minute tick (160 world minutes per second), so CV-T09 must
  re-measure in production.
- Each resident: at most 15,000 triangles (CH-01: 11–14k).
- Distance detail: simplified scatter at island distance, full detail at Mid and Close.
- The 400,000-triangle budget holds at every camera stop, not only at Island (owner,
  2026-12-10, FE-07 Gate 3). It is measured as the most triangles of any frame while
  playing at 16 ticks per second, so it includes frames in which the sun's shadow map is
  drawn again. FE-07 checks Mid and Close over a grid of places on the showcase map.
- Scatter casts its shadow from its `_map` copy at every stop. Drawn scatter is limited to
  the ground the frame can show; shadow casters to the wider ground a shadow can fall from.

## 4. From recorded data to the scene

**Amended by CR-MT-02 (2026-12-12), signed by the owner 2026-12-12**

Watch reads one portable file (DE-01 D2) with the recorded physical projection (D5),
public events and dated self-reports. It accepts `display/0.2`, `display/0.3` or the
opt-in `terrain/0.1` wrapper around `display/0.3`. Field names and semantics follow
`display-envelope-v0.2.md` as amended by `display-envelope-v0.3.md` (§7 for versions
and refusals). Inspection (IA) data is never needed to draw the scene; it
is an optional Debug input (§5.5).

### 4.1 Terrain

- Map input is validated at import by the envelope: `MapRow` admits only the nine terrain
  symbols and the legend is fixed, so an unknown symbol fails import with a message and the
  previously loaded replay and tick stay (CV-T01). The renderer only sees admitted maps.
- **Amended by CR-MT-02 (2026-12-12), signed by the owner 2026-12-12**. Without relief the island
  picture is a deterministic function of `map.rows`. With a validated `terrain/0.1` file,
  Watch also uses `relief.elevations`. At each land tile centre the ground height is the
  recorded integer level times 0.42 tile units (provisional display scale). Watch
  interpolates between centres and fades the relief at the bank, ignoring sea elevations.
  At every tile centre the drawn class equals the recorded class; between centres colours
  blend along smooth contours (ENV-01 rework).
  - On slopes, props and residents' contact shadows follow the ground. When the observer
    enables follow, the camera targets the ground height at the resident's position.
    Watch fits each boot to the surface for standing and walking figures. It animates
    strides only along chained recorded moves with reduced motion off. On a slope such
    a walking figure also leans with the grade and sways slightly; its vertical motion
    stays within the §4.3 bob limit. Work and lying poses keep their original shapes at
    ground height.
  - Debug keeps the flat tile view.
- Scatter is placed by a seeded hash of the map only, never from a run's paths, so the same
  map always looks the same. It uses the landform kit's temperate pieces (§3.2):
  - Woods: a conifer or broadleaf tree on nearly every tile, drawn larger than the kit
    draws it so that the crowns close into one canopy; low undergrowth (bushes, tall
    grass) only where no crown stands.
  - Rock: boulders and small rocks. Grass: tall grass and flowers, and bushes on grass
    beside woods. Damp moss: close-set tall grass, so that it reads as a damp patch of long
    grass. Beach: a few small rocks, and reeds only on beach that touches the sea.
  - Nothing on a landmark tile or within 0.8 tiles of a landmark's centre, and no tree
    within 1.6 tiles of one: a glade keeps every fruit tree, the spring and the cave in view.
  - No decorative tree may be taken for a fruit tree: the kit's pieces with a light
    yellow-green crown (`broadleaf_b`, `broadleaf_small_a`, `bush_c`) are not used.
  - No fallen wood: a fallen log could be read as deadwood, which is a resource (§2.1;
    owner, 2026-12-10).
- Ground: beach, grass and woods take the kit's clays of sand (`#E2C99F`), grass
  (`#8FA575`) and forest floor (`#64633F`); sea bed, rock, spring ground and damp moss keep
  their own, because the kit has no matching cover. The island is still drawn by the field
  renderer (pigments, smooth contours, rolled bank), not by cover meshes.
- Scatter is decoration: when a resident's displayed pose (upright, walking or lying)
  intersects a scatter mesh, that mesh is faded out for that frame and restored afterwards.
  Terrain colours and landmarks never move or fade.
- Landmarks (fruit trees, spring, cave) stay on their recorded tiles. A resident on a
  landmark tile is drawn at that landmark's stand point on the tile edge facing the camera;
  a sleeper lies along that edge. Two or more residents on a landmark tile use the shared-tile
  offsets (§4.4) around the stand point. Recorded coordinates are never changed; only the
  drawing position within the tile is.

### 4.2 Fruit trees and ground items

- Each fruit tree is one mesh and seed. Visible apples = min(recorded `stock`, 8), revealed in
  a fixed spread order; the badge shows the exact stock. A tree with zero stock keeps its
  identity.
- Ground fruit and the ground canteen are drawn at their recorded tiles with exact quantities;
  a pile shows up to 3 apple models.

### 4.3 Residents and motion

- Position, alive flag, needs, carried fruit, canteen servings and active action come from the
  current frame.
- Carried items: visible hand apples = min(`fruit_count`, 2); the card shows the exact count.
  The canteen node is shown on a resident exactly while that frame records
  `canteen_servings` for them (zero means an empty canteen in hand; null means not held), so a
  canteen that changes holders appears on the new holder at that frame.
- Walking: between the previous and current recorded tiles, the figure follows the tick's
  `resident_moved` events (`from`, `to`); without a chaining record an adjacent move is a
  slide and any other move a jump (v0.1 §3.4). Facing follows the recorded displacement and
  otherwise keeps the last displacement.
- Social turn: only on a tick that records a public utterance. The speaker turns partly
  towards the addressee (if any) and each recorded listener (`utterance_heard`) partly towards
  the speaker, keeping 55% of the angle to the camera (INT-01). The turn lasts for that tick's
  display only; there is no sustained listening pose, because none is recorded. Speech during
  another action does not change that action's pose.
- Presentation: only a walking figure bobs, at most 0.035 tile; a contact shadow follows the
  pose. Playback interpolates within a tick for movement only; records, inventory and text
  change on whole ticks.
- Sleeping residents (active action `sleep`) lie on their back, centred on their tile unless a
  landmark stand point applies; dead residents become a greyed figure lying down with an "×"
  tag (corpses from the frame).

### 4.4 Shared tiles

Residents on one tile are drawn apart with distinct tags at fixed offsets; a corpse keeps its
tile and a non-colour mark (v0.1 PF-T03 cases carry over to CV-T04b).

### 4.5 Speech on the map

A resident shows at most one bubble: its latest public line emitted at or before the current
tick, for 3 ticks after that tick. The bubble follows §5.4's rules for text: nonempty text is
quoted verbatim; an empty rule or fallback line shows its localized template with a
"template" label; an empty model line shows the act only (no quote). Failed speech and
self-reports never appear on the map. A self-report at decision tick *t* never causes a bubble
before the line's emission at *t+1*.

### 4.6 Time of day

The day/night text uses the recorded clock interval (`day_start_hour`, `day_end_hour`).
Lighting blends between night and day palettes over one hour of world time before
`day_start_hour` and after `day_end_hour` (a visual transition only; it is not a recorded
dusk). This replaces v0.1's binary night tint (§13).

## 5. Interface

UI direction chosen by the owner on 2026-11-30 (ART-01): **UI-02B "Tabletop cards"** as the
structure, with **UI-02A's typography**. INT-01 is the integration reference.

### 5.1 Watch layout and playback

- The island fills the stage. Nothing permanent covers its centre.
- Top left: product mark and run name. Top right: Watch/Debug switch and 中文/EN.
- Right: the dialogue card stack (§5.4), collapsible, showing the two newest records up to
  the current tick in reading order (newest at the bottom); older records unfold above.
- Bottom left: the roster as small portrait cards with letter and name.
- Bottom right: map controls (Island, Mid, Close, zoom).
- Bottom bar: clock (day, time, day/night), play/pause, step back and forward by one recorded
  tick, speeds 1, 2, 4, 8 and 16 recorded ticks per second (P1 §4.2 kept), and a seek bar over
  the run's recorded ticks. Playback visits every recorded tick in order. Marks for talk,
  agreement and delivery use distinct shapes; close marks fan out with fine lines so each
  stays selectable; selecting a mark seeks to its tick. Watch shows marks only for events up to the current
  tick; Debug shows the whole run's index (D9).
- **Amended by CR-MT-02 (2026-12-12), signed by the owner 2026-12-12**. During `terrain/0.1`
  playback, Watch advances at most one recorded tick per animation frame. If another
  tick is already due, it schedules the next tick one interval from that frame.
  Debug and plain display files keep their interval timer.
- Opening a panel never resizes the map or moves the camera; selecting a resident never moves
  the camera or pauses playback.

### 5.2 Cues on the map

- Every resident has a letter tag. Next to it, small outlined icons show the current activity,
  a low need (§8.2) and carried items.
- Collision rule (INT-01): a resident's letter, icons and optional bubble form one group.
  Around every visible projected head centre, a square with a half-extent of 0.30 tile at
  camera scale (0.60 tile wide) is reserved, as are the screen bounds of controls and panels.
  In roster order, each group tries above its head, then below, then to its preferred side
  (residents at even roster positions prefer left, odd positions right), then searches
  vertically in 24 px steps; groups keep at least 4 px apart and stay inside the viewport. A
  fine leader line joins the group to its head. A head off screen, or a group with no free
  place, shows no pin. The rule is deterministic for a given frame, camera and window size.
- Icons follow one set (UI-02B: 24-unit grid, 1.9-unit stroke, single ink) and read at 16 px
  and in greyscale.

### 5.3 Resident card

- Card anatomy from UI-02B: letter and title band, portrait window, name and controller (model
  or rule resident, from `residents[].control`), the expression caption "based on needs"
  (§8.1), four need cells with icon and recorded value, current action footer.
- Beside it: carried items as tokens; the resident's own words; the other residents as small
  cards.
- Own words (from `self_reports`, up to the current tick): the **intention** is a dated state —
  a row with `intention.set` starts it (shown with its tick), a row with `intention.clear`
  ends it, a null intention leaves it unchanged; the **reason** is shown only for its own
  decision tick and with that tick. Words are shown exactly as recorded. Seeking backwards
  restores the earlier state.
- Debug adds the v1 diagnostics that P1 §4.3 required: the resident ID and tile, each need as
  a bar from `condition_bounds` with its raw value and change since the previous tick, the
  active action's intent ID, start tick and remaining ticks, and this tick's events for the
  resident.
- Styling is softened from a game character card towards an observation file while keeping
  the card anatomy (D2), on a pale paper backdrop that matches Watch (D1).

### 5.4 Dialogue record

- **Threads.** Addressed lines are grouped into pair threads by speaker and addressee from the
  spoken row; a thread header shows the two residents and the ticks of its first and last
  public lines. Broadcasts (null addressee) stand alone. No session IDs or place names
  (DE-01 D4). Lines are ordered by tick and then `seq_in_tick`; chronological everywhere,
  newest at the bottom. Only rows up to the current tick appear.
- **Listeners.** Each line lists the residents who actually heard it, joined from
  `utterance_heard` by `utterance_id`. An addressed line can have zero listeners; the
  addressee is not assumed to have heard it.
- **Spoken text** (`utterance_spoken.payload.text` with `speech_origin`):
  - nonempty text, any origin: quoted verbatim in the handwritten face, never translated;
  - empty text from a rule or fallback origin: a localized template built from
    `speech_act` and `terms`, in the typed face, labelled "template";
  - empty text from a model origin: no quote at all; only the act and terms are shown.
  The act and the terms are always shown outside the quote, also in reply previews.
- **Terms** (`payload.terms`, on proposals and agreements), typed face, as a lined slip:
  promisor → promisee (`promisor_id`, `promisee_id`), the due tick when present, and the
  `what` variant: give an exact item or an archetype and quantity; return an item; be at a
  position; or contribute work to a process for a number of ticks. The direction is read from
  the roles; a request can make the addressee the promisor.
- **Replies.** `in_reply_to` resolves to the exact earlier line; the preview shows that line
  under the same text rules (an empty template stays a labelled template).
- **Agreements** (`agreement_accepted`): stamp treatment, labelled "promise made at tick t",
  linking the proposal and the accepting line, with the terms. No status: the export never
  evaluates fulfilment.
- **Deliveries** (`item_transferred` with `via = "give"` and two `held` endpoints): receipt
  treatment, labelled "item handed over"; giver and receiver from `payload.from.id` and
  `payload.to.id`; item and quantity. It never claims to fulfil an agreement (DE-01 D4).
  Other transfers (pick up, drop, death drop) are described as such in the event list and are
  not delivery marks.

| Entry | Typeface | Treatment |
| --- | --- | --- |
| Verbatim line (any origin, nonempty text) | Handwritten | Quote, speaker → addressee, listeners |
| Template line (empty rule or fallback text) | Typed | "Template" label, localized act and terms |
| Act-only line (empty model text) | Typed | Act and terms, no quote |
| Terms slip | Typed | Lined slip with roles, due tick, `what` |
| Reply preview | As the quoted line | Inset above the reply |
| Agreement | Typed | Stamp band, "promise made at tick t" |
| Delivery | Typed | Perforated receipt, "item handed over" |
| Own words (card) | Handwritten | Intention state and dated reason (§5.3) |
| Failed speech (Debug only) | Typed | Dashed card, "speech the system recorded as failed" |

### 5.5 Debug mode and inspection

- Debug adds: resident IDs, tile coordinates, a terrain grid overlay, the §5.3 diagnostics, the
  event list with raw JSON on demand, the resources view and the legend (v0.1 drawer). Event
  filters: by resident, and a "failures" filter that selects `action_failed` and
  `action_stopped` (v2 replaces the retired `action_interrupted`). The lens is off.
- Inspection is a separate, optional directory the observer attaches in Debug, accepted only
  when it is bound to the loaded replay (DE-02 "Publication and optional inspection"). Without
  it, or if it does not match, Debug shows "no inspection loaded" and Watch is unaffected.
- With matching inspection: failed speech (DE-01 D3) comes from the committed submission joined
  with the same speaker's feedback one boundary later that carries a failure code and a null
  utterance ID; when the join is missing it is shown as unresolved, never guessed. A cited
  memory is attributed to the resident through the adopted attempt and its verified sent
  part. Prompts, rejected outputs and other private material are never shown in Watch.

### 5.6 Detail views

Resident card and dialogue record open over a full-stage pale paper sheet that leaves only a
trace of the island behind it (D1; INT-01). Back returns to Watch at the same camera.

## 6. Typography and tokens

### 6.1 Fonts (owner decision, font set ③)

| Role | Chinese | Latin |
| --- | --- | --- |
| Residents' own words (verbatim speech, own words) | Xiaolai SC (小赖字体) | Shantell Sans |
| World records (templates, terms, agreements, deliveries, times, values) | Noto Serif SC | Courier Prime |
| Interface (controls, labels) | Noto Sans SC | Nunito |
| Headings | Noto Serif SC, bold | Fraunces |

All are SIL OFL 1.1, bundled with the viewer as sliced woff2 files with `unicode-range`, with
their licence files, served from the viewer's own origin. INT-01 used
`cn-fontsource-xiaolai-sc-regular` 1.0.2 and `@fontsource/*` 5.3.x, weights 400 (plus 700 for
Noto Serif SC and Nunito, 600 for Fraunces): about 22.4 MB of woff2 across all ranges, of
which a browser fetches only the ranges that visible text uses.

### 6.2 Sizes

Chinese body text at least 15 CSS px; resident speech at least 17 px in the dialogue record;
numbers in tabular figures.

### 6.3 Colour and contrast

- Palette and tokens: the token source is INT-01's `viewer-int` theme at `724ce2c` (the UI-02B
  token table with a pale paper sheet instead of the dark mat). The production port moves those
  values into one theme module; that module is normative once this spec is frozen.
- Resident accent colours come from their shirts (Ella `#a4543b`, Mia `#2e6464`, Ryan
  `#5f7689`), always paired with the letter.
- Body text contrast at least 4.5:1; the nine entry treatments of §5.4 stay distinguishable in
  greyscale.

## 7. Languages

Interface text in Chinese (default) and English, switchable at any time. Nonempty text written
by a resident is shown as recorded in every interface language. Templates, acts and terms are
localized from their structured fields.

## 8. Display rules that interpret recorded values

These are display rules, not world rules: they change nothing, are documented here and are
labelled on screen.

### 8.1 Expression on the resident card

Owner decision (2026-11-30): the card may show an expression derived from recorded needs,
labelled "based on needs", never presented as the resident's feeling. Rule, first match:
health or hydration low → worried; else satiety low → hungry; else stamina low → tired; else
calm. "Happy" has no recorded source and is never selected by the rule.

### 8.2 Low-need marks

A need cell and the map cue mark a value as low under §8.3.

### 8.3 What "low" means (D4)

- With recorded thresholds (after DE-03): a need is low when its value is **at or below** the
  run's configured urgent threshold (`agents.urgent_satiety_below`, `urgent_hydration_below`,
  `urgent_stamina_below`; starter-v1: 3000, 3000 and 2500 on the 0–10000 scale), matching how
  the world counts a downward crossing (WAP §5.3). Health has no configured threshold, so
  health is never marked low and never selects "worried".
- Before DE-03: display constants as fractions of `condition_bounds` — health, hydration and
  satiety below 30% of the range, stamina below 40% — labelled "display constant" in Debug.
  DE-03 makes the thresholds a required member of `display/0.2` (the format has not been
  released), and the constants are then removed; there is no capability switch.

## 9. What the frontend does not do

v0.1 §6 is kept, amended only by §8: no legality, physiology, resource change or outcome
computation; no prediction; no gap filling; memoisation only; display state limited to camera,
selection, filters, open panels, playback and language. In Watch, everything shown at tick *t*
reads recorded data up to *t* only (scene, cards, stack, bubbles, inventory, own words and
seek-bar marks, D9). Nothing is saved or sent anywhere.

## 10. Accessibility

Colour is never the only cue (letters, icon shapes, mark shapes, typography). Body text
contrast at least 4.5:1. All controls are buttons or inputs with accessible names; tags and
cues expose resident, activity, low need and items to assistive technology. Under
`prefers-reduced-motion`: no lens, no bobbing, no camera easing.

## 11. Layout stability

The page never scrolls; the two bars have fixed heights; panels overlay the map. Supported
sizes: 1600 × 1000 and 1280 × 800 (the sizes verified so far); a smaller minimum is not
supported until it is verified.

## 12. Acceptance checks

| ID | Check | How |
|---|---|---|
| CV-T01 | Envelope handling and refusals per `display-envelope-v0.2.md`, including an unknown map symbol; a refusal keeps the loaded replay and tick | automated |
| CV-T02 | On admitted maps, the drawn class at every tile centre equals the recorded class | automated |
| CV-T03 | Fruit trees: visible apples = min(stock, 8) and exact badge, tested at 0, 8 and 9; same mesh at every stock | automated |
| CV-T04 | Residents at their recorded tiles at rest; landmark stand points; a sleeper and two residents on a landmark tile; a recorded walking segment through woods; scenery faded on intersection; landmarks and recorded coordinates unchanged | automated |
| CV-T04a | Carried items: hand apples min(fruit_count, 2) at 0, 2 and 3; canteen shown exactly while recorded, including zero servings and a change of holder | automated |
| CV-T04b | Shared tiles, a corpse and a dropped canteen and fruit pile are visible and distinguishable (v0.1 PF-T03 cases) | automated |
| CV-T05 | Dialogue on DE-02's `dialogue.json` and more: verbatim nonempty rule line, empty rule and fallback templates, empty model line (act only), zero-listener addressed line, reply previews, same-tick order, pair first/last ticks, broadcasts apart, a non-item proposal (`be_at`), a request with the addressee as promisor, an agreement followed by an independent delivery, a pick-up that is not a delivery | automated + review |
| CV-T05a | Own words: set, clear, reason-only and continue rows; seeking forwards and backwards; a report at *t* does not show a bubble before *t+1* | automated |
| CV-T06 | Watch DOM and timeline contain no IA-only field values (checked by field, using distinguishable private sentinels, since a public quote may legitimately also occur in IA); Debug with absent and with mismatched IA stays usable and shows "no inspection loaded" | automated |
| CV-T07 | Cue collision rule at every tick of a recorded busy window: all expected pins visible, no overlaps, none covering a head | automated |
| CV-T08 | §8 rules: values just below, at and above each threshold (recorded and constant), two low needs at once (precedence), health-only low on both sides of DE-03; labels present | automated |
| CV-T09 | Budget at 1600 × 1000, DPR 1, reference GPU, playing a named recorded replay at 16 ticks per second, sampled over 6 s; playback visits every recorded tick | measured, recorded |
| CV-T10 | zh and en at both supported sizes: no overlap, no clipped text, contrast | automated capture + review |
| CV-T11 | Greyscale: the nine entry treatments and the map cues are distinguishable | capture + review |
| CV-T12 | Font files load from the viewer's own origin only; no request to any other origin | automated |
| CV-T13 | Determinism: the same tick and camera render the same state; no `Math.random` | automated |
| CV-T14 | No game logic; contract and generated files untouched by UI tasks | Gate 2 |
| CV-T15 | A real v2 showcase run loads and plays end to end | manual, recorded |
| CV-T16 | Recognition at real sizes, by day and at night: landmarks findable at Island distance; residents told apart at Mid; faces readable in the card | capture + review |
| CV-T17 | Interaction: selection never moves the camera or pauses playback; follow ends on pan, zoom or reselection; seeking back hides later words, hearings, own words, transfers and seek-bar marks in Watch, while Debug lists the whole run (D9) | automated |
| CV-T18 | D6 flat Canvas debug view loads the same replay; D7 neutral figure for an unknown resident; D8 lens on at Mid/Close and off at Island; reduced motion disables lens, bob and easing | automated + review |
| CV-T19 | Debug functions kept from P1 FE-02: event list with resident and failure filters (`action_failed`, `action_stopped`), raw JSON, resources view, legend, §5.3 diagnostics | automated |
| CV-T20 | Asset record matches committed GLB hashes | automated |

## 13. Change set against v0.1, P1 and the interface contract

| Item | Disposition |
|---|---|
| v0.1 §1 Visual direction (pixel art) | Superseded by §2. |
| v0.1 §2 Canvas 2D, no dependency | Superseded by §3 and ADR 0015; the Canvas renderer stays as a flat Debug view (D6). |
| v0.1 §3 Asset interface (sprites, tile scaling) | Superseded by §3.2 and §4. |
| v0.1 §3.4 Facing and motion | Kept in substance (§4.3); social turns and bobbing added as presentation. |
| v0.1 night tint (binary) | Replaced by a one-hour visual transition around the recorded day hours (§4.6). |
| v0.1 §4 Layout | Superseded by §5; stability, selection and follow rules kept (§3.1, §5.1, §11). |
| v0.1 §5 Data mapping | Superseded by §4 and §5 against `display/0.2`. |
| v0.1 §6 Does not do | Kept, amended by §8 (§9). |
| v0.1 §8 Acceptance | Replaced by §12; PF-T03 cases → CV-T04b; motion parts of PF-T06 → CV-T04; PF-T11 → CV-T09. |
| P1 FE-01 to FE-03 | Kept; FE-02's debugging functions are checked by CV-T19. |
| P1 FE-04, §4.1 | Superseded. |
| P1 §4.2 Timeline and controls | Kept: speeds 1–16 recorded ticks per second, step and seek by tick (§5.1). |
| P1 §4.3 Panels | Replaced by the card (§5.3); raw values, bars, change since the previous tick and action timing move to Debug (§5.3). |
| P1 §4.4 Events and debugging | Kept in Debug (§5.5); the failure filter maps to `action_failed` and `action_stopped`. |
| P1 §2 Replay data and validation; P1 fixtures for v2 runs | Replaced by `display-envelope-v0.2.md` and DE-02's fixtures. |
| Interface contract replay bundle and event rules | Replaced for v2 runs by `display-envelope-v0.2.md` (DE-02). |
| Deliberate interaction changes | Resident panel becomes a card on a paper sheet; event drawer moves to Debug; dialogue stack added; marks on the seek bar (D9). |

## 14. Owner decisions

D1–D9: decided by the owner on 2026-11-30, all as proposed. D9 arose from SPEC-01R.

| # | Question | Decision |
|---|---|---|
| D1 | Detail views on a light backdrop matching Watch, or UI-02B's dark mat | Light (pale paper sheet) |
| D2 | Resident card styling | Soften towards an observation file, keep the anatomy |
| D3 | Resident proportions | Keep head ≈ 1/3 |
| D4 | Meaning of "low" for §8 | Recorded urgent thresholds once exported (DE-03); display constants until then (§8.3) |
| D5 | Map camera rotation | Fixed yaw, no rotation |
| D6 | The old pixel-art Canvas renderer | Keep as a flat Debug view until CV-T15 passes, then decide again |
| D7 | Residents without a CH design | Neutral clay figure with colour and letter |
| D8 | Lens default | On at Mid and Close, off at Island |
| D9 | Seek-bar marks in Watch: only events up to the current tick, or the whole run's marks as a navigation index (shape and time only, no content) | Watch shows marks up to the current tick only; Debug shows the whole run's index |

FE-07 amendment signed by the owner on 2026-12-10 (§3.2 island file, §3.3 budget at every
stop and scatter shadows, §4.1 scatter list and ground clays).

## 15. Known limits

- Expression art exists for Ella, Mia and Ryan only.
- Font files add about 22 MB of woff2 to the distribution, fetched per glyph range.
- A WebGL 2 capable browser is required for the clay view; the flat Canvas view (D6) stays for
  debugging until CV-T15 passes.
- At the 45° pitch hair hides part of the face paint; expressions are read in the card.
- At 1280 × 800 a speech bubble can take more room than the figures; the map shows one line per
  resident and the stack keeps the history.
- The production budget (CV-T09) has not been measured yet; INT-01's numbers are fixture
  evidence.
