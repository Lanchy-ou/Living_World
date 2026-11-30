"""Sculpt the CH-01 residents, the neutral figure and their attachment nodes."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
PAINT = HERE / "paint"
HEAD_SIZE = 1.0  # Uniform scale about the chin, including hair, ears and paint.

# Measurements are in pixels of each selected front drawing, with horizontal
# offsets from the centerline. Positive depth points toward the front camera.
# The profile drawing supplies the depth of each cross-section.
PEOPLE = {
    "ella": dict(top=21, sole=663, chin=220, height=1.0, body_depth=9, tilt=8, skin="EDB78E",
                 hair="50362C", lock="5D3D2E", shirt="A4543B", pants="706A51", boot="785639",
                 shoulder=230, hem=376, waist=325, crotch=416, ankle=609,
                 arm=(51, 72, 112, 135, 141), hand=444,
                 leg=(33, 50, 37), shoe=(42, 62, 15), skull=(73, 83, 72)),
    "mia": dict(top=13, sole=629, chin=204, height=1.0, body_depth=-10, tilt=7, skin="DEAA83",
                hair="352A29", lock="433230", shirt="316464", pants="493D39", boot="755039",
                shoulder=214, hem=464, waist=320, crotch=430, ankle=564,
                arm=(53, 76, 109, 135, 142), hand=416,
                leg=(34, 43, 33), shoe=(42, 60, 18), skull=(74, 85, 69)),
    "ryan": dict(top=21, sole=670, chin=248, height=1.05, body_depth=-8, tilt=4, skin="F2C5A3",
                 hair="6D4631", lock="935A36", shirt="687D8F", pants="515C70", boot="84553E",
                 shoulder=262, hem=423, waist=378, crotch=449, ankle=625,
                 arm=(70, 102, 124, 137, 145), hand=493,
                 leg=(35, 62, 37), shoe=(48, 67, 16), skull=(75, 87, 79)),
}


def power(value, exponent):
    return math.copysign(abs(value) ** exponent, value)


def linear(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels)


class Sculpt:
    def __init__(self, person):
        self.p = person
        self.points, self.faces, self.colors = [], [], []
        self.head = False

    def position(self, x, depth, y):
        if self.head:
            pivot = self.p["chin"] - self.p["skull"][2]
            angle = math.radians(self.p["tilt"])
            dy = y - pivot
            depth, y = (depth * math.cos(angle) + dy * math.sin(angle),
                        pivot + dy * math.cos(angle) - depth * math.sin(angle))
            x *= HEAD_SIZE
            depth *= HEAD_SIZE
            y = self.p["chin"] + (y - self.p["chin"]) * HEAD_SIZE
        else:
            depth += self.p.get("body_depth", 0)
        scale = self.p["height"] / (self.p["sole"] - self.p["top"])
        return Vector((x * scale, -depth * scale, (self.p["sole"] - y) * scale))

    def rows(self, rings, color, caps=True):
        start = len(self.points)
        n = len(rings[0])
        for j, ring in enumerate(rings):
            self.points.extend(self.position(*point) for point in ring)
            self.colors.extend([linear(color)] * n)
            if j:
                for k in range(n):
                    a = start + (j - 1) * n
                    l = (k + 1) % n
                    self.faces.append((a + k, a + n + k, a + n + l, a + l))
        if caps:
            self.faces.append(tuple(range(start, start + n)))
            end = len(self.points)
            self.faces.append(tuple(reversed(range(end - n, end))))

    def loft(self, sections, color, *, n=20, exponent=1):
        rings = []
        for y, x, d, rx, rd in sections:
            ring = []
            for k in range(n):
                a = math.tau * k / n
                ring.append((x + rx * power(math.sin(a), exponent),
                             d + rd * power(math.cos(a), exponent), y))
            rings.append(ring)
        self.rows(rings, color)

    def oval(self, x, d, y, rx, rd, ry, color, *, lean=0, sweep=0, n=18):
        sections = []
        for j in range(9):
            a = .035 + (math.pi - .07) * j / 8
            h, r = -math.cos(a), math.sin(a)
            sections.append((y + ry * h, x + lean * h, d + sweep * h, rx * r, rd * r))
        self.loft(sections, color, n=n)

    def finish(self, name, material, root):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.update()
        for poly in mesh.polygons:
            poly.use_smooth = True
        # SL-02 short-range occlusion: pigments darken inside actual overlaps.
        bvh = BVHTree.FromPolygons(self.points, [p.vertices[:] for p in mesh.polygons])
        pigment = mesh.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
        for v, rgb, dst in zip(mesh.vertices, self.colors, pigment.data):
            normal = v.normal
            tangent = normal.orthogonal().normalized()
            bitangent = normal.cross(tangent)
            shade = 0
            for i in range(10):
                h = (i + .5) / 10
                a = i * 2.399963
                direction = normal * h + (tangent * math.cos(a) + bitangent * math.sin(a)) * math.sqrt(1 - h * h)
                distance = bvh.ray_cast(v.co + normal * .001, direction, .12)[3]
                if distance is not None:
                    shade += (1 - distance / .12) / 10
            dst.color = (*[v * (1 - k * shade) for v, k in zip(rgb, (.45, .53, .58))], 1)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = root
        mesh.materials.append(material)
        return obj


def clothes(s, name, shirt):
    p = s.p
    shoulder, waist, hem = p["shoulder"], p["waist"], p["hem"]
    ryan = name == "ryan"
    # Rounded neckline, shoulder slope, ribcage, waist, and hem roll.
    chest, middle = (86, 65) if ryan else (58, 48)
    hem_width = {"ella": 64, "mia": 87, "ryan": 73}[name]
    depth = 66 if ryan else 50
    torso = [(shoulder - 6, 0, 0, 31, 30), (shoulder + 2, 0, 0, chest * .76, depth * .68),
             (shoulder + 17, 0, 0, chest * .92, depth * .88), (shoulder + 40, 0, 1, chest, depth),
             (waist - 13, 0, 2, middle + 3, depth * .9), (waist, 0, 2, middle, depth * .84),
             (hem - 13, 0, 2, hem_width - 2, depth * (1.17 if name == "mia" else 1)),
             (hem - 4, 0, 2, hem_width, depth * (1.18 if name == "mia" else 1)),
             (hem, 0, 2, hem_width - 2, depth * (1.16 if name == "mia" else .98))]
    # The neckline scoops toward the chest and the front hem hangs a little lower.
    rings = []
    for j, (y, x, d, rx, rd) in enumerate(torso):
        ring = []
        for a in ANGLES:
            front = max(0, math.cos(a))
            scoop = (19 if not ryan else 8) * front ** 2 * max(0, 1 - j / 2)
            if name == "mia":
                scoop += 13 * front ** 35 * max(0, 1 - j / 2)
            drape = 5 * math.cos(a) ** 2 if j >= len(torso) - 3 else 0
            ring.append((x + rx * math.sin(a), d + rd * math.cos(a), y + scoop + drape))
        rings.append(ring)
    shirt.rows(rings, p["shirt"])
    neck = []
    for f, height in [(0.77, p["chin"]-23), (.76, shoulder-13), (.85, shoulder-7)]:
        neck.append([(x*f, d*f, height) for x,d,_ in rings[0]])
    neck.append([(x*1.01, d*1.01, y+.3) for x,d,y in rings[0]])
    s.rows(neck, p["skin"])
    if not ryan:
        rim = [[(x*f,d*f,y+offset) for x,d,y in rings[0]]
               for f,offset in [(1,-.6), (1.065,.5), (1.07,1.8), (1.03,3)]]
        # Join the lips of the hollow rolled edge without capping the neck opening.
        s.rows(rim, "804731" if name == "ella" else "285457", caps=False)
    leg, ankle_x, leg_rad = p["leg"]
    shoulder_x, cuff, elbow, wrist, palm = p["arm"]
    sleeve_y = shoulder + (82 if ryan else 64)
    for sign in (-1, 1):
        def limb(sections, color, **kw):
            s.loft([(y, sign * x, d, w, r) for y, x, d, w, r in sections], color, **kw)

        # Split one rounded hip section into two trouser legs. Above the
        # crotch the inner walls meet; below it the legs have separate sections.
        hip = {"ella": 61, "mia": 63, "ryan": 68}[name]
        leg_rings = []
        split = p["crotch"]
        for y, blend, scale in [(split - 57, 0, .88), (split - 36, .1, 1),
                                (split - 17, .30, 1), (split, .64, 1), (split + 16, 1, 1)]:
            row = []
            for a in ANGLES:
                angle = (a + math.pi / 4) % math.tau
                if angle <= 1.5 * math.pi:
                    phase = angle / 1.5
                    x, d = hip * math.sin(phase), depth * .87 * math.cos(phase)
                else:
                    x, d = 0, -depth * .87 * math.cos(2 * (angle - 1.5 * math.pi))
                w = (1 - blend) * x * scale + blend * (leg + 2 + leg_rad * math.sin(a))
                depth_at = (1 - blend) * d * scale + blend * (depth * .94 * math.cos(a) - 1)
                if name == "mia":
                    depth_at *= .86
                row.append((sign * w, depth_at, y))
            leg_rings.append(row if sign == 1 else row[::-1])
        for y, x, d, rw, rd in [
              ((p["crotch"] + p["ankle"]) / 2, (leg + ankle_x) / 2, -2, leg_rad - 2, depth * .86),
              (p["ankle"] - 12, ankle_x, -2, leg_rad + 1, depth * .9),
              (p["ankle"] - 3, ankle_x, -2, leg_rad, depth * .9),
              (p["ankle"], ankle_x, -2, leg_rad - 4, depth * .85)]:
            row = [(sign * (x + rw * power(math.sin(a), .8)), d + rd * power(math.cos(a), .8), y)
                   for a in ANGLES]
            leg_rings.append(row if sign == 1 else row[::-1])
        s.rows(leg_rings, p["pants"])
        w, r, toe = p["shoe"]
        foot_x = ankle_x + 6
        sole = p["sole"]
        boot = [(p["ankle"] - 8, ankle_x, -3, w * .69, r * .57),
                (p["ankle"] + 9, ankle_x + 2, 0, w * .8, r * .7),
                (sole - 28, foot_x - 1, toe - 3, w * .98, r * .94),
                (sole - 18, foot_x, toe, w, r), (sole - 11, foot_x, toe, w, r)]
        limb(boot, p["boot"], exponent=.7)
        limb([(sole - 17, foot_x, toe, w * .99, r * .99), (sole - 14, foot_x, toe, w, r),
              (sole - 3, foot_x, toe, w, r), (sole, foot_x, toe, w - 2, r - 2)], "5A4031", exponent=.7)
        hand = p["hand"]
        arm = [(sleeve_y - 25, cuff - 9, 0, 22, 22), (sleeve_y, cuff - 2, 0, 25, 24),
              ((sleeve_y + hand) / 2 - 10, elbow - 7, 2, 23, 22),
              (hand - 71, elbow + 1, 3, 20, 21), (hand - 56, wrist - 10, 5, 18, 19),
              (hand - 43, wrist, 7, 20, 24), (hand - 28, palm, 7, 19, 26),
              (hand - 12, palm + 2, 7, 14, 22), (hand - 3, palm + 1, 7, 9, 17),
              (hand, palm, 7, 3, 7)]
        if ryan:
            arm = [(324,94,0,24,26), (345,103,0,29,30), (371,112,0,33,30),
                   (397,123,1,30,27), (422,131,3,21,22), (438,137,6,27,28),
                   (453,144,7,25,31), (471,147,8,19,28), (485,143,8,14,21),
                   (492,139,8,7,12)]
        limb(arm, p["skin"], n=18)
        s.oval(sign * (palm - (24 if ryan else 19)), 18, hand - 38,
               11 if ryan else 10, 13, 20, p["skin"], lean=-sign * 4)
        # A tilted sleeve opening follows the relaxed arm.
        rings = []
        for y, x, rx, rd, tilt in [(shoulder + 2, shoulder_x - 26, 8, 15, 5),
                                   (shoulder + 13, shoulder_x - 5, 21, 28, 9),
                                   (shoulder + 29, shoulder_x + 7, 25, 38, 5),
                                   (sleeve_y - 6, cuff, 24 if not ryan else 32, 39 if not ryan else 45, -11),
                                   (sleeve_y, cuff, 22 if not ryan else 30, 37 if not ryan else 43, -12)]:
            rings.append([(sign * x + rx * math.sin(a), rd * math.cos(a),
                           y + sign * tilt * math.sin(a)) for a in ANGLES])
        shirt.rows(rings, p["shirt"])
    return torso


ANGLES = [math.tau * i / 24 for i in range(24)]


def head(s, name):
    p = s.p
    chin = p["chin"]
    rx, rd, half = p["skull"]
    # Broad cheek plane, soft jaw and chin. The front edge projects beyond the neck.
    sections = []
    for h, width, depth, center in [(-1, .09, .12, 0), (-.92, .49, .55, -2),
                                    (-.68, .85, .84, 0), (-.36, .99, .97, 2),
                                    (0, 1, 1, 5), (.34, .98, .98, 7),
                                    (.57, .91, .88, 10), (.77, .73, .73, 13),
                                    (.92, .47, .49, 15), (1, .12, .18, 17)]:
        sections.append((chin - half + h * half, 0, center, rx * width, rd * depth))
    s.loft(sections, p["skin"], n=48, exponent=.85)
    ear_y = chin - (62 if name == "ryan" else 52)
    for side in [-1, 1]:
        s.oval(side * rx, 22, ear_y, 23, 18, 25 if name == "ryan" else 22, p["skin"])
        s.oval(side * (rx + 12), 34, ear_y + 1, 6, 5, 10, "D89C7D", n=12)
    return sections


def crop_hair(s, name):
    p = s.p
    # A continuous dome wraps from the forehead over the crown to the nape.
    # Different hairline heights along its circumference form the asymmetric part.
    is_mia = name == "mia"
    keys = [(-180, 202), (-150, 215), (-115, 209), (-96, 185), (-77, 170),
            (-62, 139), (-38, 118), (-14, 101), (6, 83), (23, 59),
            (34, 72), (51, 107), (65, 132), (80, 147), (101, 184),
            (120, 211), (150, 217), (180, 202)]
    rings = []
    for j in range(15):
        t = j / 14
        row = []
        for k in range(60):
            a = math.tau * k / 60
            degrees = (math.degrees(a) + 180) % 360 - 180
            y_end = interpolate(keys, degrees)
            back = (1 - math.cos(a)) / 2
            y_end += (math.sin(8 * a + .8) * 5 * back - (10 if is_mia else 0))
            lat_end = math.acos(max(-.98, min(.98, 1 - (y_end - p["top"]) / 106)))
            lat = .018 + (lat_end - .018) * t
            radius = math.sin(lat)
            x = (107 if is_mia else 104) * radius * math.sin(a)
            d = -5 + 103 * radius * math.cos(a)
            y = p["top"] + (1 - math.cos(lat)) * 106
            if is_mia:
                x *= 1 + .07 * math.sin(lat)**2
            row.append((x, d - (9 if is_mia else 2) * back, y))
        rings.append(row)
    # Turn the edge inward to round the lip and close the inner surface behind the head.
    rings.append([(x * .96, d * .96, y + 2) for x, d, y in rings[-1]])
    rings.append([(x * .76, d * .72, y - 2) for x, d, y in rings[-1]])
    s.rows(rings, p["hair"])


def interpolate(points, value):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if value <= x1:
            return y0 + (y1 - y0) * (value - x0) / (x1 - x0)
    return points[-1][1]


def strand(s, knots, outward, color, n=12):
    """Pinched, swept clay lock. Knots give center, half-width and relief."""
    path = []
    for i in range(len(knots) - 1):
        p0, p1 = knots[max(0, i - 1)], knots[i]
        p2, p3 = knots[i + 1], knots[min(i + 2, len(knots) - 1)]
        for j in range(3):
            t = j / 3
            path.append([.5 * (2*b + (-a+c)*t + (2*a-5*b+4*c-d)*t*t
                               + (-a+3*b-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)])
    path.append(knots[-1])
    rings = []
    for i, (x, d, y, width, relief) in enumerate(path):
        start = Vector(path[max(0, i - 1)][:3])
        end = Vector(path[min(len(path) - 1, i + 1)][:3])
        tangent = (end - start).normalized()
        across = tangent.cross(Vector(outward)).normalized()
        normal = across.cross(tangent)
        center = Vector((x, d, y))
        rings.append([center + across * (width * math.cos(math.tau * k / n))
                      + normal * (relief * math.sin(math.tau * k / n)) for k in range(n)])
    s.rows(rings, color)


def hairstyle(s, name):
    p = s.p
    mia = name == "mia"
    # Two swept sections meet at a high part. Their tips lift off the dome.
    rise = -9 if mia else 0
    def fringe(points, color):
        strand(s, [(x, d, y + rise, w, r) for x, d, y, w, r in points], (0, 1, 0), color)

    if mia:
        fringe([(30,39,42,2,1), (7,64,55,20,4), (-32,83,91,22,6),
                (-73,68,121,18,8), (-97,48,144,12,8),
                (-106,25,165,10,7), (-95,14,184,1,1)], "3D2E2C")
    else:
        fringe([(34, 42, 44, 3, 2), (4, 71, 53, 19, 8), (-36, 87, 83, 23, 10),
                (-73, 70, 111, 20, 11), (-96, 48, 132, 13, 9),
                (-117, 29, 129, 1, 1)], p["lock"])
    fringe([(35, 42, 44, 2, 2), (57, 61, 64, 15, 5), (83, 61, 105, 15, 9),
            (94, 42, 137, 13, 10), (102, 22, 155, 9, 7),
            (115 if not mia else 101, 4, 165 if not mia else 176, 1, 1)], p["hair"])
    for sign in [-1, 1]:
        # Wisps turn forward under the upper layers, clear of the ears.
        strand(s, [(sign*72, 52, 105+rise, 3, 2), (sign*78, 45, 133+rise, 11, 10),
                   (sign*74, 43, 160+rise, 8, 9), (sign*(60 if mia else 64), 39, (220 if mia else 194)+rise, 1, 1)],
               (sign*.65, .75, 0), p["hair"])
    if mia:
        s.oval(-40, -32, 195, 45, 55, 39, p["hair"], lean=7, sweep=10)
        return
    for i, deg in enumerate([80, 103, 126, 157, 189, 215, 249, 275]):
        a = math.radians(deg)
        def knot(radius, y, w, relief, delta=0):
            return (radius * math.sin(a + delta), -5 + radius * math.cos(a + delta), y, w, relief)
        strand(s, [knot(79, 107, 2, 2, -.15), knot(94, 143, 23, 8, -.08),
                   knot(92, 173, 24, 12, .02), knot(82, 193, 17, 10, .09),
                   knot(77 + i % 3 * 4, 208 + i % 3 * 5, 1, 1, .20)],
               (math.sin(a), math.cos(a), 0), p["hair"] if i % 3 else "55392F")


def outfit(s, name, torso):
    p = s.p
    if name == "ella":
        # One leather sling runs over the shoulder and around the flank.
        sling = []
        def section(y):
            return [interpolate([(q[0], q[j]) for q in torso], y) for j in (2, 3, 4)]
        for i in range(11):
            t = i / 10
            y = 234 + 146 * t
            d, rx, rd = section(y)
            x = -36 + 91 * t
            front = d + rd * math.sqrt(max(0, 1 - (x / rx)**2)) + 4
            sling.append((x, front, y, 5.2, 2.9))
        for k in (-1, 1):
            knots = [(x, k*d + (4 if k == -1 else 0), y, w, r) for x, d, y, w, r in sling]
            strand(s, knots, (0, k, 0), "765034", n=8)
        first_x, first_d, first_y, w, r = sling[0]
        strand(s, [(first_x, -first_d+4, first_y, w, r), (-36, -12, 230, w, r),
                   (-36, 0, 228, w, r), (-36, 12, 230, w, r),
                   (first_x, first_d, first_y, w, r)], (0,0,-1), "765034", n=8)
        last_x,last_d,last_y,w,r = sling[-1]
        strand(s, [(last_x,-last_d+4,last_y,w,r), (62,-14,382,w,r), (65,0,383,w,r),
                   (63,16,381,w,r), (last_x,last_d,last_y,w,r)], (1,0,0), "765034", n=8)
    if name == "mia":
        s.loft([(315, 0, 2, 49, 46), (318, 0, 2, 53, 48), (337, 0, 2, 54, 50),
                (341, 0, 2, 52, 48)], "785034")
        s.loft([(314, 0, 49, 14, 4), (318, 0, 50, 19, 5),
                (337, 0, 50, 19, 5), (342, 0, 49, 14, 4)], "C59856", exponent=.5)
        s.loft([(320, 0, 54, 10, 2), (323, 0, 54, 13, 3),
                (333, 0, 54, 13, 3), (336, 0, 54, 10, 2)], "69442F", exponent=.6)
        # A tight plait folds forward from the right side of the nape. Alternating
        # lobes cross over the center instead of hanging in a straight bead string.
        for i, (x,d,y,w) in enumerate([(-52, 7, 210, 25), (-48, 23, 231, 24),
                                      (-46, 27, 250, 22), (-44, 31, 269, 21),
                                      (-39, 31, 288, 17)]):
            lean = 8 if i % 2 else -8
            s.oval(x, d, y, w, w*.78, w*1.24, p["lock"] if i % 2 else p["hair"],
                   lean=lean, sweep=5)
        s.loft([(301, -38, 31, 10, 9), (303, -38, 31, 12, 12),
                (313, -38, 31, 12, 12), (316, -38, 32, 10, 9)], "EDBB41")
        strand(s, [(-38,32,313,7,7), (-39,33,325,15,12), (-40,33,342,17,12),
                   (-42,35,358,12,10), (-47,34,370,1,1)], (0,1,0), p["hair"])
    if name == "ryan":
        # An open stand collar leaves a narrow V of skin at the throat.
        rings = []
        for i in range(31):
            a = .13 + (math.tau - .26) * i / 30
            front = max(0, math.cos(a))
            cx, cd = 36*math.sin(a), 34*math.cos(a)
            top = 245 + 10*front**2
            bottom = 272 + 9*front**6
            rings.append([(cx*f, cd*f, y) for f,y in [(1,top),(.92,top+1),
                          (.95,bottom-1),(1.10,bottom),(1.12,bottom-3),(1.04,top+2)]])
        s.rows(rings, "566C7D")


def flask(s):
    # Flask, rolled lip and short screw cap sit on her anatomical left.
    s.loft([(376, 62, 17, 13, 15), (380, 63, 17, 19, 18),
            (390, 65, 17, 22, 21), (417, 66, 17, 22, 20),
            (431, 66, 17, 18, 17), (438, 66, 17, 10, 10)], "85856B", exponent=.74)
    s.loft([(368, 61, 17, 12, 13), (374, 61, 17, 15, 15),
            (379, 62, 17, 16, 16), (382, 62, 17, 13, 14)], "69533C")
    s.loft([(354, 60, 17, 10, 10), (357, 60, 17, 13, 12),
            (369, 60, 17, 13, 12), (372, 60, 17, 10, 11)], "ABAA97", n=16, exponent=.75)


def curls(s):
    s.oval(0, -22, 92, 90, 74, 67, s.p["hair"])
    s.oval(0, -46, 159, 86, 69, 81, s.p["hair"])
    for j, (count, radius, y, size) in enumerate([(10, 82, 127, 29), (8, 70, 84, 34), (5, 45, 58, 32)]):
        for i in range(count):
            a = math.tau * (i + .31 * j) / count
            wave = math.sin(3 * a + j * 1.8)
            y_offset = 17 * (1 - math.cos(a)) - 28 * max(0, math.cos(a)) if j == 0 else 0
            s.oval(radius * math.sin(a), -8 + radius * math.cos(a), y + 8 * wave + y_offset,
                   size + 2 * wave, size, size * .98, s.p["hair"], lean=8 * math.cos(a), n=16)
    s.oval(-3, -8, 55, 41, 44, 34, s.p["hair"])
    for sign in [-1, 1]:
        strand(s, [(sign*83,31,119,14,15), (sign*90,30,142,16,14),
                   (sign*79,34,161,10,8), (sign*71,35,178,2,2)],
               (sign*.7,.7,0), s.p["hair"])
    strand(s, [(-50,27,75,16,17), (-60,25,59,14,12), (-62,22,44,7,7),
               (-56,19,34,1,1)], (0,1,0), s.p["hair"])


def fuse_curls(s, root, clay):
    """Press the curls into one mass, keeping broad scallops and shallow seams."""
    hair = s.finish("ryan-curls", clay, root)
    bpy.context.view_layer.objects.active = hair
    hair.data.remesh_voxel_size = .0048
    bpy.ops.object.voxel_remesh()
    smooth = hair.modifiers.new("Press seams", "SMOOTH")
    smooth.factor, smooth.iterations = .95, 9
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    decimate = hair.modifiers.new("Curl surface", "DECIMATE")
    hair.data.calc_loop_triangles()
    decimate.ratio = min(1, 4400 / len(hair.data.loop_triangles))
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    # Voxelization replaces the original point attributes.
    mesh = hair.data
    colors = mesh.color_attributes.get("Pigment")
    if colors is None:
        colors = mesh.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    for poly in mesh.polygons:
        poly.use_smooth = True
    rgb = linear(s.p["hair"])
    for item in colors.data:
        item.color = (*rgb, 1)


def face_decal(s, name, sections, root):
    """Duplicate the front section of the cheek mesh with a paint clearance."""
    vertices, quads, uv = [], [], []
    for j, (y, _, d, rx, rd) in enumerate(sections):
        for col in range(23):
            a = math.tau * (col - 11) / 48
            x = rx * power(math.sin(a), .85)
            depth = d + rd * power(math.cos(a), .85)
            vertices.append(s.position(x * 1.004, depth + .65, y))
            uv.append(((.5 + x / 200) / 5, (s.p["chin"] - y) / 180))
            k = len(vertices) - 1
            if col and j:
                quads.append((k-24, k-1, k, k-23))
    mesh = bpy.data.meshes.new(name + "-face")
    mesh.from_pydata(vertices, [], quads)
    mapping = mesh.uv_layers.new(name="Paint")
    for loop in mesh.loops:
        mapping.data[loop.index].uv = uv[loop.vertex_index]
    for poly in mesh.polygons:
        poly.use_smooth = True
    face = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(face)
    face.parent = root
    mat = bpy.data.materials.new(name + "-expressions")
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    image = mat.node_tree.nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(PAINT / f"{name}-paint.png"))
    bsdf.inputs["Roughness"].default_value = .96
    mat.node_tree.links.new(image.outputs["Color"], bsdf.inputs["Base Color"])
    mat.node_tree.links.new(image.outputs["Alpha"], bsdf.inputs["Alpha"])
    mesh.materials.append(mat)


def material():
    mat = bpy.data.materials.new("Hand-tinted clay")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = .94
    node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    node.layer_name = "Pigment"
    mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def empty(name, parent=None, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def build(output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    clay = material()
    # Build the CH-01 flask once with a local origin at its grip.
    prop = Sculpt(PEOPLE["ella"])
    flask(prop)
    grip = prop.position(61, 17, 375)
    prop.points = [point - grip for point in prop.points]
    canteen = prop.finish("ella-canteen", clay, None)

    for name, p in {**PEOPLE, "neutral": {**PEOPLE["ella"], "shirt": "FFFFFF"}}.items():
        root = empty(name)
        s = Sculpt(p)
        neutral = name == "neutral"
        shirt = Sculpt(p) if neutral else s
        torso = clothes(s, "ella" if neutral else name, shirt)
        if neutral:
            shirt.finish("neutral-shirt", clay.copy(), root)
        else:
            outfit(s, name, torso)

        hand = p["arm"][-1]
        empty(f"{name}-apples-hand", root, s.position(-hand, 25, p["hand"] - 20))
        holder = empty(f"{name}-canteen-hand", root, s.position(hand, 25, p["hand"] - 20))
        obj = canteen if name == "ella" else canteen.copy()
        if name != "ella":
            bpy.context.collection.objects.link(obj)
        obj.name = f"{name}-canteen"
        obj.parent = holder

        s.head = True
        sections = head(s, name)
        empty(f"{name}-head", root, s.position(0, 0, p["chin"] - p["skull"][2]))
        if name == "ryan":
            hair = Sculpt(p)
            hair.head = True
            curls(hair)
            fuse_curls(hair, root, clay)
        elif neutral:
            # Plain rounded cap and fixed calm features, without a named hairstyle.
            s.oval(0, -18, 93, 86, 79, 64, "665448")
            for side in (-1, 1):
                s.oval(side * 29, 88, 151, 5, 3, 6, "433630", n=12)
            s.oval(0, 86, 181, 9, 3, 2, "815647", n=12)
        else:
            crop_hair(s, name)
            hairstyle(s, name)
        s.finish(f"{name}-clay", clay, root)
        if not neutral:
            face_decal(s, name, sections, root)

    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                              export_yup=True, export_animations=False)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]))
