"""Draw flat 2D stick-figure characters (white round head, thick outline) as PNGs.

Each character gets one PNG per expression. Drawn at 2x and downscaled for clean edges.
"""
import math, os
from PIL import Image, ImageDraw

S = 2                      # supersample factor
W, H = 600, 1000           # final size
OUT = os.path.join(os.path.dirname(__file__), "assets", "chars")
K = (20, 20, 24, 255)      # outline black
WHITE = (250, 250, 250, 255)
LW = 13                    # main outline width


def p(*v):
    return [x * S for x in v]


class Canvas:
    def __init__(self):
        self.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, w, fill=K):
        self.d.line(p(*pts), fill=fill, width=int(w * S), joint="curve")
        for x, y in zip(pts[::2], pts[1::2]):        # round caps
            self.dot(x, y, w / 2, fill)

    def dot(self, x, y, r, fill=K):
        self.d.ellipse(p(x - r, y - r, x + r, y + r), fill=fill)

    def ellipse(self, box, fill=None, w=0, outline=K):
        self.d.ellipse(p(*box), fill=fill, outline=outline if w else None, width=int(w * S))

    def rrect(self, box, r, fill, w=LW):
        self.d.rounded_rectangle(p(*box), radius=r * S, fill=fill, outline=K, width=int(w * S))

    def arc(self, box, a0, a1, w=9):
        self.d.arc(p(*box), a0, a1, fill=K, width=int(w * S))

    def poly(self, pts, fill, w=0):
        self.d.polygon(p(*pts), fill=fill, outline=K if w else None, width=int(w * S))

    def save(self, name):
        self.im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


HX, HY, HR = 300, 245, 175     # head centre / radius


def body(c, color, arms="down", prop=None):
    # legs
    c.line([262, 700, 252, 955], 9); c.dot(248, 958, 15)
    c.line([338, 700, 348, 955], 9); c.dot(352, 958, 15)
    # arms (drawn under body)
    if arms == "down":
        c.line([215, 520, 150, 690], 9); c.dot(148, 695, 16)
        c.line([385, 520, 450, 690], 9); c.dot(452, 695, 16)
    elif arms == "raise_r":      # right hand (viewer's right) raised near face holding a prop
        c.line([215, 520, 150, 690], 9); c.dot(148, 695, 16)
        c.line([385, 520, 500, 470, 520, 360], 9); c.dot(522, 352, 16)
    elif arms == "hips":
        c.line([215, 520, 140, 600, 205, 650], 9)
        c.line([385, 520, 460, 600, 395, 650], 9)
    c.rrect([195, 395, 405, 720], 100, color)
    if prop == "diamond":
        diamond(c, 522, 300, 62)


def diamond(c, x, y, s):
    top = [x - s, y - s * .3, x - s * .5, y - s * .8, x + s * .5, y - s * .8, x + s, y - s * .3]
    c.poly(top + [x, y + s], (90, 205, 255, 255), 7)
    c.line([x - s, y - s * .3, x + s, y - s * .3], 5)
    c.line([x - s * .5, y - s * .8, x - s * .2, y - s * .3, x, y + s], 4)
    c.line([x + s * .5, y - s * .8, x + s * .2, y - s * .3, x, y + s], 4)
    c.poly([x - s * .35, y - s * .65, x - s * .15, y - s * .65, x - s * .3, y - s * .4], (230, 250, 255, 255))


def head(c):
    c.ellipse([HX - HR, HY - HR, HX + HR, HY + HR], fill=WHITE, w=LW)


def eyes(c, kind, ex=62, ey=255):
    L, R = HX - ex, HX + ex
    if kind == "dot":
        for x in (L, R): c.ellipse([x - 13, ey - 18, x + 13, ey + 18], fill=K)
    elif kind == "blink":
        for x in (L, R): c.line([x - 18, ey, x + 18, ey], 8)
    elif kind == "half":            # smug half-lidded
        for x in (L, R):
            c.d.chord(p(x - 20, ey - 18, x + 20, ey + 22), 0, 180, fill=K)
            c.line([x - 24, ey + 1, x + 24, ey + 1], 7)
    elif kind == "wide":
        for x in (L, R):
            c.ellipse([x - 32, ey - 34, x + 32, ey + 34], fill=WHITE, w=8)
            c.dot(x, ey + 4, 11)
    elif kind == "wink":            # left open, right closed arc
        c.ellipse([L - 13, ey - 18, L + 13, ey + 18], fill=K)
        c.arc([R - 22, ey - 18, R + 22, ey + 14], 200, 340, 8)
    elif kind == "happy":
        for x in (L, R): c.arc([x - 22, ey - 6, x + 22, ey + 30], 200, 340, 8)


def brows(c, kind, ey=255):
    L, R = HX - 62, HX + 62
    y = ey - 58
    if kind == "flat":
        c.line([L - 30, y, L + 26, y], 12); c.line([R - 26, y, R + 30, y], 12)
    elif kind == "smug":            # left low & angled, right raised
        c.line([L - 30, y + 2, L + 26, y + 10], 12); c.line([R - 26, y - 22, R + 30, y - 14], 12)
    elif kind == "high":
        c.line([L - 28, y - 28, L + 24, y - 34], 11); c.line([R - 24, y - 34, R + 28, y - 28], 11)
    elif kind == "angry":
        c.line([L - 30, y - 8, L + 26, y + 12], 13); c.line([R - 26, y + 12, R + 30, y - 8], 13)


def mouth(c, kind, my=335):
    if kind == "none":
        return
    if kind == "line":
        c.line([HX - 26, my, HX + 26, my], 8)
    elif kind == "smirk":
        c.arc([HX - 10, my - 40, HX + 50, my + 6], 20, 120, 8)
    elif kind == "grin":
        c.d.chord(p(HX - 55, my - 40, HX + 55, my + 40), 0, 180, fill=K)
        c.d.chord(p(HX - 40, my - 30, HX + 40, my + 18), 0, 180, fill=WHITE)
    elif kind == "O":
        c.ellipse([HX - 22, my - 22, HX + 22, my + 30], fill=K)
    elif kind == "smile":
        c.arc([HX - 40, my - 40, HX + 40, my + 12], 25, 155, 8)


# ---------------- characters ----------------

def guard_extras(c, smug=False):
    # cap: crown + brim + badge
    c.d.chord(p(HX - 160, HY - 210, HX + 160, HY - 10), 180, 360, fill=(52, 62, 82, 255), outline=K, width=LW * S)
    c.rrect([HX - 185, HY - 118, HX + 185, HY - 86], 16, (40, 48, 64, 255), w=10)
    star(c, HX, HY - 150, 24)
    # square mustache
    c.rrect([HX - 52, 296, HX + 52, 318], 8, K, w=1)


def star(c, x, y, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * .45
        pts += [x + rr * math.cos(a), y + rr * math.sin(a)]
    c.poly(pts, (245, 200, 50, 255), 4)


def guard_body(c, arms="down", prop=None):
    body(c, (60, 72, 96, 255), arms, prop)
    c.d.rectangle(p(203, 640, 397, 664), fill=K)                 # belt
    c.rrect([288, 637, 312, 667], 4, (245, 200, 50, 255), w=4)   # buckle
    star(c, 250, 480, 18)                                          # chest badge
    c.line([300, 420, 300, 630], 4)                                # shirt seam


def thief_extras(c):
    # beanie
    c.d.chord(p(HX - 168, HY - 190, HX + 168, HY + 40), 180, 360, fill=(30, 30, 36, 255), outline=K, width=LW * S)
    c.rrect([HX - 176, HY - 98, HX + 176, HY - 62], 14, (44, 44, 52, 255), w=10)
    # eye mask band
    c.rrect([HX - 172, 222, HX + 172, 290], 30, (25, 25, 30, 255), w=6)


def thief_body(c, arms="down", prop=None):
    body(c, (34, 34, 40, 255), arms, prop)
    for y in (470, 540, 610):                                     # grey stripes
        c.d.rectangle(p(205, y, 395, y + 22), fill=(120, 120, 130, 255))


def make(name, extras, bod, eye, brow, mth, arms="down", prop=None, mask=False):
    c = Canvas()
    bod(c, arms, prop)
    head(c)
    extras(c)
    if mask:     # eyes inside the mask need white holes
        for x in (HX - 62, HX + 62):
            c.ellipse([x - 34, 228, x + 34, 284], fill=WHITE, w=0)
    eyes(c, eye)
    brows(c, brow)
    mouth(c, mth)
    c.save(name)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    g = (guard_extras, guard_body)
    make("guard_neutral", *g, "dot", "flat", "none")
    make("guard_blink", *g, "blink", "flat", "none")
    make("guard_smug", *g, "half", "smug", "smirk", arms="hips")
    make("guard_smug_blink", *g, "blink", "smug", "smirk", arms="hips")
    make("guard_wink_diamond", *g, "wink", "smug", "smirk", arms="raise_r", prop="diamond")
    t = (thief_extras, thief_body)
    make("thief_sneaky", *t, "half", "smug", "smirk", mask=True)
    make("thief_sneaky_blink", *t, "blink", "smug", "smirk", mask=True)
    make("thief_grin_diamond", *t, "wide", "high", "grin", arms="raise_r", prop="diamond", mask=True)
    print("ok")
