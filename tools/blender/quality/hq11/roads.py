"""Hand-set paving and earth with a continuous pair of wheel ruts. Tile axes follow town/street.py."""

from math import cos, pi, sin

from shapes11 import grade, mix, scale, stone

COBBLE = ("dbceba", "d3c2a9", "c2b39e", "cbbba4", "d6c9b7", "cbc3b6")
KIND = ("paved", "dirt")


def flag(b, tint):
    # Unit footprint. The same stone at its own scale can stand in an existing Cove impression.
    outline = [
        (-0.49, -0.359),
        (-0.385, -0.495),
        (0.387, -0.478),
        (0.487, -0.32),
        (0.488, 0.36),
        (0.376, 0.477),
        (-0.35, 0.487),
        (-0.484, 0.364),
    ]
    if b.close:
        outline[2:2] = [(0.112, -0.486), (0.181, -0.399), (0.215, -0.482)]
    b.plate(outline, 0.008, 0.026, tint, 0.002, "stone")


def sett(b):
    flag(b, COBBLE[2])


def paved(b):
    if b.icon:
        b.box((0, 0, 0.014), (1, 1, 0.024), "c5b8a8", 0, "stone")
        return
    b.box((0, 0, 0.008), (1, 1, 0.012), "8e806d", 0, "stone")
    # Staggered heads. Edges run up to the next tile with half a joint to spare.
    for j in range(5):
        y = (j - 2) * 0.2
        x0 = -0.5
        for i in range(4 + j % 2):
            width = 0.125 if j % 2 and i in (0, 4) else 0.25
            with b.frame((x0 + width * 0.5, y, 0)):
                if i == 1 or i == 3 and j % 2:
                    scale(b, width, 0.2, 1)
                    b.link("beach_sett", sett)
                else:
                    # Bake unshared stones in tile space to retain chips and varied colours.
                    outline = [
                        (-0.49, -0.349),
                        (-0.386, -0.483),
                        (0.384, -0.483),
                        (0.49, -0.341),
                        (0.49, 0.31),
                        (0.35, 0.479),
                        (-0.38, 0.485),
                        (-0.488, 0.358),
                    ]
                    b.plate(
                        [(x * width, v * 0.2) for x, v in outline],
                        0.008,
                        0.026,
                        COBBLE[(i + j * 2) % 6],
                        0.002,
                        "stone",
                    )
            x0 += width


def kerb(b, corner):
    if corner:
        b.plate(
            [(-0.12, 0), (-0.12, -0.075), (-0.076, -0.12), (0, -0.12), (0, 0)],
            0,
            0.055,
            COBBLE[1],
            0.006,
            "stone",
        )
    elif b.icon:
        b.box((0, -0.06, 0.0275), (1, 0.12, 0.055), COBBLE[4], 0, "stone")
    else:
        for j in range(3):
            b.box(((j - 1) / 3, -0.06, 0.0275), (1 / 3 - 0.012, 0.12, 0.055), COBBLE[j + 1], 0.006, "stone")


def sheet(b, points, faces, edge):
    first, corner = len(b.faces), len(b.corners)
    b.solid(points, faces, "d6ac72", 0, "stone", True)

    # Drier clay on the shoulders and crushed darker earth inside each wheel mark.
    def clay(p):
        if edge:
            return mix("d2ad71", "abd87c", (0.012 - p.z) / 0.018)
        return mix("907351", "d8b47e", (p.z - 0.004) / 0.008)

    grade(b, first, corner, clay)


def grid(nx, ny):
    for i in range(nx - 1):
        for j in range(ny - 1):
            k = i * ny + j
            yield k, k + ny, k + ny + 1, k + 1


def dirt(b):
    lines = 9 if b.close else 5 if b.mid else 2
    ys = (
        [-0.5, -0.295, -0.22, -1 / 6, -0.113, 0, 0.113, 1 / 6, 0.22, 0.295, 0.5]
        if b.close
        else [-0.5, -1 / 6, 0, 1 / 6, 0.5]
    )
    if b.icon:
        b.box((0, 0, 0.007), (1, 1, 0.01), "ceab70", 0, "stone")
        return
    points = []
    for i in range(lines):
        x = i / (lines - 1) - 0.5
        for j, y in enumerate(ys):
            depth = max(0, 1 - abs(abs(y) - 1 / 6) * 13)
            variation = (
                0 if i in (0, lines - 1) or j in (0, len(ys) - 1) or depth == 1 else 0.0014 * sin(i * 7.3 + j)
            )
            points.append((x, y, 0.012 - 0.008 * depth + variation))
    sheet(b, points, list(grid(lines, len(ys))), False)
    if b.close:
        for i in range(9):
            x = b.rng.uniform(-0.421, 0.421)
            y = b.rng.choice((-0.36, 0, 0.36)) + b.rng.uniform(-0.039, 0.039)
            stone(b, (x, y, 0.011), 0.024, 0.016, [(1, -0.004), (0.6, 0.006)], COBBLE[(i + 1) % 6], 5, i)


def fringe(b, corner):
    n = 7 if b.close else 4 if b.mid else 2
    if corner:
        # A single vertex at the turn avoids a degenerate inner row.
        vs = [(0, 0, 0.012)]
        for j in range(n + 1):
            a = pi + j * pi / (2 * n)
            vs.append((0.19 * cos(a), 0.19 * sin(a), -0.006))
        sheet(b, vs, [(0, 1 + i, 2 + i) for i in range(n)], True)
    else:
        points = []
        for j in range(n + 1):
            x = 0.5 - j / n
            d = 0.19 if j in (0, n) else 0.176 + 0.031 * sin(3.81 * j)
            points.extend(((x, 0, 0.012), (x, -d * 0.49, 0.005), (x, -d, -0.006)))
        sheet(b, points, list(grid(n + 1, 3)), True)
    if b.close:
        for j in range(3 if corner else 9):
            if corner:
                x, y = -0.087 * cos((j + 0.5) * pi / 6), -0.087 * sin((j + 0.5) * pi / 6)
            else:
                x, y = 0.429 - j * 0.108, -0.09 + 0.018 * sin(4 * j)
            stone(b, (x, y, 0.006), 0.013, 0.008, [(1, -0.003), (0.7, 0.006)], COBBLE[j % 6], 5, j)


def road(b, row):
    parts = row["node"].split("_")
    if len(parts) == 2:
        (dirt if parts[1] == "dirt" else paved)(b)
    else:
        (fringe if parts[1] == "dirt" else kerb)(b, parts[2] == "corner")


ROADS = {f"road_{kind}{part}": road for kind in KIND for part in ("", "_edge", "_corner")}
