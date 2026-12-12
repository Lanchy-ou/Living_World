"""The cottage reuses the barn's boarded wall and the town's tile sections."""

import math

import roofs
import works
from shapes import beam, block, grid, mix, shade
from street import timber

OIL = "386067"
HONEY = "FFB64D"
BONE = "FFF0C6"
POPPY = "E45437"


def window(far=False):
    """A warm little four-light window and two short, sea-green shutters."""
    b = works.far_board() if far else works.board_wall()
    for i, p in enumerate(b.points):
        if p.z >= works.PLINTH:
            b.colors[i] = mix(b.colors[i], "CA8044", 0.46)
    grid(b, (-0.249, 0.249) if far else (-0.249, -0.10, 0.091, 0.249), (0.536, 1.119),
         lambda x, z: (x, -0.064, z), lambda p, x, z: mix("FFF09C", HONEY, z - 0.5), glaze=0.46)
    if far:
        for x in (-0.385, 0.385):
            grid(b, (x - 0.086, x + 0.086), (0.5, 1.16), lambda u, v: (u, -0.063, v), lambda p, u, v: OIL)
        return b
    for x in (-0.252, 0, 0.252):
        beam(b, [(x, -0.081, 0.508), (x, -0.081, 1.139)], 0.044 if x else 0.026, 0.049,
             BONE, caps=True, r=0.011)
    for z in (0.514, 0.837, 1.139):
        beam(b, [(-0.272, -0.082, z), (0.272, -0.082, z)], 0.053, 0.042 if z != 0.837 else 0.025,
             BONE, caps=True, r=0.009)
    for x in (-0.383, 0.383):
        block(b, x - 0.084, x + 0.084, -0.091, -0.026, 0.49, 1.165,
              timber((OIL, "499587"), x), r=0.021, bottom=True)
        for z in (0.58, 1.08):
            beam(b, [(x - 0.082, -0.093, z), (x + 0.082, -0.093, z)], 0.023, 0.052, "64AF9B", r=0.01)
    beam(b, [(-0.379, -0.085, 0.477), (0.379, -0.085, 0.477)], 0.193, 0.08, "87472F", caps=True)
    # Rest the village float colours on the sill.
    for i, tone in enumerate((POPPY, BONE, POPPY)):
        b.pellet((0.152 - i * 0.102, -0.149, 0.568), (0.047, 0.047, 0.058), tone,
                 segments=6, bands=3, glaze=0.45)
    return b


def slate(end=None, far=False):
    """Re-pigment fresh tile sections, keeping the town's curved verge and ridge fit."""
    b = roofs.far_slope("tile", 2, end) if far else roofs.slope("tile", 2, end)
    # Clip the droop at the floor of this module where the verge curls down.
    for i, (p, old) in enumerate(zip(b.points, b.colors)):
        p.z = max(p.z, 0.0)
        exposure = min(1.0, old[0] * 1.5)
        blue = mix("243858", "438A96", exposure)
        b.colors[i] = shade(blue, 0.95 + 0.11 * math.cos(2 * math.tau * p.x + 3 * p.y))
        b.glaze[i] = 0.135
    return b
