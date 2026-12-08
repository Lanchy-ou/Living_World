"""The three structures of starter-v1 (starter-content-v0.1 §5.4): the campfire in the three
words of `fire_state`, the shelter site at its stages and the finished shelter. A structure
is made of the very items its rule consumes (§5.5, §5.6), so a site shows what was brought
to it and a shelter shows what it was built from. Blender axes as in items.py."""

import math
import random

from mathutils import Vector

import items
from deposits import oval
from kit import GRASS, TAU, Sculpture, arc, cord, glaze_since, knead, merge, mix, placed, smooth, soft

FIRE_STATES = ("burning", "embers", "out")
SITE_STAGES = ("marked", "stocked", "worked", "nearly_done")
#: A lit clay surface is glazed, so it stays the brightest thing on the tile by day.
HOT_GLAZE = 0.55


def tongue(b, base, height, width, lean, seed):
    """One flame: a still tongue of clay, pale at the root and red at its pointed tip,
    with a slow S-bend. It is a shape, not a light."""
    x, y = base
    steps = 7
    path, colors = [], []
    for i in range(steps + 1):
        t = i / steps
        sway = 0.22 * height * math.sin(3.4 * t + seed) * t
        path.append(((x + lean[0] * t + sway * math.cos(seed * 1.7), y + lean[1] * t + sway * math.sin(seed * 1.7),
                      0.03 + height * t), max(0.004, width * (0.7 + 0.6 * math.sin(math.pi * t)) * (1 - t ** 1.7))))
        colors.append(mix(mix("FFF3B0", "FFC53A", smooth(0.0, 0.3, t)), mix("FF8A1F", "E4411C", smooth(0.55, 1.0, t)),
                          smooth(0.25, 0.7, t)))
    start = len(b.points)
    b.coil(path, colors, segments=8)
    glaze_since(b, start, HOT_GLAZE)


def campfire(state, pot):
    """A star fire: split logs laid like spokes with their inner ends in the fire, on a
    scorched round of ground. Burning, the flames stand well above the logs. As embers the
    logs are burnt back to black lengths that glow in their cracks over a red bed. Out, it is
    a cold hearth: grey ash and short dead stubs, with no warm colour left. A pot stands in
    the middle of the fire, where the flames part around it."""
    rng = random.Random(501)
    b = Sculpture()
    burning, embers = state == "burning", state == "embers"

    def ground(p, n):
        r = math.hypot(p.x, 1.08 * p.y) + 0.03 * knead(p, 9, 504)
        earth = mix("8A7658", "766349", 0.5 + 0.5 * knead(p, 7, 502))
        soot = mix("292422", "3D3531", 0.5 + 0.5 * knead(p, 14, 503))
        color = mix(soot, earth, smooth(0.13, 0.27, r))
        ring = smooth(0.38, 0.24, r) * smooth(0.12, 0.22, r)
        if burning:
            # The fire's light, painted on the ground it falls on.
            return mix(color, "F6B45C", 0.6 * ring)
        if embers:
            return mix(color, "C4683A", 0.32 * ring)
        return mix(color, "BEB9AE", 0.5 * smooth(0.3, 0.1, r) * smooth(-0.3, 0.5, knead(p, 11, 505)))

    soft(b, oval(0.42, 0.39, 0.07, 0.7), lambda x, y, t: 0.012 * (1 - t ** 2), ground, seed=506, rings=9, segments=32,
         broken=0.2)

    def bed(p, n):
        # The heap is sooty where it meets the ground, so it has no rim.
        rim = smooth(0.1, 0.17, math.hypot(p.x, p.y) + 0.025 * knead(p, 19, 510))
        if burning:
            hot = smooth(-0.15, 0.35, knead(p, 21, 507))
            color = mix("2B2320", mix("FF8E2A", "FFD866", smooth(0.3, 0.8, hot)), hot)
        elif embers:
            ash = mix("7E7872", "5B5551", 0.5 + 0.5 * knead(p, 13, 508))
            color = mix(ash, "F0562A", 0.92 * smooth(0.12, 0.38, knead(p, 17, 507)))
        else:
            ash = mix("BFBAB0", "8F8A82", 0.5 + 0.5 * knead(p, 12, 508))
            color = mix(ash, "3A3431", 0.85 * smooth(0.12, 0.42, knead(p, 26, 509)))
        return mix(color, "2C2724", 0.85 * rim)

    start = len(b.points)
    b.pellet((0, 0, 0.008), (0.17, 0.155, 0.04), bed, segments=18, bands=6, lobes=5, pinch=0.1, lump=0.014,
             lump_scale=11, floor=0.0, core=0.5)
    if state != "out":
        glaze_since(b, start, HOT_GLAZE if burning else 0.35)

    # The logs: (angle, inner end, outer end, where the char stops) per state.
    reach = {"burning": (0.06, 0.33, 0.19), "embers": (0.05, 0.22, 0.4), "out": (0.08, 0.2, 0.4)}[state]
    spokes = {"burning": (18, 95, 160, 232, 305), "embers": (30, 118, 205, 290), "out": (12, 105, 190, 262)}[state]
    for i, degrees in enumerate(spokes):
        a = math.radians(degrees + rng.uniform(-6, 6))
        inner, outer, charred = reach[0], reach[1] * rng.uniform(0.88, 1.0), reach[2]
        if state == "out":
            # The stubs fell apart when the fire died.
            inner += 0.03 * (i % 2)
        ray = Vector((math.cos(a), math.sin(a), 0))
        ends = [ray * inner + Vector((0, 0, 0.055)), ray * (inner + outer) / 2 + Vector((0, 0, 0.036)),
                ray * outer + Vector((0, 0, 0.024))]
        tip, seed = ends[-1], 510 + i

        def log(p, n, tip=tip, seed=seed, charred=charred):
            r = math.hypot(p.x, p.y)
            streak = knead(Vector((p.x * 14, p.y * 14, p.z * 30)), 1.0, seed)
            wood = mix(items.BARK[0], items.BARK[1], 0.5 + 0.5 * streak)
            wood = mix(wood, "E2CDA4", 0.9 * smooth(0.03, 0.012, (p - tip).length))
            char = mix("1E1A19", "3C3532", 0.5 + 0.5 * knead(p, 24, seed + 1))
            if state == "out":
                char = mix(char, "9B968D", 0.55 * smooth(0.0, 0.5, knead(p, 15, seed + 2)))
            elif embers or r < 0.14:
                char = mix(char, "FF7426", 0.95 * smooth(0.22, 0.4, knead(p, 30, seed + 2)))
            return mix(char, wood, smooth(charred - 0.04, charred + 0.04, r))

        path = arc(ends, 3)
        b.coil([(p, 0.03 - 0.008 * k / (len(path) - 1)) for k, p in enumerate(path)], log, segments=8)

    if embers:
        # A few coals still bright on the bed.
        for i in range(6):
            a, r = 1.1 * i + 0.4, 0.035 + 0.075 * ((i * 0.61) % 1)
            start = len(b.points)
            b.pellet((r * math.cos(a), r * math.sin(a), 0.04), (0.024, 0.02, 0.016),
                     mix("FF7A26", "FFC24A", (i % 3) / 2), rot=(0, 0, 40 * i), segments=7, bands=4, core=0)
            glaze_since(b, start, HOT_GLAZE)
    if burning:
        if pot:
            # The flames part around the pot: low in front of it, tall behind.
            ring = [(-90, 0.15, 0.04), (-38, 0.2, 0.046), (20, 0.3, 0.05), (72, 0.37, 0.054), (118, 0.34, 0.052),
                    (166, 0.29, 0.05), (218, 0.2, 0.046)]
            for i, (degrees, height, width) in enumerate(ring):
                a = math.radians(degrees)
                tongue(b, (0.128 * math.cos(a), 0.128 * math.sin(a)), height, width,
                       (-0.035 * math.cos(a), -0.035 * math.sin(a)), 520 + i)
        else:
            tongue(b, (0.0, 0.01), 0.44, 0.07, (0.01, 0.0), 520)
            for i, (degrees, height, width) in enumerate([(-100, 0.2, 0.045), (-30, 0.27, 0.05), (45, 0.33, 0.052),
                                                          (115, 0.3, 0.05), (190, 0.24, 0.048)]):
                a = math.radians(degrees)
                tongue(b, (0.075 * math.cos(a), 0.075 * math.sin(a)), height, width,
                       (0.02 * math.cos(a), 0.02 * math.sin(a)), 521 + i)
        for i, degrees in enumerate((-62, 150, 255)):
            a = math.radians(degrees)
            tongue(b, (0.17 * math.cos(a), 0.17 * math.sin(a)), 0.11, 0.03, (0.0, 0.0), 530 + i)
    if pot:
        merge(b, items.pot(False), placed(0.0, 0.0, 0.026, turn=20))
    return b


# The shelter stands on four posts, the two in front as tall as a resident can reach and
# the two behind lower, so the roof leans back and the front stays open to an observer. It
# is a little wider than its tile: a resident is a tile long and lies wholly between the
# posts. (x, y, height) of each post top.
WIDE = 0.6
POSTS = [(-WIDE, -0.4, 1.0), (WIDE, -0.4, 1.0), (-WIDE, 0.42, 0.6), (WIDE, 0.42, 0.6)]
EAVE = WIDE + 0.07


def roof(y):
    """Height of the roof ropes over the ground at depth y."""
    front, back = POSTS[0], POSTS[2]
    return front[2] - 0.03 + (back[2] - front[2]) * (y - front[1]) / (back[1] - front[1])


def plot(b, marked, seed):
    """The ground of the site. Marked, it is grass with the outline of the shelter scratched
    through the turf from post hole to post hole. Once people work and sleep there, the
    grass inside is trodden down."""
    if marked:
        corners = [POSTS[i][:2] for i in (0, 1, 3, 2)]
        for i, (x0, y0) in enumerate(corners):
            x1, y1 = corners[(i + 1) % 4]
            path = []
            for k in range(9):
                t = 0.07 + 0.86 * k / 8
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                wander = 0.022 * knead(Vector((x, y, 0)), 7, seed + i)
                across = (-(y1 - y0), x1 - x0)
                width = 0.011 + 0.006 * knead(Vector((x, y, 0)), 13, seed + 9)
                path.append(((x + across[0] * wander, y + across[1] * wander, 0.002), width if 0 < k < 8 else 0.006))
            b.coil(path, lambda p, n: mix("4F4032", "6E5A43", 0.5 + 0.5 * knead(p, 25, seed)), segments=6, squash=0.22)
        return

    def paint(p, n):
        trodden = mix(GRASS, "A7A777", 0.6 + 0.3 * knead(p, 6, seed + 1))
        worn = smooth(0.0, 0.5, knead(p, 3, seed + 2)) * smooth(0.45, 0.2, math.hypot(p.x * 0.8, p.y))
        return mix(trodden, "9C8C68", 0.4 * worn)

    soft(b, oval(WIDE + 0.04, 0.48, 0.035, 0.3), lambda x, y, t: 0.006 * (1 - t ** 3), paint, seed=seed + 3, rings=7,
         segments=26, broken=0.1)


def heap(b, x, y, seed, hole=False):
    """Dug soil: heaped around the foot of a post, or thrown up beside its empty hole."""
    def soil(p, n):
        return mix("6B573F", "86704F", 0.5 + 0.5 * knead(p, 12, seed))

    if hole:
        b.pellet((x, y, 0.004), (0.045, 0.04, 0.008), "3B3027", segments=10, bands=4, core=0)
        b.pellet((x + 0.055 * (1 if x < 0 else -1), y + 0.04, 0.012), (0.05, 0.04, 0.03), soil, rot=(0, 0, seed * 40),
                 segments=10, bands=5, lump=0.008, lump_scale=20, floor=0.0, core=0.5)
    else:
        b.pellet((x, y, 0.008), (0.082, 0.074, 0.042), soil, segments=12, bands=6, lobes=4, pinch=0.08, lump=0.01,
                 lump_scale=16, floor=0.0, core=0.5)


def post(b, x, y, height, seed):
    """A branch set upright in its hole, with the stub of a twig left near its top."""
    rng = random.Random(seed)
    lean = (rng.uniform(-0.02, 0.02), rng.uniform(-0.015, 0.015))
    items.stick(b, [(x - lean[0], y - lean[1], -0.012), (x + 0.012, y, height * 0.45), (x + lean[0], y + lean[1], height)],
                (0.036, 0.027), seed)
    side = 1 if x < 0 else -1
    items.stick(b, [(x + lean[0] * 0.8, y, height * 0.82), (x - side * 0.035, y - 0.01, height * 0.9),
                    (x - side * 0.055, y - 0.012, height * 0.96)], (0.014, 0.009), seed + 1, segments=6)
    heap(b, x, y, seed + 2)


ROPE = ("E9D58F", "B79C55")


def lashing(b, x, y, height, seed):
    """Grass cord wound round the top of a post."""
    path = []
    for i in range(19):
        t = i / 18
        a = TAU * 3 * t + seed
        path.append(((x + 0.036 * math.cos(a), y + 0.036 * math.sin(a), height - 0.1 + 0.065 * t), 0.008))
    cord(b, path, *ROPE, pitch=0.02, segments=6)


def rope(b, start, end, sag):
    """Cord strung from post to post, hanging a little under its own weight."""
    start, end = Vector(start), Vector(end)
    path = [(start.lerp(end, i / 8) - Vector((0, 0, sag * math.sin(math.pi * i / 8))), 0.0075) for i in range(9)]
    cord(b, path, *ROPE, pitch=0.024, segments=6)


def frame(b, tied, seed):
    """The four posts; once the work is well on, lashed and roped into a roof frame."""
    for i, (x, y, height) in enumerate(POSTS):
        post(b, x, y, height, seed + 5 * i)
        if tied:
            lashing(b, x, y, height, i)
    if tied:
        corners = [(x, y, height - 0.045) for x, y, height in POSTS]
        for i, j, sag in ((0, 1, 0.03), (2, 3, 0.03), (0, 2, 0.012), (1, 3, 0.012)):
            rope(b, corners[i], corners[j], sag)
        # One more line down the middle keeps the cover from falling through.
        rope(b, (0, POSTS[0][1], roof(POSTS[0][1]) - 0.03), (0, POSTS[2][1], roof(POSTS[2][1]) - 0.03), 0.012)


def thatch(b, front, back, seed):
    """Grass laid on the roof ropes in courses from the low edge up, each course lapping
    the one below it, between depths `front` and `back`. The cover is bundles laid side by
    side, not a board: it sags between the ropes, each bundle stands a little proud of the
    next, and its edges are ragged with loose ends."""
    rng = random.Random(seed)
    lap = 0.25
    courses = max(1, round((back - front) / lap))
    lap = (back - front) / courses
    stations = 35

    def paint(p, n):
        # One tone to each bundle, as the tufts were of different grass: every other
        # station of the mat is the crown of a bundle.
        station = round((p.x + EAVE) / (2 * EAVE) * (stations - 1))
        bundle = knead(Vector((station // 2 * 0.37, 0, 0)), 1.0, seed + 4)
        color = mix(items.STRAW[1], items.STRAW[2], 0.5 + 0.5 * knead(p, 9, seed))
        color = mix(color, items.STRAW[0], 0.8 * smooth(-0.1, 0.5, bundle))
        color = mix(color, "F3E6B4", 0.6 * smooth(0.15, 0.6, -bundle))
        if station % 2 == 0:
            color = mix(color, "8E8148", 0.45)
        # The underside is in the shade of the mat itself.
        return mix(color, "7C6E44", 0.55 * smooth(0.1, -0.5, n.z))

    rows = []
    for i in range(stations):
        x = -EAVE + 2 * EAVE * i / (stations - 1)
        sag = 0.035 * (1 - min(1.0, abs(x) / WIDE) ** 2) * (1 - 0.6 * smooth(0.12, 0.0, abs(x)))
        # Every other station is the crown of a bundle.
        crown = 0.011 * (i % 2) + 0.012 * knead(Vector((x, 0, 0)), 9, seed + 2)
        ragged = 0.03 * knead(Vector((x, 0, 0)), 26, seed + 3) + 0.012 * (i % 2)

        def at(y, lift):
            return Vector((x, y, roof(y) - sag + lift + (crown if lift > 0.01 else 0.0)))

        ring = [at(front - 0.07 + ragged, 0.0), at(back + 0.07 - ragged, 0.0)]
        for c in reversed(range(courses)):
            low, high = front + lap * (c + 1), front + lap * c
            if c == courses - 1:
                low = back + 0.07 - ragged
            if c == 0:
                high = front - 0.07 + ragged
            # The butt ends of a course stand proud of the course under it.
            ring += [at(low, 0.075), at((low + high) / 2, 0.055), at(high + 0.004, 0.034)]
        rows.append(ring)
    b.rings(rows, paint)
    # Loose ends hanging over the front edge, and a few lying on the cover.
    for i in range(24):
        hanging = i % 4 != 3
        x = (EAVE - 0.03) * (2 * (i + rng.uniform(0.1, 0.9)) / 24 - 1)
        y = front - 0.05 if hanging else rng.uniform(front + 0.05, back - 0.05)
        root = Vector((x, y + 0.07, roof(y + 0.07) + 0.03))
        drop = rng.uniform(0.06, 0.13) if hanging else 0.02
        tip = Vector((x + rng.uniform(-0.03, 0.03), y - rng.uniform(0.02, 0.05), roof(y) + 0.03 - drop))
        items.straw(b, root, tip, 0.012, seed + i, width=0.009)


def stores(b, branches, tufts, hank, seed):
    """What has been brought to the site and is not built in yet, lying inside its outline:
    branches side by side, grass tufts in a heap, the cord in its hank."""
    lying = [(-0.14, 0.2, 0.0, 4, (0, 0)), (-0.1, 0.09, 0.0, -9, (0, 0)), (-0.16, 0.14, 0.04, 16, (0, 3)),
             (-0.07, 0.17, 0.045, -22, (0, -3))]
    for i in range(branches):
        piece = Sculpture()
        items.branch_into(piece, seed + 3 * i)
        merge(b, piece, placed(*lying[i][:4], 0.95, lying[i][4]))
    heaped = [(0.2, -0.12, 0.0, 8), (0.17, -0.24, 0.0, -14), (0.21, -0.17, 0.028, 30), (0.16, -0.2, 0.05, -34)]
    for i in range(tufts):
        merge(b, items.grass_tuft(10), placed(*heaped[i], 0.92))
    if hank:
        merge(b, items.cord_grass(), placed(-0.2, -0.24, 0.0, 30))


def shelter_site(stage):
    """A shelter being built. Marked: only the outline and the post holes. Stocked: what was
    brought lies inside the outline. Worked: the posts stand; the grass and the cord wait.
    Nearly done: the frame is tied and the lower half of the roof is covered."""
    b = Sculpture()
    plot(b, True, 601)
    if stage in ("marked", "stocked"):
        for i, (x, y, _) in enumerate(POSTS):
            heap(b, x, y, 610 + i, hole=True)
    if stage == "stocked":
        stores(b, 4, 4, True, 620)
    elif stage == "worked":
        frame(b, False, 630)
        stores(b, 0, 4, True, 620)
    elif stage == "nearly_done":
        frame(b, True, 630)
        thatch(b, 0.01, POSTS[2][1], 640)
        stores(b, 0, 2, False, 620)
    return b


def shelter():
    """Four posts and a leaning roof of grass, open on every side: it keeps the weather off
    a sleeper and hides nobody. Its floor is the trodden ground of the site."""
    b = Sculpture()
    plot(b, False, 601)
    frame(b, True, 630)
    thatch(b, POSTS[0][1], POSTS[2][1], 640)
    return b


#: Where one, two or three sleepers lie under the roof: (x, y, turn in degrees) of the
#: middle of each body. A body is a tile long and lies across the shelter, wholly between
#: the posts; heads point left and right in turn. Two lie clear of each other. Three are
#: closer than their arms are wide.
SLEEPERS = {
    1: [(0.0, 0.0, 90)],
    2: [(0.0, -0.2, 90), (0.0, 0.24, -90)],
    3: [(0.0, -0.27, 90), (0.0, 0.02, -90), (0.0, 0.31, 90)],
}
