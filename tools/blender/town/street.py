"""Street pieces of the town kit: what stands between the houses. A piece on a tile is
centred on it and shows its front to -Y; a fence or a low wall runs along X on a tile's edge,
and its post or pier stands on a corner; a road tile fills its tile, and a road edge lies
outside the tile's -Y edge."""

import math
import random

from mathutils import Vector

from shapes import GRASS, Sculpture, add_point, beam, block, boards, box, grid, merge, mix, placed, quad, shade, smooth, wrap
from walls import DRESSED, INSIDE, MORTAR, OAK, PLANK, STONE, oak, stone_face

#: Setts are cooler and darker than wall stone, so a street stands apart from the houses.
PAVING = [("A9A398", "8E887D"), ("9F9A91", "827D74"), ("B3AB9C", "979080"), ("958E82", "7B756A")]
DIRT = ("A89270", "8E7A5C")
RUT = "7A6850"
#: Weathered fence and furniture wood, lighter than a house's oak frame.
GREY = ("8C7A64", "A39078")
IRON = "45403B"
CLOTH = ("B5533F", "EADFC6")
LINEN = ("D8CBB0", "C2B393")
#: Heights of the fence and the low wall.
FENCE = 0.62
LOW = 0.375


def timber(pair=PLANK, seed=0.0):
    """Sawn wood with a slow grain."""
    return lambda p, n=None: mix(pair[0], pair[1], 0.5 + 0.5 * wrap(Vector((p.x, p.y, p.z * 0.4)), 8, seed))


def lathe(rows, paint, segments, *, close=True, glaze=0.0, bump=lambda j, k: 0.0):
    """A piece turned about Z from (radius, height) rows; `paint(row, k)` colours a point and
    `bump(row, k)` moves it out."""
    b = Sculpture()
    points = [[Vector(((r + bump(j, k)) * math.cos(math.tau * k / segments), (r + bump(j, k)) * math.sin(math.tau * k / segments), z))
               for k in range(segments)] for j, (r, z) in enumerate(rows)]
    b.rings(points, [[paint(j, k) for k in range(segments)] for j in range(len(rows))], closed=close, glaze=glaze)
    return b


def well():
    """A round stone well under a little board roof, with a windlass and a bucket."""
    b = Sculpture()
    segments, water = 20, "2C3D45"
    # Two courses of five stones and a coping, each course breaking joint with the one below.
    rows = [(0.43, 0.0), (0.455, 0.03), (0.455, 0.15), (0.442, 0.17), (0.455, 0.19), (0.455, 0.32), (0.442, 0.34),
            (0.478, 0.37), (0.478, 0.47), (0.46, 0.5), (0.36, 0.505), (0.34, 0.44), (0.34, 0.26)]
    kinds = ["joint", 0, 0, "joint", 1, 1, "joint", 2, 2, 2, 2, "inside", "water"]

    def joint(j, k):
        return kinds[j] == "joint" or (isinstance(kinds[j], int) and (k + 2 * kinds[j]) % 4 == 0)

    def paint(j, k):
        course = kinds[j]
        if course == "inside":
            return INSIDE[0]
        if course == "water":
            return water
        if joint(j, k):
            return mix(MORTAR[0], MORTAR[1], 0.8)
        rng = random.Random(300 + 17 * course + ((k + 2 * course) // 4) % 5)
        light, dark = DRESSED if course == 2 else STONE[rng.randrange(len(STONE))]
        return shade(mix(light, dark, rng.random()), 0.94 if course == 2 else 0.88)

    ring = lathe(rows, paint, segments, bump=lambda j, k: -0.016 if joint(j, k) and isinstance(kinds[j], int) else 0.0)
    for i in range(len(ring.points) - segments, len(ring.points)):
        ring.glaze[i] = 0.7
    merge(b, ring, placed(0, 0))
    wood = oak(9.0)
    for x in (-0.53, 0.53):
        beam(b, [(x, 0, 0.0), (x, 0, 1.34)], 0.075, 0.075, wood)
    # The windlass: a roller between the posts, its crank and a rope down into the well.
    b.coil([((-0.5, 0, 0.9), 0.04), ((0.0, 0, 0.9), 0.05), ((0.5, 0, 0.9), 0.04)], mix(OAK[0], OAK[1], 0.8), segments=8)
    b.coil([((0.57, 0, 0.9), 0.016), ((0.66, 0, 0.9), 0.016), ((0.66, 0, 0.78), 0.016), ((0.76, 0, 0.78), 0.016)], IRON,
           segments=5)
    b.coil([((0.05, 0, 0.88), 0.014), ((0.05, 0, 0.4), 0.014)], LINEN[1], segments=5)
    # The roof: two leaves of boards over a ridge along X.
    def plank(board, p, v):
        return shade(mix("7D6A55", "9A846A", 0.5 + 0.5 * math.sin(2.7 * board + 1.1)), 0.9 + 0.12 * v)

    eave, top, reach = 1.3, 1.56, 0.4
    boards(b, (-0.7, -reach, eave), (1, 0, 0), (0, reach, top - eave), 1.4, math.hypot(reach, top - eave), 6, plank, thick=0.03)
    boards(b, (0.7, reach, eave), (-1, 0, 0), (0, -reach, top - eave), 1.4, math.hypot(reach, top - eave), 6, plank, thick=0.03)
    # The bucket stands on the rim.
    staves = lathe([(0.07, 0.0), (0.085, 0.07), (0.09, 0.15), (0.075, 0.15), (0.07, 0.05)],
                   lambda j, k: IRON if j == 1 else mix(PLANK[0], PLANK[1], 0.5 + 0.5 * math.sin(2.3 * k)) if j < 3 else INSIDE[0], 8)
    merge(b, staves, placed(0.2, -0.405, 0.5))
    return b


def far_well():
    b = Sculpture()
    box(b, (-0.42, -0.42, 0), (0.84, 0, 0), (0, 0.84, 0), (0, 0, 0.5), lambda p: mix(STONE[0][0], STONE[1][1], 0.5), skip="z")
    quad(b, [(-0.3, -0.3, 0.505), (0.3, -0.3, 0.505), (0.3, 0.3, 0.505), (-0.3, 0.3, 0.505)], lambda p, u, v: "2C3D45")
    tint = mix("7D6A55", "9A846A", 0.5)
    quad(b, [(-0.7, -0.4, 1.3), (0.7, -0.4, 1.3), (0.7, 0, 1.58), (-0.7, 0, 1.58)], lambda p, u, v: tint)
    quad(b, [(0.7, 0.4, 1.3), (-0.7, 0.4, 1.3), (-0.7, 0, 1.58), (0.7, 0, 1.58)], lambda p, u, v: shade(tint, 0.9))
    for x in (-0.53, 0.53):
        box(b, (x - 0.04, -0.04, 0.5), (0.08, 0, 0), (0, 0.08, 0), (0, 0, 0.85), lambda p: mix(OAK[0], OAK[1], 0.5), skip="zZY")
    return b


#: The market stall: half its length, half its depth, the table's top, and the awning's
#: height at the front and at the back.
STALL = (0.85, 0.4, 0.6, 1.26, 1.62)


def _awning(y):
    half, deep, _, front, back = STALL
    t = (y + deep + 0.12) / (2 * deep + 0.16)
    # Cloth sags between the two rails that carry it.
    return front + (back - front) * t - 0.05 * math.sin(math.pi * t)


def stall():
    """A market stall: a board table with goods, under a striped cloth on four poles."""
    b = Sculpture()
    half, deep, table, front, back = STALL
    wood = timber(GREY, 3.0)
    for x in (-half + 0.03, half - 0.03):
        beam(b, [(x, -deep + 0.03, 0.0), (x, -deep + 0.03, _awning(-deep + 0.03))], 0.05, 0.05, wood)
        beam(b, [(x, deep - 0.03, 0.0), (x, deep - 0.03, _awning(deep - 0.03))], 0.05, 0.05, wood)
    block(b, -half + 0.02, half - 0.02, -deep + 0.02, deep - 0.08, table - 0.05, table, timber(PLANK, 5.0), r=0.014, bottom=True)
    # A linen cloth hangs from the table's front edge.
    xs = [half - 0.03 - k * (2 * half - 0.06) / 8 for k in range(9)]
    grid(b, xs[::-1], (table - 0.42, table - 0.2, table - 0.02),
         lambda u, v: (u, -deep + 0.012 + 0.012 * math.sin(19 * u) * smooth(table, table - 0.4, v), v),
         lambda p, u, v: mix(LINEN[0], LINEN[1], 0.5 + 0.4 * math.sin(19 * u + 1.5) + 0.2 * smooth(table, table - 0.4, v)))
    # The awning: eight stripes, each a strip of its own, so the colours do not run into
    # each other, close by or in the Mid copy.
    stripes, y0, y1 = 8, -deep - 0.12, deep + 0.04
    us = [-half - 0.04 + (2 * half + 0.08) * k / stripes for k in range(stripes + 1)]
    ys = [y0 + (y1 - y0) * k / 3 for k in range(4)]
    for k in range(stripes):
        grid(b, us[k:k + 2], ys, lambda u, v: (u, v, _awning(v)), lambda p, u, v, k=k: shade(CLOTH[k % 2], 0.95 + 0.08 * math.sin(7 * p.x)))
    grid(b, (us[-1], 0.0, us[0]), (ys[0], ys[-1]), lambda u, v: (u, v, _awning(v) - 0.006), lambda p, u, v: shade(CLOTH[1], 0.55))
    # A scalloped valance hangs from the front edge.
    for k in range(stripes):
        a, c = us[k], us[k + 1]
        grid(b, (a, (a + c) / 2, c), (0.0, 1.0),
             lambda u, v, a=a, c=c: (u, y0 - 0.004, _awning(y0) - (1 - v) * (0.07 + 0.05 * math.sin(math.pi * (u - a) / (c - a)))),
             lambda p, u, v, k=k: shade(CLOTH[k % 2], 0.88))
    # Goods: two baskets heaped with apples and greens, and a jug.
    for x, heap in ((-0.48, ("B8483A", "D0694A")), (-0.02, ("7FA05A", "A6BD6E"))):
        basket = lathe([(0.13, 0.0), (0.17, 0.06), (0.15, 0.062)], lambda j, k: mix("9A7B4C", "B8965F", 0.5 + 0.5 * math.sin(2.4 * k + j)), 8)
        merge(b, basket, placed(x, -0.06, table))
        b.pellet((x, -0.06, table + 0.07), (0.14, 0.14, 0.07),
                 lambda p, n, heap=heap: mix(heap[0], heap[1], smooth(-0.6, 0.6, math.sin(31 * p.x) * math.cos(29 * p.y))),
                 segments=8, bands=4, lump=0.012, lump_scale=18, core=0)
    jug = lathe([(0.06, 0.0), (0.095, 0.07), (0.085, 0.15), (0.04, 0.21), (0.05, 0.25), (0.03, 0.24)],
                lambda j, k: mix("9C5B3C", "B87550", 0.5 + 0.5 * math.sin(1.3 * j)), 8, glaze=0.35)
    merge(b, jug, placed(0.48, -0.04, table))
    return b


def far_stall():
    b = Sculpture()
    half, deep, table, front, back = STALL
    box(b, (-half, -deep, 0), (2 * half, 0, 0), (0, 2 * deep - 0.1, 0), (0, 0, table), lambda p: mix(LINEN[0], PLANK[1], 0.5), skip="zY")
    for i in range(4):
        x0, x1 = -half - 0.04 + (2 * half + 0.08) * i / 4, -half - 0.04 + (2 * half + 0.08) * (i + 1) / 4
        quad(b, [(x0, -deep - 0.12, _awning(-deep - 0.12)), (x1, -deep - 0.12, _awning(-deep - 0.12)),
                 (x1, deep + 0.04, _awning(deep + 0.04)), (x0, deep + 0.04, _awning(deep + 0.04))], lambda p, u, v, i=i: CLOTH[i % 2])
    return b


def _wheel(radius=0.27):
    """A cart wheel turned about Z, its hub up: spokes are painted between hub and rim."""
    segments = 12
    rows = [(0.06, -0.022), (radius, -0.022), (radius, 0.024), (0.88 * radius, 0.03), (0.74 * radius, 0.03), (0.7 * radius, 0.018),
            (0.09, 0.018), (0.075, 0.035), (0.055, 0.062), (0.025, 0.068)]

    def paint(j, k):
        if j in (1, 2):
            return IRON
        if j in (3, 4):
            return mix(GREY[0], GREY[1], 0.4 + 0.3 * math.sin(2.1 * k))
        if j in (5, 6):
            # Six spokes: every other point of the ring lies in the gap between two.
            return mix(GREY[0], GREY[1], 0.7) if k % 2 == 0 else "2E2924"
        return mix(OAK[0], OAK[1], 0.6) if j >= 7 else "3A322C"

    return lathe(rows, paint, segments)


def handcart():
    """A two-wheeled handcart with two sacks in it, resting on its leg."""
    b = Sculpture()
    wood, floor, shift = timber(GREY, 6.0), 0.36, -0.22

    def plank(board, p, v):
        return mix(GREY[0], GREY[1], 0.5 + 0.5 * math.sin(2.9 * board + 0.3))

    boards(b, (shift + 0.5, -0.26, floor - 0.03), (0, 1, 0), (-1, 0, 0), 0.52, 0.95, 4, plank, thick=0.03)
    for y in (-0.275, 0.25):
        block(b, shift - 0.45, shift + 0.5, y, y + 0.025, floor - 0.02, floor + 0.15, wood, r=0.008)
    block(b, shift + 0.475, shift + 0.5, -0.25, 0.25, floor - 0.02, floor + 0.15, wood, r=0.008)
    for side in (-1, 1):
        merge(b, _wheel(), placed(shift, side * 0.305, 0.27, turn=0 if side < 0 else 180, tilt=(90, 0)))
        # A shaft runs under the bed and out to the handle.
        beam(b, [(shift - 0.45, side * 0.22, floor - 0.05), (shift + 0.5, side * 0.22, floor - 0.05),
                 (shift + 1.12, side * 0.2, floor + 0.07)], 0.04, 0.04, wood, caps=True)
    beam(b, [(shift, -0.3, 0.27), (shift, 0.3, 0.27)], 0.045, 0.045, timber(OAK, 2.0))
    beam(b, [(shift + 1.08, -0.24, floor + 0.062), (shift + 1.08, 0.24, floor + 0.062)], 0.035, 0.035, wood, caps=True)
    beam(b, [(shift + 0.62, 0.0, 0.0), (shift + 0.62, 0.0, floor - 0.06)], 0.045, 0.045, wood)
    beam(b, [(shift + 0.62, -0.22, floor - 0.075), (shift + 0.62, 0.22, floor - 0.075)], 0.04, 0.035, wood)
    for x, y, turn, size in ((-0.13, -0.05, 15, 1.0), (0.2, 0.04, -30, 0.85)):
        b.pellet((shift + x, y, floor + 0.11 * size), (0.2 * size, 0.15 * size, 0.12 * size),
                 lambda p, n: mix(LINEN[0], LINEN[1], 0.5 + 0.5 * math.sin(23 * p.x + 17 * p.y)), rot=(0, 0, turn), segments=8,
                 bands=4, lump=0.012, lump_scale=9, core=0)
    return b


def far_handcart():
    b = Sculpture()
    shift, tint = -0.22, mix(GREY[0], GREY[1], 0.5)
    box(b, (shift - 0.45, -0.27, 0.3), (0.95, 0, 0), (0, 0.54, 0), (0, 0, 0.2), lambda p: tint, skip="z")
    for y in (-0.33, 0.33):
        quad(b, [(shift - 0.27, y, 0.0), (shift + 0.27, y, 0.0), (shift + 0.27, y, 0.54), (shift - 0.27, y, 0.54)][::1 if y < 0 else -1],
             lambda p, u, v: "4A4038")
    quad(b, [(shift + 0.5, -0.22, 0.31), (shift + 1.1, -0.22, 0.42), (shift + 1.1, 0.22, 0.42), (shift + 0.5, 0.22, 0.31)],
         lambda p, u, v: shade(tint, 0.9))
    return b


def _barrel():
    rows = [(0.15, 0.0), (0.167, 0.06), (0.182, 0.13), (0.188, 0.21), (0.182, 0.29), (0.167, 0.36), (0.15, 0.42), (0.132, 0.42),
            (0.128, 0.395)]

    def paint(j, k):
        if j in (1, 5):
            return IRON
        stave = mix("8C6A48", "A8855E", 0.5 + 0.5 * math.sin(1.9 * (k // 2) + 0.6))
        return shade(stave, (0.78 if k % 2 else 1.0) * (0.8 if j >= 7 else 1.0))

    return lathe(rows, paint, 12)


def barrels():
    """Three barrels: two standing and a keg on top of them."""
    b = Sculpture()
    merge(b, _barrel(), placed(-0.2, 0.06, 0, turn=10))
    merge(b, _barrel(), placed(0.19, -0.02, 0, turn=75))
    merge(b, _barrel(), placed(0.0, 0.02, 0.42, turn=40, scale=0.8))
    return b


def far_barrels():
    b = Sculpture()
    tint = mix("8C6A48", "A8855E", 0.5)
    for x, y, z, s in ((-0.2, 0.06, 0, 1), (0.19, -0.02, 0, 1), (0.0, 0.02, 0.42, 0.8)):
        box(b, (x - 0.15 * s, y - 0.15 * s, z), (0.3 * s, 0, 0), (0, 0.3 * s, 0), (0, 0, 0.42 * s), lambda p: tint, skip="z")
    return b


def _crate(w, d, h, seed):
    b = Sculpture()

    def plank(board, p, v):
        return mix(PLANK[0], "B79468", 0.5 + 0.5 * math.sin(2.3 * board + seed))

    down = (0, 0, -1)
    for origin, up, length in (((-w / 2, -d / 2, h), (1, 0, 0), w), ((w / 2, -d / 2, h), (0, 1, 0), d),
                               ((w / 2, d / 2, h), (-1, 0, 0), w), ((-w / 2, d / 2, h), (0, -1, 0), d)):
        boards(b, origin, down, up, h, length, 3, plank, thick=0.018, back=False)
    boards(b, (-w / 2, -d / 2, h - 0.018), (1, 0, 0), (0, 1, 0), w, d, 3, plank, thick=0.018, back=False)
    # A batten up each corner holds the boards.
    dark = lambda p: shade(PLANK[0], 0.8)
    for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        box(b, (x - (0.024 if x < 0 else 0.04), y - (0.024 if y < 0 else 0.04), 0), (0.064, 0, 0), (0, 0.064, 0),
            (0, 0, h + 0.004), dark, skip="z")
    return b


CRATES = ((-0.2, 0.06, 0.0, 8, (0.36, 0.32, 0.3)), (0.2, -0.03, 0.0, -12, (0.34, 0.34, 0.26)), (-0.1, 0.03, 0.305, 24, (0.3, 0.28, 0.24)))


def crates():
    """Three board crates, two on the ground and one on top."""
    b = Sculpture()
    for i, (x, y, z, turn, size) in enumerate(CRATES):
        merge(b, _crate(*size, 1.7 * i), placed(x, y, z, turn=turn))
    return b


def far_crates():
    b = Sculpture()
    for x, y, z, turn, (w, d, h) in CRATES:
        piece = Sculpture()
        box(piece, (-w / 2, -d / 2, 0), (w, 0, 0), (0, d, 0), (0, 0, h), lambda p: mix(PLANK[0], "B79468", 0.5), skip="z")
        merge(b, piece, placed(x, y, z, turn=turn))
    return b


def bench():
    """A plank bench with a back rail."""
    b = Sculpture()
    wood = timber(GREY, 4.0)
    block(b, -0.48, 0.48, -0.16, 0.12, 0.27, 0.315, timber(PLANK, 2.0), r=0.014, bottom=True)
    for x in (-0.36, 0.36):
        block(b, x - 0.03, x + 0.03, -0.13, 0.1, 0.0, 0.27, wood, r=0.01)
        beam(b, [(x, 0.13, 0.0), (x, 0.15, 0.66)], 0.05, 0.045, wood, caps=True)
    beam(b, [(-0.36, -0.01, 0.13), (0.36, -0.01, 0.13)], 0.04, 0.05, wood)
    block(b, -0.46, 0.46, 0.115, 0.14, 0.47, 0.61, timber(PLANK, 7.0), r=0.01, bottom=True)
    return b


def far_bench():
    b = Sculpture()
    tint = mix(PLANK[0], PLANK[1], 0.5)
    box(b, (-0.48, -0.16, 0), (0.96, 0, 0), (0, 0.28, 0), (0, 0, 0.315), lambda p: tint, skip="zY")
    quad(b, [(-0.46, 0.12, 0.3), (0.46, 0.12, 0.3), (0.46, 0.14, 0.61), (-0.46, 0.14, 0.61)], lambda p, u, v: shade(tint, 0.9))
    return b


#: The lamp post: its height to the bracket and where its lantern hangs.
LAMP = (1.72, 0.3)


def lamp_post():
    """A wooden post with an iron bracket and a lantern. The lantern is not lit: its panes
    are painted dark, and night scenes get their light elsewhere."""
    b = Sculpture()
    height, reach = LAMP
    block(b, -0.11, 0.11, -0.11, 0.11, 0.0, 0.13, lambda p, n: mix(DRESSED[0], DRESSED[1], 0.5 + 0.4 * math.sin(13 * p.x + 7 * p.y)),
          r=0.025)
    beam(b, [(0, 0, 0.12), (0, 0, height)], 0.075, 0.075, oak(4.0), caps=True)
    b.coil([((0, 0, height - 0.22), 0.016), ((0.03, 0, height - 0.02), 0.016), ((0.14, 0, height + 0.07), 0.016),
            ((reach - 0.04, 0, height + 0.06), 0.016), ((reach, 0, height - 0.02), 0.014), ((reach, 0, height - 0.1), 0.012)], IRON,
           segments=5)
    top, low, half = height - 0.1, height - 0.3, 0.07
    start = len(b.points)
    box(b, (reach - half, -half, low), (2 * half, 0, 0), (0, 2 * half, 0), (0, 0, top - low - 0.03), lambda p: "4F422D", skip="zZ")
    for i in range(start, len(b.points)):
        b.glaze[i] = 0.6
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        box(b, (reach + x * half - 0.012, y * half - 0.012, low), (0.024, 0, 0), (0, 0.024, 0), (0, 0, top - low - 0.03),
            lambda p: IRON, skip="zZ")
    box(b, (reach - half - 0.015, -half - 0.015, low - 0.02), (2 * half + 0.03, 0, 0), (0, 2 * half + 0.03, 0), (0, 0, 0.02),
        lambda p: IRON)
    # A four-sided cap over the panes.
    base = len(b.points)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        add_point(b, (reach + x * (half + 0.03), y * (half + 0.03), top - 0.03), IRON)
    add_point(b, (reach, 0, top + 0.03), shade(IRON, 1.2))
    b.faces += [(base + k, base + (k + 1) % 4, base + 4) for k in range(4)]
    return b


def far_lamp_post():
    b = Sculpture()
    height, reach = LAMP
    box(b, (-0.04, -0.04, 0), (0.08, 0, 0), (0, 0.08, 0), (0, 0, height), lambda p: mix(OAK[0], OAK[1], 0.5), skip="z")
    box(b, (reach - 0.08, -0.08, height - 0.3), (0.16, 0, 0), (0, 0.16, 0), (0, 0, 0.24), lambda p: "4F422D", skip="z")
    quad(b, [(0, -0.02, height), (reach, -0.02, height), (reach, -0.02, height + 0.06), (0, -0.02, height + 0.06)], lambda p, u, v: IRON)
    return b


#: The signpost's arms: (height, turn in degrees).
ARMS = ((1.2, 12), (0.98, 190))


def _arm():
    """A board cut to a point, along +X from the post."""
    b = Sculpture()
    outline = [(0.02, -0.065), (0.42, -0.065), (0.52, 0.0), (0.42, 0.065), (0.02, 0.065)]
    wood = timber(PLANK, 9.0)
    for y, order in ((-0.016, 1), (0.016, -1)):
        base = len(b.points)
        for x, z in outline:
            add_point(b, (x, y, z), shade(wood(Vector((x, y, z))), 1.0 if z else 0.92))
        b.faces.append(tuple(range(base, base + 5))[::order])
    for k in range(5):
        (x0, z0), (x1, z1) = outline[k], outline[(k + 1) % 5]
        quad(b, [(x0, 0.016, z0), (x1, 0.016, z1), (x1, -0.016, z1), (x0, -0.016, z0)], lambda p, u, v: shade(PLANK[0], 0.8))
    return b


def signpost():
    """A post at a crossing with two pointing boards."""
    b = Sculpture()
    b.pellet((0, 0, 0.02), (0.16, 0.16, 0.07), lambda p, n: mix(DIRT[0], DIRT[1], 0.5 + 0.5 * math.sin(17 * p.x + 13 * p.y)), segments=8,
             bands=3, floor=0.0, core=0)
    beam(b, [(0, 0, 0.03), (0, 0, 1.42)], 0.07, 0.07, oak(5.0))
    b.pellet((0, 0, 1.44), (0.055, 0.055, 0.05), mix(OAK[0], OAK[1], 0.7), segments=8, bands=4, core=0)
    for height, turn in ARMS:
        merge(b, _arm(), placed(0, -0.052 if turn < 90 else 0.052, height, turn=turn))
    return b


def far_signpost():
    b = Sculpture()
    box(b, (-0.04, -0.04, 0), (0.08, 0, 0), (0, 0.08, 0), (0, 0, 1.45), lambda p: mix(OAK[0], OAK[1], 0.5), skip="z")
    for height, turn in ARMS:
        piece = Sculpture()
        quad(piece, [(0.02, -0.02, -0.065), (0.5, -0.02, -0.065), (0.5, -0.02, 0.065), (0.02, -0.02, 0.065)],
             lambda p, u, v: mix(PLANK[0], PLANK[1], 0.5))
        quad(piece, [(0.5, 0.02, -0.065), (0.02, 0.02, -0.065), (0.02, 0.02, 0.065), (0.5, 0.02, 0.065)],
             lambda p, u, v: mix(PLANK[0], PLANK[1], 0.4))
        merge(b, piece, placed(0, 0, height, turn=turn))
    return b


def _fence_post(b, x=0.0, height=FENCE + 0.06):
    block(b, x - 0.042, x + 0.042, -0.042, 0.042, 0.0, height, timber(GREY, 1.0), r=0.014, steps=2)


def _pales(b, xs, y, seed):
    for i, x in enumerate(xs):
        top = FENCE - 0.05 + 0.05 * math.sin(2.7 * i + seed)
        tint = mix(GREY[0], GREY[1], 0.5 + 0.5 * math.sin(1.9 * i + seed))
        block(b, x - 0.047, x + 0.047, y - 0.024, y, 0.035, top, lambda p, n, tint=tint: shade(tint, 0.85 + 0.2 * smooth(0, FENCE, p.z)),
              r=0.012)


def fence():
    """One tile of board fence. Its post stands on its left end, half over the next piece,
    so a run shows whole posts; `fence_post` closes the right end of a run."""
    b = Sculpture()
    _fence_post(b, -0.5)
    wood = timber(GREY, 2.0)
    for z in (0.19, 0.45):
        beam(b, [(-0.5, 0.012, z), (0.5, 0.012, z)], 0.03, 0.07, wood, r=0.01)
    _pales(b, [-0.36 + 0.18 * k for k in range(5)], -0.004, 0.0)
    return b


def fence_gate():
    """A gate hung on the left post, standing a little open towards the front."""
    b = Sculpture()
    _fence_post(b, -0.5, FENCE + 0.14)
    leaf, wood = Sculpture(), timber(GREY, 5.0)
    for z in (0.17, 0.47):
        beam(leaf, [(0.0, 0.012, z), (0.86, 0.012, z)], 0.03, 0.07, wood, r=0.01, caps=True)
    beam(leaf, [(0.03, 0.014, 0.2), (0.83, 0.014, 0.44)], 0.026, 0.06, wood, r=0.01)
    _pales(leaf, [0.07 + 0.18 * k for k in range(5)], -0.004, 2.0)
    merge(b, leaf, placed(-0.45, 0.0, 0.02, turn=-20))
    return b


def fence_post():
    b = Sculpture()
    _fence_post(b)
    return b


def far_fence(kind):
    b = Sculpture()
    tint = mix(GREY[0], GREY[1], 0.5)
    if kind != "post":
        piece = Sculpture()
        x1 = 1.0 if kind == "fence" else 0.86
        quad(piece, [(0, -0.02, 0.05), (x1, -0.02, 0.05), (x1, -0.02, FENCE - 0.04), (0, -0.02, FENCE - 0.04)], lambda p, u, v: tint)
        quad(piece, [(x1, 0.02, 0.05), (0, 0.02, 0.05), (0, 0.02, FENCE - 0.04), (x1, 0.02, FENCE - 0.04)], lambda p, u, v: shade(tint, 0.9))
        merge(b, piece, placed(-0.5 if kind == "fence" else -0.45, 0, 0, turn=0 if kind == "fence" else -20))
    x = 0.0 if kind == "post" else -0.5
    box(b, (x - 0.04, -0.04, 0), (0.08, 0, 0), (0, 0.08, 0), (0, 0, FENCE + 0.06), lambda p: shade(tint, 0.9), skip="z")
    return b


def wall_low():
    """One tile of low stone wall: two courses under a row of coping stones. It runs along
    the tile's edge, half its thickness on each side."""
    b = Sculpture()
    face = Sculpture()
    stone_face(face, -0.5, 0.5, 0, 2)
    merge(b, face, placed(0, -0.1, 0))
    merge(b, face, placed(0, 0.1, 0, turn=180))
    grid(b, (-0.5, 0.5), (-0.1, 0.1), lambda u, v: (u, v, LOW - 0.004), lambda p, u, v: mix(MORTAR[0], MORTAR[1], 0.5))
    for i in range(3):
        x0, x1 = -0.5 + i / 3 + 0.012, -0.5 + (i + 1) / 3 - 0.012
        tint = mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * math.sin(2.9 * i + 0.8))
        block(b, x0, x1, -0.135, 0.135, LOW - 0.02, LOW + 0.095, lambda p, n, tint=tint: shade(tint, 1 + 0.05 * math.sin(15 * p.x)), r=0.03,
              steps=2)
    return b


def wall_low_pier():
    """A square pier that ends a low wall or turns its corner."""
    b = Sculpture()
    for c in range(3):
        light, dark = STONE[(c + 1) % len(STONE)]
        block(b, -0.15, 0.15, -0.15, 0.15, c * 0.16 + 0.006, (c + 1) * 0.16 - 0.006,
              lambda p, n, tint=mix(light, dark, 0.3 + 0.3 * c): shade(tint, 1 + 0.05 * math.sin(11 * p.x + 9 * p.y)), r=0.025)
    block(b, -0.135, 0.135, -0.135, 0.135, 0.0, 0.48, lambda p, n: mix(MORTAR[0], MORTAR[1], 0.5), r=0.01)
    block(b, -0.185, 0.185, -0.185, 0.185, 0.47, 0.56, lambda p, n: mix(DRESSED[0], DRESSED[1], 0.4), r=0.03, steps=2, bottom=True)
    return b


def far_wall_low(pier=False):
    b = Sculpture()
    tint = mix(STONE[0][0], STONE[1][1], 0.5)
    if pier:
        box(b, (-0.17, -0.17, 0), (0.34, 0, 0), (0, 0.34, 0), (0, 0, 0.56), lambda p: tint, skip="z")
    else:
        box(b, (-0.5, -0.12, 0), (1, 0, 0), (0, 0.24, 0), (0, 0, LOW + 0.09),
            lambda p: mix(DRESSED[0], DRESSED[1], 0.5) if p.z > 0.2 else tint, skip="zxX")
    return b


def road_paved():
    """One tile of setts: five rows across the street, breaking joint, their courses running
    on into the next tile along X."""
    b = Sculpture()
    face = Sculpture()
    stone_face(face, -0.5, 0.5, 0, 5, course=0.2, palette=PAVING)
    merge(b, face, placed(0, -0.5, 0.014, tilt=(-90, 0)))
    return b


def road_paved_edge():
    """Kerb stones along the edge of a paved tile, just outside it."""
    b = Sculpture()
    for i in range(3):
        x0, x1 = -0.5 + i / 3 + 0.008, -0.5 + (i + 1) / 3 - 0.008
        light, dark = PAVING[(i + 2) % len(PAVING)]
        block(b, x0, x1, -0.12, 0.0, 0.0, 0.055, lambda p, n, tint=mix(light, dark, 0.2 + 0.3 * i): tint, r=0.022)
    return b


def road_paved_corner():
    """The kerb stone outside a paved tile's corner (the tile lies towards +X and +Y)."""
    b = Sculpture()
    block(b, -0.12, 0.0, -0.12, 0.0, 0.0, 0.055, lambda p, n: mix(PAVING[2][0], PAVING[2][1], 0.4), r=0.022)
    return b


def _dirt(p):
    return mix(DIRT[0], DIRT[1], 0.5 + 0.5 * wrap(p, 5, 3.0))


def road_dirt(cells=6):
    """One tile of trodden earth with two cart ruts along X. But for the ruts its border
    is plain, so it meets the next tile whichever way that one is turned."""
    b = Sculpture()
    lines = [-0.5 + k / cells for k in range(cells + 1)]

    def rut(v):
        return max(smooth(0.14, 0.02, abs(abs(v) - 1 / 6)), 0.0)

    def paint(p, u, v):
        inner = smooth(0.5, 0.3, max(abs(u), abs(v)))
        return mix(mix(DIRT[0], DIRT[1], 0.5 + 0.5 * inner * wrap(p, 6, 3.0)), RUT, 0.75 * rut(v))

    grid(b, lines, lines, lambda u, v: (u, v, 0.012 - 0.008 * rut(v)), paint)
    return b


def road_dirt_edge():
    """Where a dirt road gives way to grass: a ragged strip outside the tile's edge."""
    b = Sculpture()
    xs = [0.5 - k / 8 for k in range(9)]

    def at(u, v):
        ragged = 0.5 + 0.5 * wrap(Vector((u, 0, 0)), 9, 5.0)
        return (u, -v * (0.14 + 0.1 * ragged), 0.012 - 0.018 * v)

    grid(b, xs, (0.0, 0.5, 1.0), at, lambda p, u, v: mix(mix(DIRT[0], DIRT[1], 0.5), GRASS, smooth(0.15, 0.95, v)))
    return b


def road_dirt_corner():
    """The same strip round the outside of a dirt tile's corner."""
    b = Sculpture()
    angles = [math.radians(270 - 90 * k / 4) for k in range(5)]
    grid(b, angles, (0.0, 0.5, 1.0), lambda u, v: (0.19 * v * math.cos(u), 0.19 * v * math.sin(u), 0.012 - 0.018 * v),
         lambda p, u, v: mix(mix(DIRT[0], DIRT[1], 0.5), GRASS, smooth(0.15, 0.95, v)))
    return b


def far_road(kind, part):
    """A road piece from the map stop: a flat patch in its mean pigment."""
    b = Sculpture()
    tint = mix(PAVING[0][0], PAVING[1][1], 0.5) if kind == "paved" else mix(DIRT[0], DIRT[1], 0.5)
    rim = shade(tint, 0.85) if kind == "paved" else mix(tint, GRASS, 0.6)
    if part == "tile":
        quad(b, [(-0.5, -0.5, 0.012), (0.5, -0.5, 0.012), (0.5, 0.5, 0.012), (-0.5, 0.5, 0.012)], lambda p, u, v: tint)
    elif part == "edge":
        quad(b, [(-0.5, -0.14, 0.02), (0.5, -0.14, 0.02), (0.5, 0.0, 0.02), (-0.5, 0.0, 0.02)], lambda p, u, v: rim)
    else:
        quad(b, [(-0.14, -0.14, 0.02), (0.0, -0.14, 0.02), (0.0, 0.0, 0.02), (-0.14, 0.0, 0.02)], lambda p, u, v: rim)
    return b
