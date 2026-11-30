# Viewer art: reference material and working principles

The owner collected these references for the viewer art, rendering and UI work
(2026-11-30). This note records what each one is useful for, as read by Claude Code,
so executors do not have to re-read every source. Summaries are paraphrased; open the
source when a detail matters. Vendor and community pages describe single examples,
not results verified on Living World.

## Principles from the owner (apply to every art task)

- A reference must have a stated use: silhouette, character proportion, material,
  lighting or UI layout.
- Compare styles by changing shape and material logic, never by swapping palettes on
  the same models.
- The character close-up, the small figure on the map and the expression sheet come
  from one consistent character design.
- One resident's five expressions keep one identity. Body rigging does not solve
  facial expression.
- A full and a picked fruit tree keep one tree's identity and form.
- Concept images, Blender renders and the running Three.js view answer different
  questions; only the running view decides.
- Judge at real viewing scales: whole island, normal observation distance and
  character close-up.
- The UI keeps resident self-reports, public speech, unsent content, agreements and
  actual deliveries clearly apart, with exact data meaning.
- Depth of field and atmosphere serve observation; text, state and resident positions
  stay readable.
- Primitives and low poly are not the problem; undesigned silhouette, proportion,
  material, value, detail density and composition are.
- The map has terrain classes on a grid and no height data; the display must not
  suggest terrain rules that do not exist.

## Findings from SL-01 (see [SL-01](SL-01.md))

- At the 45° map pitch hair hides faces. Expressions live in the character card and
  close-up; on the map, state needs pose, icon or tag cues.
- A face decal on a fixed head keeps identity across moods.
- Residents are about 20 to 30 pixels tall at the mid distance; they must be told apart
  by silhouette and colour alone.
- Code-only modelling reaches its limit on residents; a design sheet comes first.

## Environment art method: Alba (ustwo games)

Source: https://ustwogames.co.uk/news/the-environment-art-of-alba-a-wildlife-adventure/

- Start from a blockout of simple primitives in the engine; choose the style after
  the blockout works.
- Shading detail from colour gradients rather than textures (UVs laid across a
  gradient atlas); recolour by swapping the atlas.
- Texture only where a material must read (decals on large surfaces); avoid generic
  tiling textures.
- Break long straight edges and silhouettes at mesh level: chipped edges, clumps of
  small props along runs. Transfer normals from a smooth proxy instead of normal maps.
- Shape follows constraints (camera, field of view, readability).
- Scatter procedurally, then hand-place or remove for control and composition.

## Asset production methods

- blender-image-to-3d skill (https://github.com/majidmanzarpour/blender-game-skills):
  gated phases from reference to export (brief, scale calibration, blockout, forms,
  topology, UVs and materials, rig, export, acceptance). Renders from fixed views at
  game pixel size are compared with the reference: silhouette IoU and width profiles
  after alignment. Dimensions come only from orthographic views; perspective art gives
  silhouette and detail only; a single image leaves the back and sides unknown.
  Silhouette scores do not judge taste.
- MCP for Blender (https://github.com/ahujasid/mcp-for-blender): lets an agent drive a
  running Blender. Not installed here; headless Blender scripts are used instead
  (its socket has no authentication).
- Meshy case studies (https://www.meshy.ai/developers/blog/astra-with-and-without-meshy/,
  https://www.meshy.ai/developers/blog/blender-mcp-meshy-game-assets/): code is good at
  shapes that can be listed; image-to-3D is good at surface detail. Generated models
  still need fixes (scale, fused fingers, missing maps). One shared style line keeps
  concept images consistent; multi-view input resolves the back of a character.
  Paid services are not used in current tasks.
- Asset packs for comparison of model families (CC0; not downloaded for current tasks):
  Kenney Nature Kit, Quaternius Ultimate Stylized Nature, Quaternius Stylized Nature
  MegaKit. Their engine shaders do not carry over to Three.js.
- Three.js model loading: https://threejs.org/manual/pages/loading-3d-models.html

## UI method (for the later UI tasks)

- Anthropic frontend-design skill
  (https://github.com/anthropics/skills/tree/main/skills/frontend-design): tie each
  design decision to the product's job; write a compact token plan (colours, type
  roles, layout wireframe) and review it against the brief before building; check
  screenshots; avoid generic generated-page tells. Do not apply web-page habits blindly
  to an observation tool.
- Impeccable (https://github.com/pbakaus/impeccable): critique, audit and polish passes
  that name concrete problems in an existing interface.
- Figma MCP guide (https://github.com/figma/mcp-server-guide): design and component spec
  first, then implement, then compare against the design screenshot.

## UI references found on 2026-11-30 (for the production UI specification)

Read through articles and interviews, not verified on the games themselves. Each entry
states what to borrow. The UI-01 review (see [UI-01](UI-01.md)) showed where the study
already follows these and where it does not.

| Reference | Borrow | Do not copy |
| --- | --- | --- |
| Tiny Glade, Dorfromantik | The world is the hero; the UI is quiet and appears when needed; cues sit in the world (tags, bubbles). | Their near-absence of UI. We show state, speech and time, so: quiet by default, detail on demand. |
| Disco Elysium | A tall right-hand dialogue column read top to bottom like a feed, opposite portraits and state. | Its small minimum text size, criticised in accessibility reviews. |
| Pentiment | Typography itself tells who speaks and what kind of utterance it is. Use type and layout, not colour alone, for LLM speech, rule templates, self-reports, agreements and deliveries. | Period scripts. |
| Mini Metro | Design by elimination; a strict symbol system (resident colour plus letter; distinct mark shapes for talk, agreement and delivery); night and colour-blind readability. | — |
| Citizen Sleeper | Dense state panels that still read at a glance. | Fiddly minutiae that reviewers criticised. |
| Harold Halibut | A tactile, handmade touch at edges and headers. | Texture on reading surfaces. |
| Smallville replay; the GOD control-room paper | Observers need to ask why a resident acted; in debug, link a visible action to its decision record. | Smallville's debug-only visuals. |
| Game UI Database | A searchable screenshot library to find layout references by screen type. | Its images in the product (educational use only). |

Constraints from the wave-2 reviews:
- The map fills the stage; panels sit over or beside it (frontend-design-v0.1 section 4).
- One reading order for dialogue everywhere: chronological, newest at the bottom.
- v2 data has no withheld drafts, session places or IDs, fulfilment links or mood
  (OQ-DE-01-1). The UI shows only recorded values unless the owner decides otherwise.

Sources: [Dorfromantik on 80.lv](https://80.lv/articles/how-dorfromantik-expands-its-cozy-world-through-minimalist-design),
[Tiny Glade analysis](https://dev.to/snowfrogdev/balancing-form-and-function-what-tiny-glade-teaches-us-129l),
[Disco Elysium text box](https://gamermatters.com/disco-elysiums-text-box-design-is-inspired-by-how-we-use-computers-and-twitter/),
[Disco Elysium accessibility review](https://caniplaythat.com/2021/03/31/disco-elysium-the-final-cut-can-i-play-that-accessibility-review/),
[Pentiment fonts](https://www.pcgamer.com/how-pentiments-hand-crafted-fonts-give-pen-and-ink-a-voice),
[Mini Metro GDC talk](https://www.gamedeveloper.com/design/attend-gdc-2017-and-learn-the-value-of-less-is-more-from-a-i-mini-metro-i-dev),
[Citizen Sleeper review](https://techraptor.net/gaming/reviews/citizen-sleeper-review),
[Harold Halibut review](https://medium.com/@part.time.gamer/harold-halibut-review-a-deep-dive-for-fools-gold-df4debda38e0),
[GOD paper](https://arxiv.org/pdf/2608.27992),
[Game UI Database 2.0](https://creativebloq.com/3d/video-game-design/game-ui-database-20-is-the-ultimate-free-reference-tool-for-game-designers).
