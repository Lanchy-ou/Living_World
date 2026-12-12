"""Recorded starter-v1 structures. Proportions and stages follow library/structures.py."""

from math import atan, cos, pi, radians, sin, tau
from random import Random

from kit import BARK, BONE, FLAX, OAK, PINE, REED
from workshop import linear


def fade(b, start_face, first, colour):
    """Grade the newly added rings in vertex colour, using the same atlas coordinates."""
    index = first
    for face in b.faces[start_face:]:
        for i in face:
            normal, _, patch, uv = b.corners[index]
            b.corners[index] = (normal, colour(b.positions[i]), patch, uv)
            index += 1


STATES = ("burning", "embers", "out")
STAGES = ("marked", "stocked", "worked", "nearly_done")
POSTS = [(-0.6, -0.4, 1), (0.6, -0.4, 1), (-0.6, 0.42, 0.6), (0.6, 0.42, 0.6)]
ASH = "afa99d"


def mound(b, pos, w, d, h, tint, seed, surface="stone", rim=None):
    """A low, worn edge and a pinched earth core. Radius varies along a fixed trace."""
    count = 18 if b.close else 10 if b.mid else 7
    rng = Random(seed)
    outline = []
    for i in range(count):
        a = tau * i / count
        r = rng.uniform(0.895, 1)
        outline.append((r * w * cos(a), r * d * sin(a)))
    with b.frame(pos):
        if b.icon:
            b.plate(outline, -0.006, h, tint, 0, surface)
            return
        verts = [
            (x * s, y * s, z)
            for s, z in ((1, -0.003), (0.96, h * 0.18), (0.73, 0.65 * h), (0.49, h))
            for x, y in outline
        ]
        faces = [tuple(range(count)), tuple(range(3 * count, 4 * count))]
        for j in (0, count, 2 * count):
            for i in range(count):
                k = (i + 1) % count
                faces.append((j + i, j + k, j + k + count, j + i + count))
        first, corner = len(b.faces), len(b.corners)
        b.solid(verts, faces, tint, 0, surface)
        if rim:

            def soil(p):
                return linear(tint) if p.z - pos[2] > 0.26 * h else linear(rim)

            fade(b, first, corner, soil)


def tongue(b, base, h, w, side, tone, hot=False):
    # Vary the section and the lean independently. Only the hottest part uses the amber slip.
    x, y = base
    n = 9 if b.close else 6 if b.mid else 4
    rings = [(0, 0.68, 0), (0.32, 1, 0), (0.69, 0.49, 0.57), (1, 0.06, 1)]
    if b.close:
        rings[1:1] = [(0.18, 0.98, -0.21)]
        rings[-1:-1] = [(0.87, 0.28, 1.04)]
    verts = []
    for t, r, m in rings:
        for i in range(n):
            a = tau * i / n
            verts.append(
                (x + w * (r * cos(a) + side * m), y + w * 0.79 * r * sin(a) + 0.028 * t, 0.031 + t * h)
            )
    faces = [tuple(range(n)), tuple(range(len(verts) - n, len(verts)))]
    for j in range(len(rings) - 1):
        for i in range(n):
            a = j * n + i
            k = j * n + (i + 1) % n
            faces.append((a, k, k + n, a + n))
    first, corner = len(b.faces), len(b.corners)
    b.solid(verts, faces, tone, 0, "glass" if hot else "clay", True)
    if not hot:

        def colour(p):
            t = (p.z - 0.031) / h
            return linear("ffdd7c" if t < 0.33 else tone if t < 0.8 else "dd4118")

        fade(b, first, corner, colour)


def hearth(b, row):
    state = row["node"].removeprefix("structure_campfire_")
    live = state == "burning"
    cold = state == "out"
    # Same footprint in all three states. The ash is cold even on the night plate.
    mound(b, (0, 0, 0), 0.42, 0.39, 0.013, "927458" if live else "c29770", 503, rim="93d98a")
    mound(
        b,
        (0, 0, 0.011),
        0.31,
        0.27,
        0.014,
        "c18a52" if live else "74554a" if not cold else "968f7f",
        504,
        rim="b99b77",
    )
    mound(b, (0, 0, 0.02), 0.186, 0.174, 0.029, ASH if cold else "643627", 505)
    if not cold:
        mound(b, (0, 0, 0.033), 0.157, 0.139, 0.024, "ffae31" if live else "d34c25", 507, "clay")
    angles, reach = {
        "burning": ((18, 95, 160, 232, 305), 0.33),
        "embers": ((30, 118, 205, 290), 0.22),
        "out": ((12, 105, 190, 262), 0.2),
    }[state]
    rng = Random(501)
    for i, a in enumerate(angles):
        with b.frame(turn=radians(a + rng.uniform(-6, 6)), roll=0.13 if live else 0.09):
            inner = 0.06 if not cold else 0.08 + 0.03 * (i % 2)
            end = reach * rng.uniform(0.88, 1)
            z = 0.074 if live else 0.061
            tint = BARK if live else "3e3534" if not cold else "5a5148"
            if b.icon:
                b.plank(((inner + end) / 2, 0, z), (end - inner, 0.064, 0.058), tint)
                continue
            with b.frame((inner, 0, z), roll=pi / 2):
                l = end - inner
                b.lathe((0, 0, 0), [(0.034, 0), (0.031, l * 0.57), (0.028, l)], tint, "wood", 9)
                if live:
                    b.disc((0, 0, l - 0.004), 0.021, 0.006, BONE, 10, "wood")
                if b.close and live:
                    b.hoop((0, 0, l + 0.002), 0.015, 0.003, 0.001, PINE, 12, "wood")
            if not cold:
                b.bar(
                    (inner, 0.005, z + 0.029),
                    (inner + (end - inner) * 0.5, -0.003, z + 0.031),
                    0.012,
                    "ff8d3c",
                    0.009,
                    0.002,
                    "glass",
                )
            if b.close:
                b.bar(
                    (inner + 0.02, -0.021, z + 0.018),
                    (end - 0.011, -0.019, z + 0.019),
                    0.008,
                    "a16b48" if live else "272127",
                )
    if live:
        tongue(b, (0.004, 0.019), 0.44, 0.082, 0.52, "f58320")
        tongue(b, (-0.066, -0.019), 0.268, 0.068, -0.63, "ffab30")
        tongue(b, (0.083, -0.024), 0.285, 0.061, 0.59, "ffa324")
        tongue(b, (0, -0.077), 0.196, 0.055, 0.48, "ffe28a", True)
        if not b.icon:
            tongue(b, (-0.075, 0.063), 0.32, 0.052, 0.28, "f27020")
            tongue(b, (0.07, 0.039), 0.236, 0.052, -0.29, "fd9c24")
        if b.close:
            for x, y, lean in ((-0.137, -0.012, 0.67), (-0.068, -0.105, -0.49), (0.106, -0.07, 0.65)):
                tongue(b, (x, y), 0.119, 0.031, lean, "ffdd58", True)
    if b.icon:
        if state == "embers":
            b.disc((0, 0, 0.045), 0.078, 0.018, "ef7437", 10, "glass")
        return
    rng = Random(521)
    for i in range(15 if b.close else 7):
        a = i * 2.39
        r = rng.uniform(0.04, 0.162)
        hot = not cold and i % 3 == 0
        tone = ("ffac37", "302423", "ff7325")[i % 3] if not cold else ("ded4c2", "716860", "53473e")[i % 3]
        radius = rng.uniform(0.013, 0.026)
        with b.frame((r * cos(a), r * sin(a), 0.053), turn=a, tilt=0.25 * sin(a)):
            b.lathe(
                (0, 0, 0),
                [(radius, -0.01), (radius * 0.9, 0.005), (radius * 0.55, 0.017)],
                tone,
                "glass" if hot else "stone",
                7,
            )


def ground(b, stage):
    if stage == "built":
        mound(b, (0, 0, 0), 0.64, 0.48, 0.006, "b7ca7b", 604, rim="8ed691")
        if not b.icon:
            mound(b, (0.006, -0.014, 0.004), 0.504, 0.352, 0.005, "c7bb77", 605, rim="aece7d")
        return
    corners = [POSTS[i][:2] for i in (0, 1, 3, 2)]
    for j, (x, y) in enumerate(corners):
        dx, dy = corners[(j + 1) % 4]
        dx -= x
        dy -= y
        n = 7 if b.close else 3 if b.mid else 1
        for i in range(n):

            def point(k, n=n, x=x, y=y, dx=dx, dy=dy, j=j):
                t = 0.073 + 0.854 * k / n
                drift = 0.009 * sin(k * 4.41 + j)
                return (x + t * dx + drift * dy, y + t * dy - drift * dx, 0.003)

            b.bar(
                point(i),
                point(i + 1),
                0.009,
                "725a3f" if i % 3 else "5a432f",
                0.025 if b.close else 0.032 if b.mid else 0.042,
                0.002,
                "stone",
            )


def coil(b):
    if b.icon:
        b.hoop((-0.2, -0.24, 0.003), 0.103, 0.051, 0.044, FLAX, 14, "wood")
        return
    with b.frame((-0.2, -0.24, 0.021), turn=0.38):
        loops = 4 if b.close else 2
        n = 16 if b.close else 10
        path = []
        for j in range(loops * n + 1):
            a = j * tau / n
            r = 0.093 - 0.012 * sin(a * 0.5)
            path.append((r * cos(a), r * 0.79 * sin(a), 0.052 * j / (loops * n)))
        b.cord(path, 0.011 if b.close else 0.016, "dfc384", 8, "wood")
        b.cord([path[-1], (0.119, -0.064, 0.019), (0.178, -0.061, -0.009)], 0.01, FLAX, 6, "wood")
        for sign in (-1, 1):
            b.plank((sign * 0.092, 0, 0.017), (0.058, 0.029, 0.083), "99744b")


def woodpile(b):
    rows = [(-0.14, 0.2, 0, 4), (-0.1, 0.09, 0, -9), (-0.16, 0.14, 0.056, 16), (-0.07, 0.17, 0.057, -22)]
    for x, y, z, a in rows:
        with b.frame((x, y, 0.035 + z), turn=radians(a)):
            if b.icon:
                b.plank((0, 0, 0), (0.802, 0.07, 0.061), OAK)
                continue
            with b.frame((-0.401, 0, 0), roll=pi / 2):
                b.lathe((0, 0, 0), [(0.034, 0), (0.029, 0.44), (0.026, 0.802)], OAK, "wood", 10)
                if b.close:
                    for start in (-0.001, 0.8):
                        b.disc((0, 0, start), 0.021, 0.003, "dda669", 10, "wood")
            b.cord([(0.133, 0, 0.002), (0.21, 0.044, 0.029), (0.26, 0.05, 0.036)], 0.012, BARK, 7, "wood")


def bundles(b, count):
    heap = [(0.2, -0.12, 0, 8), (0.17, -0.24, 0, -14), (0.21, -0.17, 0.065, 30), (0.16, -0.2, 0.102, -34)]
    for i, (x, y, z, a) in enumerate(heap[:count]):
        with b.frame((x, y, z + 0.047), turn=radians(a)):
            if b.icon:
                b.plank((0, 0, 0), (0.303, 0.104, 0.086), REED[i])
                continue
            with b.frame((-0.15, 0, 0), roll=pi / 2):
                b.lathe(
                    (0, 0, 0),
                    [(0.037, 0), (0.032, 0.074), (0.057, 0.267), (0.051, 0.296)],
                    REED[i],
                    "wood",
                    11,
                )
                b.disc((0, 0, 0.061), 0.038, 0.026, BARK, 12, "wood")
            if b.close:
                for j in range(7):
                    offset = j - 3
                    b.bar(
                        (-0.071, 0, 0.018),
                        (0.155 + 0.02 * sin(3 * j), 0.021 * offset, 0.057 - 0.005 * offset**2),
                        0.011,
                        "eed28c" if j % 2 else "c79956",
                        0.016,
                        0.002,
                    )


def roof(y):
    return 0.97 - (0.4 / 0.82) * (y + 0.4)


def frame(b, tied):
    for j, (x, y, h) in enumerate(POSTS):
        if not b.icon:
            mound(b, (x, y, 0.002), 0.082, 0.074, 0.047, "826348", 604 + j)
            b.lathe((x, y, -0.012), [(0.036, 0), (0.031, 0.54 * h), (0.028, h + 0.012)], "a2704a", "wood", 11)
            b.bar((x, y, 0.81 * h), (1.085 * x, y - 0.012, 0.96 * h), 0.025, BARK)
            if b.close:
                b.disc((x, y, h - 0.001), 0.022, 0.003, BONE, 10, "wood")
        else:
            b.plank((x, y, h / 2), (0.071, 0.071, h), PINE)
        if tied and not b.icon:
            for z in (h - 0.1, h - 0.079, h - 0.058) if b.close else (h - 0.083,):
                b.hoop((x, y, z), 0.044, 0.019, 0.017 if b.close else 0.031, FLAX, 14, "wood")
    if not tied:
        return
    for start, end in ((0, 1), (2, 3), (0, 2), (1, 3)):
        x, y, h = POSTS[start]
        a, c, z = POSTS[end]
        b.cord(
            [(x, y, h - 0.044), ((x + a) / 2, (y + c) / 2, (h + z) / 2 - 0.062), (a, c, z - 0.044)],
            0.011,
            FLAX,
            8,
            "wood",
        )
    b.cord([(0, -0.4, 0.943), (0, 0.01, 0.731), (0, 0.42, 0.542)], 0.011, FLAX, 8, "wood")


def reed(b, length, width, h, tint):
    # Oval bundles with a full butt and a narrower end at the upper rope.
    n = 10 if b.close else 6
    vertices = []
    for y, spread, drop in ((0, 0.92, 0), (0.72 * length, 1, 0.003), (length, 1.08, -0.002)):
        for j in range(n):
            a = tau * j / n
            vertices.append((width * 0.55 * spread * cos(a), y, h * 0.54 + drop + h * 0.52 * spread * sin(a)))
    faces = [tuple(range(n)), tuple(range(2 * n, 3 * n))]
    for j in (0, n):
        for i in range(n):
            k = (i + 1) % n
            faces.append((j + i, j + k, j + k + n, j + i + n))
    b.solid(vertices, faces, tint, 0, "wood", True)


def thatch(b, built):
    # Four overlapped courses. Both stages use the exact same back two.
    rng = Random(640)
    for i in range(4 if built else 2):
        back = 0.49 if not i else 0.42 - 0.205 * i + 0.021
        front = 0.42 - 0.205 * (i + 1) - (0.07 if i == 3 else 0.017)
        n = 16 if b.close else 8 if b.mid else 1
        step = 1.34 / n
        for j in range(n):
            x = (j + 0.5 - n / 2) * step
            sag = -0.019 * sin(tau * j / n) ** 2 if not b.icon else 0
            rip = rng.uniform(-0.014, 0.012) if not b.icon else 0
            height = 0.067 + rng.uniform(0, 0.014)
            f = front + rip if i == 3 else front
            y = back - rip
            length = (y - f) / cos(atan(0.4 / 0.82))
            with b.frame((x, f, roof(f) + sag - 0.012), tilt=-atan(0.4 / 0.82)):
                if b.icon:
                    b.plank((0, length / 2, height * 0.48), (step, length, height), REED[i], 0.008, "wood")
                else:
                    reed(b, length, step, height, rng.choice(("e0bb72", "e3bd79", "cfa75d", "e1b769")))
                if b.close:
                    for k in (-1, 1):
                        b.plank(
                            (0.015 * k, length * 0.5, height - 0.003 + 0.004 * sin(j)),
                            (0.007, length + 0.004, 0.007),
                            "ecd598" if k > 0 else "b5844c",
                            0.003,
                        )
                    if i == (3 if built else 1):
                        b.cord(
                            [
                                (0.016, 0.065, 0.036),
                                (0, 0.008, 0.011),
                                (0.007, -0.028, -0.048 - 0.02 * sin(4 * j)),
                            ],
                            0.005,
                            "cfab61",
                            5,
                            "wood",
                        )
        if not b.icon:
            # A binding cord sits across each course.
            b.cord(
                [
                    (x, front + 0.065, roof(front + 0.065) + 0.061 - 0.013 * sin(5 * x) ** 2)
                    for x in (-0.645, -0.31, 0, 0.31, 0.645)
                ],
                0.008,
                "97693c",
                6,
                "wood",
            )


def shelter(b, row):
    stage = (
        "built"
        if row["node"] == "structure_shelter_built"
        else row["node"].removeprefix("structure_shelter_site_")
    )
    ground(b, stage)
    if stage in ("marked", "stocked"):
        for i, (x, y, _) in enumerate(POSTS):
            b.disc((x, y, 0), 0.046, 0.009, "413429", 12, "stone")
            mound(b, (x + (0.055 if x < 0 else -0.055), y + 0.04, 0), 0.05, 0.04, 0.032, "896847", 610 + i)
    if stage == "stocked":
        woodpile(b)
    if stage in ("worked", "stocked"):
        coil(b)
        bundles(b, 4)
    if stage in ("worked", "nearly_done", "built"):
        frame(b, stage != "worked")
    if stage == "nearly_done":
        bundles(b, 2)
    if stage in ("nearly_done", "built"):
        thatch(b, stage == "built")


STRUCTURES = {
    **{"structure_campfire_" + s: hearth for s in STATES},
    **{"structure_shelter_site_" + s: shelter for s in STAGES},
    "structure_shelter_built": shelter,
}
