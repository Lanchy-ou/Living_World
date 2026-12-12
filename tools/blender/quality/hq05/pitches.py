"""Gabled, hipped, lean-to, thatched and standing-seam copper roofs."""

from math import atan, cos, pi, sin, sqrt, tau

from kit import BARK, BONE, BRASS, FIRED, IRON, OAK, RED, REED, TEAL, roof

PITCH = pi / 4


def edge_brace(b):
    """Carved end repeated along several cornices. Pivot at the bottom of the knee."""
    b.plank((0, 0.034, 0.16), (0.084, 0.088, 0.32))
    b.plank((0, -0.051, 0.307), (0.115, 0.26, 0.07), "a36641")
    b.bar((0, 0.042, 0.054), (0, -0.156, 0.274), 0.057, "a06c45")
    if b.close:
        b.button((0, -0.182, 0.307), 0.018)


def ridge(b, span, seat, straw):
    tone = "a67643" if straw else RED
    if b.icon:
        b.box((0, 0, seat + 0.08), (span + 0.065, 0.24, 0.19), tone)
        return
    # The collars always straddle a change of cap. Fold the thatch over a larger crown.
    r = 0.172 if straw else 0.132
    n = 8 if b.close else 4
    count = max(1, round(span / (0.46 if straw else 0.355)))
    gap = span / count
    arc = [(r * cos(pi * i / n), r * sin(pi * i / n)) for i in range(n + 1)] + [(-r, -0.061), (r, -0.061)]
    with b.frame((0, 0, seat + 0.061), turn=pi / 2):
        for i in range(count):
            y = (i - (count - 1) / 2) * gap
            b.panel(
                arc,
                y,
                gap - 0.004,
                tone if i % 2 else ("b88b4e" if straw else "c6694a"),
                0.004,
                "wood" if straw else "clay",
            )
            b.panel(
                [(x * 1.075, z * 1.1) for x, z in arc],
                y - gap * 0.46,
                0.039,
                OAK if straw else "e29869",
                0.003,
            )
        if straw:
            for k in range(count):
                y = (k - (count - 1) / 2) * gap
                for sign in (-1, 1):
                    x0 = sign * 0.168
                    b.bar((x0, y - gap * 0.47, 0.067), (0, y + 0.029, 0.179), 0.027, "d1a363", 0.031, 0)
                    b.bar((0, y + 0.029, 0.179), (x0, y + gap * 0.47, 0.067), 0.027, "d1a363", 0.031, 0)
        for side in (0, pi):
            with b.frame(turn=side), b.frame((0, -span / 2 - 0.002, 0.013), tilt=pi / 2):
                b.disc((0, 0, 0), 0.101, 0.03, BARK if straw else "ac5a3e")
                if b.close:
                    b.hoop((0, 0, 0.022), 0.078, 0.014, 0.014, "e6ac73", 18)
                    b.disc((0, 0, 0.03), 0.024, 0.015, BRASS, 10)


def courses(b, span, run, hip, palette, straw=False, back=False):
    """True staggered laps. Each hip course tapers by the projected distance up the deck."""
    rows = max(2, round(run / (0.31 if straw else 0.234)))
    if b.icon:
        rows = min(rows, 4)
    gauge = run / rows
    lip = 0.077 if straw else 0.033
    for j in range(rows):
        y = j * gauge
        inset = y * cos(PITCH) if hip else 0
        half = span / 2 - inset
        # Keep the taper under the roll of the hip. The last return goes under the ridge.
        length = gauge + (0.009 if j == rows - 1 else 0.068)
        taper = min(half - 0.018, length * cos(PITCH)) if hip else 0
        if b.icon:
            with b.frame((0, y, 0.044), tilt=-atan(lip / gauge)):
                b.plate(
                    [(-half, 0), (half, 0), (half - taper, length), (-half + taper, length)],
                    0,
                    lip + 0.023,
                    palette[0 if j % 2 else 1],
                )
            continue
        # Bind thatch in visible sheaves. Keep the long edge in silhouette at Mid.
        stride = (0.30 if b.close else 0.42) if straw else 0.267
        count = max(1, round(half * 2 / stride))
        step = 2 * half / count
        phase = 0.5 if j % 2 and not hip else 0
        for i in range(count + int(phase != 0)):
            x0 = max(-half, -half + (i - phase) * step)
            x1 = min(half, -half + (i + 1 - phase) * step)
            x = (x0 + x1) / 2
            a = (x1 - x0 - (0.005 if b.close else 0.011)) / 2
            pigment = b.rng.choice(palette)
            patch = "boards" if straw else f"tile{b.rng.choices([0, 1, 2, 3], [3, 3, 3, 1])[0]}"
            with b.frame((x, y + b.rng.uniform(-0.004, 0.004), 0.049), tilt=-atan(lip / gauge)):
                if hip and (i == 0 or i == count - 1):
                    # At the point of a hip one shingle can meet both hips.
                    left = -a + (min(taper, a * 1.65) if i == 0 else 0)
                    right = a - (min(taper, a * 1.65) if i == count - 1 else 0)
                    if count == 1:
                        left, right = -0.012, 0.012
                    b.plate([(-a, 0), (a, 0), (right, length), (left, length)], 0, lip, pigment, 0.003, patch)
                elif straw and b.mid:
                    b.plate(
                        [(-a, length), (-a, 0.026), (0, -0.009), (a, 0.026), (a, length)],
                        0,
                        lip,
                        pigment,
                        0,
                        patch,
                    )
                elif straw:
                    skew = b.rng.uniform(-0.022, 0.022)
                    b.plate(
                        [
                            (-a, length),
                            (-a, 0.042),
                            (-a * 0.76, 0.005),
                            (skew, -0.008),
                            (a * 0.88, 0.009),
                            (a, 0.038),
                            (a, length),
                        ],
                        0,
                        lip,
                        pigment,
                        0.009,
                        patch,
                    )
                    for k in (-0.52, 0.12, 0.48) if not back else (-0.48, 0.22):
                        start = b.rng.uniform(-0.039, 0.02)
                        b.plank((a * k, 0.134 + start, lip), (0.016, 0.269, 0.012), b.rng.choice(REED), 0)
                    if j == 0 and not back:
                        for k in (-0.79, -0.31, 0.29, 0.71):
                            b.plank(
                                (a * k, b.rng.uniform(0.024, 0.067), lip * 0.62),
                                (0.024, 0.137, 0.047),
                                b.rng.choice(REED),
                                0,
                            )
                elif b.mid and back and j:
                    b.lap(a, length, lip, pigment, patch)
                elif b.close or j == 0:
                    toe = b.rng.uniform(-0.031, 0.031)
                    b.plate(
                        [
                            (-a, length),
                            (-a, 0.035),
                            (-0.73 * a, 0.009),
                            (toe, 0),
                            (0.72 * a, 0.007),
                            (a, 0.036),
                            (a, length),
                        ],
                        0,
                        lip,
                        pigment,
                        0.006,
                        patch,
                    )
                else:
                    roof.mid_slate(b, a, length, lip, pigment, patch)


def canopy(b, width, depth, plate, *, hip=False, straw=False, palette=FIRED):
    """A roof over original wall centrelines. The gable end may never cross into a yard."""
    crown = plate + depth / 2 + 0.014
    extra = 0.193 if straw else 0.124
    span = width + 2 * extra
    run = (depth / 2 + extra) * sqrt(2)
    for side in range(4 if hip else 2):
        short = hip and side % 2
        width_here = depth + 2 * extra if short else span
        angle = side * pi / (2 if hip else 1)
        origin = (0, -(span / 2 if short else depth / 2 + extra), plate - extra + 0.014)
        with b.frame(turn=angle), b.frame(origin, tilt=PITCH):
            end = width_here / 2
            top = max(0.01, end - (depth / 2 + extra)) if hip else end
            if not b.icon:
                b.plate([(-end, 0), (end, 0), (top, run), (-top, run)], -0.068, 0.019, BARK, 0, "wood")
                b.plank((0, 0.01, -0.009), (width_here + 0.021, 0.081, 0.127), OAK)
                b.plank((0, -0.031, -0.019), (width_here + 0.027, 0.024, 0.038), BONE, 0.003, "wave")
                if not hip:
                    for sign in (-1, 1):
                        x = sign * (end + 0.021)
                        b.plank((x, run / 2, -0.02), (0.098, run + 0.045, 0.157), OAK)
                        b.plank((x, run / 2, 0.066), (0.092, run + 0.063, 0.075), "af7946" if straw else TEAL)
                        b.plank((x + sign * 0.05, run / 2, 0.01), (0.017, run + 0.038, 0.036), BONE, 0.003)
            courses(b, width_here, run, hip, REED if straw else palette, straw, back=not hip and side == 1)
    if hip:
        # Four rounded mitres cover the cut tiles including the very last, narrow piece.
        for sx in (-1, 1):
            for sy in (-1, 1):
                a = (sx * (span / 2 + 0.011), sy * (depth / 2 + extra + 0.011), plate - extra + 0.093)
                c = (sx * (width - depth) / 2, 0, crown + 0.091)
                b.bar(a, c, 0.135, "ce8058", 0.173, 0.025, "clay")
                if not b.icon:
                    for i in range(6):
                        p = tuple(u + (v - u) * i / 6 for u, v in zip(a, c))
                        q = tuple(u + (v - u) * (i + 0.133) / 6 for u, v in zip(a, c))
                        b.bar(p, q, 0.161, "e39a70", 0.189, 0.006, "clay")
    length = width - depth if hip else span + 0.099
    if length > 0.1:
        ridge(b, length, crown, straw)
    else:
        b.lathe((0, 0, crown), [(0.18, 0.005), (0.18, 0.115), (0.083, 0.205)], TEAL, "metal", 16)
        if not b.icon:
            b.bead((0, 0, crown + 0.25), 0.072, BRASS)
    return crown


def shed(b, width, run):
    """Place at the lower eave, looking towards the street."""
    with b.frame(tilt=0.285):
        b.plank((0, run / 2, 0), (width, run, 0.088))
        courses(b, width, run, False, REED, True)
        for x in (-width / 2, width / 2):
            b.plank((x, run / 2, 0.038), (0.072, run + 0.023, 0.118), "976b43")


def copper_cap(b):
    """A folded copper umbrella with raised seams. Origin is the top of the lantern."""
    b.lathe(
        (0, 0, 0),
        [(0.546, 0), (0.63, 0.035), (0.652, 0.087), (0.618, 0.115), (0.149, 0.414), (0.097, 0.44)],
        TEAL,
        "metal",
        16 if b.icon else 32,
    )
    if not b.icon:
        b.hoop((0, 0, 0.025), 0.647, 0.058, 0.023, IRON)
        for j in range(12):
            with b.frame(turn=tau * j / 12):
                b.bar((0, -0.634, 0.104), (0, -0.127, 0.423), 0.032, "75a28e", 0.038, 0.006, "metal")
                if b.close:
                    b.button((0, -0.649, 0.072), 0.015)
        b.disc((0, 0, 0.426), 0.127, 0.038, IRON)
    b.lathe((0, 0, 0.433), [(0.08, 0), (0.049, 0.08), (0.062, 0.137), (0.028, 0.157)], BRASS, "metal", 12)
    if not b.icon:
        b.bead((0, 0, 0.564), 0.072, BRASS)
