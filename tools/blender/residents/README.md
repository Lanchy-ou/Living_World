# Clay residents

Build the figures from the repository root with Python and the Blender 5.2 executable.
Two exports with Blender 5.2.5 LTS use the same checked-in CH-01 paint strips and
single-threaded sculpt/export settings. The build has no Python package dependencies.

```sh
python tools/blender/residents/build.py --blender <executable> --out frontend/public/clay
```

`residents.record.json` records the GLB's SHA-256 and its 45,256 indexed triangles.
Each mesh contributes once to that total. The build and asset test also traverse each
resident root to enforce the 15,000-triangle budget. Counting the shared canteen on
each figure gives 14,200 triangles for Ella, 13,268 for Mia, 11,700 for Ryan and
7,636 for the neutral figure. The checked-in PNG strips in `paint/` are the source
of record for the CH-01 face paint.

## Scene contract

Clone one root per displayed resident. The roots are `ella`, `mia`, `ryan` and
`neutral`. Each stands at its local origin, soles at Y=0, front along +Z.
One unit is one tile. Ella, Mia and the neutral figure are about one tile tall.
Ryan is about 1.05. The sculpt's `HEAD_SIZE` scales the head, hair, face and head
anchor together about the chin.

| Node under each root (replace `<id>` with the root name) | Use |
| --- | --- |
| `<id>-clay` | Body with baked vertex pigments and contact shading. Ella's sling is part of her outfit. |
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

## Comparison sheets

The optional evidence command uses Pillow in the host Python. It imports each
exported GLB into Blender and uses matching orthographic cameras and studio light.

```sh
python tools/blender/residents/compare.py --blender <executable>
```

The three WebP sheets are written to `docs/tasks/post-p3.5/evidence/FE-02/`.
