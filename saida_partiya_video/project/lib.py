# Rendering library: base sources (clip / photo / bg), overlays, graphics.
import subprocess, math, json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 25
ROOT = os.environ.get("UMMON_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "work")))  # src/yt, src/tg, src/geo, audio
YT = ROOT + "/src/yt/"
TG = ROOT + "/src/tg/"

NAVY = (8, 18, 38); NAVY2 = (14, 34, 70); RED = (214, 30, 46); WHITE = (255, 255, 255)
GOLD = (226, 178, 84); BLUE = (36, 110, 230); GREY = (170, 180, 196); CYAN = (60, 190, 255)

def _font(name):
    return subprocess.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True).stdout
FB = _font("Inter Display:style=Black"); FXB = _font("Inter Display:style=ExtraBold")
FSB = _font("Inter:style=SemiBold"); FR = _font("Inter:style=Medium"); FM = _font("JetBrains Mono:style=Bold")
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def appear(t, t_in, t_out=None, d=0.35):
    """0..1 visibility with fade in/out."""
    a = ease_out((t - t_in) / d)
    if t_out is not None: a = min(a, ease_out((t_out - t) / d))
    return clamp(a)

# ---------- base frame sources ----------
class ClipSource:
    """Streams frames from a video via ffmpeg. mode: fill | vertical | vcrop | panel"""
    def __init__(self, src, start, dur, mode="fill", push=0.04, vy=0.4, size=(W, H), speed=1.0, grade=True):
        self.n = int(round(dur * FPS)); self.mode = mode; self.push = push; self.size = size
        w, h = size
        eq = ",eq=contrast=1.06:saturation=1.1:brightness=0.0" if grade else ""
        setpts = f",setpts={1/speed}*PTS" if speed != 1.0 else ""
        if mode == "vertical":
            vf = (f"[0:v]fps={FPS}{setpts},split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                  f"gblur=sigma=40,eq=brightness=-0.18:saturation=0.8[bg];[b]scale=-2:{h}{eq}[fg];[bg][fg]overlay=(W-w)/2:0,format=rgb24")
        elif mode == "vcrop":
            vf = (f"[0:v]fps={FPS}{setpts},scale={w}:-2,crop={w}:{h}:0:(ih-{h})*{vy}{eq},format=rgb24")
        elif mode == "blur":
            vf = f"[0:v]fps={FPS}{setpts},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},gblur=sigma=22,eq=brightness=-0.28:saturation=0.7,format=rgb24"
        else:
            vf = f"[0:v]fps={FPS}{setpts},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}{eq},format=rgb24"
        cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(dur * speed + 0.5), "-i", src,
               "-filter_complex", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self.last = None; self.i = 0
    def frame(self):
        w, h = self.size
        buf = self.p.stdout.read(w * h * 3)
        if len(buf) == w * h * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        elif self.last is None:
            self.last = np.zeros((h, w, 3), np.uint8)
        f = self.last
        if self.push and self.mode != "vertical":
            z = 1 + self.push * (self.i / max(1, self.n))
            im = Image.fromarray(f); cw, ch = w / z, h / z
            x0, y0 = (w - cw) / 2, (h - ch) / 2
            f = np.asarray(im.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)))
        self.i += 1
        return f
    def close(self):
        try: self.p.stdout.close(); self.p.kill()
        except Exception: pass

class PhotoSource:
    """Ken Burns on still. kb=(z0,z1,(cx0,cy0),(cx1,cy1)) centres in 0..1. blur: pre-blurred+dim."""
    def __init__(self, path, dur, kb=(1.0, 1.12, (0.5, 0.5), (0.5, 0.5)), blur=0, dim=0.0, size=(W, H)):
        self.n = int(round(dur * FPS)); self.kb = kb; self.size = size
        im = Image.open(path).convert("RGB")
        w, h = size; s = max(w / im.width, h / im.height) * 1.25
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        if dim: im = Image.blend(im, Image.new("RGB", im.size, NAVY), dim)
        # mild grade
        a = np.asarray(im).astype(np.float32); a = (a - 128) * 1.05 + 128
        self.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); self.i = 0
    def frame(self):
        w, h = self.size; z0, z1, c0, c1 = self.kb
        t = ease_in_out(self.i / max(1, self.n - 1)) if self.n > 1 else 0
        z = z0 + (z1 - z0) * t; cx = c0[0] + (c1[0] - c0[0]) * t; cy = c0[1] + (c1[1] - c0[1]) * t
        IW, IH = self.im.size; base = min(IW / w, IH / h)
        cw, ch = w * base / z, h * base / z
        x0 = clamp(cx * IW - cw / 2, 0, IW - cw); y0 = clamp(cy * IH - ch / 2, 0, IH - ch)
        self.i += 1
        return np.asarray(self.im.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)))
    def close(self): pass

_bgcache = {}
def bg_gradient(kind="navy"):
    if kind in _bgcache: return _bgcache[kind]
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    r = np.sqrt((x - 0.5) ** 2 * 1.2 + (y - 0.45) ** 2)
    c1 = np.array(NAVY2, np.float32); c0 = np.array((3, 8, 20), np.float32)
    a = clamp_arr(1 - r * 1.4)
    img = c0 + (c1 - c0) * a[..., None]
    _bgcache[kind] = img.astype(np.uint8)
    return _bgcache[kind]
def clamp_arr(a): return np.clip(a, 0, 1)

class BgSource:
    """Animated navy background with drifting grid lines + optional inset panel clip."""
    def __init__(self, dur, panel=None, rect=(820, 190, 1040, 585)):
        self.n = int(round(dur * FPS)); self.i = 0; self.panel = panel; self.rect = rect
        g = Image.new("L", (W + 120, H + 120), 0); d = ImageDraw.Draw(g)
        for x in range(0, W + 120, 60): d.line([(x, 0), (x, H + 120)], fill=22)
        for y in range(0, H + 120, 60): d.line([(0, y), (W + 120, y)], fill=22)
        self.grid = np.asarray(g).astype(np.float32) / 255.0
    def frame(self):
        base = bg_gradient().astype(np.float32)
        o = int((self.i * 0.8) % 60)
        gl = self.grid[o:o + H, o:o + W]
        base = base + gl[..., None] * np.array((90, 140, 220), np.float32)
        f = np.clip(base, 0, 255).astype(np.uint8)
        if self.panel is not None:
            x, y, w, h = self.rect
            pf = self.panel.frame()
            f = f.copy(); f[y:y + h, x:x + w] = pf
            # frame border
            f[y - 3:y, x - 3:x + w + 3] = WHITE; f[y + h:y + h + 3, x - 3:x + w + 3] = WHITE
            f[y - 3:y + h + 3, x - 3:x] = WHITE; f[y - 3:y + h + 3, x + w:x + w + 3] = WHITE
        self.i += 1
        return f
    def close(self):
        if self.panel: self.panel.close()

# ---------- drawing helpers ----------
def text_size(d, txt, f):
    b = d.textbbox((0, 0), txt, font=f); return b[2] - b[0], b[3] - b[1], b[1]

def draw_text(layer, xy, txt, f, fill=WHITE, alpha=1.0, anchor="la", shadow=True):
    d = ImageDraw.Draw(layer)
    col = fill + (int(255 * alpha),) if len(fill) == 3 else fill
    if shadow and alpha > 0:
        d.text((xy[0] + 3, xy[1] + 4), txt, font=f, fill=(0, 0, 0, int(150 * alpha)), anchor=anchor)
    d.text(xy, txt, font=f, fill=col, anchor=anchor)

def rect(layer, box, fill, alpha=1.0, radius=0):
    d = ImageDraw.Draw(layer); col = fill + (int((fill[3] if len(fill) == 4 else 255) * alpha),)
    col = col[:3] + (col[-1],)
    if radius: d.rounded_rectangle(box, radius=radius, fill=col)
    else: d.rectangle(box, fill=col)

def wrap(d, txt, f, maxw):
    words = txt.split(); lines = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_size(d, t, f)[0] <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def photo_thumb(path, size, crop=None, circle=False):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop((int(crop[0] * im.width), int(crop[1] * im.height), int(crop[2] * im.width), int(crop[3] * im.height)))
    s = max(size[0] / im.width, size[1] / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = (im.width - size[0]) // 2; y = (im.height - size[1]) // 2; im = im.crop((x, y, x + size[0], y + size[1])).convert("RGBA")
    if circle:
        m = Image.new("L", size, 0); ImageDraw.Draw(m).ellipse((0, 0, size[0] - 1, size[1] - 1), fill=255); im.putalpha(m)
    return im
