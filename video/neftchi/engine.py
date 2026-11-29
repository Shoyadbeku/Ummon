"""Kadrma-kadr montaj dvigateli: video/surat manbalari, Ken Burns, grafikalar,
overlaylar va o'tishlarni 1920x1080 25fps raw oqimga yig'adi va ffmpeg'ga uzatadi."""
import math
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 25
FONT_DIR = "/usr/share/fonts/opentype/inter/"

_font_cache = {}


def font(weight="Bold", size=40, display=False):
    key = (weight, size, display)
    if key not in _font_cache:
        name = ("InterDisplay-" if display else "Inter-") + weight + ".otf"
        _font_cache[key] = ImageFont.truetype(FONT_DIR + name, size)
    return _font_cache[key]


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def lerp(a, b, t):
    return a + (b - a) * t


def win(t, start, end, fade_in=0.35, fade_out=0.3):
    """0..1 ko'rinish koeffitsienti (oyna ichida, chetlarida yumshoq)."""
    if t < start or t > end:
        return 0.0
    a = ease_out((t - start) / fade_in) if fade_in > 0 else 1.0
    b = ease_out((end - t) / fade_out) if fade_out > 0 else 1.0
    return min(a, b)


# ---------- vignette / grade ----------
def _vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
    r = np.sqrt(nx * nx * 0.8 + ny * ny)
    v = 1 - 0.35 * np.clip((r - 0.55) / 0.9, 0, 1) ** 1.6
    return v[..., None]


VIGNETTE = _vignette()


def grade(arr, warm=0.0, contrast=1.06, sat=1.08, dark=0.0):
    a = arr.astype(np.float32) / 255.0
    lum = (a[..., 0:1] * 0.299 + a[..., 1:2] * 0.587 + a[..., 2:3] * 0.114)
    a = lum + (a - lum) * sat
    a = (a - 0.5) * contrast + 0.5
    if warm:
        a[..., 0] *= 1 + warm
        a[..., 2] *= 1 - warm
    a *= VIGNETTE
    if dark:
        a *= 1 - dark
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


# ---------- sources ----------
class VideoSource:
    """ffmpeg orqali video kadrlarini 1920x1080 ga moslab oqim sifatida o'qiydi."""

    def __init__(self, path, src_in=0.0, speed=1.0, mode="fill", fx=0.5, fy=0.5,
                 push=0.0, blur_scale=1.0, pre=None):
        self.pre = pre
        self.path, self.src_in, self.speed, self.mode = path, src_in, speed, mode
        self.fx, self.fy, self.push, self.blur_scale = fx, fy, push, blur_scale
        self.proc = None
        self.last = None
        self.dur = None

    def open(self, offset, dur):
        self.dur = dur
        start = self.src_in + offset * self.speed
        pre = (self.pre + ",") if self.pre else ""
        if self.mode == "fill":
            vf = (pre + f"setpts=(PTS-STARTPTS)/{self.speed},fps={FPS},"
                  f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={W}:{H}:(iw-{W})*{self.fx}:(ih-{H})*{self.fy}")
        else:  # vertikal/kvadrat -> xira fon + markazda asl kadr
            fh = int(H * self.blur_scale) // 2 * 2
            vf = (pre + f"setpts=(PTS-STARTPTS)/{self.speed},fps={FPS},split[a][b];"
                  f"[a]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},"
                  f"boxblur=12:2,scale={W}:{H},eq=brightness=-0.18:saturation=0.8[bg];"
                  f"[b]scale=-2:{fh}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
        cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", self.path,
               "-t", f"{dur * self.speed + 1:.3f}", "-an", "-filter_complex", vf,
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def frame(self, lt):
        buf = self.proc.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        if self.last is None:
            self.last = np.zeros((H, W, 3), np.uint8)
        arr = self.last
        if self.push:
            z = 1 + self.push * ease_in_out(lt / max(self.dur, 0.01))
            cw, ch = W / z, H / z
            x0, y0 = (W - cw) * self.fx, (H - ch) * self.fy
            arr = np.asarray(Image.fromarray(arr).resize((W, H), Image.BILINEAR,
                                                         box=(x0, y0, x0 + cw, y0 + ch)))
        return arr

    def close(self):
        if self.proc:
            self.proc.stdout.close()
            self.proc.kill()
            self.proc.wait()
            self.proc = None


class PhotoSource:
    """Ken Burns: z0->z1 zoom, (cx0,cy0)->(cx1,cy1) markaz siljishi."""

    def __init__(self, path, z0=1.0, z1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.5), mode="fill",
                 fg_h=0.86):
        self.path = path
        self.img = Image.open(path).convert("RGB")
        self.z0, self.z1, self.c0, self.c1, self.mode, self.fg_h = z0, z1, c0, c1, mode, fg_h
        self.dur = 1

    def open(self, offset, dur):
        self.dur, self.offset = dur, offset
        iw, ih = self.img.size
        if self.mode == "blur":
            s = max(W / iw, H / ih)
            bg = self.img.resize((int(iw * s / 4) + 1, int(ih * s / 4) + 1))
            bg = bg.filter(ImageFilter.GaussianBlur(10)).resize((int(iw * s) + 4, int(ih * s) + 4))
            l, t = (bg.width - W) // 2, (bg.height - H) // 2
            bg = bg.crop((l, t, l + W, t + H))
            self.bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.55).astype(np.uint8))
            # oldindan kattaroq fg tayyorlab qo'yamiz
            fh = int(H * self.fg_h * max(self.z0, self.z1))
            self.fg_big = self.img.resize((int(iw * fh / ih), fh), Image.LANCZOS)
            sh = Image.new("L", (self.fg_big.width + 80, self.fg_big.height + 80), 0)
            ImageDraw.Draw(sh).rectangle((40, 40, sh.width - 40, sh.height - 40), fill=170)
            self.shadow = sh.filter(ImageFilter.GaussianBlur(22))

    def frame(self, lt):
        p = ease_in_out((lt + self.offset) / max(self.dur + self.offset, 0.01))
        z = lerp(self.z0, self.z1, p)
        cx, cy = lerp(self.c0[0], self.c1[0], p), lerp(self.c0[1], self.c1[1], p)
        iw, ih = self.img.size
        if self.mode == "fill":
            base = min(iw / W, ih / H)
            cw, ch = W * base / z, H * base / z
            x0 = clamp(cx * iw - cw / 2, 0, iw - cw)
            y0 = clamp(cy * ih - ch / 2, 0, ih - ch)
            return np.asarray(self.img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)))
        out = self.bg.copy()
        k = z / max(self.z0, self.z1)
        fw, fh = int(self.fg_big.width * k), int(self.fg_big.height * k)
        fg = self.fg_big.resize((fw, fh), Image.BILINEAR)
        x, y = (W - fw) // 2 + int((cx - 0.5) * 200), (H - fh) // 2 + int((cy - 0.5) * 120)
        sh = self.shadow.resize((fw + 80, fh + 80))
        black = Image.new("RGB", sh.size, (0, 0, 0))
        out.paste(black, (x - 40, y - 30), sh)
        out.paste(fg, (x, y))
        return np.asarray(out)

    def close(self):
        pass


class GraphicSource:
    """fn(lt, dur) -> PIL.Image RGB"""

    def __init__(self, fn):
        self.fn = fn

    def open(self, offset, dur):
        self.dur, self.offset = dur, offset

    def frame(self, lt):
        return np.asarray(self.fn(lt + self.offset, self.dur + self.offset).convert("RGB"))

    def close(self):
        pass


# ---------- shot & timeline ----------
class Shot:
    def __init__(self, start, end, src, credit=None, xfade=0.0, flash=False, gradeargs=None,
                 is_graphic=False):
        self.start, self.end, self.src = start, end, src
        self.credit, self.xfade, self.flash = credit, xfade, flash
        self.gradeargs = gradeargs or {}
        self.is_graphic = is_graphic
        self.opened = False
        self.tail = 0.0  # keyingi shotning xfade'i uchun qo'shimcha davom


class Overlay:
    def __init__(self, start, end, fn):
        self.start, self.end, self.fn = start, end, fn


def render(shots, overlays, total, out_path, t_from=0.0, t_to=None, crf=18, preset="medium"):
    shots = sorted(shots, key=lambda s: s.start)
    for i in range(len(shots) - 1):
        shots[i].tail = shots[i + 1].xfade
    t_to = total if t_to is None else t_to
    n0, n1 = int(round(t_from * FPS)), int(round(t_to * FPS))
    enc = subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", preset,
         "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "50", out_path], stdin=subprocess.PIPE)

    def get(shot, t):
        if not shot.opened:
            off = max(0.0, t - shot.start)
            shot.src.open(off, shot.end + shot.tail - shot.start - off)
            shot.opened, shot.offset = True, off
        arr = shot.src.frame(t - shot.start - shot.offset)
        if not shot.is_graphic:
            arr = grade(arr, **shot.gradeargs)
        return arr

    for n in range(n0, n1):
        t = n / FPS
        cur_i = max([i for i, s in enumerate(shots) if s.start <= t + 1e-6] or [0])
        cur = shots[cur_i]
        frame = get(cur, t).astype(np.float32)
        if cur.xfade and cur_i > 0 and t < cur.start + cur.xfade:
            prev = shots[cur_i - 1]
            a = ease_in_out((t - cur.start) / cur.xfade)
            frame = get(prev, t).astype(np.float32) * (1 - a) + frame * a
        if cur.flash and t < cur.start + 0.28:
            a = 1 - (t - cur.start) / 0.28
            frame = frame * (1 - a) + 255 * a
        img = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert("RGBA")
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        if cur.credit and not (cur.xfade and t < cur.start + cur.xfade * 0.5):
            draw_credit(d, cur.credit, win(t, cur.start, cur.end, 0.3, 0.2))
        for ov in overlays:
            if ov.start <= t <= ov.end:
                ov.fn(layer, d, t)
        img = Image.alpha_composite(img, layer).convert("RGB")
        enc.stdin.write(img.tobytes())
        # tugagan manbalarni yopamiz
        for s in shots:
            if s.opened and t > s.end + s.tail + 0.1:
                s.src.close()
                s.opened = False
        if n % 250 == 0:
            print(f"  kadr {n}/{n1} ({t:.1f}s)", flush=True)
    enc.stdin.close()
    enc.wait()
    for s in shots:
        s.src.close()


# ---------- umumiy grafik elementlar ----------
NAVY = (11, 18, 32)
RED = (214, 28, 38)
GOLD = (245, 196, 0)
WHITE = (255, 255, 255)
GREY = (170, 178, 190)


def text_w(d, txt, f):
    return d.textlength(txt, font=f)


def draw_credit(d, txt, a):
    """Pastki chap burchakda manba yozuvi."""
    if a <= 0:
        return
    f = font("SemiBold", 21)
    x, y = 60, H - 62
    tw = text_w(d, txt, f)
    d.rounded_rectangle((x - 12, y - 7, x + tw + 12, y + 29), 4, fill=(0, 0, 0, int(150 * a)))
    d.text((x, y), txt, font=f, fill=(255, 255, 255, int(235 * a)))


def lower_third(d, t, start, end, label, name, sub=None, x=90, y=820):
    a = win(t, start, end, 0.45, 0.3)
    if a <= 0:
        return
    p = ease_out((t - start) / 0.5)
    fl, fn, fs = font("Bold", 24), font("ExtraBold", 50, True), font("Medium", 28)
    lw = text_w(d, label, fl) + 36
    nw = max(text_w(d, name, fn), text_w(d, sub, fs) if sub else 0) + 60
    xo = x - (1 - p) * 60
    al = int(255 * a)
    d.rectangle((xo, y, xo + lw, y + 44), fill=RED + (al,))
    d.text((xo + 18, y + 8), label, font=fl, fill=WHITE + (al,))
    bh = 104 if sub else 70
    d.rectangle((xo, y + 44, xo + nw * p, y + 44 + bh), fill=(255, 255, 255, int(240 * a)))
    if p > 0.6:
        ta = int(255 * a * clamp((p - 0.6) / 0.4))
        d.text((xo + 28, y + 50), name, font=fn, fill=NAVY + (ta,))
        if sub:
            d.text((xo + 30, y + 50 + 58), sub, font=fs, fill=(60, 66, 80, ta))
    d.rectangle((xo, y + 44, xo + 8, y + 44 + bh), fill=GOLD + (al,))


def score_bug(d, t, start, end, home, hs, as_, away, minute=None, x=60, y=50):
    a = win(t, start, end, 0.3, 0.3)
    if a <= 0:
        return
    al = int(255 * a)
    f, fsc, fm = font("Bold", 28), font("ExtraBold", 32), font("Bold", 26)
    hw, aw = 120, 120
    d.rectangle((x, y, x + hw, y + 52), fill=(20, 26, 40, int(225 * a)))
    d.rectangle((x, y, x + 6, y + 52), fill=GOLD + (al,))
    d.text((x + 22, y + 11), home, font=f, fill=WHITE + (al,))
    d.rectangle((x + hw, y, x + hw + 110, y + 52), fill=WHITE + (al,))
    sc = f"{hs} : {as_}"
    d.text((x + hw + 55 - text_w(d, sc, fsc) / 2, y + 7), sc, font=fsc, fill=NAVY + (al,))
    d.rectangle((x + hw + 110, y, x + hw + 110 + aw, y + 52), fill=(20, 26, 40, int(225 * a)))
    d.rectangle((x + hw + 110 + aw - 6, y, x + hw + 110 + aw, y + 52), fill=(40, 110, 220, al))
    d.text((x + hw + 128, y + 11), away, font=f, fill=WHITE + (al,))
    if minute:
        mx = x + hw * 2 + 110
        mw = text_w(d, minute, fm) + 30
        d.rectangle((mx, y, mx + mw, y + 52), fill=RED + (al,))
        d.text((mx + 15, y + 12), minute, font=fm, fill=WHITE + (al,))


def channel_bug(d, t):
    f = font("ExtraBold", 24)
    txt = "SADO STUDIO"
    tw = text_w(d, txt, f)
    x, y = W - 70 - tw, 52
    d.rectangle((x - 16, y - 8, x + tw + 16, y + 36), fill=(0, 0, 0, 110))
    d.rectangle((x - 16, y - 8, x - 10, y + 36), fill=RED + (230,))
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 220))


def big_text(d, t, start, end, lines, y=None, size=120, color=WHITE, sub=None, shadow=True,
             weight="Black", stagger=0.12):
    """Markazda kinetik tipografiya: har qator pastdan ko'tariladi."""
    a = win(t, start, end, 0.3, 0.25)
    if a <= 0:
        return
    f = font(weight, size, True)
    lh = int(size * 1.08)
    total_h = lh * len(lines) + (70 if sub else 0)
    y0 = (H - total_h) / 2 if y is None else y
    for i, ln in enumerate(lines):
        p = ease_out((t - start - i * stagger) / 0.45)
        if p <= 0:
            continue
        tw = text_w(d, ln, f)
        yy = y0 + i * lh + (1 - p) * 40
        al = int(255 * a * p)
        if shadow:
            d.text(((W - tw) / 2 + 4, yy + 5), ln, font=f, fill=(0, 0, 0, int(al * 0.6)))
        c = color[i] if isinstance(color, list) else color
        d.text(((W - tw) / 2, yy), ln, font=f, fill=c + (al,))
    if sub:
        fs = font("SemiBold", 38)
        p = ease_out((t - start - len(lines) * stagger - 0.1) / 0.45)
        tw = text_w(d, sub, fs)
        d.text(((W - tw) / 2, y0 + len(lines) * lh + 18), sub, font=fs,
               fill=(235, 235, 235, int(255 * a * p)))


def tag(d, t, start, end, txt, x=90, y=120, color=RED):
    """Yuqoridagi kichik «breaking» uslubidagi yorliq."""
    a = win(t, start, end, 0.3, 0.3)
    if a <= 0:
        return
    f = font("ExtraBold", 30)
    tw = text_w(d, txt, f)
    p = ease_out((t - start) / 0.4)
    d.rectangle((x, y, x + (tw + 40) * p, y + 52), fill=color + (int(240 * a),))
    if p > 0.5:
        d.text((x + 20, y + 9), txt, font=f, fill=(255, 255, 255, int(255 * a)))
