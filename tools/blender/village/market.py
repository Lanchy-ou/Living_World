"""Modules of the village kit's inn, market hall and market square. A piece that stands on a
tile is centred on it, its front to -Y; a piece that stands `outside` a wall has its origin
on the wall's face, at the ground; a post stands on a footprint's corner or edge point."""

import math

from shapes import STOREY, Sculpture, add_point, beam, block, box, grid, merge, mix, placed, quad, rounded, shade, smooth, wrap
from street import CLOTH, GREY, IRON, LINEN, timber
from walls import DRESSED, MORTAR, OAK, PLANK, STONE, oak

#: The inn's sign: how far its bracket reaches out of the wall, the bracket's height, and the
#: board's width and height. Its foot clears a resident's head.
SIGN = (0.66, 1.42, 0.46, 0.38)


def inn_sign():
    """A hanging sign without lettering: a wrought bracket out of the wall, and a framed
    board hung from two rings, painted with a plain round device (a tankard's shape in two
    colours)."""
    b = Sculpture()
    reach, height, w, h = SIGN
    b.coil([((0.0, 0.0, height), 0.018), ((0.0, -reach, height), 0.016)], IRON, segments=6)
    b.coil([((0.0, 0.0, height - 0.28), 0.012), ((0.0, -reach * 0.55, height - 0.02), 0.012)], IRON, segments=5)
    block(b, -0.05, 0.05, 0.0, 0.03, height - 0.32, height + 0.04, lambda p, n: IRON, r=0.008)
    mid = -reach / 2 - 0.04
    board_top = height - 0.07
    for y in (mid - w / 2 + 0.05, mid + w / 2 - 0.05):
        b.coil([((0.0, y, height - 0.01), 0.006), ((0.0, y, board_top), 0.006)], IRON, segments=4)
    wood = timber(OAK, 2.0)
    block(b, -0.025, 0.025, mid - w / 2, mid + w / 2, board_top - h, board_top, wood, r=0.01, bottom=True)

    def device(p, u, v):
        dy, dz = p.y - mid, p.z - (board_top - h / 2)
        ground = mix("3E8075", "4D948A", 0.5 + 0.3 * wrap(p, 9, 2.0))
        frame = abs(dy) > w / 2 - 0.06 or abs(dz) > h / 2 - 0.06
        mug = abs(dy) < 0.07 and -0.1 < dz < 0.07 or (0.07 < dy < 0.12 and -0.06 < dz < 0.03)
        froth = abs(dy) < 0.085 and 0.07 <= dz < 0.11
        return "D9C49A" if frame else "F1E8D2" if froth else "DDAA44" if mug else ground

    for x, side in ((-0.027, -1), (0.027, 1)):
        ys = [mid - w / 2 + 0.01 + (w - 0.02) * k / 12 for k in range(13)]
        zs = [board_top - h + 0.01 + (h - 0.02) * k / 10 for k in range(11)]
        grid(b, ys if side > 0 else ys[::-1], zs, lambda u, v, x=x: (x, u, v), device)
    return b


def far_inn_sign():
    b = Sculpture()
    reach, height, w, h = SIGN
    mid = -reach / 2 - 0.04
    for x, ys in ((-0.03, (mid + w / 2, mid - w / 2)), (0.03, (mid - w / 2, mid + w / 2))):
        grid(b, ys, (height - 0.07 - h, height - 0.07), lambda u, v, x=x: (x, u, v), lambda p, u, v: "4D948A")
    box(b, (-0.015, -reach, height - 0.02), (0.03, 0, 0), (0, reach, 0), (0, 0, 0.03), lambda p: IRON, skip="xXyYz")
    return b


#: The market hall's posts: their width, the stone pad's height, and the floor's top.
POST, PAD, FLAGS = 0.15, 0.16, 0.05


def hall_post():
    """An oak post of the market hall on a dressed stone pad, two curved braces rising from
    it under the plates. Its foot is on a corner or edge point of the hall's footprint."""
    b = Sculpture()
    block(b, -0.13, 0.13, -0.13, 0.13, 0.0, PAD, lambda p, n: mix(DRESSED[0], DRESSED[1], 0.5 + 0.3 * wrap(p, 9, 1.0)),
          r=0.025, steps=2)
    wood = oak(12.0)
    beam(b, [(0.0, 0.0, PAD), (0.0, 0.0, STOREY - 0.12)], POST, POST, wood, r=0.03)
    return b


def far_hall_post():
    b = Sculpture()
    box(b, (-POST / 2, -POST / 2, 0), (POST, 0, 0), (0, POST, 0), (0, 0, STOREY - 0.12), lambda p: mix(OAK[0], OAK[1], 0.5),
        skip="zZ")
    return b


def hall_plate():
    """One tile of the hall's wall plate: a heavy oak beam on the posts, and a curved brace
    from each post up under it."""
    b = Sculpture()
    wood = oak(13.0)
    beam(b, [(-0.5, 0.0, STOREY - 0.06), (0.5, 0.0, STOREY - 0.06)], 0.16, 0.13, wood, r=0.026)
    for side in (-1, 1):
        foot = (side * 0.46, 0.0, STOREY - 0.48)
        head = (side * 0.2, 0.0, STOREY - 0.12)
        bow = ((foot[0] + head[0]) / 2 + side * 0.04, 0.0, (foot[2] + head[2]) / 2 - 0.04)
        beam(b, [foot, bow, head], 0.07, 0.06, wood)
    return b


def far_hall_plate():
    b = Sculpture()
    box(b, (-0.5, -0.08, STOREY - 0.13), (1, 0, 0), (0, 0.16, 0), (0, 0, 0.13), lambda p: mix(OAK[0], OAK[1], 0.5), skip="xX")
    return b


def floor_flags():
    """One tile of the hall's floor: big worn flagstones, a little raised over the ground."""
    b = Sculpture()
    cuts = ((-0.5, -0.5, 0.02, -0.05), (0.02, -0.5, 0.5, 0.12), (-0.5, -0.05, -0.08, 0.5), (-0.08, -0.05, 0.02, 0.12),
            (-0.08, 0.12, 0.5, 0.5))
    for i, (x0, y0, x1, y1) in enumerate(cuts):
        tint = mix(*STONE[i % 4], 0.5 + 0.3 * math.sin(2.3 * i))
        block(b, x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, 0.0, FLAGS,
              lambda p, n, tint=tint, i=i: shade(tint, 0.96 + 0.06 * wrap(p, 6, i)), r=0.014)
    grid(b, (-0.5, 0.5), (-0.5, 0.5), lambda u, v: (u, v, FLAGS - 0.012), lambda p, u, v: mix(MORTAR[0], MORTAR[1], 0.5))
    return b


def far_floor_flags():
    b = Sculpture()
    quad(b, [(-0.5, -0.5, FLAGS), (0.5, -0.5, FLAGS), (0.5, 0.5, FLAGS), (-0.5, 0.5, FLAGS)],
         lambda p, u, v: mix(STONE[0][0], STONE[1][1], 0.5))
    return b


def _box(b, x, y, z, w, d, h, turn, seed, produce):
    """An open crate of produce: board sides and a heap of round things in it."""
    piece = Sculpture()
    plank = lambda p: mix(PLANK[0], "B79468", 0.5 + 0.4 * math.sin(13 * p.z + seed))
    box(piece, (-w / 2, -d / 2, 0), (w, 0, 0), (0, d, 0), (0, 0, h), plank, skip="Z")
    piece.pellet((0, 0, h + 0.005), (w / 2 - 0.01, d / 2 - 0.01, 0.085),
                 lambda p, n: mix(produce[0], produce[1], smooth(-0.6, 0.6, math.sin(41 * p.x + seed) * math.cos(37 * p.y))),
                 segments=8, bands=3, lump=0.01, lump_scale=20, core=0)
    merge(b, piece, placed(x, y, z, turn=turn))


#: The produce stall: half its length, half its depth, its table's height.
STALL = (0.8, 0.3, 0.58)
PRODUCE = (("B8483A", "D0694A"), ("7FA05A", "A6BD6E"), ("D98A3A", "E8A852"), ("9C6BA0", "B98ABD"), ("C9B26A", "DCC783"))


def stall_produce():
    """A produce stall: a plank table on two trestles, open crates of apples, greens, carrots,
    plums and onions on it and in front of it, and a plain canvas shade on two poles."""
    b = Sculpture()
    half, deep, table = STALL
    wood = timber(GREY, 6.0)
    for x in (-half + 0.14, half - 0.14):
        for side in (-1, 1):
            beam(b, [(x, side * (deep - 0.04), 0.0), (x, side * 0.04, table - 0.05)], 0.04, 0.04, wood, caps=True)
        beam(b, [(x, -deep + 0.04, table - 0.07), (x, deep - 0.04, table - 0.07)], 0.05, 0.04, wood, caps=True)
    block(b, -half, half, -deep, deep, table - 0.045, table, timber(PLANK, 3.0), r=0.012, bottom=True)
    for i, (x, w) in enumerate(((-0.52, 0.32), (-0.17, 0.3), (0.18, 0.3), (0.52, 0.3))):
        _box(b, x, -0.05, table, w, 0.36, 0.11, 4 * math.sin(3 * i), i, PRODUCE[i])
    _box(b, -0.35, -deep - 0.22, 0.0, 0.36, 0.3, 0.2, -8, 7, PRODUCE[4])
    _box(b, 0.25, -deep - 0.2, 0.0, 0.34, 0.3, 0.2, 6, 9, PRODUCE[0])
    # The shade: canvas on two poles at the back, tied forward over the table.
    for x in (-half + 0.04, half - 0.04):
        beam(b, [(x, deep + 0.02, 0.0), (x, deep + 0.02, 1.48)], 0.04, 0.04, wood, caps=True)
    us = [-half - 0.04 + (2 * half + 0.08) * k / 8 for k in range(9)]
    vs = [deep + 0.02, 0.1, -0.08]
    canvas = lambda p, u, v: shade(mix(LINEN[0], CLOTH[1], 0.5), 0.92 + 0.1 * math.sin(9 * p.x))
    sag = lambda u, v, lift: (u, v, lift - 0.16 * (deep + 0.02 - v) / (deep + 0.1)
                              - 0.03 * math.sin(math.pi * (u + half + 0.04) / (2 * half + 0.08)))
    grid(b, us[::-1], vs, lambda u, v: sag(u, v, 1.48), canvas)
    grid(b, us, vs, lambda u, v: sag(u, v, 1.475), lambda p, u, v: shade(canvas(p, u, v), 0.6))
    return b


def far_stall_produce():
    b = Sculpture()
    half, deep, table = STALL
    box(b, (-half, -deep, 0), (2 * half, 0, 0), (0, 2 * deep, 0), (0, 0, table), lambda p: mix(PLANK[0], PLANK[1], 0.5), skip="z")
    for i in range(4):
        x0 = -half + 0.05 + i * 0.38
        quad(b, [(x0, -0.2, table + 0.08), (x0 + 0.32, -0.2, table + 0.08), (x0 + 0.32, 0.15, table + 0.08), (x0, 0.15, table + 0.08)],
             lambda p, u, v, i=i: PRODUCE[i][0])
    quad(b, [(-half, -0.08, 1.32), (half, -0.08, 1.32), (half, deep + 0.02, 1.48), (-half, deep + 0.02, 1.48)],
         lambda p, u, v: mix(LINEN[0], CLOTH[1], 0.5))
    return b


#: The water trough: its length, depth, height and rim.
TROUGH = (0.8, 0.38, 0.36, 0.06)
WATER = ("2C3D45", "3D5A63")


def trough():
    """A long stone water trough on two stone feet, full nearly to the rim, a spout of a
    hollowed log running into it from a post."""
    b = Sculpture()
    w, d, h, rim = TROUGH
    stone = lambda p, n: mix(DRESSED[0], DRESSED[1], 0.45 + 0.35 * wrap(p, 8, 5.0))
    for x in (-w / 2 + 0.12, w / 2 - 0.12):
        block(b, x - 0.08, x + 0.08, -d / 2 + 0.03, d / 2 - 0.03, 0.0, 0.1, lambda p, n: mix(STONE[1][0], STONE[1][1], 0.5), r=0.02)
    outer, inner = rounded(w, d, 0.05, 2), rounded(w - 2 * rim, d - 2 * rim, 0.03, 2)
    b.rings([[(x, y, z) for x, y in outer] for z in (0.08, h)], stone, closed=False)
    b.faces.append(tuple(reversed(range(len(b.points) - 2 * len(outer), len(b.points) - len(outer)))))
    b.rings([[(x, y, h) for x, y in outer], [(x, y, h) for x, y in inner]], lambda p, n: shade(stone(p, n), 1.05), closed=False)
    b.rings([[(x, y, h) for x, y in inner], [(x, y, h - 0.05) for x, y in inner]], lambda p, n: mix(MORTAR[1], "4A4038", 0.5),
            closed=False)
    start = len(b.points)
    for x, y in inner:
        add_point(b, (x, y, h - 0.05), mix(WATER[0], WATER[1], 0.5 + 0.5 * math.sin(9 * x)), 0.9)
    b.faces.append(tuple(range(start, len(b.points))))
    # The spout: a post at the trough's end with a hollowed log pipe over the water.
    beam(b, [(w / 2 + 0.08, 0.0, 0.0), (w / 2 + 0.08, 0.0, 0.78)], 0.1, 0.1, oak(5.0), caps=True)
    b.coil([((w / 2 + 0.08, 0.0, 0.64), 0.03), ((w / 2 - 0.14, 0.0, 0.6), 0.028)], timber(OAK, 1.0), segments=6)
    return b


def far_trough():
    b = Sculpture()
    w, d, h, _ = TROUGH
    box(b, (-w / 2, -d / 2, 0), (w, 0, 0), (0, d, 0), (0, 0, h), lambda p: mix(DRESSED[0], DRESSED[1], 0.5), skip="zZ")
    quad(b, [(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (w / 2, d / 2, h), (-w / 2, d / 2, h)], lambda p, u, v: WATER[1])
    box(b, (w / 2 + 0.03, -0.05, 0), (0.1, 0, 0), (0, 0.1, 0), (0, 0, 0.78), lambda p: mix(OAK[0], OAK[1], 0.5), skip="z")
    return b


#: The notice board: its width, its foot and top, and the posts' height.
NOTICE = (0.8, 0.55, 1.2, 1.42)


def notice_board():
    """A blank notice board: a framed board on two posts under a little board roof, a few
    blank papers pinned to it."""
    b = Sculpture()
    w, z0, z1, top = NOTICE
    wood = oak(14.0)
    for x in (-w / 2 - 0.03, w / 2 + 0.03):
        beam(b, [(x, 0.0, 0.0), (x, 0.0, top)], 0.07, 0.07, wood, caps=True)
    block(b, -w / 2, w / 2, -0.02, 0.03, z0, z1, timber(PLANK, 8.0), r=0.01, bottom=True)
    for z in (z0, z1):
        beam(b, [(-w / 2 - 0.02, -0.025, z), (w / 2 + 0.02, -0.025, z)], 0.03, 0.04, wood, caps=True)
    for x, z, pw, ph, tilt in ((-0.24, 0.98, 0.18, 0.2, 3), (0.02, 1.0, 0.16, 0.13, -4), (0.22, 0.84, 0.2, 0.24, 2),
                               (-0.1, 0.72, 0.15, 0.17, -2)):
        a = math.radians(tilt)
        c, s = math.cos(a), math.sin(a)
        corners = [(x + c * dx - s * dz, -0.024, z + s * dx + c * dz) for dx, dz in ((-pw / 2, -ph / 2), (pw / 2, -ph / 2),
                                                                                   (pw / 2, ph / 2), (-pw / 2, ph / 2))]
        quad(b, corners, lambda p, u, v: mix("EFE6D2", "D9CDB2", 0.3 + 0.5 * v))
    # The roof: two boards meeting over the board.
    for side in (-1, 1):
        quad(b, [(-w / 2 - 0.1, 0.0, top + 0.12), (w / 2 + 0.1, 0.0, top + 0.12),
                 (w / 2 + 0.1, side * 0.16, top - 0.02), (-w / 2 - 0.1, side * 0.16, top - 0.02)][::side],
             lambda p, u, v: mix(GREY[0], GREY[1], 0.5 + 0.3 * math.sin(11 * p.x)))
    return b


def far_notice_board():
    b = Sculpture()
    w, z0, z1, top = NOTICE
    quad(b, [(-w / 2, -0.02, z0), (w / 2, -0.02, z0), (w / 2, -0.02, z1), (-w / 2, -0.02, z1)], lambda p, u, v: "C9B791")
    for x in (-w / 2 - 0.06, w / 2):
        box(b, (x, -0.03, 0), (0.06, 0, 0), (0, 0.06, 0), (0, 0, top), lambda p: mix(OAK[0], OAK[1], 0.5), skip="zZ")
    quad(b, [(-w / 2 - 0.1, -0.16, top - 0.02), (w / 2 + 0.1, -0.16, top - 0.02), (w / 2 + 0.1, 0.0, top + 0.12),
             (-w / 2 - 0.1, 0.0, top + 0.12)], lambda p, u, v: mix(GREY[0], GREY[1], 0.5))
    return b


#: The market cross: the half-widths and tops of its three steps, then its shaft's height.
STEPS = ((0.46, 0.12), (0.34, 0.24), (0.22, 0.36))
SHAFT = 1.7


def market_cross():
    """A stone market cross: three octagonal steps, a tapering shaft and a plain cross head."""
    b = Sculpture()
    sides = 8
    z = 0.0
    for i, (r, top) in enumerate(STEPS):
        ring = [(r * math.cos(math.tau * (k + 0.5) / sides), r * math.sin(math.tau * (k + 0.5) / sides)) for k in range(sides)]
        tint = mix(*STONE[(i + 1) % 4], 0.5)
        b.rings([[(x, y, z) for x, y in ring], [(x, y, top) for x, y in ring]],
                lambda p, n, tint=tint, i=i: shade(tint, 0.96 + 0.07 * wrap(p, 7, i)), closed=False)
        start = len(b.points)
        for x, y in ring:
            add_point(b, (x * 0.985, y * 0.985, top + 0.004), shade(tint, 1.06))
        b.faces.append(tuple(range(start, start + sides)))
        z = top - 0.01
    base = STEPS[-1][1]
    block(b, -0.12, 0.12, -0.12, 0.12, base, base + 0.16, lambda p, n: mix(DRESSED[0], DRESSED[1], 0.4), r=0.02)
    shaft = lambda p, n: mix(DRESSED[0], DRESSED[1], 0.45 + 0.3 * wrap(p, 10, 6.0))
    b.rings([[(x, y, base + 0.16 + t * (SHAFT - 0.16)) for x, y in rounded(0.14 - 0.04 * t, 0.14 - 0.04 * t, 0.025, 1)]
             for t in (0.0, 1.0)], shaft, closed=False)
    head = base + SHAFT
    block(b, -0.05, 0.05, -0.05, 0.05, head - 0.02, head + 0.36, shaft, r=0.018)
    block(b, -0.17, 0.17, -0.045, 0.045, head + 0.16, head + 0.25, shaft, r=0.018, bottom=True)
    return b


def far_market_cross():
    b = Sculpture()
    for r, top in STEPS:
        box(b, (-r, -r, 0), (2 * r, 0, 0), (0, 2 * r, 0), (0, 0, top), lambda p: mix(STONE[0][0], STONE[1][1], 0.5), skip="z")
    base = STEPS[-1][1]
    box(b, (-0.06, -0.06, base), (0.12, 0, 0), (0, 0.12, 0), (0, 0, SHAFT + 0.34), lambda p: DRESSED[1], skip="zY")
    box(b, (-0.17, -0.045, base + SHAFT + 0.16), (0.34, 0, 0), (0, 0.09, 0), (0, 0, 0.09), lambda p: DRESSED[1], skip="Y")
    return b

