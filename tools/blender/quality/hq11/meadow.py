"""Curled fronds, grain, rushes and wildflowers in the island's eleven patch shapes."""

from math import cos, sin, tau

from envelope import planted
from leaf import almond, cloud
from shapes11 import grade, loft, mix

GRASS = {"a": ("507843", "aec868"), "b": ("587c43", "ccd376"), "c": ("416b4e", "9ac279")}
SEDGE = ("61834b", "bacc7c")
GOLD = ("8f7340", "f4d287")
SEA = (("155353", "5eb493"), ("195958", "59af7f"), ("20575e", "69bb9b"))
PETALS = {
    "a": ("ffedc6", "fff1db", "facf63"),
    "b": ("fcc559", "f3d77b", "fff0cc"),
    "c": ("e491a3", "f2b6b0", "ffefd3"),
}


def blade(b, x, y, z, w, h, angle, bend, wind, tones):
    c, s = cos(angle), sin(angle)
    first, k = len(b.faces), len(b.corners)
    rows = []
    profile = (
        [(0, 1), (1, 0.35)]
        if b.icon
        else (
            [(0, 0.55), (0.63, 1), (1, 0.15)]
            if b.mid
            else [(0, 0.48), (0.33, 0.94), (0.65, 1), (0.88, 0.641), (1, 0.077)]
        )
    )
    section = (
        ((-1, -0.17), (0, 0.46), (1, -0.17), (0, -0.18)) if b.close else ((-1, -0.22), (0, 0.36), (1, -0.19))
    )
    for t, r in profile:
        dx = (bend * c + wind) * t * t
        dy = bend * s * t * t
        ring = []
        for u, v in section:
            ring.append(
                (
                    x + dx + w * r * (v * c - u * s),
                    y + dy + w * r * (v * s + u * c),
                    z + h * t * (1 + 0.397 * (1 - t)),
                )
            )
        rows.append(ring)
    loft(b, rows, tones[0], "clay", False)
    grade(b, first, k, lambda p: mix(*tones, (p.z - z) / h))


def ear(b, x, y, h, a, rush, beach):
    tip = (x + 0.065 * cos(a) + (0.109 if beach else 0), y + 0.051 * sin(a), h)
    mid = (x + (tip[0] - x) * 0.33, y + (tip[1] - y) * 0.34, h * 0.51)
    foot = 0 if beach else -0.011
    stem = [(x, y, foot), mid, tip] if b.close else [(x, y, foot), tip]
    # Horizontal profiles keep all beach culms at the sand plane.
    n = 5 if b.close else 3
    loft(
        b,
        [
            [(u + 0.011 * cos(tau * i / n), v + 0.011 * sin(tau * i / n), z) for i in range(n)]
            for u, v, z in stem
        ],
        "a4b467" if rush else "c3ae64",
        "wood",
        True,
    )
    colour = ("6c4432", "a95f35") if rush else ("bc894e", "fff1b4")
    size = 0.025 if rush else 0.031
    cloud(b, tip, (size, size, 0.078), colour, 6 if b.close else 4, a, False)
    if b.close and rush:
        b.disc((tip[0], tip[1], h + 0.05), 0.004, 0.063, "684930", 5, "wood")
    if b.close and not rush:
        for i in range(5):
            d = a + 2.4 * i
            u, v = tip[:2]
            almond(
                b,
                (u, v, h - 0.057 + 0.018 * i),
                (u + 0.044 * cos(d) + 0.035 * beach, v + 0.044 * sin(d), h + 0.018 + 0.016 * i),
                0.014,
                "ffe3a1",
                (cos(d), sin(d), 0),
            )


@planted
def meadow(b, row):
    v = row["variant"]
    rush = row["kind"] == "reeds"
    beach = row["kind"] == "marram"
    wheat = v == "b" and not rush
    n = 4 if b.icon else (7 if b.mid else 13)
    phase = b.rng.uniform(0, 2.1)
    for i in range(n):
        a = phase + i * 2.399
        r = 0.04 + 0.118 * ((i * 4 + 1) % 7) / 6
        if rush:
            r *= 0.81
        height = b.rng.uniform(0.307, 0.434) * (1 - 0.28 * r / 0.16)
        tones = SEDGE if rush else GRASS[v]
        if beach and i % 3:
            tones = GOLD
        width = 0.089 if b.icon else 0.028 if rush else 0.044
        blade(
            b,
            r * cos(a) - 0.062 * beach,
            r * sin(a),
            0 if beach else -0.018,
            width,
            height,
            a + 0.32 * sin(3 * a),
            (0.112 if rush else 0.173) * (0.813 - 0.18 * sin(i)),
            0.132 if beach else 0.018,
            tones,
        )
    if b.icon:
        return
    if rush or beach or wheat:
        count = (5 if rush else 3) if b.close else (3 if rush else 2)
        for j in range(count):
            a = phase + tau * j / count
            ear(
                b,
                0.123 * cos(a) - 0.062 * beach,
                0.106 * sin(a),
                0.507 + 0.062 * cos(a * 2.3),
                a,
                rush,
                beach,
            )


def blossom(b, x, y, h, a, tone, i):
    w = 0.047 + 0.008 * sin(i * 2.6)
    if b.icon:
        # Four pale folded diamonds with a tapered green base.
        first, k = len(b.faces), len(b.corners)
        b.solid(
            [(x, y, -0.012), (x, y, h + 0.03), (x - w, y, h), (x, y + w, h), (x + w, y, h), (x, y - w, h)],
            [(p, 2 + j, 2 + (j + 1) % 4) for j in range(4) for p in (0, 1)],
            tone,
        )
        grade(b, first, k, lambda p: mix("638853", tone, p.z / h))
        return
    stem = (x - 0.029 * cos(a), y - 0.036 * sin(a), -0.014)
    b.cord([stem, (x, y, h)], 0.008, "719151", 5)
    if b.close:
        for j in range(6):
            t = a + tau * j / 6
            u, v = cos(t), sin(t)
            almond(b, (x, y, h), (x + w * u, y + w * v, h + 0.013 + 0.011 * sin(a + t)), w * 0.327, tone)
        almond(
            b,
            (x - 0.017 * cos(a), y - 0.018 * sin(a), h * 0.41),
            (x + 0.073 * cos(a), y + 0.073 * sin(a), h * 0.686),
            0.018,
            "98ae53",
        )
    else:
        cloud(b, (x, y, h), (w, w, 0.017), (tone, tone), 5, a, False)
    heart = "b5703e" if tone.startswith("fc") else "d99a31"
    if b.close:
        cloud(b, (x, y, h + 0.011), (0.016, 0.016, 0.017), (heart, "f8c057"), 5, a, False)
    elif i < 3:
        b.solid(
            [
                (x - 0.018, y - 0.013, h + 0.014),
                (x + 0.019, y - 0.011, h + 0.015),
                (x, y + 0.017, h + 0.015),
                (x, y, h + 0.036),
            ],
            [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)],
            heart,
        )


@planted
def wildflowers(b, row):
    v = row["variant"]
    phase = b.rng.uniform(0, 2)
    for i in range(5 if b.icon else 6 if b.mid else 8):
        a = phase + 2.399 * i
        r = (0.044, 0.217, 0.241, 0.186, 0.257, 0.212, 0.142, 0.131)[i]
        x, y = r * cos(a), r * sin(a)
        h = 0.144 + 0.031 * sin(2 * a + i)
        blossom(b, x, y, h, a, PETALS[v][i % 3], i)
        if b.close or (b.mid and i % 2 == 0):
            blade(b, x, y, -0.012, 0.021, 0.128, a, 0.089, 0.019, SEDGE)


@planted
def kelp(b, row):
    for i in range(5 if b.icon else 7 if b.mid else 10):
        inner = i >= 5
        a = tau * i / 5 + (0.473 if inner else 0)
        reach = (0.174 if inner else 0.421) + 0.027 * sin(3 * a)
        h = (0.54 if inner else 0.304) + 0.073 * cos(a * 3)
        if b.icon:
            blade(b, 0, 0, 0, 0.116, h, a, reach, 0, SEA[i % 3])
            continue
        n = 10 if b.close else 5
        profile = (
            (
                (-1, 0.0),
                (-0.54, 0.15),
                (0, 0.39),
                (0.49, 0.15),
                (1, 0),
                (0.54, -0.11),
                (0, -0.19),
                (-0.54, -0.11),
            )
            if b.close
            else ((-1, 0), (0, 0.38), (1, 0), (0, -0.16))
        )
        first, k = len(b.faces), len(b.corners)
        rings = []
        for j in range(n):
            t = j / (n - 1)
            r = reach * (0.079 + 0.921 * t**1.57)
            d = a + 0.562 * t + 0.103 * sin(5 * t)
            width = (0.088 if inner else 0.113) * (0.169 + 0.137 * t + 0.818 * sin(3.022 * t))
            x, y = r * cos(d), r * sin(d)
            z = h * sin(t * 1.947)
            ring = []
            for u, v in profile:
                curl = v + 0.215 * u * sin(i + 6.23 * t) * t
                f = cos(t * 1.80) * width * curl
                ring.append(
                    (
                        x - sin(d) * width * u + cos(d) * f,
                        y + cos(d) * width * u + sin(d) * f,
                        z - width * curl * sin(t * 1.8),
                    )
                )
            rings.append(ring)
        loft(b, rings, SEA[i % 3][0], "stone", True)
        grade(b, first, k, lambda p, palette=SEA[i % 3], height=h: mix(*palette, 0.057 + 0.96 * p.z / height))


FIELD = {
    **{kind + "_" + v: meadow for kind in ("reeds", "tallgrass") for v in "abc"},
    **{"flowers_" + v: wildflowers for v in "abc"},
    "marram_a": meadow,
    "kelp_a": kelp,
}
