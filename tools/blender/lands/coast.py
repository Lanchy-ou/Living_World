"""Tideline. A thumbprint of water, a broken stack and a curling bed of kelp."""

from math import copysign, cos, pi, sin, tau

from mathutils import Vector
from clay import Sculpture, knead, mix, shade, tone
from catalogue import BIOMES


def pool(node, mat, cells):
    """Join the first kit's sand edge to an irregular hollow, with a raised slip rim."""
    s = Sculpture()
    sand, level, wet = BIOMES.CLAY["sand"]

    def add(x, y, z, pigment, glaze):
        s.points.append(Vector((x, y, z)))
        s.colors.append(tone(pigment))
        s.owner.append(-1)
        s.moss.append(0)
        s.glaze.append(glaze)

    for side in range(4):
        for i in range(cells):
            x, y = i / cells - 0.5, -0.5
            for _ in range(side):
                x, y = -y, x
            add(x, y, level, sand, wet)

    # Spend the triangles along the tide line, where colour and height turn fastest.
    profiles = {
        14: [
            (0.440, 0.002, "D9AD82", 0.01),
            (0.390, 0.056, "B87354", 0.03),
            (0.353, 0.047, "F5CF9D", 0.09),
            (0.322, -0.021, "694B44", 0.38),
            (0.308, -0.027, "94DFCF", 0.95),
            (0.247, -0.027, "269E9A", 1),
        ],
        7: [(0.401, 0.042, "C48761", 0), (0.335, 0.018, "F4D7A1", 0.08), (0.290, -0.027, "57C7B9", 1)],
        3: [(0.342, -0.016, "52B4A8", 0.95)],
    }
    n = 2 * cells
    for layer, (r, height, pigment, glaze) in enumerate(profiles[cells]):
        offset = len(s.points)
        for k in range(n):
            a = k * tau / n - 0.75 * pi
            pinch = 1 + 0.07 * sin(3 * a + 0.5) + 0.051 * cos(5 * a) + 0.02 * sin(8 * a)
            x, y = r * pinch * cos(a), 0.83 * r * pinch * sin(a)
            if height > 0:
                h = height * (1 + 0.43 * cos(3 * a) + 0.23 * cos(7 * a))
                color = shade(pigment, 1 + 0.12 * sin(6 * a + layer))
            else:
                h = height
                color = shade(pigment, 1 + 0.1 * cos(4 * a))
            add(x, y + 0.21 * x, h, color, glaze)
        for k in range(n):
            p, q = offset + k, offset + (k + 1) % n
            if not layer:
                i, m, j = 2 * k, 2 * k + 1, (2 * k + 2) % (2 * n)
                s.faces += [(i, m, p), (m, q, p), (m, j, q)]
            else:
                s.faces.append((p - n, q - n, q, p))

    center = len(s.points)
    add(-0.04, 0.02, profiles[cells][-1][1], "075D71", 1)
    for k in range(n):
        s.faces.append((offset + k, offset + (k + 1) % n, center))
    mesh = s.finish(node, mat, ground=False, depth=0.7).data
    colors = mesh.color_attributes["Pigment"].data
    for i in range(4 * cells):
        colors[i].color = (*tone(sand), 1)
    mesh.normals_split_custom_set_from_vertices(
        [(0, 0, 1) if v.index < 4 * cells else tuple(v.normal) for v in mesh.vertices]
    )


def flatten(t):
    """Round a rectangular section by pinching a circle toward the corners."""
    return copysign(abs(t) ** 0.74, t)


def stack(far=False):
    s = Sculpture()
    # Two unequal fins, with the same green wash and single pale line at the foot.
    for x0, y0, lean, height, rx, ry, offset in [
        (-0.145, 0.053, -0.126, 1.49, 0.271, 0.323, 0),
        (0.19, -0.064, -0.078, 0.91, 0.205, 0.269, 2.5),
    ]:
        profiles = [
            (0, 0.94, "274E50"),
            (0.031, 1, "2F6463"),
            (0.105, 1, "498780"),
            (0.163, 0.88, "305957"),
            (0.174, 0.89, "DBD19B"),
            (0.191, 0.91, "EFD5A1"),
            (0.208, 0.93, "905949"),
            (0.24, 0.96, "A75A43"),
            (0.306, 0.95, "B86C4D"),
            (0.373, 0.88, "CD8460"),
            (0.415, 0.854, "DF9C6A"),
            (0.445, 0.83, "944B3A"),
            (0.49, 0.847, "A44D35"),
            (0.53, 0.84, "CF7545"),
            (0.681, 0.80, "CE7648"),
            (0.756, 0.74, "DC8852"),
            (0.80, 0.735, "DEA36C"),
            (0.83, 0.725, "A85539"),
            (0.86, 0.73, "B95F3D"),
            (0.931, 0.68, "D98253"),
            (0.97, 0.64, "E59C6E"),
            (0.998, 0.53, "F0B77F"),
            (1, 0.27, "EFAE73"),
        ]
        n = 22
        if far:
            profiles = [(0, 1, "4E6B62"), (0.47, 0.92, "AE5E40"), (1, 0.67, "EDAF76")]
            n = 4
        rows, pigments = [], []
        for u, rad, color in profiles:
            # Two columns share an absolute waterline, then rise to different heights.
            absolute = height * u
            if not far:
                absolute = u if u <= 0.208 else 0.208 + (height - 0.208) * (u - 0.208) / 0.792
            row, shades = [], []
            for i in range(n):
                a = tau * i / n + offset + 0.27 + 0.08 * sin(u * 5)
                edge = rad * (1 + 0.066 * sin(3 * a + offset) + 0.053 * sin(5 * a + 0.8 * u))
                x, y = rx * flatten(cos(a)) * edge, ry * flatten(sin(a)) * edge
                rise = 0.29 * x + 0.09 * y + 0.014 * sin(3 * a)
                z = absolute + min(1, u * 3) * rise + 0.01 * sin(u * 4) * sin(6 * a)
                p = Vector((x0 + x + lean * u, y0 + y + 0.024 * sin(u * 4), z))
                row.append(p)
                shades.append(shade(color, 1 + 0.23 * knead(p, 4.4) + 0.12 * knead(p, 12.3)))
            rows.append(row)
            pigments.append(shades)
        begin = len(s.points)
        s.rings(rows, pigments)
        if not far:
            s.glaze[begin : begin + 4 * n] = [0.39] * (4 * n)
    if not far:
        for x, y, r in [
            (0.32, -0.278, 0.113),
            (0.112, -0.331, 0.065),
            (-0.26, -0.291, 0.076),
            (-0.156, -0.365, 0.051),
        ]:
            s.pellet(
                (x, y, 0.046),
                (r, r * 0.79, r * 0.8),
                "759781",
                segments=9,
                bands=5,
                glaze=0.25,
                pinch=0.11,
                lobes=3,
                floor=0,
            )
        for x, y, z, r in [
            (-0.21, -0.24, 0.24, 0.042),
            (-0.15, -0.245, 0.22, 0.027),
            (-0.28, -0.231, 0.217, 0.023),
            (0.238, -0.278, 0.18, 0.032),
            (0.281, -0.276, 0.154, 0.024),
        ]:
            s.pellet((x, y, z), (r, r, 0.9 * r), "F5D699", segments=7, bands=4)
    return s


def rosette(far=False):
    s = Sculpture()
    # Blade ridges are pinched from the same strip as its edges. Let the tips fold
    # over at different heights, leaving a negative space between each pair.
    for k in range(5 if far else 10):
        inner = k > 4
        azimuth = k * tau / 5 + (0.36 if inner else 0) + 0.16 * sin(k * 4.6)
        reach = (0.19 if inner else 0.405) + 0.038 * cos(3 * k)
        height = (0.582 if inner else 0.334) + 0.078 * sin(k * 3.6 + 1)
        width = 0.088 if inner else 0.109
        rows, pigments = [], []
        for j in range(2 if far else 12):
            t = j if far else j / 11
            angle = azimuth + 0.48 * t + 0.11 * sin(6 * t + 0.75 * k)
            radial = Vector((cos(angle), sin(angle), 0))
            side = Vector((-sin(angle), cos(angle), 0))
            up = Vector((0, 0, 1))
            path = radial * (reach * (0.05 + 0.95 * t**1.43)) + up * (height * sin(t * 1.98))
            roll = 0.58 * sin(6 * t + k)
            normal = radial * cos(1.96 * t) - up * sin(1.96 * t)
            wide = (side * cos(roll) + normal * sin(roll)).normalized()
            deep = (normal * cos(roll) - side * sin(roll)).normalized()
            r = width * (0.24 + 0.17 * t + 0.76 * sin(t * 2.96) ** 1.35)
            if far:
                r = 0.14 if t else 0.065
                path = radial * (0.96 * t * reach) + up * (t * height * 1.33)
                wide, deep = side, radial
            n = 3 if far else 10
            row, colors = [], []
            for b in range(n):
                a = b * tau / n
                curl = r * (0.38 * sin(a) - 0.32 * cos(a) ** 2 + 0.11 * sin(13 * t) * cos(a))
                p = path + wide * (r * cos(a)) - deep * curl
                p.z = max(0, p.z)
                row.append(p)
                jade = mix("0D494C", ("3DAC85", "6EAD5B", "269681")[k % 3], t)
                color = mix(jade, "C4DA69", 0.43 * abs(cos(a)) ** 7 * t + 0.28 * t**7)
                colors.append(color)
            rows.append(row)
            pigments.append(colors)
        s.rings(rows, pigments, glaze=0.34)
    if not far:
        for x, y, z, r in [
            (0.026, -0.162, 0.262, 0.046),
            (0.092, -0.164, 0.233, 0.04),
            (-0.025, -0.157, 0.214, 0.033),
            (-0.163, 0.025, 0.34, 0.048),
            (-0.183, 0.046, 0.295, 0.033),
        ]:
            s.pellet((x, y, z), (r, r, r * 1.12), "E9A735", segments=9, bands=6, glaze=0.65)
    return s
