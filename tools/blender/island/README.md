# Island scatter (`island.glb`)

The scatter Watch draws on the island (FE-07): the temperate pieces of the landform kit
(`../biomes/`, ART-05) that the island uses, built again by the kit's own sculpts into a
production file. Watch loads it beside `props.glb`, which keeps the landmarks, the fruit
tree and the ground items.

```sh
python tools/blender/island/build.py --blender /path/to/blender --out frontend/public/clay
```

Blender 5.2.5, about five seconds. The build writes `island.glb` and `island.record.json`
(the five standard fields), checks that the file holds exactly the nodes of `pieces.py`
and refuses a copy above its budget. Two builds give the same bytes.
`python tools/blender/build.py --blender /path/to/blender` runs it among the other
families; it is not a specimen family, so it writes to `frontend/public/clay/`.

| File | Holds |
| --- | --- |
| `pieces.py` | The pieces Watch places (node names are the kit's), and the cap on a tree's Mid copy. |
| `sculpt.py` | The Blender entry: the kit's sculpt for each piece, finished and decimated by the kit's rule (`../biomes/sculpt.py`, loaded by path). |
| `build.py` | The host entry: runs Blender, checks nodes and budgets, writes the record. |

The kit's files are read, never written. A piece here has the kit's node name and its
Close and Map meshes; a tree's Mid copy keeps at most 500 triangles (the kit's up to 800),
so that Watch's Mid stop, whose frame the woods fill, stays within 400,000 triangles.

Left out of the kit's temperate scatter: `broadleaf_b`, `broadleaf_small_a` and `bush_c`,
whose light yellow-green crowns are close to the fruit tree's, and the fallen logs, which
on the island could be read as deadwood, a resource. Where each piece goes is
`islandScatter` in `frontend/src/render3d/field.ts`.
