"""Street joints from the original town kit. Stock is centred on an edge or at its end."""

from math import radians, sin

from kit import BRASS, IRON, OAK, PEWTER, PINE, STONES, TEAL

PALES = ("a58668", "c49b70", "ab8260", "b29371", "b58b65")


def post(b, x, high):
    b.plank((x, 0, (high - 0.035) / 2), (0.081, 0.081, high - 0.035), OAK)
    if b.icon:
        return
    b.plank((x, 0, high - 0.046), (0.084, 0.084, 0.071), TEAL)
    b.plank((x, 0, high - 0.008), (0.076, 0.076, 0.016), PINE, 0.003)
    if b.close:
        b.plank((x, 0, 0.066), (0.084, 0.084, 0.088), PEWTER, 0.003, "metal")
        b.disc((x, 0, high), 0.013, 0.003, BRASS, 8)


def boards(b, gate):
    length = 0.86 if gate else 1
    z0, z1 = (0.17, 0.47) if gate else (0.19, 0.45)
    if b.icon:
        b.plank((length / 2, 0, 0.289), (length, 0.037, 0.502), "aa835e")
        return
    for z in (z0, z1):
        b.plank((length / 2, 0.012, z), (length, 0.029, 0.07), OAK)
    if gate:
        b.bar((0.03, 0.011, 0.2), (0.83, 0.011, 0.44), 0.056, PINE, 0.026)
    for j in range(5):
        x = (0.07 if gate else 0.14) + 0.18 * j
        h = 0.57 + 0.05 * sin(2.7 * j + (2 if gate else 0))
        with b.frame((x, -0.016, 0)):
            b.panel(
                [
                    (-0.047, 0.035),
                    (0.047, 0.035),
                    (0.047, h - 0.032),
                    (0.018, h),
                    (-0.018, h),
                    (-0.047, h - 0.032),
                ],
                0,
                0.024,
                PALES[j],
                0.004,
                "wood",
            )
            if b.close:
                for z in (z0, z1):
                    b.button((0, -0.013, z), 0.008, IRON)
                if j in (0, 4):
                    b.plank((0, -0.013, h - 0.092), (0.092, 0.004, 0.016), TEAL, 0.001)
    if gate:
        for z in (z0, z1):
            b.plank((0.06, -0.034, z), (0.19, 0.013, 0.035), IRON, 0.002, "metal")
            if b.close:
                b.disc((-0.018, -0.035, z - 0.037), 0.014, 0.074, "987957", 10)
        if b.close:
            b.button((0.793, -0.029, 0.412), 0.026, BRASS)


def fence(b, row):
    gate = row["node"] == "fence_gate"
    end = row["node"] == "fence_post"
    post(b, 0 if end else -0.5, 0.76 if gate else 0.68)
    if end:
        return
    with b.frame((-0.45, 0, 0.02) if gate else (-0.5, 0, 0), turn=radians(-20) if gate else 0):
        boards(b, gate)


def wall(b, row):
    if row["node"] == "wall_low_pier":
        if b.icon:
            b.box((0, 0, 0.28), (0.34, 0.34, 0.56), STONES[1], 0, "stone")
            return
        b.box((0, 0, 0.239), (0.27, 0.27, 0.478), "927e69", 0, "stone")
        for i in range(3):
            b.box((0, 0, 0.08 + i * 0.16), (0.30, 0.30, 0.153), STONES[2 + i], 0.009, "stone")
        b.box((0, 0, 0.515), (0.37, 0.37, 0.09), STONES[3], 0.009, "stone")
        return
    if b.icon:
        b.box((0, 0, 0.23), (1, 0.24, 0.46), "b49e88", 0, "stone")
        return
    b.box((0, 0, 0.189), (1, 0.182, 0.378), "91735e", 0, "stone")
    for j in range(2):
        n = 3 + j
        for i in range(n):
            with b.frame(((i + 0.5) / n - 0.5, 0, 0.09375 + j * 0.1875)):
                b.box((0, 0, 0), (1 / n - 0.008, 0.216, 0.18), STONES[(i + 3 * j) % 5], 0.009, "stone")
                # Pinches of mortar and moss sit below the coping, clear of both joints.
                if b.close and (i + j) % 2:
                    b.box((-0.033, -0.109, -0.075), (0.08, 0.009, 0.022), "818356", 0.004, "stone")
    for j in range(3):
        b.box(((j - 1) / 3, 0, 0.413), (1 / 3 - 0.012, 0.27, 0.114), STONES[(j + 2) % 5], 0.009, "stone")


BOUNDARY = {"fence": fence, "fence_gate": fence, "fence_post": fence, "wall_low": wall, "wall_low_pier": wall}
