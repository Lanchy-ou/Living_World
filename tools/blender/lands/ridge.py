"""Fern Falls. A folded summit, a turf shelf and its loose flakes of slate."""

from math import cos, sin, tau

from clay import Sculpture, knead, shade
from coast import flatten
from mathutils import Vector


def peak(s, n, levels, center, radii, height, lean, phase):
    """Draw the snow line down the gullies and roll a lip out over the rock."""
    # Height, pull at the snow line, extra thickness, pigment.
    profile = [
        (0, 0, -0.045, "294849"),
        (0.037, 0, 0.00, "446463"),
        (0.13, 0, 0.02, "557779"),
        (0.24, 0, -0.02, "587583"),
        (0.39, 0.12, 0.00, "517281"),
        (0.52, 0.50, 0.02, "708B96"),
        (0.67, 1, 0.01, "88A1A7"),
        (0.71, 1, 0.00, "486779"),
        (0.72, 1, 0.034, "B3D8DA"),
        (0.73, 1, 0.062, "F6F3DD"),
        (0.76, 1, 0.07, "FFF6E4"),
        (0.82, 0.78, 0.052, "F4F2E6"),
        (0.89, 0.37, 0.043, "FFF9E7"),
        (0.95, 0.12, 0.035, "FFFAF0"),
        (0.99, 0, 0.005, "FFFAEB"),
        (1, 0, -0.043, "FDF9EB"),
    ]
    rows, pigments = [], []
    cx, cy = center
    rx, ry = radii
    for level in levels:
        z, pull, pad, color = profile[level]
        row, paints = [], []
        for i in range(n):
            a = i * tau / n + phase + 0.18
            fold = sin(5 * a + phase) + 0.52 * sin(8 * a - phase)
            fall = (0.5 + 0.5 * cos(4 * a + phase + 1.36)) ** 1.5
            t = z + pull * (0.056 * sin(3 * a) + 0.048 - 0.167 * fall)
            twist = a + 0.33 * sin(3.8 * t + phase) - 0.18 * t
            taper = 0.12 + 0.88 * (1 - t) ** 0.8
            r = (taper + pad) * (1 + 0.124 * fold + 0.074 * sin(3 * a + 4 * t))
            x = cx + lean * t + rx * (r * flatten(cos(twist)) + 0.09 * sin(6 * t))
            y = cy + ry * (r * flatten(sin(twist)) + 0.13 * t)
            p = Vector((x, y, height * t))
            row.append(p)
            tint = 0.31 * fold + 0.19 * knead(p, 5)
            paints.append(shade(color, 1 + tint * (1 if level < 8 else 0.18)))
        rows.append(row)
        pigments.append(paints)
    s.rings(rows, pigments, glaze=0.07)


def crag(stop):
    """The high peak bends away from its eastern shoulder."""
    s = Sculpture()
    n, levels = {
        "": (36, range(16)),
        "_mid": (18, (0, 2, 4, 6, 7, 9, 11, 13, 15)),
        "_map": (6, (0, 6, 10, 15)),
    }[stop]
    peak(s, n, levels, (0, 0.024), (0.395, 0.347), 1.35, -0.127, 0)
    if stop != "_map":
        steps = (0, 2, 4, 7, 9, 12, 15) if stop else (0, 1, 2, 4, 6, 7, 9, 10, 12, 14, 15)
        peak(s, 10 if stop else 18, steps, (0.246, -0.05), (0.192, 0.23), 0.91, -0.012, 1.3)
        peak(s, 9 if stop else 16, steps, (-0.105, -0.218), (0.219, 0.167), 0.65, -0.096, 2.1)
        # Bare ridges at the foot break the long sweep of the snow slopes.
        ridge = [
            (0, 1, "324E50"),
            (0.4, 0.92, "436862"),
            (0.89, 0.65, "58717C"),
            (1, 0.34, "849698"),
        ]
        for x, y, size, h, angle in [
            (0.077, -0.319, 0.121, 0.288, 0.38),
            (0.33, -0.208, 0.12, 0.206, -1.26),
            (-0.312, 0.13, 0.13, 0.365, 1.51),
            (-0.012, -0.384, 0.075, 0.149, -0.43),
            (0.142, 0.322, 0.098, 0.204, 0.62),
        ][: 3 if stop else 5]:
            stone(
                s,
                6 if stop else 10,
                ridge,
                (x, y),
                (size, size * 0.76),
                h,
                0.19,
                angle,
                -0.036,
                moss=0.65,
            )
    return s


def stone(s, n, profile, center, radii, height, tilt, angle, lean, *, flat=False, moss=0):
    """Slabs shear as they rise. Lift each layer at one end and fold its seam."""
    rows, pigments = [], []
    rx, ry = radii
    cx, cy = center
    for z, radius, color in profile:
        row, paints = [], []
        for i in range(n):
            a = tau * i / n + 0.38
            r = radius * (1 + 0.073 * sin(3 * a + angle) + 0.057 * cos(5 * a + z))
            x = rx * r * flatten(cos(a))
            y = ry * r * flatten(sin(a))
            rise = tilt * (cos(a) + 0.17 * sin(3 * a + z) + 0.26 * sin(a))
            # Leave a planar cap for triangulation, level on turf and tilted on slate.
            cap = 0 if flat else tilt * (x / rx + 0.26 * y / ry)
            rise += (cap - rise) * z**6
            p = Vector(
                (
                    cx + x * cos(angle) - y * sin(angle) + lean * z,
                    cy + x * sin(angle) + y * cos(angle),
                    height * z * (1 + rise),
                )
            )
            row.append(p)
            paint = 1 + 0.135 * sin(4 * a - angle) + 0.24 * knead(p, 6)
            paints.append(shade(color, paint))
        rows.append(row)
        pigments.append(paints)
    s.rings(rows, pigments, glaze=0.08, moss=moss)


def ledge(stop):
    """Two stepped buttresses beneath an overhanging carpet of moss."""
    s = Sculpture()
    shelf = [
        (0, 0.95, "264448"),
        (0.08, 1.00, "365760"),
        (0.29, 0.98, "637F7D"),
        (0.32, 0.89, "364B57"),
        (0.38, 0.99, "536876"),
        (0.52, 1.02, "748B94"),
        (0.57, 0.94, "8FA8AC"),
        (0.59, 0.90, "3A535B"),
        (0.65, 0.94, "4E6672"),
        (0.80, 0.93, "8B9D99"),
        (0.83, 0.88, "414D3D"),
        (0.85, 0.98, "59743E"),
        (0.90, 1.02, "779845"),
        (0.96, 0.98, "ABC965"),
        (0.99, 0.86, "9CBA5F"),
        (1, 0.64, "95B363"),
    ]
    n, levels = {
        "": (26, range(16)),
        "_mid": (14, (0, 2, 3, 6, 7, 10, 12, 13, 15)),
        "_map": (8, (0, 9, 15)),
    }[stop]
    stone(
        s,
        n,
        [shelf[i] for i in levels],
        (0.012, 0.074),
        (0.412, 0.336),
        0.65,
        0.08,
        -0.09,
        -0.019,
        flat=True,
    )
    if stop == "_map":
        return s
    steps = (0, 5, 7, 9, 12, 15) if stop else (0, 1, 5, 6, 7, 8, 9, 10, 12, 13, 15)
    terrace = [shelf[i] for i in steps]
    stone(
        s,
        9 if stop else 16,
        terrace,
        (-0.245, -0.208),
        (0.211, 0.18),
        0.425,
        0.11,
        0.19,
        0.036,
        flat=True,
        moss=0.38,
    )
    stone(
        s,
        8 if stop else 14,
        terrace,
        (0.213, -0.248),
        (0.204, 0.163),
        0.251,
        -0.09,
        -0.12,
        -0.034,
        flat=True,
        moss=0.48,
    )
    # Keep the middle clear for a tree. Pillow moss crowds the broken edge.
    cushions = [
        (-0.277, 0.158, 0.641, 0.092, "567A3B"),
        (0.275, -0.056, 0.636, 0.079, "6A903E"),
        (-0.284, -0.285, 0.415, 0.067, "658640"),
        (0.142, -0.327, 0.245, 0.051, "6F8D42"),
        (-0.214, 0.237, 0.646, 0.057, "719747"),
        (0.236, -0.121, 0.644, 0.042, "85A247"),
        (-0.36, 0.107, 0.63, 0.048, "759347"),
        (-0.21, -0.292, 0.418, 0.041, "8CA649"),
        (0.092, -0.333, 0.247, 0.028, "88A64A"),
        (0.298, -0.125, 0.629, 0.026, "D5BC54"),
        (-0.241, 0.088, 0.649, 0.029, "E5C766"),
    ]
    for x, y, z, size, pigment in cushions[: 4 if stop else 11]:
        s.pellet(
            (x, y, z),
            (size, 0.82 * size, 0.63 * size),
            pigment,
            segments=6 if stop else 8,
            bands=3 if stop else 5,
            pinch=0.09,
            lobes=3,
        )
    return s


def scree(stop):
    """Three broken slabs, with a seam of quartz and a trail of loose chips."""
    s = Sculpture()
    flake = [
        (0, 0.92, "243B49"),
        (0.13, 1.0, "344958"),
        (0.36, 0.98, "304957"),
        (0.42, 0.94, "628694"),
        (0.46, 0.95, "B7D1C4"),
        (0.52, 0.98, "F4E6C5"),
        (0.57, 0.98, "53758C"),
        (0.76, 0.87, "597384"),
        (0.92, 0.85, "698799"),
        (1, 0.61, "829FA7"),
    ]
    n, levels = {
        "": (14, range(10)),
        "_mid": (8, (0, 2, 5, 6, 9)),
        "_map": (4, (0, 9)),
    }[stop]
    profile = [flake[i] for i in levels]
    stone(s, n, profile, (-0.115, 0.06), (0.226, 0.177), 0.278, -0.38, -0.38, -0.083)
    stone(s, n, profile, (0.168, 0.019), (0.174, 0.15), 0.202, 0.35, 0.85, 0.064)
    stone(s, n, profile, (-0.054, -0.161), (0.16, 0.103), 0.111, 0.24, 0.08, 0.037)
    chips = [
        (-0.265, -0.207, 0.089),
        (0.25, -0.211, 0.076),
        (0.044, 0.264, 0.093),
        (0.146, -0.27, 0.041),
        (-0.36, -0.117, 0.047),
        (-0.046, -0.314, 0.05),
        (0.387, 0.173, 0.026),
    ]
    chip = [flake[j] for j in (0, 2, 8, 9)]
    for i, (x, y, r) in enumerate(chips[: {"": 7, "_mid": 3, "_map": 0}[stop]]):
        stone(s, 5 if stop else 7, chip, (x, y), (r, 0.62 * r), 0.79 * r, 0.37, 1.7 * i, -0.18 * r)
    return s


SCULPTS = {"crag": crag, "ledge": ledge, "scree": scree}
