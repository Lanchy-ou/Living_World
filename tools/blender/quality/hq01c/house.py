"""Mackerel House. The same construction lines drive the blockout and all three stops."""

from math import atan, cos, pi

from workshop import Bench

CREAM = "fff0bd"
WASH = "ffcf87"
FIR = "924833"
INK = "462b31"
LEAD = "253954"
OIL = "1f6869"
MINT = "5ebca4"
CORAL = "db4932"
GILT = "ffb748"
BISQUE = "eb7843"
SLATE = "347992"
LAMP = "ffca5a"
STACK = -0.9

# Half span, half ridge, crown height and pitch tangent, in tiles.
MAIN = (1.155, 1.655, 2.45, 0.915)
HOOD = (0.535, 0.48, 2.16, 0.99)


def shell(b):
    b.box((0, 0, 0.13), (2.99, 2, 0.26), "806053", 0.017, "stone")
    b.box((0, 0, 0.865), (2.94, 1.95, 1.33), WASH, 0.023, "plaster")
    with b.frame(turn=pi / 2):
        b.panel([(-0.976, 1.46), (0, 2.41), (0.976, 1.46)], 0, 2.93, WASH, 0.01, "plaster")
    b.panel([(-0.43, 1.21), (-0.43, 1.66), (0, 2.12), (0.43, 1.66), (0.43, 1.21)],
            -0.95, 0.54, CREAM, 0.012, "plaster")


def roofs(b, design):
    for size, y, turn in ((MAIN, 0, 0), (HOOD, -0.86, pi / 2)):
        span, half, crown, pitch = size
        angle = atan(pitch)
        run = span / cos(angle)
        with b.frame((0, y, crown), turn=turn):
            for side in (0, pi):
                with b.frame(turn=side, tilt=angle):
                    if b.icon:
                        b.box((0, -run / 2, -0.025), (half * 2, run, 0.11), SLATE, 0, "edge")
                    else:
                        design.slope(b, size, side)
            if b.icon:
                b.box((0, 0, 0.065), (2 * half + 0.07, 0.2, 0.15), BISQUE)
            else:
                design.ridge(b, size)


def facades(b, design):
    for i, (reach, windows) in enumerate(((0.975, (-0.94, 0.94)), (1.47, (-0.23,)),
                                           (0.975, (0,)), (1.47, (0,)))):
        with b.frame(turn=i * pi / 2):
            with b.frame((0, -reach, 0)):
                if not b.icon:
                    design.timbers(b, i)
                for x in windows:
                    with b.frame((x, 0, 0.81)):
                        if b.icon:
                            b.box((0, -0.046, 0), (0.87, 0.11, 0.71), OIL)
                            b.box((0, -0.11, 0), (0.52, 0.05, 0.61), LAMP, 0, "glass")
                        else:
                            design.window(b, i, x)
                if i == 0:
                    if b.icon:
                        b.box((0, -0.085, 0.68), (0.64, 0.19, 1.16), CORAL)
                        b.box((0, -0.17, 0.07), (0.88, 0.44, 0.14), "ce9970")
                    else:
                        design.door(b)


def eye(b, center, r):
    with b.frame(center, tilt=pi / 2):
        b.lathe((0, 0, 0), [(r, -0.025), (r, 0.05)], OIL, sides=32)
        b.lathe((0, 0, 0), [(r * 0.72, 0.045), (r * 0.72, 0.055)], LAMP, "glass", 32)
        if b.close:
            b.lathe((0, 0, 0), [(r * k, h) for k, h in
                    ((0.68, 0.045), (0.68, 0.073), (0.73, 0.08), (0.84, 0.08),
                     (0.91, 0.07), (0.94, 0.043))], CREAM, sides=32, closed=True)
        if not b.icon:
            for a in (0, pi / 2):
                with b.frame(turn=a):
                    b.box((0, 0, 0.065), (r * 1.45, 0.023, 0.025), FIR, 0.004, "wood")


def build(stop, seed, design=None):
    b = Bench(stop, seed)
    shell(b)
    roof_start = len(b.positions)
    roofs(b, design)
    for point in b.positions[roof_start:]:
        point.z += 0.078 * (abs(point.x) / 1.68) ** 3
    facades(b, design)
    eye(b, (0, -1.22, 1.69), 0.202)
    with b.frame(turn=pi / 2):
        eye(b, (0, -1.47, 1.81), 0.216)
    with b.frame((STACK, 0, 2.2)):
        if b.icon:
            b.box((0, 0, 0.415), (0.41, 0.44, 0.83), CREAM)
            b.box((0, 0, 0.89), (0.52, 0.53, 0.13), BISQUE)
            b.box((0, 0, 0.96), (0.265, 0.265, 0.018), INK)
        else:
            design.stack(b)
    return b
