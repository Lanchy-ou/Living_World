"""Draw the CH-02 face paint strips for Leo and Hana as flat shapes.

Each strip holds five tiles: calm, happy, hungry, tired and worried. A tile spans 200 by
180 sheet pixels of the cheek surface, with the chin on its lower edge, like the CH-01
strips. The committed PNG files are the source of record; this script needs Pillow in the
host Python and is only run to change them.
"""

import math
import re
from pathlib import Path

from PIL import Image, ImageDraw

PAINT = Path(__file__).resolve().parent / "paint"
MOODS = ("calm", "happy", "hungry", "tired", "worried")
TILE, FINE = 384, 4
FACES = {
    "leo": dict(eye_y=100, spacing=30, mouth_y=146, eye=(7.4, 15.5), brow=7.6, lashes=False,
                ink="2A1A15", glint="FFF6E6", blush="D06A4E", shade="7C4428",
                mouth="D9705C", tear="D3E7EE", tear_line="3D2A22"),
    "hana": dict(eye_y=111, spacing=30, mouth_y=155, eye=(6.3, 15), brow=4.4, lashes=True,
                 ink="3A2620", glint="FFFAED", blush="E0806C", shade="C48C6E",
                 mouth="C8705E", tear="C9DEE4", tear_line="6B5C55"),
}


def outline(path, steps=28):
    """Points of an SVG path that uses M, L, l, Q and Z."""
    points = []
    for command, text in re.findall(r"([MLlQZ])([^MLlQZ]*)", path):
        n = [float(v) for v in re.findall(r"-?\d+\.?\d*", text)]
        if command == "Z":
            points.append(points[0])
        elif command in "ML":
            points.append((n[0], n[1]))
        elif command == "l":
            points.append((points[-1][0] + n[0], points[-1][1] + n[1]))
        elif command == "Q":
            (x0, y0), (cx, cy, x1, y1) = points[-1], n
            for i in range(1, steps + 1):
                t = i / steps
                points.append(((1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1,
                               (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1))
    return points


class Tile:
    """One expression, drawn in sheet pixels around a movable, mirrorable origin."""

    def __init__(self):
        self.image = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
        self.origin, self.mirror = (100, 0), 1

    def place(self, points):
        ox, oy = self.origin
        return [((ox + self.mirror * x) * TILE / 200 * FINE, (oy + y) * TILE / 180 * FINE)
                for x, y in points]

    def lay(self, draw_shape, color):
        mask = Image.new("L", (TILE * FINE, TILE * FINE), 0)
        draw_shape(ImageDraw.Draw(mask))
        layer = Image.new("RGBA", (TILE, TILE), tuple(bytes.fromhex(color)) + (0,))
        layer.putalpha(mask.resize((TILE, TILE), Image.BOX))
        self.image.alpha_composite(layer)

    def fill(self, path, color):
        self.lay(lambda draw: draw.polygon(self.place(outline(path)), fill=255), color)

    def stroke(self, path, weight, color):
        rx, ry = weight / 2 * TILE / 200 * FINE, weight / 2 * TILE / 180 * FINE
        points = self.place(outline(path, steps=120))
        dense = []
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            count = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2))
            dense.extend((x0 + (x1 - x0) * i / count, y0 + (y1 - y0) * i / count) for i in range(count))
        dense.append(points[-1])

        def pen(draw):
            for x, y in dense:
                draw.ellipse((x - rx, y - ry, x + rx, y + ry), fill=255)
        self.lay(pen, color)

    def oval(self, x, y, rx, ry, color):
        ring = [(x + rx * math.cos(math.tau * i / 96), y + ry * math.sin(math.tau * i / 96)) for i in range(96)]
        self.lay(lambda draw: draw.polygon(self.place(ring), fill=255), color)


def face(name, mood):
    f = FACES[name]
    ink = f["ink"]
    bold = name == "leo"
    tile = Tile()
    for side in (-1, 1):
        # Local +x points toward the nose.
        tile.origin, tile.mirror = (100 + side * f["spacing"], f["eye_y"]), -side
        brow = {"calm": "M-13,-30 Q-1,-32 11,-27" if bold else "M-13,-31 Q-2,-34 11,-32",
                "happy": "M-12,-31 Q-2,-37 10,-33",
                "hungry": "M-13,-23 Q0,-24 11,-34",
                "tired": "M-12,-24 L11,-23",
                "worried": "M-13,-28 Q-1,-27 11,-40"}[mood]
        tile.stroke(brow, f["brow"] * (.8 if mood == "happy" else 1), ink)
        if mood == "happy":
            tile.stroke("M-12,3 Q-1,-15 11,3", 4.8, ink)
            for x in (-22, -16, -10):
                tile.stroke(f"M{x},19 l-3,5", 2.8, f["blush"])
        elif mood in ("hungry", "tired"):
            lid = 2 if mood == "tired" else -2
            tile.fill(f"M-8,{lid} Q-7,15 0,15 Q7,14 8,{lid} Z", ink)
            tile.stroke(f"M-11,{lid} L10,{lid - (3 if mood == 'hungry' else 0)}", 3.6, ink)
            if mood == "tired":
                tile.stroke("M-6,19 Q0,24 6,19", 2.2, f["shade"])
        else:
            rx, ry = f["eye"]
            tile.oval(0, 0, rx, ry, ink)
            tile.oval(1.1, -6.3, 2.4, 3.8, f["glint"])
            if f["lashes"]:
                tile.stroke("M-10,-13 Q-7,-9 -4,-13 Q1,-18 5,-12", 3.2, ink)
    tile.origin, tile.mirror = (100, f["mouth_y"]), 1
    if mood == "calm":
        tile.stroke("M-13,-2 Q1,7 13,-3" if bold else "M-11,-1 Q0,5 11,-1", 3.2 if bold else 2.8, ink)
    if mood == "happy":
        smile = "M-15,-4 Q0,-3 15,-4 Q12,12 0,13 Q-12,12 -15,-4 Z"
        tile.fill(smile, f["mouth"])
        tile.stroke(smile, 2.6, ink)
    if mood == "hungry":
        tile.stroke("M-8,5 Q0,-1 8,5", 3.4, ink)
    if mood == "tired":
        tile.oval(0, 3, 6.2, 4.6, ink)
        tile.oval(.6, 4.6, 3.6, 2, f["mouth"])
    if mood == "worried":
        tile.stroke("M-12,5 Q-8,-4 -2,0 Q2,3 5,0 Q10,-4 13,4", 3.3, ink)
        bead = "M53,-63 Q51,-54 48,-49 Q45,-38 53,-38 Q62,-38 58,-49 Z"
        tile.fill(bead, f["tear"])
        tile.stroke(bead, 1.8, f["tear_line"])
    return tile.image


def main():
    for name in FACES:
        strip = Image.new("RGBA", (len(MOODS) * TILE, TILE), (0, 0, 0, 0))
        for i, mood in enumerate(MOODS):
            strip.paste(face(name, mood), (i * TILE, 0))
        strip.save(PAINT / f"{name}-paint.png", optimize=True)


if __name__ == "__main__":
    main()
