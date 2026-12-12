"""Tide marks, bead line and the cracked clinker boat at the three original VIS-10 anchors."""

from itertools import pairwise
from math import cos, pi, sin, tau

from kit import BARK, BONE, BRASS, FLAX, HONEY, IRON, OAK, PINE, STONES, TEAL
from pitches import copper_cap

CHALK = "fae8c8"
CORAL = "c6553c"
BRINE = "34716e"


def stanchion(b):
    b.lathe(
        (0, 0, 0),
        [(0.038, 0), (0.038, 0.055), (0.023, 0.068), (0.021, 0.317), (0.03, 0.328), (0.03, 0.357)],
        CHALK,
        "metal",
        10,
    )
    if b.close:
        b.disc((0, 0, 0.267), 0.029, 0.026, BRASS, 8)


def beacon(b, row):
    seg = 20 if b.icon else 40 if b.mid else 64
    # Two warm painted bands. Narrow rolled joints keep the shaft from reading as plastic.
    rings = [
        (0.835, 0, "ab927b"),
        (0.785, 0.443, CORAL),
        (0.742, 0.972, CHALK),
        (0.656, 1.758, CORAL),
        (0.599, 2.228, CHALK),
        (0.544, 2.563, IRON),
    ]
    for (r, z, tone), (r1, z1, _) in pairwise(rings):
        section = [(r, z), (r1, z1)]
        if not b.icon:
            section = [(r - 0.008, z), (r + 0.003, z + 0.013), (r1 + 0.003, z1 - 0.013), (r1 - 0.006, z1)]
        b.lathe((0, 0, 0), section, tone, "stone" if z == 0 else "clay", seg)
    if not b.icon:
        for j in range(3 if b.close else 1):
            n = 18 if b.close else 14
            for i in range(n):
                with b.frame(turn=(i + 0.5 * (j % 2)) * tau / n):
                    h = 0.149 if b.close else 0.432
                    b.box(
                        (0, -0.842 + 0.018 * j, h * (j + 0.5)),
                        (1.676 * sin(pi / n) - 0.012, 0.118, h - 0.005),
                        b.rng.choice(STONES),
                        0.011,
                        "stone",
                    )
        b.disc((0, 0, 0.432), 0.855, 0.061, "d2b18b", seg, "stone")
        for i in range(3):
            with b.frame(turn=(0, pi / 2, -pi / 2)[i]), b.frame((0, -0.607, 1.964), tilt=pi / 2):
                b.disc((0, 0, -0.024), 0.153, 0.061, IRON)
                b.disc((0, 0, 0.035), 0.111, 0.035, HONEY, 16, "glass")
                b.hoop((0, 0, 0.057), 0.136, 0.038, 0.036, BRASS, 20)
                if b.close:
                    b.plank((0, 0, 0.086), (0.019, 0.21, 0.028), IRON, 0.004)
    # The sea-green door remains on the 0.90 line. The lintel carries the same gold keystone.
    b.box((0, -0.79, 0.59), (0.804, 0.24, 1.18), IRON, 0.01, "wood")
    b.plank((0, -0.91, 0.565), (0.643, 0.052, 1.114), BRINE, 0.007, "boards")
    for side in (-1, 1):
        b.box((0.411 * side, -0.732, 0.566), (0.163, 0.399, 1.132), CHALK, 0.014, "stone")
        if not b.icon:
            b.plank((side * 0.309, -0.95, 0.565), (0.055, 0.03, 1.13), TEAL)
            for h in (0.219, 0.876):
                b.plank((side * 0.162, -0.95, h), (0.273, 0.029, 0.052), IRON)
            b.button((side * 0.08, -0.947, 0.536), 0.034)
            b.box((0.411 * side, -0.739, 0.071), (0.197, 0.427, 0.142), "c19770", 0.012, "stone")
    if b.icon:
        b.box((0, -0.726, 1.178), (0.975, 0.439, 0.165), CHALK)
    else:
        outline = [(0.406 * cos(pi * i / 20), 1.101 + 0.261 * sin(pi * i / 20)) for i in range(21)]
        b.panel(outline + [(0, 1.06)], -0.758, 0.328, BRINE, 0.006, "boards")
        for i in range(9):
            outline = []
            for r, js in ((0.498, (0.009, 0.5, 0.991)), (0.334, (0.991, 0.5, 0.009))):
                for j in js:
                    angle = pi * (i + j) / 9
                    outline.append((r * cos(angle), 1.117 + 0.723 * r * sin(angle)))
            b.panel(outline, -0.747, 0.424, CHALK if i != 4 else BRASS, 0.007, "stone")
        with b.frame((0, -0.944, 1.153), tilt=pi / 2):
            b.disc((0, 0, 0), 0.102, 0.017, BRASS)
            b.disc((0, 0, 0.013), 0.066, 0.021, HONEY, 12, "glass")
    # An underslung gallery, open rail, eight full-height lantern lights and a folded cap.
    gallery = (
        [(0.537, 0), (0.887, 0.153), (0.887, 0.213)]
        if b.icon
        else [(0.528, 0), (0.657, 0.026), (0.727, 0.114), (0.888, 0.146), (0.89, 0.207), (0.86, 0.226)]
    )
    b.lathe((0, 0, 2.554), gallery, IRON, "metal", seg)
    b.lathe((0, 0, 2.768), [(0.456, 0), (0.47, 0.755)], "ffd784", "glass", 16)
    if not b.icon:
        b.disc((0, 0, 2.749), 0.863, 0.032, PINE, seg, "wood")
        b.hoop((0, 0, 2.714), 0.906, 0.044, 0.033, TEAL, seg)
        for i in range(16):
            with b.frame(turn=i * tau / 16), b.frame((0, -0.816, 2.775)):
                b.link("gallery_post", stanchion)
        for z, r, width, tone in ((2.935, 0.816, 0.016, BRASS), (3.13, 0.816, 0.036, BRINE)):
            b.hoop((0, 0, z), r + width, width * 2, width * 1.571, tone, 48)
        for i in range(8):
            with b.frame(turn=(i + 0.5) * tau / 8):
                b.plank((0, -0.459, 3.14), (0.062, 0.084, 0.724), IRON, 0.007, "metal")
                if b.close:
                    b.plank((0, -0.508, 3.148), (0.018, 0.021, 0.659), BRASS, 0.004, "metal")
                    b.bar((0, -0.53, 2.375), (0, -0.802, 2.707), 0.063, BRINE, 0.074)
        for z, r, h, tone in (
            (2.778, 0.493, 0.093, IRON),
            (2.864, 0.501, 0.035, BRASS),
            (3.454, 0.505, 0.036, BRASS),
            (3.48, 0.529, 0.046, IRON),
        ):
            b.disc((0, 0, z), r, h, tone, 24)
        if b.close:
            b.hoop((0, 0, 3.221), 0.473, 0.021, 0.023, BRASS, 32)
    with b.frame((0, 0, 3.52)):
        copper_cap(b)


def float_line(b, point):
    for i in range(5):
        with b.frame(point((i - 2) * 0.276), roll=0.195 * (2 - i)):
            tone = CORAL if i % 2 == 0 else BONE
            if b.icon:
                b.box((0, 0, 0), (0.145, 0.121, 0.143), tone)
            else:
                b.lathe(
                    (0, 0, 0),
                    [(0.032, -0.093), (0.065, -0.054), (0.071, 0.025), (0.056, 0.066), (0.031, 0.079)],
                    tone,
                    "clay",
                    12,
                )
                if b.close:
                    b.hoop((0, 0, -0.008), 0.073, 0.013, 0.027, BONE if i % 2 == 0 else TEAL, 16)
                    b.disc((0, 0, 0.069), 0.023, 0.032, BARK, 8, "wood")


def rack(b, row):
    for x in (-0.826, 0.826):
        for side in (-1, 1):
            with b.frame((x, side * 0.16, 0.675), tilt=side * 0.275):
                b.plank((0, 0, 0), (0.111, 0.103, 1.37), "94613e")
        for sign in (-1, 1):
            b.plank((x, 0.335 * sign, 0.023), (0.117, 0.121, 0.046), IRON)
        if not b.icon:
            b.bar((x, -0.271, 0.208), (x, 0.261, 0.208), 0.067, OAK)

            for z in (1.12, 1.163, 1.199):
                b.hoop((x, 0, z), 0.15, 0.027, 0.032, FLAX, 16, "wood")
    b.plank((0, 0, 1.216), (1.983, 0.128, 0.132), "cb9a68", 0.013)

    def knot(u, v):
        return (
            0.77 * u * (1 - 0.163 * v),
            -0.087 - v * (0.118 + 0.046 * sin(u * 5)),
            1.224 - 0.835 * v - (1 - u * u) * (0.09 + 0.149 * v) + 0.033 * u,
        )

    if b.icon:
        for i in (-1, 1):
            b.bar(knot(i, 0), knot(0, 1), 0.13, TEAL, 0.034)
            b.bar(knot(i, 1), knot(0, 1), 0.082, BRINE, 0.034)
    else:
        n = 16 if b.close else 10
        height = 10 if b.close else 6
        for sign in (-1, 1):
            for start in range(-height, n, 2):
                line = [
                    knot(sign * ((start + j) * 2 / n - 1), j / height)
                    for j in range(height + 1)
                    if 0 <= start + j <= n
                ]
                if len(line) > 1:
                    b.cord(line, 0.009 if b.close else 0.014, TEAL if sign > 0 else "35655e", 5)
        for u in (-1, 1):
            b.cord([knot(u, i / 5) for i in range(6)], 0.019, FLAX)
            b.cord([(0.826 * u, 0, 1.206), knot(u, 0)], 0.022, FLAX)
        for v in (0, 1):
            b.cord([knot(i / 6, v) for i in range(-6, 7)], 0.02, BRINE if v else FLAX)
        for j in range(-3, 4):
            b.bead(knot(j / 3, 1), 0.041, IRON, 8)
        if b.close:
            for i in range(-5, 6):
                x = 0.137 * i
                b.cord(
                    [(x, 0.071, 1.097), (x, 0.082, 1.281), (x, -0.071, 1.3), knot(x / 0.77, 0)],
                    0.009,
                    FLAX,
                    5,
                )
    float_line(b, lambda x: knot(x / 0.77, 0))


def hull(b, row):
    # Refit the VIS-10 design at its original stations, with individually laid strakes.
    stations = [
        (-0.91, 0.15, 0.422, 0.135),
        (-0.828, 0.273, 0.395, 0.065),
        (-0.59, 0.375, 0.358, 0.016),
        (-0.32, 0.428, 0.331, 0),
        (0, 0.444, 0.32, 0),
        (0.326, 0.402, 0.344, 0),
        (0.629, 0.287, 0.414, 0.067),
        (0.802, 0.175, 0.487, 0.158),
        (0.952, 0.037, 0.565, 0.29),
    ]
    if b.icon:
        stations = stations[::2]

    def at(i, v, sign, inset=0):
        x, w, z, base = stations[i]
        broken = 0.119 * max(0, (v - 0.6) / 0.4) if x == -0.32 and sign < 0 else 0
        return (x, sign * (w * (0.235 + 0.765 * sin(v * 1.45)) - inset), base + v * (z - base) - broken)

    for sign in (-1, 1):
        n = 1 if b.icon else 4
        for j in range(n):
            # The near rail has a missing section, while all the low planks still run through.
            vs, fs = [], []
            for i in range(len(stations)):
                a = at(i, j / n, sign)
                c = at(i, (j + 1) / n, sign)
                vs.extend([a, c, at(i, (j + 1) / n, sign, 0.025), at(i, j / n, sign, 0.025)])
                if i:
                    for k in range(4):
                        p = i * 4 + k
                        q = i * 4 + (k + 1) % 4
                        fs.append((p - 4, q - 4, q, p))
            fs.extend([(0, 1, 2, 3), tuple(range(len(vs) - 4, len(vs)))])
            b.solid(vs, fs, ("436878", "387586", "4d8491", BONE)[j], 0, "wood")
        top = [at(i, 1, sign, 0.009) for i in range(len(stations))]
        if sign < 0 and not b.icon:
            b.cord(top[:3], 0.033, "995137", 8, "wood")
            b.cord(top[4:], 0.033, "995137", 8, "wood")
        else:
            b.cord(top, 0.034, "995137", 8, "wood")
    # The keel follows the live width at every station, including the raised ends.
    for j in range(1, len(stations)):
        x0, w0, _, z0 = stations[j - 1]
        x1, w1, _, z1 = stations[j]
        vs = [
            (x, side * 0.25 * w, h + delta)
            for x, w, h in ((x0, w0, z0), (x1, w1, z1))
            for delta in (0, 0.061)
            for side in (-1, 1)
        ]
        fs = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
        b.solid(vs, fs, "94633f", 0, "wood")
    if not b.icon:
        for j in range(1, len(stations)):
            for s in (-1, 1):
                pts = [at(i, v, s, k) for i in (j - 1, j) for v in (0.053, 0.867) for k in (0.023, 0.036)]
                b.solid(pts, fs, "b18454", 0, "wood")
        for j in (-1, 1):
            b.bar((j * 0.764, 0, 0.168 if j == 1 else 0.133), (j * 0.493, 0, 0.092), 0.055, OAK, 0.196)
    if not b.icon:
        for i in (1, 2, 3, 5, 6, 7):
            x, _, _, z = stations[i]
            b.cord(
                [at(i, v, -1, 0.038) for v in ((0.51, 0.2) if i == 3 else (0.962, 0.57, 0.21))]
                + [(x, 0, z + 0.049)]
                + [at(i, v, 1, 0.038) for v in (0.21, 0.57, 0.962)],
                0.022,
                "d0975d",
                7,
                "wood",
            )
        for i in range(5):
            b.plank(
                ((i - 2) * 0.158, 0, 0.087),
                (0.151, 0.396, 0.052),
                b.rng.choice(("bd8758", "d09a64", "b47e4e")),
            )
            if b.close:
                b.disc(((i - 2) * 0.158, 0.153, 0.112), 0.009, 0.006, BRASS, 8)
        b.plank((-0.49, 0, 0.281), (0.165, 0.738, 0.053), "c7975f")
        b.plank((-0.866, 0, 0.286), (0.095, 0.322, 0.235), OAK)
        for x in (0.855, 0.898):
            b.cord(
                [(x, -0.112, 0.406), (x, -0.094, 0.546), (x, 0.095, 0.554), (x, 0.113, 0.426)], 0.014, FLAX
            )
        if b.close:
            b.cord(
                [
                    (
                        -0.492 + (0.028 + i * 0.0017) * cos(i * 0.65),
                        0.057 + (0.031 + i * 0.0017) * sin(i * 0.65),
                        0.318 + i * 0.00046,
                    )
                    for i in range(24)
                ],
                0.013,
                FLAX,
                5,
            )
            for s in (-1, 1):
                b.disc((-0.495, s * 0.301, 0.306), 0.017, 0.012, BRASS, 8)
