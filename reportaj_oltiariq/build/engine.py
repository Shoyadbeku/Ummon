"""Kichik montaj dvigateli: kadrlar (video, rasm, grafika), o'tishlar, titrlar.
Har bir kadr t (soniya) bo'yicha hisoblanadi; bo'laklarga bo'lib parallel render qilinadi."""
import os, math, subprocess, functools, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 25
FONT_DIR = '/usr/share/fonts/opentype/inter'
ASSETS = os.environ.get('ASSETS', os.path.join(os.path.dirname(__file__), '..', 'assets'))

RED = (225, 16, 32); NAVY = (10, 18, 34); WHITE = (255, 255, 255); YEL = (255, 204, 0)
GREY = (170, 178, 190); DARK = (6, 10, 20)

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def ease_out(x): x = clamp(x); return 1-(1-x)**3
def ease_in(x): x = clamp(x); return x**3
def lerp(a, b, x): return a+(b-a)*x
def back_out(x):
    x = clamp(x); c = 1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2

@functools.lru_cache(maxsize=64)
def font(size, weight='Bold', display=True):
    name = f"{'InterDisplay' if display else 'Inter'}-{weight}.otf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

@functools.lru_cache(maxsize=2048)
def text_img(s, size, weight='Bold', color=WHITE, display=True, tracking=0, shadow=True):
    f = font(size, weight, display)
    if tracking:
        widths = [f.getlength(c) + tracking for c in s]; tw = int(sum(widths))
    else:
        tw = int(f.getlength(s))
    asc, desc = f.getmetrics(); th = asc + desc
    pad = 12
    im = Image.new('RGBA', (tw + 2*pad, th + 2*pad), (0, 0, 0, 0))
    def draw(d, dx, dy, col):
        if tracking:
            x = pad + dx
            for c, w_ in zip(s, widths): d.text((x, pad + dy), c, font=f, fill=col); x += w_
        else:
            d.text((pad + dx, pad + dy), s, font=f, fill=col)
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); draw(ImageDraw.Draw(sh), 0, 3, (0, 0, 0, 160))
        im = sh.filter(ImageFilter.GaussianBlur(4))
    draw(ImageDraw.Draw(im), 0, 0, tuple(color) + (255,) if len(color) == 3 else tuple(color))
    return im

def paste(canvas, im, x, y, alpha=1.0, anchor='lt', scale=1.0):
    if alpha <= 0.003: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.BILINEAR)
    if anchor[0] == 'm': x -= im.width//2
    elif anchor[0] == 'r': x -= im.width
    if anchor[1] == 'm': y -= im.height//2
    elif anchor[1] == 'b': y -= im.height
    if alpha < 1.0:
        a = im.getchannel('A').point(lambda v: int(v*alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(x), int(y))) if 0 <= x and 0 <= y and x+im.width <= canvas.width and y+im.height <= canvas.height \
        else canvas.paste(im, (int(x), int(y)), im)

def wrap(s, size, maxw, weight='Bold', display=True):
    f = font(size, weight, display); words = s.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

# vignette / grain precomputed
_yy, _xx = np.mgrid[0:H, 0:W]
_r = np.sqrt(((_xx - W/2)/(W/2))**2 + ((_yy - H/2)/(H/2))**2)
VIGNETTE = (1 - 0.35*np.clip(_r - 0.55, 0, 1)**1.5)[..., None].astype(np.float32)
_rng = np.random.default_rng(1)
GRAIN = [(_rng.standard_normal((H//2, W//2)) * 3.5).astype(np.float32) for _ in range(6)]

def finish(arr, t, grain=True):
    a = arr.astype(np.float32) * VIGNETTE
    if grain:
        g = GRAIN[int(t*FPS) % len(GRAIN)]
        a += np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    return np.clip(a, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- layers
GRADE = "eq=contrast=1.07:saturation=0.86:gamma=0.97,colorbalance=rs=-0.03:gs=-0.01:bs=0.04:rh=0.03:bh=-0.02"

class Video:
    """Ffmpeg orqali ketma-ket o'qiladigan video. Ken Burns: zoom (z0->z1), siljish (pan)."""
    OS = 1.12
    def __init__(self, src, ss=0.0, speed=1.0, z=(1.0, 1.06), pan=((0, 0), (0, 0)), grade=True, blur=0, dark=0.0, hflip=False, pre=None):
        self.pre = pre
        self.src = os.path.join(ASSETS, src); self.ss = ss; self.speed = speed; self.z = z; self.pan = pan
        self.grade = grade; self.blur = blur; self.dark = dark; self.hflip = hflip
        self.proc = None; self.next_i = None; self.last = None
        self.SW, self.SH = int(W*self.OS)//2*2, int(H*self.OS)//2*2
    def _open(self, lt):
        if self.proc: self.proc.kill()
        vf = [self.pre, f"setpts=PTS/{self.speed}" if self.speed != 1 else None, f"fps={FPS}",
              f"scale={self.SW}:{self.SH}:force_original_aspect_ratio=increase:flags=lanczos",
              f"crop={self.SW}:{self.SH}", "hflip" if self.hflip else None, GRADE if self.grade else None,
              f"gblur=sigma={self.blur}" if self.blur else None]
        vf = ','.join(v for v in vf if v)
        cmd = ['ffmpeg', '-loglevel', 'error', '-stream_loop', '-1', '-ss', f'{self.ss + lt*self.speed:.3f}', '-i', self.src,
               '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-an', '-']
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=self.SW*self.SH*3*2)
        self.next_i = round(lt*FPS)
    def frame(self, lt, dur):
        i = round(lt*FPS)
        if self.proc is None or i < self.next_i or i > self.next_i + 50: self._open(lt)
        while self.next_i <= i:
            buf = self.proc.stdout.read(self.SW*self.SH*3)
            if len(buf) < self.SW*self.SH*3:
                buf = self.last.tobytes() if self.last is not None else bytes(self.SW*self.SH*3)
            self.last = np.frombuffer(buf, np.uint8).reshape(self.SH, self.SW, 3); self.next_i += 1
        x = lt/dur if dur else 0
        return kb_crop(self.last, lerp(self.z[0], self.z[1], ease(x)), lerp(self.pan[0][0], self.pan[1][0], ease(x)),
                       lerp(self.pan[0][1], self.pan[1][1], ease(x)), dark=self.dark, base_over=self.OS)
    def close(self):
        if self.proc: self.proc.kill(); self.proc = None

def kb_crop(arr, z, px, py, dark=0.0, base_over=1.0):
    """arr: oversized frame. z: zoom (1 = W wide view of base). px,py: -1..1 pan."""
    h, w = arr.shape[:2]
    cw, ch = w/(base_over*z)*1.0, h/(base_over*z)*1.0
    cw, ch = min(cw, w), min(ch, h)
    cx = w/2 + px*(w-cw)/2; cy = h/2 + py*(h-ch)/2
    box = (cx-cw/2, cy-ch/2, cx+cw/2, cy+ch/2)
    im = Image.fromarray(arr).resize((W, H), Image.BILINEAR, box=box)
    if dark: im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), dark)
    return im

@functools.lru_cache(maxsize=16)
def load_still(path, mode='cover', cctv=False, over=1.25):
    im = Image.open(os.path.join(ASSETS, path)).convert('RGB')
    SW, SH = int(W*over), int(H*over)
    s = max(SW/im.width, SH/im.height)
    im = im.resize((int(im.width*s)+1, int(im.height*s)+1), Image.LANCZOS)
    l = (im.width-SW)//2; tp = (im.height-SH)//2; im = im.crop((l, tp, l+SW, tp+SH))
    if cctv:
        im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=80, threshold=2))
        a = np.asarray(im).astype(np.float32)
        g = a.mean(2, keepdims=True); a = a*0.75 + g*0.25          # desaturate a bit
        a[::4] *= 0.88                                               # scanlines
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im)

class Still:
    def __init__(self, path, z=(1.0, 1.15), pan=((0, 0), (0, 0)), cctv=False, blur=0, dark=0.0, over=1.25, zfn=None):
        self.path, self.z, self.pan, self.cctv, self.blur, self.dark, self.over, self.zfn = path, z, pan, cctv, blur, dark, over, zfn
    def frame(self, lt, dur):
        arr = load_still(self.path, cctv=self.cctv, over=self.over)
        x = ease(lt/dur) if dur else 0
        z = self.zfn(lt) if self.zfn else lerp(self.z[0], self.z[1], x)
        im = kb_crop(arr, z, lerp(self.pan[0][0], self.pan[1][0], x), lerp(self.pan[0][1], self.pan[1][1], x), self.dark, base_over=self.over)
        if self.blur: im = im.filter(ImageFilter.GaussianBlur(self.blur))
        return im
    def close(self): pass

class Gfx:
    def __init__(self, fn, **kw): self.fn = fn; self.kw = kw
    def frame(self, lt, dur): return self.fn(lt, dur, **self.kw)
    def close(self): pass

class Stack:
    """Base layer + grafik qatlami (masalan, xira video ustida karta)."""
    def __init__(self, base, top): self.base, self.top = base, top
    def frame(self, lt, dur):
        b = self.base.frame(lt, dur).convert('RGBA'); self.top(b, lt, dur); return b.convert('RGB')
    def close(self): self.base.close()

# ---------------------------------------------------------------- timeline
class Shot:
    def __init__(self, t0, t1, layer, trans='cut', tdur=0.32, credit=None, tag=None, name=''):
        self.t0, self.t1, self.layer, self.trans, self.tdur, self.credit, self.tag, self.name = t0, t1, layer, trans, tdur, credit, tag, name

class Over:
    def __init__(self, t0, t1, fn, **kw): self.t0, self.t1, self.fn, self.kw = t0, t1, fn, kw

def render_frame(t, shots, overs, chrome):
    # active shot(s)
    cur = None; prev = None
    for i, s in enumerate(shots):
        if s.t0 <= t < s.t1: cur = s; prev = shots[i-1] if i else None; break
    if cur is None: cur = shots[-1]
    lt = t - cur.t0; dur = cur.t1 - cur.t0
    img = cur.layer.frame(lt, dur).convert('RGB')
    if prev is not None and cur.trans != 'cut' and lt < cur.tdur:
        x = ease(lt/cur.tdur)
        pim = prev.layer.frame(t - prev.t0, prev.t1 - prev.t0).convert('RGB')
        if cur.trans == 'fade':
            img = Image.blend(pim, img, x)
        elif cur.trans == 'flash':
            img = Image.blend(pim if x < 0.5 else img, Image.new('RGB', (W, H), WHITE), 1-abs(x-0.5)*2)
        elif cur.trans == 'whip':
            off = int(W*x)
            canvas = Image.new('RGB', (W, H))
            canvas.paste(pim, (-off, 0)); canvas.paste(img, (W-off, 0))
            img = canvas.filter(ImageFilter.BoxBlur(int(30*math.sin(math.pi*x))+0))
        elif cur.trans == 'dip':
            k = 1-abs(x-0.5)*2
            base = pim if x < 0.5 else img
            img = Image.blend(base, Image.new('RGB', (W, H), (0, 0, 0)), k)
    arr = finish(np.asarray(img), t, grain=True)
    canvas = Image.fromarray(arr).convert('RGBA')
    for o in overs:
        if o.t0 <= t < o.t1: o.fn(canvas, t - o.t0, o.t1 - o.t0, **o.kw)
    chrome(canvas, t, cur)
    return canvas.convert('RGB')

def render_range(f0, f1, shots, overs, chrome, out):
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-g', '50', '-bf', '2',
           '-x264-params', 'keyint=50:min-keyint=25', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = f/FPS
        p.stdin.write(render_frame(t, shots, overs, chrome).tobytes())
        if f % 250 == 0: print(f'  frame {f} ({t:.1f}s)', flush=True)
    p.stdin.close(); p.wait()
    for s in shots: s.layer.close()
