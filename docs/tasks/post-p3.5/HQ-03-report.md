# Shore Cottage | What makes a miniature look precisely built?

HQ-03 · 12 December 2026 · [Study plan](HQ-plan.md) · [Task](HQ-03.md)

**Start at Mid with the roof edge above the front window.** Look for a tile
casting a short shadow on the course below, the eave standing clear of the
wall and a sill projecting past the shutter. These three junctions fit in one
crop. They test the owner's concerns more directly than grain on a flat wall.
At Close, follow one course to the verge to see how it ends. At Map, look for
the blue gable, warm ridge and offset chimney beside the striped beacon.

My working preference for a future production trial is A's constructed edges,
C's designed Mid and Map shapes and B's surface relief only where it survives
filtering. **Keep the three experiments separate first.** This is a hypothesis
for the owner to judge from paired images. The evidence here is the existing
VIS-10 art, source inspection, published examples and a local tool check.
No new render, frame time, asset budget or Gate 3 decision is claimed.

## What the existing pictures tell us

Open the [Blender plate](evidence/VIS-10/plate-shore-cottage.webp), the
[day and night views beside residents](evidence/VIS-10/shore_cottage.webp)
and the [Copper Cove contact sheet](evidence/VIS-10/cove-stops.webp).
The last sheet labels its panels half size. Use it for composition only.

- **Close.** The alternating chimney blocks and square dark flue read clearly
  against the continuous orange ridge. On the slope, the light rolls across
  inflated blue patches. Following a vertical joint down to a free lower
  corner is difficult even in the Blender detail panel. That rules out the
  Watch lens as the sole explanation. The pale window cross is legible but
  the amber pane looks almost flush. The red and white floats on the sill are
  already a good local story. Give one a cord or a worn paint line.
- **Mid.** Long horizontal bands remain while most cross joints vanish.
  The pale crosses weaken, leaving the shutters' short green rails prominent.
  At night the lit openings in the Cove still locate the houses. Preserve
  that graphic separation before adding more tiny marks.
- **Map.** In the native panel the ridge, roof colour, chimney and paired
  window patches carry identity. Use the enlarged inset to diagnose defects
  only. A grid of seams that survives solely at 4× has little value here.

Three details refine the plan's provisional diagnosis.

1. [The slope generator](../../../tools/blender/town/roofs.py) already gives
   courses a raised foot, a shaded head and alternating joint positions in
   `tile_loop`. [Cottage slate](../../../tools/blender/village/cottage.py)
   recolours that connected surface. A separate tile can expose an underside,
   break the eave contour and cast a shadow across its neighbour. Increasing
   the current undulation alone cannot give each tile a free side edge.
2. [Village assembly](../../../tools/blender/village/sculpt.py) welds the
   Close house and calls [town.level](../../../tools/blender/town/sculpt.py)
   for Mid, then seats the cottage. **Map is assembled from far modules**,
   including a simpler window and slope. The [recorded counts](VIS-10.md)
   are 5,634 / 1,622 / 146 triangles, so Mid retains 28.8% of Close.
   A new Mid can borrow the principle already used for the beacon, whose
   parts have explicit middle versions.
3. The panes are grids, the frame bars are beams and the pellets are sill
   ornaments. The source assigns glaze 0.46 to panes and 0.135 to slate.
   The [clay shader](../../../frontend/src/render3d/material.ts) varies
   roughness with glaze. Check that the loader and material under test use
   that attribute before judging the gain from separate materials. A plain
   GLB preview and the Cove shader can give different answers.

## Transfer to the three candidates

Costs below describe mechanisms to measure. A, B and C here abbreviate
[HQ-01A](HQ-01A.md), [HQ-01B](HQ-01B.md) and [HQ-01C](HQ-01C.md).
[HQ-00](HQ-00.md) supplies comparisons and [HQ-02](HQ-02.md) isolates
renderer effects. The plan's offline, real-time and game delivery levels
apply to **each** candidate.

| Technique to try | What should change in the picture | Real-time cost or failure mode | Who can test it |
|---|---|---|---|
| Lay overlapping tiles, stagger joints, cap the ridge and finish the verge | Mushy roof gains distinct lower corners and a narrow shadow under each lip. Keep the broad blue plane calm. | More triangles and shadow casters. Separate objects can multiply draws. Merge by material or verify actual instancing. | A, HQ-00 wire and grey |
| Keep a stepped Mid profile, group side joints into longer runs, retain end tiles | Blurred courses stay directional as the roof recedes. Watch the eave while switching copies. | More vertices than a flat slope, fewer than individual tiles. A changed outline can pop. | A and C, HQ-00 forced LOD |
| Cut a reveal, set the pane back, let the sill extend and the shutter hinge clear the frame | Unclear borders gain a light outer edge, dark return and lighter pane. Check the side window too. | Extra surfaces and shadow bias sensitivity. Thin bars can alias. | A, B and C, HQ-02 shadows |
| Preserve flat timber faces, give their edges small bevels, round clay by hand and chip stone sparingly | Over-rounded beams regain straight runs. Look for a narrow highlight that stops at the joint. | Bevel segments add triangles. Split normals and UV seams can increase exported vertices. | A and C, B for pressed edges |
| Protect the eave, flue opening and step silhouette on the low mesh, bake shallow cuts and tool drag | Close rewards inspection while the main forms stay clear. A normal map cannot open a hole or cast the missing lip shadow. | Bake time, UV padding, texture memory and sampling. Grazing angles expose projection errors. | B, HQ-00 high and low comparison |
| Paint trim strips for boards and courses, use vertex colour for broad value changes | Soft borders regain a rhythm at Mid. Let marks die away at Map without changing the roof's average colour. | Shared textures can reduce material switches. Mips can bleed between strips and repeated damage becomes obvious. | C, HQ-02 filtering |
| Bake local ambient occlusion (AO) under fixed joints, keep the sun out of the bake | Improve contact at the step and under the sill. Check that the underside stays open in dusk light. | UV space or vertex density. Double darkening with screen AO, frozen shadows if overpainted. | B and C, HQ-02 screen AO separately |
| Vary roughness by material, reserve a small bright reflection for the pane | Plastic highlights stop travelling unbroken from stone to painted wood. Look at the same corner in day and dusk. | A packed mask adds sampling. Extra material groups add draws. Physical layers can add shader work. | A, B and C, HQ-02 fill and material model |
| Add one use mark where a hand or foot would reach, such as a rubbed latch or hollow in the step | Give Close a discovery tied to the resident's size. Let plain boards frame it. | A painted mark costs atlas space, a separate latch costs geometry and possibly a draw. Cull it by Mid if it sparkles. | A, B and C with Ella |
| Preserve the sharp subject while testing the focus band and sampling separately | Distinguish blurred shapes near the top of frame from missing structure at centre. | Post pass and render target, more pixels at higher DPR, multisample storage. | HQ-02, HQ-00 lens pairs |
| Author a simple Map house with a projecting eave, offset stack and stable window blocks | Keep the silhouette even when the roof texture becomes a single colour. | Another small mesh to maintain. A billboard would trade it for view selection, fill and lighting problems. | A, B and C, HQ-00 Cove |

## Reference viewing guide

The links lead to the makers' work, illustrated breakdowns or galleries.
I inspected the local VIS-10 images directly. For external work I used
published descriptions, captions and indexed text. The isolated browser
was unavailable for independent frame inspection. The right column gives
my reading and a way to test it here. A picture alone cannot establish mesh
topology, materials, draw calls or use of AI. No external images are embedded.

### Construction, surface and light

| Open this example | What the maker shows | What to look for at the cottage |
|---|---|---|
| [Sculpey miniature dollhouse](https://www.sculpey.com/products/premo-sculpey-mini-doll-house) | Polymer sheet walls, punched window openings, translucent fill and individual round roof pieces laid from the bottom up. | Follow the bottom row to the corner. A repeated cut gives order, the exposed edge gives thickness and the overlap gives shade. Try the same sequence with our own tile shape. |
| [Rowena Brown, ceramic buildings](https://www.irvinggallery.com/rowena-brown) | A row of small distressed houses and other hand-built forms with selective glaze and firing marks. | Read the simple mass before the marks. Keep one face quiet, concentrate salt staining at the base and let a glazed area respond differently to light. A weathered surface can still have a square corner. |
| [Quackles3D, miniature kitchen](https://80.lv/articles/cute-blender-made-miniature-3d-dioramas-by-quackles3d) | A Blender diorama using sculpted forms, texture maps in shaders and warm light among many small objects. | Look for a room-scale light pattern, then grouped objects, then their material differences. Treat the sill as a little still life. Keep the wall behind it less busy. |
| [Kabrioletovich, Alekhina and Kon, Tokyo Diorama](https://80.lv/articles/creating-animated-tokyo-diorama-in-3d-with-2d-elements-using-blender) | Blender shopfronts including a florist and bakery, shaped low-poly architecture, painted accents over repeating maps and directional sun. | Read the street block, then the shop opening, then the wares. A bent silhouette and local hand painting can coexist with clean frame edges. Keep a few asymmetries near the door. |
| [Kristina Nakić, Medieval Market](https://80.lv/articles/medieval-market-a-detailed-guide-on-stylized-environment-art-in-unreal-engine) | A stylised Unreal environment with modular facades, five roof types, varied opening placement and sculpted wood trims reused across structures. | Study the seams where unlike modules meet. Keep eave and jamb dimensions consistent. Vary the relation of window to door before varying grain. |
| [Rita Poulus, Wizard's House](https://80.lv/articles/creating-kingdom-hearts-inspired-3d-wizard-s-house-with-dynamic-seasons) | A game-art study with sculpted bevels, baked plank trims, AO and curvature masks followed by hand painting across wood, stone and tile. | Compare material boundaries under seasonal changes. Put a few incised lines along timber fibres, break a stone corner and leave the clay face broad. Uniform edge wear would erase that distinction. |
| [Michael Paul Smith, Elgin Park](https://craftsmanshipmuseum.com/artisan/michael-paul-smith/) | Tabletop buildings and cars lined up against real streets. Shared sunlight and a matched horizon join foreground and distance. | Inspect where tyres and buildings meet the surface. A coherent shadow direction and a seated step can sell scale even with deep focus. Check the house with Ella and neighbouring props. |
| [Keith Loutit, Small Worlds](https://www.keithloutit.com/portfolio/small-worlds) and [artist's account](https://www.keithloutit.com/portfolio/about) | The Bathtub films combine selective focus with timed movement of boats, cars and crowds to miniaturise real places. | The focal subject needs a readable edge for the soft surroundings to frame. Compare a sharp roof against peripheral softness. A still cannot test the contribution of motion. Preserve simulation timing. |

### Shipped worlds to compare at viewing distance

| Open this example | What it shows | Why it helps |
|---|---|---|
| [Townscaper](https://www.townscapergame.com/) | A city toy that turns coloured blocks into houses, arches, stairs, bridges and gardens. | Trace a continuous wall colour to an arch. The void interrupts the mass, stairs register the height change and openings give scale. At Map favour a distinct door recess over drawn plank joints. |
| [Animal Crossing: New Horizons, house customisation menu](https://nookipedia.com/wiki/House_customization) | A life sim's house preview and catalogue of exterior choices. Use the New Horizons example on this multi-game page. | Compare the roof as one field, the entrance as a second and the small trim around it. Independent colour and shape choices let the doorway stay legible at resident scale. |
| [Tiny Glade](https://store.steampowered.com/app/2198150/Tiny_Glade/) | A cosy builder where a path can produce a doorway and raised structures acquire supports. | Look beneath a projection for the part carrying it. A bracket under a sill or a return at the verge explains the depth of the assembly. Put the smallest marks at those load and contact points. |
| [Lost Survivors, InnoGames art breakdown](https://80.lv/articles/lost-survivors-developing-a-mobile-survival-game) | Island buildings designed for several zoom levels. Doors and windows anchor scale while ropes and planks are enlarged selectively. | Keep the entrance credible against Ella. Thicken a thin rail before sharpening the whole image. Reserve the most conspicuous colour contrast for the beacon in the full Cove. |

### AI directing Blender

Both requested X posts are from **@Khazix0918, 12 December 2026**. The [Qingming index](https://xzhishu.com/tweets/fc5c2bb8-7062-4e1d-b3c2-fdec99d717ea)
shows a December 11 publication label and a December 12 local timestamp.
I matched the two distinct status targets via the post links on the
[SoPilot feed](https://sopilot.net/hot-tweets?tweetId=2052204379021963350)
and cross-checked Qingming against the index's original link. That feed
rotates. Its URL parameter is unrelated to the two status IDs. X did not
serve the videos here. The following two readings draw on the captions and
the [coordinator's review](HQ-plan.md). The times are creator claims.
The scene files, model attribution, mesh construction and iteration history
remain unverified.

| Open this example | Reported result | Transfer and limit |
|---|---|---|
| [Space elevator](https://x.com/Khazix0918/status/2131536108823662964) | An Astra and Blender effects shot, reportedly two hours. | Read the large vertical mass, repeated panel divisions and glints along small edges at different depths. Transfer the hierarchy to gable, rows and tile lips. A short glint needs a flat face beside it. Atmosphere could hide weak joins, so check grey clay first. |
| [Qingming riverside town](https://x.com/Khazix0918/status/2131535183144996911) | A riverside world based on the Qingming scroll, reportedly three hours with Astra. The caption names Astra only, not Blender. | Trace the waterfront silhouette through roof groups to planks and tiles. Overlap and dark contact separate close parts while distant planes lose contrast. Test a sheltered threshold and signs of use, then verify them from the side without haze. |
| [BlenderAlchemy, Huang et al.](https://ianhuang0630.github.io/BlenderAlchemyWeb/) | A visual editing loop that proposes and selects Blender changes, including a wood to granite material study, geometry edits and lighting trials. | Judge a surface by its pattern scale and highlights on the same object. Save the rejected version. A material edit that improves stone can flatten the adjacent clay. |
| [SceneCraft, Hu et al.](https://arxiv.org/abs/2403.01248) | Scene relationships become numerical placement constraints in Blender Python, followed by visual feedback on renders. | Apply this to the stack of wall, frame, hinge and shutter. A shadow line is credible when the parts clear one another from the side. Successful layout alone says little about bevel quality. |
| [DCC-MCP, Rainroom](https://dcc-mcp.github.io/showcase/cases/rainroom-two-hours/) | A documented Blender workflow with scripted geometry, a lamp, glass, ceramic, geometric droplets, two light states and a second view. The project marks model identity unknown. | Test whether glass edge, reflection and objects behind the pane remain distinct as the light changes. Reopening the scene and changing view is a stronger test of the build than one hero still. This is a tool showcase, with no independent timing comparison. |

## What shipped games actually document

These sources separate a production method from a visual analogy. The
distance choices for Copper Cove in the last column are proposals.

| Technique and source | Published practice | Implication for our stop changes |
|---|---|---|
| Mesh LOD and hierarchical LOD (HLOD), [South of Midnight production account](https://www.simplygon.com/blog/91543032-aaa3-44a1-97c7-02d25c3f8d20) | Artists used different reduction recipes by category. A distant building combines roughly 400 objects and 300,000 triangles into one 10,000-triangle mesh. The text and caption differ by one source object. | Merge groups whose parts disappear together. Retain outer edges and window blocks. The published counts describe another engine and scene. Our 146-triangle Map mesh makes submission cost worth checking before further reduction. |
| Impostors, [same team's sugar cane comparison](https://www.simplygon.com/blog/91543032-aaa3-44a1-97c7-02d25c3f8d20) | The team shows mesh reduction, impostor LODs and instanced impostors for vegetation. Its building example above uses a simplified mesh. | A view-dependent image proxy is a possible later test for distant clusters. Oblique roofs, changing light, depth sorting, shadows, atlas size and overdraw make a single cottage a poor first target. No HQ task requires building one. |
| Trim sheets, [Riot's VALORANT environment team](https://playvalorant.com/en-us/news/dev/the-art-of-valorant-map-environments/) | The team builds over blockouts and uses tiling textures and trim sheets on buildings and large structures, with unique treatments for selected props. | Reuse a plank edge and a course strip. Give the end cap its own UV space. Check at Mid for a stripe where repeated chips should have faded. |
| Vertex colour, [Lost Survivors](https://80.lv/articles/lost-survivors-developing-a-mobile-survival-game) | Vertex colours carry base colour and a shared map supplies material detail. Artists adjusted proportions for zoom readability. | Assign broad roof and shutter values at every stop. Preserve colour breaks at corners when merging. Remove fine marks before the windows lose contrast. |
| Baked AO, [Banished market development](https://shiningrocksoftware.com/2012-08-27-creating-artwork/) and [kit documentation](https://banishedinfo.com/mods/resources/gettingstarted) | The developer tests the blockout in game, bakes occlusion after modelling and combines it with textures and citizens. The kit describes a second UV channel and separate AO for construction models. | Bake local cavities on the matching mesh. Keep shared trim UVs apart from unique contact shading. Check how the AO is read after export and avoid painting the day shadow into a night view. |

## Which workflow to use here

**Keep the build in versioned Blender Python.** Use Geometry Nodes where
repetition helps, scripted high forms and bakes where they carry a visible
mark, then inspect the exported result in Three.js. No extra installation
is justified for this study. A persistent editor connection may shorten
exploration, but only a rebuild and a matched render can verify what it did.

### Local capability check

On this worktree I queried
`E:\Tools\blender-5.2.5-windows-x64\blender.exe` in background, factory,
offline mode with automatic script execution disabled. It identified
**Blender 5.2.5 LTS**, build `5f2fd03c4701`, Python 3.13.13. The build
reports Cycles support, glTF export and object baking. Its type registry
includes Instance on Points, Realize Instances, Multires, Bevel and Weighted
Normal. Export settings include `export_attributes` and
`export_gpu_instances`. The bake operator lists AO, NORMAL, ROUGHNESS,
DIFFUSE and EMIT among its passes. Curvature has no direct entry in that
list. For B, derive a curvature mask from the high form and bake it via
emission if useful. Inspect its contribution before packing it.

PowerShell resolved Python, Node, pnpm and uv. This checkout lacked
`frontend/node_modules`. Factory Blender listed no MCP add-on or operator
namespace and PATH resolved none of `blender-mcp`, `mcp-for-blender` and
`blender-mcp-server`. These are narrow checks. They do not survey personal
profiles, establish GPU availability or prove an export works. No project
dependencies, server or add-on were installed or started.

| Route and source | What it enables | How reproducible is it? | Safety, installation and recommendation |
|---|---|---|---|
| Headless Python, [existing village entry point](../../../tools/blender/village/build.py) | Generate parts, choose joins, build stop variants, render fixed views and export on a clean scene. | Strong when the build, seed, part order, inputs, transforms, sampling and device are recorded. Repeat a fresh build and compare counts, bounds and images. GPU and denoiser differences can move pixels. | Built-in. Review executed Python and restrict paths to the task. Disabling auto-execution does not sandbox an explicitly run script. **Default for all candidates.** |
| [Geometry Nodes instances](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/instances.html) | Lay tile families and ridge caps from a few prototypes. Reuse the same pitch and offsets to generate Mid strips. | Build the graph from source. Seed variation by stable row and column so changing a verge leaves the other tiles alone. Realising instances can expand memory sharply. | Built-in. Use local, authored nodes only. **A first.** Compare a merged export to an instanced one. Inspect the GLB extension and measured draw calls before claiming savings. |
| Multires, scripted displacement and [Cycles baking](https://docs.blender.org/manual/en/latest/render/cycles/baking.html) | Press seams and tool marks into high forms, project onto UV-mapped low meshes, keep normal and AO contributions separable. | Pin subdivision order, mesh triangulation, UVs, cage, ray distances, margins, samples and tangent convention. Hand strokes need a replayable source. Check for bleed across the opposite slope and dark rays through the sill. | Built-in. Keep high meshes and intermediate maps in task scratch. **B first.** A frozen sculpt alone cannot reproduce a script build. |
| [glTF exporter](https://docs.blender.org/manual/en/5.2/addons/scene_gltf2.html) and [HQ-00 comparison](HQ-00.md) | Expose the gap between a Blender shader and runtime materials. Check texture inputs, custom attributes, normals, primitives and repeated houses. | Pin exporter options and browser, pause motion, use the same camera and light. Reimport into a clean scene and compare with the actual runtime. | Exporter bundled. HQ-00 owns the page and capture dependencies. **All three.** No validator, browser package or asset download needed for this survey. |
| [Blender Lab MCP server](https://www.blender.org/lab/mcp-server/) and [source](https://projects.blender.org/lab/blender_mcp) | A client can inspect a live session and use Blender Python to explore a complex scene. | Selection, undo history and the open file matter. Preserve the actual edits as source and replay in a fresh process. A prompt log alone cannot rebuild the scene. | Would need the Lab add-on, server and compatible client. The Lab warns of unrestricted code execution. **Defer.** Only consider an approved, isolated trial on disposable data if inspection is the bottleneck. |
| [Community MCP for Blender, ahujasid](https://github.com/ahujasid/mcp-for-blender) | Socket connection, object and material edits, multi-angle checks and rendering. Also advertises external asset and generation services. | Pin both server and add-on revisions. Save scripts, inputs and state. A persistent session can conceal earlier manual changes. | Would need its add-on, Python server package and client configuration. Code execution, a listening socket, telemetry and external integrations need review. **Skip here.** No credentials, remote generation or asset services are needed. |

If a future MCP trial is approved, compare one fixed task such as correcting
a floating ridge cap. Record time to the first useful crop, time to a clean
scripted rebuild, manual corrections and whether the defect stays fixed in
a second view. Use an isolated machine with no secrets, restricted network
and a disposable scene. Reject a faster preview if the change cannot be
reproduced. No claim about relative MCP speed follows from the local checks.

### Export checks worth doing before the final captures

- glTF GPU instancing uses `EXT_mesh_gpu_instancing`. Blender's Geometry
  Nodes instance export is a separate experimental option in the
  [export manual](https://docs.blender.org/manual/en/5.2/addons/scene_gltf2.html).
  Repeated Blender data, repeated glTF nodes and one GPU draw are three
  different facts. Count primitives and draws, including shadow work.
- For B and C, keep base colour separate from linear data. Check tangent
  normals under raking light, then AO alone. The exporter recognises the
  `Occlusion` socket on `glTF Material Output`. AO can share red with
  roughness in green and metallic in blue when the texture layout agrees.
  Verify the intended UV set and padding down the mip chain. A procedural
  Blender material may need baking before the same pattern appears in GLB.
- [Cove's special surface code](../../../frontend/src/kits/lands/coveSurface.ts)
  tags buildings by name. Check for a difference in night window treatment
  between the baseline and a newly named candidate before crediting the
  model. Preserve the shared rig and report any mismatch.

## How to tell what failed

**The bars and tiles face different sampling problems.** At the HQ-00
height of 1,000 CSS pixels, the [orthographic camera](../../../frontend/src/render3d/camera.ts)
covers 6.5 tiles at Close and 15 at Mid. For a street-facing, unrotated
cottage, use the [28° yaw](../../../frontend/src/render3d/field.ts) and
45° pitch with the [window dimensions](../../../tools/blender/village/cottage.py)
and [beam axes](../../../tools/blender/town/shapes.py). Projecting just the
front face gives the following estimates. These are spans along the screen
axes before bevel, depth, occlusion, decimation and filtering.

| Feature and projected dimension in tiles | Close CSS px | Mid CSS px | Mid buffer px at DPR 1.25 |
|---|---:|---:|---:|
| Central vertical bar, horizontal span, 0.026 × cos 28° | 3.53 | 1.53 | 1.91 |
| Central horizontal bar, vertical span, 0.025 × cos 45° | 2.72 | 1.18 | 1.47 |
| One tile pitch along the eave, horizontal span, 0.25 × cos 28° | 33.96 | 14.72 | 18.39 |

Multiply each projected dimension by 1,000 and divide by the camera height.
A crossbar can lose contrast with a small sampling change. There is room
for a tile repeat even though its **joint** can still be subpixel.
These are front faces only. Including the top face, the crossbar's visible silhouette at
Mid is about (0.025 + 0.053) × 0.707 ≈ 3.7 CSS px; including its side, the post is
about 3.1 CSS px.
Use the actual Island fit for Map. It varies with the scene and aspect ratio.

1. **Separate distance from mesh loss.** Hold the Mid camera, daylight, grey
   override, resolution and lens fixed. Force Close then Mid. Inspect the
   eave outline and window return, then repeat in wire. A missing corner
   here points to the Mid mesh. If neither has a corner, revisit construction.
2. **Separate material from shape.** Hold that mesh and switch grey to full
   material. A border that vanishes in colour merits a value or roughness
   check. For B, compare high, low and low with normal only before adding AO.
   Compare the same step under dusk separately to expose directional paint.
3. **Separate focus from sampling.** [The current lens](../../../frontend/src/render3d/lens.ts)
   leaves the central 64% of screen height outside its blur kernel. Setting
   strength to zero also bypasses the two-sample offscreen target. For a
   blur-only test, retain the target and pass and set the kernel radius to
   zero; this needs a dev override in HQ-02, because the radius is strength × DPR. Compare the same crop in each pair, once centrally and once near
   the band. A sharper centre after bypass alone cannot be attributed to
   band blur. [RQ-01](RQ-01-report.md) and [QX-01](QX-01-report.md) already
   tested depth focus. The new question is how much building detail is lost.
4. **Separate an attractive still from repeatable delivery.** Judge at native
   size before enlarging. Compare the same views in Cycles and Three.js,
   record losses by feature, then use HQ-00's 1, 12 and 48 houses at fixed
   settings. Track frame time, draws, triangles, textures, memory, bytes and
   load time. Report GPU contention. Those grids cannot establish a complete
   island budget.

The owner decision I would carry forward is whether **individual joints**
must still read at Mid, or whether a stepped course, a clearly finished eave
and a readable opening are enough. Compare those alternatives at the same
size beside Ella before deciding how much close detail to retain.
