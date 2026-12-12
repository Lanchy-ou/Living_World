"""Fittings and two lived-in sills. All forms use the same trim sheet."""

from math import cos, pi, sin, tau
from random import Random

from house import BISQUE, CORAL, CREAM, FIR, GILT, INK, LEAD, OIL


def catch(b):
    """Enamelled fish on a short peg at the junction of the bargeboards."""
    with b.frame((0, -1.419, 2.143)):
        b.panel([(-0.131, -0.025), (0, 0.104), (0.131, -0.025),
                 (0.072, -0.079), (-0.072, -0.079)], 0.048, 0.107, OIL, 0.009)
        b.panel([(-0.163, 0.004), (-0.128, 0.047), (-0.069, 0.069),
                 (0.013, 0.058), (0.083, 0.013), (0.151, 0.066), (0.138, 0.004),
                 (0.151, -0.059), (0.082, -0.015), (0.007, -0.054),
                 (-0.061, -0.064), (-0.132, -0.033)], -0.023, 0.046, GILT, 0.008, "metal")
        with b.frame((-0.095, -0.043, 0.013), tilt=pi / 2):
            b.lathe((0, 0, 0), [(0.016, 0), (0.014, 0.011)], INK, sides=10)
        if b.close:
            b.panel([(-0.026, 0.002), (0.039, 0.018), (0.012, -0.024)],
                    -0.049, 0.018, BISQUE, 0.003)


def buoys(b):
    """Three cork net markers resting against the ledge, with a shared lanyard."""
    for i, (x, z, roll) in enumerate(((-0.139, -0.211, -0.18), (0, -0.226, 0.04),
                                      (0.144, -0.214, 0.19))):
        with b.frame((x, -0.194, z), roll=roll):
            paint, stripe = (CREAM, CORAL) if i == 1 else (CORAL, CREAM)
            profile = [(0.033, -0.099), (0.056, -0.068), (0.062, 0.023),
                       (0.043, 0.069), (0.024, 0.079)]
            b.lathe((0, 0, 0), profile, paint, sides=12)
            b.lathe((0, 0, 0), [(0.061, -0.033), (0.063, -0.026), (0.064, 0.005),
                               (0.062, 0.009)], stripe, sides=12)
            if b.close:
                b.lathe((0, 0, 0), [(0.016, 0.073), (0.018, 0.104)], FIR, sides=10)
    if b.close:
        with b.frame((0, -0.193, -0.125), roll=pi / 2):
            b.lathe((0, 0, 0), [(0.008, -0.162), (0.008, 0.164)], "ae8150", sides=8)


def blossoms(b):
    b.box((0, -0.213, -0.333), (0.598, 0.19, 0.163), "a04632", 0.019, "wood")
    b.box((0, -0.218, -0.271), (0.655, 0.217, 0.059), BISQUE, 0.012, "wood")
    b.box((0, -0.22, -0.238), (0.56, 0.146, 0.018), INK, 0.007, "stone")
    # Fold each blade down its centre vein and tip the outer ones over the lip.
    rng = Random(17)
    for i in range(27 if b.close else 14):
        x = rng.uniform(-0.27, 0.27)
        length = rng.uniform(0.105, 0.199)
        green = rng.choice(("296455", "4b8850", "7cb347", "99b843", "348364"))
        with b.frame((x, -0.229, -0.239), turn=rng.uniform(-1.2, 1.2),
                     tilt=rng.uniform(-0.49, 1.2), roll=rng.uniform(-0.64, 0.64)):
            b.solid([(0, 0, 0), (-0.048, -0.006, length * 0.54), (0, -0.048, length),
                     (0.048, -0.006, length * 0.54), (0, -0.033, length * 0.5),
                     (0, 0.007, length * 0.51)],
                    [(j, (j + 1) % 4, tip) for j in range(4) for tip in (4, 5)], green, smooth=True)
    for x, z, paint in ((-0.205, -0.118, "ff5841"), (-0.126, -0.058, CREAM),
                        (-0.03, -0.143, "f7403f"), (0.088, -0.082, "ff6945"),
                        (0.214, -0.119, "ffce59")):
        if b.close:
            b.lathe((x, -0.258, -0.245), [(0.009, 0), (0.008, z + 0.249)], OIL, sides=6)
        with b.frame((x, -0.263, z), tilt=rng.uniform(0.62, 1.39), roll=rng.uniform(-0.56, 0.56)):
            if not b.close:
                b.lathe((0, 0, 0), [(0.023, -0.029), (0.057, 0.003), (0.039, 0.02)], paint)
                continue
            for j in range(5):
                a = tau * j / 5
                b.lathe((0.031 * cos(a), 0.031 * sin(a), 0),
                        [(0.013, -0.019), (0.028, 0.002), (0.023, 0.016),
                         (0.011, 0.021)], paint, sides=10)
            b.lathe((0, 0, 0), [(0.02, 0), (0.018, 0.022), (0.009, 0.029)], GILT, sides=10)


def ring(b):
    """A cork life ring lashed to the gable end."""
    with b.frame((0.566, -0.092, 0.846), tilt=pi / 2):
        for k in range(8):
            segments = 5 if b.close else 2
            section = 8 if b.close else 5
            verts = []
            faces = []
            for j in range(segments + 1):
                angle = (k + j / segments) * pi / 4
                for i in range(section):
                    d = 0.191 + 0.053 * cos(tau * i / section)
                    verts.append((d * cos(angle), d * sin(angle), 0.053 * sin(tau * i / section)))
                    if j:
                        a = j * section + i
                        c = j * section + (i + 1) % section
                        faces.append((a - section, c - section, c, a))
            faces.extend([tuple(range(section)), tuple(range(len(verts) - section, len(verts)))])
            b.solid(verts, faces, CREAM if k % 2 else CORAL, smooth=True)
        b.box((0, 0.213, -0.052), (0.065, 0.19, 0.079), FIR, 0.009, "wood")
        b.box((0, 0.217, 0), (0.033, 0.074, 0.132), LEAD, 0.007, "metal")
