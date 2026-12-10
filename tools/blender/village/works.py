"""Modules of the village kit's carpenter's shed, watermill and barn. Wall modules follow the
town kit's wall frame (one tile along X, the outer face on y = 0 looking along -Y, the body
towards +Y). A yard piece is centred on its origin, its front to -Y. A piece that stands
`outside` a wall has its origin on the wall's face, at the ground."""

import math

import village_catalogue as kit
from shapes import DOOR_HEIGHT, STOREY, WALL, Sculpture, add_point, beam, block, boards, box, grid, mix, quad, shade, smooth, wrap
from street import GREY, PLANK, timber
from walls import INSIDE, MORTAR, OAK, STONE, TIMBER_D, TIMBER_Y, _plaster, door_fill, far_wall, oak, shell

BAY = (-kit.BAY_WIDTH / 2, kit.BAY_WIDTH / 2, 0.0, DOOR_HEIGHT)


def timber_bay():
    """One tile of timber frame with a wide open bay: a post each side of it and a deep
    head beam over it, plaster in the panels beside it."""
    b = Sculpture()
    _plaster(b, (BAY,), seed=19.0)
    shell(b, (BAY,), reveal=OAK)
    wood, y = oak(8.0), TIMBER_Y
    beam(b, [(-0.5, y, STOREY - 0.055), (0.5, y, STOREY - 0.055)], TIMBER_D, 0.11, wood)
    beam(b, [(-0.5, y, 0.0), (-0.5, y, STOREY - 0.11)], 0.1, TIMBER_D, wood)
    for x in (BAY[0] - 0.03, BAY[1] + 0.03):
        beam(b, [(x, y, 0.0), (x, y, STOREY - 0.11)], 0.06, TIMBER_D, wood)
    beam(b, [(BAY[0] - 0.06, y - 0.01, DOOR_HEIGHT + 0.045), (BAY[1] + 0.06, y - 0.01, DOOR_HEIGHT + 0.045)],
         TIMBER_D + 0.02, 0.09, wood)
    return b


def far_timber_bay():
    return far_wall("timber", (BAY,))


def _log(b, x0, x1, y, z, r, seed):
    """A round log along X: bark round its side, pale sawn ends with a dark heart."""
    bark = lambda p, n: mix("5E4A3A", "7A6048", 0.5 + 0.5 * math.sin(23 * p.x + 7 * seed) * math.cos(17 * p.z))
    segments = 8
    rows = [[(x, y + r * math.cos(math.tau * k / segments), z + r * math.sin(math.tau * k / segments)) for k in range(segments)]
            for x in (x0, (x0 + x1) / 2, x1)]
    b.rings(rows, bark, closed=False)
    for ring in (rows[0][::-1], rows[-1]):
        start = len(b.points)
        for p in ring:
            add_point(b, p, mix("D9BE8E", "B89A6A", 0.4))
        b.faces.append(tuple(range(start, start + segments)))


def sawhorse():
    """A sawhorse with a log on it half sawn through, the saw left in the cut, and a heap of
    sawdust under it."""
    b = Sculpture()
    wood = timber(GREY, 2.0)
    for x in (-0.28, 0.28):
        for side in (-1, 1):
            beam(b, [(x, side * 0.17, 0.0), (x, side * 0.03, 0.47)], 0.045, 0.045, wood, caps=True)
    beam(b, [(-0.4, 0.0, 0.49), (0.4, 0.0, 0.49)], 0.08, 0.06, timber(PLANK, 4.0), caps=True)
    _log(b, -0.5, 0.48, 0.0, 0.6, 0.075, 1.0)
    # The saw: its blade standing in the cut across the log, its handle out to one side.
    box(b, (0.116, -0.06, 0.56), (0.008, 0, 0), (0, 0.42, 0), (0, 0, 0.12), lambda p: mix("8E8A84", "B5B0A8", smooth(0.56, 0.68, p.z)))
    block(b, 0.105, 0.135, 0.36, 0.47, 0.57, 0.69, timber(OAK, 2.0), r=0.012, bottom=True)
    b.pellet((0.08, 0.0, 0.0), (0.2, 0.16, 0.035), lambda p, n: mix("D8C08E", "E6D3A6", smooth(-0.3, 0.9, n.z)),
             segments=10, bands=3, core=0)
    return b


def far_sawhorse():
    b = Sculpture()
    wood = lambda p: mix(GREY[0], GREY[1], 0.5)
    box(b, (-0.4, -0.04, 0.44), (0.8, 0, 0), (0, 0.08, 0), (0, 0, 0.06), wood, skip="z")
    for x in (-0.3, 0.26):
        box(b, (x, -0.16, 0), (0.04, 0, 0), (0, 0.32, 0), (0, 0, 0.44), wood, skip="zZ")
    box(b, (-0.5, -0.07, 0.53), (0.98, 0, 0), (0, 0.14, 0), (0, 0, 0.14), lambda p: "6B5442", skip="z")
    return b


def timber_stack():
    """Sawn planks stacked on bearers to season, a stick between each two layers, and two
    logs waiting beside them."""
    b = Sculpture()
    block(b, -0.42, 0.42, -0.2, -0.12, 0.0, 0.06, timber(GREY, 1.0), r=0.01)
    block(b, -0.42, 0.42, 0.12, 0.2, 0.0, 0.06, timber(GREY, 1.0), r=0.01)
    z = 0.06
    for layer in range(5):
        for k in range(4):
            x0 = -0.45 + 0.004 * math.sin(3 * layer + k)
            y0 = -0.24 + k * 0.12
            block(b, x0, x0 + 0.9, y0 + 0.006, y0 + 0.114, z, z + 0.035,
                  lambda p, n, s=layer * 4 + k: shade(timber(PLANK, s)(p), 1.12 - 0.05 * (s % 3)), r=0.006)
        z += 0.035
        if layer < 4:
            for x in (-0.34, 0.0, 0.34):
                block(b, x - 0.015, x + 0.015, -0.25, 0.25, z, z + 0.018, timber(GREY, 5.0), r=0.004)
            z += 0.018
    for y, r in ((0.33, 0.08), (0.48, 0.065)):
        _log(b, -0.44, 0.4, y, r, r, y * 7)
    return b


def far_timber_stack():
    b = Sculpture()
    top = 0.06 + 5 * 0.035 + 4 * 0.018
    box(b, (-0.45, -0.24, 0), (0.9, 0, 0), (0, 0.48, 0), (0, 0, top), lambda p: mix(PLANK[0], PLANK[1], 0.6), skip="z")
    box(b, (-0.44, 0.2, 0), (0.84, 0, 0), (0, 0.3, 0), (0, 0, 0.15), lambda p: "6B5442", skip="z")
    return b


#: The mill wheel: its radius, its width across the paddles, the height of its axle and how
#: far its near rim stands out of the wall.
WHEEL = (0.62, 0.26, 0.5, 0.16)
PADDLES = 12


def _rim(b, y, r0, r1, z, paint, segments=24):
    rows = [[(r * math.cos(math.tau * k / segments), y, z + r * math.sin(math.tau * k / segments)) for k in range(segments)]
            for r in (r0, r1)]
    near = [[(p[0], y - 0.02, p[2]) for p in row] for row in rows]
    far = [[(p[0], y + 0.02, p[2]) for p in row] for row in rows]
    b.rings([near[1], near[0]], paint, closed=False)
    b.rings([far[0], far[1]], paint, closed=False)
    b.rings([near[1], far[1]], paint, closed=False)
    b.rings([far[0], near[0]], paint, closed=False)


def mill_wheel():
    """An undershot water wheel beside a gable wall: two rims joined by twelve paddles, spokes
    to a hub on an oak axle that runs into the wall, and a stone pier that carries the axle's
    outer end. Its lowest paddles dip under the river's water."""
    b = Sculpture()
    radius, width, axle, off = WHEEL
    y0, y1 = -off - width, -off
    wet = lambda p, n: mix(mix("5E4A3A", "7A6048", 0.5 + 0.5 * math.sin(13 * p.x + 11 * p.z)), "3E4A46",
                           0.5 * smooth(0.1, -0.1, p.z))
    for y in (y0, y1):
        _rim(b, y, radius - 0.07, radius, axle, wet)
        for k in range(6):
            a = math.tau * (k + 0.25) / 6
            beam(b, [(0.0, y, axle), (0.86 * radius * math.cos(a), y, axle + 0.86 * radius * math.sin(a))], 0.035, 0.035, wet)
    for k in range(PADDLES):
        a = math.tau * k / PADDLES
        c, s = math.cos(a), math.sin(a)
        r0, r1 = radius - 0.12, radius + 0.06
        quad(b, [(r0 * c, y0 - 0.01, axle + r0 * s), (r1 * c, y0 - 0.01, axle + r1 * s),
                 (r1 * c, y1 + 0.01, axle + r1 * s), (r0 * c, y1 + 0.01, axle + r0 * s)], lambda p, u, v: wet(p, None))
        quad(b, [(r0 * c, y1 + 0.01, axle + r0 * s), (r1 * c, y1 + 0.01, axle + r1 * s),
                 (r1 * c, y0 - 0.01, axle + r1 * s), (r0 * c, y0 - 0.01, axle + r0 * s)], lambda p, u, v: shade(wet(p, None), 0.85))
    b.coil([((0.0, 0.02, axle), 0.055), ((0.0, y0 - 0.12, axle), 0.055)], oak(4.0), segments=8)
    b.coil([((0.0, y1 + 0.02, axle), 0.09), ((0.0, y0 - 0.02, axle), 0.09)], oak(6.0), segments=8)
    # The pier in the river that carries the axle's outer end.
    pier = lambda p, n: mix(mix(STONE[1][0], STONE[1][1], 0.5 + 0.4 * wrap(p, 7, 2.0)), "6E7A70", 0.6 * smooth(0.05, -0.1, p.z))
    block(b, -0.16, 0.16, y0 - 0.26, y0 - 0.06, kit.WATER - 0.1, axle - 0.06, pier, r=0.03, steps=2)
    block(b, -0.12, 0.12, y0 - 0.24, y0 - 0.08, axle - 0.06, axle + 0.0, lambda p, n: mix(MORTAR[0], OAK[0], 0.5), r=0.02)
    return b


def far_mill_wheel():
    b = Sculpture()
    radius, width, axle, off = WHEEL
    wood = "6B5442"
    segments = 10
    for y, sign in ((-off - width, 1), (-off, -1)):
        ring = [(radius * math.cos(math.tau * k / segments), y, axle + radius * math.sin(math.tau * k / segments))
                for k in range(segments)]
        start = len(b.points)
        for p in ring[::sign]:
            add_point(b, p, wood)
        b.faces.append(tuple(range(start, start + segments)))
    box(b, (-0.16, -off - width - 0.26, kit.WATER), (0.32, 0, 0), (0, 0.2, 0), (0, 0, axle - kit.WATER),
        lambda p: mix(STONE[1][0], STONE[1][1], 0.5), skip="z")
    return b


#: The barn's boards: weathered grey-brown, a little darker at the foot; the plinth's height.
BOARD = ("8E8070", "AE9E86")
PLINTH = 0.2
CART = (-0.43, 0.43, 0.0, STOREY - 0.12)


def _board(board, p, v, seed=0.0):
    return shade(mix(BOARD[0], BOARD[1], 0.5 + 0.45 * math.sin(2.7 * board + seed)), 0.85 + 0.15 * v)


def _plinth(b, x0, x1):
    block(b, x0, x1, -0.03, WALL, 0.0, PLINTH,
          lambda p, n: mix(STONE[2][0], STONE[2][1], 0.5 + 0.4 * wrap(p, 9, 3.0)), r=0.02)


def board_wall(kind="plain"):
    """One tile of the barn's wall: upright boards on a low stone plinth. `cart` opens a cart
    door, its two leaves swung out against the wall; `door` a man's door, standing ajar;
    `upper` is the hayloft's wall over another."""
    b = Sculpture()
    hole = {"plain": None, "upper": None, "cart": CART, "door": (-0.31, 0.31, 0.0, DOOR_HEIGHT)}[kind]
    seed = {"plain": 0.0, "upper": 1.5, "cart": 3.0, "door": 5.0}[kind]
    if hole is None:
        # The hayloft's wall stands on the one below: no plinth, the boards run its full height.
        foot = 0.0 if kind == "upper" else PLINTH
        if kind == "plain":
            _plinth(b, -0.5, 0.5)
        boards(b, (-0.5, -0.02, foot), (1, 0, 0), (0, 0, 1), 1.0, STOREY - foot, 5,
               lambda board, p, v: _board(board, p, v, seed), thick=0.02)
        shell(b, ())
    else:
        hx0, hx1, _, hz1 = hole
        _plinth(b, -0.5, hx0)
        _plinth(b, hx1, 0.5)
        for x0, x1, n in ((-0.5, hx0, 1), (hx1, 0.5, 1)):
            if x1 - x0 > 0.02:
                boards(b, (x0, -0.02, PLINTH), (1, 0, 0), (0, 0, 1), x1 - x0, STOREY - PLINTH, n,
                       lambda board, p, v: _board(board, p, v, seed), thick=0.02)
        boards(b, (hx0, -0.02, hz1), (1, 0, 0), (0, 0, 1), hx1 - hx0, STOREY - hz1, 4,
               lambda board, p, v: _board(board, p, v, seed + 1), thick=0.02)
        shell(b, (hole,), reveal=BOARD)
        wood = oak(9.0)
        for x in (hx0 - 0.03, hx1 + 0.03):
            beam(b, [(x, -0.03, 0.0), (x, -0.03, hz1 + 0.06)], 0.06, 0.05, wood)
        beam(b, [(hx0 - 0.06, -0.035, hz1 + 0.03), (hx1 + 0.06, -0.035, hz1 + 0.03)], 0.05, 0.07, wood, caps=True)
        if kind == "door":
            door_fill(b, hole=hole, step=False)
        else:
            _cart_leaves(b, hx0, hx1, hz1)
    return b


def _cart_leaves(b, hx0, hx1, hz1, swing=150.0):
    """The cart door's two leaves, swung out wide against the wall, each of three boards with
    a ledge at its head and foot and a brace between them."""
    a = math.radians(swing)
    length = (hx1 - hx0) / 2 - 0.01

    def paint(board, p, v):
        brace = abs(v - (board + 0.5) / 3) < 0.07 or v < 0.08 or v > 0.92
        return shade(mix(PLANK[0], PLANK[1], 0.5 + 0.4 * math.sin(1.9 * board + 1.0)), 0.72 if brace else 1.08)

    left = (hx0 + length * math.cos(a), -0.03 - length * math.sin(a), 0.02)
    boards(b, left, (-math.cos(a), math.sin(a), 0), (0, 0, 1), length, hz1 - 0.04, 3, paint, thick=0.025)
    boards(b, (hx1, -0.03, 0.02), (-math.cos(a), -math.sin(a), 0), (0, 0, 1), length, hz1 - 0.04, 3, paint, thick=0.025)


def board_corner():
    """A corner post of the barn, tarred dark, one storey high."""
    b = Sculpture()
    block(b, -0.03, 0.15, -0.03, 0.15, 0.0, STOREY, oak(11.0), r=0.025)
    return b


def board_gable(span):
    """The boarded triangle under the barn's roof, with a small hay door."""
    b = Sculpture()
    half, top = span / 2, span / 2 + 0.06
    count = round(5 * span)
    us = [-half + 2 * half * k / count for k in range(count + 1)]
    for k in range(count):
        x0, x1 = us[k] + 0.006, us[k + 1] - 0.006
        h0, h1 = max(0.0, top - abs(x0) - 0.06), max(0.0, top - abs(x1) - 0.06)
        if max(h0, h1) <= 0:
            continue
        paint = lambda p, u, v, k=k: _board(k, p, p.z / top, 7.0)
        quad(b, [(x0, -0.02, 0.0), (x1, -0.02, 0.0), (x1, -0.02, h1), (x0, -0.02, h0)], paint)
    grid(b, (half, -half), (0.0, top), lambda u, v: (u * max(0.0, 1 - v / top), WALL, v),
         lambda p, u, v: mix(INSIDE[0], INSIDE[1], 0.5))
    # The hay door: a dark square with a plank frame, under the ridge.
    quad(b, [(-0.18, -0.025, 0.2), (0.18, -0.025, 0.2), (0.18, -0.025, 0.56), (-0.18, -0.025, 0.56)],
         lambda p, u, v: mix(INSIDE[0], INSIDE[1], 0.5))
    beam(b, [(-0.22, -0.035, 0.58), (0.22, -0.035, 0.58)], 0.04, 0.05, oak(2.0), caps=True)
    beam(b, [(-0.52, -0.035, 0.06), (0.52, -0.035, 0.06)], 0.05, 0.08, oak(4.0), caps=True)
    return b


def far_board(kind="plain"):
    b = Sculpture()
    tint = mix(BOARD[0], BOARD[1], 0.5)
    quad(b, [(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, STOREY), (-0.5, 0, STOREY)], lambda p, u, v: shade(tint, 0.9 + 0.1 * v))
    if kind != "plain":
        hx0, hx1, _, hz1 = CART if kind == "cart" else (-0.31, 0.31, 0.0, DOOR_HEIGHT)
        grid(b, (hx0, hx1), (0.0, hz1), lambda u, v: (u, -0.016, v), lambda p, u, v: INSIDE[1])
    return b


def far_board_corner():
    b = Sculpture()
    tint = mix(OAK[0], OAK[1], 0.5)
    grid(b, (-0.03, 0.15), (0.0, STOREY), lambda u, v: (u, -0.03, v), lambda p, u, v: tint)
    grid(b, (0.15, -0.03), (0.0, STOREY), lambda u, v: (-0.03, u, v), lambda p, u, v: tint)
    return b


def far_board_gable(span):
    b = Sculpture()
    half, top = span / 2, span / 2 + 0.06
    start = len(b.points)
    for x, z in ((-half, 0.0), (half, 0.0), (0.0, top)):
        add_point(b, (x, -0.01, z), mix(BOARD[0], BOARD[1], 0.5))
    b.faces.append((start, start + 1, start + 2))
    quad(b, [(-0.18, -0.02, 0.2), (0.18, -0.02, 0.2), (0.18, -0.02, 0.56), (-0.18, -0.02, 0.56)], lambda p, u, v: INSIDE[1])
    return b
