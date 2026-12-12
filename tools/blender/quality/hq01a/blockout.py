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
                b.box("Slope", (0, -.817, .043), (3.19, 1.66, .086), BLUE, "slip")
            for x in ((-.94, .94) if s > 0 else (0,)):
                window(b, x, -1.001)
            with b.at((1.501, 0, 0), (0, 0, PI / 2)):
                window(b, -.38, 0)
                b.disk("Loft", (0, -.02, 1.81), .19, .04, DARK, n=10)
                b.disk("Loft light", (0, -.044, 1.81), .14, .02, WARM, "glass", n=10)
    b.part("Cabin", (0, 0, 0), solid([(-1, .16), (1, .16), (1, 1.5),
           (0, 2.5), (-1, 1.5)], -1.5, 1.5, 0), "C58852")
    b.box("Foundation", (0, 0, .085), (3, 2, .17), "98816D", "stone")
    b.box("Reveal", (0, -1.02, .70), (.793, .055, 1.40), DARK)
    b.box("Door", (0, -1.055, .70), (.61, .04, 1.24), "BE442A", "paint")
    b.disk("Port", (0, -1.081, .96), .126, .022, WARM, "glass", n=10)
    b.box("Tread", (0, -1.134, .047), (.87, .29, .094), "CCB293", "stone")
    b.part("Ridge", (0, 0, 2.59), solid([(-.15, -.04), (0, .12),
           (.15, -.04), (.15, -.087), (-.15, -.087)], -1.615, 1.615, 0), CORAL, "slip", .015)
    b.box("Stack", (-.88, 0, 2.779), (.347, .338, .85), "DFC39D", "stone")
    b.box("Coping", (-.88, 0, 3.17), (.43, .43, .096), "F7DDB6", "stone")
    b.disk("Pot", (-.88, 0, 3.276), .146, .135, CORAL, "slip", rot=(0, 0, 0), n=10)
    b.disk("Flue", (-.88, 0, 3.344), .102, .015, "3F2925", rot=(0, 0, 0), n=10)


def window(b, x, y):
    b.box("Shutters", (x, y - .02, .82), (.913, .04, .71), SEA, "paint")
    b.box("Casing", (x, y - .048, .82), (.592, .03, .72), "FFE3AA", "paint")
    b.box("Pane", (x, y - .071, .82), (.48, .026, .58), WARM, "glass")
    b.box("Sill", (x, y - .075, .45), (.71, .15, .072), DARK)

