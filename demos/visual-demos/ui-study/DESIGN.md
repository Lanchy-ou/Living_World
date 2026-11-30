# Living Island observation study

## Design brief

At 14:05 an observer can hear Ella offer two apples and still find both in her bag.
The island opens alongside the public record. A resident's card holds her own account.
The session page gives the promise and the eventual transfer separate dated records.
All three read the same minute and selection.

A dark evergreen masthead holds five routes. Warm paper around the island borrows
the lightness of the clay shoreline. In the watch view the map takes two thirds of
the rail, the public log takes the remaining column, and the three portraits run
along the map's lower edge. Playback stays in reach across routes. At the smaller
viewport, reduce gutters and artwork height before reducing type.

## Tokens

| Role | Value | Use |
| --- | --- | --- |
| Forest | `#293f39` | Masthead, selected controls, playhead |
| Ink | `#29352e` | Primary type |
| Silt | `#586158` | Supporting type |
| Kiln | `#984b35` | Promise, low need, small accents |
| Oat | `#f4f1e9` | Page |
| Slip | `#fffcf5` | Reading surface |
| Reed | `#e2e8d9` | Soft emphasis |
| Seam | `#d1d1c4` | Dividers |

Latin headings use Georgia and Chinese headings use SimSun / Songti SC. Controls
and continuous text use Segoe UI and Microsoft YaHei / PingFang SC. Numerals use
a local monospaced face. All fonts resolve on the observer's machine.

| Type role | Chinese and Latin sizes | Application |
| --- | --- | --- |
| Display | 32–38 px, 1.16 line height | Route heading in serif |
| Section | 20–24 px, 1.25 line height | Named reading areas in serif |
| Record | 15–16 px, 1.5 line height | Speech, requests, item counts and actions in sans |
| Own account | 18 px on the profile, 15 px on the map rail | Resident-authored intent and reason |
| Attribution | 12–13 px | Source, speaker audience, clock and labels |
| Numeric | 29 px clock, 20 px needs, 13 px time stamps | Tabular numerals in Consolas or the local monospace face |

The spacing scale is 4, 8, 12, 16, 24 and 32 px. Use 4–8 px between a
symbol and its label, 12–16 px within a record and 16–24 px between reading
areas. Page gutters grow from 24 to 48 px. Reading panels have a 12 px
radius, speech bubbles 10 px, specimens 7 px, letter tags 6 px and
segmented buttons 5 px. A square corner on a bubble points toward its speaker.

Body ink on Slip measures 12.47:1. Silt on Oat measures 5.70:1 and Silt
on Reed measures 5.14:1. Kiln on Slip measures 6.04:1. The local capture
also checks visible text against its rendered surface at both target sizes.

## Components and navigation

| Component | Reading or interaction |
| --- | --- |
| Masthead and route links | The active route has an underline. Native hash links support direct entry and browser history. Language, clock, selected resident and mode persist between routes. |
| Map plate and roster | Island and Close switch between two SL-02 crops. Letter buttons on the figures and the three roster portraits open the corresponding profile. Each roster action reads `poseAt(id, minute).action`. A listening tag identifies the bystander. Debug exposes resident IDs and tile-centre coordinates. |
| Speech bubble | `lastSpoken` supplies at most one public line per resident. Ella's reply opens to the left and Mia's request opens to the right. |
| Watch column | The latest two public entries appear newest first. The full dialogue link leads to a chronological session. The selected resident's dated account has a separate background below the link. |
| Profile | The portrait and name share a column with control type, current action and resident picker. Four meters use `RESIDENTS.needs` and the fixture's low threshold. The bag uses `carryAt`. The report appears from `SELF_REPORT.at`; the recent speech list reads `SPOKEN` through the selected minute. |
| Session record | Location, span, participants and listeners come from `SESSION`. Speech carries its own `heardBy` list. The exchange and observer sections have separate headings. |
| Expression table | Row headers identify residents by letter and name. Column headers follow `MOODS`. Each of the fifteen cells is a CH-00 crop. The roster uses the fixture's explicit `demoMood` for its thumbnails. |
| Style board | Two matched trees sit above the shoreline, woods, cave, spring, apple and canteen. Adjacent swatches, type roles, spacing bars and record symbols provide the UI reference. |
| Replay strip | One shared minute slider, previous/next minute, play/pause and five mark buttons. A filled circle means speech, an open diamond means agreement and a filled square means delivery. Each button seeks to its `MARKS.t`. |

**Icon inventory.** The island mark identifies the viewer. Eye, person, dialogue
bubbles, face and specimen shapes identify the five routes. A globe identifies
language, a pin locates the session, a clock marks the span and an ear identifies
listeners. Apple and bottle identify carried items. Chevrons, a play triangle,
pause bars and a forward arrow navigate time and detail. Record symbols are
listed below. Every icon-only control has an accessible name.

## Dialogue mapping

The fixture has six log kinds. One rule utterance supplies two visible pieces,
the template and the structured request. A quoted reply resolves the parent
by ID. The seven treatments all remain legible in the greyscale capture.

| Display entry | Visual treatment | Fixture fields |
| --- | --- | --- |
| LLM speech | Bubble outline, LLM speech label, original words, named audience | `LOG[kind=utterance].text` into the Chinese text table, `speaker`, `addressee`, `heardBy`, `t` |
| Rule template line | Code brackets and explicit template label, localized request summary | `kind=rule_utterance`, `terms.item`, `terms.quantity`, `speaker`, `addressee`, `heardBy`, `t` |
| Structured request | Inset bordered slip with a form symbol, giver → receiver and item count | The same utterance's `terms.{from,to,item,quantity}` |
| Quoted reply | Return arrow and an inset quote with the original speaker, time and parent line above the answer | `kind=reply`, `inReplyTo` → `LOG.id`, parent template or words, reply `text`, `heardBy`, `t` |
| Agreement reached | Link symbol, double left rule, dated promised transfer | `kind=agreement`, `terms.{from,to,item,quantity}`, `t` |
| Actual delivery | Parcel with check, heavy solid left rule, completed transfer | `kind=delivery`, `terms.{from,to,item,quantity}`, `t` |
| Unsent draft | Lock, dashed observer-only enclosure, decision-record attribution, intended recipient | `kind=draft`, `speaker`, `addressee`, original `text`, `t` |

### Time and language

The window runs from five minutes before `SESSION.start` to five minutes after
`SESSION.end` (13:35–14:25). In those fixture keyframes all three residents
keep the positions in the SL-02 capture. Letter anchors therefore fit both
camera plates throughout the window. The changing action, inventory and
public evidence read from the selected minute. Timeline marks index the
session including future seek targets. At 14:05 Ella carries two apples
and an empty canteen, and Mia carries nothing. At 14:20 the delivery appears,
Mia carries both apples and Ella retains the empty canteen.

The demo provides authored text keys and two language tables. For this study
the Chinese table supplies the original words for speech, draft, intent and
reason in both UI languages. Rule templates and structured data labels use
the current UI language. In debug mode the citation field reports the
fixture's absence of citations. DE-01 will determine the production fields.

### Art sources

The two watch plates crop the toolbar from the 1600 × 1000 SL-02 island and
close captures. Anchor pixels refer to those source images. Ella's profile
uses the SL-02 portrait. Mia and Ryan use CH-00 standing views. The expression
cells preserve the chosen sheet drawings, including the hungry faces. The decal
rule fixes the head and hairline and changes the brows, eyes, mouth and small
marks. CH-01 owns the later hungry-face revision. The specimen board crops
SL-02's full and mid views, fruit comparison and portrait.

## Capture review

The first pass captured every route in Chinese and English at 1600 × 1000
and 1280 × 800. The review led to the following changes.

| View | What the first captures showed | Revision and verification |
| --- | --- | --- |
| Watch | At 1280 the map cropped the northern shoreline. E and M crowded together. The lower public rail left a large gap while the resident's own account required a route change. | Fit the entire island on a ruled mat, offset the tag anchors and label the listener. Use two recent public entries, then a separate, dated intent/reason section for the selected resident. Check annotation bounds at every timeline mark. |
| Resident | The wide portrait slot cut through Ella's hairline. Recent speech identified the addressee but omitted who actually heard the words. | Reframe the clay portrait with headroom and show the per-line ear and witness list in compact records, including the profile. |
| Dialogue | The smaller viewport was 17 px too tall in both languages. Promise and transfer cards had nearly identical outlines in monochrome. | Tighten the session-strip and transcript gaps. Give the promise a double rail and the actual delivery a solid rail. The complete session and playback controls fit at 1280 × 800. |
| Expressions | Fifteen cream image rectangles were visible behind the faces. They interrupted comparison along a row, especially beside Mia's braid. | Use a common warm backing and darken blending so the source paper recedes. Keep identical cell heights and preserve the entire braid. |
| Style board | Wide cover crops removed both tree trunks and cut through the canteen. The viewer could compare colour more easily than silhouette. | Contain the matched tree images at equal scale, including the crowns and trunk bases. Use inset object details and widen the canteen crop to include its cap and body. |

The final watch pass replaced the introductory sentence with the actual replay
window and gave the listening resident a visible action label. The final
debug sweep caught another height issue at 13:50 and 14:00, when the request
terms and citation status are visible together. Tighter rail padding at
800 px height keeps the playback strip in view at both minutes. The final
dialogue capture uses 14:20 to show all seven treatments. The other four use
the opening minute, 14:05. The extra greyscale frame records the monochrome check.
[Capture evidence](../../../docs/tasks/post-p3.5/evidence/UI-01/)

## Run locally

From the repository root, use the existing locked demo dependencies.

```sh
pnpm --dir demos/visual-demos install --frozen-lockfile --offline
pnpm --dir demos/visual-demos exec tsc -p ui-study/tsconfig.json --noEmit
pnpm --dir demos/visual-demos exec vite --host 127.0.0.1 --port 5195 --strictPort
```

Open `http://127.0.0.1:5195/ui-study/`. With the server running, execute
`python demos/visual-demos/ui-study/capture.py` in another terminal. It uses
the installed Playwright and local Chrome, captures the matrix and checks
the request, reply, draft, promise, delivery and inventory boundaries.
