# Motion-graphics toolkit for the news edit (PIL + numpy), 1920x1080 @ 25 fps.
import math, os, json, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1920, 1080, 25
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'img')
FR = os.path.join(ROOT, 'frames')
FD = '/usr/share/fonts/opentype/inter/'

NAVY = (8, 16, 30); NAVY2 = (18, 36, 64); RED = (212, 32, 40); GOLD = (244, 184, 60)
WHITE = (255, 255, 255); GREY = (150, 162, 182); DIM = (70, 86, 112)
LIKUD = (36, 92, 196); ALLY = (110, 160, 235); YASHAR = (0, 178, 160); OPP = (90, 210, 190); ARAB = (196, 132, 70)


@functools.lru_cache(None)
def F(w, size):
    name = {'black': 'InterDisplay-Black', 'xb': 'InterDisplay-ExtraBold', 'bold': 'InterDisplay-Bold',
            'semi': 'Inter-SemiBold', 'med': 'Inter-Medium', 'reg': 'Inter-Regular', 'it': 'Inter-Italic',
            'bit': 'InterDisplay-BoldItalic'}[w]
    return ImageFont.truetype(FD + name + '.otf', size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def eo(x):  # ease out cubic
    x = clamp(x); return 1 - (1 - x) ** 3


def eio(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def prog(t, a, d=0.5):
    return eo((t - a) / d)


# ---------- background ----------
@functools.lru_cache(None)
def _bg_base(kind='navy'):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W * 0.62) / W) ** 2 + ((y - H * 0.38) / H) ** 2)
    g = np.clip(1 - r * 1.25, 0, 1)[..., None]
    c1 = np.array(NAVY, np.float32); c2 = np.array(NAVY2, np.float32)
    img = c1 + (c2 - c1) * g
    # fine grid
    grid = ((x % 60 < 1) | (y % 60 < 1)).astype(np.float32)[..., None]
    img = img + grid * 7
    # vignette
    v = np.clip(1 - (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2) * 1.1, 0.55, 1)[..., None]
    return np.clip(img * v, 0, 255).astype(np.uint8)


def bg(t=0, kind='navy'):
    a = _bg_base(kind).copy()
    # slow light sweep
    xs = int((t * 60) % (W + 800)) - 400
    x0, x1 = max(0, xs - 300), min(W, xs + 300)
    if x1 > x0:
        prof = np.cos(np.linspace(-math.pi / 2, math.pi / 2, 600))[(x0 - (xs - 300)):(x1 - (xs - 300))]
        a[:, x0:x1] = np.clip(a[:, x0:x1].astype(np.int16) + (prof * 10).astype(np.int16)[None, :, None], 0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    return im


# ---------- primitives ----------
def text(d, xy, s, font, fill=WHITE, anchor='la', alpha=1.0, **kw):
    if alpha <= 0: return
    fill = tuple(fill[:3]) + (int(255 * clamp(alpha)),)
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw)


def overlay(base, layer):
    base.alpha_composite(layer) if base.mode == 'RGBA' else base.paste(layer, (0, 0), layer)


def new_layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


@functools.lru_cache(None)
def photo(name, folder=IMG):
    p = os.path.join(folder, name)
    return Image.open(p).convert('RGB')


def cover(im, w, h, zoom=1.0, fx=0.5, fy=0.4):
    """Crop-to-fill with zoom and focal point, subpixel via affine transform."""
    sw, sh = im.size
    s = max(w / sw, h / sh) * zoom
    cw, ch = w / s, h / s
    cx = clamp(fx * sw, cw / 2, sw - cw / 2); cy = clamp(fy * sh, ch / 2, sh - ch / 2)
    x0, y0 = cx - cw / 2, cy - ch / 2
    return im.transform((w, h), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), resample=Image.BICUBIC)


def circle_photo(im, size, fx=0.5, fy=0.32, zoom=1.0, ring=GOLD, ring_w=6):
    c = cover(im, size, size, zoom, fx, fy).convert('RGBA')
    m = Image.new('L', (size * 2, size * 2), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size * 2 - 1, size * 2 - 1), fill=255)
    c.putalpha(m.resize((size, size), Image.LANCZOS))
    if ring:
        out = Image.new('RGBA', (size + ring_w * 2, size + ring_w * 2), (0, 0, 0, 0))
        dd = ImageDraw.Draw(out); dd.ellipse((0, 0, size + ring_w * 2 - 1, size + ring_w * 2 - 1), fill=ring + (255,))
        out.alpha_composite(c, (ring_w, ring_w)); return out
    return c


def shadow(layer, radius=18, op=150):
    a = layer.split()[-1].filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: v * op // 255))
    return sh


def kicker(d, x, y, s, alpha=1, col=RED):
    f = F('xb', 30)
    w = f.getlength(s)
    d.rectangle((x, y, x + w + 36, y + 50), fill=col + (int(255 * alpha),))
    text(d, (x + 18, y + 25), s, f, WHITE, 'lm', alpha)


def source_tag(d, s, alpha=1, right=True):
    f = F('semi', 22)
    w = f.getlength(s)
    x = W - 60 - w if right else 60
    d.rounded_rectangle((x - 14, H - 82, x + w + 14, H - 46), 6, fill=(0, 0, 0, int(150 * alpha)))
    text(d, (x, H - 64), s, f, (230, 230, 235), 'lm', alpha)


# ---------- reusable overlays for video shots (static PNGs) ----------
def credit_png(s, path):
    L = new_layer(); d = ImageDraw.Draw(L); source_tag(d, s); L.save(path)


def lower_third_png(name, role, path, accent=RED):
    L = new_layer(); d = ImageDraw.Draw(L)
    fn, fr = F('black', 50), F('med', 30)
    w = max(fn.getlength(name), fr.getlength(role)) + 80
    x, y = 90, H - 250
    d.rectangle((x, y, x + 12, y + 132), fill=accent + (255,))
    d.rectangle((x + 12, y, x + 12 + w, y + 78), fill=(255, 255, 255, 245))
    d.rectangle((x + 12, y + 78, x + 12 + w, y + 132), fill=NAVY + (235,))
    text(d, (x + 40, y + 40), name, fn, NAVY, 'lm')
    text(d, (x + 40, y + 105), role, fr, WHITE, 'lm')
    L.save(path)
    return int(x + 12 + w + 20)


def badge_png(big, small, path, col=RED, pos='tr'):
    L = new_layer(); d = ImageDraw.Draw(L)
    fb, fs = F('black', 64), F('xb', 28)
    w = max(fb.getlength(big), fs.getlength(small)) + 64
    x = W - 90 - w if pos == 'tr' else 90
    y = 90
    d.rectangle((x, y, x + w, y + 150), fill=NAVY + (230,))
    d.rectangle((x, y, x + w, y + 10), fill=col + (255,))
    text(d, (x + 32, y + 62), big, fb, WHITE, 'lm')
    text(d, (x + 32, y + 118), small, fs, GOLD, 'lm')
    L.save(path)


def topline_png(s, path, col=RED):
    """Big kinetic-style headline bar near the bottom."""
    L = new_layer(); d = ImageDraw.Draw(L)
    f = F('black', 58)
    lines = wrap(s, f, 1500)
    y = H - 140 - 76 * len(lines)
    for i, ln in enumerate(lines):
        w = f.getlength(ln)
        d.rectangle((90, y + i * 76, 90 + w + 50, y + i * 76 + 72), fill=(col if i == 0 else NAVY) + (240,))
        text(d, (115, y + i * 76 + 36), ln, f, WHITE, 'lm')
    L.save(path)
