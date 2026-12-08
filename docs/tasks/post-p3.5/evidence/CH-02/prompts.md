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

3. [Selected sheet, attempt 3](hana.png). The final line below replaced the attempt 2 line and specified the direction of both middle views. The pouch now stays on the same hip throughout the turn.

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

| Checklist item | Result |
| --- | --- |
| Views and proportions | Pass. Crowns and soles align across the turn. Crown to chin takes about 31% of standing height. The arms clear the apron in front and rear views. |
| CH-00 drawing style | Pass. Rounded hands and shoes, dark contours, broad softly shaded fills and oval eyes follow the references. |
| Identity at thumbnail size | Pass. The straight canvas apron hem, plum sleeves and grey trouser legs distinguish Hana in the lineup. Her short fringe and dark low bun are clearest in the turned views. |
| Five expressions | Pass. The swept fringe, bun, ears and chin keep their positions. The five heads show a quiet smile, a blushed grin, a small frown under drooping eyes, a slack mouth under heavy lids, and a worried mouth with a sweat drop. |
| Agreement across views | Pass. The bun sits at the nape. The pouch appears viewer-left in front, on the visible hip in the right-facing views, and viewer-right from behind. The two front pockets turn away to reveal a waist knot and the trouser seat. |
| Decal features | Pass. Brows, highlighted eyes, blush, mouth and sweat drop form separate flat marks, including the small downturned hungry mouth. |
| Adult design and clothes | Pass. Hana shares the reference cast's young-adult proportions and wears work clothes, a two-pocket apron, tool pouch and brown shoes. The sheet is free of lettering and fantasy equipment. |

## Cast comparison

The [five front views](cast.png) show Ella, Mia, Ryan, Leo and Hana from left to right. Each crop retains the original pixel scale. The shoe soles share a baseline, preserving the relative heights across all five sheets. At 555 × 210 px the bob, braid, curls, upright tuft and apron hem remain legible alongside the five clothing palettes.
