# Clay residents

Build the figures from the repository root with Python and the Blender 5.2 executable.
Two exports with Blender 5.2.5 LTS use the same checked-in paint strips and
single-threaded sculpt/export settings. The build has no Python package dependencies.

```sh
python tools/blender/residents/build.py --blender <executable> --out frontend/public/clay
```

`residents.record.json` records the GLB's SHA-256 and its 70,196 indexed triangles.
Each mesh contributes once to that total. The build and asset test also traverse each
resident root to enforce the 15,000-triangle budget. Counting the shared canteen on
each figure gives 14,200 triangles for Ella, 13,268 for Mia, 11,700 for Ryan, 12,752
for Leo, 13,220 for Hana and 7,636 for the neutral figure. The checked-in PNG strips
in `paint/` are the source of record for the face paint. The Ella, Mia and Ryan strips
come from CH-01. `paint.py` draws the Leo and Hana strips as flat shapes with Pillow
in the host Python; run it only to change them, then rebuild.

```sh
python tools/blender/residents/paint.py
```

## Scene contract

Clone one root per displayed resident. The roots are `ella`, `mia`, `ryan`, `leo`,
`hana` and `neutral`. Each stands at its local origin, soles at Y=0, front along +Z.
One unit is one tile. Ella, Mia, Leo, Hana and the neutral figure are about one tile
tall, measured to the tip of Leo's tuft and the top of Hana's bun. Ryan is about 1.05. The sculpt's `HEAD_SIZE` scales the head, hair, face and head
anchor together about the chin.

| Node under each root (replace `<id>` with the root name) | Use |
| --- | --- |
| `<id>-clay` | Body with baked vertex pigments and contact shading. Ella's sling, Leo's neckerchief and Hana's apron and belt pouch are part of their outfits. |
| `<id>-head` | Project this empty after transforming the pose, including when lying down. |
| `<id>-apples-hand` | Hand anchor for zero, one or two scene-supplied apple instances. |
| `<id>-canteen-hand` → `<id>-canteen` | Opposite hand with its own flask node. Set visibility from the frame on first display and every change of holder. |
| `<id>-face` (named designs) | Transparent cheek decal. The embedded atlas runs left to right through calm, happy, hungry, tired and worried. Add `index / 5` to the existing U coordinate. Use a per-instance texture transform for independent expressions. Map figures and small portraits use index zero. |
| `ryan-curls` | Fused chestnut curl mesh. Include it when greying the figure. |
| `neutral-shirt` | Shirt and sleeves with white vertex pigment and baked shading. Clone this material per instance and set its base colour to the resident accent. The neutral face is fixed. Project the resident letter at the head anchor. |

The model's horizontal position denotes the soles when standing and the centre of
the body when lying. For a lying figure, rotate the body onto its back (local X
rotation −π/2), centre its length around the pose position and lift its back onto
the ground. Apply yaw around world Y. The contact shadow stays on the ground.

## Posed figures

`poses.glb` (built by `tools/blender/poses/build.py`) holds every figure in the stance of
each starter verb. A root is `<id>-<verb>`, with `<verb>` one of `gather`, `strike`,
`combine`, `build` and `light`. It stands as the standing figure does: at its local
origin, its lowest point at Y=0, front along +Z, the middle of its ankles where the
standing figure's is. `strike` is also the stance of `cut`.

| Node under each root (replace `<pose>` with `<id>-<verb>`) | Use |
| --- | --- |
| `<pose>-clay` | The body without the head, with baked pigments and contact shading. One mesh per pose. |
| `<pose>-head-clay` | The head and hair. One mesh per figure (`<id>-head-clay`), shown by each pose under that pose's head transform. It keeps the contact shading of the standing figure. |
| `<pose>-face` (named designs) | The cheek decal, one mesh and one paint material per figure, under the same transform as the head. The atlas and its use are those of `<id>-face`. |
| `<pose>-curls` (Ryan) | The curl mesh of the figure, under the head's transform. |
| `<pose>-shirt` (neutral) | Shirt and sleeves in the pose, with white pigment, as `neutral-shirt`. |
| `<pose>-head` | The head anchor, as `<id>-head`. |
| `<pose>-tool-hand` | `strike` and `light`: the right hand, turning with it. It holds the hammer stone or the axe, or the stick at the fire. |
| `<pose>-work-hand` | `strike`: the left hand, turning with it. `combine` and `build`: the middle between both hands. In `combine` it turns with the chest; in `build` it stays upright, because the post it holds stands on the ground. |
| `<pose>-canteen-hand` → `<pose>-canteen` | `gather` only: the left hand with the flask. The other stances use both hands, so they show no flask and no apples. |
| `<pose>-hold-<specimen>` | An empty under a hand anchor with the transform of one library item (`item_<specimen>` of `library.glb`) in that hand. `poses.record.json` lists them per figure with the rule each belongs to. |

The clay parts take the figure material; anything whose name ends in `-face` keeps its
paint. A scene that greys a figure greys `-clay`, `-head-clay`, `-curls` and `-shirt`.

## Comparison sheets

The optional evidence command uses Pillow in the host Python. It imports each
exported GLB into Blender and uses matching orthographic cameras and studio light.

```sh
python tools/blender/residents/compare.py --blender <executable>
```

The three WebP sheets are written to `docs/tasks/post-p3.5/evidence/FE-02/`.

With `--task CH-03` the command sets Leo and Hana beside their CH-02 design sheets
(body views and the five expressions) and lines up all five named residents beside
the cast drawing. It reads the sheets from Git (`--sheets <revision>`, by default
`origin/task/CH-02-resident-sheets`) and writes to
`docs/tasks/post-p3.5/evidence/CH-03/`.

## Checking a rebuild

`unchanged.py` compares two GLB files node by node: transforms, vertex attributes,
indices, material values and embedded paint. Use it when adding a figure to show that
the existing ones kept their geometry and paint.

```sh
python tools/blender/residents/unchanged.py <before.glb> <after.glb>
```
