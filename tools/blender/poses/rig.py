"""A small skeleton for the resident sculpt, and the stances of the starter verbs.

The sculpt (tools/blender/residents/sculpt.py) tags every point with its body part. A pose
is a set of joint angles; each point turns about the joints of its part, by a share that
rises smoothly across the joint, so a limb bends like a roll of clay and keeps its
thickness. Nothing here moves a single vertex by hand: every figure gets every pose from
the one definition in `POSES`.

Axes are the sculpt's: Z up, the figure faces -Y, and +X is its own left. An angle list is
applied in order, each turn about a fixed axis of the joint's rest frame:
  ("x", a)  a part above the joint leans forward; a limb hanging below it swings back
  ("y", a)  a hanging limb swings to the figure's right (-X)
  ("z", a)  the part turns to the figure's left
"""

import math

from mathutils import Matrix, Quaternion, Vector

AXES = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0)), "z": Vector((0, 0, 1))}
RIGHT, LEFT = -1, 1


def turn(steps):
    q = Quaternion()
    for axis, degrees in steps:
        q = Quaternion(AXES[axis], math.radians(degrees)) @ q
    return q


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mirrored(steps):
    """The same movement on the other side of the body."""
    return [(axis, degrees if axis == "x" else -degrees) for axis, degrees in steps]


def both(**joints):
    """Joint angles written for the right side, applied to both sides."""
    out = {}
    for joint, steps in joints.items():
        out[joint, RIGHT] = steps
        out[joint, LEFT] = mirrored(steps)
    return out


# The stances. A leg that names no ankle keeps its sole flat on the ground.
POSES = {
    # Bent over from the hips with the knees giving, the right hand down at a deposit or a
    # pile; the left arm hangs, so the flask stays in view.
    "gather": {
        "pelvis": [("x", 30)], "waist": [("x", 42)], "neck": [("x", -52)],
        **both(hip=[("x", -86)], knee=[("x", 78)]),
        ("shoulder", RIGHT): [("x", -124), ("y", -10)], ("elbow", RIGHT): [("x", -6)],
        ("shoulder", LEFT): [("x", -44), ("y", -8)], ("elbow", LEFT): [("x", -10)],
    },
    # The hammer stone raised in the right hand, out to the side and clear of the head; the
    # left hand holds the piece to be struck low in front.
    "strike": {
        "pelvis": [("x", 4)], "waist": [("x", 12), ("z", -8)], "neck": [("x", -8), ("z", 8)],
        **both(hip=[("x", -24)], knee=[("x", 40)]),
        ("shoulder", RIGHT): [("y", 114), ("x", -12)], ("elbow", RIGHT): [("y", 18)],
        ("shoulder", LEFT): [("x", -48), ("y", 12)], ("elbow", LEFT): [("x", -40), ("z", -30)],
    },
    # Standing, both hands together in front of the chest, the head bowed to the work.
    "combine": {
        "waist": [("x", 6)], "neck": [("x", 12)],
        **both(hip=[("x", -6)], knee=[("x", 12)]),
        **both(shoulder=[("x", -30), ("y", -6)], elbow=[("x", -80), ("z", 44)]),
    },
    # Leaning into the work with one foot forward, both hands on a post that stands in
    # front of the figure, the head down to the hands.
    "build": {
        "pelvis": [("x", 10)], "waist": [("x", 16)], "neck": [("x", -10)],
        ("hip", RIGHT): [("x", -32)], ("knee", RIGHT): [("x", 26)],
        ("hip", LEFT): [("x", 14)], ("knee", LEFT): [("x", 8)],
        ("shoulder", RIGHT): [("x", -100), ("z", 26)], ("elbow", RIGHT): [("x", -12)],
        ("shoulder", LEFT): [("x", -88), ("z", -26)], ("elbow", LEFT): [("x", -14)],
    },
    # Crouched on both feet with the knees apart, leaning in; the right hand low and forward
    # at the fire, the left on its knee.
    "light": {
        "pelvis": [("x", 8)], "waist": [("x", 24)], "neck": [("x", -22)],
        **both(hip=[("x", -112), ("z", -24)], knee=[("x", 128)]),
        ("shoulder", RIGHT): [("x", -92), ("y", -10)], ("elbow", RIGHT): [("x", -14)],
        ("shoulder", LEFT): [("x", -36), ("y", 6)], ("elbow", LEFT): [("x", -62), ("z", -10)],
    },
}

#: Rings added across a joint that bends: (how far each side of the joint, spacing), in the
#: sculpt's drawing pixels, and the bend in degrees from which they are added.
RINGS = {"elbow": (16, 11, 20), "knee": (26, 13, 20), "waist": (40, 14, 15)}


class Rig:
    """The joints of one figure, read from its standing sculpt, in one stance."""

    def __init__(self, name, sculpt, pose):
        p = sculpt.p
        self.scale = p["height"] / (p["sole"] - p["top"])
        self.sole = p["sole"]
        height = lambda y: (p["sole"] - y) * self.scale  # noqa: E731
        points = list(zip(sculpt.points, sculpt.parts))

        def centre(part, z, reach=0.012):
            near = [q for q, tag in points if tag == part and abs(q.z - z) < reach]
            return sum(near, Vector()) / len(near)

        knee = p.get("knee") or (p["crotch"] + p["ankle"]) / 2
        shoulder_x = p["arm"][0]
        self.at = {"waist": Vector(sculpt.position(0, 2, p["waist"])),
                   "neck": Vector(sculpt.position(0, 0, p["shoulder"] - 8)),
                   "pelvis": Vector(sculpt.position(0, 0, p["crotch"] - 22))}
        for sign in (RIGHT, LEFT):
            leg, arm = ("leg", sign), ("arm", sign)
            hip = centre(leg, height(p["crotch"] + 12))
            self.at["hip", sign] = Vector((hip.x, hip.y, height(p["crotch"] - 22)))
            self.at["knee", sign] = centre(leg, height(knee))
            self.at["ankle", sign] = centre(leg, height(p["ankle"] - 2))
            self.at["shoulder", sign] = Vector(sculpt.position(sign * (shoulder_x - 4), 0, p["shoulder"] + 14))
            wrist = self.at["wrist", sign] = centre(arm, height(p["hand"] - 56))
            # The elbow is half way down the arm, on the line from the sleeve's end to the wrist.
            cuff = centre(arm, height(p["shoulder"] + (82 if name == "ryan" else 64)))
            middle = (self.at["shoulder", sign].z + wrist.z) / 2
            self.at["elbow", sign] = cuff.lerp(wrist, (middle - cuff.z) / (wrist.z - cuff.z))
        self.q = {joint: turn(pose.get(joint, [])) for joint in self.at}
        root = self.q["pelvis"]
        for sign in (RIGHT, LEFT):
            if ("ankle", sign) not in pose:
                # A flat sole: the foot keeps its standing direction whatever the leg does.
                self.q["ankle", sign] = (root @ self.q["hip", sign] @ self.q["knee", sign]).inverted()
        self.shift = Vector()

    def bend(self, joint):
        return math.degrees(self.q[joint].angle)

    def _turn(self, point, joint, share):
        if share <= 0:
            return point
        q = self.q[joint] if share >= 1 else Quaternion().slerp(self.q[joint], share)
        pivot = self.at[joint]
        return pivot + q @ (point - pivot)

    def place(self, point, part):
        """Where a point of the standing sculpt is in this stance."""
        p = Vector(point)
        z = p.z
        if part == "head":
            p = self._turn(p, "neck", 1)
            p = self._turn(p, "waist", 1)
        elif part[0] == "arm":
            sign = part[1]
            shoulder, wrist = self.at["shoulder", sign], self.at["wrist", sign]
            axis = wrist - shoulder
            along = (p - shoulder).dot(axis) / axis.length_squared
            elbow = (self.at["elbow", sign] - shoulder).dot(axis) / axis.length_squared
            p = self._turn(p, ("wrist", sign), smooth(0.93, 1.07, along))
            p = self._turn(p, ("elbow", sign), smooth(elbow - 0.11, elbow + 0.11, along))
            p = self._turn(p, ("shoulder", sign), 1)
            p = self._turn(p, "waist", 1)
        elif part[0] == "leg":
            sign = part[1]
            p = self._turn(p, ("ankle", sign), smooth(self.at["ankle", sign].z + 0.012, self.at["ankle", sign].z - 0.012, z))
            p = self._turn(p, ("knee", sign), smooth(self.at["knee", sign].z + 0.036, self.at["knee", sign].z - 0.036, z))
            p = self._turn(p, ("hip", sign), smooth(self.at["hip", sign].z + 0.03, self.at["hip", sign].z - 0.03, z))
        else:
            hip = self.at["hip", LEFT].z
            if z < hip + 0.03:
                # A hem or an apron that hangs over the thighs goes with the nearer thigh.
                share = smooth(hip + 0.03, hip - 0.03, z)
                p = self._turn(p, ("hip", RIGHT), share).lerp(self._turn(p, ("hip", LEFT), share), smooth(-0.04, 0.04, p.x))
            else:
                p = self._turn(p, "waist", smooth(self.at["waist"].z - 0.05, self.at["waist"].z + 0.05, z))
        return self._turn(p, "pelvis", 1) + self.shift

    def rotation(self, bone):
        """World rotation of a bone: "head", "chest" or ("hand", sign)."""
        q = self.q["pelvis"] @ self.q["waist"]
        if bone == "head":
            return q @ self.q["neck"]
        if bone == "chest":
            return q
        sign = bone[1]
        return q @ self.q["shoulder", sign] @ self.q["elbow", sign] @ self.q["wrist", sign]

    def matrix(self, part):
        """The whole movement of a part that stays rigid (the head)."""
        origin = self.place(Vector(), part)
        return Matrix.Translation(origin) @ self.rotation(part).to_matrix().to_4x4()

    def ground(self, clouds):
        """Stand the posed figure on the ground: its lowest point at height 0, and the
        middle of its ankles over the place where it stood."""
        low = min(p.z for cloud in clouds for p in cloud)
        feet = sum((self.place(self.at["ankle", sign], ("leg", sign)) - self.at["ankle", sign]
                    for sign in (RIGHT, LEFT)), Vector()) / 2
        self.shift = Vector((-feet.x, -feet.y, -low))
        return self.shift

    def refiner(self):
        """A hook for Sculpt.rows: add rings where this stance bends a part, so the bend is
        round. A joint that stays straight adds none."""
        zones = {}
        for sign in (RIGHT, LEFT):
            for joint, part in (("elbow", "arm"), ("knee", "leg")):
                reach, step, least = RINGS[joint]
                if self.bend((joint, sign)) > least:
                    y = self.sole - self.at[joint, sign].z / self.scale
                    zones[part, sign] = (y - reach, y + reach, step)
        reach, step, least = RINGS["waist"]
        if self.bend("waist") > least:
            y = self.sole - self.at["waist"].z / self.scale
            zones["trunk"] = (y - reach, y + reach, step)

        def refine(sculpt, rings):
            zone = None if sculpt.head else zones.get(sculpt.part)
            if not zone:
                return rings
            low, high, step = zone
            out = [rings[0]]
            for a, b in zip(rings, rings[1:]):
                ya, yb = (sum(q[2] for q in ring) / len(ring) for ring in (a, b))
                cuts = [low + step * k for k in range(int((high - low) / step) + 1)]
                inside = sorted((c for c in cuts if min(ya, yb) + 3 < c < max(ya, yb) - 3), reverse=yb < ya)
                for c in inside:
                    t = (c - ya) / (yb - ya)
                    out.append([tuple(u + (v - u) * t for u, v in zip(q, r)) for q, r in zip(a, b)])
                out.append(b)
            return out
        return refine
