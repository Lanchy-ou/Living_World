"""Sawn bench, two wayfinding arms and the unlit market lantern."""

from math import radians

from kit import BARK, BONE, BRASS, IRON, OAK, PEWTER, PINE, STONES, TEAL
from shapes11 import loft, stone

ARMS = ((1.2, 12), (0.98, 190))


def bench(b, row):
    for x in (-0.36, 0.36):
        b.plank((x, -0.014, 0.135), (0.06, 0.232, 0.27), OAK)
        b.bar((x, 0.13, 0.015), (x, 0.15, 0.655), 0.047, OAK)
        if b.close:
            b.bar((x, -0.113, 0.071), (x, 0.079, 0.267), 0.044, BARK)
    b.plank((0, -0.01, 0.13), (0.72, 0.049, 0.045), OAK)
    if b.icon:
        b.plank((0, -0.02, 0.29), (0.96, 0.28, 0.045), PINE)
    else:
        for j, tint in enumerate(("bc8557", "c79464", "b17850")):
            b.plank((0, -0.16 + 0.28 * (j + 0.5) / 3, 0.293), (0.96, 0.089, 0.044), tint)
            if b.close:
                for x in (-0.36, 0.36):
                    b.disc((x, -0.16 + 0.28 * (j + 0.5) / 3, 0.313), 0.009, 0.004, IRON, 8)
    b.panel(
        [
            (-0.46, 0.475),
            (0.46, 0.475),
            (0.46, 0.569),
            (0.42, 0.605),
            (0, 0.624),
            (-0.42, 0.605),
            (-0.46, 0.569),
        ],
        0.122,
        0.026,
        TEAL,
        0.005,
        "wood",
    )
    if b.close:
        for x in (-0.36, 0.36):
            b.button((x, 0.11, 0.554), 0.012, BRASS)
        b.plank((0, 0.104, 0.507), (0.861, 0.009, 0.012), BONE, 0.002, "wave")


def signpost(b, row):
    stone(b, (0, 0, 0), 0.154, 0.147, [(1, 0), (0.67, 0.072)], STONES[2], 9 if b.close else 6)
    b.plank((0, 0, 0.731), (0.072, 0.072, 1.401), OAK)
    if not b.icon:
        b.plank((0, 0, 1.424), (0.106, 0.106, 0.064), TEAL)
        b.disc((0, 0, 1.456), 0.032, 0.031, BRASS, 10)
    for j, (height, turn) in enumerate(ARMS):
        with b.frame((0, 0.052 if j else -0.052, height), turn=radians(turn)):
            b.panel(
                [(0.02, -0.065), (0.42, -0.065), (0.52, 0), (0.42, 0.065), (0.02, 0.065)],
                0,
                0.032,
                "b97e48" if j else TEAL,
                0.004,
                "wood",
            )
            if b.icon:
                continue
            for side in (-1, 1):
                b.plank((0.225, side * 0.017, 0), (0.307, 0.006, 0.013), BONE, 0.001)
                if b.close:
                    for up in (-1, 1):
                        b.bar(
                            (0.354, side * 0.017, 0.033 * up),
                            (0.401, side * 0.017, 0),
                            0.012,
                            BONE,
                            0.006,
                            0.002,
                        )
            b.button((0.043, -0.015, 0), 0.009, IRON)
        if b.close:
            b.hoop((0, 0, height - 0.112), 0.056, 0.023, 0.023, PEWTER, 12)


def lamp(b, row):
    b.box((0, 0, 0.065), (0.22, 0.22, 0.13), STONES[3], 0.009, "stone")
    b.plank((0, 0, 0.91), (0.077, 0.077, 1.61), OAK)
    if b.icon:
        b.plank((0.155, 0, 1.703), (0.373, 0.046, 0.065), IRON)
        b.box((0.3, 0, 1.551), (0.157, 0.157, 0.267), "725938")
        return
    for z in (0.151, 1.51, 1.714):
        b.plank((0, 0, z), (0.092, 0.092, 0.043), PEWTER, 0.004, "metal")
    b.cord(
        [(0, 0, 1.5), (0.03, 0, 1.7), (0.14, 0, 1.79), (0.26, 0, 1.78), (0.3, 0, 1.7), (0.3, 0, 1.62)],
        0.014,
        IRON,
        9,
        "metal",
    )
    b.cord(
        [(0.03, 0, 1.535), (0.133, 0, 1.617), (0.165, 0, 1.696), (0.14, 0, 1.79)], 0.009, PEWTER, 8, "metal"
    )
    # Dark, lacquered panels only. This lantern has no source light in the town.
    b.box((0.3, 0, 1.505), (0.14, 0.14, 0.17), "81613c", 0.005, "metal")
    b.box((0.3, 0, 1.41), (0.177, 0.177, 0.024), IRON, 0.003, "metal")
    rings = [
        [(0.3 + x * r, y * r, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for r, z in ((0.1, 1.59), (0.1, 1.604), (0.023, 1.649))
    ]
    loft(b, rings, TEAL, "metal")
    if b.close:
        for x in (-1, 1):
            for y in (-1, 1):
                b.plank((0.3 + x * 0.069, y * 0.069, 1.501), (0.019, 0.019, 0.181), IRON, 0.003, "metal")
        b.disc((0.3, 0, 1.641), 0.03, 0.021, BRASS, 12)
        b.button((0, -0.039, 1.37), 0.014)
        b.plank((0.3, -0.071, 1.502), (0.135, 0.009, 0.01), BRASS, 0.002, "metal")


FURNITURE = {"bench": bench, "lamp_post": lamp, "signpost": signpost}
