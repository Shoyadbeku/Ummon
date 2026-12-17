"""Drawing helpers: text sprites, rounded photo cards, shadows, compositing (numpy/OpenCV)."""

import functools
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_DIRS = ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter",
             os.path.join(os.path.dirname(__file__), "..", "data", "fonts")]
FONT_FILES = {"black": ["InterDisplay-Black.otf", "Inter-Black.otf", "InterDisplay-ExtraBold.otf"],
              "bold": ["InterDisplay-Bold.otf", "Inter-Bold.otf", "Inter-Bold.ttf"],
              "semibold": ["Inter-SemiBold.otf", "Inter-SemiBold.ttf"],
              "regular": ["Inter-Regular.otf", "Inter-Regular.ttf"]}
FALLBACK = {"black": "DejaVuSans-Bold.ttf", "bold": "DejaVuSans-Bold.ttf",
            "semibold": "DejaVuSans-Bold.ttf", "regular": "DejaVuSans.ttf"}


@functools.lru_cache(None)
def font(weight, size):
    for d in FONT_DIRS:
        for f in FONT_FILES[weight]:
            p = os.path.join(d, f)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + FALLBACK[weight], size)


def hex_bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def hex_rgb(h):
    b, g, r = hex_bgr(h)
    return (r, g, b)


def ease_out_cubic(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t) if t < 1 else 1.0


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def ease_out_back(t, s=1.4):
    t = min(1.0, max(0.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def _pil_to_bgra(im):
    a = np.array(im.convert("RGBA"))
    return a[:, :, [2, 1, 0, 3]].copy()


def text_sprite(text, size, weight="bold", color="#ffffff", spacing=0.0, shadow=True,
                stroke=0, stroke_color="#000000"):
    """Renders text to a BGRA sprite (with a soft drop shadow)."""
    f = font(weight, size)
    pad = int(size * 0.5) + stroke
    # Measure with letter spacing.
    widths = [f.getlength(c) for c in text]
    total = sum(widths) + spacing * size * max(0, len(text) - 1)
    asc, desc = f.getmetrics()
    w, h = int(math.ceil(total)) + 2 * pad, asc + desc + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for c, cw in zip(text, widths):
        d.text((x, pad), c, font=f, fill=hex_rgb(color) + (255,), stroke_width=stroke,
               stroke_fill=hex_rgb(stroke_color) + (255,))
        x += cw + spacing * size
    spr = _pil_to_bgra(im)
    if shadow:
        spr = add_shadow(spr, blur=max(3, size // 8), offset=(0, max(2, size // 18)), opacity=0.7)
    return spr


def add_shadow(spr, blur=12, offset=(0, 8), opacity=0.55, grow=None):
    """Adds a soft drop shadow behind a BGRA sprite; returns a bigger sprite."""
    grow = grow if grow is not None else blur * 2 + max(abs(offset[0]), abs(offset[1]))
    h, w = spr.shape[:2]
    out = np.zeros((h + 2 * grow, w + 2 * grow, 4), np.uint8)
    a = np.zeros((h + 2 * grow, w + 2 * grow), np.float32)
    a[grow + offset[1]: grow + offset[1] + h, grow + offset[0]: grow + offset[0] + w] = spr[:, :, 3] / 255.0
    a = cv2.GaussianBlur(a, (0, 0), blur) * opacity
    out[:, :, 3] = (a * 255).astype(np.uint8)
    blit_onto_sprite(out, spr, grow, grow)
    return out


def blit_onto_sprite(dst, src, x, y):
    """Alpha-composites a BGRA sprite onto a BGRA sprite (both straight alpha)."""
    h, w = src.shape[:2]
    d = dst[y:y + h, x:x + w].astype(np.float32)
    s = src.astype(np.float32)
    sa = s[:, :, 3:4] / 255.0
    da = d[:, :, 3:4] / 255.0
    oa = sa + da * (1 - sa)
    rgb = (s[:, :, :3] * sa + d[:, :, :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[y:y + h, x:x + w, :3] = rgb.astype(np.uint8)
    dst[y:y + h, x:x + w, 3] = (oa[:, :, 0] * 255).astype(np.uint8)


def blit(frame, spr, x, y, opacity=1.0):
    """Alpha-composites a BGRA sprite onto a BGR frame at integer (x, y), clipped."""
    if opacity <= 0.003:
        return
    H, W = frame.shape[:2]
    h, w = spr.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[:, :, 3:4].astype(np.float32) * (opacity / 255.0)
    roi = frame[y0:y1, x0:x1]
    roi[:] = (s[:, :, :3].astype(np.float32) * a + roi.astype(np.float32) * (1 - a)).astype(np.uint8)


def transform_sprite(spr, scale=1.0, angle=0.0):
    """Scales/rotates a BGRA sprite around its centre (returns a new sprite)."""
    if abs(scale - 1) < 1e-3 and abs(angle) < 1e-2:
        return spr
    h, w = spr.shape[:2]
    rad = math.radians(angle)
    nw = int(abs(w * scale * math.cos(rad)) + abs(h * scale * math.sin(rad))) + 2
    nh = int(abs(w * scale * math.sin(rad)) + abs(h * scale * math.cos(rad))) + 2
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    # Premultiply to avoid dark fringes.
    pm = spr.astype(np.float32)
    pm[:, :, :3] *= pm[:, :, 3:4] / 255.0
    out = cv2.warpAffine(pm, M, (max(1, nw), max(1, nh)), flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = out[:, :, 3:4]
    out[:, :, :3] = out[:, :, :3] * 255.0 / np.maximum(a, 1e-3)
    return np.clip(out, 0, 255).astype(np.uint8)


def blit_center(frame, spr, cx, cy, opacity=1.0, scale=1.0, angle=0.0):
    s = transform_sprite(spr, scale, angle)
    blit(frame, s, cx - s.shape[1] / 2, cy - s.shape[0] / 2, opacity)


def rounded_mask(w, h, r):
    m = np.zeros((h, w), np.uint8)
    r = int(min(r, w // 2, h // 2))
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1, cv2.LINE_AA)
    cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1, cv2.LINE_AA)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m


def cover(img, w, h, focus=(0.5, 0.4)):
    """Resizes/crops a BGR image to exactly w x h (like CSS object-fit: cover)."""
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    nw, nh = max(w, int(round(iw * s))), max(h, int(round(ih * s)))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x = int((nw - w) * focus[0])
    y = int((nh - h) * focus[1])
    return r[y:y + h, x:x + w]


_face = None


def face_focus(img):
    """Returns (fx, fy) in 0..1 for the main face (for portrait crops), or a default."""
    global _face
    try:
        if _face is None:
            _face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        s = 600 / max(g.shape)
        if s < 1:
            g = cv2.resize(g, None, fx=s, fy=s)
        faces = _face.detectMultiScale(g, 1.1, 5, minSize=(30, 30))
        if len(faces):
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
            return ((x + w / 2) / g.shape[1], (y + h / 2) / g.shape[0])
    except Exception:
        pass
    return (0.5, 0.3)


def crop_around(img, w, h, fx, fy):
    """cover() crop centred on a focus point (fractions of the image)."""
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    nw, nh = max(w, int(round(iw * s))), max(h, int(round(ih * s)))
    focus = (min(1, max(0, (fx * nw - w / 2) / max(1, nw - w))) if nw > w else 0.5,
             min(1, max(0, (fy * nh - h / 2) / max(1, nh - h))) if nh > h else 0.5)
    return cover(img, w, h, focus)


def photo_card(img, w, h, radius=28, border=0, border_color="#ffffff", focus=None, shadow=True):
    """A rounded-rectangle photo card (BGRA) with optional white border and shadow."""
    fx, fy = focus or (0.5, 0.4)
    inner = crop_around(img, w - 2 * border, h - 2 * border, fx, fy)
    card = np.zeros((h, w, 4), np.uint8)
    if border:
        card[:, :, :3] = hex_bgr(border_color)
        card[:, :, 3] = rounded_mask(w, h, radius)
        imask = rounded_mask(w - 2 * border, h - 2 * border, max(4, radius - border))
        sub = card[border:h - border, border:w - border]
        sub[imask > 0, :3] = inner[imask > 0]
    else:
        card[:, :, :3] = inner
        card[:, :, 3] = rounded_mask(w, h, radius)
    if shadow:
        card = add_shadow(card, blur=max(10, w // 28), offset=(0, max(8, w // 40)), opacity=0.6)
    return card


def pill(text, size, bg="#111418", fg="#ffffff", accent=None, weight="bold", pad=(0.62, 0.42),
         radius=None, alpha=235, spacing=0.02, sub=None, sub_size=None):
    """A rounded label (lower-third style) with optional accent bar and a second line."""
    f = font(weight, size)
    sf = font("semibold", sub_size or int(size * 0.6)) if sub else None

    def measure(fnt, t, sp):
        w = sum(fnt.getlength(c) for c in t) + sp * fnt.size * max(0, len(t) - 1)
        x0, y0, x1, y1 = fnt.getbbox("ÀÉgy" if t else "A")
        return w, y0, y1

    tw, ty0, ty1 = measure(f, text, spacing)
    lines_h = ty1 - ty0
    if sub:
        sw, sy0, sy1 = measure(sf, sub, 0)
        gap = int(size * 0.22)
        lines_h += gap + (sy1 - sy0)
        tw = max(tw, sw)
    px, py = int(size * pad[0]), int(size * pad[1])
    bar = int(size * 0.2) if accent else 0
    w, h = int(tw) + 2 * px + bar, int(lines_h) + 2 * py
    r = radius if radius is not None else int(min(h, size * 1.6) * 0.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=hex_rgb(bg) + (alpha,))
    if accent:
        d.rounded_rectangle((0, 0, bar * 2 + r, h - 1), r, fill=hex_rgb(accent) + (255,))
        d.rectangle((bar, 0, bar * 2 + r, h - 1), fill=hex_rgb(bg) + (alpha,))
    x = bar + px
    y = py - ty0
    for c in text:
        d.text((x, y), c, font=f, fill=hex_rgb(fg) + (255,))
        x += f.getlength(c) + spacing * size
    if sub:
        d.text((bar + px, py + (ty1 - ty0) + gap - sy0), sub, font=sf, fill=(201, 209, 217, 255))
    return add_shadow(_pil_to_bgra(im), blur=10, offset=(0, 6), opacity=0.5)


def _clip_sprite(s, w, h):
    return s[:max(1, h), :max(1, w)]


@functools.lru_cache(8)
def vignette(w, h, strength=0.55):
    y, x = np.ogrid[:h, :w]
    d = ((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2
    v = 1 - strength * np.clip(d / 2, 0, 1) ** 1.2
    return v.astype(np.float32)[:, :, None]


def apply_vignette(frame, strength=0.5):
    v = vignette(frame.shape[1], frame.shape[0], strength)
    np.multiply(frame, v, out=frame, casting="unsafe")
    return frame


def motion_blur(frame, amount, horizontal=True):
    """Directional blur used by whip-pan transitions (amount in pixels)."""
    k = int(amount)
    if k < 3:
        return frame
    small = cv2.resize(frame, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    k = max(3, k // 2) | 1
    kernel = np.zeros((k, k), np.float32)
    if horizontal:
        kernel[k // 2, :] = 1.0 / k
    else:
        kernel[:, k // 2] = 1.0 / k
    small = cv2.filter2D(small, -1, kernel, borderType=cv2.BORDER_REFLECT)
    return cv2.resize(small, (frame.shape[1], frame.shape[0]), interpolation=cv2.INTER_LINEAR)


def load_image(path, max_side=2400):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        try:
            im = Image.open(path)
            im = im.convert("RGBA")
            img = np.array(im)[:, :, [2, 1, 0, 3]]
        except Exception:
            return None
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:  # flatten transparency onto white (logos)
        a = img[:, :, 3:4].astype(np.float32) / 255
        img = (img[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
    s = max_side / max(img.shape[:2])
    if s < 1:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return img
