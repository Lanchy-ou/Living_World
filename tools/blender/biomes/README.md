# Landform kit (`biomes.glb`)

A clay kit of ground covers, the edges between them and the scatter that stands on them,
for temperate land and for land under snow. It is a library, not a scene: no production
module reads it, and only the development page `frontend/kits-biomes.html` shows it.

```sh
python tools/blender/biomes/build.py --blender /path/to/blender --out frontend/specimens/clay
```

Blender 5.2.5. The build writes `biomes.glb`, `biomes.record.json` (the five standard fields)
and `biomes.catalogue.json`, and refuses a piece above its budget. Two builds give the same
bytes. `python tools/blender/build.py --blender /path/to/blender` runs this build among the
other families and writes to the same folder.

| File | Holds |
| --- | --- |
| `catalogue.py` | What the kit holds: covers, pairs, edge shapes, scatter kinds, budgets, node names. Shared by the sculpt and the build. |
| `ground.py` | The look of every cover, how two covers meet, and the one-tile sheets. |
| `scatter.py` | The scatter sculpts, on the props clay kit (`../props/clay.py`). |
| `sculpt.py` | The Blender entry: builds every piece and its distance copies, exports the GLB. |
| `build.py` | The host entry: runs Blender, checks budgets, writes the record and the catalogue. |

## Conventions

Tile units, Y up, north is -z, as in the other clay files. Every piece has its sculpt at its
node name and copies for the Mid and Map stops ending in `_mid` and `_map`. All meshes share
one material and carry vertex pigment (`COLOR_0`) and `_glaze`. Every piece is one tile in
footprint and is drawn as instances of its mesh (`instancable` in the catalogue).

## Ground: the dual grid

A ground piece is one tile wide and is **centred on a corner of the world's tiles**. Its
four corners take the covers of the four tiles that meet there.

- All four corners the same cover: a swatch, `cover_<cover>_<a|b|c>`, drawn without a turn.
- Two covers: an edge piece of that pair, `edge_<first>_<second>_<shape>_<variant>`, drawn
  at a whole number of quarter turns. A pair has pieces in one order only; the same pieces
  draw both directions.
- Three or four covers at one corner, or a pair the kit does not list: no piece. A layout
  must avoid these (see `fits` in `frontend/src/kits/biomes/layout.ts`).

A catalogue row of an edge piece has `mask`, the corners that hold the pair's second cover
(NW = 1, NE = 2, SE = 4, SW = 8), and `slant`, the borders its seam crosses at 45 degrees
(N = 1, E = 2, S = 4, W = 8). A clockwise quarter turn moves every bit one place up. A
viewer draws a piece turned clockwise by `k` quarters with a turn of `-k * 90` degrees about
the up axis.

| Shape | Corners | Seam |
| --- | --- | --- |
| `c2` | two side by side | straight across |
| `c2d` | two opposite | two quarter circles, joined across the middle |
| `c1`, `c3` | one odd corner (of the second cover, of the first) | a quarter circle about the odd corner: the rounded corner of a patch, a lone tile |
| `c1s`, `c3s` | the same | a straight cut: one step of a diagonal run |
| `c1p`, `c1q`, `c3p`, `c3q` | the same | bends from a square crossing into a diagonal (slant on the border before or after the odd corner, clockwise) |

**Choosing the shape.** A seam crosses a border squarely unless both pieces at that border
cut one odd corner off and the two odd corners are the two ends of the border. Then the
seam is on a diagonal run, and both pieces take the shape that crosses that border on the
slant. For a piece with an odd corner this is so where the two tiles beyond the border
(outside the piece) have the odd corner's cover. So a staircase of tiles is drawn as one
straight diagonal, a single step in a straight run as a soft S, and the corner of a patch
or a lone tile stays round. `groundOf` in the kit page's `layout.ts` is a reference.

**Why pieces meet without a seam.** Along its border a piece shows only what its neighbour
shows there: the plain pigment, level and glaze of a cover, or the straight fade between
the border's two corners (the same fade for a square and a slanted crossing; only the
normals differ). All that gives a piece its own face is pressed in under a window that is
zero, and flat, on the border, and normals come from the height field. A test reads the
GLB and compares every border of every piece, at every stop.

Covers have levels: water and its bank are sunk, snow is raised. A seam between two levels
is a slope inside the edge piece; the ground is otherwise flat.

## Scatter

`<kind>_<variant>`, origin at ground contact, one tile or less across. Trees come in two
sizes (`small_` variants). A variant is drawn from a random generator seeded by its node
name. The catalogue's `stands_on` names the covers a kind suits; the densities the kit page
fills its maps at are `DENSITY` in `layout.ts`.

Distance copies are decimated from the sculpt after its occlusion is baked. Mid keeps at
most 60 percent of the sculpt or its budget of 800 triangles. The stress field showed that
scatter, not ground, fills the Map stop, so the Map budget of scatter is low (plan §3):
45 triangles, 70 for a tree with a crown, 110 for the bare winter tree, whose thin boughs
break apart with fewer. A catalogue row names its budget line (`budget`). `MAP_AIM` in
`catalogue.py` is what the decimation is asked for; a small plant gets less than its budget.

## Cover clays

`biomes.catalogue.json` lists under `covers` the plain clay of each cover: its pigment
(sRGB), level in tiles and glaze. These are the values on every swatch border, and the
values a viewer would give the field renderer (`frontend/src/render3d/field.ts`) to draw a
cover as a pigment instead of a mesh. The kit's grass is the field's grass (`#8FA575`).

## Kit page

`pnpm --dir frontend dev`, then `/kits-biomes.html`. Query: `view` (`map`, `cover`, `edge`,
`edges`, `scatter`, `stress`), `landform` (`temperate`, `snow`), `stop` (`Close`, `Mid`,
`Map`, and `Field` for the stress view), `hour` (14 or 23), `seed`, `at=x,z`, `bare=1`.
`frontend/tests/kit-biomes-capture.py` photographs it into the evidence sheets.
