# Observation desk

The observer keeps three things within reach on a light oak table. The island plate answers *where*, a tabbed file answers *who*, and a bound notebook preserves *what was said*. The clay scene supplies the colour and scale. Dark green bookcloth, a graphite pencil and the cut edges of paper connect the instruments around it.

## Composition and controls

| Object | Use and construction |
| --- | --- |
| Desk index | An island seal and three stepped file tabs. The active tab exposes its cloth face. Watch/Debug and 中文/EN share the same setting across the desk. |
| Island plate | The full view opens at 14:05. A small paper caption dates the image. Three lenses switch the plate without moving the clock. The map and the notebook take the full available height between the index and ruler. |
| Letter pins and speech | Pins follow the head coordinates measured during each capture. Ella and Mia have outward-facing paper tails, leaving their two figures visible between the tags. Ryan has a lower pin. Each paper carries a name and either a time or a rule-template label. |
| Roster slips | Neutral clay headshots, letters and current actions sit along the water at the bottom of the plate. A slip or a map pin opens that resident’s file. Debug adds the fixture ID. |
| Watch notebook | The open edge reveals a stack of pages, a sewn fold, a ribbon and a pencil loop. Time and speaker share one baseline. Read down the page to the latest entry. The foot of the page opens the pair record. |
| Resident file | Three projecting tabs select the resident. A metal clip holds a portrait print, with the display basis directly under the face. Hatched pencil strokes fill the four need strips. Typed values remain legible independently of the fill. A separate inset holds the self-report. |
| Dialogue spread | The left leaf indexes participants and listeners and carries separate broadcast and transfer records. The right leaf holds the Ella–Mia pair thread in time order. A request is attached to its template, a reply points back to its source, and each detailed speech entry lists its hearers. |
| Measuring ruler | The red cursor sits on the scale. The engraved divisions track minutes and the larger ticks mark five-minute intervals. Select a mark to seek, drag the scale, or focus it and use the arrow keys. Speech, agreement and transfer use a speech outline, diamond and parcel. The left block shows the shared clock and playback control. |

The hash routes are `#watch`, `#resident/ella`, `#resident/mia`, `#resident/ryan` and `#dialogue`. Returning through the resident tab restores the selected file. The ruler spans the first to last public mark plus five minutes at each end (13:35–14:25). Playback advances one fixture minute every 850 ms and stops at the end. The island photograph stays at its captioned time. Speech, action, inventory, self-reports and records follow the ruler.

## Materials and type

| Role | Desk token |
| --- | --- |
| Ground | Light oak `#e0c7a3`, with original long, discontinuous SVG grain. The grain also appears on the wooden ruler. |
| Covers and ink | Cloth `#2b5049`, primary writing `#293d37`, secondary graphite `#536058`. Shaded folds, edges and contact shadows convey thickness. Reading areas have an even paper surface. |
| Paper and pigment | Ledger stock `#fff9e9`, file stock `#fcf5df`, self-report slip `#f3ebca`, oxide-red agreement ink `#813d2d`. The receipt has a perforated margin and toothed edge. |
| Story text | Segoe Print for Latin, KaiTi for Chinese. Rounded pen strokes and an unboxed baseline identify a resident’s words. |
| World records | Consolas for Latin and numerals, FangSong for Chinese. Timestamps, needs and transfers are typeset. Stamps and slips retain their identity in monochrome. |
| Desk lettering | Georgia and KaiTi for large file names. Segoe UI and Microsoft YaHei for navigation and control labels. The Chinese body floor is 15 CSS px. |
| Spacing | 4–8 px within a label, 12–18 px between entries and controls, 16–32 px from the table edge. The watch column takes 26% of the work area within 325–420 px. File and book spreads open up to 1180 px wide. |

The study uses installed Windows fonts. Production candidates to bundle under the SIL Open Font License include LXGW WenKai and Kalam for the written voice, IBM Plex Mono with Noto Serif CJK SC for records, and Noto Sans CJK SC for controls. Chinese wrapping, stroke weight and Latin/CJK baseline alignment need another proof with the chosen production files.

## What selects a face

Only the resident file applies the display rule, in this order.

1. Hydration below the fixture’s `LOW_NEED` threshold of 30 selects the worried face.
2. Otherwise, stamina below 40 selects the tired face.
3. Otherwise, use the calm face.

These thresholds choose an illustration for this study. Ella has hydration 24, Mia has hydration 60 and stamina 80, and Ryan has hydration 65 and stamina 38. The caption reads “Based on needs” / “依据需求值”. The roster and participant prints use the neutral face for identification. The study reads the four numeric needs from `RESIDENTS` and the active action and inventory from `poseAt` and `carryAt`.

## Reading the record

All times, names, terms and speech come from the shared scenario and its bilingual text table. The selected language uses the corresponding fixture wording. Watch follows the fixture log from earliest to latest through the current minute. The pair record keeps the same reading direction within each leaf.

| Entry | Treatment | Fixture source |
| --- | --- | --- |
| Public broadcast | Handwritten words, speaker and broadcast label. Filed separately from addressed exchanges on the spread. | `LOG.kind = utterance`, `addressee = null`, `speaker`, `t`, `text`, `heardBy` |
| Rule template and request | Explicit template label, typed sentence and attached dashed slip with an apple pictogram, transfer direction and quantity. | `rule_utterance`, `text`, `terms.from/to/item/quantity` |
| Reply | Handwritten sentence, reply label, referenced speaker and time, hearers. | `reply`, `inReplyTo` resolved against `LOG.id`, `heardBy` |
| Agreement | Double-outline stamped diamond and typed promise. | `agreement`, `t`, `text` |
| Delivery | Parcel mark and separate transfer receipt with its own time and recorded direction. | `delivery`, `t`, `text` |
| Failed speech | Debug-only system slip on the spread, shown from its recorded minute. The heading reads “Speech the system recorded as failed”. Watch, map bubbles and ruler marks exclude it. | The fixture’s `draft` at 14:10, `speaker`, `addressee`, `text` |
| Self-report | “Resident’s own words” inset with separately labelled intent and reason in pen. A time gates its appearance. | `SELF_REPORT[id].at/intent/reason` |

Pair membership and listener names come from `SESSION.participants/listeners`. Only directed speech between the pair and their agreement enter the thread. The broadcast, failed speech and independent transfer have distinct locations. Map speech uses `lastSpoken`, and the ruler uses `MARKS`.

## Reference decisions

The filenames identify private screenshots viewed before layout and again during capture review. The art shipped here comes from the running project studies or from original CSS and SVG.

| Reference image | Component and specific observation | Deliberately left behind |
| --- | --- | --- |
| disco-elysium-5.png | A tall reading column beside a continuous scene informed the watch notebook. | Dark translucent field, response menu and small type. |
| harold-halibut-1.png | The hinged notebook and its ruled leaves informed the visible fold and narrow sewn margin. | CRT bezel, luminous screen lettering and sketch content. |
| harold-halibut-4.png | Labels fixed to a physical workplace inspired the clock block and fitted control strips. | Postal signage and mustard paint. |
| pentiment-1.png | A symbol beside each selectable slip informed the desk index tabs. | Framed heraldic roundels and medieval setting. |
| pentiment-2.png | Differences in lettering between nearby speakers informed handwritten Ella and typeset Mia. | Period scripts and a screen packed with simultaneous speeches. |
| pentiment-5.png | A speaker identified at the edge of a written line informed the small name strip above the quote. | Bordered scroll, historical lettering and scene composition. |
| plucky-squire-1.png | A clip against a larger constructed object gave scale to the portrait print. | Toy-castle shapes, branding and saturated plastic. |
| plucky-squire-5.png | Small tools resting around a play area informed a single pencil held at the notebook edge. | Scattered props, banners and stage lighting. |
| snufkin-2.png | A named cut-paper utterance informed the continuous paper face and pointed tail. | Character artwork, bubble outline and all-capitals body text. |
| snufkin-4.png | A tail approaching from the other direction informed the opposed Ella/Mia anchors. | Enlarged speaker cutout and darkened map. |
| strange-horticulture-1.png | A book and a loose card have different thicknesses. The ledger has a cloth board and leaf stack, the roster slips a single shadow. | Spotlight, gold emblem and dark surround. |
| strange-horticulture-2.png | Inspecting a map with an instrument informed the three-position lens selector and measured scale. | Antique map, magnifier silhouette and geographic grid. |
| strange-horticulture-3.png | A bound book visible on a work surface informed the notebook edge, ribbon and contact shadow. | Ornate plant badge, shop drawers and dark wood. |
| strange-horticulture-4.png | A portrait indexed beside a written page informed the resident file and tab selection. | Tarot frames, character narrative and hidden silhouettes. |

## Capture critique and revisions

The first watch captures put the notebook and ruler directly against the map. Compared with UI-01’s title, framed map and separate roster row, the roster now sits on the water and the map begins at the top of the work area. The first compact English close view still let Ella’s taller letter collide with the plate caption. Moving the caption down on the close plate gave the tail and the lens selector their own space.

The first expression-sheet crops enlarged each canvas inside its original narrow grid track. Neighbouring faces appeared at the edge of Mia’s and Ryan’s prints. The capture now widens the tracks as well as the canvases. The new roster, pair and file prints show one resident apiece.

Against the Harold Halibut notebook and Strange Horticulture open book, the first spread had an empty central fold and the delivery looked like one more row of dialogue. The revised fold has visible stitches. The delivery sits on a loose perforated receipt, while the promise stays stamped directly on the pair leaf. The rule request gained a small apple engraving. In the greyscale proof the handwritten reply, structured request, stamped agreement and separate receipt retain distinct outlines.

The first ruler offset the agreement symbol sideways to clear the adjacent talk mark. The final marks have short engraved feet at the exact event positions. Removing the duplicate desk title at the foot recovered space for the plate. A pencil in a cloth loop now establishes the notebook’s scale without occupying the writing surface.

## Reproduce the evidence

From the repository root, start the card’s Vite server on 127.0.0.1 port 5196. Run `python docs/tasks/post-p3.5/evidence/UI-02A/capture.py --plates` to photograph the two local clay studies. Run the same script without arguments to capture and exercise the desk. It writes Watch and the three resident files at 14:05, the pair record at 14:20 and a compact English greyscale proof. The later dialogue minute makes the independent delivery visible.
