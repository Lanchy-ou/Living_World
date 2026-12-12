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
