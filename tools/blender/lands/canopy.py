"""Fir canopy and forest floor scatter. Each distance keeps its own hand-shaped silhouette."""

from math import cos, sin, tau

from clay import UP, Sculpture, mix, shade
from mathutils import Vector


def radial(angle):
    return Vector((cos(angle), sin(angle), 0))


def fir_map(s):
    """Keep the trunk, three skirts and a crooked leader in a single stepped profile."""
    rows, colors = [], []
    for z, r, color in [
        (0, 0.12, "794831"),
        (0.32, 0.077, "8F5131"),
        (0.36, 0.50, "215951"),
        (0.83, 0.21, "469573"),
        (0.81, 0.399, "206658"),
        (1.17, 0.139, "5FB38B"),
        (1.13, 0.268, "3A8369"),
        (1.705, 0.029, "A5DF9B"),
    ]:
        ring = []
        for k in range(4):
            a = k * tau / 4 + 0.29 + 0.49 * z
            drift = Vector((0.071 * (z / 1.7) ** 4, 0, z))
            ring.append(drift + r * (radial(a) + UP * (0.107 * sin(3 * a) if z else 0)))
        rows.append(ring)
        colors.append(color)
    s.rings(rows, colors)


def bough(s, angle, z, reach, width, tier, stop):
    """Pinch a ridge into the top of each trailing fan and kick the tip upwards."""
    path = radial(angle)
    side = UP.cross(path)
    fold = 0.63 * reach + 0.102
    drift = 0.229 * sin(6 * angle + tier)
    green = mix("206657", "60B787", 0.054 * tier**1.65)
    tip = mix("5BB384", "B0E49E", tier / 5)
    rows, colors = [], []
    steps = [0, 0.397, 0.803, 1]
    # Two thumb impressions leave a bright central ridge.
    section = (
        [(1, -0.2), (0, 1.1), (-1, -0.2), (0, -1)]
        if stop
        else [
            (1, -0.28),
            (0.82, 0.41),
            (0.46, 0.33),
            (0, 1.1),
            (-0.46, 0.33),
            (-0.82, 0.41),
            (-1, -0.28),
            (-0.62, -0.84),
            (0.62, -0.84),
        ]
    )
    for t in steps:
        p = path * (reach * t) + side * (drift * reach * t**2)
        p += UP * (z - fold * (1.34 * t - 0.39 * t**4 - 0.063 * t**9))
        p.x += 0.04 * (tier / 4) ** 2
        spread = 0.57 * (1 - t) + 0.124 * t + 0.729 * sin(3.12 * t)
        ring, shades = [], []
        for u, crest in section:
            height = 0.123 - 0.011 * tier
            q = p + side * (width * spread * u)
            q += UP * height * spread * (crest - 0.15 * u**2 + 1.88 * drift * u)
            ring.append(q)
            paint = mix("0A3540", green, 0.48 + 0.44 * crest)
            paint = mix(paint, tip, (0.34 + 0.29 * crest) * t**2)
            shades.append(shade(paint, 0.97 + 0.16 * cos(angle * 3 + tier)))
        rows.append(ring)
        colors.append(shades)
    s.rings(rows, colors, glaze=0.09)


def firspire(stop):
    s = Sculpture()
    if stop == "_map":
        fir_map(s)
        return s

    # The long bark ridges flare out as root buttresses.
    n = 5 if stop else 11
    rows, colors = [], []
    for z, r in (
        [(0, 0.134), (0.16, 0.088), (1.45, 0.048)]
        if stop
        else [(0, 0.163), (0.06, 0.111), (0.19, 0.083), (1.45, 0.046)]
    ):
        ring, shades = [], []
        for k in range(n):
            a = tau * k / n + 0.38 * z
            ridge = sin(5 * a + z)
            ring.append(UP * z + radial(a) * r * (1 + ridge * 0.22))
            shades.append(mix("572F25", "C27C4C", 0.52 + 0.42 * ridge))
        rows.append(ring)
        colors.append(shades)
    s.rings(rows, colors, moss=0.26)

    for tier, (count, z, reach, width) in enumerate(
        [
            (7, 0.76, 0.445, 0.162),
            (6, 0.977, 0.402, 0.162),
            (5, 1.17, 0.331, 0.153),
            (4, 1.346, 0.235, 0.141),
            (3, 1.494, 0.151, 0.109),
        ]
    ):
        for k in range(count):
            a = k * tau / count + 1.42 * tier + 0.26 + 0.09 * sin(3 * k + tier)
            z0 = z + 0.039 * sin(2 * a + tier)
            length = reach * (1 + 0.092 * cos(3 * a + 2 * tier))
            bough(s, a, z0, length, width, tier, stop)

    # The youngest shoot bends with the wind.
    s.coil(
        [
            ((0.017, 0, 1.265), 0.075),
            ((0.025, 0, 1.427), 0.105),
            ((0.051, -0.012, 1.601), 0.062),
            ((0.092, -0.023, 1.695), 0.016),
        ],
        ["26725C", "419B77", "83CC8E", "C7ED9C"],
        segments=6 if stop else 8,
        glaze=0.14,
    )
    return s


def fiddlehead(s, angle, height, stop):
    """Pull the youngest leaf into a loose scroll with a honey-coloured heart."""
    along = radial(angle)
    start = along * 0.023
    path = [
        (start, 0.021),
        (start + UP * 0.081, 0.019),
        (along * 0.107 + UP * (0.63 * height), 0.014),
    ]
    colors = ["3A662C", "588233", "93BF45"]
    count = 7 if stop else 15
    for j in range(count):
        t = j / (count - 1)
        a = 7.62 * t
        r = 0.077 - 0.066 * t
        p = along * (0.082 + r * cos(a)) + UP * (height + r * sin(a))
        path.append((p, 0.016 + 0.009 * t))
        colors.append(mix("92C445", "FFCC57", t**2))
    s.coil(path, colors, segments=3 if stop else 5, glaze=0.25)


def leaflet(s, start, forward, across, length, width, color, stop):
    """A pressed teardrop with a pale centre and darker underside."""
    normal = forward.cross(across)
    rows, colors = [], []
    n = 3 if stop else 4
    shape = (
        [(0, 0.31), (0.56, 1), (1, 0.117)]
        if stop
        else [(0, 0.28), (0.38, 0.92), (0.72, 0.79), (1, 0.12)]
    )
    for t, spread in shape:
        p = start + forward * length * t + normal * (0.016 * t**2)
        ring, shades = [], []
        for k in range(n):
            a = tau * k / n + tau / 4
            ring.append(
                p + spread * (across * width * cos(a) + normal * 0.014 * sin(a))
            )
            green = mix("366633", color, 0.5 + 0.5 * sin(a))
            shades.append(mix(green, "DEF379", t**3 * 0.5))
        rows.append(ring)
        colors.append(shades)
    s.rings(rows, colors, glaze=0.17)


def bracken(stop):
    s = Sculpture()
    for k, (angle, reach, height) in enumerate(
        [
            (0.16, 0.424, 0.274),
            (1.44, 0.368, 0.393),
            (2.63, 0.395, 0.287),
            (3.61, 0.387, 0.238),
            (4.78, 0.343, 0.186),
        ]
    ):
        along = radial(angle)
        side = UP.cross(along)
        color = ("72BA50", "A7D653", "5DA655", "8FC343", "56A947")[k]
        if stop == "_map":
            end = along * reach + UP * height
            s.rings(
                [
                    [along * 0.122, side * 0.088, -side * 0.088],
                    [
                        end + along * 0.06,
                        end + side * 0.117 - along * 0.118,
                        end - side * 0.117 - along * 0.118,
                    ],
                ],
                ["46612D", mix(color, "D7ED68", 0.28)],
            )
            continue

        frond(s, along, side, reach, height, color, stop)
    if stop != "_map":
        fiddlehead(s, 0.28, 0.525, stop)
        fiddlehead(s, 3.49, 0.406, stop)
    return s


def frond(s, along, side, reach, height, color, stop):
    def stem(t):
        return along * (reach * t**1.68) + UP * (height * sin(2.426 * t))

    pairs = 3 if stop else 4
    marks = [0, 0.12] + [(0.28 + 0.56 * j / pairs) for j in range(pairs)] + [0.81]
    s.coil(
        [(UP * 0, 0.016), (UP * (height * 0.27), 0.015)]
        + [(stem(t), 0.016 - 0.011 * t) for t in marks[2:]],
        [mix("46762F", "E3DD62", t) for t in marks],
        segments=3 if stop else 4,
    )
    for t in marks[2:]:
        tangent = (stem(t + 0.01) - stem(t - 0.01)).normalized()
        if t == marks[-1]:
            leaflet(s, stem(t), tangent, side, 0.145, 0.048, color, stop)
            continue
        for sign in (-1, 1):
            forward = (side * sign + tangent * (0.48 + 0.59 * t)).normalized()
            across = tangent.cross(side).cross(forward)
            length = 0.167 - 0.067 * t + sign * 0.008
            leaflet(s, stem(t), forward, across, length, 0.051, color, stop)


def toadstools(stop):
    """Three ages of the same speckled toadstool emerge from one mossy bank."""
    s = Sculpture()
    # Stalk, gills, rolled rim and crown share one profile. Angle the caps away
    # from each other so the low button peeps out from under the taller gills.
    profile = [
        (0, 0.31, "937341"),
        (0.108, 0.39, "E7B775"),
        (0.356, 0.26, "FFF1C9"),
        (0.551, 0.206, "F1C685"),
        (0.573, 0.31, "B15A32"),
        (0.56, 0.88, "FFD59E"),
        (0.58, 0.969, "FFE2B2"),
        (0.619, 1, "CD5030"),
        (0.681, 0.991, "A52923"),
        (0.765, 0.918, "BD2926"),
        (0.858, 0.787, "D43626"),
        (0.94, 0.578, "E8532D"),
        (0.988, 0.287, "F56B36"),
        (1, 0.118, "F57234"),
    ]
    levels = {"": range(14), "_mid": (0, 2, 4, 6, 8, 10, 12), "_map": (0, 3, 8, 12)}[
        stop
    ]
    sizes = [
        (-0.106, 0.055, 0.236, 0.525, 3.28),
        (0.186, -0.034, 0.163, 0.348, -0.61),
        (-0.069, -0.219, 0.114, 0.224, -1.67),
    ]
    for j, (x, y, radius, height, angle) in enumerate(
        sizes[:2] if stop == "_map" else sizes
    ):
        sides = {"": 16 - 3 * j, "_mid": 9 - j, "_map": 3}[stop]
        rows, pigment = [], []
        for level in levels:
            z, r, color = profile[level]
            pivot = Vector((x, y, height * z)) + radial(angle) * (0.31 * radius * z)
            ring, shades = [], []
            for i in range(sides):
                a = tau * i / sides + 0.33 * j
                edge = radius * r * (1 + 0.046 * sin(3 * a + z))
                tilt = -0.203 * cos(a - angle) + 0.062 * sin(4 * a + j)
                ring.append(pivot + edge * (radial(a) + UP * tilt * min(1, z * 2)))
                paint = mix(color, "FC8526", 0.12 * j) if level > 6 else color
                shades.append(shade(paint, 1 + 0.107 * sin(4 * a + j)))
            rows.append(ring)
            pigment.append(shades)
        s.rings(rows, pigment, glaze=0.31)
        if stop == "_map":
            continue
        # Each raised fleck is anchored on its own cap's final surface.
        specks = [
            (12, 0, 0.14),
            (10, 12, 0.15),
            (10, 4, 0.124),
            (10, 15, 0.103),
            (11, 9, 0.15),
            (12, 6, 0.097),
            (11, 2, 0.072),
            (9, 6, 0.081),
            (11, 14, 0.068),
        ]
        for level, index, size in specks[: (4 - j if stop else 9 - 2 * j)]:
            i = round(index * sides / 16) % sides
            h = levels.index(level)
            row = rows[h]
            across = row[(i + 1) % sides] - row[i - 1]
            uphill = rows[min(h + 1, len(rows) - 1)][i] - rows[h - 1][i]
            r = size * radius
            s.pellet(
                row[i],
                (r, r * 0.87, r * 0.48),
                "FFE8B0",
                aim=across.cross(uphill),
                segments=4 if stop else 5,
                bands=2 if stop else 3,
                glaze=0.16,
            )

    moss = [
        (-0.192, -0.115, 0.202),
        (0.108, -0.152, 0.172),
        (0.059, 0.098, 0.216),
        (-0.181, 0.154, 0.172),
        (0.284, 0.029, 0.128),
        (0.037, -0.274, 0.111),
        (-0.317, 0.016, 0.125),
        (0.264, -0.147, 0.087),
    ]
    for i, (x, y, r) in enumerate(moss[: {"": 8, "_mid": 5, "_map": 0}[stop]]):
        s.pellet(
            (x, y, 0.023),
            (r, 0.918 * r, 0.446 * r),
            ("75A347", "A9C547", "538136")[i % 3],
            segments=5 if stop else 7,
            bands=2 if stop else 3,
            lobes=4,
            pinch=0.072,
            floor=0,
            moss=0.59,
        )
    return s


SCULPTS = {"firspire": firspire, "bracken": bracken, "toadstools": toadstools}
