"""Three pinched clay vignettes with local origins on the ridge, soil and nail."""

from math import cos, sin, tau


def gull(m):
    """A gull with its wings folded, turning its head towards the street."""
    if m.level == "map":
        return
    detail = m.level != "mid"
    shell, ink, coral = "FFF3D9", "273341", "EB743D"
    m.ball((0, 0, 0.114), (0.110, 0.070, 0.073), shell, rotation=(0, 0.09, -0.38))
    m.ball((0.065, -0.026, 0.190), (0.067, 0.066, 0.069), "FFF9E7")
    m.ball((-0.114, 0.046, 0.129), (0.070, 0.037, 0.014), ink, rotation=(0, 0.24, -0.38))
    for side in (-1, 1):
        # Forward edge raised over a narrow, charcoal flight feather.
        x, y = -0.020 + 0.018 * side, 0.009 + 0.047 * side
        m.ball((x, y, 0.124), (0.085, 0.029, 0.044), "A4B5BE", rotation=(0, 0.04, -0.38))
        if detail:
            m.ball((x - 0.058, y + 0.022, 0.119), (0.057, 0.017, 0.018),
                   "516477", rotation=(0, 0.18, -0.38))
        # One common bill axis keeps the two eyes symmetric about the turned head.
        ex, ey = 0.092 + 0.039 * side, -0.059 + 0.032 * side
        m.ball((ex, ey, 0.201), (0.010, 0.010, 0.011), "201E25")
        if detail:
            m.ball((ex + 0.001, ey - 0.008, 0.206), (0.003, 0.003, 0.003), shell)
        foot = (0.010 * side, 0.026 * side)
        m.cord([(*foot, 0.060), (*foot, 0.004)], 0.010, coral)
        m.ball((foot[0] + 0.012, foot[1] - 0.006, 0.004), (0.025, 0.016, 0.010),
               coral, rotation=(0, 0, -0.45))
    m.cord([(0.097, -0.065, 0.181), (0.118, -0.090, 0.181), (0.139, -0.114, 0.175)],
           [0.021, 0.017, 0.004], "F49232")
    if detail:
        m.ball((0.115, -0.086, 0.170), (0.024, 0.013, 0.007), coral, rotation=(0, 0, -0.88))


def flowers(m):
    """A window box of poppies and smaller cream flowers with a trailing sprig."""
    if m.level == "map":
        return
    detail = m.level != "mid"
    greens = ("437456", "7C9D4B", "539564", "396854")
    for i, x in enumerate((-0.231, -0.137, -0.026, 0.091, 0.208)):
        m.ball((x, 0.002, 0.025), (0.068, 0.057, 0.040), greens[i % 4])
        if detail:
            for j, tilt in enumerate((-0.61, 0.85, 0.22)):
                z = 0.047 + 0.012 * sin(i * 3 + j)
                m.ball((x + 0.039 * sin(tilt), -0.048 + 0.040 * j, z),
                       (0.022, 0.016, 0.061), greens[(i + j + 1) % 4],
                       rotation=(0.66 - 0.55 * j, tilt, 0.14 * i))

    # Tilt the discs forward, so petals seen from above still have a silhouette.
    for x, y, z, r, color in (
        (-0.178, -0.028, 0.130, 0.048, "DC4130"),
        (-0.097, -0.054, 0.088, 0.032, "FFF3C6"),
        (0.020, -0.017, 0.109, 0.042, "F76940"),
        (0.125, -0.033, 0.139, 0.036, "FFF2C2"),
        (0.208, -0.052, 0.096, 0.047, "DF382D"),
    ):
        m.cord([(x - 0.018, 0, 0.027), (x, y, z)], 0.006, greens[0])
        if not detail:
            m.ball((x, y, z), (r, r * 0.68, r * 0.87), color)
            continue
        for i in range(5):
            angle = i * tau / 5 + 7 * x
            dy = 0.55 * r * sin(angle)
            m.ball((x + 0.55 * r * cos(angle), y + 0.60 * dy, z + 0.80 * dy),
                   (0.50 * r, 0.19 * r, 0.48 * r), color, rotation=(-0.64, 0, 0))
        m.ball((x, y - 0.010, z + 0.007), (0.012, 0.009, 0.012), "F4AF30")
    if detail:
        m.cord([(-0.219, -0.019, 0.035), (-0.244, -0.092, 0.027), (-0.221, -0.103, -0.082)],
               0.005, greens[0])
        for i in range(4):
            side = (-1) ** i
            m.ball((-0.245 + 0.006 * i + 0.016 * side, -0.101, 0.010 - 0.030 * i),
                   (0.016, 0.010, 0.031), greens[i], rotation=(0, -0.77 * side, 0))


def floats(m):
    """Two cork net floats tied at different heights to one bronze nail."""
    if m.level == "map":
        return
    detail = m.level != "mid"
    rope = "D7A463"
    m.cord([(0, 0.056, 0), (0, -0.009, 0)], 0.009, "805532")
    m.ball((0, -0.011, 0), (0.017, 0.007, 0.017), "B67736")
    m.cord([(-0.048, 0, -0.111), (-0.016, 0, 0.002), (0, 0, 0.014),
            (0.015, 0, 0.005), (0.042, 0, -0.060)], 0.006, rope)
    for side, top, color in ((-1, -0.110, "DC422D"), (1, -0.059, "F8AE36")):
        # Following the angle of the rope makes the pair splay apart at the foot.
        def axis(depth):
            return (side * (0.045 + 0.115 * depth), 0, top - depth)

        m.cord([axis(-0.005), axis(0.169)], 0.012, "915338")
        m.cord([axis(0.020), axis(0.041), axis(0.105), axis(0.137), axis(0.155)],
               [0.018, 0.038, 0.041, 0.033, 0.016], color)
        m.cord([axis(0.066), axis(0.102)], [0.041, 0.042], "FFF2CE")
        if detail:
            for depth in (0, 0.009, 0.018):
                m.ball(axis(depth), (0.018, 0.018, 0.006), rope)
            m.cord([axis(0.118), axis(0.125)], [0.039, 0.037], "FFF2CE")
        else:
            m.ball(axis(0.009), (0.018, 0.018, 0.016), rope)
