"""Pitched section, tile bond and pot. Dimensions in tiles, Blender Z up."""

from math import atan, cos, pi, sin

CROWN = 2.52
PITCH = atan(0.94)
RUN = 1.125 / cos(PITCH)
WIDTH = 3.19
SLATES = ("437486", "447887", "457680", "3c7282", "457a85", "4c7c89")
DECK = "2d4f5a"
COPPER = "558782"
OAK = "714831"
SALT = "f0d7ac"
CLAY = "dd7b54"


def pitch(b):
    for front in (True, False):
        with b.frame((0, 0, CROWN), turn=0 if front else pi, tilt=PITCH):
            if b.icon:
                b.box((0, -RUN / 2, 0), (3.32, RUN + 0.036, 0.108), "3b6979")
                continue
            # Deck and underside of the boxed eave. Leave room for the hood.
            cut = 0.417 if front else 0
            for side in (-1, 1):
                w = WIDTH / 2 - cut
                x = side * (cut + w / 2)
                b.box((x, -RUN / 2, -0.03), (w, RUN, 0.08), DECK, 0, "edge")
                b.box((x, -RUN + 0.042, -0.052), (w, 0.085, 0.125), OAK, 0.009, "wood")
                b.box((x, -RUN + 0.006, -0.054), (w, 0.032, 0.032), SALT, 0.005, "wood")
                rake = side * 1.62
                b.box((rake, -RUN / 2, -0.033), (0.108, RUN + 0.047, 0.144), OAK, 0.009, "wood")
                b.box((rake, -RUN / 2, 0.05), (0.113, RUN + 0.06, 0.062), COPPER, 0.009, "wood")
                b.box((side * 1.675, -RUN / 2, -0.022), (0.014, RUN + 0.039, 0.036), SALT, 0.004, "wood")
            if front:
                b.box((0, -0.47, -0.031), (0.84, 0.94, 0.08), DECK)
            courses(b, front)
    if b.icon:
        b.box((0, 0, 2.58), (3.38, 0.216, 0.17), CLAY)
        return
    with b.frame((0, 0, CROWN), turn=pi / 2):
        ridge(b)


def courses(b, front):
    gauge = RUN / 7
    width = WIDTH / 14
    lip = 0.031
    for row in range(7):
        heel = row * gauge - RUN - 0.028
        for column in range(14 + row % 2):
            start = -WIDTH / 2 + (column - (row % 2) / 2) * width
            left = max(-WIDTH / 2, start)
            right = min(WIDTH / 2, start + width)
            if front and row < 3:
                if left < 0:
                    right = min(right, -0.415)
                else:
                    left = max(left, 0.415)
            if right - left < 0.036:
                continue
            x = (left + right) / 2
            a = (right - left - (0.007 if b.close else 0.011)) / 2
            length = gauge + (0.061 if row < 6 else 0.005)
            tone = b.rng.choice(SLATES)
            pattern = "tile" + str(b.rng.randrange(4))
            jitter = b.rng.uniform(-0.005, 0.005)
            with b.frame((x, heel + jitter, 0.051), tilt=-atan(lip / gauge)):
                if b.close or row == 0:
                    # A shallow scallop leaves a wide shoulder for a dark side joint.
                    outline = [(-a, length), (-a, 0.036), (-0.71*a, 0.009), (0, 0),
                               (0.71*a, 0.009), (a, 0.036), (a, length)]
                    b.plate(outline, 0, lip, tone, min(0.006, a * 0.21), pattern)
                else:
                    b.lap(a, length, lip, tone, pattern)


def ridge(b):
    n = 14 if b.close else 7
    for i in range(10):
        y = (i - 4.5) * 0.34
        if 0.68 < y < 1:
            continue
        r = 0.143
        arc = [(r*cos(pi*j/n), r*sin(pi*j/n) + 0.015) for j in range(n+1)]
        arc.extend([(-r, -0.042), (r, -0.042)])
        b.panel(arc, y, 0.336, (CLAY, "da7652", "e08459")[i % 3], 0.005)
        if b.close and i:
            b.panel([(x * 1.062, z * 1.066) for x, z in arc], y - 0.17, 0.036, "e99165", 0.006)


def stack(b):
    with b.frame((-0.85, 0, 2.25)):
        b.box((0, 0, 0.396), (0.376, 0.38, 0.792), "d2b391", 0, "stone")
        b.box((0, 0, 0.79), (0.466, 0.46, 0.084), SALT, 0.014, "stone")
        if b.icon:
            b.box((0, 0, 0.898), (0.27, 0.27, 0.14), CLAY)
            return
        b.box((0, 0, 0.305), (0.429, 0.433, 0.204), COPPER, 0.007, "metal")
        for side in (0, pi):
            with b.frame(turn=side, tilt=PITCH):
                b.box((0, -0.225, 0.363), (0.475, 0.39, 0.026), COPPER, 0.005, "metal")
        if b.close:
            for j in range(4):
                for corner in range(4):
                    with b.frame(turn=corner * pi / 2):
                        for x in (-0.096, 0.096):
                            b.box((x, -0.184, 0.45 + j*0.086), (0.188, 0.033, 0.083),
                                  b.rng.choice(("eac9a4", "d7b697", "f2d6b9")), 0.007, "stone")
        pot = [(0.13, 0), (0.132, 0.026), (0.11, 0.05), (0.109, 0.137),
               (0.132, 0.151), (0.129, 0.185), (0.116, 0.193), (0.086, 0.193),
               (0.077, 0.178), (0.079, 0)]
        b.lathe((0, 0, 0.819), pot if b.close else [(0.12, 0), (0.12, 0.19), (0.08, 0.19), (0.08, 0)],
                "c46c4b", sides=28, closed=True)
        b.lathe((0, 0, 0.837), [(0.084, 0), (0.084, 0.01)], "2f2220", sides=18)
