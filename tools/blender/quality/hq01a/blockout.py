"""Massing sketches, and a sparse version built for the island view."""

from bench import PI, solid

BLUE = "387683"
CORAL = "CB5633"
WARM = "F6B85C"
DARK = "613624"
SEA = "247870"


def mass(b):
    for s in (-1, 1):
        with b.at((0, 0, 0), (0, 0, PI if s < 0 else 0)):
            with b.at((0, 0, 2.5), (PI / 4, 0, 0)):
                b.box("Slope", (0, -0.817, 0.043), (3.19, 1.66, 0.086), BLUE, "slip")
            for x in (-0.94, 0.94) if s > 0 else (0,):
                window(b, x, -1.001)
            with b.at((1.501, 0, 0), (0, 0, PI / 2)):
                window(b, -0.38, 0)
                b.disk("Loft", (0, -0.02, 1.81), 0.19, 0.04, DARK, n=10)
                b.disk("Loft light", (0, -0.044, 1.81), 0.14, 0.02, WARM, "glass", n=10)
    b.part(
        "Cabin",
        (0, 0, 0),
        solid([(-1, 0.16), (1, 0.16), (1, 1.5), (0, 2.5), (-1, 1.5)], -1.5, 1.5, 0),
        "C58852",
    )
    b.box("Foundation", (0, 0, 0.085), (3, 2, 0.17), "98816D", "stone")
    b.box("Reveal", (0, -1.02, 0.70), (0.793, 0.055, 1.40), DARK)
    b.box("Door", (0, -1.055, 0.70), (0.61, 0.04, 1.24), "BE442A", "paint")
    b.disk("Port", (0, -1.081, 0.96), 0.126, 0.022, WARM, "glass", n=10)
    b.box("Tread", (0, -1.134, 0.047), (0.87, 0.29, 0.094), "CCB293", "stone")
    b.part(
        "Ridge",
        (0, 0, 2.59),
        solid([(-0.15, -0.04), (0, 0.12), (0.15, -0.04), (0.15, -0.087), (-0.15, -0.087)], -1.615, 1.615, 0),
        CORAL,
        "slip",
        0.015,
    )
    b.box("Stack", (-0.88, 0, 2.779), (0.347, 0.338, 0.85), "DFC39D", "stone")
    b.box("Coping", (-0.88, 0, 3.17), (0.43, 0.43, 0.096), "F7DDB6", "stone")
    b.disk("Pot", (-0.88, 0, 3.276), 0.146, 0.135, CORAL, "slip", rot=(0, 0, 0), n=10)
    b.disk("Flue", (-0.88, 0, 3.344), 0.102, 0.015, "3F2925", rot=(0, 0, 0), n=10)


def window(b, x, y):
    b.box("Shutters", (x, y - 0.02, 0.82), (0.913, 0.04, 0.71), SEA, "paint")
    b.box("Casing", (x, y - 0.048, 0.82), (0.592, 0.03, 0.72), "FFE3AA", "paint")
    b.box("Pane", (x, y - 0.071, 0.82), (0.48, 0.026, 0.58), WARM, "glass")
    b.box("Sill", (x, y - 0.075, 0.45), (0.71, 0.15, 0.072), DARK)
