"""Scatter of the second landform kit: palms, shrubs, rocks and plants of the desert, and
trees, reeds and plants of the wetland, in seeded variants.

Every sculpt is a clay Sculpture of the props kit (pellets, coils, baked occlusion) with its
origin at ground contact, as in the first kit, whose crown, leaf and tier helpers it uses
read-only. A variant is drawn from a random generator seeded by its node name, so a rebuild
gives the same shapes. Nothing here bears fruit or berries: the world has no such resource.
"""

import importlib.util
import math
import random
from pathlib import Path

from mathutils import Quaternion, Vector

from catalogue import CLAY
from clay import TAU, UP, Sculpture, knead, mix, shade, smooth

_spec = importlib.util.spec_from_file_location(
    "biomes_scatter", Path(__file__).resolve().parents[1] / "biomes" / "scatter.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
props = B.props
crown, leaves = B.crown, B.leaves


def strip(b, path, widths, colors, droop=0.35, thick=0.007):
    """A flat leaf along a path, its two edges drooping a little: a palm frond, a sword leaf.
    The cross-section is four points (two edges, the top and the under side)."""
    rows, n = [], len(path)
    for i, (p, w) in enumerate(zip(path, widths)):
        ahead = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        side = ahead.cross(UP)
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        up = side.cross(ahead).normalized()
        rows.append([p + side * w - up * w * droop, p + up * thick, p - side * w - up * w * droop, p - up * thick])
    b.rings(rows, colors)


def tone_of(p, seed, low, high, scale=5):
    return mix(low, high, 0.5 + 0.5 * knead(p, scale, seed))


# Desert -------------------------------------------------------------------------------------

#: Palm clays per variant: (frond foot, frond tip, frond deep), trunk (light, dark).
PALM = {
    "a": (("5E8045", "A0BB6B", "3D5C35"), ("8F7253", "634E3B")),
    "b": (("557A47", "93B470", "37563A"), ("8A6E52", "5E4A39")),
    "c": (("688548", "AEBF70", "445F33"), ("94775A", "6A5440")),
    "small_a": (("62874A", "A6C072", "3F5E36"), ("8D7155", "614D3C")),
    "small_b": (("5A7F48", "9BB86E", "3A5A37"), ("8F7253", "634E3B")),
}


def palm_trunk(b, foot, height, radius, bend, seed, bark):
    """A slender trunk scaled with old leaf bases: rings set alternately, a diamond lattice.
    It curves by `bend` (a horizontal vector) towards the top. Returns the top."""
    segments, rows, colors = 9, [], []
    count = max(6, int(height / 0.05))
    for i in range(count + 1):
        t = i / count
        z = height * t
        centre = foot + bend * t * t + UP * z
        r = radius * (1.25 - 0.35 * t + 0.5 * math.exp(-z / 0.05)) * (1.07 if i % 2 else 0.95)
        twist = math.pi / segments * (i % 2)
        rows.append([centre + Vector((math.cos(TAU * k / segments + twist), math.sin(TAU * k / segments + twist), 0)) * r
                     for k in range(segments)])
        colors.append(shade(tone_of(centre, seed, *bark), 1.05 if i % 2 else 0.86))
    b.rings(rows, colors)
    return foot + bend + UP * height


def frond(b, top, angle, rise, length, width, foot, tip, deep, rng, *, rows=13):
    """A pinnate frond: up from the crown and arching over, its leaflets a sawtooth outline."""
    out = Vector((math.cos(angle), math.sin(angle), 0))
    path, widths, colors = [], [], []
    droop = rng.uniform(0.75, 1.0)
    for i in range(rows):
        t = i / (rows - 1)
        path.append(top + out * length * math.cos(rise) * t + UP * length * (math.sin(rise) * t - droop * t * t))
        envelope = math.sin(math.pi * min(1.0, 0.12 + t)) ** 0.7
        widths.append(width * envelope * (1.0 if i % 2 else 0.62) + 0.004)
        clay = mix(mix(deep, foot, smooth(0.0, 0.3, t)), tip, smooth(0.3, 1.0, t))
        colors.append(shade(clay, 1.06 if i % 2 else 0.9))
    strip(b, path, widths, colors, droop=0.5)


def palm(node, variant):
    """A date palm with no fruit: a curved scaly trunk, a crown of arching fronds, one or two
    dead fronds hanging. The second small variant is a clump of young stems."""
    rng = random.Random(node)
    small = variant.startswith("small")
    size = 0.62 if small else rng.uniform(0.95, 1.06)
    (foot, tip, deep), bark = PALM[variant]
    b = Sculpture()
    seed = rng.randrange(1000)
    stems = [(Vector((0, 0, 0)), 1.0)]
    if variant == "small_b":
        stems = [(Vector((0.08, 0.02, 0)), 1.0), (Vector((-0.09, 0.06, 0)), 0.72), (Vector((0.0, -0.1, 0)), 0.55)]
    for place, share in stems:
        lean = rng.uniform(0, TAU)
        bend = Vector((math.cos(lean), math.sin(lean), 0)) * rng.uniform(0.08, 0.2) * size * share
        height = (1.3 if not small else 0.55) * size * share
        top = palm_trunk(b, place, height, 0.06 * size, bend, seed, bark)
        b.pellet(top + UP * 0.02 * size, (0.08 * size, 0.08 * size, 0.07 * size), tone_of(top, seed, "6E583F", "8C7150"),
                 segments=10, bands=6, lump=0.01, core=0.8)
        count = (rng.choice((10, 11, 12)) if variant != "small_b" else 9) if share == 1.0 else 6
        start = rng.uniform(0, TAU)
        for i in range(count):
            a = start + TAU * i / count + rng.uniform(-0.2, 0.2)
            rise = math.radians(rng.uniform(15, 45) if i % 3 else rng.uniform(50, 68))
            frond(b, top + UP * 0.03 * size, a, rise, rng.uniform(0.5, 0.6) * size * (0.6 + 0.4 * share),
                  0.075 * size, foot, tip, deep, rng)
        if share == 1.0 and not small:
            for i in range(rng.choice((1, 2))):
                a = start + rng.uniform(0, TAU)
                frond(b, top - UP * 0.02, a, math.radians(-62), 0.42 * size, 0.05 * size, "8E7346", "B89B63", "6E583A", rng)
    return b


#: Dry shrub clays per variant: leaf (deep, light) and stem (dark, light).
DRYSHRUB = {
    "a": (("6F7A5C", "A9B394"), ("5B4E44", "8A7C6C")),
    "b": (("67745A", "9EAA8C"), ("54483F", "817262")),
    "c": (("767C5E", "B0B496"), ("5E5146", "8E7F6E")),
}


def dryshrub(node, variant):
    """A sparse, open desert shrub: thin grey-brown stems forking up from the sand, small
    grey-green leaf tufts at their tips and along them, the sand showing between. One variant
    is in bloom, its tufts dotted with yellow."""
    rng = random.Random(node)
    (deep, light), (dark, pale) = DRYSHRUB[variant]
    seed = rng.randrange(1000)
    b = Sculpture()

    def stem(p, n):
        return mix(dark, pale, 0.35 + 0.65 * smooth(-0.5, 0.9, n.z) * (0.6 + 0.4 * knead(p, 9, seed)))

    def tuft(p, n):
        color = shade(mix(deep, light, 0.25 + 0.75 * smooth(-0.3, 0.9, n.z)), 1 + 0.1 * knead(p, 14, seed + 1))
        if variant == "c":
            color = mix(color, "E3C24B", 0.9 * smooth(0.35, 0.6, knead(p, 30, seed + 2)) * smooth(0.0, 0.6, n.z))
        return color
    ends = []
    count, start = rng.choice((5, 6)), rng.uniform(0, TAU)
    for i in range(count):
        a = start + TAU * i / count + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), rng.uniform(1.1, 2.0))).normalized()
        twigs(b, rng, Vector((0.02 * math.cos(a), 0.02 * math.sin(a), -0.01)), out, rng.uniform(0.15, 0.2), 0.013,
              1, stem, spread=(24, 40), ends=ends)
    for end in ends:
        size = rng.uniform(0.042, 0.058)
        b.pellet(end + UP * size * 0.15, (size, size * rng.uniform(0.8, 1.0), size * 0.72), tuft,
                 rot=(0, 0, rng.uniform(0, 360)), segments=7, bands=4, lobes=3, pinch=0.08, lump=0.004, core=0)
    return b


#: Succulent clays per variant: (foot, leaf, tip).
SUCCULENT = {"a": ("4D7466", "6E9D8E", "B7CDB8"), "b": ("4F7160", "729C86", "C2A178"), "c": ("57774C", "7FA36A", "C8C98A")}


def rosette(b, centre, size, count, foot, leaf, tip, rng):
    """Thick pointed leaves in a spiral, the inner ones upright, the outer ones spread."""
    golden = 2.39996
    turn = rng.uniform(0, TAU)
    for i in range(count):
        t = i / max(1, count - 1)
        a = turn + golden * i
        spread = math.radians(25 + 45 * t)
        aim = Vector((math.sin(spread) * math.cos(a), math.sin(spread) * math.sin(a), math.cos(spread)))
        length = size * (0.75 + 0.35 * t)
        width = size * 0.3

        def paint(p, n, at=centre):
            along = smooth(0.0, length * 1.1, (p - at).length)
            return mix(mix(foot, leaf, smooth(0.0, 0.4, along)), tip, smooth(0.7, 1.0, along))
        b.pellet(centre + aim * length * 0.45, (width, width * 0.6, length * 0.55), paint, aim=aim,
                 segments=5, bands=4, taper=0.75, core=0.5)


def succulent(node, variant):
    """A clump of fleshy rosettes; one variant has sent up a flower stalk."""
    rng = random.Random(node)
    foot, leaf, tip = SUCCULENT[variant]
    b = Sculpture()
    placed = []
    for i in range(rng.choice((3, 4)) if variant != "c" else 4):
        size = rng.uniform(0.15, 0.2) * (1.25 if i == 0 else 1) * (0.85 if variant == "c" else 1)
        for _ in range(20):
            a, r = rng.uniform(0, TAU), rng.uniform(0.0, 0.2)
            x, y = r * math.cos(a), r * math.sin(a)
            if all(math.hypot(x - px, y - py) > 0.85 * (size + other) for px, py, other in placed):
                break
        placed.append((x, y, size))
        rosette(b, Vector((x, y, 0.0)), size, rng.choice((8, 9, 10)) if variant != "c" else 8, foot, leaf, tip, rng)
    if variant == "b":
        x, y, size = placed[0]
        top = Vector((x + 0.04, y, 0.78))
        b.coil([((x, y, 0.05), 0.02), ((x + 0.02, y, 0.42), 0.016), (tuple(top), 0.012)], "8A9A62", segments=5)
        for i in range(6):
            z = 0.5 + 0.05 * i
            a = rng.uniform(0, TAU)
            b.pellet((x + 0.03 + 0.04 * math.cos(a), y + 0.04 * math.sin(a), z), (0.03, 0.03, 0.022),
                     rng.choice(("E0B23E", "D99A36")), segments=6, bands=3, core=0)
    return b


def sandstone(seed, light, dark, dust="DDB07A", varnish="6B4430"):
    """Wind-worn sandstone: tilted layers of two clays, a dark desert varnish running down the
    sides, a dusting of sand on the tops."""
    rng = random.Random(seed)
    axis = Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 1)).normalized()

    def paint(p, n):
        layer = p.dot(axis) * 15.0 + 0.6 * knead(p, 2.5, seed)
        fold = smooth(0.35, 0.65, abs((layer % 2) - 1))
        color = shade(mix(dark, light, 0.4 + 0.6 * fold), 1 + 0.08 * knead(p, 7, seed + 3))
        streak = smooth(0.35, 0.0, abs(n.z)) * smooth(0.1, 0.5, knead(Vector((p.x * 4, p.y * 4, p.z * 0.6)), 3, seed + 7))
        color = mix(color, varnish, 0.55 * streak)
        return mix(color, dust, 0.75 * smooth(0.6, 0.9, n.z) * smooth(-0.3, 0.3, knead(p, 3.0, seed + 11)))
    return paint


#: Sandstone clays per variant: (light, dark).
SANDSTONE = {"a": ("C99A6C", "9C6A48"), "b": ("C08C64", "8E5C40"), "c": ("D0A576", "A47552")}


def desertboulder(node, variant):
    """Sandstone worn by the wind into stacked beds with flat faces: the hard beds stand out as
    square ledges, the soft ones between are cut back, deepest at the foot where the
    sand-laden wind scours. Longest along the wind, a drift of sand in its lee. Two variants
    have a lower block broken off beside the main one; the third stands taller."""
    rng = random.Random(node)
    seed = rng.randrange(1000)
    wind = rng.uniform(0, TAU)
    light, dark = SANDSTONE[variant]
    paint = sandstone(seed, light, dark)
    b = Sculpture()
    along = Vector((math.cos(wind), math.sin(wind), 0))
    across = UP.cross(along)
    width = rng.uniform(0.25, 0.3)
    blocks = [(Vector((0, 0, 0)), width, width * rng.uniform(1.25, 1.45) * (1.35 if variant == "c" else 1), rng.choice((3, 4)))]
    if variant != "c":
        a = wind + rng.choice((-1, 1)) * rng.uniform(1.3, 1.8)
        blocks.append((Vector((math.cos(a), math.sin(a), 0)) * width * 1.25, width * 0.55, width * 0.55, 2))
    for place, w, height, beds in blocks:
        corners = rng.choice((5, 6))
        angles = sorted(TAU * (k + rng.uniform(-0.2, 0.2)) / corners for k in range(corners))
        reach = [rng.uniform(0.85, 1.1) for _ in range(corners)]
        # Each side straight, three points to a side, so the faces stay flat under smooth shading.
        outline = []
        for k in range(corners):
            p = Vector((math.cos(angles[k]), math.sin(angles[k]), 0)) * reach[k]
            q = Vector((math.cos(angles[(k + 1) % corners]), math.sin(angles[(k + 1) % corners]), 0)) * reach[(k + 1) % corners]
            outline += [p.lerp(q, t) for t in (0.0, 0.33, 0.67)]
        rows, normals = [], []

        def ring(scale, z, shift, lift):
            row = [place + shift + along * (o.x * w * scale * 1.25) + across * (o.y * w * scale * 0.85) + UP * z for o in outline]
            rows.append(row)
            normals.append([(Vector((o.x, o.y, 0)).normalized() + UP * lift).normalized() for o in outline])
        z = -0.02
        for i in range(beds):
            thick = height / beds * rng.uniform(0.85, 1.15)
            hard = (1.0 - 0.1 * i) * rng.uniform(0.93, 1.04)
            soft = hard * (0.74 if i == 0 else 0.88)
            shift = along * rng.uniform(-0.03, 0.03) * w + across * rng.uniform(-0.03, 0.03) * w
            ring(soft, z, shift, -0.2)
            ring(hard, z + 0.3 * thick, shift, -0.1)
            ring(hard, z + 0.88 * thick, shift, 0.0)
            ring(hard * 0.95, z + thick, shift, 0.8)
            z += thick
        ring(hard * 0.7, z + 0.008, shift, 3.0)
        ring(hard * 0.3, z + 0.012, shift, 6.0)
        b.rings(rows, paint, normals=normals)
    lee = -along * width * 1.35
    b.pellet(lee, (width * 0.95, width * 0.55, 0.05), mix(CLAY["dune"][0], "E2B47A", 0.4), rot=(0, 0, math.degrees(wind)),
             segments=12, bands=5, lobes=0, floor=0.0, core=0.5)
    return b


def rock_paint(seed, light, dark, dust="CDB08A"):
    """Small desert stones: two clays folded, tops dusty."""
    def paint(p, n):
        color = shade(mix(dark, light, 0.5 + 0.5 * knead(p, 9, seed)), 1 + 0.08 * knead(p, 15, seed + 2))
        return mix(color, dust, 0.45 * smooth(0.7, 0.95, n.z) * smooth(0.0, 0.4, knead(p, 6, seed + 5)))
    return paint


#: Stone clays: varnished near black, rust red and pale, (light, dark).
STONES = [("6A5346", "3B2E27"), ("A66A48", "7A4630"), ("C9B79C", "9A876E"), ("8A7766", "5C4C40")]


def stones(node, variant):
    """A handful of small stones: some darkened by desert varnish, some rust red, some pale."""
    rng = random.Random(node)
    b = Sculpture()
    seed = rng.randrange(1000)
    placed = []
    for i in range(rng.choice((5, 6, 7))):
        size = rng.uniform(0.06, 0.12)
        for _ in range(20):
            a, r = rng.uniform(0, TAU), rng.uniform(0.0, 0.32)
            x, y = r * math.cos(a), r * math.sin(a)
            if all(math.hypot(x - px, y - py) > 0.75 * (size + other) for px, py, other in placed):
                break
        placed.append((x, y, size))
        press = [((math.cos(TAU * k / 3 + i), math.sin(TAU * k / 3 + i), rng.uniform(0.2, 0.9)), rng.uniform(0.6, 0.8))
                 for k in range(3)]
        b.pellet((x, y, size * 0.38), (size, size * rng.uniform(0.7, 0.9), size * rng.uniform(0.5, 0.7)),
                 rock_paint(seed + i, *STONES[(i + seed) % 4]), rot=(0, 0, rng.uniform(0, 360)), segments=9, bands=5,
                 press=press, lump=0.01, lump_scale=8, floor=0.0, core=0.5)
    return b


def twigs(b, rng, start, direction, length, radius, forks, paint, spread=(28, 44), ends=None):
    """A twig that forks `forks` times into two, each thinner and shorter. The tips of the
    last forks are added to `ends` when it is given."""
    bend = Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(-0.05, 0.15)))
    middle = start + direction * length * 0.5
    end = middle + (direction + bend).normalized() * length * 0.5
    b.coil([(tuple(start), radius), (tuple(middle), radius * 0.8), (tuple(end), radius * 0.55)], paint, segments=5)
    if not forks:
        if ends is not None:
            ends.append(end)
        return
    tilt = direction.orthogonal().normalized()
    for sign in (-1, 1):
        turned = direction.copy()
        turned.rotate(Quaternion(tilt, sign * math.radians(rng.uniform(*spread))))
        turned.rotate(Quaternion(direction, rng.uniform(0, TAU)))
        twigs(b, rng, end, turned.normalized(), length * rng.uniform(0.6, 0.78), radius * 0.66, forks - 1, paint, spread,
              ends)


#: Bleached wood clays per variant: (light, dark).
DEADWOOD = {"a": ("B4ADA2", "7A7065"), "b": ("A89C8C", "6E6256"), "c": ("BFB3A0", "86796A")}


def deadbush(node, variant):
    """A dead shrub, its twigs bleached grey. The third variant has broken loose and lies
    as a round tangle."""
    rng = random.Random(node)
    light, dark = DEADWOOD[variant]
    seed = rng.randrange(1000)
    b = Sculpture()

    def paint(p, n):
        return mix(dark, light, 0.35 + 0.65 * smooth(-0.4, 0.8, n.z) * (0.7 + 0.3 * knead(p, 8, seed)))
    if variant == "c":
        centre = Vector((0, 0, 0.17))
        for i in range(7):
            a, z = rng.uniform(0, TAU), rng.uniform(-0.8, 0.8)
            out = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
            start = centre - out * 0.12
            twigs(b, rng, start, (out + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0))).normalized(),
                  0.2, 0.013, 1, paint, spread=(35, 60))
        return b
    count, start = rng.choice((5, 6)), rng.uniform(0, TAU)
    for i in range(count):
        a = start + TAU * i / count + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), rng.uniform(0.7, 1.5))).normalized()
        twigs(b, rng, Vector((0, 0, -0.01)), out, rng.uniform(0.16, 0.22), 0.02, 2, paint)
    return b


#: Dune grass clays per variant: (foot, tip).
DUNEGRASS = {"a": ("7E8F58", "D9CC8E"), "b": ("8A9460", "E2D49A"), "c": ("748A60", "C9C994")}


def dunegrass(node, variant):
    """Stiff wiry grass held in a small mound of the sand it has caught."""
    rng = random.Random(node)
    foot, tip = DUNEGRASS[variant]
    b = Sculpture()
    b.pellet((0, 0, 0.0), (0.24, 0.21, 0.07), mix(CLAY["dune"][0], "E2B47A", 0.35), rot=(0, 0, rng.uniform(0, 360)),
             segments=12, bands=5, lobes=4, pinch=0.08, lump=0.006, floor=0.0, core=0.6)
    for i in range(rng.choice((15, 16, 17))):
        a, r = rng.uniform(0, TAU), 0.13 * math.sqrt(rng.random())
        props.blade(b, r * math.cos(a), r * math.sin(a), rng.uniform(0.3, 0.52), a + rng.uniform(-0.6, 0.6),
                    rng.uniform(0.04, 0.12), foot, tip, width=0.026)
    if variant == "b":
        for i in range(3):
            a, r = rng.uniform(0, TAU), rng.uniform(0.02, 0.08)
            x, y, height = r * math.cos(a), r * math.sin(a), rng.uniform(0.5, 0.6)
            top = Vector((x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), height))
            b.coil([((x, y, 0.03), 0.01), (tuple(top), 0.008)], "B9A86E", segments=5)
            b.pellet(top - UP * 0.04, (0.018, 0.018, 0.08), "D8C189", segments=6, bands=4, core=0)
    return b


# Wetland ------------------------------------------------------------------------------------

#: Willow clays per variant: (base, deep, light), bark.
WILLOW = {
    "a": (("86A052", "4A6634", "B3C277"), ("7A6A55", "5C4E40")),
    "b": (("7E9A56", "45603A", "ACBF7E"), ("736451", "56493C")),
    "c": (("8EA357", "516A35", "B8C47E"), ("7E6E58", "5E5042")),
    "small_a": (("86A258", "4A6636", "B2C47F"), ("7A6A55", "5C4E40")),
    "small_b": (("829D54", "476335", "AEC17B"), ("736451", "56493C")),
}


def willow(node, variant):
    """A weeping willow: a leaning trunk under an uneven rounded crown, its boughs hanging in
    clumps of trailing strands of uneven length, with gaps between the clumps where the trunk
    shows through."""
    rng = random.Random(node)
    small = variant.startswith("small")
    size = 0.64 if small else rng.uniform(0.94, 1.06)
    (base, deep, light), bark = WILLOW[variant]
    seed = rng.randrange(1000)
    b = Sculpture()
    lean = rng.uniform(0.28, 0.38) / size
    height = 0.66 * size
    props.trunk(b, height, 0.12 * size, 0.075 * size, lean, seed, segments=12, grooves=6, bark=bark)
    top = 0.98 * size
    heart = Vector((lean * height * height + 0.04 * size, 0, top))
    canopy = leaves(base, deep, light, heart, top - 0.25 * size, top + 0.25 * size, 0.5 * size, seed)

    def paint(p, n):
        # Weeping leaves catch less light than a broadleaf crown: keep the top close to the strands.
        return mix(canopy(p, n), mix(base, deep, 0.6), 0.75)
    start = rng.uniform(0, TAU)
    lobes = [(heart.x, 0, top + 0.02 * size, 0.33 * size, 0.3 * size, 0.2 * size)]
    for i in range(rng.choice((3, 4))):
        a = start + TAU * i / 3.5 + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.18, 0.26) * size
        lobes.append((heart.x + r * math.cos(a), r * math.sin(a), top - rng.uniform(0.02, 0.08) * size,
                      rng.uniform(0.2, 0.26) * size, rng.uniform(0.18, 0.24) * size, rng.uniform(0.13, 0.17) * size))
    crown(b, heart, lobes, [], paint, rng, segments=12, bands=7, lump=0.012 * size)

    def strands(p, n):
        a = math.atan2(p.y - heart.y, p.x - heart.x)
        line = 0.5 + 0.5 * math.cos(34 * a + 1.5 * knead(p, 5, seed))
        fall = smooth(top - 0.05 * size, top - 0.8 * size, p.z)
        color = mix(mix(deep, base, 0.35 + 0.65 * line), light, 0.25 * line * (1 - fall))
        return mix(color, "A6B463", 0.35 * fall * line)
    # Clumps of strands round the crown, gaps between them.
    clumps = rng.choice((6, 7))
    reach = 0.47 * size
    for i in range(clumps):
        middle = start + TAU * (i + rng.uniform(-0.15, 0.15)) / clumps
        half = TAU / clumps * rng.uniform(0.3, 0.42)
        columns = 7
        drops = [size * rng.uniform(0.5, 0.92) for _ in range(columns)]
        drops = [0.5 * d + 0.25 * (drops[max(k - 1, 0)] + drops[min(k + 1, columns - 1)]) for k, d in enumerate(drops)]
        outer, inner = [], []
        for t in (0.0, 0.2, 0.45, 0.7, 0.88, 1.0):
            row_out, row_in = [], []
            for k in range(columns):
                a = middle - half + 2 * half * k / (columns - 1)
                strand = 1 - 0.25 * (k % 2) * t
                r = reach * (0.82 + 0.2 * math.sin(math.pi * min(t, 0.8) / 0.8 * 0.7)) * (1 - 0.06 * t * t)
                z = top - 0.06 * size - drops[k] * t * strand
                centre = Vector((heart.x, heart.y, 0))
                row_out.append(centre + Vector((r * math.cos(a), r * math.sin(a), z)))
                row_in.append(centre + Vector(((r - 0.025 * size) * math.cos(a), (r - 0.025 * size) * math.sin(a), z)))
            outer.append(row_out)
            inner.append(row_in[::-1])
        b.rings(outer[::-1], strands, closed=False)
        b.rings(inner[::-1], strands, closed=False)
    return b


#: Alder clays per variant: (base, deep, light), and how many stems.
ALDER = {
    "a": (("3F6340", "24402B", "6D935A"), 1), "b": (("44663C", "284429", "76975A"), 2),
    "c": (("3B5E44", "213C2E", "668E62"), 3), "small_a": (("4A6E44", "2B4730", "7A9E62"), 1),
    "small_b": (("43683F", "27432D", "70955B"), 2),
}


def alder(node, variant):
    """A wet-ground alder: a tall dark oval crown, often on two or three grey stems."""
    rng = random.Random(node)
    small = variant.startswith("small")
    size = 0.66 if small else rng.uniform(0.95, 1.08)
    (base, deep, light), stems = ALDER[variant]
    b = Sculpture()
    start = rng.uniform(0, TAU)
    for i in range(stems):
        a = start + TAU * i / stems
        foot = Vector((math.cos(a), math.sin(a), 0)) * (0.05 * size if stems > 1 else 0)
        trunk = Sculpture()
        props.trunk(trunk, 0.9 * size, 0.07 * size, 0.045 * size, 0.0, rng.randrange(1000), segments=10, grooves=4,
                    bark=("5E5A54", "7C7770"))
        tilt = 0.06 * (stems > 1)
        for p in trunk.points:
            p.x += foot.x + math.cos(a) * tilt * p.z
            p.y += foot.y + math.sin(a) * tilt * p.z
        offset = len(b.points)
        b.points += trunk.points
        b.colors += trunk.colors
        b.glaze += trunk.glaze
        b.moss += trunk.moss
        b.owner += trunk.owner
        b.faces += [tuple(k + offset for k in face) for face in trunk.faces]
    heart = Vector((0, 0, 1.2 * size))
    lobes = [(0, 0, 1.62 * size, 0.22 * size, 0.21 * size, 0.24 * size)]
    for tier, (z, reach, r, count) in enumerate(((0.95, 0.17, 0.27, 4), (1.3, 0.13, 0.25, 3))):
        turn = rng.uniform(0, TAU)
        for i in range(count):
            a = turn + TAU * i / count + rng.uniform(-0.25, 0.25)
            rr = r * rng.uniform(0.92, 1.05) * size
            lobes.append((reach * size * math.cos(a), reach * size * math.sin(a), z * size, rr, rr * 0.92, rr * 1.15))
    puffs = []
    for i in range(6):
        a = start + TAU * (i + 0.5) / 6
        puffs.append((Vector((math.cos(a), math.sin(a), rng.uniform(-0.2, 0.9))).normalized(), rng.uniform(0.1, 0.13) * size))
    paint = leaves(base, deep, light, heart, 0.8 * size, 1.85 * size, 0.42 * size, rng.randrange(100))
    crown(b, heart, lobes, puffs, paint, rng, lump=0.014 * size)
    return b


#: Cattail clays per variant: (leaf foot, leaf tip, head).
CATTAIL = {"a": ("4C7652", "8FAC70", "5A3A24"), "b": ("527A4E", "99B072", "674329"), "c": ("47704F", "86A56C", "4E3322")}


def cattail(node, variant):
    """Cattails: broad sword leaves and tall stalks, each with a thick dark-brown head and a
    thin spike above it."""
    rng = random.Random(node)
    foot, tip, head = CATTAIL[variant]
    b = Sculpture()
    tall = 0.85 if variant == "c" else 1.0
    for i in range(rng.choice((7, 8, 9))):
        a, r = rng.uniform(0, TAU), 0.16 * math.sqrt(rng.random())
        props.blade(b, r * math.cos(a), r * math.sin(a), rng.uniform(0.5, 0.82) * tall, a + rng.uniform(-0.5, 0.5),
                    rng.uniform(0.06, 0.2), foot, tip, width=0.04)
    for i in range(rng.choice((3, 4, 5))):
        a, r = rng.uniform(0, TAU), 0.1 * math.sqrt(rng.random())
        x, y = r * math.cos(a), r * math.sin(a)
        height = rng.uniform(0.62, 0.8) * tall
        lean = Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0)) + Vector((x, y, 0)) * 0.2
        top = Vector((x, y, height)) + lean
        b.coil([((x, y, -0.01), 0.012), (tuple(Vector((x, y, height * 0.5)) + lean * 0.4), 0.01), (tuple(top), 0.008)],
               ["5E8250", "7E9A5E", "8D9C62"], segments=5)
        b.pellet(top - UP * 0.075, (0.032, 0.032, 0.075), shade(head, rng.uniform(0.9, 1.1)), segments=7, bands=5,
                 core=0)
        b.coil([(tuple(top - UP * 0.005), 0.006), (tuple(top + UP * 0.08), 0.003)], "9C8A5E", segments=4)
    return b


#: Tussock clays per variant: (green foot, green tip, straw).
TUSSOCK = {"a": ("587A3E", "93AE62", "BFAE6E"), "b": ("5F7C3C", "A0B266", "C8B676"), "c": ("50723F", "88A660", "B3A266")}


def tussock(node, variant):
    """A hummock of fine grass: a round tuft on a mound of its own roots, green blades and
    last year's straw falling over its sides like hair."""
    rng = random.Random(node)
    green, tip, straw = TUSSOCK[variant]
    b = Sculpture()
    seed = rng.randrange(100)
    width = rng.uniform(0.17, 0.2)
    b.pellet((0, 0, 0.0), (width * 0.9, width * 0.85, 0.12), lambda p, n: tone_of(p, seed, "6B6C3E", "8E8A52", 8),
             rot=(0, 0, rng.uniform(0, 360)), segments=12, bands=6, lobes=5, pinch=0.05, lump=0.01, floor=0.0, core=0.7)
    for i in range(rng.choice((30, 32, 34))):
        a = rng.uniform(0, TAU)
        r = width * math.sqrt(rng.random()) * 0.7
        z = 0.13 * math.sqrt(max(0.0, 1 - (r / width) ** 2))
        dead = rng.random() < (0.55 if variant == "b" else 0.35)
        x, y = r * math.cos(a), r * math.sin(a)
        height = rng.uniform(0.16, 0.28)
        path, colors = [], []
        bend = rng.uniform(0.16, 0.26)
        for k in range(5):
            t = k / 4
            path.append(((x + math.cos(a) * bend * t * t, y + math.sin(a) * bend * t * t, z + height * t - 0.9 * height * t ** 3),
                         0.024 * (1 - 0.85 * t)))
            colors.append(mix(straw if dead else green, "D8CB8C" if dead else tip, t))
        b.coil(path, colors, segments=4, squash=0.55)
    return b


#: Lily pad clays per variant: (pad, pad light, flower or None).
LILY = {"a": ("5C873E", "8AAE5C", None), "b": ("5A823F", "86A95A", "F4EFE4"), "c": ("628A3C", "93B25E", "E9A9BA")}


def lilypads(node, variant):
    """Round leaves floating on the bog water, each with its notch; two variants are in flower.
    The origin is at ground level, as for all scatter; the leaves lie on the water, which is
    sunk to the bog pool's level."""
    rng = random.Random(node)
    pad, vein, flower = LILY[variant]
    water = CLAY["bog"][1]
    dark = CLAY["bog"][0]
    b = Sculpture()
    placed = []
    for i in range(rng.choice((5, 6, 7))):
        size = rng.uniform(0.06, 0.11)
        for _ in range(20):
            a, r = rng.uniform(0, TAU), rng.uniform(0.0, 0.3)
            x, y = r * math.cos(a), r * math.sin(a)
            if all(math.hypot(x - px, y - py) > 0.95 * (size + other) for px, py, other in placed):
                break
        placed.append((x, y, size))
        notch = rng.uniform(0, TAU)

        def paint(p, n, x=x, y=y, size=size, notch=notch):
            a = math.atan2(p.y - y, p.x - x) - notch
            a = (a + math.pi) % TAU - math.pi
            reach = math.hypot(p.x - x, p.y - y) / size
            cut = smooth(0.22, 0.12, abs(a)) * smooth(0.05, 0.25, reach)
            color = mix(pad, vein, 0.5 * smooth(0.8, 0.2, reach) * (0.5 + 0.5 * math.cos(9 * a)))
            color = mix(color, "7C5A3A", 0.35 * smooth(0.85, 1.0, reach) * smooth(0.0, -0.5, n.z))
            return mix(color, dark, cut)
        b.pellet((x, y, water + 0.004), (size, size, 0.008), paint, rot=(0, 0, 0), segments=16, bands=3, core=0)
    if flower:
        for x, y, size in placed[:2 if variant == "b" else 1]:
            centre = Vector((x + size * 0.2, y, water + 0.02))
            b.pellet(centre, (0.045, 0.045, 0.022), flower, lobes=8, pinch=0.3, segments=16, bands=4, core=0)
            b.pellet(centre + UP * 0.014, (0.014, 0.014, 0.01), "E8C243", segments=6, bands=3, core=0)
    return b


def stump(node, variant):
    """What is left of a tree that broke off long ago: a rooted stump, its top splintered and
    soft with rot, moss up its sides and a few bracket fungi."""
    rng = random.Random(node)
    b = Sculpture()
    seed = rng.randrange(1000)
    radius = rng.uniform(0.11, 0.14) * (1.15 if variant == "b" else 1)
    height = {"a": 0.26, "b": 0.18, "c": 0.42}[variant] * rng.uniform(0.92, 1.08)
    segments = 12
    rows, colors = [], []
    for z in (-0.02, 0.0, 0.03, 0.08, 0.16, height * 0.75, height):
        if z > height:
            continue
        flare = math.exp(-max(z, 0) / 0.05)
        row, paint = [], []
        for k in range(segments):
            a = TAU * k / segments
            toe = max(0.0, math.cos(4 * a + seed)) ** 2
            r = radius * (1 + flare * (0.3 + 0.9 * toe)) * (1 - 0.12 * max(0.0, math.sin(6 * a + 6 * z)) ** 3)
            top = z == height
            jag = 0.07 * (0.5 + 0.5 * math.sin(3 * a + seed)) * (0.5 + rng.random()) if top else 0.0
            p = Vector((r * math.cos(a), r * math.sin(a), z + jag))
            row.append(p)
            clay = mix("4B3C31", "6E5A48", 0.5 + 0.5 * knead(p, 6, seed))
            clay = mix(clay, "3A2E26", 0.7 * max(0.0, math.sin(6 * a + 6 * z)) ** 3)
            paint.append(mix(clay, "BFA47E", 0.8 * smooth(height - 0.03, height + 0.05, p.z)))
        rows.append(row)
        colors.append(paint)
    # The broken top: splinters round a sunken, rotted heart.
    inner = [Vector((p.x * 0.55, p.y * 0.55, height - 0.03)) for p in rows[-1]]
    rows.append(inner)
    colors.append(["5A4334"] * segments)
    b.rings(rows, colors, moss=0.4)
    for i in range(2 if variant != "b" else 3):
        a = rng.uniform(0, TAU)
        z = rng.uniform(0.06, height * 0.7)
        out = Vector((math.cos(a), math.sin(a), 0))
        b.pellet(out * radius * 1.02 + UP * z, (0.05, 0.035, 0.014), rng.choice(("C79A5E", "DCC9A4", "B07F4A")),
                 rot=(0, 0, math.degrees(a)), segments=10, bands=4, core=0)
    if variant == "c":
        # The stub of a branch on the taller snag.
        a = rng.uniform(0, TAU)
        foot = Vector((math.cos(a) * radius * 0.8, math.sin(a) * radius * 0.8, height * 0.65))
        b.coil([(tuple(foot), 0.03), (tuple(foot + Vector((math.cos(a), math.sin(a), 0.6)) * 0.1), 0.018)], "6E5A49",
               segments=6)
    return b


def branch(node, variant):
    """A fallen branch: a thin crooked limb on the ground with its side twigs, grey-brown with
    lichen. One forks in two; one has kept a few dead leaves."""
    rng = random.Random(node)
    b = Sculpture()
    seed = rng.randrange(1000)

    def bark(p, n):
        clay = mix("5E5045", "8A7B68", 0.5 + 0.5 * knead(p, 9, seed))
        return mix(clay, "9AA27A", 0.6 * smooth(0.5, 0.9, n.z) * smooth(0.1, 0.5, knead(p, 4, seed + 3)))
    turn = rng.uniform(0, TAU)
    along = Vector((math.cos(turn), math.sin(turn), 0))
    across = UP.cross(along)
    length = rng.uniform(0.62, 0.78)
    path = []
    for i in range(6):
        t = i / 5
        wiggle = across * 0.05 * math.sin(3.2 * t + seed) + across * rng.uniform(-0.015, 0.015)
        r = 0.034 * (1 - 0.45 * t)
        path.append((along * (t - 0.5) * length + wiggle + UP * r * 0.95, r))
    b.coil([(tuple(p), r) for p, r in path], bark, segments=7)
    stems = [2, 4] if variant != "b" else [3]
    for i in stems:
        p, r = path[i]
        side = rng.choice((-1, 1))
        out = (along * 0.6 + across * side).normalized()
        twigs(b, rng, p, (out + UP * 0.25).normalized(), 0.16, r * 0.6, 1, bark, spread=(25, 40))
    if variant == "b":
        p, r = path[3]
        out = (along + across * 0.8).normalized()
        b.coil([(tuple(p), r * 0.9), (tuple(p + out * 0.18 + UP * 0.01), r * 0.7), (tuple(p + out * 0.32), r * 0.5)],
               bark, segments=6)
    if variant == "c":
        p, _ = path[5]
        for i in range(5):
            at = p + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(0.0, 0.03)))
            b.pellet(at, (0.032, 0.02, 0.006), rng.choice(("A3743E", "8C5E34", "B88A4A")),
                     rot=(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 360)), segments=6, bands=3, core=0)
    return b


#: Sedge clays per variant: (foot, tip, spikelet).
SEDGE = {"a": ("3E6450", "7E9E6E", "5A4632"), "b": ("4E6E46", "93A863", "6A5236"), "c": ("43684E", "86A270", "B9A47A")}


def sedge(node, variant):
    """A clump of sedge: narrow blades arching out in a fountain, a few three-sided stems
    taller than the leaves with small dark spikelets at their tips."""
    rng = random.Random(node)
    foot, tip, spike = SEDGE[variant]
    b = Sculpture()
    for i in range(rng.choice((15, 16, 17))):
        a, r = rng.uniform(0, TAU), 0.08 * math.sqrt(rng.random())
        props.blade(b, r * math.cos(a), r * math.sin(a), rng.uniform(0.2, 0.34), a + rng.uniform(-0.4, 0.4),
                    rng.uniform(0.12, 0.22), foot, tip, width=0.022)
    for i in range(rng.choice((4, 5))):
        a, r = rng.uniform(0, TAU), rng.uniform(0.0, 0.05)
        x, y = r * math.cos(a), r * math.sin(a)
        height = rng.uniform(0.38, 0.48)
        top = Vector((x + 0.08 * math.cos(a), y + 0.08 * math.sin(a), height))
        b.coil([((x, y, -0.01), 0.008), ((x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), height * 0.6), 0.007),
                (tuple(top), 0.006)], "6F8A5A", segments=4)
        b.pellet(top - UP * 0.02, (0.022, 0.018, 0.045), spike, aim=(math.cos(a), math.sin(a), 2.5), lobes=3, pinch=0.25,
                 segments=6, bands=4, core=0)
    return b


SCULPTS = {"palm": palm, "dryshrub": dryshrub, "succulent": succulent, "desertboulder": desertboulder,
           "stones": stones, "deadbush": deadbush, "dunegrass": dunegrass, "willow": willow, "alder": alder,
           "cattail": cattail, "tussock": tussock, "lilypads": lilypads, "stump": stump, "branch": branch,
           "sedge": sedge}
