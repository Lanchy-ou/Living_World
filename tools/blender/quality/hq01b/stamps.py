"""Press, cut and pigment continuous slabs. All tool dimensions are in tiles."""

import numpy as np

from relief import bake

SIZE = 2048
ROOF = (3.22, 1.68)
ROWS = 7
LAP = ROOF[1] / ROWS
BLUE = "37758A"


def rgb(hexcode):
    return np.array(list(bytes.fromhex(hexcode)), np.float32)


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def tint(a, b, t):
    return a + (b-a)*t[..., None]


def jitter(x, y):
    return np.sin(x*42.13 + y*77.31 + 7309)*np.cos(32.3*x - 13.5*y)


def comb(x, y):
    """A low thumb hollow with a finer, broken comb drag inside."""
    a = 53*x + 5*np.sin(5*y+2*x) + 1.7*np.cos(16*y+2*x)
    brush = np.sin(a*3.5 + .35*np.sin(a*2.37))
    return (np.cos(a) + np.sin(33*y-8*x) + .48*brush*np.cos(a*2.3+21*y)) / 2.48


def toe(x, row):
    pitch = ROOF[0]/13
    f = x/pitch + .5*(row % 2) + .034*np.sin(8*x+2*row) + .014*np.cos(17*x)
    col = np.floor(f)
    across = (f-col)*2-1
    return across, col, (.052*abs(across)**2.6 + .008*jitter(col, row)
                         + .003*np.sin(39*x+row))


def scales(x, y, version):
    # A knife follows the toe of the next course. The blade runs almost
    # vertically down through the foot before flaring out into its shadow.
    row = np.floor(y/LAP)
    row -= y < row*LAP + toe(x, row)[2]
    cross, col, start = toe(x, row)
    t = y-row*LAP-start
    end = (row+1)*LAP + toe(x, row+1)[2] - y
    hand = jitter(col, row)
    joint = (.5-.5*abs(cross)) * ROOF[0]/13 + .0017*np.sin(60*y+col)
    lip = smooth(-.001, .013, t)
    groove = smooth(.0008, .013, joint)
    taper = np.clip(t/(LAP+.025), 0, 1)
    bevel = .006*smooth(.025, .008, t)
    cut = .011*smooth(.025, 0, end)
    brush = comb(x, y)
    h = .002 + lip*groove*(.059 - .034*taper + .005*hand - .006*cross**2
                           - bevel - cut + .0018*brush)
    # Two dragged grooves just inside the lip. A few tiles bear a shell stamp.
    score = np.exp(-((t-.034)/.0037)**2) * smooth(.91, .62, abs(cross))
    dx, dy = cross*.124, t-.073
    stamp = (hand > .69)*smooth(.042, .036, np.hypot(dx, dy))
    fan = stamp*(.5+.5*np.cos(18*np.arctan2(dx, dy+.037))) * smooth(-.029, .005, dy)
    if version >= 2:
        h -= groove*(.002*score + .0038*fan)
    value = jitter(col+2, row+7)
    hue = np.clip(.51 + .37*hand + .17*value + .12*np.sin(x*3-y*2), 0, 1)
    blue = tint(rgb("284967"), rgb("50949B"), hue)
    coat = (.99 + .10*brush + .055*value - .16*taper
            + .10*smooth(.06, .012, t) - .16*fan)
    ink = smooth(.002, .014, joint)*smooth(-.003, .012, t)*smooth(-.003, .027, end)
    return h, tint(rgb("192D42"), blue*coat[..., None], ink), .64+.10*brush-.08*hand


def glass(x, y):
    """Honey under a translucent-looking slip, with a reserved highlight."""
    u, v = x/.238, y/.287
    # A dragged thumb leaves a ridge of thicker amber next to the putty.
    rim = smooth(.0, .092, np.minimum.reduce([u, 1-u, v, 1-v]))
    glow = np.exp(-3*((u-.48)**2+(v-.17)**2))
    hi = np.exp(-((u-.19+.12*v)/.035)**2 - ((v-.75)/.21)**4)
    fleck = np.exp(-((u-.134)/.036)**2 - ((v-.455)/.032)**2)
    slip = tint(rgb("E88D36"), rgb("FFF3AB"), glow)
    warm = tint(rgb("9B4725"), slip, .42+.58*rim)
    h = .006*rim+.004*np.sin(u*np.pi)*np.sin(v*np.pi)+.0005*comb(x, y)
    return h, tint(warm, rgb("FFFBD7"), hi+fleck), .42-.085*glow


def roll(x, y):
    """Throwing lines and a double collar on a curved section of ridge."""
    a = x+.0011*np.sin(44*y)+.0015*np.sin(89*y+2*x)
    cut = np.exp(-((a-.047)/.004)**2) + np.exp(-((a-.063)/.003)**2)
    tooth = comb(x*.61, y*.37)
    h = .003*tooth-.0022*cut+.0009*np.cos(a*253)
    slip = tint(rgb("2A526C"), rgb("488691"), .44+.15*tooth+.28*np.sin(10*y+.22))
    return h, tint(slip, rgb("122E45"), cut*.63), .61+.055*tooth


def tread(x, y):
    # Score a repeating wave, then rub it thin where feet turn in the middle.
    pressure = .46+.54*smooth(.08, .32, abs(x-.56))
    wave = np.sin(2*np.pi*x/.14)
    line = np.exp(-((y-.056-.013*wave)/.004)**2)
    lip = np.exp(-((y-.026)/.004)**2) + np.exp(-((y-.086)/.004)**2)
    mark = (line+.64*lip)*pressure
    grain = comb(x*1.8, y*1.3)
    rock = tint(rgb("B68965"), rgb("E1C39E"), .55+.29*grain+.1*comb(y, x))
    edge = smooth(0, .018, np.minimum.reduce([x, 1.12-x, y, .222-y]))
    h = (.009 + .0013*grain - .004*mark)*edge
    return h, tint(rock, rgb("774638"), mark), .79-.05*grain


def boards(x, y, kind):
    width, pitch, dark, light, seam = {
        "siding": (3, 3/19, "D49459", "FFE4AC", "844829"),
        "shutter": (.17, .085, "27645F", "60AB94", "1D4749"),
        "door": (.66, .11, "B43E2C", "E86C40", "6C251F"),
        "beam": (3.2, .16, "643323", "A46239", "46291E"),
    }[kind]
    if kind == "beam":
        x, y = y, x
    f = x/pitch + .014*np.sin(y*12 + x*7) + .008*np.cos(y*21+x*19)
    col = np.floor(f)
    across = f-col-.5
    distance = (.5-abs(across))*pitch
    cut = smooth(.001, .009, distance)
    # Carry the grain around a knot, leaving quiet space between the marks.
    dy = (y-.68-.52*jitter(col, 1))*.47
    dx = across*pitch+.022*jitter(col, 2)
    knot = np.hypot(dx, dy)
    wave = x*290 + 1.8*np.sin(y*7+col) + 1.1*np.cos(y*15 + x*27) + 9*np.exp(-500*knot*knot)
    grain = np.cos(wave)*np.sin(x*49+7*y)**4
    whorl = np.exp(-1050*knot*knot)*np.cos(515*knot)
    brush = comb(x, y)
    h = cut*(.012+.0017*brush+.001*grain-.002*whorl+.002*jitter(col, 0))
    stain = np.clip(.53+.26*jitter(col, 3) + .09*brush + .15*grain - .24*whorl, 0, 1)
    wood = tint(rgb(dark), rgb(light), stain)
    return h, tint(rgb(seam), wood, cut), .77-.063*grain


def stones(x, y, brick):
    pitch = .225 if brick else .32
    course = .119 if brick else .24
    rub = comb(x, y)
    v = (y+.003*rub+.004*np.sin(x*16))/course
    row = np.floor(v)
    u = (x+.004*rub+.005*np.cos(22*y+x*31))/pitch+.5*(row % 2)
    col = np.floor(u)
    # Rounded-rectangle signed distances preserve a flat plane in each stone.
    r = .019 if brick else .045
    a = r-(.5-abs(u-col-.5))*pitch
    b = r-(.5-abs(v-row-.5))*course
    d = r - np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - np.minimum(np.maximum(a, b), 0)
    cut = smooth(.001, .018 if brick else .028, d)
    mix = jitter(col+7, row)
    h = cut*(.022+.005*mix+.0027*rub)
    lo, hi = ("99513E", "EA9765") if brick else ("76605C", "C8AB87")
    pigment = tint(rgb(lo), rgb(hi), .5+.46*mix+.09*rub)
    return h, tint(rgb("775346" if brick else "53403A"), pigment, cut), .84-.06*rub


# Atlas rectangles include a half-texel centre and an eight-texel bleed.
CHARTS = {
    "roof": ((0, 0, 1536, 800), ROOF),
    "door": ((1536, 0, 512, 800), (.66, 1.24)),
    "siding": ((0, 800, 1280, 592), (3, 1.36)),
    "brick": ((1280, 800, 768, 336), (1.44, .595)),
    "stone": ((1280, 1136, 768, 160), (3, .24)),
    "shutter": ((1280, 1296, 160, 608), (.17, .72)),
    "beam": ((0, 1392, 1280, 96), (3.2, .16)),
    "glass": ((1456, 1632, 224, 256), (.238, .287)),
    "roll": ((1696, 1504, 336, 528), (.328, .53)),
    "tread": ((1456, 1312, 592, 160), (1.12, .222)),
}


def grid(name, cols=None, rows=None):
    (_, _, w, h), (width, length) = CHARTS[name]
    return np.meshgrid(np.linspace(0, width, cols or w-16, dtype=np.float32),
                       np.linspace(0, length, rows or h-16, dtype=np.float32))


def uv(name, x, y):
    (a, b, w, h), (width, length) = CHARTS[name]
    return np.stack((a+8.5+x*(w-17)/width, b+8.5+y*(h-17)/length), -1)/SIZE


class Atlas:
    def __init__(self, version, block=False):
        self.maps = {}
        for name, color in [("slip", (255, 255, 255)), ("normal", (128, 128, 255)),
                            ("orm", (255, 198, 0)), ("curvature", (128, 128, 128))]:
            self.maps[name] = np.full((SIZE, SIZE, 3), color, np.uint8)
        self.chips = {}
        self.height = {}
        if block:
            return
        rng = np.random.default_rng(7309)
        for name, ((a, b, w, h), (width, length)) in CHARTS.items():
            x, y = grid(name)
            if name == "roof":
                height, color, rough = scales(x, y, version)
            elif name == "roll":
                height, color, rough = roll(x, y)
            elif name == "glass":
                height, color, rough = glass(x, y)
            elif name == "tread":
                height, color, rough = tread(x, y)
            elif name in ("stone", "brick"):
                height, color, rough = stones(x, y, name == "brick")
            else:
                height, color, rough = boards(x, y, name)
            tooth = rng.standard_normal(x.shape, dtype=np.float32)
            height = height + (.00005 if name == "glass" else .00019)*tooth
            if name == "brick":
                height[:, -1] = height[:, 0]
            self.height[name] = height
            n, ao, k = bake(height, width, length, None)
            # Pigment collects in incisions. AO stays separate from colour.
            col = color*(1 + .26*k[..., None]) + 1.8*tooth[..., None]
            orm = np.stack((ao, rough+.022*tooth, x*0), -1)
            for key, data in (("slip", col), ("orm", 255*orm), ("normal", 127.5*(n+1)),
                              ("curvature", 127.5*(k[..., None]+1))):
                patch = np.pad(data.clip(0, 255).round().astype(np.uint8),
                               ((8, 8), (8, 8), (0, 0)), mode="edge")
                self.maps[key][b:b+h, a:a+w] = patch

    def swatch(self, code):
        if code not in self.chips:
            j = len(self.chips)
            a, b = (j % 20)*64, 1504+(j//20)*64
            assert b+64 <= SIZE
            self.maps["slip"][b:b+64, a:a+64] = rgb(code)
            gloss = 104 if code in ("FFCD67", "FFE495", "DE9534", "FFE7A9") else 186
            self.maps["orm"][b:b+64, a:a+64, 1] = gloss
            self.chips[code] = ((a+32)/SIZE, (b+32)/SIZE)
        return self.chips[code]
