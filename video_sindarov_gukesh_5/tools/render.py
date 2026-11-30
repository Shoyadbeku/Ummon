# -*- coding: utf-8 -*-
"""News-documentary renderer: Sindarov vs Gukesh, WCh 2026, game 5.
Usage: python3 render.py <start_frame> <end_frame> <out.mp4>
"""
import sys, os, math, subprocess, functools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import chess, chess.pgn
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1920, 1080, 30
DUR = 281.16
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'img')
FONTDIR = '/usr/share/fonts/opentype/inter/'

# ---------- palette ----------
NAVY = (8, 16, 32); NAVY2 = (14, 30, 58); PANEL = (18, 34, 64)
RED = (214, 30, 46); GOLD = (242, 184, 56); WHITE = (255, 255, 255)
GREY = (170, 182, 200); BLUE = (40, 120, 220); GREEN = (40, 170, 90)

@functools.lru_cache(None)
def F(size, w='Bold'):
    name = {'Black': 'InterDisplay-Black.otf', 'XB': 'InterDisplay-ExtraBold.otf',
            'Bold': 'Inter-Bold.otf', 'Semi': 'Inter-SemiBold.otf', 'Reg': 'Inter-Regular.otf',
            'Med': 'Inter-Medium.otf', 'It': 'Inter-Italic.otf', 'SemiIt': 'Inter-SemiBoldItalic.otf'}[w]
    return ImageFont.truetype(FONTDIR + name, size)

CHESSF = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def easeio(x): x = clamp(x); return x * x * (3 - 2 * x)
def prog(t, t0, d=0.45): return ease((t - t0) / d)
def lerp(a, b, k): return a + (b - a) * k

# ---------- primitives ----------
def txt(img, xy, s, f, fill=WHITE, a=1.0, anchor='la', stroke=0, sfill=(0, 0, 0)):
    if a <= 0.01: return
    if a >= 0.995:
        ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)
        return
    l, t_, r, b = ImageDraw.Draw(img).textbbox(xy, s, font=f, anchor=anchor, stroke_width=stroke)
    l, t_ = int(l) - 2, int(t_) - 2
    lay = Image.new('RGBA', (int(r) - l + 4, int(b) - t_ + 4), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0] - l, xy[1] - t_), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)
    al = lay.getchannel('A').point(lambda v: int(v * a))
    lay.putalpha(al)
    img.alpha_composite(lay, (l, t_))

def rect(img, box, fill, a=1.0, r=0):
    if a <= 0.01: return
    x0, y0, x1, y1 = [int(v) for v in box]
    if x1 <= x0 or y1 <= y0: return
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = fill + (int(255 * a),) if len(fill) == 3 else fill[:3] + (int(fill[3] * a),)
    if r: d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), r, fill=col)
    else: d.rectangle((0, 0, x1 - x0, y1 - y0), fill=col)
    img.alpha_composite(lay, (x0, y0))

def paste(img, im, xy, a=1.0):
    if a <= 0.01: return
    if a < 0.995:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(im, (int(xy[0]), int(xy[1])))

def wrap(s, f, maxw):
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def para(img, xy, s, f, maxw, fill=WHITE, a=1.0, lh=1.25, anchor='la'):
    y = xy[1]
    for ln in wrap(s, f, maxw):
        txt(img, (xy[0], y), ln, f, fill, a, anchor)
        y += int(f.size * lh)
    return y

def kinetic(img, xy, s, f, t, t0, fill=WHITE, per=0.06, anchor='la', maxw=None):
    """word-by-word rise-in"""
    words = s.split(); x, y = xy
    if anchor == 'ma':
        x = xy[0] - f.getlength(s) / 2
    for i, w_ in enumerate(words):
        k = prog(t, t0 + i * per, 0.35)
        txt(img, (x, y + (1 - k) * 30), w_, f, fill, k)
        x += f.getlength(w_ + ' ')

# ---------- backgrounds ----------
def make_bg():
    bg = Image.new('RGBA', (W, H), NAVY + (255,))
    g = Image.linear_gradient('L').resize((W, H)).rotate(90, expand=False)
    top = Image.new('RGBA', (W, H), NAVY2 + (255,))
    bg = Image.composite(top, bg, g.point(lambda v: int(v * 0.9)))
    d = ImageDraw.Draw(bg)
    for x in range(0, W, 80): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10))
    for y in range(0, H, 80): d.line([(0, y), (W, y)], fill=(255, 255, 255, 10))
    # vignette
    v = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(v)
    dv.ellipse((-400, -300, W + 400, H + 300), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    bg = Image.composite(bg, dark, v)
    return bg
BG = None

def load_photo(name):
    p = os.path.join(IMG, name)
    try:
        im = Image.open(p); im.load()
        if im.width < 200: return None
        return ImageOps.exif_transpose(im).convert('RGB')
    except Exception:
        return None

@functools.lru_cache(None)
def photo(name, maxside=2400):
    im = load_photo(name)
    if im is None: return None
    s = maxside / max(im.size)
    if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im

def grade(im, warm=0.0, contrast=1.06, sat=1.0):
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    return im

@functools.lru_cache(None)
def graded(name):
    im = photo(name)
    return None if im is None else grade(im)

def kenburns(name, t, t0, dur, z0=1.04, z1=1.14, fx=0.5, fy=0.45, dx=0.0, dy=0.0, box=(0, 0, W, H), darken=0.35):
    im = graded(name)
    bw, bh = box[2] - box[0], box[3] - box[1]
    if im is None:
        out = BG.copy().resize((bw, bh)) if (bw, bh) != (W, H) else BG.copy()
        if (bw, bh) == (W, H):
            nm = {'geneva.jpg': ('JENEVA', '46.20° N · 6.14° E'), 'cologny.jpg': ('KOLONYI', '46.22° N · 6.18° E')}.get(name)
            if nm:
                k = easeio((t - t0) / dur)
                txt(out, (W / 2, 420 - 20 * k), nm[0], F(220, 'Black'), (255, 255, 255), 0.10, anchor='mm')
                txt(out, (W / 2, 560), nm[1], F(44, 'Semi'), GREY, 0.8, anchor='mm')
        return out
    k = easeio((t - t0) / dur)
    z = lerp(z0, z1, k)
    base = max(bw / im.width, bh / im.height)
    cw, ch = bw / (base * z), bh / (base * z)
    cx = clamp(fx + dx * (k - 0.5), 0, 1) * im.width
    cy = clamp(fy + dy * (k - 0.5), 0, 1) * im.height
    x0 = clamp(cx - cw / 2, 0, im.width - cw); y0 = clamp(cy - ch / 2, 0, im.height - ch)
    out = im.resize((bw, bh), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
    if darken:
        out = Image.blend(out, Image.new('RGBA', out.size, (0, 0, 0, 255)), darken)
    return out

@functools.lru_cache(None)
def blurred_bg(name):
    im = graded(name)
    if im is None: return BG.copy()
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.BILINEAR)
    x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(40)).convert('RGBA')
    return Image.blend(im, Image.new('RGBA', (W, H), NAVY + (255,)), 0.55)

def portrait_panel(img, name, t, t0, box, fy=0.35, a=1.0, border=GOLD):
    k = prog(t, t0, 0.6)
    if k <= 0: return
    if graded(name) is None: return
    x0, y0, x1, y1 = box
    off = (1 - k) * 80
    pic = kenburns(name, t, t0, 12, 1.0, 1.08, 0.5, fy, box=(0, 0, x1 - x0, y1 - y0), darken=0.0)
    rect(img, (x0 - 6 + off, y0 - 6, x1 + 6 + off, y1 + 6), border, a * k)
    paste(img, pic, (x0 + off, y0), a * k)

# ---------- flags ----------
@functools.lru_cache(None)
def flag(code, w=96):
    h = w * 2 // 3 if code == 'IN' else w // 2
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    if code == 'UZ':
        bh = h / 3
        d.rectangle((0, 0, w, bh), fill=(0, 153, 181)); d.rectangle((0, bh, w, 2 * bh), fill=WHITE)
        d.rectangle((0, 2 * bh, w, h), fill=(30, 181, 58))
        d.rectangle((0, bh - h * 0.02, w, bh + h * 0.02), fill=(206, 17, 38))
        d.rectangle((0, 2 * bh - h * 0.02, w, 2 * bh + h * 0.02), fill=(206, 17, 38))
        r = bh * 0.36; cx, cy = w * 0.13, bh / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
        d.ellipse((cx - r + r * 0.35, cy - r, cx + r + r * 0.35, cy + r), fill=(0, 153, 181))
        for row, n in enumerate((3, 4, 5)):
            for i in range(n):
                sx = w * 0.42 - (i) * w * 0.065 + (5 - n) * 0
                sx = w * 0.25 + (5 - n + 2 * i) * w * 0.032
                sy = bh * 0.22 + row * bh * 0.27
                rr = max(1, w * 0.008); d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=WHITE)
    else:
        bh = h / 3
        d.rectangle((0, 0, w, bh), fill=(255, 153, 51)); d.rectangle((0, bh, w, 2 * bh), fill=WHITE)
        d.rectangle((0, 2 * bh, w, h), fill=(19, 136, 8))
        r = bh * 0.42; cx, cy = w / 2, h / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(0, 0, 128), width=max(1, w // 60))
        for i in range(24):
            an = i * math.pi / 12
            d.line([(cx, cy), (cx + r * math.cos(an), cy + r * math.sin(an))], fill=(0, 0, 128), width=1)
    return im

# ---------- chess board ----------
LIGHT = (222, 228, 236); DARK = (96, 120, 150)

@functools.lru_cache(None)
def piece_sprite(symbol, sq):
    glyph = {'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'}[symbol.lower()]
    f = ImageFont.truetype(CHESSF, int(sq * 0.86))
    im = Image.new('RGBA', (sq, sq)); d = ImageDraw.Draw(im)
    if symbol.isupper():
        d.text((sq / 2, sq / 2 + sq * 0.04), glyph, font=f, fill=(250, 250, 250), anchor='mm', stroke_width=max(2, sq // 28), stroke_fill=(20, 20, 20))
    else:
        d.text((sq / 2, sq / 2 + sq * 0.04), glyph, font=f, fill=(25, 25, 30), anchor='mm', stroke_width=max(1, sq // 50), stroke_fill=(235, 235, 235))
    return im

@functools.lru_cache(None)
def board_base(sq):
    im = Image.new('RGBA', (sq * 8, sq * 8)); d = ImageDraw.Draw(im)
    f = F(max(12, sq // 6), 'Semi')
    for r in range(8):
        for c in range(8):
            col = LIGHT if (r + c) % 2 == 0 else DARK
            d.rectangle((c * sq, r * sq, (c + 1) * sq, (r + 1) * sq), fill=col)
    for c in range(8):
        d.text((c * sq + sq - 4, 8 * sq - 4), 'abcdefgh'[c], font=f, fill=DARK if c % 2 == 0 else LIGHT, anchor='rd')
    for r in range(8):
        d.text((4, r * sq + 3), str(8 - r), font=f, fill=DARK if r % 2 == 0 else LIGHT, anchor='la')
    return im

def sq_xy(s, sq):
    return chess.square_file(s) * sq, (7 - chess.square_rank(s)) * sq

def draw_arrow(d, a, b, sq, col, w):
    ax, ay = [v + sq / 2 for v in sq_xy(a, sq)]; bx, by = [v + sq / 2 for v in sq_xy(b, sq)]
    ang = math.atan2(by - ay, bx - ax); hl = sq * 0.38
    ex, ey = bx - math.cos(ang) * hl * 0.8, by - math.sin(ang) * hl * 0.8
    d.line([(ax, ay), (ex, ey)], fill=col, width=w)
    p1 = (bx, by)
    p2 = (bx - hl * math.cos(ang) + hl * 0.6 * math.sin(ang), by - hl * math.sin(ang) - hl * 0.6 * math.cos(ang))
    p3 = (bx - hl * math.cos(ang) - hl * 0.6 * math.sin(ang), by - hl * math.sin(ang) + hl * 0.6 * math.cos(ang))
    d.polygon([p1, p2, p3], fill=col)

def render_board(board, sq, move=None, k=1.0, arrow=None, arrow_col=(240, 180, 40, 200), hl=None, hl_col=(240, 200, 60, 120)):
    im = board_base(sq).copy()
    ov = Image.new('RGBA', im.size); d = ImageDraw.Draw(ov)
    if move is not None:
        for s in (move.from_square, move.to_square):
            x, y = sq_xy(s, sq); d.rectangle((x, y, x + sq, y + sq), fill=(250, 210, 70, 110))
    if hl:
        for s in hl:
            x, y = sq_xy(s, sq); d.rectangle((x, y, x + sq, y + sq), fill=hl_col)
    im.alpha_composite(ov)
    before = board
    moving = None
    if move is not None and k < 1:
        p = before.piece_at(move.from_square)
        moving = (p.symbol(), move.from_square, move.to_square)
        shown = before
    else:
        shown = before.copy()
        if move is not None: shown.push(move)
    for s, p in shown.piece_map().items():
        if moving and s == moving[1]: continue
        if moving and s == moving[2]: continue  # captured piece disappears as mover lands
        x, y = sq_xy(s, sq); im.alpha_composite(piece_sprite(p.symbol(), sq), (x, y))
    if moving:
        sym, a, b = moving
        ax, ay = sq_xy(a, sq); bx, by = sq_xy(b, sq); e = easeio(k)
        if before.piece_at(b) and k < 0.85:
            x, y = sq_xy(b, sq); im.alpha_composite(piece_sprite(before.piece_at(b).symbol(), sq), (x, y))
        im.alpha_composite(piece_sprite(sym, sq), (int(lerp(ax, bx, e)), int(lerp(ay, by, e))))
        if before.is_castling(move):
            rf, rt = (chess.H1, chess.F1) if move.to_square == chess.G1 else (chess.A1, chess.D1)
            if move.to_square in (chess.G8, chess.C8): rf, rt = (chess.H8, chess.F8) if move.to_square == chess.G8 else (chess.A8, chess.D8)
            rx, ry = sq_xy(rf, sq); tx, ty = sq_xy(rt, sq)
            im.alpha_composite(piece_sprite(before.piece_at(rf).symbol(), sq), (int(lerp(rx, tx, e)), int(lerp(ry, ty, e))))
    if arrow:
        ov = Image.new('RGBA', im.size); d = ImageDraw.Draw(ov)
        draw_arrow(d, arrow[0], arrow[1], sq, arrow_col, max(6, sq // 7)); im.alpha_composite(ov)
    return im

def load_game(rnd):
    with open(os.path.join(HERE, 'wc2026.pgn')) as f:
        while True:
            g = chess.pgn.read_game(f)
            if g.headers['Round'] == rnd: return g
G5 = load_game('5.1'); G5M = list(G5.mainline_moves())
G5POS = [G5.board()]
for m in G5M:
    b = G5POS[-1].copy(); b.push(m); G5POS.append(b)

def game_state(schedule, t, start_ply, mdur=0.35):
    """schedule: list of (time, ply) where ply is 1-based ply to be played at time."""
    ply_done = start_ply; cur = None; k = 1.0
    for tm, p in schedule:
        if t >= tm:
            if t < tm + mdur:
                cur = p; k = (t - tm) / mdur; ply_done = p - 1
            else:
                ply_done = p; cur = None
    if cur is not None:
        return G5POS[cur - 1], G5M[cur - 1], k
    if ply_done > 0:
        return G5POS[ply_done - 1], G5M[ply_done - 1], 1.0
    return G5POS[0], None, 1.0

def san_of(ply):
    b = G5POS[ply - 1]; m = G5M[ply - 1]
    n = (ply + 1) // 2
    return (f'{n}.' if ply % 2 == 1 else f'{n}...') + b.san(m)

def board_frame(img, x, y, sq, t, sched, start_ply, label_t=None, arrow=None, arrow_col=None, hl=None, hl_col=None, a=1.0):
    b, m, k = game_state(sched, t, start_ply)
    kw = {}
    if arrow_col: kw['arrow_col'] = arrow_col
    if hl_col: kw['hl_col'] = hl_col
    bim = render_board(b, sq, m, k, arrow=arrow, hl=hl, **kw)
    rect(img, (x - 10, y - 10, x + sq * 8 + 10, y + sq * 8 + 10), (0, 0, 0), 0.5 * a, 6)
    paste(img, bim, (x, y), a)
    return b, m, k

# ---------- persistent overlays ----------
TICKER = ('JAHON CHEMPIONLIGI MATCHI · JENEVA 2026   ●   5 PARTIYADAN SOʻNG: SINDAROV 3 – 2 GUKESH   ●   '
          '6-PARTIYA: GUKESH OQ DONALARDA   ●   7,5 OCHKO TOʻPLAGAN JAHON CHEMPIONI BOʻLADI   ●   '
          'TENG HISOBDA 12-DEKABR KUNI TAYBREYK   ●   ')

def ticker(img, t, t0):
    k = prog(t, t0, 0.5)
    if k <= 0: return
    y = H - 64 + (1 - k) * 70
    rect(img, (0, y, W, y + 64), (10, 14, 24), 0.92)
    rect(img, (0, y, 250, y + 64), RED)
    txt(img, (125, y + 32), 'SHAXMAT', F(28, 'Black'), anchor='mm')
    f = F(26, 'Semi'); L = f.getlength(TICKER)
    off = (t * 130) % L
    lay = Image.new('RGBA', (W - 250, 64))
    d = ImageDraw.Draw(lay)
    x = -off
    while x < W:
        d.text((x, 32), TICKER, font=f, fill=WHITE, anchor='lm'); x += L
    img.alpha_composite(lay, (250, int(y)))

def scorebug(img, t, t0, t1):
    k = min(prog(t, t0, 0.5), 1 - prog(t, t1 - 0.4, 0.4))
    if k <= 0: return
    x = W - 470 + (1 - k) * 500; y = 40
    rect(img, (x, y, x + 430, y + 62), (10, 14, 24), 0.9, 6)
    paste(img, flag('UZ', 48), (x + 14, y + 19))
    txt(img, (x + 72, y + 31), 'SINDAROV', F(24, 'XB'), anchor='lm')
    rect(img, (x + 198, y + 8, x + 262, y + 54), RED, 1, 4)
    txt(img, (x + 230, y + 31), '3–2', F(28, 'Black'), anchor='mm')
    txt(img, (x + 274, y + 31), 'GUKESH', F(24, 'XB'), anchor='lm')
    paste(img, flag('IN', 42), (x + 374, y + 17))
    txt(img, (x + 215, y + 78), '5 / 14 PARTIYA', F(16, 'Semi'), GREY, anchor='mm')

def credit(img, s, a=1.0, ticker_on=True):
    if not s: return
    f = F(19, 'Semi'); y = H - 64 - 40 if ticker_on else H - 46
    w_ = f.getlength(s) + 28
    rect(img, (24, y, 24 + w_, y + 30), (0, 0, 0), 0.55 * a, 4)
    txt(img, (38, y + 15), s, f, (230, 235, 240), a, anchor='lm')

def lower_third(img, t, t0, title, sub=None, x=80, y=H - 270, accent=RED, w_=None):
    k = prog(t, t0, 0.5)
    if k <= 0: return
    ft, fs = F(46, 'XB'), F(28, 'Semi')
    tw = w_ or max(ft.getlength(title), fs.getlength(sub or '')) + 70
    ww = tw * k
    rect(img, (x, y, x + ww, y + 70), (255, 255, 255), 0.96)
    rect(img, (x, y, x + 12, y + 70), accent)
    if k > 0.6: txt(img, (x + 34, y + 35), title, ft, NAVY, prog(t, t0 + 0.25, 0.3), anchor='lm')
    if sub:
        k2 = prog(t, t0 + 0.2, 0.5)
        rect(img, (x, y + 70, x + (fs.getlength(sub) + 68) * k2, y + 116), (10, 14, 24), 0.92)
        if k2 > 0.6: txt(img, (x + 34, y + 93), sub, fs, WHITE, prog(t, t0 + 0.45, 0.3), anchor='lm')

def tag(img, t, t0, s, x=80, y=70, col=RED, size=30):
    k = prog(t, t0, 0.4)
    if k <= 0: return
    f = F(size, 'Black'); w_ = f.getlength(s) + 40
    rect(img, (x, y, x + w_ * k, y + size + 26), col)
    if k > 0.7: txt(img, (x + 20, y + (size + 26) / 2), s, f, WHITE, anchor='lm')

def stamp(img, t, t0, s, cx, cy, col=RED, size=120, rot=-8):
    k = prog(t, t0, 0.25)
    if k <= 0: return
    sc = lerp(1.8, 1.0, k)
    f = F(int(size), 'Black')
    tw = f.getlength(s) + 60; th = size + 50
    lay = Image.new('RGBA', (int(tw), int(th)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((4, 4, tw - 4, th - 4), 12, outline=col + (255,), width=10)
    d.text((tw / 2, th / 2), s, font=f, fill=col + (255,), anchor='mm')
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.BILINEAR)
    paste(img, lay, (cx - lay.width / 2, cy - lay.height / 2), k)

def quote_card(img, t, t0, q, who, x=120, y=300, maxw=1000, size=54):
    k = prog(t, t0, 0.5)
    if k <= 0: return
    txt(img, (x - 20, y - 70), '“', F(220, 'Black'), GOLD, k)
    yy = y + 40
    f = F(size, 'SemiIt')
    for i, ln in enumerate(wrap(q, f, maxw)):
        kk = prog(t, t0 + 0.15 + i * 0.12, 0.4)
        txt(img, (x + 20, yy + (1 - kk) * 20), ln, f, WHITE, kk); yy += int(size * 1.3)
    kk = prog(t, t0 + 0.6, 0.4)
    rect(img, (x + 20, yy + 30, x + 20 + 60 * kk, yy + 36), RED)
    txt(img, (x + 100, yy + 33), who, F(30, 'Bold'), GOLD, kk, anchor='lm')

def counter(img, t, t0, t1, v, fmt, xy, f, fill=WHITE, anchor='mm'):
    if t < t0: return
    k = ease((t - t0) / (t1 - t0))
    txt(img, xy, fmt(int(v * k)), f, fill, clamp((t - t0) * 4), anchor=anchor)

def wipe(img, t, tc):
    """red diagonal wipe centred at tc"""
    d_ = 0.42
    if not (tc - d_ / 2 <= t <= tc + d_ / 2): return
    k = (t - (tc - d_ / 2)) / d_
    x = lerp(-900, W + 900, k)
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    d.polygon([(x - 260, 0), (x + 140, 0), (x - 160, H), (x - 560, H)], fill=RED + (255,))
    d.polygon([(x + 160, 0), (x + 220, 0), (x - 80, H), (x - 140, H)], fill=WHITE + (230,))
    img.alpha_composite(lay)

# ---------- scenes ----------
CUTS = [0, 4.98, 11.4, 26.2, 32.6, 38.5, 54.9, 61.85, 70.3, 92.8, 108.2, 124.7, 132.3, 154.3, 172.9, 190.8, 212.1, 233.8, 253.1, 268.0]
CREDITS = []  # (t0, t1, text)

def C(t0, t1, s): CREDITS.append((t0, t1, s))

PH_S = 'sindarov.jpg'; PH_G = 'gukesh.jpg'; PH_K = 'kasimdzhanov.jpg'; PH_GE = 'geneva.jpg'; PH_CO = 'cologny.jpg'
CR_S = 'FOTO: ChessKelly / Wikimedia Commons, CC BY 4.0'
CR_G = 'FOTO: Frans Peeters / Wikimedia Commons, CC BY-SA 2.0'
CR_K = 'FOTO: TheBoburshokh / Wikimedia Commons, CC BY 4.0'
CR_GE = 'FOTO: Stéphane Pecorini / Wikimedia Commons, CC BY-SA 2.0 FR'
CR_CO = 'FOTO: Archibald Tuttle / Wikimedia Commons, CC BY-SA 3.0'
CR_PGN = 'PARTIYA YURISHLARI: FIDE rasmiy translyatsiyasi (Lichess Broadcast)'

def s_hook(img, t):
    if t < 4.98:
        # final move of game 5 — 47.e7
        sched = [(0.35, 93)]
        board_frame(img, 150, 140, 100, t, sched, 92, a=prog(t, 0, 0.3))
        txt(img, (1010, 190), '47-YURISH', F(40, 'Black'), GOLD, prog(t, 0.0, 0.3))
        txt(img, (1004, 230), '47. e7', F(150, 'Black'), WHITE, prog(t, 0.3, 0.4))
        portrait_panel(img, PH_G, t, 1.3, (1460, 140, 1800, 600), fy=0.3)
        if t > 1.3:
            txt(img, (1010, 470), 'D. GUKESH', F(52, 'XB'), WHITE, prog(t, 1.5))
            txt(img, (1010, 535), 'amaldagi jahon chempioni', F(32, 'Med'), GREY, prog(t, 1.7))
        stamp(img, t, 3.75, 'TASLIM', 1230, 800, RED, 130)
    else:
        lt = t
        if t < 7.36:
            img.alpha_composite(kenburns(PH_GE, t, 4.98, 3.0, 1.12, 1.02, 0.5, 0.5, darken=0.3))
            lower_third(img, t, 5.3, 'JENEVA, SHVEYTSARIYA', 'Jahon chempionligi matchi zali shu yerda')
        else:
            img.alpha_composite(blurred_bg(PH_S))
            portrait_panel(img, PH_S, t, 7.36, (1180, 110, 1720, 815), fy=0.32, border=WHITE)
            kinetic(img, (110, 300), '20 YOSHLI', F(96, 'Black'), t, 7.4, GOLD)
            kinetic(img, (110, 410), 'TOSHKENTLIK YIGIT', F(96, 'Black'), t, 7.7)
            kinetic(img, (110, 560), 'tarixga bir qadam yaqinlashdi', F(56, 'SemiIt'), t, 9.1, WHITE, per=0.1)
C(0, 4.98, CR_PGN + '  ·  ' + CR_G)
if photo(PH_GE) is not None: C(4.98, 7.36, CR_GE)
C(7.36, 11.4, CR_S)

def versus(img, t, t0, score_t=None, l=0, r=0, cnt=True):
    k = prog(t, t0, 0.6)
    for side, ph, nm, fl, cx in ((0, PH_S, 'JAVOHIR SINDAROV', 'UZ', 500), (1, PH_G, 'GUKESH DOMMARAJU', 'IN', W - 500)):
        off = (1 - k) * (-400 if side == 0 else 400)
        im = graded(ph)
        size = 380
        if im is not None:
            s = size / min(im.size); c = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
            c = c.crop(((c.width - size) // 2, int(c.height * 0.06), (c.width - size) // 2 + size, int(c.height * 0.06) + size)).convert('RGBA')
            m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size, size), fill=255)
            c.putalpha(m)
            ring = Image.new('RGBA', (size + 16, size + 16)); ImageDraw.Draw(ring).ellipse((0, 0, size + 15, size + 15), fill=(GOLD if side == 0 else WHITE) + (255,))
            paste(img, ring, (cx - size / 2 - 8 + off, 250 - 8), k); paste(img, c, (cx - size / 2 + off, 250), k)
        txt(img, (cx + off, 680), nm, F(46, 'XB'), WHITE, k, anchor='mm')
        paste(img, flag(fl, 72), (cx - 36 + off, 720), k)
    if score_t is not None and t >= score_t:
        ks = prog(t, score_t, 0.4)
        rect(img, (W / 2 - 170, 330, W / 2 + 170, 520), RED, ks, 14)
        txt(img, (W / 2, 425), f'{l} : {r}', F(130, 'Black'), WHITE, ks, anchor='mm')

def s_intro(img, t):
    img.alpha_composite(BG)
    tag(img, t, 11.5, 'JAHON CHEMPIONLIGI MATCHI · JENEVA 2026', x=W / 2 - 430, y=90)
    if t < 20.0:
        versus(img, t, 12.0, 16.2, 3, 2)
        txt(img, (W / 2, 560), '5 partiyadan soʻng', F(34, 'Semi'), GREY, prog(t, 16.3), anchor='mm')
        if t > 18.6:
            txt(img, (W / 2, 840), 'HISOB JAVOHIR FOYDASIGA', F(54, 'Black'), GOLD, prog(t, 18.6), anchor='mm')
    else:
        items = [(20.0, 'Bu gʻalaba qanday keldi?'), (22.15, 'Qaysi xato hal qiluvchi boʻldi?'), (23.95, 'Oldinda nima kutmoqda?')]
        txt(img, (240, 270), 'BUGUN', F(40, 'Black'), RED, prog(t, 20.0))
        for i, (tt, s) in enumerate(items):
            k = prog(t, tt, 0.45); y = 360 + i * 150
            rect(img, (240, y, 240 + 1300 * k, y + 120), PANEL, 0.95, 8)
            rect(img, (240, y, 254, y + 120), GOLD, k)
            txt(img, (300, y + 60), f'{i + 1}', F(70, 'Black'), GOLD, k, anchor='lm')
            txt(img, (390, y + 60), s, F(58, 'XB'), WHITE, k, anchor='lm')
C(11.4, 20.0, 'FOTO: ChessKelly (CC BY 4.0); Frans Peeters (CC BY-SA 2.0) / Wikimedia Commons')

def s_tease(img, t):
    img.alpha_composite(BG)
    k = prog(t, 26.2, 0.6)
    fl = flag('UZ', 520)
    paste(img, fl, (W / 2 - 260, 170 + (1 - k) * 40), 0.25 * k)
    txt(img, (W / 2, 470), 'TARIXIY FAKT', F(150, 'Black'), GOLD, k, anchor='mm')
    kinetic(img, (W / 2, 610), 'Oʻzbekiston shaxmati tarixida', F(58, 'Bold'), t, 29.1, anchor='ma')
    kinetic(img, (W / 2, 690), 'birinchi marta', F(58, 'Bold'), t, 30.4, GOLD, anchor='ma')
    txt(img, (W / 2, 850), 'videoning oxirida', F(32, 'It'), GREY, prog(t, 27.5), anchor='mm')

def s_place(img, t):
    img.alpha_composite(kenburns(PH_CO, t, 32.6, 6.0, 1.02, 1.15, 0.5, 0.5, dx=0.1, darken=0.35))
    tag(img, t, 32.7, 'MATCH SHARTLARI')
    # pin
    k = prog(t, 34.5, 0.5)
    if k > 0:
        cx, cy = 1250, 430 - (1 - k) * 60
        d = ImageDraw.Draw(img)
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=RED + (255,))
        d.polygon([(cx - 26, cy + 20), (cx + 26, cy + 20), (cx, cy + 80)], fill=RED + (255,))
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=WHITE + (255,))
    lower_third(img, t, 34.5, 'KOLONYI (COLOGNY)', 'Jeneva yaqinida · Shveytsariya')

def s_rules(img, t):
    img.alpha_composite(BG)
    tag(img, t, 38.5, 'MATCH SHARTLARI')
    # timeline
    k = prog(t, 38.6, 1.2)
    x0, x1, y = 200, 1720, 300
    rect(img, (x0, y, x1, y + 10), (60, 80, 110), prog(t, 38.5), 4)
    rect(img, (x0, y, lerp(x0, x1, k), y + 10), GOLD, 1, 4)
    txt(img, (x0, y - 30), '24-NOYABR', F(44, 'Black'), WHITE, prog(t, 38.6), anchor='ld')
    txt(img, (x0, y + 40), 'boshlandi', F(28, 'Med'), GREY, prog(t, 38.8))
    txt(img, (x1, y - 30), '12-DEKABR', F(44, 'Black'), WHITE, prog(t, 40.6), anchor='rd')
    txt(img, (x1, y + 40), 'yakunlanadi', F(28, 'Med'), GREY, prog(t, 40.8), anchor='ra')
    # 14 games dots
    if t > 42.8:
        txt(img, (200, 470), '14 KLASSIK PARTIYA', F(54, 'Black'), WHITE, prog(t, 42.8))
        for i in range(14):
            kk = prog(t, 43.0 + i * 0.07, 0.3)
            cx = 230 + i * 80; cy = 590
            col = GOLD if i < 5 else (70, 90, 120)
            d = ImageDraw.Draw(img); r = 26 * kk
            if r > 1: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    if t > 45.3:
        k = prog(t, 45.3)
        rect(img, (200, 680, 1080, 800), PANEL, k, 10)
        txt(img, (240, 740), '7,5 OCHKO', F(70, 'Black'), GOLD, k, anchor='lm')
        txt(img, (640, 740), '= JAHON CHEMPIONI', F(44, 'XB'), WHITE, prog(t, 46.5), anchor='lm')
    if t > 49.5:
        k = prog(t, 49.5)
        rect(img, (1120, 680, 1720, 880), RED, k, 10)
        txt(img, (1150, 720), 'HISOB TENG BOʻLSA', F(36, 'Black'), WHITE, k)
        txt(img, (1150, 775), '12-dekabr: tez shaxmat', F(36, 'Semi'), WHITE, prog(t, 51.2))
        txt(img, (1150, 822), 'boʻyicha qoʻshimcha oʻyinlar', F(36, 'Semi'), WHITE, prog(t, 53.2))

def s_prize(img, t):
    img.alpha_composite(BG)
    tag(img, t, 54.9, 'SOVRIN JAMGʻARMASI', col=GOLD)
    counter(img, t, 55.2, 57.8, 2500000, lambda v: '$' + f'{v:,}'.replace(',', ' '), (W / 2, 430), F(200, 'Black'), GOLD)
    txt(img, (W / 2, 560), '2,5 million AQSh dollari', F(42, 'Semi'), GREY, prog(t, 56.4), anchor='mm')
    if t > 58.0:
        k = prog(t, 58.0)
        rect(img, (W / 2 - 600, 660, W / 2 + 600, 800), PANEL, k, 12)
        txt(img, (W / 2 - 560, 730), 'Har bir yutilgan partiya:', F(46, 'Bold'), WHITE, k, anchor='lm')
        txt(img, (W / 2 + 560, 730), '$200 000', F(70, 'Black'), GOLD, prog(t, 59.6), anchor='rm')

def s_gukesh(img, t):
    img.alpha_composite(blurred_bg(PH_G))
    portrait_panel(img, PH_G, t, 62.0, (170, 130, 690, 830), fy=0.3)
    tag(img, t, 61.9, 'RAQIB KIM?', x=820, y=150)
    kinetic(img, (820, 270), 'GUKESH', F(120, 'Black'), t, 62.9)
    kinetic(img, (820, 400), 'DOMMARAJU', F(70, 'XB'), t, 63.2, GREY)
    paste(img, flag('IN', 90), (820, 500), prog(t, 63.5))
    txt(img, (930, 530), 'Hindiston', F(40, 'Semi'), WHITE, prog(t, 63.5), anchor='lm')
    if t > 64.1:
        k = prog(t, 64.1); rect(img, (820, 620, 1760, 720), PANEL, k, 10)
        txt(img, (850, 670), '2024', F(60, 'Black'), GOLD, k, anchor='lm')
        txt(img, (1030, 670), '18 yoshida jahon chempioni', F(42, 'Bold'), WHITE, prog(t, 64.6), anchor='lm')
    if t > 67.2:
        k = prog(t, 67.2); rect(img, (820, 740, 1760, 840), RED, k, 10)
        txt(img, (850, 790), 'Tarixdagi eng yosh mutlaq chempion', F(42, 'XB'), WHITE, prog(t, 67.5), anchor='lm')
C(61.85, 70.3, CR_G)

def s_path(img, t):
    img.alpha_composite(blurred_bg(PH_S))
    portrait_panel(img, PH_S, t, 70.3, (1240, 120, 1760, 830), fy=0.3)
    tag(img, t, 70.3, 'JAVOHIRNING YOʻLI', col=GOLD)
    x = 160
    d = ImageDraw.Draw(img)
    ky = prog(t, 72.8, 15.0)
    rect(img, (x, 210, x + 6, 210 + 620 * ky), GOLD)
    items = [
        (73.3, 210, '2025', 'JAHON KUBOGI — GʻOLIB', [(76.2, 'Turnir tarixidagi eng yosh gʻolib'), (78.5, 'Birinchi oʻzbek gʻolib')]),
        (80.4, 520, '2026 · BAHOR', 'NOMZODLAR TURNIRI, KIPR', [(84.7, 'Birorta ham partiya yutqazmadi'), (86.3, '14 partiyada 10 ochko'), (88.6, 'Karuana va boshqa kuchli grossmeysterlardan oldinda')]),
    ]
    for tt, y, yr, head, subs in items:
        k = prog(t, tt)
        if k <= 0: continue
        r = 18 * k; d.ellipse((x + 3 - r, y + 20 - r, x + 3 + r, y + 20 + r), fill=RED + (255,))
        txt(img, (x + 50, y), yr, F(40, 'Black'), GOLD, k)
        txt(img, (x + 50, y + 52), head, F(50, 'Black'), WHITE, prog(t, tt + 0.2))
        for j, (ts, s) in enumerate(subs):
            txt(img, (x + 50, y + 125 + j * 52), '— ' + s, F(36, 'Semi'), (220, 228, 240), prog(t, ts))
C(70.3, 92.8, CR_S)

def s_rating(img, t):
    img.alpha_composite(BG)
    tag(img, t, 92.8, 'FIDE REYTINGI')
    rows = [(95.1, 'SINDAROV', 2782, 'UZ', GOLD), (99.95, 'GUKESH', 2710, 'IN', WHITE)]
    for i, (tt, nm, v, fl, col) in enumerate(rows):
        y = 230 + i * 200; k = prog(t, tt, 0.4)
        if k <= 0: continue
        paste(img, flag(fl, 84), (160, y + 8), k)
        txt(img, (270, y + 36), nm, F(52, 'Black'), WHITE, k, anchor='lm')
        frac = (v - 2600) / (2800 - 2600)
        kb = prog(t, tt + 0.2, 1.0)
        rect(img, (620, y, 620 + 1000 * frac * kb, y + 76), col, 1, 6)
        counter(img, t, tt + 0.2, tt + 1.2, v, str, (640 + 1000 * frac * kb, y + 38), F(56, 'Black'), WHITE, anchor='lm')
    if t > 97.9:
        k = prog(t, 97.9)
        rect(img, (620, 320, 960, 370), RED, k, 6)
        txt(img, (790, 345), 'JAHONDA 4-OʻRIN', F(30, 'Black'), WHITE, k, anchor='mm')
    txt(img, (W - 160, 520), '* Reytinglar match boshlanishidagi holat', F(22, 'It'), GREY, prog(t, 96.0), anchor='ra')
    if t > 102.2:
        k = prog(t, 102.2)
        rect(img, (0, 800, W, 940), (0, 0, 0), 0.6 * k)
        kinetic(img, (W / 2, 820), 'Reyting hech narsani kafolatlamaydi', F(60, 'XB'), t, 102.2, anchor='ma')
    if t > 106.0:
        stamp(img, t, 106.0, 'ASAB HAL QILADI', W / 2, 650, GOLD, 80, rot=-4)

GAMES = [(1, 'Sindarov', 'Ispan partiyasi, Berlin', '38 yurish'), (2, 'Gukesh', 'London tizimi', '20 yurish'),
         (3, 'Sindarov', 'Ispan partiyasi, Berlin', '60 yurish'), (4, 'Gukesh', 'Petrov himoyasi', '34 yurish')]

def s_games(img, t):
    img.alpha_composite(BG)
    tag(img, t, 108.2, 'MATCH QANDAY KECHMOQDA')
    for i, (n, white, op, ln) in enumerate(GAMES):
        tt = 110.5 + i * 0.35
        k = prog(t, tt)
        if k <= 0: continue
        x = 120 + i * 430; y = 260 + (1 - k) * 40
        hl = (i == 1 and 112.7 <= t < 116.5) or (i == 3 and 116.5 <= t < 120.9)
        rect(img, (x, y, x + 400, y + 420), RED if hl else PANEL, k, 14)
        txt(img, (x + 30, y + 30), f'{n}-PARTIYA', F(36, 'Black'), GOLD if not hl else WHITE, k)
        txt(img, (x + 200, y + 175), '½ – ½', F(96, 'Black'), WHITE, k, anchor='mm')
        txt(img, (x + 30, y + 270), 'DURANG', F(30, 'Black'), (200, 210, 225), k)
        txt(img, (x + 30, y + 315), f'Oq: {white}', F(26, 'Semi'), WHITE, k)
        txt(img, (x + 30, y + 350), op, F(24, 'Med'), (210, 218, 230), k)
        txt(img, (x + 30, y + 382), ln, F(24, 'Med'), (210, 218, 230), k)
    if 112.7 <= t < 116.5:
        lower_third(img, t, 112.7, '2-PARTIYA: 20 YURISHDA DURANG', 'Oʻyinchilar bor-yoʻgʻi 20 yurishda kelishib oldi', y=760)
    if 116.5 <= t < 120.9:
        lower_third(img, t, 116.5, '4-PARTIYA: 3 MARTA TAKRORLANISH', 'Gukesh pozitsiya uch marta takrorlanganini qayd etdi', y=760)
    if t >= 120.9:
        k = prog(t, 120.9)
        rect(img, (0, 720, W, 900), (0, 0, 0), 0.7 * k)
        txt(img, (W / 2, 810), '«Match zerikarli boʻlyapti»', F(70, 'SemiIt'), WHITE, k, anchor='mm')
        txt(img, (W / 2, 870), 'koʻpchilik muxlislar fikri', F(28, 'Med'), GREY, prog(t, 121.5), anchor='mm')

def s_quote1(img, t):
    img.alpha_composite(blurred_bg(PH_S))
    portrait_panel(img, PH_S, t, 124.7, (1300, 160, 1760, 790), fy=0.3)
    txt(img, (120, 170), '4-PARTIYADAN SOʻNG', F(34, 'Black'), RED, prog(t, 124.7))
    quote_card(img, t, 127.2, 'Shaxmat aslida teng oʻyin. Ikki tomon ham yaxshi oʻynasa, natija doim durang boʻladi.', 'JAVOHIR SINDAROV', y=330, maxw=1050)
C(124.7, 132.3, CR_S)

def s_game5(img, t):
    img.alpha_composite(BG)
    tag(img, t, 132.3, '5-PARTIYA · 29-NOYABR')
    sched = [(140.3, 1)] + [(142.6 + i * 0.75, p) for i, p in enumerate(range(2, 16))]
    arrow = (chess.G1, chess.F3) if 140.3 <= t < 142.6 else None
    board_frame(img, 120, 175, 90, t, sched, 0, arrow=arrow)
    x = 920
    txt(img, (x, 200), 'OQ DONALAR:', F(34, 'Black'), GREY, prog(t, 136.7))
    txt(img, (x, 245), 'JAVOHIR SINDAROV', F(58, 'Black'), WHITE, prog(t, 136.9))
    if t > 140.3:
        rect(img, (x, 350, x + 380, 450), GOLD, prog(t, 140.3), 10)
        txt(img, (x + 190, 400), '1. Nf3', F(64, 'Black'), NAVY, prog(t, 140.4), anchor='mm')
        txt(img, (x + 400, 400), 'Ot f3 ga', F(36, 'Semi'), GREY, prog(t, 140.6), anchor='lm')
    if t > 142.4:
        k = prog(t, 142.4)
        txt(img, (x, 490), 'DEBYUT:', F(30, 'Black'), GREY, k)
        txt(img, (x, 530), 'QIROLLIK HIND HUJUMI', F(56, 'Black'), GOLD, k)
        txt(img, (x, 600), "(King's Indian Attack)", F(30, 'It'), GREY, prog(t, 142.8))
    if t > 145.0:
        txt(img, (x, 670), '— Katta nazariy tayyorgarlik talab qilmaydi', F(32, 'Semi'), WHITE, prog(t, 145.0))
    if t > 147.2:
        txt(img, (x, 720), '— Bevosita kurashga chorlaydigan tizim', F(32, 'Semi'), WHITE, prog(t, 147.2))
    if t > 149.66:
        k = prog(t, 149.66)
        rect(img, (x - 20, 790, 1840, 900), RED, k, 10)
        txt(img, (x + 10, 845), '«Men shunchaki kurash boʻlishini xohlayman»', F(40, 'SemiIt'), WHITE, k, anchor='lm')
        txt(img, (1820, 920), '— Javohir Sindarov, oʻyindan oldin', F(24, 'Med'), GREY, prog(t, 150.2), anchor='ra')
C(132.3, 154.3, CR_PGN)

def s_blunder(img, t):
    img.alpha_composite(BG)
    tag(img, t, 154.3, 'BURILISH NUQTASI · 31-YURISH')
    sched = [(160.5, 62)] + [(166.7 + i * (3.6 / 31), p) for i, p in enumerate(range(63, 94))]
    if t < 160.5:
        arrow = None; hl = None
    elif t < 166.6:
        arrow = (chess.D5, chess.D2); hl = [chess.D2]
    else:
        arrow = None; hl = None
    b, m, k = board_frame(img, 120, 175, 90, t, sched, 61, arrow=arrow, arrow_col=(230, 40, 50, 210), hl=hl, hl_col=(230, 40, 50, 120))
    x = 920
    if t > 156.9:
        k = prog(t, 156.9)
        rect(img, (x, 190, x + 560, 300), PANEL, k, 10)
        txt(img, (x + 30, 245), 'GUKESH SOATI', F(30, 'Black'), GREY, k, anchor='lm')
        txt(img, (x + 530, 245), '< 10:00', F(60, 'Black'), RED, prog(t, 157.8), anchor='rm')
    if t > 159.5:
        k = prog(t, 159.5)
        txt(img, (x, 360), '31... Qd2', F(110, 'Black'), WHITE, k)
        txt(img, (x, 490), 'Farzin d2 katagiga', F(38, 'Semi'), GREY, prog(t, 160.5))
    if 162.2 <= t < 168.3:
        stamp(img, t, 162.2, 'QOʻPOL XATO ??', 1380, 640, RED, 84, rot=-5)
    if t > 164.9:
        txt(img, (x, 770), 'Oʻyin Javohir uchun yutuqli boʻlib qoldi', F(38, 'Bold'), GOLD, prog(t, 164.9))
    if t > 166.6:
        ply = min(93, max(62, 62 + int((t - 166.7) / (3.6 / 31)) + 1))
        txt(img, (x, 840), 'Davomi: ' + san_of(ply), F(34, 'Semi'), WHITE, prog(t, 166.6))
    if t > 170.4:
        k = prog(t, 170.4)
        rect(img, (x - 20, 890, 1840, 990), RED, k, 10)
        txt(img, (x + 10, 940), '47. e7 · GUKESH TASLIM BOʻLDI · 1–0', F(44, 'Black'), WHITE, k, anchor='lm')
C(154.3, 172.9, CR_PGN)

def s_quotes(img, t):
    if t < 178.9:
        img.alpha_composite(blurred_bg(PH_S))
        portrait_panel(img, PH_S, t, 172.9, (1300, 160, 1760, 790), fy=0.3)
        txt(img, (120, 170), 'OʻYINDAN SOʻNG', F(34, 'Black'), RED, prog(t, 172.9))
        quote_card(img, t, 174.7, 'Farzin d2 ga yurgandan keyin yutganimga 100 foiz ishonchim komil edi.', 'JAVOHIR SINDAROV', y=330, maxw=1050)
    else:
        img.alpha_composite(blurred_bg(PH_G))
        portrait_panel(img, PH_G, t, 178.9, (160, 160, 620, 790), fy=0.3)
        quote_card(img, t, 178.95, 'Partiyani yutqazish yoqimsiz, lekin bu oʻyinning bir qismi. Endi keyingi partiyaga eʼtibor qarataman.', 'GUKESH DOMMARAJU', x=760, y=230, maxw=1000, size=48)
        if t > 185.9:
            k = prog(t, 185.9)
            rect(img, (760, 800, 1800, 900), RED, k, 10)
            txt(img, (790, 850), 'Tayyorgarligini yaxshi eslay olmaganini tan oldi', F(36, 'Bold'), WHITE, k, anchor='lm')
C(172.9, 178.9, CR_S); C(178.9, 190.8, CR_G)

def s_history(img, t):
    if t < 202.9:
        img.alpha_composite(blurred_bg(PH_K))
        portrait_panel(img, PH_K, t, 193.4, (1260, 150, 1760, 815), fy=0.3)
        tag(img, t, 190.8, 'TARIXIY FAKT', col=GOLD)
        if t > 193.4:
            txt(img, (150, 230), '2004', F(170, 'Black'), GOLD, prog(t, 193.4))
            kinetic(img, (150, 430), 'RUSTAM QOSIMJONOV', F(70, 'Black'), t, 195.3)
            txt(img, (150, 530), 'Toshkentlik grossmeyster', F(38, 'Semi'), GREY, prog(t, 195.8))
            txt(img, (150, 600), 'FIDE versiyasi boʻyicha jahon chempioni', F(44, 'Bold'), WHITE, prog(t, 196.9))
        if t > 199.4:
            k = prog(t, 199.4)
            rect(img, (150, 690, 1100, 790), RED, k, 10)
            txt(img, (180, 740), 'Nokaut tizimidagi turnirda qoʻlga kiritilgan', F(36, 'Bold'), WHITE, k, anchor='lm')
    else:
        img.alpha_composite(BG)
        tag(img, t, 202.9, 'FARQ NIMADA?')
        cols = [(150, 'NOKAUT TURNIRI', '2004 · Qosimjonov', 'CHEMPION ✓', GREEN, 202.9),
                (990, 'AMALDAGI CHEMPION BILAN\nKLASSIK MATCH', 'Oʻzbekiston vakili', 'HALI GʻOLIB YOʻQ', RED, 204.3)]
        for x, h1, h2, res, col, tt in cols:
            k = prog(t, tt)
            if k <= 0: continue
            rect(img, (x, 200, x + 780, 720), PANEL, k, 14)
            y = 240
            for ln in h1.split('\n'):
                txt(img, (x + 40, y), ln, F(46, 'Black'), WHITE, k); y += 60
            txt(img, (x + 40, 400), h2, F(36, 'Semi'), GREY, k)
            rect(img, (x + 40, 560, x + 740, 660), col, prog(t, tt + 0.8), 10)
            txt(img, (x + 390, 610), res.replace('✓', ''), F(46, 'Black'), WHITE, prog(t, tt + 0.9), anchor='mm')
        if t > 209.4:
            k = prog(t, 209.4)
            rect(img, (0, 780, W, 900), GOLD, k)
            txt(img, (W / 2, 840), 'JAVOHIR BUNGA JUDA YAQIN', F(64, 'Black'), NAVY, k, anchor='mm')
if photo(PH_K) is not None: C(193.4, 202.9, CR_K)

def s_audience(img, t):
    img.alpha_composite(BG)
    tag(img, t, 212.1, 'OʻZBEKISTON MATCHNI KUZATMOQDA')
    counter(img, t, 216.6, 221.8, 2000000, lambda v: f'{v:,}'.replace(',', ' ') + ('+' if v >= 2000000 else ''), (W / 2, 380), F(190, 'Black'), GOLD)
    txt(img, (W / 2, 510), 'UzChess · oʻzbek tilidagi translyatsiya · 5-partiya, bir kecha', F(38, 'Semi'), WHITE, prog(t, 217.0), anchor='mm')
    if t > 222.56:
        txt(img, (W / 2, 590), 'Koʻplab futbol oʻyinlari ham yigʻa olmaydigan natija', F(40, 'Bold'), GREY, prog(t, 222.56), anchor='mm')
    if t > 225.64:
        k = prog(t, 225.64)
        rect(img, (260, 670, W - 260, 790), PANEL, k, 12)
        txt(img, (W / 2, 710), 'Davlat rahbari ham matchni kuzatib bormoqda', F(42, 'XB'), WHITE, k, anchor='mm')
        txt(img, (W / 2, 760), 'Javohirning dastlabki partiyalardagi oʻyinini yuqori baholagan', F(30, 'Semi'), GREY, prog(t, 228.5), anchor='mm')
    if t > 231.58:
        k = prog(t, 231.58)
        rect(img, (0, 820, W, 920), RED, k)
        txt(img, (W / 2, 870), 'LEKIN HALI HECH NARSA HAL BOʻLGANI YOʻQ', F(52, 'Black'), WHITE, k, anchor='mm')
C(216.6, 233.8, 'Raqamlar: diktor maʼlumoti (UzChess translyatsiyasi)')

DAYS = [('30', 'NOY', 'G6'), ('1', 'DEK', 'R'), ('2', 'DEK', 'G7'), ('3', 'DEK', 'G8'), ('4', 'DEK', 'G9'), ('5', 'DEK', 'R'), ('6', 'DEK', 'G10'),
        ('7', 'DEK', 'G11'), ('8', 'DEK', 'G12'), ('9', 'DEK', 'R'), ('10', 'DEK', 'G13'), ('11', 'DEK', 'G14'), ('12', 'DEK', 'TB')]

def calendar(img, t, t0, x0=89, y0=300, hl_rest=None, hl_bday=None, hl_g6=None):
    cw = 124
    for i, (d, mo, kind) in enumerate(DAYS):
        k = prog(t, t0 + i * 0.05, 0.35)
        if k <= 0: continue
        x = x0 + i * (cw + 10); y = y0 + (1 - k) * 30
        col = PANEL
        if kind == 'R' and hl_rest is not None and t >= hl_rest: col = (70, 80, 100)
        if kind == 'TB': col = (90, 30, 40)
        if hl_g6 is not None and i == 0 and t >= hl_g6: col = RED
        if hl_bday is not None and d == '8' and t >= hl_bday: col = GOLD
        rect(img, (x, y, x + cw, y + 190), col, k, 10)
        fg = NAVY if col == GOLD else WHITE
        txt(img, (x + cw / 2, y + 58), d, F(64, 'Black'), fg, k, anchor='mm')
        txt(img, (x + cw / 2, y + 108), mo, F(24, 'Bold'), fg, k, anchor='mm')
        lab = {'R': 'dam olish', 'TB': 'taybreyk'}.get(kind, kind.replace('G', '') + '-partiya')
        txt(img, (x + cw / 2, y + 152), lab, F(20, 'Semi'), fg, k, anchor='mm')

def s_ahead(img, t):
    img.alpha_composite(BG)
    tag(img, t, 233.8, 'OLDINDA 9 TA PARTIYA')
    calendar(img, t, 234.0, hl_rest=240.44, hl_g6=235.58)
    if t > 235.58:
        lower_third(img, t, 235.58, '6-PARTIYA: GUKESH OQ DONALARDA', 'Gukesh javob qaytarishga harakat qilishi aniq', y=560)
    if t > 248.28:
        k = prog(t, 248.28)
        rect(img, (0, 800, W, 920), (0, 0, 0), 0.6 * k)
        txt(img, (W / 2, 840), '1 ochko farq — katta ustunlik,', F(48, 'XB'), WHITE, k, anchor='mm')
        txt(img, (W / 2, 895), 'lekin u bir kunda yoʻqolib ketishi ham mumkin', F(40, 'Semi'), GOLD, prog(t, 250.6), anchor='mm')
C(233.8, 253.1, 'Taqvim: match jadvali (dam olish kunlari 1, 5, 9-dekabr; taybreyk 12-dekabr)')

def s_summary(img, t):
    img.alpha_composite(BG)
    if t < 261.26:
        tag(img, t, 253.1, 'XULLAS')
        versus(img, t, 253.3, 253.8, 3, 2)
        if t > 256.16:
            k = prog(t, 256.16)
            rect(img, (W / 2 - 560, 800, W / 2 + 560, 900), GOLD, k, 10)
            txt(img, (W / 2, 850), '7,5 ochko → shaxmatdagi eng oliy unvon', F(46, 'Black'), NAVY, k, anchor='mm')
    else:
        tag(img, t, 261.26, '8-DEKABR', col=GOLD)
        calendar(img, t, 261.3, hl_rest=0, hl_bday=262.3)
        kinetic(img, (W / 2, 580), 'Javohirning tugʻilgan kuni', F(78, 'Black'), t, 262.3, GOLD, anchor='ma')
        txt(img, (W / 2, 700), 'Matchning eng muhim kunlari aynan shu paytga toʻgʻri kelmoqda', F(38, 'Semi'), WHITE, prog(t, 263.7), anchor='mm')
C(253.1, 261.26, 'FOTO: ChessKelly (CC BY 4.0); Frans Peeters (CC BY-SA 2.0) / Wikimedia Commons')

def s_cta(img, t):
    img.alpha_composite(BG)
    tag(img, t, 268.0, 'SIZNINGCHA-CHI?')
    kinetic(img, (W / 2, 260), 'Javohir bu ustunlikni', F(80, 'Black'), t, 269.0, anchor='ma')
    kinetic(img, (W / 2, 360), 'oxirigacha saqlab qola oladimi?', F(80, 'Black'), t, 269.6, GOLD, anchor='ma')
    kinetic(img, (W / 2, 490), 'Match qanday hisobda tugaydi?', F(56, 'Bold'), t, 272.2, anchor='ma')
    if t > 273.98:
        k = prog(t, 273.98)
        rect(img, (W / 2 - 420, 600, W / 2 + 420, 680), PANEL, k, 40)
        txt(img, (W / 2, 640), 'Fikringizni izohlarda yozing', F(40, 'Bold'), WHITE, k, anchor='mm')
    if t > 275.34:
        k = prog(t, 275.34); pulse = 1 + 0.04 * math.sin((t - 275.34) * 8)
        w_ = 340 * pulse
        rect(img, (W / 2 - w_, 720, W / 2 + w_, 820), RED, k, 50)
        txt(img, (W / 2, 770), 'OBUNA BOʻLING', F(50, 'Black'), WHITE, k, anchor='mm')
    if t > 279.18:
        k = prog(t, 279.18)
        rect(img, (0, 860, W, 1000), GOLD, k)
        txt(img, (W / 2, 930), 'JAVOHIRGA OMAD!', F(80, 'Black'), NAVY, k, anchor='mm')

SCENES = [(0, s_hook), (11.4, s_intro), (26.2, s_tease), (32.6, s_place), (38.5, s_rules), (54.9, s_prize), (61.85, s_gukesh),
          (70.3, s_path), (92.8, s_rating), (108.2, s_games), (124.7, s_quote1), (132.3, s_game5), (154.3, s_blunder),
          (172.9, s_quotes), (190.8, s_history), (212.1, s_audience), (233.8, s_ahead), (253.1, s_summary), (268.0, s_cta)]
if photo(PH_CO) is not None: C(32.6, 38.5, CR_CO)

def frame(t):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    fn = SCENES[0][1]
    for t0, f in SCENES:
        if t >= t0: fn = f
    fn(img, t)
    ton = 11.4 <= t < 268.0
    if ton:
        ticker(img, t, 11.4)
        scorebug(img, t, 12.0, 268.0) if not (11.4 <= t < 20.0 or 253.1 <= t < 261.3) else None
    for a, b, s in CREDITS:
        if a <= t < b:
            credit(img, s, clamp((t - a) * 4) * clamp((b - t) * 4), ton)
    for tc in [c for c, _ in SCENES[1:]] + [7.36, 178.9, 202.9, 261.26]:
        wipe(img, t, tc)
    # fade in/out
    if t < 0.25 or t > DUR - 0.6:
        a = clamp(t / 0.25) if t < 0.25 else clamp((DUR - t) / 0.6)
        img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, a)
    return img.convert('RGB')

def main():
    global BG
    BG = make_bg()
    s, e, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if out.endswith('.png'):
        frame(s / FPS).save(out); return
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(s, e):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main()
