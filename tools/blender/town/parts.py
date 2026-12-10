"""House parts of the town kit that are neither wall nor roof: the earth floor, the chimney,
the steps before a door and the lean-to."""

import math

from mathutils import Vector

from catalogue import CHIMNEY_SINK, STEPS
from shapes import Sculpture, beam, block, boards, box, grid, mix, quad, shade, wrap
from walls import DOOR, DRESSED, MORTAR, STONE, oak

#: A chimney: its width along the ridge, its depth across it and its height from its foot
#: inside the roof to its cap.
CHIMNEY = (0.38, 0.3, 1.05)
#: A lean-to: its length along the wall, its depth, and its roof's height at the wall and at
#: its foot. A resident (1.0 tall) stands under the whole roof, its front beam and rafters
#: included; it stays lower than a storey, so its top clears the edge of a roof over a gable.
LEAN_TO = (2.0, 1.0, 1.36, 1.16)


def floor(cells=2):
    """One tile of trodden earth inside a house."""
    b = Sculpture()
    lines = [-0.5 + k / cells for k in range(cells + 1)]
    grid(b, lines, lines, lambda u, v: (u, v, 0.012),
         lambda p, u, v: mix("6F604D", "5C4F40", 0.5 + 0.5 * wrap(p, 5, 7.0)))
    return b


def chimney():
    """A stone stack, six courses of two or three stones, with a cap and a dark flue. Its
    foot is hidden in the roof."""
    b = Sculpture()
    w, d, height = CHIMNEY
    block(b, -w / 2 + 0.012, w / 2 - 0.012, -d / 2 + 0.012, d / 2 - 0.012, 0.0, height - 0.08,
          lambda p, n: mix(MORTAR[0], MORTAR[1], 0.5), r=0.01)
    courses = 6
    for c in range(courses):
        z0, z1 = (height - 0.08) * c / courses + 0.01, (height - 0.08) * (c + 1) / courses - 0.01
        # Courses break joint: two stones, then one long one between two halves.
        cuts = (-w / 2, 0.02, w / 2) if c % 2 == 0 else (-w / 2, -w / 2 + 0.1, w / 2 - 0.1, w / 2)
        for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            light, dark = STONE[(c + 2 * i) % len(STONE)]
            tint = mix(light, dark, 0.5 + 0.5 * math.sin(3.7 * c + 2.1 * i))
            block(b, x0 + 0.008, x1 - 0.008, -d / 2, d / 2, z0, z1,
                  lambda p, n, tint=tint: shade(tint, 1 + 0.06 * math.sin(11 * p.x + 9 * p.z)), r=0.02)
    cap = lambda p, n: mix(DRESSED[0], DRESSED[1], 0.4 + 0.3 * math.sin(9 * p.x))
    block(b, -w / 2 - 0.035, w / 2 + 0.035, -d / 2 - 0.035, d / 2 + 0.035, height - 0.085, height, cap, r=0.02, bottom=True)
    # Soot: the flue is a dark patch in the cap.
    quad(b, [(-w / 4, -d / 4, height + 0.002), (w / 4, -d / 4, height + 0.002), (w / 4, d / 4, height + 0.002),
             (-w / 4, d / 4, height + 0.002)], lambda p, u, v: "2B2622")
    return b


def far_chimney():
    b = Sculpture()
    w, d, height = CHIMNEY
    box(b, (-w / 2, -d / 2, CHIMNEY_SINK), (w, 0, 0), (0, d, 0), (0, 0, height - CHIMNEY_SINK),
        lambda p: mix(STONE[0][0], STONE[1][1], 0.5), skip="z")
    return b


def steps():
    """Two broad stone steps before a door: a landing level with the threshold and a lower
    tread in front of it. The origin is the middle of the doorway on the wall's face."""
    b = Sculpture()
    stone = lambda seed: lambda p, n: mix(DRESSED[0], DRESSED[1], 0.45 + 0.4 * wrap(p, 7, seed))
    half = DOOR[1] + 0.13
    block(b, -half, half, -0.4, 0.02, 0.0, STEPS, stone(1.0), r=0.022)
    for x0, x1, seed in ((-half - 0.08, -0.02, 2.0), (0.0, half + 0.08, 3.0)):
        block(b, x0, x1, -0.64, -0.38, 0.0, STEPS / 2, stone(seed), r=0.018)
    return b


def far_steps():
    b = Sculpture()
    half = DOOR[1] + 0.13
    box(b, (-half, -0.6, 0), (2 * half, 0, 0), (0, 0.62, 0), (0, 0, STEPS), lambda p: mix(DRESSED[0], DRESSED[1], 0.5),
        skip="zxXY")
    return b


def _lean_roof(y):
    """The height of the lean-to's roof at `y` (0 at the wall, negative outwards)."""
    length, depth, high, low = LEAN_TO
    return high + (high - low) * y / (depth + 0.1)


def lean_to():
    """An open shed against a wall: a board roof on two posts, and firewood stacked under
    it. The wall's face is at y = 0 and the shed stands out to -Y, two tiles along X."""
    b = Sculpture()
    length, depth, high, low = LEAN_TO
    wood, edge = oak(8.0), -depth - 0.1
    for x in (-length / 2 + 0.08, length / 2 - 0.08):
        beam(b, [(x, -depth + 0.06, 0.0), (x, -depth + 0.06, _lean_roof(-depth + 0.06) - 0.03)], 0.085, 0.085, wood)
        # A rafter from the wall to the post, and a brace under the front beam.
        beam(b, [(x, 0.0, _lean_roof(0.0) - 0.06), (x, edge + 0.04, _lean_roof(edge + 0.04) - 0.06)], 0.06, 0.07, wood,
             up=Vector((1, 0, 0)), caps=True)
        side = 1 if x < 0 else -1
        beam(b, [(x, -depth + 0.06, 0.62), (x + side * 0.26, -depth + 0.06, _lean_roof(-depth + 0.06) - 0.1)],
             0.05, 0.05, wood)
    front = _lean_roof(-depth + 0.06) - 0.075
    beam(b, [(-length / 2 + 0.02, -depth + 0.06, front), (length / 2 - 0.02, -depth + 0.06, front)], 0.07, 0.08, wood,
         caps=True)
    # The roof: boards laid down the slope, lapped at their edges.
    up = Vector((0, -edge, _lean_roof(0.0) - _lean_roof(edge)))

    def plank(board, p, v):
        return shade(mix("7D6A55", "9A846A", 0.5 + 0.5 * math.sin(2.7 * board + 0.4)), 0.9 + 0.12 * v)

    boards(b, (-length / 2 - 0.06, edge, _lean_roof(edge)), (1, 0, 0), up, length + 0.12, up.length, 9, plank, thick=0.035,
           groove=0.012, rows=3)
    # Firewood: split logs stacked against the wall, their pale ends to the front.
    for i, (x, z) in enumerate(((-0.62, 0.06), (-0.5, 0.06), (-0.38, 0.06), (-0.56, 0.165), (-0.44, 0.165), (-0.5, 0.27))):
        bark, cut = mix("6A5140", "7D624C", 0.5 + 0.5 * math.sin(5.1 * i)), mix("D9BF93", "C4A478", 0.5 + 0.5 * math.sin(3.3 * i))
        b.coil([((x, -0.44, z), 0.02), ((x, -0.436, z), 0.056), ((x, -0.41, z), 0.056), ((x, -0.08, z), 0.056)],
               [cut, cut, bark, bark], segments=6)
    return b


def far_lean_to():
    b = Sculpture()
    length, depth, *_ = LEAN_TO
    edge = -depth - 0.1
    quad(b, [(-length / 2 - 0.06, edge, _lean_roof(edge)), (length / 2 + 0.06, edge, _lean_roof(edge)),
             (length / 2 + 0.06, 0.0, _lean_roof(0.0)), (-length / 2 - 0.06, 0.0, _lean_roof(0.0))],
         lambda p, u, v: mix("7D6A55", "9A846A", 0.5))
    for x in (-length / 2 + 0.08, length / 2 - 0.08):
        box(b, (x - 0.045, -depth + 0.02, 0), (0.09, 0, 0), (0, 0.09, 0), (0, 0, _lean_roof(-depth + 0.02)),
            lambda p: mix("5B4433", "745743", 0.5), skip="zZY")
    return b
