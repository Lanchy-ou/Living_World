# RQ-02 · Which clay edges need more geometry?

**Put the high-detail crowns and rocks on the RTX 3070 first.** The biggest change in Watch is the edge of a conifer tier. The broadleaf and orchard lobes also stay round as the camera pulls back. The peak with the *entire* high-detail set was **763,148 triangles** in the crafting replay at Mid. That stop ran at **140.00–156.66 fps**. Standard should retain its present files.

![Crafting replay, same place and tick. Standard left and high detail right. Close above Mid.](evidence/RQ-02/watch/woods.webp)

[Orchard](evidence/RQ-02/watch/fruit.webp) · [Rock and flower patch](evidence/RQ-02/watch/rocks.webp) · [Spring](evidence/RQ-02/watch/spring.webp) · [Cave](evidence/RQ-02/watch/cave.webp) · [Running comparison](../../../frontend/smooth.html) (open through Vite)

## What to ship if the owner approves

- **High priority for High.** Use the new island trees, bushes, boulders and loose rocks at their matching stops, and the fruit tree, apples, spring and cave from props. Use the matching high `_map` casters. These changes preserve the broad shapes and remove the largest straight segments. Recheck the spring glints and the softer pine scallops with the owner.
- **Selective library upgrade.** Take the clay bank, flint scatter and grass patch sheets. Keep the cut planes of the flint. The outcrop improves at Close, but keep its standard Mid copy pending a better reduction of the undersides. Keep standard deadwood, vines, hand items and structures for now. Keep the standard small flowers, reeds and blades unless the larger inspection view becomes a product view. The later renderer trial should judge flicker.
- **Figures.** Keep standing figures and work poses together. The high heads are candidates for portraits and Close, particularly Ryan. The map gains little from replacing every bent body and garment. Keep the standard family for general playback until portrait inspection justifies loading that pair. No need to revive retired scatter from `props.glb`.
- **Both tiers.** No whole-family swap. [The stream comparison](evidence/RQ-02/builds.json) found equal byte lengths for every attribute and the index buffer only on the fired pot, unfired pot and vine cord and their Map copies. Their positions and indices are identical. Only pigment changes at Close and only pigment and normals change on Map. Those are candidates for a shared rebake with no extra draw or geometry cost. The visual gain is small. I would keep the shipped files until a standard rebuild is otherwise needed. No integrated-GPU performance claim follows from equal buffer sizes.

These are selection recommendations. Timings below use **all** the high files so the trial is reproducible without assembling a new mix. Standard stays under the existing agreement. The proposed higher limits still need owner approval.

## What the camera measured

[Crafting samples and grid](evidence/RQ-02/timing-craft.json) · [Showcase samples and grid](evidence/RQ-02/timing-showcase.json) · [Capture conditions and asset hashes](evidence/RQ-02/watch/watch.json)

The comparison page calls `openWatch` with the recorded replay, redirects the GLBs locally, and uses the production map hash, 891 scatter placements, culling, resident fading, lens, lighting and shadow rules. The production catalogue supplies the same identifiers and anchors. The crafting run loads the work poses and library. Showcase exercises the smaller load. The page has a compact control bar in place of the app panels.

Headed Chrome on the verified RTX 3070 Laptop GPU, 1600 × 1000 CSS pixels, DPR 1.25, drawing buffer 2000 × 1155. The grid samples ticks 36, 90, 120 and 0 in order, forcing a shadow redraw at every sample. It covers land on a 5-tile grid for Mid and a 3-tile grid for Close. At each grid peak and the whole island, play from the start at 16 ticks/s for 6 seconds per round. The script checks consecutive store ticks and counts completed Watch draws. Each row gives the highest triangle count during playback including all passes, the fps in round order and the worst round's mean interval among its slowest 1% of frames.

| Replay | Stop and tile | Grid peak | Playback peak | fps by round | Slow tail, ms |
| --- | --- | ---: | ---: | --- | ---: |
| Crafting | Island | 710,500 | 714,238 | 155.01 / 146.21 / 146.52 | 39.81 |
| Crafting | Mid (42, 37) | 758,772 | 763,148 | 149.16 / 156.66 / 140.00 | 17.02 |
| Crafting | Close (41, 47) | 650,629 | 672,860 | 136.00 / 119.71 / 141.37 | 30.32 |
| Showcase | Island | 699,010 | 699,282 | 155.18 / 144.38 / 144.54 | 18.88 |
| Showcase | Mid (42, 37) | 708,968 | 708,968 | 136.70 / 152.35 / 128.50 | 32.32 |
| Showcase | Close (41, 47) | 672,857 | 662,566 | 137.52 / 132.04 / 147.19 | 25.00 |

The longer slow frames matter even where the median is 6.1 ms. A grid can miss a busier place or tick. The Showcase Close grid includes tick 120, beyond the timed window. **This is an asset trial on the current renderer.** QX-01's finer-copy promotion and drawn-copy shadows would spend the budget again. Measure that combination before choosing it. This study does not certify the final High renderer or CV-T09.

## Reading the comparisons

The Watch sheets use the production build and `craft-scripted.json` at 1600 × 1000, DPR 1. The left column uses the shipped bytes. Playwright fulfils only the local clay requests with the new bytes on the right. The cameras, ticks, visible residents and adapter must agree. Crops are lossless and unscaled. That replay has Ella, Mia and Ryan. Leo, Hana, the neutral design and combinations outside the replay are shown separately.

[Studio sheets and normal measurements](evidence/RQ-02/blender.json) use Blender Workbench to separate shape under a single grey material from unlit vertex colour. Each row has a shared scale. The grey images include exported normals and omit transparent face paint. The unlit images include baked contact shade. An edge present in both outlines is geometric. An interior patch that survives without lighting is in the pigment. Bent highlights seen only in the grey pass point to geometry or normals. The study changes several build parameters together, so their individual contributions are qualitative.

**Normal span** below is the area-weighted 95th percentile of the widest angle between corner normals within a triangle. A high value means lighting must interpolate through a large turn on that face. It can also come from hidden caps and deliberate folds. It does not measure screen-space aliasing. Exact coincident positions with different normals are counted separately. The standard island and prop meshes have no such splits. Many constant normals on rocks belong to their flat, downward-facing feet.

### Crowns, stone and water

| Subject | Standard → high triangles, Close / Mid / Map | What makes the edge |
| --- | --- | --- |
| Fruit tree, bare mesh | 4,082 → 7,634 / 1,428 → 3,511 / 898 → 1,449 | Straight chords on the rolled lobes, particularly after Mid reduction. Mid span falls from 70.71° to 57.10°. The painted light band stays visible. Apples use a shared mesh and have no independent Mid reduction. |
| Broadleaf A | 1,394 → 2,845 / 449 → 1,349 / 61 → 351 | Sparse rings and the tight Mid cap flatten both the outline and the little pressed puffs. Mid span falls from 62.48° to 43.18°. The small broadleaf and bushes have the same mechanism. |
| Conifer A | 1,752 → 3,420 / 450 → 1,304 / 60 → 324 | The original tiers turn abruptly at the hem even at Close. Decimation joins successive tips into long edges. The Mid span drops from 103.04° to 62.28°. Subdivision softens the hem while keeping the overlapping skirts. |
| Boulder A | 1,228 → 2,520 / 662 → 989 / 42 → 205 | Angular outline from sparse rings around thumb flats. Moss patches persist in unlit colour. Keep the wide presses, soften their edges. Loose rocks and pebbles show the same loss at smaller scale. |
| Spring | 6,550 → 9,795 / same as Close / 1,309 → 1,959 | Averaging the water and earth rims with their underside caps creates a severe turn. Separating those caps and refining the stones lowers Close span from 146.21° to 43.39°. The glazed highlights remain. |
| Cave | 6,388 → 14,542 / same as Close / 1,022 → 2,326 | The mouth already follows a smooth profile. Coarse samples along the lip, side stones and moss interpolation show at Close. Span falls from 40.09° to 27.67°. The dark throat is intentional. |

[Blender crowns](evidence/RQ-02/blender-broadleaves.webp) · [Pines](evidence/RQ-02/blender-conifers.webp) · [Rock](evidence/RQ-02/blender-stones.webp) · [Water, cave, apple and canteen](evidence/RQ-02/blender-landmarks.webp) · [Fruit and older trees](evidence/RQ-02/blender-trees.webp) · [Older rocks and coast](evidence/RQ-02/blender-rocks.webp)

### Smaller forms and deposits

[Grass and reeds](evidence/RQ-02/blender-blades.webp) use narrow bent coils. More sides help the rounded bases. At Mid, the ends are already thin enough that sampling matters more. [Flowers](evidence/RQ-02/blender-flowers.webp) have pressed, scalloped heads with sparse rings. Extra geometry preserves the lobes, but extreme Map reduction still leaves very few faces per stem. A constant normal on an isolated remnant there is poor evidence of smoothness. The [older tufts and moss](evidence/RQ-02/blender-tufts.webp) show the same limitations. Watch scatters the island family.

[Full banks and outcrops](evidence/RQ-02/blender-deposits-full.webp) · [Partial](evidence/RQ-02/blender-deposits-partial.webp) · [Empty](evidence/RQ-02/blender-deposits-empty.webp)

| Deposit in Watch | Diagnosis across states |
| --- | --- |
| [Clay bank](evidence/RQ-02/watch/spring.webp) | A broad bottom cap skewed rim normals even on the empty sheet. The full bank's Close span falls from 154.89° to 32.52°. The soft brown patch is painted. |
| [Flint scatter](evidence/RQ-02/watch/flint.webp) | The same base issue on the chalk pads. White and black breaks in unlit colour identify the nodules, whose cut faces should stay legible. |
| [Grass patch](evidence/RQ-02/watch/grass.webp) | Ground rim plus thin rolled blades. Extra rings help the base, while Mid thinning can still turn a blade into a wedge. |
| [Stone outcrop](evidence/RQ-02/watch/stone.webp) | Pressed pellets have coarse cheeks. The full Close span improves from 50.09° to 40.99°, but Mid rises from 89.64° to 137.57°. Transferring normals through severe collapses can leave a long triangle spanning a turn. |
| [Deadwood](evidence/RQ-02/watch/deadwood.webp) | The cut ends and bends in the path dominate. More coil sides leave the path unchanged. Full Mid span rises from 73.43° to 87.38°. |
| [Vine tangle](evidence/RQ-02/watch/vines.webp) | The foliage has angular lobes and the coils turn sharply. The new Mid copy holds the green mass better. The full Close span still rises from 70.75° to 76.20°. |


### Residents and work

[Standing in Blender](evidence/RQ-02/blender-residents.webp) · [Standing with face paint and clay material](evidence/RQ-02/gallery-residents-01.webp) · Watch portraits of [Ella](evidence/RQ-02/watch/ella.webp), [Mia](evidence/RQ-02/watch/mia.webp) and [Ryan](evidence/RQ-02/watch/ryan.webp)

Each resident has the same geometry at Close and Mid. Distance reduces the number of pixels across a curl, with no additional mesh reduction. The main surfaces already shade smoothly. Small facets survive where a long section meets a short one around the jaw or where a rounded lock has too few sides. Clothing seams are separate pieces. Their narrow dark lines include baked shade, visible even without a light.

| Figure and work sheets | Standing triangles | Gather triangles | What changed in the shared head |
| --- | ---: | ---: | --- |
| Ella [gallery](evidence/RQ-02/gallery-poses-01.webp) · [Blender](evidence/RQ-02/blender-poses-ella.webp) | 14,200 → 22,472 | 14,776 → 23,240 | More bands on the hair shell and more sides on the swept fringe round the crown and the cheek. Head span falls from 47.25° to 43.34°. The part stays sharp. |
| Mia [gallery](evidence/RQ-02/gallery-poses-04.webp) · [Blender](evidence/RQ-02/blender-poses-mia.webp) | 13,268 → 21,992 | 13,920 → 22,816 | Sparse rings on the dark dome and braid. The extra curvature shows against a pale background. Head span falls from 38.99° to 35.95°. |
| Ryan [gallery](evidence/RQ-02/gallery-poses-06.webp) · [Blender](evidence/RQ-02/blender-poses-ryan.webp) | 11,700 → 20,748 | 12,276 → 21,516 | Decimation of the fused curls leaves flat spots even up close. Retaining more of the smooth remesh and its normals brings curl span from 32.06° to 24.44°. Head span excluding curls falls from 29.45° to 18.84°. |
| Leo [gallery](evidence/RQ-02/gallery-poses-03.webp) · [Blender](evidence/RQ-02/blender-poses-leo.webp) | 12,752 → 20,726 | 13,376 → 21,574 | Finer cap and rolled locks soften the raised tips. The deep lines between locks are intentional. Head span falls from 53.26° to 45.98°. |
| Hana [gallery](evidence/RQ-02/gallery-poses-02.webp) · [Blender](evidence/RQ-02/blender-poses-hana.webp) | 13,220 → 21,070 | 13,948 → 22,006 | More samples around the bun and hair shell reduce chords. A tucked strand still meets the cheek sharply. Head span falls from 46.36° to 44.68°. |
| Neutral [gallery](evidence/RQ-02/gallery-poses-05.webp) · [Blender](evidence/RQ-02/blender-poses-neutral.webp) | 7,636 → 12,740 | 8,212 → 13,508 | Simple oval hair and chin expose the section spacing. Head span falls from 33.64° to 23.15°. |

The head measurements use the shared `gather-head-clay` mesh for each figure. Gather is also the heaviest pose. Figures include their own child meshes, including the face and flask where present. Held library items are separate. The paired gallery records the assembled draw as well.

- **Gather and light.** The forward fold shortens the inside of the waist and knees. The deep squat in [light](evidence/RQ-02/watch/light.webp) also puts the arm against the leg. The bend rings and baked contacts still give these areas strong shading. The high set smooths the outside of the limbs. It keeps the rig and joint angles.
- **Combine and strike.** The bent elbows and wrists of [combine](evidence/RQ-02/watch/combine.webp) and the lifted forearm of strike show the spacing of the arm sections. Extra circumference samples help the outline more than the crease at the bend.
- **Build.** The extended sleeves and shoulders in [build](evidence/RQ-02/watch/build.webp) have the same ring limits. At the [joint work site](evidence/RQ-02/watch/team.webp), foreshortening and overlapping hands hide most of the change by Mid.

The normal audit found one zero-area triangle each in standard Hana light and Ryan gather, and in high Hana gather and Mia gather. They have no visible area. The inventory counts their indices and the area-weighted measurements give them no weight. Check these bent seams before any figure promotion.

### Full comparison index

[Gallery data](evidence/RQ-02/gallery.json) lists all 149 entries, source copies, triangle counts, magnification and the Map lighting and turntable reset check. Each linked sheet pairs standard and high at Close and Mid. Inspect fits both versions to the same bounds. Watch scale uses the production pixel density on a plain table. The native columns show why a clear improvement in the enlarged view may disappear during play.

| File | Stored triangles, standard → high | Paired crops |
| --- | ---: | --- |
| Island | 40,985 → 82,784 | [Crowns](evidence/RQ-02/gallery-island-01.webp) · [Boulders and loose rocks](evidence/RQ-02/gallery-island-02.webp) · [Bushes and flowers](evidence/RQ-02/gallery-island-03.webp) · [Reeds and grass](evidence/RQ-02/gallery-island-04.webp) |
| Props | 46,541 → 87,269 | [Landmarks, orchard and pile](evidence/RQ-02/gallery-props-01.webp) · [Coast, moss and rock](evidence/RQ-02/gallery-props-02.webp) · [Older trees and tufts](evidence/RQ-02/gallery-props-03.webp) |
| Residents | 70,196 → 116,128 | [Standing figures](evidence/RQ-02/gallery-residents-01.webp) |
| Poses | 219,848 → 334,760 | All stances by figure in the table above |
| Library | 145,678 → 216,694 | [Bank and deadwood](evidence/RQ-02/gallery-library-01.webp) · [Flint and grass](evidence/RQ-02/gallery-library-02.webp) · [Outcrop and vines](evidence/RQ-02/gallery-library-03.webp) · items and structures below |

[Branches, clay and pots](evidence/RQ-02/gallery-library-04.webp) · [Cord and flint](evidence/RQ-02/gallery-library-05.webp) · [Grass, fruit and flake](evidence/RQ-02/gallery-library-06.webp) · [Stone, tool and unfired pot](evidence/RQ-02/gallery-library-07.webp) · [Vine](evidence/RQ-02/gallery-library-08.webp) · [Fires](evidence/RQ-02/gallery-library-09.webp) · [Sites and shelter](evidence/RQ-02/gallery-library-10.webp)

The [small items](evidence/RQ-02/blender-items-1.webp) and [remaining hand pieces](evidence/RQ-02/blender-items-2.webp) show the difference between a rounded pellet and a deliberately cut plane. A pile or carry reuses the same geometry. The [campfire](evidence/RQ-02/blender-fire.webp) and [shelter](evidence/RQ-02/blender-shelter.webp) keep strong breaks where the rolled pieces meet. More sides help individual posts at inspection scale, with little gain in the [finished scene](evidence/RQ-02/watch/shelter.webp).

[Build inventory](evidence/RQ-02/builds.json) counts each stored mesh once. Under `triangles`, `meshesByNode` lists every drawable and distance copy, and `rootsWithChildren` counts instances under a root. Empty placement transforms acquire geometry only when assembled. The GLBs and records total 14,204,839 bytes for standard and 23,142,466 bytes for high. Independent builds matched byte for byte within each set.

## Pipeline and owner decision

The opt-in [builder](../../../tools/blender/README.md) resamples the pressed shapes before baking. It subdivides the conifer tiers and restores their footprint about the pivot. It interpolates the jaw profile and face paint together. The broad underside caps have their own normals where averaging caused rim artefacts. More occlusion samples and a light colour average along connected edges reduce noisy patches without spreading colour across touching sculpts. The distance builder carries smooth source normals through edge collapses with the pigment. Tight folds remain a limit, as the outcrop shows.

Run `pnpm --dir frontend dev` and open `/smooth.html`. Start with `?asset=conifer_a&stop=Mid&scale=Watch`, then inspect the hem, rotate and switch to Night. Use `?view=island` to play the recorded scene and switch sets. The candidate files are development specimens. Promotion would require a separate production build and a combined renderer trial.

### Proposed wording for the owner

The [frozen design](../../spec/frontend-design-v0.2.md) is unchanged. The [source lines and budget guides](evidence/RQ-02/builds.json) identify the proposed edits below. Keep the current fixture history and the Map shadow and culling rule on lines 128–129. A decision to draw different shadow copies would require another measurement.

**§3.2, lines 107–111**

> Watch loads only production clay files. Standard keeps the current island scatter and its limit of 500 triangles per Mid tree. High may substitute approved denser sculpts and their matching distance copies under the same names, anchors, units, materials and catalogue. Both tiers use the same placements. Watch never loads development kits or specimens.

**§3.3, lines 115–117 and 122–127**

> At 1600 × 1000 in Chrome, Standard on Intel Iris Xe at DPR 1 allows up to 400,000 triangles per frame and 15,000 per resident. High on RTX 3070 at DPR 1.25 allows up to 1,200,000 triangles per frame and 40,000 per resident, including a work pose. Both tiers must sustain at least 60 fps while playing 16 recorded ticks per second.
>
> Use the tier's Map, Mid and Close copies at the corresponding stops. Where a copy is absent use the sculpt. Measure the busiest frame at every stop, including all passes and shadow redraws. Check a grid of Mid and Close views in both the showcase and crafting replays.

**§12, CV-T09, line 448**

> For each tier, record the reference GPU, Chrome version, DPR, replay, stop, location, peak triangles and fps at 1600 × 1000. Time Island and the busiest sampled Mid and Close views for 6 seconds each at 16 ticks per second. Verify that playback visits every recorded tick. Report the combined renderer and asset result for each tier.
