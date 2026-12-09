"""Wall modules of the town kit, in two materials: coursed stone, and a timber frame filled
with plaster. Each is one tile long (X from -0.5 to 0.5) and one storey high, with its outer
face on y = 0 and its body inside the footprint. Corner modules stand on a footprint corner
(the building lies towards +X and +Y). A gable fills the triangle under a roof and is as
wide as the roof's span."""

import bisect
import math
import random

from shapes import (COURSE, COURSES, DOOR_HEIGHT, DOOR_WIDTH, STOREY, WALL, WINDOW_HEAD, WINDOW_SILL, WINDOW_WIDTH,
                    Sculpture, add_point, beam, block, boards, box, grid, mix, quad, rounded, shade, smooth, wrap)
from mathutils import Vector

#: Half the width of a mortar joint, and how far the joint lies behind the wall's face.
JOINT = 0.02
RECESS = 0.012
#: Reveals start a little in front of the wall's face, so no stone edge stands clear of them.
PROUD = -0.02

DOOR = (-DOOR_WIDTH / 2, DOOR_WIDTH / 2, 0.0, DOOR_HEIGHT)
WINDOW = (-WINDOW_WIDTH / 2, WINDOW_WIDTH / 2, WINDOW_SILL, WINDOW_HEAD)

STONE = [("D3CABA", "ACA291"), ("C8C0B2", "9F978A"), ("DAD0BC", "B5AA96"), ("CDBF9F", "B09F7E")]
DRESSED = ("D9D0BF", "C3B9A7")
MORTAR = ("A39A8A", "8E8677")
PLASTER = ("F2E7CF", "E3D4B3")
OAK = ("5B4433", "745743")
INSIDE = ("4A4038", "3A322C")
GLASS = ("27323B", "3D4C57")
#: Painted woodwork: shutters and the shop's awning.
PAINT = ("6F9490", "587B78")
PLANK = ("8A6A4C", "A27F5C")


def oak(seed=0.0):
    """Dark weathered oak with a slow grain; it repeats every tile along a wall."""
    def paint(p, n):
        return mix(OAK[0], OAK[1], 0.5 + 0.5 * wrap(Vector((p.x, p.y, p.z * 0.35)), 9, seed))
    return paint


def _pattern():
    """The joints of each course along one tile, in -0.5..0.5, staggered against the course
    below. Every stone module uses the same pattern, so courses run on across modules."""
    out, below = [], []
    for c in range(3 * COURSES):
        for attempt in range(40):
            rng = random.Random(7100 + 53 * c + attempt)
            raw = [rng.uniform(0.75, 1.25) for _ in range(rng.choice((3, 3, 4)))]
            at, joints = rng.random(), []
            for r in raw:
                joints.append(at % 1.0 - 0.5)
                at += r / sum(raw)
            joints.sort()
            clear = all(abs(abs(j) - 0.5) > 4 * JOINT for j in joints)
            apart = all(min(abs(j - k), 1 - abs(j - k)) > 0.075 for j in joints for k in below)
            if clear and apart:
                break
        out.append(joints)
        below = joints
    return out


PATTERN = _pattern()


def _stone_tint(c, index, palette=STONE):
    rng = random.Random(9000 + 97 * c + index)
    light, dark = palette[rng.choice((0, 0, 0, 1, 1, 1, 2, 2, 3))]
    return mix(light, dark, rng.random()), rng.uniform(0.0, 0.012)


def stone_face(b, x0, x1, c0, c1, holes=(), *, width=None, tiles_from=None, course=COURSE, palette=STONE):
    """The coursed face of a stone wall between x0 and x1, courses c0 to c1 (the face starts
    at z = 0 with course c0). Every stone has its own tint and stands a little proud of its
    joints. `holes` are (x0, x1, z0, z1) openings on course lines: stones stop at a jamb, a
    long stone bridges the top of each opening and the stones around it are dressed pale.
    `width(z)` is the half-width of a gable at height z. `tiles_from` is where the first
    tile starts (default x0), so the pattern lines up with the wall below. `course` is the
    height of a course and `palette` the stones' pigments (a street is paved with the same
    face laid flat)."""
    first, low, high = x0 if tiles_from is None else tiles_from, x0, x1
    for c in range(c0, c1):
        z0, z1 = (c - c0) * course, (c - c0 + 1) * course
        if width is not None:
            # A gable's course is only as long as the gable is wide at its foot.
            x0, x1 = max(low, -width(z0)), min(high, width(z0))
        beside = [h for h in holes if h[2] <= z0 + 1e-6 and z1 <= h[3] + 1e-6]
        above = [h for h in holes if abs(h[3] - z0) < 1e-6]
        joints = []
        for n in range(math.floor(x0 - first) - 1, math.ceil(x1 - first) + 1):
            for index, j in enumerate(PATTERN[c % len(PATTERN)]):
                x = first + n + 0.5 + j
                if x0 + 3 * JOINT < x < x1 - 3 * JOINT:
                    joints.append((x, index + 1))
        for hx0, hx1, *_ in beside:
            joints = [(x, i) for x, i in joints if not hx0 - 0.09 < x < hx1 + 0.09]
        for hx0, hx1, *_ in above:
            joints = [(x, i) for x, i in joints if not hx0 - 0.16 < x < hx1 + 0.16]
            joints += [(x, 90 + k) for k, x in enumerate((hx0 - 0.1, hx1 + 0.1)) if x0 + 3 * JOINT < x < x1 - 3 * JOINT]
        joints.sort()
        # Breaks between stones: joints (mortar) and jambs (the stone simply stops).
        breaks = [(x, "joint", i) for x, i in joints]
        for hx0, hx1, *_ in beside:
            breaks += [(hx0, "jamb", 0), (hx1, "open", 0)]
        breaks.sort()
        columns, at, kind, index = [], x0, "end", 0
        for x, what, i in breaks + [(x1, "end", 0)]:
            if kind != "jamb":
                dressed = bool(above) and any(hx0 - 0.2 < (at + x) / 2 < hx1 + 0.2 for hx0, hx1, *_ in above)
                dressed = dressed or what == "jamb" or kind == "open"
                tint, bulge = _stone_tint(c, index % len(PATTERN[c % len(PATTERN)]), palette)
                if dressed:
                    tint, bulge = mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * math.sin(7.3 * c + index)), 0.012
                left = at + JOINT if kind == "joint" else at
                right = x - JOINT if what == "joint" else x
                columns += [(left, tint, bulge, False), (right, tint, bulge, what == "jamb")]
                if what == "joint":
                    columns.append((x, None, 0.0, False))
            at, kind, index = x, what, i

        info = {round(x, 6): (tint, bulge) for x, tint, bulge, _ in columns}
        gaps = {i for i, column in enumerate(columns) if column[3]}
        rows = (z0, z0 + JOINT, z1 - JOINT, z1)

        def at_point(u, v, info=info, rows=rows):
            tint, bulge = info[round(u, 6)]
            mortar = tint is None or v in (rows[0], rows[3])
            x = u if width is None else max(-width(v), min(width(v), u))
            return (x, RECESS if mortar else -bulge, v)

        def paint(p, u, v, info=info, rows=rows, c=c):
            tint, _ = info[round(u, 6)]
            if tint is None or v in (rows[0], rows[3]):
                return mix(MORTAR[0], MORTAR[1], 0.5 + 0.5 * wrap(p, 6, 3.0))
            # Clay stones are kneaded, not flat: a slow drift of value over each one.
            return shade(tint, 1 + 0.06 * wrap(p, 7, 5.0 + c))

        grid(b, [x for x, *_ in columns], rows, at_point, paint, skip=lambda i, j, gaps=gaps: i in gaps)


def shell(b, holes, height=STOREY, x0=-0.5, x1=0.5, reveal=DRESSED):
    """What makes a wall face a solid wall: the reveals of its openings, a dark inner face
    and the top. The inside of a house is only seen through its openings."""
    def dark(p, u, v):
        return mix(INSIDE[0], INSIDE[1], 0.5 + 0.5 * wrap(p, 4, 9.0))

    def jamb(p, u, v):
        return mix(mix(reveal[0], reveal[1], 0.6), INSIDE[0], smooth(0.0, WALL, p.y) * 0.75)

    us = sorted({x0, x1, *(x for h in holes for x in h[:2])}, reverse=True)
    vs = sorted({0.0, height, *(z for h in holes for z in h[2:])})

    def inside(i, j):
        x, z = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
        return any(h[0] < x < h[1] and h[2] < z < h[3] for h in holes)

    grid(b, us, vs, lambda u, v: (u, WALL, v), dark, skip=inside)
    for hx0, hx1, hz0, hz1 in holes:
        grid(b, (PROUD, WALL), (hz0, hz1), lambda u, v: (hx0, u, v), jamb)
        grid(b, (WALL, PROUD), (hz0, hz1), lambda u, v: (hx1, u, v), jamb)
        grid(b, (hx1, hx0), (PROUD, WALL), lambda u, v: (u, v, hz1), jamb)
        if hz0 > 0:
            grid(b, (hx0, hx1), (PROUD, WALL), lambda u, v: (u, v, hz0), jamb)
    grid(b, (x0, x1), (0.0, WALL), lambda u, v: (u, v, height), lambda p, u, v: mix(MORTAR[0], MORTAR[1], 0.5))


def window_fill(b, hole=WINDOW, sill=True):
    """A small unglazed-looking window: a dark pane set back in the wall behind a wooden
    cross, and a stone sill that stands out from the face."""
    hx0, hx1, hz0, hz1 = hole
    y = 0.55 * WALL

    def pane(p, u, v):
        return mix(GLASS[0], GLASS[1], smooth(hz0, hz1, p.z) * 0.8 + 0.2 * wrap(p, 9, 2.0))

    grid(b, (hx0, (hx0 + hx1) / 2, hx1), (hz0, (hz0 + hz1) / 2, hz1), lambda u, v: (u, y, v), pane, glaze=0.55)
    wood = oak(4.0)
    beam(b, [((hx0 + hx1) / 2, y - 0.02, hz0), ((hx0 + hx1) / 2, y - 0.02, hz1)], 0.035, 0.035, wood, r=0.008)
    beam(b, [(hx0, y - 0.022, (hz0 + hz1) / 2), (hx1, y - 0.022, (hz0 + hz1) / 2)], 0.035, 0.035, wood, r=0.008)
    if sill:
        block(b, hx0 - 0.06, hx1 + 0.06, -0.05, 0.03, hz0 - 0.05, hz0 + 0.012,
              lambda p, n: mix(DRESSED[0], DRESSED[1], 0.3 + 0.3 * wrap(p, 8, 1.0)), r=0.014, bottom=True)


def door_fill(b, hole=DOOR, swing=30.0, step=True):
    """A plank door standing ajar into the house, so the doorway shows both its door and its
    dark opening, and a stone step in front of it."""
    hx0, hx1, _, hz1 = hole
    width, a = hx1 - hx0 - 0.02, math.radians(swing)
    hinge = Vector((hx0 + 0.01, 0.5 * WALL, 0.0))
    along, out = Vector((math.cos(a), math.sin(a), 0)), Vector((math.sin(a), -math.cos(a), 0))
    planks, groove = 4, 0.012
    us = [0.0]
    for k in range(1, planks):
        us += [k * width / planks - groove, k * width / planks, k * width / planks + groove]
    us.append(width)
    seams = {round(k * width / planks, 6) for k in range(1, planks)}

    def at(u, v):
        return hinge + along * u + out * (0.004 if round(u, 6) in seams else 0.022) + Vector((0, 0, v))

    def plank(p, u, v):
        board = min(planks - 1, int(u / width * planks))
        wood = mix("8A6A4C", "A27F5C", 0.5 + 0.5 * math.sin(2.1 * board + 0.7) + 0.2 * wrap(p, 11, 6.0))
        if round(u, 6) in seams:
            wood = shade(wood, 0.55)
        # Hands and weather darken the foot of a door.
        return shade(wood, 1 - 0.18 * smooth(0.35, 0.0, v))

    grid(b, us, (0.012, 0.45 * hz1, 0.9 * hz1, hz1 - 0.012), at, plank)
    # The free edge of the leaf and its two ledges.
    end = hinge + along * width
    quad(b, [end + out * 0.022 + Vector((0, 0, 0.012)), end - out * 0.022 + Vector((0, 0, 0.012)),
             end - out * 0.022 + Vector((0, 0, hz1 - 0.012)), end + out * 0.022 + Vector((0, 0, hz1 - 0.012))],
         lambda p, u, v: shade("8A6A4C", 0.8))
    for z in (0.22 * hz1, 0.78 * hz1):
        beam(b, [hinge + along * 0.03 + out * 0.03 + Vector((0, 0, z)),
                 hinge + along * (width - 0.03) + out * 0.03 + Vector((0, 0, z))], 0.03, 0.07,
             lambda p, n: mix("6E5239", "86674A", 0.5 + 0.5 * wrap(p, 12, 8.0)), r=0.01, caps=True)
    if step:
        block(b, hx0 - 0.07, hx1 + 0.07, -0.15, 0.02, 0.0, 0.05,
              lambda p, n: mix(DRESSED[0], DRESSED[1], 0.5 + 0.4 * wrap(p, 8, 1.0)), r=0.02)


def shutters(b, hole=WINDOW, y=-0.04):
    """Two board shutters folded back against the wall, one on each side of a window."""
    hx0, hx1, hz0, hz1 = hole
    leaf = (hx1 - hx0) / 2

    def paint(board, p, v):
        return shade(mix(PAINT[0], PAINT[1], 0.5 + 0.5 * math.sin(2.3 * board + 11 * p.x)), 1 - 0.12 * smooth(0.3, 0.0, v))

    for x in (hx0 - leaf - 0.012, hx1 + 0.012):
        boards(b, (x, y, hz0), (1, 0, 0), (0, 0, 1), leaf, hz1 - hz0, 3, paint, back=False)
        for z in (hz0 + 0.09, hz1 - 0.09):
            box(b, (x + 0.012, y - 0.034, z - 0.025), (leaf - 0.024, 0, 0), (0, 0.012, 0), (0, 0, 0.05),
                lambda p: shade(PAINT[1], 0.82), skip="Y")


def string_course(b):
    """A band of dressed stone at the foot of an upper storey."""
    beam(b, [(-0.5, -0.012, 0.045), (0.5, -0.012, 0.045)], 0.06, 0.09,
         lambda p, n: mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * wrap(p, 5, 2.0)), r=0.02)


def stone_wall(kind="plain"):
    """One tile of stone wall: plain, with a door, a window or a shuttered window, or one of
    the two upper-storey pieces, whose courses carry on from the storey below."""
    b = Sculpture()
    upper = kind.startswith("upper")
    holes = (DOOR,) if kind == "door" else (WINDOW,) if kind in ("window", "shutters", "upper_window") else ()
    first = COURSES if upper else 0
    stone_face(b, -0.5, 0.5, first, first + COURSES, holes)
    shell(b, holes)
    if holes == (WINDOW,):
        window_fill(b)
    if kind == "shutters":
        shutters(b)
    if kind == "door":
        door_fill(b)
    if upper:
        string_course(b)
    return b


def stone_corner():
    """Quoins: dressed stones laid long and short in turn up the corner, proud of both walls."""
    b = Sculpture()
    proud, long, short = 0.02, 0.31, 0.17
    block(b, -0.004, 0.2, -0.004, 0.2, 0.0, STOREY, lambda p, n: mix(MORTAR[0], MORTAR[1], 0.5), r=0.004)
    for c in range(COURSES):
        z0, z1 = c * COURSE + 0.6 * JOINT, (c + 1) * COURSE - 0.6 * JOINT
        lx, ly = (long, short) if c % 2 == 0 else (short, long)
        tint = mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * math.sin(4.1 * c + 1.0))

        def paint(p, n, tint=tint, c=c):
            return shade(tint, 1 + 0.06 * math.sin(9 * p.x + 7 * p.y + 5 * c))

        block(b, -proud, lx, -proud, ly, z0, z1, paint, r=0.022)
    return b


#: An end piece is as deep as the wall and a little more; it stands on the wall's middle
#: plane, so it closes a wall's left end as well when turned half round.
END_DEPTH = WALL / 2 + 0.02


def stone_end():
    """Dressed stones that close a wall where it stops short of a corner. The wall comes
    from -X and ends at x = 0; y = 0 is the middle of the wall's thickness."""
    b = Sculpture()
    block(b, -0.03, 0.05, -WALL / 2 - 0.004, WALL / 2 + 0.004, 0.0, STOREY, lambda p, n: mix(MORTAR[0], MORTAR[1], 0.5),
          r=0.004)
    for c in range(COURSES):
        z0, z1 = c * COURSE + 0.6 * JOINT, (c + 1) * COURSE - 0.6 * JOINT
        reach = 0.22 if c % 2 == 0 else 0.11
        tint = mix(DRESSED[0], DRESSED[1], 0.5 + 0.5 * math.sin(3.3 * c + 2.0))
        block(b, -reach, 0.07, -END_DEPTH, END_DEPTH, z0, z1,
              lambda p, n, tint=tint, c=c: shade(tint, 1 + 0.06 * math.sin(9 * p.x + 7 * p.y + 5 * c)), r=0.022)
    return b


def stone_gable(span):
    """The stone triangle under a 45-degree roof of the given span, standing on the wall
    plate. Its courses carry on from the wall below."""
    b = Sculpture()
    half, top = span / 2, span / 2 + 0.06
    courses = math.ceil(top / COURSE)
    # A gable sits above the first storey, so its first course is the wall's ninth.
    stone_face(b, -half, half, COURSES, COURSES + courses, width=lambda z: max(0.0, half + 0.06 - z))
    for i in range(len(b.points)):
        b.points[i].z = min(b.points[i].z, top)
    grid(b, (half, -half), (0.0, top), lambda u, v: (u * max(0.0, 1 - v / top), WALL, v),
         lambda p, u, v: mix(INSIDE[0], INSIDE[1], 0.5))
    return b


def _plaster(b, holes, x0=-0.5, x1=0.5, height=STOREY, width=None, seed=11.0):
    def paint(p, u, v):
        lime = mix(PLASTER[0], PLASTER[1], 0.5 + 0.5 * wrap(p, 3, seed))
        # Rain splashes soil onto the foot of a limewashed wall.
        return mix(lime, "B8AC90", 0.55 * smooth(0.32, 0.0, p.z + 0.06 * wrap(p, 8, seed + 1)))

    us = sorted({x0, x1, *(x0 + (x1 - x0) * k / (4 * round(x1 - x0)) for k in range(4 * round(x1 - x0))),
                 *(x for h in holes for x in h[:2])})
    vs = sorted({0.0, height, *(height * k / 4 for k in range(4)), *(z for h in holes for z in h[2:])})

    def inside(i, j):
        x, z = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
        return any(h[0] < x < h[1] and h[2] < z < h[3] for h in holes)

    def at(u, v):
        return (u if width is None else max(-width(v), min(width(v), u)), 0.0, v)

    grid(b, us, vs, at, paint, skip=inside)


#: Timbers stand out of the plaster: their middle plane and their depth in Y.
TIMBER_Y = -0.004
TIMBER_D = 0.06


def timber_wall(kind="plain"):
    """A timber frame with plaster panels. The post stands on the module's left edge, half
    over its neighbour, so a run of modules shows whole posts and no seam; the corner module
    closes the right end of a run. An upper-storey piece stands on a heavy beam, and its
    frame is studded where the ground storey's is braced."""
    b = Sculpture()
    upper = kind.startswith("upper")
    window = kind in ("window", "shutters", "upper_window")
    holes = (DOOR,) if kind == "door" else (WINDOW,) if window else ()
    _plaster(b, holes, seed=17.0 if upper else 11.0)
    shell(b, holes, reveal=OAK)
    wood, y = oak(5.0 if upper else 1.0), TIMBER_Y

    def horizontal(x0, x1, z, d=0.11):
        beam(b, [(x0, y, z), (x1, y, z)], TIMBER_D, d, wood)

    def rail(x0, x1, z, d=0.08):
        # A rail lies a little behind the posts it runs into, so no two faces share a plane.
        beam(b, [(x0, y + 0.006, z), (x1, y + 0.006, z)], TIMBER_D - 0.012, d, wood)

    def post(x, z0, z1, w=0.09):
        beam(b, [(x, y, z0), (x, y, z1)], w, TIMBER_D, wood)

    low, high = (0.15 if upper else 0.11), STOREY - 0.11
    horizontal(-0.5, 0.5, STOREY - 0.055)
    post(-0.5, low, high, 0.1)
    if upper:
        # The beam that carries an upper storey is deeper than a sill and stands further out.
        beam(b, [(-0.5, y - 0.014, 0.075), (0.5, y - 0.014, 0.075)], TIMBER_D + 0.028, 0.15, wood, r=0.024)
    if kind == "door":
        hx0, hx1 = DOOR[0], DOOR[1]
        horizontal(-0.5, hx0 - 0.08, 0.055)
        horizontal(hx1 + 0.08, 0.5, 0.055)
        rail(-0.5, hx0 - 0.04, 0.76)
        rail(hx1 + 0.04, 0.5, 0.76)
        post(hx0 - 0.04, 0.0, high, 0.08)
        post(hx1 + 0.04, 0.0, high, 0.08)
        horizontal(hx0, hx1, DOOR_HEIGHT + 0.03, 0.06)
        door_fill(b)
        return b
    if not upper:
        horizontal(-0.5, 0.5, 0.055)
    if window:
        hx0, hx1 = WINDOW[0], WINDOW[1]
        post(hx0 - 0.035, low, high, 0.07)
        post(hx1 + 0.035, low, high, 0.07)
        rail(-0.5, 0.5, WINDOW_SILL - 0.04)
        horizontal(hx0, hx1, WINDOW_HEAD + 0.04, 0.08)
        window_fill(b, sill=False)
        if kind == "shutters":
            shutters(b, y=-0.046)
    elif upper:
        rail(-0.5, 0.5, 0.8)
        for x in (-0.17, 0.17):
            post(x, low, 0.76, 0.06)
        # Two straight braces meet under the plate.
        for side in (-1, 1):
            beam(b, [(side * 0.43, y + 0.008, 0.87), (side * 0.03, y + 0.008, STOREY - 0.13)], TIMBER_D - 0.016, 0.06, wood)
    else:
        rail(-0.5, 0.5, 0.76)
        post(0.0, low, high, 0.07)
        # Two braces rise from the posts to the plate.
        for side in (-1, 1):
            foot = Vector((side * 0.44, y + 0.008, 0.86))
            head = Vector((side * 0.1, y + 0.008, STOREY - 0.12))
            bow = (foot + head) / 2 + Vector((side * 0.035, 0, -0.035))
            beam(b, [foot, bow, head], TIMBER_D - 0.016, 0.06, wood)
    return b


#: The shop front: the counter's top and how far it stands out of the wall.
COUNTER = 0.63


def timber_open():
    """An open shop front: a board counter on a low boarded wall, the bay above it open to
    the dark inside, and a board awning propped up over it."""
    b = Sculpture()
    wood, y = oak(6.0), TIMBER_Y
    beam(b, [(-0.5, y, STOREY - 0.055), (0.5, y, STOREY - 0.055)], TIMBER_D, 0.11, wood)
    beam(b, [(-0.5, y, 0.11), (-0.5, y, STOREY - 0.11)], 0.1, TIMBER_D, wood)
    # The sill runs the whole tile, as in every other frame, so the front meets its neighbours.
    beam(b, [(-0.5, y, 0.055), (0.5, y, 0.055)], TIMBER_D, 0.11, wood)
    # The wall over the opening: the plate's back and underside.
    box(b, (-0.5, 0.02, STOREY - 0.11), (1, 0, 0), (0, WALL - 0.02, 0), (0, 0, 0.11),
        lambda p: mix(INSIDE[0], INSIDE[1], 0.4), skip="xX")
    for side in (-1, 1):
        foot, head = Vector((side * 0.45, y + 0.008, 1.02)), Vector((side * 0.2, y + 0.008, STOREY - 0.12))
        beam(b, [foot, (foot + head) / 2 + Vector((side * 0.04, 0, -0.04)), head], TIMBER_D - 0.016, 0.06, wood)

    def plank(board, p, v):
        return shade(mix(PLANK[0], PLANK[1], 0.5 + 0.5 * math.sin(2.1 * board + 0.7)), 1 - 0.2 * smooth(0.5, 0.0, v))

    boards(b, (-0.45, 0.03, 0.1), (1, 0, 0), (0, 0, 1), 0.9, COUNTER - 0.15, 5, plank, back=False)
    box(b, (-0.45, 0.03, 0.0), (0.9, 0, 0), (0, WALL - 0.03, 0), (0, 0, COUNTER - 0.05),
        lambda p: mix(INSIDE[0], INSIDE[1], 0.5), skip="yzZ")
    block(b, -0.45, 0.45, -0.15, WALL + 0.01, COUNTER - 0.05, COUNTER,
          lambda p, n: mix("B08A62", "C29C72", 0.5 + 0.5 * wrap(p, 9, 4.0)), r=0.016, bottom=True)
    # The awning hangs from the plate and is propped on two sticks from the counter.
    hinge, edge = Vector((0, -0.045, STOREY - 0.13)), Vector((0, -0.43, STOREY - 0.3))

    def painted(board, p, v):
        return shade(mix(PAINT[0], PAINT[1], 0.5 + 0.5 * math.sin(1.7 * board + 2.0)), 0.92 + 0.12 * v)

    boards(b, edge + Vector((-0.44, 0, 0)), (1, 0, 0), hinge - edge, 0.88, (hinge - edge).length, 4, painted, thick=0.026)
    for x in (-0.4, 0.4):
        beam(b, [(x, -0.12, COUNTER - 0.01), (x, edge.y + 0.03, edge.z + 0.012)], 0.024, 0.024, wood, r=0.006)
    # Two loaves on the counter say what the opening is for.
    for x, turn in ((-0.16, 20), (0.12, -35)):
        b.pellet((x, -0.04, COUNTER + 0.035), (0.085, 0.055, 0.042), lambda p, n: mix("B9783F", "D9A566", smooth(-0.2, 0.9, n.z)),
                 rot=(0, 0, turn), segments=8, bands=4, core=0)
    return b


def timber_corner():
    """A stout corner post that closes the frames of the two walls it joins."""
    b = Sculpture()
    loop = rounded(0.165, 0.165, 0.028, 2)
    rows = [[(0.0325 + x, 0.0325 + y, z) for x, y in loop] for z in (0.0, 0.5, 1.0, STOREY)]
    b.rings(rows, oak(2.0), closed=False)
    last = len(b.points) - len(loop)
    b.faces.append(tuple(range(last, last + len(loop))))
    return b


def timber_end():
    """The post that closes a frame where a wall stops short of a corner (see `stone_end`)."""
    b = Sculpture()
    loop = rounded(0.11, 2 * END_DEPTH, 0.024, 2)
    rows = [[(x, y, z) for x, y in loop] for z in (0.0, 0.5, 1.0, STOREY)]
    b.rings(rows, oak(7.0), closed=False)
    last = len(b.points) - len(loop)
    b.faces.append(tuple(range(last, last + len(loop))))
    return b


def timber_gable(span):
    """The plastered triangle under a roof: a tie beam on the plate, a king post and two
    struts. The rafters lie under the roof's edge."""
    b = Sculpture()
    half, top = span / 2, span / 2 + 0.06
    _plaster(b, (), -half, half, top, width=lambda z: max(0.0, half + 0.06 - z), seed=13.0)
    grid(b, (half, -half), (0.0, top), lambda u, v: (u * max(0.0, 1 - v / top), WALL, v),
         lambda p, u, v: mix(INSIDE[0], INSIDE[1], 0.5))
    wood, y = oak(3.0), TIMBER_Y
    beam(b, [(-half, y, 0.055), (half, y, 0.055)], TIMBER_D, 0.11, wood)
    beam(b, [(0, y, 0.11), (0, y, half - 0.1)], 0.09, TIMBER_D, wood)
    for side in (-1, 1):
        beam(b, [(side * 0.08, y + 0.004, 0.16), (side * half * 0.52, y + 0.004, half * 0.42)], 0.05, 0.07, wood)
    return b


def far_wall(material, holes=(), x0=-0.5, x1=0.5, height=STOREY, gable=False, shuttered=False):
    """A wall as seen from the map stop: one flat face in the wall's mean pigment, its
    frame as dark bands and its openings as dark patches."""
    b = Sculpture()
    tint = mix(STONE[0][0], STONE[1][1], 0.5) if material == "stone" else mix(PLASTER[0], PLASTER[1], 0.5)
    if gable:
        base = len(b.points)
        for x, z in ((x0, 0.0), (x1, 0.0), (0.0, height)):
            add_point(b, (x, 0.0, z), tint)
        b.faces.append((base, base + 1, base + 2))
    else:
        quad(b, [(x0, 0, 0), (x1, 0, 0), (x1, 0, height), (x0, 0, height)], lambda p, u, v: shade(tint, 0.92 + 0.08 * v))
    if material == "timber":
        dark = mix(OAK[0], OAK[1], 0.5)
        for z in ((0.05, height - 0.06) if not gable else (0.05,)):
            grid(b, (x0, x1), (z - 0.05, z + 0.05), lambda u, v: (u, -0.01, v), lambda p, u, v: dark)
        if not gable:
            grid(b, (x0 - 0.05, x0 + 0.05), (0.0, height), lambda u, v: (u, -0.012, v), lambda p, u, v: dark)
    for hx0, hx1, hz0, hz1 in holes:
        door = hz0 == 0
        if shuttered:
            grid(b, (2 * hx0, 2 * hx1), (hz0, hz1), lambda u, v: (u, -0.014, v), lambda p, u, v: mix(PAINT[0], PAINT[1], 0.5))
        grid(b, (hx0, hx1), (hz0, hz1), lambda u, v: (u, -0.016, v),
             lambda p, u, v: mix("8A6A4C", INSIDE[1], 0.5) if door else GLASS[0])
    return b


def far_open():
    """The shop front from the map stop: its frame, the dark opening and the awning."""
    b = far_wall("timber", ((-0.42, 0.42, COUNTER, STOREY - 0.12),))
    quad(b, [(-0.44, -0.43, STOREY - 0.3), (0.44, -0.43, STOREY - 0.3), (0.44, -0.04, STOREY - 0.12),
             (-0.44, -0.04, STOREY - 0.12)], lambda p, u, v: mix(PAINT[0], PAINT[1], 0.5))
    return b


def far_corner(material):
    """A corner from the map stop: its two outer faces."""
    b = Sculpture()
    tint = mix(DRESSED[0], DRESSED[1], 0.5) if material == "stone" else mix(OAK[0], OAK[1], 0.5)
    grid(b, (-0.03, 0.14), (0.0, STOREY), lambda u, v: (u, -0.03, v), lambda p, u, v: tint)
    grid(b, (0.14, -0.03), (0.0, STOREY), lambda u, v: (-0.03, u, v), lambda p, u, v: tint)
    return b


def far_end(material):
    """A wall end from the map stop: its end face and its two sides."""
    b = Sculpture()
    tint = mix(DRESSED[0], DRESSED[1], 0.5) if material == "stone" else mix(OAK[0], OAK[1], 0.5)
    box(b, (-0.1, -END_DEPTH, 0), (0.17, 0, 0), (0, 2 * END_DEPTH, 0), (0, 0, STOREY), lambda p: tint, skip="xz")
    return b
