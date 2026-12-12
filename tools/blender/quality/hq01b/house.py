"""Tern House. Reuse chart space, never duplicate an assembly by decimation."""

import math
import numpy as np

from keepsakes import flowers, floats, gull
from stamps import BLUE, CHARTS, LAP, ROOF, ROWS, grid, toe, uv

PI = math.pi
OAK = "77402B"
SHADOW = "472D2B"
MILK = "FFE6B5"
OIL = "336F69"
GOLD = "DE9534"
JADE = "559989"
TERRA = "B65135"
PITCH = .746


def panel(m, name, origin, color, depth=.012, u0=0, span=1):
    """The same chart can wrap around the house, a corner at a time."""
    width, height = CHARTS[name][1]
    if m.level == "high":
        h = m.atlas.height[name]
        start = round(u0*(h.shape[1]-1))
        stop = start + round(span*(h.shape[1]-1))+1
        d = h[:, start:stop]
        if name in ("siding", "shutter", "beam", "stone", "door", "glass"):
            # Keep the procedural chart dense but don't oversample quiet planes.
            step = 3 if name == "siding" else 2
            d = d[np.ix_(*[np.r_[0:n-1:step, n-1] for n in d.shape])]
        x, z = grid(name, d.shape[1], d.shape[0])
    else:
        x, z = grid(name, 2, 2)
        d = x*0+depth
    paint = color if m.level == "block" else uv(name, u0*width+x*span, z)
    run = x*span
    if name == "brick":
        # The two impresses share a mitre rather than ending at an open corner.
        run += d * (np.clip((run-.307)/.053, 0, 1)-np.clip(1-run/.053, 0, 1))
    m.skin(np.stack((run, -d, z), -1) + origin, paint)


def arch(m, z, r, border, y, depth, color):
    """Roll a square section over the spring, with eased front corners."""
    count = 32 if m.fine else 10
    angle = np.linspace(0, PI, count+1)
    end = r+border
    profile = [(r, depth), (r, .009), (r+.009, 0),
               (end-.009, 0), (end, .009), (end, depth), (r, depth)]
    if not m.fine:
        profile = [(r, depth), (r, 0), (end, 0), (end, depth), (r, depth)]
    ring = np.array([np.stack((a*np.cos(angle), np.full_like(angle, b+y),
                               z+a*np.sin(angle)), -1) for a, b in profile])
    for i in range(len(profile)-1):
        m.skin(ring[i:i+2, ::-1], color)


def round_light(m, pos, r, crossed):
    with m.at(pos):
        # Turn the concentric seats on a common axis. Intersecting flattened
        # spheres made an unintended scallop in the glass at inspection scale.
        with m.at((0, 0, 0), (PI/2, 0, 0)):
            m.lathe([(1.12*r, -.024), (1.14*r, .016), (1.06*r, .033), (.93*r, .033)], SHADOW)
            m.lathe([(1.04*r, .03), (r, .066), (.85*r, .068), (.8*r, .057)], MILK)
            m.lathe([(.83*r, .066), (.72*r, .069), (.69*r, .056)], OAK)
            m.lathe([(.72*r, .056), (.65*r, .065), (.40*r, .076), (.0001, .08)], "FFCD67")
        if m.fine:
            arc = np.linspace(0, 2*PI, 41)
            m.cord([(r*.91*math.cos(t), -.069, r*.91*math.sin(t)) for t in arc],
                   r*.087, MILK if crossed else GOLD)
        if crossed:
            for angle in [0, PI/2]:
                m.box((0, -.092, 0), (r*1.66, .038, .029), MILK, .006, (0, angle, 0))
        elif m.fine:
            for i in range(8):
                t = i*PI/4
                m.ball((r*.92*math.cos(t), -.081, r*.92*math.sin(t)), (.007,)*3, OAK)
            m.ball((-.034, -.076, .034), (.028, .006, .013), "FFF2B6", (0, -.62, 0))


def window(m, planted=False):
    m.box((0, -.032, .819), (.653, .082, .795), SHADOW, .026)
    m.box((0, -.073, .816), (.601, .063, .732), OAK, .016)
    if m.far:
        m.box((0, -.111, .83), (.52, .039, .64), "FFCD67")
    else:
        for side in (-1, 1):
            for k in [.672, .973]:
                x = side*.128
                m.box((x, -.105, k), (.248, .036, .302), "784225", .008)
                panel(m, "glass", (x-.119, -.124, k-.1435), "FFCD67", .008)
            m.box((.276*side, -.126, .825), (.052, .088, .69), MILK, .009)
        for z in [.499, 1.151]:
            m.box((0, -.126, z), (.558, .09, .056), MILK, .009)
        m.box((0, -.145, .825), (.034, .047, .615), MILK, .006)
        m.box((0, -.143, .825), (.515, .045, .036), MILK, .006)
        m.box((0, -.10, 1.207), (.686, .164, .055), OAK, .014)
    for side in (-1, 1):
        with m.at((.404*side, -.067, .815), (0, side*.017, side*-.11)):
            m.box((0, 0, 0), (.179, .066, .73), OIL, .012)
            if not m.far:
                with m.at((0, 0, 0), (0, PI if side == -1 else 0, 0)):
                    panel(m, "shutter", (-.085, -.032, -.36), JADE)
                for z in [-.26, .26]:
                    m.box((0, -.052, z), (.177, .037, .061), JADE, .008)
                    if m.fine:
                        m.box((-.061*side, -.077, z), (.086, .014, .032), "37434A", .006)
                        m.ball((-.036*side, -.089, z), (.011, .006, .011), GOLD)
                        m.cord([(-.094*side, -.065, z-.047),
                                (-.094*side, -.065, z+.047)], .013, "394749")
    m.box((0, -.111, .441), (.73, .267, .079), OAK, .015)
    if not m.far:
        m.box((0, -.139, .483), (.75, .235, .03), "E9AB66", .007)
        for side in (-1, 1):
            m.box((side*.235, -.112, .374), (.076, .16, .095), OAK, .012)
    if planted and not m.far:
        m.box((0, -.244, .555), (.601, .185, .119), TERRA, .02)
        m.box((0, -.244, .599), (.64, .198, .042), "D87247", .009)
        m.box((0, -.244, .619), (.585, .14, .014), SHADOW, .006)
        with m.at((0, -.244, .626)):
            flowers(m)


def door(m):
    # The two vertical mouldings share the radius and spring of the arch.
    spring = .988
    m.box((0, -.054, .536), (.795, .107, .924), SHADOW, .022)
    m.ball((0, -.043, spring), (.409, .065, .409), SHADOW)
    m.box((0, -.109, .538), (.66, .064, .92), TERRA, .018)
    m.ball((0, -.109, spring), (.33, .034, .33), TERRA)
    if not m.far:
        # Bend the last part of the chart over the arch.
        high = m.level == "high"
        u, v = grid("door") if high else grid("door", 29 if m.fine else 13, 6)
        x = u-.33
        z = .083+v/1.24*(spring-.083+np.sqrt(np.maximum(0, .33**2-x*x)))
        d = m.atlas.height["door"] if high else u*0+.012
        m.skin(np.stack((x, -.143-d, z), -1), uv("door", u, v))
    arch(m, spring, .319, .092, -.214, .18, MILK)
    for side in (-1, 1):
        m.box((side*.365, -.124, .535), (.092, .18, .916), MILK, .012)
        if not m.far:
            m.box((side*.365, -.131, spring), (.118, .194, .064), "D8AC76", .008)
            m.box((side*.365, -.12, .179), (.126, .194, .194), "B78863", .015)
    if not m.far:
        round_light(m, (0, -.17, .948), .147, False)
        m.box((0, -.129, 1.352), (.121, .215, .148), "E0AD71", .016)
        if m.fine:
            # A moulded five-lobed cockle, repeated in negative in the roof.
            for t in np.linspace(-1.05, 1.05, 5):
                m.ball((.032*math.sin(t), -.241, 1.329+.032*math.cos(t)),
                       (.012, .009, .035), MILK, (0, t, 0))
        for z in [.304, .78]:
            m.box((-.229, -.164, z), (.185, .027, .05), SHADOW, .008)
            if m.fine:
                m.ball((-.139, -.164, z), (.035, .016, .035), SHADOW)
                for x in [-.267, -.14]:
                    m.ball((x, -.182, z), (.013, .006, .013), GOLD)
        m.box((.224, -.166, .547), (.083, .027, .162), SHADOW, .014)
        m.ball((.224, -.205, .565), (.047, .052, .047), GOLD)
        if m.fine:
            m.box((0, -.17, .195), (.633, .03, .083), "9C412A", .006)
            m.box((0, -.173, .617), (.214, .027, .061), GOLD, .01)
            m.box((0, -.19, .615), (.152, .013, .019), SHADOW, .006)
    m.box((0, -.16, .05), (1.012, .484, .10), "967059", .022)
    m.box((0, -.164, .109), (.957, .462, .06), "CBA57D", .019)
    m.box((0, -.454, .034), (1.135, .24, .068), "AA876E", .021)
    if not m.far:
        with m.at((0, -.565, .067), (-PI/2, 0, 0)):
            panel(m, "tread", (-.56, 0, 0), "BA966E", .008)
        for side in (-1, 1):
            m.box((.42*side, -.387, .109), (.014, .024, .048), "8B5B46", .006)


def shell(m):
    m.box((0, 0, .802), (2.992, 1.992, 1.593), OAK, .035)
    for side in (-1, 1):
        for s in (-1, 1):
            m.box((side*1.451, s*.96, .869), (.141, .147, 1.327), OAK, .021)
        with m.at((0, -side, 0), (0, 0, 0 if side == 1 else PI)):
            panel(m, "siding", (-1.5, 0, .196), "EDBC7F")
            panel(m, "stone", (-1.5, -.025, 0), "A08268", .02)
            m.box((0, -.044, .241), (3.08, .114, .071), OAK, .013)
            m.box((0, -.034, 1.472), (3.07, .114, .143), OAK, .015)
            if side == 1:
                door(m)
                for s in (-1, 1):
                    with m.at((s*.948, 0, 0)):
                        window(m, s == 1)
                if not m.far:
                    with m.at((-.95, -.204, .412)):
                        floats(m)
            else:
                window(m)
        with m.at((side*1.5, 0, 0), (0, 0, side*PI/2)):
            panel(m, "siding", (-1, 0, .196), "EDBC7F", span=2/3)
            panel(m, "stone", (-1, -.025, 0), "A08268", .02, span=2/3)
            m.box((0, -.044, .241), (2.08, .114, .071), OAK, .013)
            m.skin([[(-1.119, 0, 1.49), (1.119, 0, 1.49)], [(-.052, 0, 2.59), (.052, 0, 2.59)]],
                   "E9B378")
            m.box((0, -.033, 1.485), (2.11, .14, .127), OAK, .018)
            if not m.far:
                round_light(m, (0, -.021, 1.888), .22, True)
                for s in (-1, 1):
                    m.box((s*.534, -.038, 2.056), (.098, .104, 1.521), OAK, .012,
                          (0, -s*.823, 0))
                    m.box((s*.617, -.052, 1.675), (.09, .091, .34), OAK, .013,
                          (0, s*.58, 0))
            if side == 1 or m.fine:
                window(m)
    for x in (-1.49, 1.49):
        for y in (-.99, .99):
            m.box((x, y, .13), (.137, .142, .26), "B3987C", .021)

def bow(x):
    return .059*(x/1.61)**2 + .013*np.sin(x*3)


def deck(m, back):
    # The stretcher stays thick at the verge and bends with the top slab.
    w, length = ROOF
    steps = 29 if m.fine else 7
    x = np.linspace(-w/2, w/2, steps)
    for y, z, col in [([0, length], [-.016, -.016], "233648"),
                      ([length, 0], [-.115, -.115], SHADOW),
                      ([0, 0], [-.115, -.016], OAK)]:
        p = np.array([np.stack((x, x*0+a, b+bow(x)), -1) for a, b in zip(y, z)])
        m.skin(p, col)
    if m.level == "high":
        u, v = grid("roof")
        relief = m.atlas.height["roof"]
        if back:
            sample = np.ix_(*[np.r_[0:n-1:2, n-1] for n in relief.shape])
            u, v, relief = u[sample], v[sample], relief[sample]
    elif m.far:
        u, v = grid("roof", 7, 2)
        relief = .036
    else:
        # Follow each rising edge with a paired strip, even at Mid. Keep
        # enough samples across each tile to preserve the scalloped shadow.
        line = np.linspace(0, w, 13*(12 if m.fine else 4)+1)
        rows = [(line*0, line*0+.017)]
        for i in range(ROWS):
            y = np.maximum(.002, LAP*i + toe(line, i)[2])
            rows.extend([(y-.001, line*0+.016), (y+.011, line*0+.052)])
        rows.append((line*0+length, line*0+.019))
        v, relief = (np.stack(arr) for arr in zip(*rows))
        u = np.broadcast_to(line, v.shape)
    coords = np.stack((u-w/2, v, bow(u-w/2)+relief), -1)
    if m.level == "high":
        m.skin(coords, uv("roof", u, v))
    else:
        # The normal atlas already carries the lip slope. Supply the smooth
        # underlying slab frame so the raised strips do not light it twice.
        n = np.zeros_like(coords)
        x = coords[..., 0]
        n[..., 0] = -.118*x/1.61**2-.039*np.cos(3*x)
        n[..., 2] = 1
        m.skin(coords, BLUE if m.level == "block" else uv("roof", u, v),
               n/np.linalg.norm(n, axis=-1, keepdims=True))
    foot = coords[0].copy()
    foot[:, 2] = bow(foot[:, 0])-.02
    m.skin([foot, coords[0]], "24465D")
    for s in [-1, 1]:
        m.box((s*1.603, length/2, .006), (.119, length+.088, .206), "7F4930", .021)
        m.box((s*1.619, length/2, .106), (.118, length+.111, .093), "2E6273", .024)
        if not m.far:
            m.box((s*1.669, length/2, .009), (.024, length+.07, .043), "E2AF70", .009)
    if not m.far:
        for x in np.linspace(-1.398, 1.398, 9):
            m.box((x, .168, -.142+bow(x)), (.093, .40, .093), OAK, .012)


def collar(m, a, top):
    """Unroll the top of the clay tube into one mould. Back it with a solid core."""
    if m.level == "high":
        # A repeat has two curved tool strokes. Quarter density is enough
        # around the circumference, with closer sampling across the ridges.
        d = m.atlas.height["roll"][::4, ::2]
        u, v = grid("roll", d.shape[1], d.shape[0])
    else:
        u, v = grid("roll", 6 if m.fine else 2, 13 if m.fine else 7)
        d = 0
    angle = PI+.35-(PI+.70)*v/.53
    r = .149 - .017*u/.328 + d
    x = a+u
    points = np.stack((x, r*np.cos(angle), top+bow(x)+.021+r*np.sin(angle)), -1)
    m.skin(points, uv("roll", u, v))


def roof(m):
    end = ROOF[1]*math.cos(PITCH)
    top = 1.493+ROOF[1]*math.sin(PITCH)
    for sign in [1, -1]:
        with m.at((0, -end*sign, 1.493), (PITCH, 0, 0 if sign == 1 else PI)):
            deck(m, sign == -1)
        with m.at((0, -end*sign+.036*sign, 1.34), (0, 0, 0 if sign == 1 else PI)):
            if not m.far:
                m.box((0, .046, .062), (3.208, .095, .125), OAK, .017)
                panel(m, "beam", (-1.6, 0, 0), OAK)
    # Rolled ridge with flattened cuffs and a contrasting clay end grain.
    x = np.linspace(-1.684, 1.684, 35 if m.fine else 12)
    path = [(a, 0, top+bow(a)+.021) for a in x]
    m.cord(path, .127, "284858")
    if not m.far:
        for i, a in enumerate(np.linspace(-1.646, 1.646, 11)):
            h = top+bow(a)+.021
            if i < 10:
                collar(m, a, top)
            m.cord([(a+t, 0, h) for t in (-.029, -.016, .012, .025)],
                   [.135, .16, .16, .14], "589495")
            if m.fine:
                m.cord([(a-.012, 0, h), (a-.004, 0, h)], .161, "99B9A4")
        with m.at((.816, 0, top+bow(.816)+.158)):
            gull(m)
        for s in (-1, 1):
            m.ball((s*1.679, 0, top+bow(s*1.679)+.02), (.036, .125, .125), MILK)
            m.ball((s*1.705, 0, top+bow(s*1.679)+.02), (.023, .081, .081), JADE)


def chimney(m):
    with m.at((-.886, 0, 2.397)):
        m.box((0, 0, .299), (.357, .357, .598), "864736", .012)
        # Fold an apron of verdigris over both pitches, then tuck the turned
        # edge under the brick. The ridge caps run into its cheeks.
        for sign in (-1, 1):
            with m.at((0, 0, 0), (0, 0, 0 if sign == 1 else PI)):
                m.box((0, -.193, .176), (.476, .314, .062), "284C50", .014, (PITCH, 0, 0))
                m.box((0, -.206, .201), (.526, .276, .044), "548A80", .012, (PITCH, 0, 0))
                m.box((0, -.211, .226), (.456, .055, .173), "48776E", .009)
                m.box((0, -.23, .305), (.471, .042, .039), "9E6940", .008)
                if m.fine:
                    for x in (-.172, 0, .172):
                        m.ball((x, -.25, .305), (.011, .008, .011), GOLD)
                m.box((.216, -.098, .279), (.041, .237, .108), "436B63", .008, (PITCH, 0, 0))
        for i in range(4):
            with m.at((0, 0, 0), (0, 0, PI/2*i)):
                panel(m, "brick", (-.18, -.18, 0), TERRA, .02, i/4, .25)
        m.box((0, 0, .56), (.434, .434, .077), "8B4B36", .012)
        m.box((0, 0, .634), (.492, .492, .101), "D08859", .019)
        if m.far:
            m.box((0, 0, .751), (.248, .246, .14), TERRA)
        else:
            m.box((0, 0, .685), (.446, .446, .023), "AE5C3C", .008)
            m.lathe([(.16, .691), (.155, .704), (.136, .711)], "693B31")
            if m.fine:
                for a in range(4):
                    with m.at((0, 0, 0), (0, 0, a*PI/2)):
                        for x in (-.16, -.08, 0, .08, .16):
                            m.box((x, -.245, .634), (.033, .008, .033), "9B5033", .004, (0, PI/4, 0))
            m.lathe([(.149, .674), (.15, .697), (.126, .728), (.114, .836),
                     (.141, .843), (.145, .887), (.134, .897)], "B85031")
            m.lathe([(.134, .897), (.11, .902), (.089, .897)], "774034")
            m.lathe([(.089, .897), (.087, .88), (.087, .685), (.001, .685)], "412C2B")
            m.lathe([(.117, .794), (.125, .798), (.125, .816), (.117, .819)], "D87446")


def sculpt(m):
    shell(m)
    roof(m)
    chimney(m)

