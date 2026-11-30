# Tabletop cards

Open `/ui-cards/` on port 5197. Watch opens on day 2 at 14:05. Select a letter on the island or a card in the hand to inspect a resident. The link at the foot of the dialogue pile opens the Ella–Mia record. The Island control returns to the map. The clock, selected resident, Watch/Debug mode and language carry across these routes.

## Composition and material

At rest, the island extends to the edges of the stage. Three pins point to the figures, one bubble quotes the latest audible line, and the two most recent records sit in a short pile. Earlier cards unfold in chronological order. The entire pile folds to its title. Three small portrait cards fan out above the clock. At either target size the same camera crop and pin positions align.

Opening a detail lays a dark playing mat over the same island. On a resident card the eye travels from letter to portrait, name, four numbers and current action. Beside it sit the carried pieces, self-report and the two other residents. In the dialogue record the overlapping portrait cards identify the pair on the left. The right column reads from the first directed request to the latest record. A nearby broadcast opens separately on the left. The debug-only failure to Ryan has its own space there.

### Tokens

| Role | Specification |
| --- | --- |
| Playing mat and edges | Deep blue-green `#132b30` with a lighter rail `#193438`. The dimmed island remains visible in the detail views. |
| Stock and ink | Paper edge `#f5eddb`, reading face `#fff9eb`, ink `#1b3032`, secondary ink `#525e56`. Pattern is confined to the portrait surround. |
| Metal and identity | Brass `#edc784` for the play piece and active selection. Ella `#a4543b`, Mia `#2e6464`, Ryan `#5f7689` come from the shirts. Darker mixes under white letters and names preserve contrast. |
| Entry materials | Lined request in pale green, ochre double-edged promise with dark title band, perforated pale transfer receipt, dashed grey failed-speech card. |
| Type | Local Georgia and KaiTi for names, titles and spoken text. Segoe UI and Microsoft YaHei for controls, terms and record labels. Consolas and Microsoft YaHei for times. Chinese body and labels start at 15 CSS px. For production, consider bundling Noto Serif SC, Noto Sans SC and IBM Plex Mono (SIL Open Font License). |
| Spacing and scale | 3–5 px inside a token, 6–9 px between cards, 12–20 px inside detail blocks. Outer margin scales from 20 to 40 px. The time rail is 61 px high. The portrait window contracts on the 800 px-high stage. |
| Contrast | Ink on the reading face is 13.20:1. Secondary ink on that face is 6.46:1. Low-need ink on its peach strip is 5.58:1. The promise band is 8.13:1 and brass on deep mat is 9.25:1. |

### Components and marks

The island crest, resident letter, state pin, speech bubble, miniature resident, foldable Watch pile, portrait card, four-cell needs row, inventory tokens, self-report slip, pair hand, event card, receipt, transport rail, scale and mode switches are local components or styles. All frames, ink lines, perforations and marks are drawn for this study.

Every icon uses a 24-unit square, a 1.9-unit stroke and rounded ends. The marks are printed in a single ink. A letter identifies the resident even when shirt colours coincide in greyscale. The low hydration pin adds an exclamation mark. Hover or focus on the pin exposes its resident, activity, low need and carried items through its title or accessible name.

| Family | Names and readings |
| --- | --- |
| Needs | `satiety` steaming bowl, `hydration` drop, `stamina` bolt, `health` cross |
| Inventory | `apple` fruit with leaf, `canteen` capped vessel |
| Activity | `sleep` bed, `walk` stride, `gather` basket, `speaking` balloon, `ear` listening, `give` handoff, `eat` cutlery, `drink` cup, `rest` seat, `wait` hourglass |
| Entry | `speaking` public words, `request` folded form, `reply` return arrow, `agreement` linked hands, `delivery` parcel, `failed` crossed balloon |
| Navigation | `cards`, `island`, `sun`, `eye`, `debug`, `arrow`, `back`, `play`, `pause`, `down`, `zoom`, `roster` |

The [16 px sheet](../../../docs/tasks/post-p3.5/evidence/UI-02B/icons-16px.png) shows each mark at native display size.

## Fixture and card anatomy

The watch interval starts five minutes before the first log event and ends five minutes after the last. In this interval all three residents stay on their plate tiles. The camera buttons select full, mid or close captures taken at 14:05. The clean image and the letter anchor measurements come from the same rendered frame layout. The demo clock updates actions, carried items, public words and available records using the shared scenario. It advances one fixture minute per 800 ms and stops at the end.

For the **resident card**, apply the following portrait selection once in order. Health or hydration below the fixture’s low threshold (30) selects *worried*. Otherwise satiety below 30 selects *hungry*, then stamina below 40 selects *tired*, otherwise select *calm*. These thresholds select artwork in this study. Each portrait explicitly says “Expression based on needs”. Ella’s hydration of 24, Mia’s needs above the cutoffs, and Ryan’s stamina of 38 select worried, calm and tired respectively. Small roster and thread portraits always use the neutral identity image. Only Ella has a self-report. Her intention and reason appear under “Resident’s own words” from `SELF_REPORT.at` onwards.

| Record | Fixed anatomy | Fixture source |
| --- | --- | --- |
| Resident | Letter/title band, arched portrait, name and controller, expression caption, four icon/number cells, action footer. Inventory and self-report sit beside it. | `RESIDENTS`, `poseAt`, `carryAt`, `SELF_REPORT` |
| LLM speech | Balloon or return-arrow window, type/time band, speaker tab, recipient, serif words, hearing footer. Replies include the referenced line. | `LOG.kind` utterance/reply, `speaker`, `addressee`, `text`, `inReplyTo`, `heardBy` |
| Rule request | Square form window, labelled template, speaker and recipient, bordered item/quantity and direction row, hearing footer. | `rule_utterance`, `text`, `terms.{item,quantity,from,to}`, `heardBy` |
| Agreement | Joined-hand seal, dark promise band, double-lined row with both parties and terms, promise footer. | `agreement`, `t`, `terms` |
| Transfer receipt | Parcel, time, dashed edge and tear strip, transferred quantity and direction, independent world-record footer. | `delivery`, `t`, `terms` |
| Failed speech | Crossed balloon, dashed grey border, explicit system-failure band, intended recipient and text, debug-only footer. | Debug presentation of fixture `draft`, `speaker`, `addressee`, `text`, `t` |

Public history is filtered at the clock. The pair uses the two fixture participants and the recorded listener. The first utterance has a null addressee and appears as a nearby broadcast. The later transfer has its own time and item movement. Its card carries no fulfilment link.

## Reference ledger

These private images were viewed in place before layout and again during capture review.

| Image | Component informed by the image | Deliberately omitted |
| --- | --- | --- |
| bad-north-1 | Small flags suggested letter pins with fine stems terminating at each figure. | Battle flags, formations and attack indicators. |
| bad-north-4 | The isolated commander pieces informed a single resident card against the dark mat. | Setup menu, heraldry and shield shapes. |
| cozy-grove-1 | The speaker tab above a message informed the name line in the map bubble. | Bottom-screen dialogue box and character illustration. |
| cozy-grove-3 | A cluster of inventory slots beside an item description informed the carried item tokens. | Shop grid, prices and buy controls. |
| cozy-grove-4 | Icon trays near the screen edges informed the small hand anchored above the clock. | Permanent vertical inventory rails and currency. |
| disco-elysium-5 | The tall right reading column informed the chronological card stack beside the portraits. | Dark text box, tiny dialogue choices and player response options. |
| dorfromantik-1 | Sparse marks within dense terrain informed compact pins and a single current bubble. | Hex placement cues, preview pieces and score. |
| dorfromantik-3 | A continuous island surrounded by open water informed the edge-to-edge Watch composition. | Tile stacks, hex outlines and terrain mechanics. |
| kainga-5 | Self-contained technology cards informed a resident’s portrait, numbers and action footer on one piece. | Technology unlocks, parchment scroll frame and costs. |
| mini-motorways-1 | Economical geometry informed the shared stroke and the three distinct time marks. | Road networks, building shapes and route colours. |
| wingspan-0 | Repeatable icon/quantity rows informed the needs strip and request terms. | Species stats, powers and bird artwork. |
| wingspan-1 | A hand of comparable portrait cards informed the small roster and shirt-colour tabs. | Drafting, selection limits and scoring rules. |
| wingspan-3 | Cards held by a mat informed the switch from the full-bleed island to the two-column reading surface. | Habitat lanes, score boxes and dense tableau. |

## Capture critique and revisions

- The first Watch capture showed four near-identical rectangles down the right coast. Bad North and Dorfromantik leave room to follow the map. The pile now starts with the newest two cards in time order. The earlier-history control and the pile’s fold control preserve both reading modes.
- Sampling the actual water behind the Chinese demo-data label gave 3.69:1 in the first contrast pass. Deepening the top-left shading raised it above 4.5:1 without adding a header panel. The capture checks visible text against the surface behind it and checks Chinese glyph runs at 15 px or larger.
- Against Wingspan and Kainga the first resident piece stopped at the name while its needs sat in a separate block. Moving the four icon/number cells onto the portrait card gave each piece its own identifiable rules area. At 1280 × 800 Ella’s taller low-need cell crowded the bottom rail. A shorter arched window and tighter name spacing now leave clearance. Neutral thumbnails keep expression interpretation on the labelled card.
- The first dialogue capture relied heavily on pale fills. In greyscale the agreement blended with the request, and the small viewport cut into the last receipt. The promise now has a dark band and double rule. The receipt has a torn edge and an independent transfer footer. Removing prose that repeated the quantity and direction leaves room for the full receipt.
- In UI-01 the map sat inside a bordered page, its side list used reverse time and its exchange record sat beside the spoken sequence. Here the stage extends behind the hand, every stack starts with its earliest visible entry at the top, and the material and labels distinguish speech, promise and movement in that sequence.

The [capture script and images](../../../docs/tasks/post-p3.5/evidence/UI-02B/) include Watch and all three resident cards at 14:05 and the pair record at 14:20 in both languages and sizes. The dedicated greyscale and Debug views use English at 1280 × 800.
