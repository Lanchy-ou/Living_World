# CH-02 generation record

The built-in image generator received the three CH-00 sheets from commit `8eb8745` as style references on every call. The fenced prompts under each selected sheet give the exact submitted text.

## Leo

[Selected sheet, attempt 1](leo.png). The first attempt used the card verbatim and passed.

```text
Character model sheet for a small 3D island simulation game. One young adult
character shown four times on a plain warm-white background: front view, three-quarter
view, side view and back view, full body, standing in a relaxed A-pose with arms
slightly away from the body, all on the same baseline and at exactly the same scale,
orthographic, no perspective. Stylised compact proportions: the head is about one third
of the total height, simple rounded shapes, chunky hands and shoes, no fine folds.
Flat clean colours with one soft shade per colour, thin dark outline, no texture, no
gradients, no background scenery, no text on the figure.
Below the full-body views, a row of five head close-ups facing front, same head shape,
same hairline and same feature positions in all five: calm, happy, hungry, tired,
worried. The face is simple: small solid oval eyes with a white highlight, short
straight brow strokes, a small mouth line, a tiny or no nose. Express each mood only
with brows, eye shape, mouth and small marks (a blush for happy, heavy lids for tired,
a sweat drop for worried).

The character is Leo: short black hair, close-cut at the sides with a short upright tuft
on top, deep brown skin (#8B5A3C), a mustard-yellow short-sleeved shirt with the sleeves
rolled once (#C4932F), a small knotted dark-olive neckerchief, sand-coloured knee-length
shorts, brown shoes. Broad open stance and a ready half-smile in the calm face. Bold,
warm, quick to act.

For hungry, draw a weak, droopy face (lowered brows, half-closed eyes, a small down-turned
mouth); do not draw licking lips or a tongue.
```

| Checklist item | Result |
| --- | --- |
| Views and proportions | Pass. The tuft and soles align in all four views. Tuft to chin takes about 35% of standing height. Both hands clear the shorts in front view. |
| CH-00 drawing style | Pass. Dark outlines, soft shading on blocks of colour and small highlighted oval eyes match the three references. |
| Identity at thumbnail size | Pass. The black upright tuft, deep brown skin, mustard rolled sleeves, olive scarf and bare lower legs distinguish Leo in the lineup. The open stance and half-smile suit the bold profile. |
| Five expressions | Pass. The tuft, ears and jaw align. The half-smile gives way to a blushed grin, drooping eyes with a downturned mouth, level heavy lids with a slack mouth, then raised inner brows with a sweat drop. |
| Agreement across views | Pass. Short sides meet the tuft above the ears. The scarf knot sits at the throat in front and in profile, with a triangular panel at the nape. The rolled cuffs and shorts hems stay level. |
| Decal features | Pass. The highlights, brows and mouths are separate marks. The blush and sweat drop can be isolated with their expressions. |
| Adult design and clothes | Pass. Leo shares the cast's compact young-adult proportions. The rolled shirt, knee-length shorts and brown shoes suit island work. The sheet is free of lettering and fantasy equipment. |

## Hana

1. [Attempt 1](candidates/hana-01.png) used the card verbatim. The pouch sat on Hana's left hip. The back showed a full apron panel while the profile showed exposed trousers at the rear.
2. [Attempt 2](candidates/hana-02.png) added the line below. Front and back placed the pouch on the correct hip and the rear trousers were visible. The profile still faced page-left and showed the pouch on the near hip, which would put it on Hana's left.

```text
Keep Hana’s single pouch on her anatomical right hip: viewer-left in front, nearest the viewer in a right-facing profile, viewer-right in back. Give the apron a front panel only, with a slim waist tie over visible grey trousers at the back.
```

3. [Attempt 3](candidates/hana-03.png) fixed the pouch by turning both middle views to the right. Gate 2 passed the sheet as a modelling and decal reference. The owner rejected it because the low bun disappeared behind the head in front view, making Hana's head too close to Ella's.

```text
Character model sheet for a small 3D island simulation game. One young adult
character shown four times on a plain warm-white background: front view, three-quarter
view, side view and back view, full body, standing in a relaxed A-pose with arms
slightly away from the body, all on the same baseline and at exactly the same scale,
orthographic, no perspective. Stylised compact proportions: the head is about one third
of the total height, simple rounded shapes, chunky hands and shoes, no fine folds.
Flat clean colours with one soft shade per colour, thin dark outline, no texture, no
gradients, no background scenery, no text on the figure.
Below the full-body views, a row of five head close-ups facing front, same head shape,
same hairline and same feature positions in all five: calm, happy, hungry, tired,
worried. The face is simple: small solid oval eyes with a white highlight, short
straight brow strokes, a small mouth line, a tiny or no nose. Express each mood only
with brows, eye shape, mouth and small marks (a blush for happy, heavy lids for tired,
a sweat drop for worried).

The character is Hana: dark-brown hair tied in a low round bun at the back of the head
with a short fringe, light olive skin (#D9B48F), a plum-purple short-sleeved top
(#6B4A6E), a canvas-coloured work apron from chest to knee with two front pockets
(#CDBB98), dark grey trousers, brown shoes, a small brown tool pouch at the right hip.
Careful, patient, focused.

For hungry, draw a weak, droopy face (lowered brows, half-closed eyes, a small down-turned
mouth); do not draw licking lips or a tongue.
Turn Hana toward the RIGHT edge of the page in BOTH middle views, nose pointing → so her right ear, right arm and right hip pouch face the camera. The single pouch appears on page-left in front view and page-right in back view. Use a front-only apron with a neck loop and a tied waist over visible trouser seat; keep the bun centered at the nape.
```

4. [Selected sheet, attempt 4](hana.png), Revision 1. The three CH-00 sheets supplied the style references. Attempt 3 was the fourth image and supplied Hana's design. The prompt moved the bun to the crown in both rows and retained the corrections for the pouch, apron and hungry face.

```text
Character model sheet for a small 3D island simulation game. One young adult
character shown four times on a plain warm-white background: front view, three-quarter
view, side view and back view, full body, standing in a relaxed A-pose with arms
slightly away from the body, all on the same baseline and at exactly the same scale,
orthographic, no perspective. Stylised compact proportions: the head is about one third
of the total height, simple rounded shapes, chunky hands and shoes, no fine folds.
Flat clean colours with one soft shade per colour, thin dark outline, no texture, no
gradients, no background scenery, no text on the figure.
Below the full-body views, a row of five head close-ups facing front, same head shape,
same hairline and same feature positions in all five: calm, happy, hungry, tired,
worried. The face is simple: small solid oval eyes with a white highlight, short
straight brow strokes, a small mouth line, a tiny or no nose. Express each mood only
with brows, eye shape, mouth and small marks (a blush for happy, heavy lids for tired,
a sweat drop for worried).

The character is Hana: dark-brown hair with a short fringe and one round bun high on the back of the crown.
The bun rises clearly above her head in front, including all five expression close-ups,
and stays visible in the three-quarter, side and back views. She has light olive skin (#D9B48F), a plum-purple short-sleeved top
(#6B4A6E), a canvas-coloured work apron from chest to knee with two front pockets
(#CDBB98), dark grey trousers, brown shoes, a small brown tool pouch at the right hip.
Careful, patient, focused.

For hungry, draw a weak, droopy face (lowered brows, half-closed eyes, a small down-turned
mouth); do not draw licking lips or a tongue.
Turn Hana toward the RIGHT edge of the page in BOTH middle views, nose pointing → so her right ear, right arm and right hip pouch face the camera. The single pouch appears on page-left in front view and page-right in back view. Use a front-only apron with a neck loop and a tied waist over visible trouser seat. Edit the fourth reference (Hana) to move only her bun. Preserve her swept fringe, colours, clothing, pouch, ties and expressions. Leave enough margin for every bun to fit fully within its row.
```

| Checklist item | Result |
| --- | --- |
| Views and proportions | Pass. The four figures share a shoe baseline and scale. Bun to chin is about 35% of standing height. The relaxed arms clear the apron in front and back. |
| CH-00 drawing style | Pass. Dark outlines, softly shaded blocks of colour and small highlighted oval eyes match the reference sheets. |
| Identity at thumbnail size | Pass. At 555 × 210 px the round bun rises above Hana's swept fringe. Ella's bob has a smooth crown and flares at the jaw. The plum sleeves and canvas apron remain distinct beside the other four residents. |
| Five expressions | Pass. The bun, fringe, ears and jaw align across all five heads. Calm has a small smile, happy has a blushed grin, hungry has half-closed eyes and a downturned mouth, tired has level lids and a slack open mouth, and worried has raised inner brows and a sweat drop. |
| Agreement across views | Pass. One round bun projects above the crown in front, behind it in both right-facing views and high at the centre in back. The pouch sits on Hana's right hip throughout. Two pockets face forward, and the back shows the waist bow over grey trousers. |
| Decal features | Pass. Brows, highlighted eyes, mouth, blush strokes and sweat drop are simple distinct marks on a consistent face. |
| Adult design and clothes | Pass. Hana keeps the cast's young-adult proportions, plum work top, canvas apron, brown shoes and tool pouch. All four figures are free of lettering and fantasy gear. |

## Cast comparison

The [five front views](cast.png) show Ella, Mia, Ryan, Leo and Hana from left to right. The crops retain the original pixel scale and share a shoe baseline. At 555 × 210 px the five head silhouettes read as a bob, a side braid, curls, an upright tuft and a high round bun.
