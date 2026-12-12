"""Openings and wall bays. A bay faces local -Y. Catalogue doors control every threshold."""

from math import pi, radians, sin

from kit import (
    BARK,
    BONE,
    FIRED,
    HONEY,
    IRON,
    OAK,
    PEWTER,
    PINE,
    RED,
    STONES,
    TEAL,
)
from pitches import canopy, edge_brace


def steps(b, height):
    for i in range(1 if b.icon else 2):
        b.box(
            (0, -0.173 + i * 0.039, height * (0.25 + i * 0.46)),
            (0.86 - i * 0.066, 0.55 - i * 0.102, height * 0.5),
            "c4a387" if i else "977d6b",
            0.007,
            "stone",
        )
    if b.close:
        b.plank((0, -0.33, height + 0.006), (0.636, 0.075, 0.022), BONE, 0.003, "wave")


def door(b, tone=TEAL, *, cart=False, open_bay=False, single=False):
    width = 0.83 if cart or open_bay else 0.666
    top = 1.33 if cart or open_bay else 1.206
    if open_bay or single or cart:
        # A real recess with a lintel, two deep reveals and a shadow wall.
        back = 0.687 if open_bay else 0.643
        b.box((0, back, 0.722), (1, 0.078, 1.444), "45322b", 0, "boards")
        for sign in (-1, 1):
            b.plank((sign * (width + 0.064) / 2, back / 2, 0.69), (0.074, back, 1.38), BARK)
        b.plank((0, back / 2, top + 0.036), (0.986, back, 0.071), OAK)
    else:
        b.box((0, 0.231, 0.711), (1, 0.128, 1.422), BARK, 0, "boards")
        b.box((0, 0.157, top / 2), (width + 0.084, 0.032, top), "312726")
    for sign in (-1, 1):
        x = sign * (width + 0.099) / 2
        b.plank((x, 0.062, 0.69), (0.113, 0.247, 1.38), OAK)
        b.plank((x, -0.069, 0.607), (0.057, 0.021, 1.113), PINE)
        if b.close:
            b.box((x, -0.038, 0.104), (0.132, 0.134, 0.208), "a88869", 0.006, "stone")
            b.button((x, -0.089, 1.08))
    b.plank((0, -0.006, top + 0.049), (0.979, 0.231, 0.117), OAK)
    if open_bay:
        return
    b.plank((0, -0.126, top + 0.062), (0.84, 0.022, 0.065), PINE, 0.003, "wave")
    if single:
        with b.frame((0.317, 0.015, 0.013), turn=-1.001):
            b.plank((-0.314, 0, 0.573), (0.627, 0.05, 1.14), tone, 0.008, "boards")
            if b.close:
                for i in range(5):
                    b.plank((-0.063 - 0.125 * i, -0.025, 0.573), (0.12, 0.028, 1.116), tone, 0.004, "boards")
                b.button((-0.516, -0.043, 0.55), 0.045)
            for h in (0.203, 0.974):
                b.plank((-0.318, -0.044, h), (0.559, 0.034, 0.062), PINE)
        return
    for sign in (-1, 1):
        # Two ledged leaves sit behind the architrave. The reveal stays open down the middle.
        with b.frame((sign * (width / 2 - 0.008), 0.023, 0.012), turn=sign * (-1.044 if cart else 0.34)):
            w = width * 0.45
            b.plank((-sign * w / 2, 0, top * 0.48), (w, 0.039, top * 0.96), tone, 0.004, "boards")
            for h in (0.19, top - 0.18):
                b.plank(
                    (-sign * w / 2, -0.026, h),
                    (w * 0.96, 0.023, 0.063),
                    IRON if not cart else OAK,
                    0.004,
                    "metal",
                )
                if b.close:
                    for k in (0.16, 0.84):
                        b.button((-sign * w * k, -0.043, h), 0.012)
            if cart:
                b.bar(
                    (-sign * w * 0.1, -0.03, 0.229), (-sign * w * 0.9, -0.03, top - 0.217), 0.047, OAK, 0.035
                )
            if b.close:
                b.button((-sign * w * 0.82, -0.042, 0.6), 0.038)
    b.plank((0, -0.069, 0.021), (width, 0.27, 0.042), "af987d", 0.007, "stone")


def planter(b):
    b.plank((0, -0.217, 0.369), (0.57, 0.183, 0.131), "ba6d4d", 0.009, "wave")
    b.plank((0, -0.218, 0.429), (0.605, 0.207, 0.038), "d79569")
    b.plank((0, -0.219, 0.452), (0.533, 0.148, 0.022), BARK)
    for i in range(7 if b.close else 3):
        x = (i - (3 if b.close else 1)) * (0.071 if b.close else 0.157)
        y = -0.23 + 0.035 * sin(i * 5)
        h = 0.5 + b.rng.random() * 0.084
        if b.close:
            b.bar((0.83 * x, -0.217, 0.446), (x, y, h), 0.017, "597445")
            for sign in (-1, 1):
                with b.frame((x, y, h - 0.032), roll=sign * 0.64):
                    b.plank((0.035 * sign, 0, 0), (0.096, 0.047, 0.024), "77904e", 0.009)
        b.bead((x, y, h), 0.038 if b.close else 0.054, ("db7952", "efb775", "f5d9a0")[i % 3], 8)


def sash(b, paint=TEAL, *, shutters=False, planted=False):
    b.plank((0, -0.025, 0.824), (0.65, 0.119, 0.776), BARK)
    b.plank((0, -0.078, 0.824), (0.504, 0.054, 0.628), HONEY, 0.006, "glass")
    if b.icon:
        return
    for s in (-1, 1):
        b.plank((s * 0.269, -0.097, 0.821), (0.046, 0.083, 0.668), BONE)
        b.plank((0, -0.1, 0.821 + s * 0.333), (0.602, 0.091, 0.058), BONE)
        if shutters:
            b.plank((s * 0.39, -0.049, 0.821), (0.134, 0.089, 0.698), paint, 0.006, "boards")
            if b.close:
                for h in range(6):
                    with b.frame((s * 0.39, -0.101, 0.585 + h * 0.093), tilt=-0.19):
                        b.plank((0, 0, 0), (0.115, 0.03, 0.062), paint, 0.004)
            for h in (0.563, 1.078):
                b.plank((s * 0.393, -0.119, h), (0.15, 0.027, 0.049), "84a184" if paint == TEAL else PINE)
                if b.close:
                    b.button((s * 0.412, -0.137, h), 0.012)
    b.plank((0, -0.127, 0.82), (0.035, 0.058, 0.612), BONE)
    b.plank((0, -0.124, 0.834), (0.51, 0.057, 0.035), BONE)
    b.plank((0, -0.072, 1.224), (0.709, 0.203, 0.077), paint)
    b.plank((0, -0.107, 0.407), (0.717, 0.239, 0.078), "ac704b")
    if b.close:
        b.plank((0, -0.183, 1.223), (0.657, 0.027, 0.042), BONE, 0.003, "wave")
        b.button((0, -0.157, 0.834))
    if planted:
        planter(b)


def stack(b, *, stone=True):
    """Flashing, dressed shaft and hollow pot at the catalogue flue seat."""
    b.box((0, 0, 0.385), (0.382, 0.39, 0.78), "ccac88" if stone else RED, 0.008, "stone")
    b.box((0, 0, 0.789), (0.46, 0.456, 0.085), BONE, 0.01, "stone")
    if b.icon:
        b.box((0, 0, 0.912), (0.245, 0.248, 0.168), RED)
        return
    b.box((0, 0, 0.163), (0.424, 0.438, 0.307), PEWTER, 0.006, "metal")
    for side in (0, pi):
        with b.frame((0, 0, 0.274), turn=side, tilt=pi / 4):
            b.plank((0, -0.312, 0.026), (0.479, 0.309, 0.036), TEAL, 0.006, "metal")
            b.plank((0, -0.452, 0.047), (0.504, 0.047, 0.037), "789288")
    if b.close:
        for level in range(4):
            for side in range(4):
                with b.frame(turn=side * pi / 2):
                    x = -0.115 if level % 2 else 0.115
                    for mid, width in ((x, 0.141), (-x * 0.65, 0.223)):
                        b.box(
                            (mid, -0.191, 0.377 + level * 0.103),
                            (width, 0.036, 0.098),
                            b.rng.choice(STONES),
                            0.005,
                            "stone",
                        )
    b.lathe(
        (0, 0, 0.823),
        [
            (0.129, 0),
            (0.128, 0.042),
            (0.1, 0.059),
            (0.101, 0.144),
            (0.13, 0.159),
            (0.13, 0.197),
            (0.084, 0.197),
            (0.077, 0),
        ],
        "b3593c",
        "clay",
        20,
        True,
    )
    b.disc((0, 0, 0.833), 0.085, 0.017, "3a2d25")


def shared_bay(b, node, plaster, paint):
    """Sink the inn's east windows into deep reveals at the mill's blind wall."""
    if "gable" in node:
        b.panel([(-0.995, 0), (0.995, 0), (0, 1.028)], 0.085, 0.158, plaster, 0.003, "clay")
        return
    if node.endswith("_window"):
        # Solid returns on the two jambs. The whole sill fits inside the one-tile bay.
        for sign in (-1, 1):
            b.box((sign * 0.426, 0.154, 0.75), (0.146, 0.293, 1.5), plaster, 0.002)
        b.box((0, 0.264, 0.75), (0.997, 0.052, 1.5), plaster, 0.003)
        with b.frame((0, 0.236, 0)):
            sash(b, paint)
        return
    stone = node.startswith("wall_stone")
    b.box(
        (0, 0.084, 0.75),
        (0.999, 0.158, 1.5),
        "b5a084" if stone else plaster,
        0.004,
        "stone" if stone else "clay",
    )


def wing(b, row, *, paint=TEAL, plaster="e7c691", palette=FIRED, planted=True, single=False, board=None):
    """Original 1.5-tile storeys. Keep all windows and openings on their recorded bays."""
    w, d = row["footprint"]
    yard = row.get("yard", 0)
    w -= yard
    top = row["storeys"] * 1.5
    left = -yard / 2
    join = {"house_inn": 1, "house_mill": -1}.get(row["node"], 0)
    if b.icon:
        distant(b, row, w, d, top, left, plaster, paint, palette, join, board)
        return
    b.box((left, 0, 0.037), (w - 0.01, d - 0.017, 0.074), "a28368", 0.009, "stone")
    for node, x, y, z, turn in row["modules"]:
        edge = join and x == join * row["footprint"][0] / 2
        if edge and node.startswith("wall_") and "corner" not in node:
            with b.frame((x, y, z), turn=radians(turn)):
                shared_bay(b, node, plaster, paint)
            continue
        with b.frame((x - (join * 0.036 if edge else 0), y, z), turn=radians(turn)):
            if node == "steps_stone":
                steps(b, 0.06)
            elif node == "chimney_stone":
                stack(b)
            elif node.startswith("wall_"):
                wood = node.startswith("wall_board")
                stone = node.startswith("wall_stone")
                if "gable" in node:
                    b.panel(
                        [(-d / 2 + 0.013, 0), (d / 2 - 0.013, 0), (0, d / 2 + 0.028)],
                        0.065,
                        0.153,
                        (board or PINE) if wood else plaster,
                        0.003,
                        "boards" if wood else "clay",
                    )
                    b.plank((0, -0.034, d * 0.232), (0.108, 0.084, d * 0.478))
                    for sign in (-1, 1):
                        b.bar((sign * d * 0.32, -0.028, 0.035), (0, -0.028, d * 0.35), 0.071)
                    continue
                if "corner" in node:
                    b.plank((0.045, 0.045, 0.752), (0.143, 0.143, 1.496))
                    continue
                if node.endswith(("_door", "_cart", "_bay", "_open")):
                    door(
                        b,
                        paint,
                        cart=node.endswith("_cart"),
                        open_bay=node.endswith(("_bay", "_open")),
                        single=single and node.endswith("_door"),
                    )
                    continue
                tone = "ac9178" if stone else (board or PINE) if wood else plaster
                b.box(
                    (0, 0.076, 0.749),
                    (0.999, 0.147, 1.497),
                    tone,
                    0.004,
                    "stone" if stone else "boards" if wood else "clay",
                )
                if b.close and stone:
                    for j in range(7):
                        widths = (0.49, 0.49) if j % 2 else (0.208, 0.56, 0.208)
                        x0 = -0.49
                        for size in widths:
                            b.box(
                                (x0 + size / 2, 0.003, 0.112 + j * 0.212),
                                (size - 0.005, 0.038, 0.206),
                                b.rng.choice(STONES),
                                0.008,
                                "stone",
                            )
                            x0 += size
                if not stone:
                    b.plank((-0.457 if join else -0.468, -0.012, 0.758), (0.077, 0.092, 1.451))
                if b.close and wood:
                    for i in range(6):
                        b.plank(
                            ((i - 2.5) * 0.151, -0.014, 0.752),
                            (0.146, 0.044, 1.394),
                            b.rng.choice(
                                (board, board, "ae674b") if board else ("ad805b", "b48561", "b58356")
                            ),
                        )
                if node.endswith(("_window", "_shutters")):
                    sash(
                        b,
                        paint,
                        shutters=node.endswith("_shutters") or turn == 0,
                        planted=planted and turn == 0 and x > 0 and x < 1 and z == 0,
                    )
                elif not stone:
                    b.bar((-0.424, -0.046, 0.17), (0.455, -0.046, 1.369), 0.063, OAK, 0.041)
    for level in range(row["storeys"]):
        for side in range(4):
            length, reach = (w, d / 2) if side % 2 == 0 else (d, w / 2)
            if join and side == (1 if join == 1 else 3):
                reach -= 0.094
            along = join if side % 2 == 0 else 0
            cut = 0.059 * abs(along)
            with b.frame((left - 0.5 * 0.059 * along, 0, level * 1.5), turn=side * pi / 2):
                b.plank((0, -reach, 1.421), (length + 0.101 - cut, 0.137, 0.146), OAK)
                b.plank((0, -reach, 0.122), (length - cut, 0.109, 0.101), BARK)
                b.plank((0, -reach - 0.071, 1.383), (length + 0.059 - cut, 0.032, 0.035), paint, 0.004)
                if side % 2 == 0:
                    for k in range(length):
                        with b.frame((k - (length - 1) / 2 - 0.364, -reach, 1.112)):
                            b.link("bracket", edge_brace)
    with b.frame((left - 0.117 * join, 0, 0)):
        canopy(
            b,
            w - 0.234 * abs(join),
            d,
            top,
            hip=row["roof"] == "hip",
            straw="thatch" in row["material"],
            palette=palette,
        )


def distant(b, row, w, d, top, left, plaster, paint, palette, join, board):
    """The body, two opening values and ridge carry the map silhouette."""
    with b.frame((left, 0, 0)):
        b.box(
            (0, 0, top / 2),
            (w - 0.016, d - 0.016, top),
            plaster if "board" not in row["material"] else (board or PINE),
        )
        if row["roof"] == "gable":
            with b.frame(turn=pi / 2):
                b.panel([(-d / 2, top), (d / 2, top), (0, top + d / 2)], 0, w - 0.02, plaster)
        if top > 2:
            b.box((-0.023 * join, 0, 1.48), (w + 0.075 - 0.046 * abs(join), d + 0.075, 0.154), OAK)
        with b.frame((-0.117 * join, 0, 0)):
            canopy(
                b,
                w - 0.234 * abs(join),
                d,
                top,
                hip=row["roof"] == "hip",
                straw="thatch" in row["material"],
                palette=palette,
            )
    for node, x, y, z, turn in row["modules"]:
        with b.frame((x, y, z), turn=radians(turn)):
            if node.endswith(("_door", "_cart", "_bay", "_open")):
                b.box(
                    (0, -0.042, 0.612),
                    (0.764, 0.119, 1.224),
                    BARK if node.endswith(("_open", "_bay", "_cart")) else paint,
                )
            elif node.endswith(("_window", "_shutters")):
                if join and x == join * row["footprint"][0] / 2:
                    continue
                b.box((0, -0.041, 0.816), (0.708, 0.098, 0.743), paint)
                b.box((0, -0.096, 0.816), (0.471, 0.042, 0.558), HONEY, 0, "glass")
            elif node == "chimney_stone":
                stack(b)
            elif node == "steps_stone":
                b.box((0, -0.164, 0.03), (0.842, 0.553, 0.06), "b69a7a")
