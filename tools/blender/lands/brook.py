"""A spill of turquoise slip, river stones and blue flag irises for the valley kit."""

from math import cos, sin, tau

from clay import UP, Sculpture, mix, shade
from coast import flatten
from mathutils import Vector


def ledge(s, stop, cx, cy, rx, ry, height, tilt):
    """Thumb flats and two bands of darker shale below a cap of moss."""
    section = [
        (0, 0.91, "244450"),
        (0.10, 1.0, "365867"),
        (0.36, 0.94, "575366"),
        (0.43, 0.81, "333E50"),
        (0.48, 0.92, "7E7480"),
        (0.66, 0.88, "675F69"),
        (0.70, 0.81, "393F52"),
        (0.74, 0.86, "84756D"),
        (0.89, 0.89, "776F69"),
        (0.95, 0.86, "48683B"),
        (1.00, 0.66, "9FBF57"),
    ]
    levels = {"": range(11), "_mid": (0, 3, 8, 10), "_map": (0, 10)}[stop]
    n = {"": 10, "_mid": 6, "_map": 5}[stop]
    rows, colors = [], []
    for k in levels:
        h, r, paint = section[k]
        row, color = [], []
        for i in range(n):
            a = tau * i / n + 0.39 + cx
            w = r * (1 + 0.08 * sin(3 * a + 5 * cx + 2 * h) + 0.04 * sin(5 * a))
            x = w * flatten(cos(a))
            y = w * flatten(sin(a))
            z = h * (height + tilt * x + 0.022 * sin(4 * a + cx))
            row.append((cx + x * rx, cy + y * ry, z))
            color.append(shade(paint, 1.04 + 0.24 * cos(a * 4 + 5 * cx)))
        rows.append(row)
        colors.append(color)
    s.rings(rows, colors, moss=0.68)


def spill(s, stop):
    """Turn a broad fluted sheet over the lip, pulling its edges apart at the plunge."""
    # Centre in Y and Z, half width, forward tilt of the exposed face, slip.
    profile = [
        (0.445, 0.835, 0.261, 0, "22858B"),
        (0.311, 0.846, 0.266, 0, "38BBB7"),
        (0.173, 0.849, 0.244, 0.1, "5ACDCB"),
        (0.087, 0.835, 0.238, 0.36, "B9F3EA"),
        (0.023, 0.793, 0.242, 0.79, "76DFD8"),
        (-0.043, 0.717, 0.236, 1.11, "37B9C7"),
        (-0.099, 0.605, 0.219, 1.27, "209FB7"),
        (-0.143, 0.470, 0.205, 1.33, "209DB9"),
        (-0.182, 0.330, 0.217, 1.36, "4AC9CF"),
        (-0.214, 0.199, 0.246, 1.39, "89E3D9"),
        (-0.248, 0.094, 0.273, 1.42, "E5FFF7"),
        (-0.285, 0.022, 0.309, 1.51, "5ACEC5"),
    ]
    levels = {"": range(12), "_mid": (0, 3, 5, 7, 9, 11), "_map": (0, 3, 7, 11)}[stop]
    ribs = {"": 18, "_mid": 10, "_map": 2}[stop]
    rows, pigment = [], []
    for k in levels:
        y, z, width, angle, paint = profile[k]
        if stop == "_map":
            # Keep the white lip clear of the banks and stretch the foam to the pool edge.
            z += 0.082 if k < 4 else 0.0
            if k == 11:
                y, width, paint = -0.401, 0.359, "E9FFED"
        surface = Vector((0, -sin(angle), cos(angle)))
        center = Vector((0.018 * cos(k * 0.55), y, z))
        row, colors = [], []
        for i in range(ribs + 1):
            u = 1 - 2 * i / ribs
            wave = sin(u * 9 + 0.25 * k)
            gleam = (i % 2) * (0.54 + 0.44 * cos(4 * i + 0.63 * k))
            ridge = 0.012 * wave + 0.026 * gleam - 0.045 * u**8
            row.append(center + Vector((width * u, 0, 0)) + surface * ridge)
            colors.append(mix(paint, "F0FFFF", gleam**2))
        # Pin the underside of the sheet into the rock, beyond the crest of each flute.
        for u in (0,) if stop == "_map" else (-0.84, 0.84):
            row.append(center + Vector((width * u, 0, 0)) - surface * 0.125)
            colors.append("156577")
        rows.append(row)
        pigment.append(colors)
    s.rings(rows, pigment, glaze=1)


def eddy(s, stop, x, y, rx, ry, start, sweep, width, level):
    """Taper a curled line of white slip into the water at both ends."""
    n, sides = (6, 3) if stop else (13, 5)
    rows, colors = [], []
    for j in range(n):
        t = j / (n - 1)
        a = start + sweep * t
        r = 0.95 + 0.12 * t + 0.036 * sin(4 * a)
        p = Vector(
            (x + rx * r * cos(a), y + ry * r * sin(a), level * (0.15 + 0.85 * sin(0.5 * tau * t)))
        )
        side = Vector((cos(a), sin(a), 0))
        w = width * (0.07 + sin(0.5 * tau * t) ** 0.85)
        row = []
        for i in range(sides):
            b = tau * i / sides
            point = p + w * (side * cos(b) - UP * (0.76 * sin(b)))
            point.z = max(0, point.z)
            row.append(point)
        rows.append(row)
        colors.append(mix("53B5B8", "FFFDE1", sin(0.5 * tau * t)))
    s.rings(rows, colors, glaze=0.79)


def cascade(stop):
    s = Sculpture()
    if stop == "_map":
        ledge(s, stop, 0, 0.204, 0.47, 0.28, 0.86, -0.04)
        spill(s, stop)
        return s

    for bed in [
        (0, 0.217, 0.353, 0.253, 0.792, -0.011),
        (-0.323, 0.182, 0.159, 0.272, 0.932, -0.037),
        (0.315, 0.169, 0.161, 0.287, 0.888, 0.023),
        (0.351, -0.065, 0.117, 0.16, 0.527, 0.039),
        (-0.339, -0.067, 0.134, 0.145, 0.354, -0.024),
    ]:
        ledge(s, stop, *bed)
    spill(s, stop)

    # A thin pool shaded to the surrounding river blue.
    n = 10 if stop else 21
    rows = []
    pool = [(1, 0, "358794"), (0.83, 0.017, "43B0B7"), (0.62, 0.023, "B2F4E4")]
    for r, z, _ in pool:
        row = []
        for i in range(n):
            a = tau * i / n
            f = r * (1 + 0.045 * sin(5 * a) + 0.027 * cos(3 * a))
            row.append((0.43 * f * cos(a), -0.249 + 0.221 * f * sin(a), z))
        rows.append(row)
    s.rings(rows, [color for _, _, color in pool], glaze=1)
    eddy(s, stop, 0, -0.248, 0.34, 0.16, 3.50, 2.59, 0.022, 0.027)
    for x, y, z, r in [
        (-0.191, -0.255, 0.102, 0.114),
        (-0.086, -0.286, 0.079, 0.088),
        (0.053, -0.288, 0.069, 0.101),
        (0.173, -0.262, 0.099, 0.112),
        (0.267, -0.227, 0.060, 0.080),
        (-0.297, -0.246, 0.061, 0.071),
        (-0.122, -0.341, 0.054, 0.051),
        (0.099, -0.329, 0.065, 0.066),
        (0.281, -0.247, 0.194, 0.031),
        (-0.323, -0.213, 0.167, 0.024),
        (-0.279, -0.182, 0.235, 0.033),
    ][: 6 if stop else None]:
        s.pellet(
            (x, y, z),
            (r, 0.79 * r, 0.95 * r),
            "EFFFEF",
            segments=5 if stop else 7,
            bands=2 if stop else 4,
            glaze=0.49,
            lobes=3,
            pinch=0.09,
            floor=0,
        )
    if not stop:
        for x, y, z, r in [
            (-0.345, 0.124, 0.899, 0.118),
            (-0.367, 0.043, 0.886, 0.082),
            (0.323, 0.248, 0.861, 0.11),
            (0.339, -0.069, 0.513, 0.083),
            (-0.358, -0.096, 0.35, 0.085),
        ]:
            s.pellet(
                (x, y, z),
                (r, r, 0.68 * r),
                "95B745",
                segments=7,
                bands=4,
                lobes=3,
                pinch=0.14,
            )
    return s


def riffle(stop):
    """Three water-worn humps breaking a pair of curling wakes."""
    s = Sculpture()
    stones = [
        (-0.118, 0.064, 0.218, 0.174, 0.205, "736B72"),
        (0.184, -0.059, 0.152, 0.126, 0.137, "978675"),
        (-0.162, -0.178, 0.096, 0.078, 0.063, "587476"),
    ]
    for k, (x, y, rx, ry, height, stone) in enumerate(stones):
        n = {"": 12, "_mid": 8, "_map": 4 if not k else 3}[stop]
        profile = [
            (0, 1, "153D50"),
            (0.11, 0.981, "285461"),
            (0.22, 0.967, "436371"),
            (0.29, 0.936, stone),
            (0.61, 0.831, stone),
            (0.67, 0.792, "C5ACA0" if not k else stone),
            (0.78, 0.715, stone),
            (0.94, 0.514, stone),
            (1, 0.314, stone),
        ]
        rows, colors = [], []
        for j in {"": range(9), "_mid": (0, 2, 4, 7), "_map": (0, 7)}[stop]:
            t, r, color = profile[j]
            row, shades = [], []
            for i in range(n):
                a = tau * i / n + k + 0.35
                f = r * (1 + 0.075 * sin(3 * a + 6 * k + t))
                dx, dy = f * flatten(cos(a)), f * flatten(sin(a))
                z = height * t * (1 + 0.21 * dx - 0.124 * dy)
                row.append((x + rx * (dx + 0.18 * t), y + ry * (dy - 0.26 * dx), z))
                shades.append(shade(color, 1 + 0.17 * sin(4 * a + k)))
            rows.append(row)
            colors.append(shades)
        s.rings(rows, colors, glaze=0.59)
        if stop != "_map":
            eddy(s, stop, x, y, rx * 1.1, ry * 1.16, -0.77, 4.48, 0.026, 0.012)
    if stop == "_map":
        # A single white raised crescent across the upstream edge.
        s.rings(
            [
                [(x, y - 0.032, 0.002), (x, y + 0.032, 0.002), (x, y, 0.054)]
                for x, y in [(-0.3, 0.096), (-0.102, 0.272), (0.13, 0.106)]
            ],
            "C1F1E3",
            glaze=0.87,
        )
        return s
    for x, y, rx, ry, start, sweep, w in [
        (-0.11, 0.05, 0.331, 0.29, 0.45, 3.31, 0.016),
        (0.143, -0.055, 0.251, 0.223, 3.92, 3.02, 0.018),
        (-0.127, -0.097, 0.227, 0.253, 3.57, 1.61, 0.012),
        (0.171, -0.055, 0.259, 0.286, 4.49, 1.49, 0.011),
    ][: 2 if stop else None]:
        eddy(s, stop, x, y, rx, ry, start, sweep, w, w * 0.38)
    for x, y, r in [
        (-0.306, 0.181, 0.047),
        (-0.266, 0.22, 0.026),
        (-0.343, 0.127, 0.033),
        (0.276, 0.071, 0.034),
        (0.214, 0.090, 0.027),
        (0.324, 0.019, 0.023),
        (0.109, 0.196, 0.021),
        (-0.247, -0.187, 0.026),
        (-0.32, -0.114, 0.018),
    ][: 5 if stop else None]:
        s.pellet(
            (x, y, r * 0.52),
            (1.19 * r, r, 0.94 * r),
            "F1F8D9",
            segments=5 if stop else 7,
            bands=2 if stop else 4,
            floor=0,
            glaze=0.68,
        )
    return s


def flower(s, stop, center, size, turn):
    """Three drooping falls with yellow blazes and three upright standards."""
    if stop == "_map":
        s.rings(
            [
                [
                    center + Vector((cos(a), sin(a), h)) * size * r
                    for a in (turn, turn + tau / 3, turn + 2 * tau / 3)
                ]
                for h, r in [(-0.72, 0.8), (0.65, 0.97)]
            ],
            ["493C9A", "C096FF"],
            glaze=0.17,
        )
        return
    for k in range(6):
        upright = k % 2
        a = turn + k * tau / 6
        out = Vector((cos(a), sin(a), 0))
        side = UP.cross(out)
        rows, colors = [], []
        # Radius, rise above throat, width, bend from horizontal.
        arc = (
            [
                (0, -0.15, 0.126, 1.02),
                (0.116, 0.09, 0.225, 1.04),
                (0.234, 0.29, 0.298, 1.27),
                (0.263, 0.56, 0.33, 1.62),
                (0.216, 0.77, 0.228, 2.02),
                (0.116, 0.852, 0.081, 2.28),
            ]
            if upright
            else [
                (0, -0.124, 0.158, 0.44),
                (0.212, 0.024, 0.276, 0.45),
                (0.481, 0.12, 0.419, 0.14),
                (0.801, 0.084, 0.492, -0.39),
                (0.973, -0.128, 0.358, -1.00),
                (1.042, -0.311, 0.133, -1.36),
            ]
        )
        for j in (0, 2, 3, 5) if stop else range(6):
            r, z, w, angle = arc[j]
            p = center + size * (out * r + UP * z * (1 + 0.11 * cos(4 * a)))
            normal = UP * cos(angle) - out * sin(angle)
            n = 4 if stop else 9
            row, shades = [], []
            for i in range(n):
                b = i * tau / n
                u = cos(b)
                fold = 0.083 * sin(b) + 0.109 * u**2 + 0.041 * sin(5 * u + k + j)
                row.append(p + size * (side * (w * u) + normal * fold))
                edge = "DDBFFF" if upright else "8587FF"
                color = mix("503899" if upright else "352492", edge, 0.44 * (j / 5 + u * u))
                if not upright and 1 <= j <= 3 and abs(u) < 0.47 and sin(b) > 0:
                    color = "FFE97E" if j != 2 else "FFA61B"
                shades.append(color)
            rows.append(row)
            colors.append(shades)
        s.rings(rows, colors, glaze=0.18)


def iris(stop):
    s = Sculpture()
    flowers = [
        (-0.132, 0.085, 0.618, 0.207, -1.32),
        (0.192, -0.083, 0.493, 0.16, -0.68),
    ]
    for x, y, z, radius, angle in flowers:
        center = Vector((x, y, z))
        if stop != "_map":
            root = len(s.points)
            s.coil(
                [
                    (Vector((x * t * t, y * t * t, z * t)), 0.022 + 0.016 * t**8)
                    for t in (0.0, 0.66, 0.86, 1.0)
                ],
                ["24624A", "4A934A", "98BD51", "83AC42"],
                segments=4 if stop else 7,
            )
            for point in s.points[root:]:
                point.z = max(0, point.z)
        flower(s, stop, center, radius, angle)

    blades, bands, sides = {"": (12, 6, 6), "_mid": (8, 4, 4), "_map": (3, 2, 3)}[stop]
    for k in range(blades):
        a = 2.4 * k + 0.36
        reach = 0.305 + 0.114 * sin(5 * k + 0.26)
        height = 0.382 + 0.105 * cos(4 * k)
        if cos(a) > 0.5 and sin(a) < 0.25:
            height *= 0.72
        rows, colors = [], []
        for j in range(bands):
            t = j / (bands - 1)
            angle = a + 0.71 * t
            out = Vector((cos(angle), sin(angle), 0))
            side = UP.cross(out)
            center = Vector((cos(a), 0.74 * sin(a), 0)) * (0.054 + reach * t**1.83)
            center.z = height * t * (1.62 - 0.68 * t)
            width = 0.065 * (0.91 + 0.36 * sin(t * 3) - 0.89 * t**3)
            if stop == "_map":
                # Two tall blades carry the flowers in place of separate stalks.
                width = 0.139 - 0.026 * t
                if k < 2:
                    center = Vector(flowers[k][:3]) * t
                else:
                    center = Vector((-0.397, -0.156, 0.38)) * t
            ring, shades = [], []
            for i in range(sides):
                b = tau * i / sides
                ring.append(center + width * (out * (0.43 * cos(b)) + side * sin(b)))
                leaf = ("458751", "6AAB4B", "319171")[k % 3]
                color = mix("15584D", leaf, min(1, t * 1.74))
                shades.append(mix(color, "D1DA74", t * (0.21 + 0.27 * sin(b) ** 2)))
            rows.append(ring)
            colors.append(shades)
        s.rings(rows, colors, glaze=0.16)
    return s


SCULPTS = {"cascade": cascade, "riffle": riffle, "iris": iris}
