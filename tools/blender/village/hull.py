"""The hull rests on its exposed keel. High prow to +X, broken ribs open to view."""

from shapes import Sculpture, beam

SEA = "317790"
BONE = "FFEDC7"
TAR = "5E3629"
RIM = "A55231"
OAK = "B77C4E"
# From stern to prow: X along the keel, half beam, rim height and keel height.
STATIONS = [(-0.91, 0.15, 0.422, 0.135), (-0.828, 0.273, 0.395, 0.065),
            (-0.59, 0.375, 0.358, 0.016), (-0.32, 0.428, 0.331, 0.0),
            (0, 0.444, 0.320, 0.0), (0.326, 0.402, 0.344, 0.0),
            (0.629, 0.287, 0.414, 0.067), (0.802, 0.175, 0.487, 0.158),
            (0.952, 0.037, 0.565, 0.29)]


def hull():
    b = Sculpture()
    # Outer planks and inner lining meet under the rolled gunwales.
    half = [(1, 1, BONE), (0.97, 0.81, BONE), (0.953, 0.78, SEA),
            (0.854, 0.50, "448FA4"), (0.832, 0.47, "225A71"),
            (0.66, 0.19, SEA), (0.32, 0.017, "23556C"), (0, 0, TAR)]
    inner = [(0.87, 1, OAK), (0.782, 0.60, OAK), (0.618, 0.36, "935537"),
             (0.306, 0.216, "BD8754"), (0, 0.19, OAK)]
    mirror = lambda profile: [(-y, h, c) for y, h, c in profile[:-1]] + profile[::-1]
    profile = mirror(half) + mirror(inner)[::-1]
    # A missing length of the near gunwale and a split in its plank leave the
    # third rib broken off short. Keep the keel and the opposite rim whole.
    def height(i, y, v):
        _, _, high, low = STATIONS[i]
        dip = 0.34 * max(0, v - 0.56) if i == 3 and y < 0 else 0
        return low + (high - low) * v - dip

    rows = [[(x, y * w, height(i, y, v)) for y, v, _ in profile]
            for i, (x, w, _, _) in enumerate(STATIONS)]
    b.rings(rows, [[c for _, _, c in profile] for _ in rows])
    for side in (-1, 1):
        lip = [((x, side * w * 0.936, z), 0.042) for x, w, z, _ in STATIONS]
        if side < 0:
            b.coil(lip[:3], RIM, segments=7)
            b.coil(lip[4:], RIM, segments=7)
        else:
            b.coil(lip, RIM, segments=7)
    for i in (1, 2, 3, 5, 6, 7):
        x, w, z, low = STATIONS[i]
        rib = [(x, u * w * 0.92, low + (z - low) * v) for u, v, _ in mirror(inner)]
        if i == 3:
            rib = rib[2:]
        b.coil([(p, min(0.025, w * 0.10)) for p in rib], "E5B779", segments=5)
    for x, w, z, low in (STATIONS[0], STATIONS[-1]):
        beam(b, [(x, -w, z), (x, w, z)], 0.072, 0.08, RIM, caps=True)
        if x < 0:
            beam(b, [(x, -0.134, 0.302), (x, 0.134, 0.302)], 0.064, 0.204, OAK, caps=True)
    beam(b, [(-0.485, -0.371, 0.282), (-0.485, 0.371, 0.282)], 0.152, 0.052, "D1A06B", caps=True)
    # Two frayed turns of cord around the raised stem.
    for x, w, h in ((0.858, 0.16, 0.542), (0.898, 0.124, 0.564)):
        b.coil([((x, -w, h - 0.093), 0.017), ((x, -w + 0.026, h), 0.019),
                ((x, 0, h - 0.017), 0.018), ((x, w - 0.026, h), 0.019), ((x, w, h - 0.079), 0.017)],
               BONE, segments=5)
    return b


def far_hull():
    b = Sculpture()
    rows = [[(x, u * w, z) for u, z in ((-1, high), (-0.51, low), (0.51, low), (1, high),
                                         (0, low + 0.084))]
            for x, w, high, low in STATIONS[::2]]
    b.rings(rows, [[RIM, SEA, SEA, RIM, TAR] for _ in rows])
    return b
