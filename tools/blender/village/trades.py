"""Modules of the village kit's workshops: what a trade adds to the town kit's walls and
roofs. A wall module follows the town kit's wall frame (one tile along X, its outer face on
y = 0 looking along -Y, its body towards +Y). A piece that stands on a tile is centred on
it, its front to -Y; a piece that stands `outside` a wall has its origin on the ground in
front of it."""

import math

import village_catalogue as kit
from shapes import COURSES, DOOR_HEIGHT, Sculpture, add_point, beam, block, box, grid, mix, quad, rounded, shade, smooth, wrap
from street import IRON, timber
from walls import DRESSED, INSIDE, MORTAR, OAK, PLASTER, STONE, oak, shell, stone_face, far_wall

BAY = (-kit.BAY_WIDTH / 2, kit.BAY_WIDTH / 2, 0.0, DOOR_HEIGHT)
COAL = ("2B2622", "C2452A", "F2A044")
WATER = ("2C3D45", "3D5A63")
#: Hand-worked iron, a little lighter where it is struck.
WORN = ("4A4743", "6A6660")


def stone_bay():
    """One tile of stone wall with a wide open bay, its jambs built into the tile, so two bays
    side by side keep a pier between them. A heavy oak lintel runs over the opening."""
    b = Sculpture()
    stone_face(b, -0.5, 0.5, 0, COURSES, (BAY,))
    shell(b, (BAY,))
    beam(b, [(BAY[0] - 0.07, -0.03, DOOR_HEIGHT + 0.05), (BAY[1] + 0.07, -0.03, DOOR_HEIGHT + 0.05)], 0.09, 0.1, oak(6.0), caps=True)
    return b


def far_stone_bay():
    return far_wall("stone", (BAY,))


def _stone(p, n, seed=0.0):
    light, dark = STONE[int(4 + 3 * math.sin(7 * p.z + seed)) % 4]
    return shade(mix(light, dark, 0.5 + 0.4 * wrap(p, 7, seed)), 0.95)


#: The forge's chimney stack, built against the outside of a gable wall: its width along the
#: wall, its depth out of it and its height. It clears the ridge of a roof two tiles deep.
STACK = (0.64, 0.36, 2.95)
#: The fireplace in the stack's foot: half its width, the hearth bed's top and the opening's head.
FIRE = (0.2, 0.46, 0.92)
#: How far the hearth bed stands out of the stack.
BED = 0.3


def _coal(p, centre):
    heat = smooth(0.22, 0.0, math.hypot(p.x / 1.2, p.y - centre))
    lump = 0.5 + 0.5 * math.sin(41 * p.x) * math.cos(37 * p.y)
    return mix(mix(COAL[0], "4A3A32", lump), mix(COAL[1], COAL[2], smooth(0.35, 1.0, heat)), smooth(0.1, 0.6, heat))


def forge():
    """An open forge against the outside of a gable wall: a tall stone chimney stack with a
    sooty fireplace in its foot, a waist-high hearth bed before it with coals painted glowing at
    their heart, and a pair of bellows on a stand at its side. The wall's face is at y = 0; the
    forge stands out to -Y."""
    b = Sculpture()
    w, d, height = STACK
    half, bed, head = FIRE
    courses = 16
    course = (height - 0.1) / courses
    for c in range(courses):
        z0, z1 = c * course + 0.008, (c + 1) * course - 0.008
        light, dark = STONE[(c * 3) % len(STONE)]
        tint = mix(light, dark, 0.5 + 0.5 * math.sin(3.7 * c))
        sooty = smooth(height - 0.7, height, z1)
        paint = lambda p, n, tint=tint, sooty=sooty: mix(shade(tint, 1 + 0.06 * math.sin(11 * p.x + 9 * p.z)), "3B3430", 0.6 * sooty)
        if z0 < head:
            # Beside the fireplace: a pier on each side.
            for x0, x1 in ((-w / 2, -half), (half, w / 2)):
                block(b, x0 + 0.006, x1 - 0.006, -d, 0.0, z0, z1, paint, r=0.018)
            continue
        cuts = (-w / 2, 0.03, w / 2) if c % 2 == 0 else (-w / 2, -w / 2 + 0.14, w / 2 - 0.14, w / 2)
        for x0, x1 in zip(cuts, cuts[1:]):
            block(b, x0 + 0.006, x1 - 0.006, -d, 0.0, z0, z1, paint, r=0.018)
    block(b, -w / 2 - 0.035, w / 2 + 0.035, -d - 0.035, 0.0, height - 0.1, height,
          lambda p, n: mix(DRESSED[0], DRESSED[1], 0.4 + 0.3 * math.sin(9 * p.x)), r=0.02, bottom=True)
    quad(b, [(-w / 4, -d * 0.75, height + 0.002), (w / 4, -d * 0.75, height + 0.002), (w / 4, -d * 0.25, height + 0.002),
             (-w / 4, -d * 0.25, height + 0.002)], lambda p, u, v: "2B2622")
    # The fireplace: a sooty recess, its back the wall, under a dressed lintel.
    dark = lambda p, u, v: mix("2B2622", "4A3E36", smooth(head, bed, p.z))
    back = -0.02
    grid(b, (-half, half), (0.0, head), lambda u, v: (u, back, v), dark)
    grid(b, (-d, back), (0.0, head), lambda u, v: (-half, u, v), dark)
    grid(b, (back, -d), (0.0, head), lambda u, v: (half, u, v), dark)
    grid(b, (-half, half), (back, -d), lambda u, v: (u, v, head), dark)
    block(b, -half - 0.08, half + 0.08, -d - 0.03, -d + 0.1, head, head + 0.13,
          lambda p, n: mix(DRESSED[0], DRESSED[1], 0.5), r=0.02, bottom=True)
    # The hearth bed and its coals, which reach back into the fireplace.
    block(b, -0.36, 0.36, -d - BED, -d + 0.02, 0.0, bed - 0.04, lambda p, n: _stone(p, n, 3.0), r=0.03, steps=2)
    block(b, -0.39, 0.39, -d - BED - 0.03, -d + 0.02, bed - 0.045, bed,
          lambda p, n: mix(DRESSED[0], DRESSED[1], 0.5 + 0.3 * wrap(p, 9, 1.0)), r=0.02, steps=2, bottom=True)
    xs = [-0.26 + 0.52 * k / 6 for k in range(7)]
    ys = [-d - BED + 0.07 + (BED + 0.2) * k / 4 for k in range(5)]
    centre = -d - BED / 2 + 0.06
    grid(b, xs, ys, lambda u, v: (u, v, bed + 0.01 + 0.03 * math.sin(math.pi * (u + 0.26) / 0.52) * math.sin(math.pi * (v - ys[0]) / (ys[-1] - ys[0]))),
         lambda p, u, v: _coal(p, centre), glaze=0.15)
    # Bellows on a stand at the hearth's side, their nozzle into the bed.
    b.pellet((0.5, -d - 0.12, 0.5), (0.09, 0.19, 0.045), lambda p, n: mix("6B4A33", "8A6446", smooth(-0.5, 0.9, n.z)),
             rot=(0, 0, 10), segments=10, bands=5, taper=0.4, core=0)
    for x in (0.43, 0.57):
        beam(b, [(x, -d - 0.12, 0.0), (x, -d - 0.12, 0.45)], 0.035, 0.035, oak(2.0))
    beam(b, [(0.4, -d - 0.12, 0.45), (0.6, -d - 0.12, 0.45)], 0.24, 0.03, oak(3.0), caps=True)
    b.coil([((0.46, -d - 0.3, 0.5), 0.014), ((0.38, -d - 0.26, bed + 0.03), 0.011)], IRON, segments=5)
    # Tongs and a poker lean on the bed.
    for y, lean in ((-d - 0.22, 0.06), (-d - 0.08, -0.05)):
        b.coil([((-0.42, y, 0.0), 0.009), ((-0.42, y + lean, 0.6), 0.009)], IRON, segments=5)
    return b


def far_forge():
    b = Sculpture()
    w, d, height = STACK
    stone = lambda p: mix(STONE[0][0], STONE[1][1], 0.5)
    box(b, (-w / 2, -d, 0), (w, 0, 0), (0, d, 0), (0, 0, height), stone, skip="zY")
    box(b, (-0.38, -d - BED, 0), (0.76, 0, 0), (0, BED, 0), (0, 0, FIRE[1]), stone, skip="zY")
    quad(b, [(-0.26, -d - BED + 0.05, FIRE[1] + 0.01), (0.26, -d - BED + 0.05, FIRE[1] + 0.01), (0.26, -d, FIRE[1] + 0.01),
             (-0.26, -d, FIRE[1] + 0.01)], lambda p, u, v: COAL[1])
    quad(b, [(-FIRE[0], -d - 0.002, FIRE[1]), (FIRE[0], -d - 0.002, FIRE[1]), (FIRE[0], -d - 0.002, FIRE[2]),
             (-FIRE[0], -d - 0.002, FIRE[2])], lambda p, u, v: "2B2622")
    return b


def anvil():
    """An anvil on an elm block, a hammer resting on the block's edge."""
    b = Sculpture()
    rows = [(0.14, 0.0), (0.15, 0.04), (0.14, 0.28), (0.13, 0.3), (0.0, 0.302)]
    segments = 10
    stump = [[(r * math.cos(math.tau * k / segments), r * math.sin(math.tau * k / segments), z) for k in range(segments)]
             for r, z in rows[:-1]]
    bark = lambda j: mix("5E4A3A", "735A45", 0.5 + 0.5 * math.sin(2.7 * j))
    b.rings(stump, [[bark(j) if j < 2 else mix("B49A74", "9E8462", 0.5 + 0.5 * math.sin(3 * k)) for k in range(segments)]
                    for j in range(len(stump))], closed=False)
    b.faces.append(tuple(range(len(b.points) - segments, len(b.points))))
    iron = lambda p, n: mix(WORN[0], WORN[1], smooth(0.2, 1.0, n.z))
    block(b, -0.09, 0.09, -0.06, 0.06, 0.3, 0.33, iron, r=0.01)
    block(b, -0.05, 0.05, -0.035, 0.035, 0.33, 0.37, iron, r=0.008)
    block(b, -0.14, 0.11, -0.055, 0.055, 0.37, 0.44, iron, r=0.012, bottom=True)
    b.coil([((0.1, 0.0, 0.415), 0.034), ((0.17, 0.0, 0.42), 0.024), ((0.24, 0.0, 0.43), 0.006)], WORN[0], segments=8)
    for i in range(len(b.points) - 8 * 3, len(b.points)):
        b.glaze[i] = 0.2
    # The hammer: a handle and a head on the block beside the anvil.
    beam(b, [(-0.02, -0.1, 0.31), (0.12, -0.03, 0.31)], 0.02, 0.02, timber(OAK, 3.0), r=0.008, caps=True)
    block(b, -0.05, 0.0, -0.125, -0.075, 0.302, 0.33, iron, r=0.006)
    return b


def far_anvil():
    b = Sculpture()
    box(b, (-0.13, -0.13, 0), (0.26, 0, 0), (0, 0.26, 0), (0, 0, 0.3), lambda p: mix("5E4A3A", "735A45", 0.5), skip="zY")
    box(b, (-0.14, -0.055, 0.3), (0.36, 0, 0), (0, 0.11, 0), (0, 0, 0.14), lambda p: WORN[0], skip="zY")
    return b


def quench_trough():
    """A stone trough of water for quenching iron, a ladle hung on its rim."""
    b = Sculpture()
    w, d, h, rim = 0.64, 0.34, 0.32, 0.05
    outer, inner = rounded(w, d, 0.04, 2), rounded(w - 2 * rim, d - 2 * rim, 0.02, 2)
    stone = lambda p, n: mix(DRESSED[0], DRESSED[1], 0.45 + 0.35 * wrap(p, 8, 3.0))
    b.rings([[(x, y, z) for x, y in outer] for z in (0.0, h)], stone, closed=False)
    b.rings([[(x, y, h) for x, y in outer], [(x, y, h) for x, y in inner]], lambda p, n: shade(stone(p, n), 1.05), closed=False)
    b.rings([[(x, y, h) for x, y in inner], [(x, y, h - 0.05) for x, y in inner]], lambda p, n: mix(MORTAR[1], INSIDE[0], 0.5), closed=False)
    start = len(b.points)
    for x, y in inner:
        add_point(b, (x, y, h - 0.05), mix(WATER[0], WATER[1], 0.5 + 0.5 * math.sin(9 * x)), 0.9)
    b.faces.append(tuple(range(start, len(b.points))))
    b.coil([((0.2, -d / 2 - 0.01, h + 0.01), 0.008), ((0.2, -d / 2 - 0.02, h - 0.12), 0.008)], IRON, segments=5)
    return b


def far_quench_trough():
    b = Sculpture()
    box(b, (-0.32, -0.17, 0), (0.64, 0, 0), (0, 0.34, 0), (0, 0, 0.32), lambda p: mix(DRESSED[0], DRESSED[1], 0.5), skip="zZY")
    quad(b, [(-0.32, -0.17, 0.32), (0.32, -0.17, 0.32), (0.32, 0.17, 0.32), (-0.32, 0.17, 0.32)], lambda p, u, v: WATER[0])
    return b
