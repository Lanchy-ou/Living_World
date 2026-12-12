"""Shore and work yards at the original catalogue sockets, in tiles."""

from math import cos, pi, radians, sin, tau

from joinery import planter, steps, wing
from kit import (
    BARK,
    BONE,
    BRASS,
    FLAX,
    HONEY,
    IRON,
    OAK,
    PEWTER,
    PINE,
    TEAL,
)

PALE = "d9ba82"
LAGOON = "386868"
PLUM = "854636"
SMOKE = "555253"
COPPER = "b87950"
BED = "856b5b"


def fitting(b, row, draw):
    for name, x, y, z, angle in row["modules"]:
        if name in draw:
            with b.frame((x, y, z), turn=radians(angle)):
                draw[name](b)


def fish(b):
    """Little copper fish on the ridge. The tail fork and eye are visible from the path."""
    b.plank((0, 0, 0.132), (0.041, 0.041, 0.326), IRON, 0, "metal")
    b.bead((0, 0, 0.121), 0.062, BRASS, 12)
    b.panel(
        [
            (-0.284, 0.282),
            (-0.175, 0.211),
            (-0.039, 0.194),
            (0.124, 0.255),
            (0.253, 0.174),
            (0.229, 0.286),
            (0.254, 0.385),
            (0.121, 0.311),
            (-0.026, 0.387),
            (-0.196, 0.359),
        ],
        0,
        0.047,
        BRASS,
        0.005,
        "metal",
    )
    if b.close:
        b.button((-0.164, -0.026, 0.304), 0.022, IRON)
        for i in range(3):
            x = -0.098 + 0.071 * i
            b.cord([(x, -0.024, 0.252), (x + 0.024, -0.024, 0.291), (x, -0.024, 0.332)], 0.009, COPPER, 5)
        b.plank((0, 0, 0.041), (0.146, 0.143, 0.09), LAGOON)


def rear(b, row):
    """Sloping copper hood and a fish weathervane give the second roof its own skyline."""
    wing(b, row, paint="b76243", palette=("3d6871", "4a7882", "538083", "49797b"), single=True, planted=False)
    with b.frame((0, -1, 0)):
        steps(b, 0.075)
        if b.icon:
            b.box((0, -0.179, 1.354), (1.191, 0.55, 0.116), LAGOON)
            b.box((0, -0.242, 1.408), (1.162, 0.475, 0.057), PALE)
            b.box((0, -0.092, 0.657), (0.462, 0.061, 1.137), BARK)
            b.box((0, -0.138, 1.172), (0.531, 0.059, 0.132), HONEY, 0, "glass")
            return
        b.plank((0, -0.226, 1.362), (1.135, 0.547, 0.098), LAGOON)
        with b.frame((0, -0.243, 1.404), tilt=0.148):
            for i in range(7):
                b.plank(
                    ((i - 3) * 0.157, 0, 0.021),
                    (0.152, 0.536, 0.064),
                    ("58918a", "669886")[i % 2],
                    0.007,
                    "metal",
                )
            b.plank((0, -0.263, -0.009), (1.182, 0.052, 0.088), PALE, 0.005, "wave")
            for x in (-0.551, 0.551):
                b.plank((x, 0, 0.028), (0.052, 0.581, 0.091), LAGOON)
        for sign in (-1, 1):
            b.bar((0.456 * sign, -0.058, 1.017), (0.456 * sign, -0.406, 1.326), 0.077, PINE)
            b.button((sign * 0.456, -0.508, 1.34), 0.029, BRASS)
    with b.frame((0.728, 0, 2.683), turn=0.172):
        fish(b)
    for sign in (-1, 1):
        with b.frame((sign, -1, 0)):
            planter(b)
    # Buoys strung from the doorpost. They rest well clear of the threshold.
    if b.close:
        b.cord([(-0.461, -1.132, 1.118), (-0.464, -1.155, 0.69), (-0.397, -1.175, 0.48)], 0.013, FLAX)
        for i, color in enumerate((LAGOON, "cf6d49", BONE)):
            b.bead((-0.415 - 0.025 * i, -1.171, 0.53 + 0.135 * i), 0.059, color, 10)


def forge(b):
    """Hearth on the smithy's outside wall. Local -Y faces the yard."""
    if b.icon:
        b.box((0, -0.249, 0.731), (0.733, 0.512, 1.462), BED)
        b.box((0, -0.519, 2.181), (0.439, 0.45, 1.696), "86665a")
        b.box((0, -0.519, 3.018), (0.536, 0.552, 0.158), "bb9579")
        b.box((0, -0.511, 0.684), (0.468, 0.068, 0.42), BARK)
        b.box((0, -0.558, 0.548), (0.392, 0.059, 0.091), "e89849")
        return
    b.box((0, -0.301, 0.21), (0.784, 0.609, 0.42), BED, 0.009, "stone")
    b.box((0, -0.335, 0.426), (0.841, 0.666, 0.083), "bb9d86", 0.009, "stone")
    b.box((0, -0.061, 0.955), (0.701, 0.151, 1.055), SMOKE, 0.003, "stone")
    for sign in (-1, 1):
        b.box((0.32 * sign, -0.301, 0.831), (0.15, 0.543, 0.766), "a88974", 0.006, "stone")
        b.plank((0.32 * sign, -0.571, 0.813), (0.104, 0.062, 0.723), "78524b")
        if b.close:
            for i in range(5):
                b.box(
                    (0.32 * sign, -0.582, 0.54 + i * 0.151),
                    (0.161, 0.084, 0.144),
                    ("ae6f52", "9c6148")[i % 2],
                    0.007,
                    "stone",
                )
    b.plank((0, -0.297, 1.197), (0.849, 0.634, 0.151), SMOKE, 0.008, "stone")
    b.panel(
        [(-0.386, 1.208), (0.386, 1.208), (0.216, 1.647), (-0.216, 1.647)],
        -0.351,
        0.709,
        "9d5841",
        0.009,
        "stone",
    )
    b.box((0, -0.519, 2.211), (0.399, 0.433, 1.31), "925d4b", 0.009, "stone")
    for j, (z, w, tint) in enumerate(
        ((1.639, 0.505, "b1967f"), (2.766, 0.487, SMOKE), (2.90, 0.548, "b58969"))
    ):
        b.box((0, -0.519, z), (w, w + 0.019, 0.098), tint, 0.009, "stone")
        if j == 1 and b.close:
            for i in range(7):
                for sign in (-1, 1):
                    b.box(
                        (0.096 * sign, -0.739, 1.764 + 0.141 * i),
                        (0.182, 0.051, 0.133),
                        ("9d614a", "b87353", "935843")[(sign + i) % 3],
                        0.006,
                        "stone",
                    )
    b.box((0, -0.519, 2.94), (0.316, 0.328, 0.033), "3a302b", 0.003, "stone")
    for side in (-1, 1):
        with b.frame((side * 0.191, -0.519, 0), turn=side * pi / 2):
            for i in range(4 if b.close else 2):
                b.plank((0, -0.012, 1.826 + 0.266 * i), (0.403, 0.04, 0.046), "c28d6c", 0.004, "stone")
        b.bar(
            (side * 0.294, -0.626, 1.209), (side * 0.164, -0.648, 1.598), 0.057, PEWTER, 0.044, 0.005, "metal"
        )
    # Recessed orange clay and a few glazed flecks in the ash bed.
    b.box((0, -0.384, 0.493), (0.447, 0.392, 0.059), "de8749", 0.005, "glass")
    for i in range(9 if b.close else 4):
        x = (i % 3 - 1) * 0.138
        b.bead((x, -0.503 + (i // 3) * 0.121, 0.524), 0.063, ("975234", "cc693b", "e49457")[i % 3], 8)
    if b.close:
        for j in range(3):
            with b.frame((-0.151 + j * 0.15, -0.558, 0.551), turn=(j - 1) * 0.06):
                b.plank((0, 0, 0), (0.09, 0.195, 0.057), BARK)


def block(b):
    """Anvil and split chopping block at the named anvil seat."""
    if b.icon:
        b.box((0, 0, 0.179), (0.375, 0.338, 0.358), OAK)
        b.box((0, 0, 0.43), (0.538, 0.224, 0.162), IRON)
        return
    b.lathe(
        (0, 0, 0),
        [(0.181, 0), (0.183, 0.083), (0.159, 0.309), (0.174, 0.343), (0.143, 0.369)],
        OAK,
        "wood",
        16,
    )
    for h in (0.083, 0.283):
        b.hoop((0, 0, h), 0.189 if h < 0.1 else 0.176, 0.031, 0.041, PEWTER, 16)
    b.panel(
        [
            (-0.168, 0.361),
            (0.168, 0.361),
            (0.146, 0.393),
            (0.073, 0.424),
            (0.059, 0.469),
            (0.143, 0.501),
            (0.274, 0.552),
            (0.143, 0.575),
            (-0.243, 0.575),
            (-0.246, 0.518),
            (-0.099, 0.478),
            (-0.081, 0.41),
        ],
        0,
        0.179,
        IRON,
        0.007,
        "metal",
    )
    b.plank((-0.045, 0, 0.571), (0.413, 0.192, 0.021), "848b82", 0.004, "metal")


def basin(b):
    b.box((0, 0, 0.124), (0.584, 0.298, 0.248), BED, 0.012, "stone")
    if b.icon:
        return
    for x in (-0.269, 0.269):
        b.box((x, 0, 0.248), (0.057, 0.354, 0.096), "c0a48b", 0.007, "stone")
    for y in (-0.156, 0.156):
        b.box((0, y, 0.242), (0.502, 0.042, 0.107), "b39b89", 0.006, "stone")
    b.box((0, 0, 0.25), (0.47, 0.268, 0.017), "698c87", 0.002, "metal")


def smithy(b, row):
    wing(
        b,
        row,
        paint="595a54",
        plaster="d7b183",
        palette=("a55c47", "b76950", "a66045", "b46950"),
        planted=False,
    )
    fitting(b, row, {"forge": forge, "anvil": block, "quench_trough": basin})
    if not b.icon:
        with b.frame((-0.5, -1.127, 1.27), tilt=pi / 2):
            b.disc((0, 0, 0), 0.151, 0.048, IRON, 20)
            b.hoop((0, 0, 0.047), 0.135, 0.021, 0.024, BRASS, 20)
            for s in (-1, 1):
                b.bar((0.027 * s, -0.079, 0.076), (0.044 * s, 0.066, 0.076), 0.029, PALE, 0.026, 0.003)
            b.plank((0, 0.06, 0.077), (0.118, 0.029, 0.034), PALE)


def trestle(b):
    if b.icon:
        b.box((0, 0, 0.211), (0.625, 0.352, 0.422), OAK)
        b.box((0, 0, 0.485), (0.89, 0.226, 0.164), PINE)
        return
    for x in (-0.237, 0.237):
        for sign in (-1, 1):
            b.bar((x, -0.214 * sign, 0.022), (x, 0.125 * sign, 0.509), 0.061, OAK)
        b.plank((x, 0, 0.142), (0.048, 0.325, 0.051), PINE)
        if b.close:
            b.button((x, -0.088, 0.31), 0.019)
    b.plank((0, 0, 0.249), (0.527, 0.066, 0.067))
    with b.frame((-0.434, 0, 0.485), roll=pi / 2):
        b.disc((0, 0, 0), 0.123, 0.883, "855232", 16, "wood")
        b.disc((0, 0, 0.88), 0.103, 0.012, "d7ac75", 16, "wood")
        if b.close:
            b.hoop((0, 0, 0.891), 0.063, 0.009, 0.006, PINE, 16, "wood")
            b.disc((0.008, -0.011, 0.891), 0.023, 0.005, "a16741", 10, "wood")
            for i in range(5):
                with b.frame(turn=i * tau / 5):
                    b.plank((0.118, 0, 0.431), (0.017, 0.028, 0.823), "734c39", 0.002)


def timber(b):
    if b.icon:
        b.box((0, 0, 0.212), (0.81, 0.579, 0.424), PINE)
        return
    for x in (-0.265, 0.265):
        b.plank((x, 0, 0.067), (0.109, 0.641, 0.134), BARK)
    for i in range(4):
        for j in range(3 if i < 3 else 2):
            x = (j - i) * 0.012
            y = (j - 1) * 0.194
            b.plank(
                (x, y, 0.184 + i * 0.094),
                (0.764 + (i % 2) * 0.081, 0.173, 0.082),
                ("c79059", "b48453", "c79666")[(i + j) % 3],
                0.006,
                "boards",
            )
            if b.close:
                b.plank(
                    (x + 0.384 + (i % 2) * 0.04, y, 0.184 + i * 0.094), (0.012, 0.169, 0.075), PALE, 0.003
                )
    for x in (-0.229, 0.254):
        b.cord(
            [(x, 0.304, 0.227), (x, 0.299, 0.425), (x, 0.079, 0.514), (x, -0.293, 0.514), (x, -0.298, 0.18)],
            0.013,
            FLAX,
            6,
        )


def carpenter(b, row):
    wing(b, row, paint=LAGOON, plaster="eed095", planted=False, single=True)
    fitting(b, row, {"sawhorse": trestle, "timber_stack": timber})
    if b.icon:
        b.box((-0.5, -1.082, 0.473), (0.999, 0.359, 0.143), PINE)
        b.box((0.5, -1.16, 0.046), (0.723, 0.384, 0.092), BED)
        return
    with b.frame((-0.5, -1, 0)):
        # Planked bench below the open bay. The rear work shelf remains visible between legs.
        for sign in (-1, 1):
            b.plank((sign * 0.322, -0.025, 0.241), (0.069, 0.159, 0.482), BARK)
        b.plank((0, 0, 0.505), (0.934, 0.418, 0.106), "c0844d")
        b.plank((0, 0.452, 0.879), (0.811, 0.236, 0.058), PINE)
        for x in (-0.211, 0.061, 0.207):
            b.plank((x, 0.44, 0.968), (0.136, 0.157, 0.123), OAK)
        if b.close:
            for j in range(4):
                with b.frame((-0.28 + 0.139 * j, -0.079, 0.581), turn=0.21 * j):
                    b.cord(
                        [
                            (0.049 * cos(k * 0.45), 0.027 * sin(k * 0.45), 0.012 + 0.003 * k)
                            for k in range(15)
                        ],
                        0.008,
                        PALE,
                        5,
                    )
            b.plank((0.223, 0.041, 0.591), (0.341, 0.104, 0.073), OAK)
    with b.frame((0.5, -1, 0)):
        steps(b, 0.082)
    # Open wooden square on the gable and a pegged diagonal strut.
    with b.frame((-0.5, -1.01, 1.201)):
        for x in (-0.344, 0.344):
            b.bar((x, -0.013, -0.17), (0.56 * x, -0.012, 0.103), 0.061, "c6976b")
        b.plank((0, -0.062, 0.122), (0.808, 0.053, 0.057), TEAL)
    with b.frame((1.072, 0, 1.907), turn=pi / 2):
        b.bar((-0.227, -0.024, 0.113), (0, -0.024, -0.113), 0.043, LAGOON)
        b.bar((0, -0.024, -0.113), (0.227, -0.024, 0.113), 0.043, LAGOON)
        b.button((0, -0.052, -0.096), 0.023)


def sheaf(b):
    """Three ears of wheat painted in relief over the passage."""
    for i in (-1, 0, 1):
        with b.frame(roll=i * 0.37):
            b.plank((0, 0, 0.044), (0.019, 0.019, 0.22), FLAX, 0.003)
            b.lathe(
                (0, 0, 0.143), [(0.022, 0), (0.039, 0.054), (0.027, 0.117), (0.009, 0.15)], BRASS, "clay", 8
            )
    b.plank((0, -0.017, 0.028), (0.135, 0.026, 0.037), BONE, 0.002)


def barn(b, row):
    wing(b, row, paint="77443b", board="a65e45", plaster="b8794c", planted=False)
    # Shaded loft directly over the original cart entrance, with a return that lifts the eave.
    with b.frame((-0.5, -1.5, 0)):
        if b.icon:
            b.box((0, -0.117, 2.066), (0.897, 0.137, 0.886), PLUM)
            b.box((0, -0.243, 2.571), (1.185, 0.452, 0.105), PALE)
            for side in (-1, 1):
                b.box((0.353 * side, -0.153, 0.688), (0.174, 0.205, 1.25), PLUM)
            return
        b.plank((0, -0.125, 2.075), (0.989, 0.122, 1.041), "57372c")
        b.plank((0, -0.205, 1.594), (1.1, 0.412, 0.112), OAK)
        for sign in (-1, 1):
            b.plank((sign * 0.219, -0.207, 2.109), (0.419, 0.066, 0.906), PLUM, 0.005, "boards")
            b.bar((sign * 0.396, -0.253, 1.723), (sign * 0.043, -0.253, 2.491), 0.054, PALE, 0.037)
            b.plank((sign * 0.433, -0.243, 2.115), (0.061, 0.071, 0.947), PINE)
            b.bar((sign * 0.511, -0.139, 2.211), (sign * 0.511, -0.483, 2.548), 0.071, PINE)
            if b.close:
                for h in (1.791, 2.426):
                    b.plank((sign * 0.315, -0.279, h), (0.273, 0.039, 0.052), IRON, 0.004, "metal")
                    b.button((sign * 0.368, -0.301, h), 0.016)
        with b.frame((0, -0.346, 2.611), tilt=0.247):
            b.plank((0, 0, 0), (1.244, 0.673, 0.105), OAK)
            for i in range(6):
                b.plank(((i - 2.5) * 0.205, 0, 0.055), (0.197, 0.671, 0.059), ("5b796e", "47685f")[i % 2])
            b.plank((0, -0.333, 0.003), (1.24, 0.047, 0.124), PINE)
        b.plank((0, -0.484, 2.437), (0.112, 0.666, 0.089))
        with b.frame((0, -0.776, 2.373), turn=pi / 2, tilt=pi / 2):
            b.disc((0, 0, -0.046), 0.092, 0.092, IRON, 16)
            b.disc((0, 0, 0.045), 0.037, 0.024, BRASS, 12)
        if b.close:
            b.cord(
                [
                    (0, -0.694, 1.694),
                    (0, -0.693, 2.361),
                    (0, -0.741, 2.44),
                    (0, -0.801, 2.44),
                    (0, -0.859, 2.349),
                    (0, -0.858, 1.721),
                ],
                0.014,
                FLAX,
                6,
            )
            b.bead((0, -0.855, 1.729), 0.038, BARK, 8)
    with b.frame((1.5, -1.632, 1.853)):
        b.plank((0, -0.033, 0.113), (0.594, 0.063, 0.474), LAGOON, 0.009, "boards")
        with b.frame((0, -0.083, 0)):
            sheaf(b)
    # Opposing braces at the two outer bays make the loft storey read as one structure.
    for s in (-1, 1):
        with b.frame((s * 2, 0, 0), turn=s * pi / 2):
            for side in (-1, 1):
                b.bar((side * 1.422, -0.082, 1.677), (side * 0.516, -0.082, 2.812), 0.082, "bd8960", 0.058)
        b.plank((s * 1.871, -1.592, 1.494), (0.112, 0.044, 0.347), PALE)
    # Narrow dark vents in each triangular return. Both face outwards.
    for sign in (-1, 1):
        with b.frame((2.067 * sign, 0, 3.461), turn=sign * pi / 2):
            b.plank((0, 0, 0.027), (0.637, 0.116, 0.449), BARK)
            for i in range(4):
                with b.frame((0, -0.081, 0.176 - 0.093 * i), tilt=-0.343):
                    b.plank((0, 0, 0), (0.552, 0.057, 0.063), PINE, 0.005)
            b.plank((0, -0.015, -0.199), (0.711, 0.21, 0.045), PALE)
