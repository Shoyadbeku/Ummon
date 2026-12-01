# -*- coding: utf-8 -*-
# Motion-graphics layer: draws all overlays for a given time t onto an RGBA canvas.
import math, json
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import sys; sys.path.insert(0, 'tools')
from edit import *

W, H = 1920, 1080
NAVY = (10, 27, 54); NAVY2 = (17, 42, 84); RED = (226, 35, 42); WHITE = (255, 255, 255)
GOLD = (255, 196, 0); GREY = (190, 200, 215); RED2 = (255, 70, 60)
FD = '/usr/share/fonts/opentype/inter/'

@lru_cache(None)
def F(size, w='Bold'):
    name = {'Black': 'InterDisplay-Black.otf', 'XB': 'InterDisplay-ExtraBold.otf', 'Bold': 'Inter-Bold.otf',
            'Semi': 'Inter-SemiBold.otf', 'Med': 'Inter-Medium.otf', 'Reg': 'Inter-Regular.otf'}[w]
    return ImageFont.truetype(FD + name, size)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]
def th(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[3] - b[1]

def wrap(d, text, f, maxw):
    out = []
    for para in text.split('\n'):
        line = ''
        for word in para.split(' '):
            cand = (line + ' ' + word).strip()
            if tw(d, cand, f) <= maxw: line = cand
            else:
                if line: out.append(line)
                line = word
        out.append(line)
    return out

def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def fade(img, a):
    if a >= 0.999: return img
    if a <= 0.001: return None
    r, g, b, al = img.split()
    al = al.point(lambda v: int(v * a))
    img.putalpha(al); return img

def life(lt, dur, fin=0.35, fout=0.3):
    return min(eo(lt / fin), clamp((dur - lt) / fout))

def shadow_text(d, xy, s, f, fill=WHITE, sh=3, anchor='la'):
    x, y = xy
    d.text((x + sh, y + sh), s, font=f, fill=(0, 0, 0, 150), anchor=anchor)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def panel(d, box, fill=NAVY + (225,), r=0):
    if r: d.rounded_rectangle(box, r, fill=fill)
    else: d.rectangle(box, fill=fill)

# ------------------------------------------------------------- elements
def el_credit(img, text, lt, dur):
    d = ImageDraw.Draw(img); f = F(21, 'Semi')
    k = text.split(':', 1)
    a = life(lt, dur, 0.4, 0.2)
    x, y = 36, H - 46 - 48
    w1 = tw(d, k[0] + ':', f); w2 = tw(d, k[1], f)
    d.rectangle([x, y, x + w1 + w2 + 34, y + 34], fill=(0, 0, 0, int(165 * a)))
    d.text((x + 12, y + 6), k[0] + ':', font=f, fill=RED2 + (int(255 * a),))
    d.text((x + 16 + w1, y + 6), k[1], font=f, fill=(255, 255, 255, int(240 * a)))

def el_ticker(img, t):
    t0, t1, text = TICKER
    if not (t0 <= t <= t1): return
    lt = t - t0; a = life(lt, t1 - t0, 0.6, 0.4)
    d = ImageDraw.Draw(img); y = H - 46
    off = int((1 - eo(lt / 0.6)) * 46)
    y += off
    d.rectangle([0, y, W, H], fill=NAVY + (int(235 * a),))
    f = F(24, 'Bold')
    s = text * 6; pw = tw(d, text, f)
    x0 = 250 - ((lt * 130) % pw)
    d.text((x0, y + 10), s, font=f, fill=(255, 255, 255, int(255 * a)))
    d.rectangle([0, y, 222, H], fill=RED + (int(255 * a),))
    d.text((24, y + 10), 'YANGILIK', font=F(24, 'Black'), fill=(255, 255, 255, int(255 * a)))
    # live dot + clock-like label
    d.rectangle([222, y, 230, H], fill=(255, 255, 255, int(255 * a)))

def el_bug(img, t):
    if not (19.1 <= t <= 291.3): return
    a = min(eo((t - 19.1) / 0.6), clamp((291.3 - t) / 0.4))
    d = ImageDraw.Draw(img); f = F(24, 'Black')
    s = 'PATENT 2027'; w = tw(d, s, f)
    x, y = W - 60 - w - 40, 44
    d.rectangle([x, y, x + w + 40, y + 42], fill=NAVY + (int(220 * a),))
    blink = 0.55 + 0.45 * math.sin(t * 4)
    d.ellipse([x + 12, y + 15, x + 24, y + 27], fill=RED + (int(255 * a * blink),))
    d.text((x + 32, y + 8), s, font=f, fill=(255, 255, 255, int(255 * a)))

def el_big(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.3, 0.25)
    sc = 1.25 - 0.25 * eo(lt / 0.35)
    f = F(int(190 * sc), 'Black')
    col = RED2 if p.get('color') == 'red' else WHITE
    cx, cy = W // 2, H // 2 - 60
    s = p['text']
    # background soft band
    d.rectangle([0, cy - 150, W, cy + 170], fill=(0, 0, 0, int(95 * a)))
    shadow_text(d, (cx, cy), s, f, fill=col + (int(255 * a),), sh=5, anchor='mm')
    fs = F(40, 'XB'); sub = p['sub']; sw = tw(d, sub, fs)
    yy = cy + 112
    d.rectangle([cx - sw // 2 - 22, yy - 6, cx + sw // 2 + 22, yy + 50], fill=RED + (int(255 * a),))
    d.text((cx, yy + 22), sub, font=fs, fill=(255, 255, 255, int(255 * a)), anchor='mm')

def el_big2(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.3, 0.25)
    # replace: shift first big? -> draw as a second card on the right lower
    x = W // 2; y = H // 2 + 200 + int((1 - eo(lt / 0.35)) * 40)
    f = F(84, 'Black'); s = p['text'] + '  ' + p['sub']
    w = tw(d, s, f)
    d.rectangle([x - w // 2 - 30, y - 10, x + w // 2 + 30, y + 100], fill=NAVY + (int(235 * a),))
    d.text((x, y + 45), s, font=f, fill=GOLD + (int(255 * a),), anchor='mm')

def el_tag(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    f = F(40, 'Black'); s = p['text']; w = tw(d, s, f)
    x = 60 - int((1 - eo(lt / 0.45)) * (w + 120)); y = 60
    d.rectangle([x, y, x + w + 48, y + 66], fill=RED + (int(255 * a),))
    d.text((x + 24, y + 11), s, font=f, fill=(255, 255, 255, int(255 * a)))
    d.rectangle([x, y + 66, x + w + 48, y + 72], fill=(255, 255, 255, int(255 * a)))

def el_kinetic(img, p, lt, dur):
    d = ImageDraw.Draw(img)
    words = p['text'].split(' '); f = F(124, 'Black')
    a_out = clamp((dur - lt) / 0.25)
    total = sum(tw(d, w_, f) for w_ in words) + 36 * (len(words) - 1)
    x = (W - total) // 2; y = H // 2 - 70
    d.rectangle([0, y - 40, W, y + 190], fill=(0, 0, 0, int(120 * a_out)))
    for i, w_ in enumerate(words):
        wl = lt - i * 0.22
        if wl < 0: break
        a = eo(wl / 0.2) * a_out
        dy = int((1 - eo(wl / 0.2)) * 50)
        col = RED2 if i >= len(words) - 1 else WHITE
        shadow_text(d, (x, y + dy), w_, f, fill=col + (int(255 * a),), sh=5)
        x += tw(d, w_, f) + 36

def el_title(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.5, 0.4)
    # left gradient
    g = np.zeros((H, W, 4), np.uint8); xs = np.linspace(1, 0, W) ** 1.4
    g[..., 0:3] = NAVY; g[..., 3] = (xs * 230 * a).astype(np.uint8)[None, :]
    img.alpha_composite(Image.fromarray(g, 'RGBA'))
    d = ImageDraw.Draw(img)
    x = 110; y = 330
    fk = F(34, 'Black'); k = p['kicker']; kw = tw(d, k, fk)
    wipe = eo(lt / 0.5)
    d.rectangle([x, y, x + int((kw + 40) * wipe), y + 56], fill=RED + (int(255 * a),))
    if wipe > 0.9: d.text((x + 20, y + 9), k, font=fk, fill=(255, 255, 255, int(255 * a)))
    ft = F(112, 'Black')
    for i, line in enumerate(p['text'].split('\n')):
        ll = lt - 0.25 - i * 0.18
        if ll < 0: continue
        aa = eo(ll / 0.4) * a; dx = int((1 - eo(ll / 0.4)) * 80)
        shadow_text(d, (x - dx, y + 90 + i * 124), line, ft, fill=(255, 255, 255, int(255 * aa)), sh=5)
    ll = lt - 0.9
    if ll > 0:
        aa = eo(ll / 0.4) * a
        d.rectangle([x, y + 352, x + 120, y + 360], fill=RED + (int(255 * aa),))
        d.text((x, y + 380), p['sub'], font=F(40, 'Semi'), fill=(225, 232, 245, int(255 * aa)))

def el_bullets(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    x0 = 80 - int((1 - eo(lt / 0.45)) * 700); y0 = 250; w = 820
    n = len(p['items'])
    d.rectangle([x0, y0, x0 + w, y0 + 110 + n * 104], fill=NAVY + (int(228 * a),))
    d.rectangle([x0, y0, x0 + 12, y0 + 110 + n * 104], fill=RED + (int(255 * a),))
    d.text((x0 + 48, y0 + 34), p['head'], font=F(34, 'Black'), fill=RED2 + (int(255 * a),))
    for i, (ti, s) in enumerate(p['items']):
        ll = t - ti
        if ll < 0: continue
        aa = eo(ll / 0.3) * a; dx = int((1 - eo(ll / 0.3)) * 40)
        yy = y0 + 100 + i * 104
        d.ellipse([x0 + 48 + dx, yy + 14, x0 + 92 + dx, yy + 58], fill=RED + (int(255 * aa),))
        d.text((x0 + 70 + dx, yy + 36), str(i + 1), font=F(28, 'Black'), fill=(255, 255, 255, int(255 * aa)), anchor='mm')
        d.text((x0 + 116 + dx, yy + 14), s, font=F(42, 'Bold'), fill=(255, 255, 255, int(255 * aa)))

def el_chip(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.35, 0.25)
    f = F(44, 'Black'); s = p['text']; w = tw(d, s, f)
    wipe = eo(lt / 0.4)
    x = 60; y = H - 46 - 48 - 30 - 86
    d.rectangle([x, y, x + 14, y + 80], fill=RED + (int(255 * a),))
    d.rectangle([x + 14, y, x + 14 + int((w + 56) * wipe), y + 80], fill=NAVY + (int(235 * a),))
    if wipe > 0.5:
        img2 = layer(); d2 = ImageDraw.Draw(img2)
        d2.text((x + 42, y + 15), s, font=f, fill=(255, 255, 255, int(255 * a * clamp((wipe - 0.5) * 3))))
        img2 = img2.crop((0, 0, x + 14 + int((w + 56) * wipe), H)); img.alpha_composite(img2, (0, 0))

def el_section(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.25, 0.25)
    cy = H // 2
    wl = eo(lt / 0.5)
    d.rectangle([W // 2 - int(700 * wl), cy + 70, W // 2 + int(700 * wl), cy + 78], fill=RED + (int(255 * a),))
    d.text((W // 2, cy - 130), p['num'], font=F(80, 'Black'), fill=RED2 + (int(255 * a),), anchor='mm')
    sc = 1.08 - 0.08 * eo(lt / 0.5)
    shadow_text(d, (W // 2, cy - 10), p['text'], F(int(120 * sc), 'Black'), fill=(255, 255, 255, int(255 * a)), sh=5, anchor='mm')

def el_lower3(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.45, 0.3)
    x = 60; y = 760
    fn = F(54, 'Black'); ft = F(34, 'Semi')
    wn = tw(d, p['name'], fn) + 60; wt = tw(d, p['title'], ft) + 50
    wl = eo(lt / 0.45)
    d.rectangle([x, y, x + int(wn * wl), y + 84], fill=(255, 255, 255, int(245 * a)))
    d.rectangle([x, y + 84, x + int(wt * eo((lt - 0.15) / 0.45)), y + 136], fill=RED + (int(255 * a),))
    if wl > 0.8:
        d.text((x + 30, y + 14), p['name'], font=fn, fill=NAVY + (int(255 * a),))
    if lt > 0.45:
        d.text((x + 25, y + 92), p['title'], font=ft, fill=(255, 255, 255, int(255 * a)))

def el_datechip(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    fd = F(52, 'Black'); ft = F(34, 'Semi')
    lines = wrap(d, p['text'], ft, 600)
    wd = tw(d, p['date'], fd) + 50
    bw = max(wd, max(tw(d, l, ft) for l in lines) + 50)
    x = W - 80 - bw + int((1 - eo(lt / 0.45)) * (bw + 100)); y = 140
    d.rectangle([x, y, x + wd, y + 80], fill=RED + (int(255 * a),))
    d.text((x + 25, y + 10), p['date'], font=fd, fill=(255, 255, 255, int(255 * a)))
    hh = 26 + 46 * len(lines)
    d.rectangle([x, y + 80, x + bw, y + 80 + hh], fill=NAVY + (int(230 * a),))
    for i, l in enumerate(lines):
        d.text((x + 25, y + 96 + i * 46), l, font=ft, fill=(255, 255, 255, int(255 * a)))

def el_timeline(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    d.text((W // 2, 150), 'QONUN QACHON KUCHGA KIRADI?', font=F(56, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.rectangle([W // 2 - 90, 190, W // 2 + 90, 196], fill=RED + (int(255 * a),))
    xL, xR, y = 240, 1680, 470
    prog = eo(lt / 1.6)
    d.rectangle([xL, y - 4, xL + int((xR - xL) * prog), y + 4], fill=(255, 255, 255, int(200 * a)))
    nodes = [(xL, '21-NOYABR', 'Loyiha kiritildi'), ((xL + xR) // 2, '25-NOYABR', 'Duma qabul qildi'), (xR, '1-YANVAR 2027', 'Kuchga kirish rejasi')]
    for i, (nx, dt, ds) in enumerate(nodes):
        ll = lt - i * 0.5
        if ll < 0: continue
        aa = eo(ll / 0.35) * a; r = int(22 * eo(ll / 0.35))
        col = RED if i == 2 else WHITE
        d.ellipse([nx - r, y - r, nx + r, y + r], fill=col + (int(255 * aa),))
        d.text((nx, y - 70), dt, font=F(46, 'Black'), fill=(255, 255, 255, int(255 * aa)), anchor='mm')
        d.text((nx, y + 64), ds, font=F(32, 'Semi'), fill=GREY + (int(255 * aa),), anchor='mm')
    notes = [(53.04, '26-noyabr holatiga: qonun hali imzolanmagan'), (56.88, 'Qoidaga ko‘ra — rasmiy e’lon qilinganidan kamida 1 oy o‘tib kuchga kiradi')]
    for i, (ti, s) in enumerate(notes):
        ll = t - ti
        if ll < 0: continue
        aa = eo(ll / 0.35) * a; yy = 640 + i * 100
        f = F(38, 'Bold'); w = tw(d, s, f)
        d.rectangle([W // 2 - w // 2 - 40, yy, W // 2 + w // 2 + 40, yy + 76], fill=(RED if i == 0 else NAVY2) + (int(235 * aa),))
        d.text((W // 2, yy + 38), s, font=f, fill=(255, 255, 255, int(255 * aa)), anchor='mm')

def card(d, box, head, big, sub, a, red=False):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=NAVY + (int(235 * a),))
    d.rectangle([x0, y0, x1, y0 + 12], fill=(RED if red else WHITE) + (int(255 * a),))
    cx = (x0 + x1) // 2
    d.text((cx, y0 + 70), head, font=F(40, 'Black'), fill=(RED2 if red else GREY) + (int(255 * a),), anchor='mm')
    d.text((cx, y0 + 190), big, font=F(118, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.text((cx, y0 + 300), sub, font=F(34, 'Semi'), fill=GREY + (int(255 * a),), anchor='mm')

def el_split(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.35, 0.3)
    d.text((W // 2, 200), '1-YANVARDAN: IKKI XIL NARX', font=F(58, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    a1 = eo(lt / 0.4) * a; a2 = eo((lt - 0.35) / 0.4) * a
    card(d, [230, 300, 910, 680], '1-GURUH', '11 000 ₽', 'kompaniya yoki YaTTda ishlovchilar', a1)
    card(d, [1010, 300, 1690, 680], '2-GURUH', '15 600 ₽', 'jismoniy shaxslar uyida ishlovchilar', a2, red=True)
    d.text((W // 2, 740), 'oyiga, patent uchun', font=F(34, 'Med'), fill=GREY + (int(255 * a),), anchor='mm')

def fmt(n): return f'{int(round(n)):,}'.replace(',', ' ')

def el_bars(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    red = p.get('red')
    d.text((W // 2, 150), p['label'] + ': PATENT NARXI (OYIGA)', font=F(52, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    base = 760; maxh = 470; mx = max(p['a'], p['b'])
    for i, (lab, val) in enumerate([('2026', p['a']), ('2027', p['b'])]):
        g = eo((lt - 0.2 - i * 0.45) / 0.9)
        h = int(maxh * val / mx * g)
        x = 660 + i * 380
        col = (WHITE if i == 0 else (RED if red else GOLD))
        d.rectangle([x, base - h, x + 220, base], fill=col + (int(240 * a),))
        d.text((x + 110, base + 46), lab, font=F(44, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
        if g > 0.02:
            d.text((x + 110, base - h - 50), fmt(val * g) + ' ₽', font=F(58, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    ll = lt - 1.8
    if ll > 0:
        aa = eo(ll / 0.4) * a; f = F(40, 'Black'); w = tw(d, p['note'], f)
        d.rectangle([W // 2 - w // 2 - 40, 850, W // 2 + w // 2 + 40, 930], fill=(RED if red else NAVY2) + (int(240 * aa),))
        d.text((W // 2, 890), p['note'], font=f, fill=(255, 255, 255, int(255 * aa)), anchor='mm')

def el_quote(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.45, 0.3)
    f = F(60, 'XB'); lines = wrap(d, p['text'], f, 1350)
    hh = 70 * len(lines) + 190
    y0 = (H - hh) // 2 - 40 + int((1 - eo(lt / 0.5)) * 40)
    d.rectangle([220, y0, W - 220, y0 + hh], fill=NAVY + (int(225 * a),))
    d.rectangle([220, y0, 234, y0 + hh], fill=RED + (int(255 * a),))
    d.text((290, y0 + 40), p['src'], font=F(32, 'Black'), fill=RED2 + (int(255 * a),))
    d.text((W - 300, y0 - 10), '”', font=F(220, 'Black'), fill=(255, 255, 255, int(60 * a)))
    for i, l in enumerate(lines):
        ll = lt - 0.2 - i * 0.12
        aa = eo(ll / 0.4) * a
        d.text((290, y0 + 110 + i * 70), l, font=f, fill=(255, 255, 255, int(255 * aa)))

def el_ndfl(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    y = 300
    d.rectangle([260, y, 760, y + 170], fill=RED + (int(245 * a),))
    d.text((510, y + 85), 'PATENT', font=F(80, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.text((835, y + 85), '=', font=F(90, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    aa = eo((lt - 0.3) / 0.4) * a
    d.rectangle([910, y, 1660, y + 170], fill=NAVY + (int(235 * aa),))
    d.text((1285, y + 60), 'oldindan to‘lanadigan', font=F(42, 'Bold'), fill=(255, 255, 255, int(255 * aa)), anchor='mm')
    d.text((1285, y + 115), 'DAROMAD SOLIG‘I (NDFL)', font=F(46, 'Black'), fill=GOLD + (int(255 * aa),), anchor='mm')
    ll = t - 120.0
    if ll > 0:
        ab = eo(ll / 0.4) * a; yy = 600
        for i, (s, col) in enumerate([('MAOSH ↑', WHITE), ('→', GREY), ('SOLIQ ↑', GOLD), ('→', GREY), ('PATENT ↑', RED2)]):
            xx = [480, 720, 960, 1200, 1440][i]
            d.text((xx, yy), s, font=F(66, 'Black'), fill=col + (int(255 * eo((ll - i * 0.15) / 0.3) * a),), anchor='mm')

def el_formula(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    d.text((W // 2, 140), 'PATENT NARXI QANDAY HISOBLANADI', font=F(56, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.rectangle([W // 2 - 90, 182, W // 2 + 90, 188], fill=RED + (int(255 * a),))
    boxes = [(126.94, 'BAZAVIY SUMMA', '1 200 ₽', 'Soliq kodeksida\nbelgilangan'),
             (130.88, 'DEFLYATOR', 'K₁', 'har yili federal\nhukumat belgilaydi'),
             (135.40, 'MINTAQAVIY', 'K₂', 'har bir hudud o‘zi\nbelgilaydi')]
    for i, (ti, h, big, sub) in enumerate(boxes):
        ll = t - ti
        if ll < 0: continue
        aa = eo(ll / 0.4) * a; dy = int((1 - eo(ll / 0.4)) * 50)
        x = 170 + i * 560; y = 290 + dy
        d.rectangle([x, y, x + 460, y + 360], fill=NAVY + (int(235 * aa),))
        d.rectangle([x, y, x + 460, y + 10], fill=(RED if i == 2 else WHITE) + (int(255 * aa),))
        d.text((x + 230, y + 62), h, font=F(36, 'Black'), fill=GREY + (int(255 * aa),), anchor='mm')
        d.text((x + 230, y + 165), big, font=F(96, 'Black'), fill=(GOLD if i == 0 else WHITE) + (int(255 * aa),), anchor='mm')
        for j, sl in enumerate(sub.split('\n')):
            d.text((x + 230, y + 262 + j * 42), sl, font=F(32, 'Semi'), fill=(255, 255, 255, int(230 * aa)), anchor='mm')
        if i > 0:
            d.text((x - 50, y + 180), '×', font=F(90, 'Black'), fill=(255, 255, 255, int(255 * aa)), anchor='mm')
    ll = t - 139.74
    if ll > 0:
        aa = eo(ll / 0.4) * a
        s = 'MOSKVA 2027: IKKI XIL MINTAQAVIY KOEFFITSIYENT  →  IKKI XIL NARX'
        f = F(40, 'Black'); w = tw(d, s, f)
        d.rectangle([W // 2 - w // 2 - 40, 740, W // 2 + w // 2 + 40, 820], fill=RED + (int(245 * aa),))
        d.text((W // 2, 780), s, font=f, fill=(255, 255, 255, int(255 * aa)), anchor='mm')

def person(d, x, y, s, col):
    d.ellipse([x - 18 * s, y, x + 18 * s, y + 36 * s], fill=col)
    d.rounded_rectangle([x - 30 * s, y + 42 * s, x + 30 * s, y + 120 * s], int(22 * s), fill=col)

def el_family(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    d.text((W // 2, 150), 'MOSKVADA TALAB QILINADIGAN DAROMAD', font=F(54, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.rectangle([W // 2 - 90, 190, W // 2 + 90, 196], fill=RED + (int(255 * a),))
    for i, (ti, n, lab, val) in enumerate([(163.46, 2, 'IKKI KISHILIK OILA', '60 000 ₽'), (167.62, 3, 'UCH VA UNDAN ORTIQ', '80 000 ₽')]):
        ll = t - ti
        if ll < 0: continue
        aa = eo(ll / 0.4) * a
        x = 260 + i * 720; y = 290
        d.rectangle([x, y, x + 660, y + 470], fill=NAVY + (int(235 * aa),))
        d.rectangle([x, y, x + 660, y + 10], fill=(RED if i else WHITE) + (int(255 * aa),))
        for k in range(n + (1 if i else 0)):
            col = (255, 255, 255, int(255 * aa)) if k < n else (255, 255, 255, int(110 * aa))
            person(d, x + 330 - (n + (1 if i else 0) - 1) * 50 + k * 100, y + 50, 0.95, col)
        if i: d.text((x + 330 + 2 * 50 + 50, y + 100), '+', font=F(60, 'Black'), fill=(255, 255, 255, int(200 * aa)), anchor='mm')
        d.text((x + 330, y + 230), lab, font=F(38, 'Black'), fill=GREY + (int(255 * aa),), anchor='mm')
        d.text((x + 330, y + 300), 'kamida', font=F(32, 'Semi'), fill=(255, 255, 255, int(220 * aa)), anchor='mm')
        d.text((x + 330, y + 380), val, font=F(104, 'Black'), fill=(RED2 if i else GOLD) + (int(255 * aa),), anchor='mm')
    d.text((W // 2, 820), 'Manba: RIA Novosti, Kun.uz ma’lumotlari', font=F(30, 'Semi'), fill=GREY + (int(255 * a),), anchor='mm')

# ---- map
GEO = None
LON0, LON1, LAT0, LAT1 = 12.0, 100.0, 33.0, 72.0
def proj(lon, lat):
    k = math.cos(math.radians(52))
    sx = (W - 200) / ((LON1 - LON0) * k); sy = (H - 120) / (LAT1 - LAT0)
    s = min(sx, sy) * 1.0
    cx = (LON0 + LON1) / 2; cy = (LAT0 + LAT1) / 2
    return W / 2 + (lon - cx) * k * s, H / 2 - 10 - (lat - cy) * s

@lru_cache(1)
def map_base():
    gj = json.load(open('geo/countries.geojson'))
    img = Image.new('RGBA', (W, H), (4, 9, 20, 240)); d = ImageDraw.Draw(img)
    for gx in range(0, W, 60): d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 10))
    for gy in range(0, H, 60): d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 10))
    for ft in gj['features']:
        nm = ft['properties']['ADMIN']; g = ft['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        fill = (38, 78, 140, 255) if nm == 'Russia' else ((170, 34, 40, 255) if nm == 'Uzbekistan' else (24, 34, 52, 255))
        for poly in polys:
            ring = poly[0]
            pts = [proj(lo if lo > -100 else lo + 360, la) for lo, la in ring]
            d.polygon(pts, fill=fill, outline=(120, 160, 220, 255) if nm == 'Russia' else (60, 80, 110, 255))
    lx, ly = proj(64, 41.5)
    d.text((lx, ly), 'O‘ZBEKISTON', font=F(26, 'Black'), fill=(255, 210, 210, 230), anchor='mm')
    rx, ry = proj(75, 62); d.text((rx, ry), 'ROSSIYA', font=F(60, 'Black'), fill=(255, 255, 255, 70), anchor='mm')
    return img

def el_map(img, p, lt, dur, t):
    a = life(lt, dur, 0.4, 0.3)
    base = map_base().copy()
    sc = 1.0 + 0.04 * (lt / max(dur, 1))
    if sc != 1.0:
        bw, bh = int(W * sc), int(H * sc)
        base = base.resize((bw, bh), Image.BILINEAR).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
    d = ImageDraw.Draw(base)
    def P(lo, la):
        x, y = proj(lo, la); return W / 2 + (x - W / 2) * sc, H / 2 + (y - H / 2) * sc
    cities = [('MOSKVA', 37.62, 55.75, '11 000 / 15 600 ₽', 0), ('SANKT-PETERBURG', 30.31, 59.94, '11 000 ₽', 1), ('SVERDLOVSK VIL.', 60.6, 56.84, '11 000 ₽', 1)]
    stage = p['stage']
    for i, (nm, lo, la, pr, need) in enumerate(cities):
        st = 0.3 + i * 0.6 if stage == 0 else 0.2 + i * 0.3
        if stage == 0 and need and t < 183.1 + (i - 1) * 0.8: continue
        ll = lt - st if stage == 1 else (lt - 0.3 if i == 0 else t - (183.1 + (i - 1) * 0.8))
        if ll < 0: continue
        aa = eo(ll / 0.35)
        x, y = P(lo, la)
        pulse = (lt * 1.2) % 1
        d.ellipse([x - 12 - 40 * pulse, y - 12 - 40 * pulse, x + 12 + 40 * pulse, y + 12 + 40 * pulse], outline=RED + (int(255 * (1 - pulse) * aa),), width=4)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=RED + (int(255 * aa),), outline=(255, 255, 255, int(255 * aa)), width=3)
        f = F(34, 'Black'); off = -70 if i != 1 else -110
        lx = x + (20 if i != 1 else -20); anc = 'ls' if i != 1 else 'rs'
        d.text((lx, y + off + 40), nm, font=f, fill=(255, 255, 255, int(255 * aa)), anchor=anc)
        if stage == 1:
            fp = F(40, 'Black'); w = tw(d, pr, fp)
            bx = lx if i != 1 else lx - w - 30
            d.rectangle([bx, y + off + 52, bx + w + 30, y + off + 108], fill=RED + (int(240 * aa),))
            d.text((bx + 15, y + off + 58), pr, font=fp, fill=(255, 255, 255, int(255 * aa)))
    d.text((80, 90), 'PATENT NARXI HAR HUDUDDA ALOHIDA BELGILANADI' if stage else 'BOSHQA SHAHARLARDA HAM NARXLAR O‘ZGARMOQDA', font=F(48, 'Black'), fill=(255, 255, 255, 255))
    d.rectangle([80, 152, 260, 158], fill=RED + (255,))
    d.text((80, H - 46 - 48 - 40), 'Manba: Spot.uz, Kommersant  •  Xarita: Natural Earth', font=F(26, 'Semi'), fill=GREY + (255,))
    base = fade(base, a)
    if base is not None: img.alpha_composite(base)

def el_cityprice(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    x = 80 - int((1 - eo(lt / 0.45)) * 900); y = 150
    fc = F(64, 'Black'); w = tw(d, p['city'], fc)
    d.rectangle([x, y, x + w + 60, y + 96], fill=NAVY + (int(235 * a),))
    d.text((x + 30, y + 14), p['city'], font=fc, fill=(255, 255, 255, int(255 * a)))
    y2 = y + 110
    fa = F(72, 'Black'); wa = tw(d, p['a'], fa)
    d.rectangle([x, y2, x + wa + 60, y2 + 110], fill=(0, 0, 0, int(170 * a)))
    d.text((x + 30, y2 + 16), p['a'], font=fa, fill=GREY + (int(255 * a),))
    s = eo((lt - 0.6) / 0.4)
    d.line([x + 24, y2 + 62, x + 24 + int((wa + 12) * s), y2 + 52], fill=RED2 + (int(255 * a),), width=8)
    ll = lt - 0.9
    if ll > 0:
        aa = eo(ll / 0.35) * a; fb = F(96, 'Black'); wb = tw(d, p['b'], fb)
        xb = x + wa + 90
        d.text((xb, y2 + 55), '→', font=F(80, 'Black'), fill=(255, 255, 255, int(255 * aa)), anchor='lm')
        d.rectangle([xb + 100, y2 - 6, xb + 100 + wb + 60, y2 + 122], fill=RED + (int(245 * aa),))
        d.text((xb + 130, y2 + 6), p['b'], font=fb, fill=(255, 255, 255, int(255 * aa)))
    d.text((x, y2 + 150), 'Manba: Spot.uz, Kommersant', font=F(28, 'Semi'), fill=(255, 255, 255, int(220 * a)))

def el_expenses(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    x0 = 560; d.text((W // 2, 170), 'HAR OYLIK HISOB-KITOB', font=F(56, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.rectangle([W // 2 - 90, 210, W // 2 + 90, 216], fill=RED + (int(255 * a),))
    items = [(210.8, 'Patent'), (211.9, 'Yo‘l xarajati'), (212.6, 'Uy ijarasi'), (213.4, 'Ovqat')]
    for i, (ti, s) in enumerate(items):
        ll = t - ti
        if ll < 0: continue
        aa = eo(ll / 0.3) * a; dx = int((1 - eo(ll / 0.3)) * 60)
        y = 280 + i * 104
        d.rectangle([x0 + dx, y, x0 + 800 + dx, y + 86], fill=(RED if i == 0 else NAVY) + (int(235 * aa),))
        d.text((x0 + 40 + dx, y + 43), '−', font=F(60, 'Black'), fill=(255, 255, 255, int(255 * aa)), anchor='lm')
        d.text((x0 + 110 + dx, y + 43), s, font=F(48, 'Bold'), fill=(255, 255, 255, int(255 * aa)), anchor='lm')
    ll = t - 214.4
    if ll > 0:
        aa = eo(ll / 0.35) * a
        d.rectangle([x0, 710, x0 + 800, 716], fill=(255, 255, 255, int(255 * aa)))
        d.text((x0 + 400, 790), 'QO‘LDA QANCHA QOLADI?', font=F(60, 'Black'), fill=GOLD + (int(255 * aa),), anchor='mm')

def el_tip(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    x0 = 760 + int((1 - eo(lt / 0.45)) * 1200); y0 = 170; w = 1100
    ft = F(64, 'Black'); fs = F(40, 'Semi')
    tl = wrap(d, p['text'], ft, w - 120); sl = wrap(d, p['sub'], fs, w - 120)
    hh = 150 + 78 * len(tl) + 40 + 54 * len(sl) + 60
    d.rectangle([x0, y0, x0 + w, y0 + hh], fill=NAVY + (int(238 * a),))
    d.rectangle([x0, y0, x0 + 14, y0 + hh], fill=RED + (int(255 * a),))
    d.text((x0 + 60, y0 + 50), 'AMALIY MASLAHAT', font=F(32, 'Black'), fill=RED2 + (int(255 * a),))
    d.ellipse([x0 + w - 150, y0 + 30, x0 + w - 50, y0 + 130], fill=RED + (int(255 * a),))
    d.text((x0 + w - 100, y0 + 80), str(p['n']), font=F(64, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    y = y0 + 140
    for l in tl:
        d.text((x0 + 60, y), l, font=ft, fill=(255, 255, 255, int(255 * a))); y += 78
    y += 30
    for i, l in enumerate(sl):
        aa = eo((lt - 0.5) / 0.4) * a
        d.text((x0 + 60, y), l, font=fs, fill=(215, 225, 240, int(255 * aa))); y += 54

def el_summary(img, p, lt, dur, t):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.4, 0.3)
    x0 = 80; y0 = 180; w = 1150
    items = [(265.4, '1-yanvardan Moskvada ishlash qimmatlashadi', WHITE), (268.4, 'Ko‘pchilik uchun: +1 000 ₽ oyiga', WHITE),
             (270.5, 'Uy xizmatchilari uchun: +5 600 ₽ oyiga', WHITE), (272.9, 'Asosiy o‘zgarish — talablar qattiqlashmoqda', GOLD)]
    d.rectangle([x0, y0, x0 + w, y0 + 120 + 4 * 100], fill=NAVY + (int(225 * a),))
    d.rectangle([x0, y0, x0 + 14, y0 + 120 + 4 * 100], fill=RED + (int(255 * a),))
    d.text((x0 + 56, y0 + 38), 'XULOSA', font=F(40, 'Black'), fill=RED2 + (int(255 * a),))
    for i, (ti, s, col) in enumerate(items):
        ll = t - ti
        if ll < 0: continue
        aa = eo(ll / 0.35) * a; yy = y0 + 120 + i * 100
        d.rectangle([x0 + 56, yy + 22, x0 + 76, yy + 42], fill=RED + (int(255 * aa),))
        d.text((x0 + 100, yy + 8), s, font=F(44, 'Bold'), fill=col + (int(255 * aa),))

def el_question(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = life(lt, dur, 0.45, 0.3)
    f = F(62, 'Black'); lines = p['text'].split('\n')
    hh = 100 + 84 * len(lines)
    y0 = 300 + int((1 - eo(lt / 0.5)) * 40)
    d.rectangle([180, y0, W - 180, y0 + hh], fill=NAVY + (int(230 * a),))
    d.rectangle([180, y0, W - 180, y0 + 12], fill=RED + (int(255 * a),))
    for i, l in enumerate(lines):
        aa = eo((lt - i * 0.3) / 0.4) * a
        d.text((W // 2, y0 + 92 + i * 84), l, font=f, fill=(255, 255, 255, int(255 * aa)), anchor='mm')

def el_endcard(img, p, lt, dur):
    d = ImageDraw.Draw(img); a = min(eo(lt / 0.5), 1.0)
    d.text((W // 2, 320), 'XORIJDAGI YURTDOSHLAR UCHUN', font=F(48, 'Black'), fill=GREY + (int(255 * a),), anchor='mm')
    d.text((W // 2, 400), 'MUHIM YANGILIKLARNI O‘TKAZIB YUBORMANG', font=F(62, 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    sc = 1 + 0.04 * math.sin(lt * 5) if lt > 1 else max(0.3, eo(lt))
    bw, bh = int(560 * sc), int(130 * sc)
    d.rounded_rectangle([W // 2 - bw // 2, 520, W // 2 + bw // 2, 520 + bh], 18, fill=RED + (int(255 * a),))
    d.text((W // 2, 520 + bh // 2), 'OBUNA BO‘LING', font=F(int(58 * sc), 'Black'), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    d.text((W // 2, 720), 'Izohlarda fikringizni yozing  •  Videoni yaqinlaringizga ulashing', font=F(34, 'Semi'), fill=GREY + (int(255 * a),), anchor='mm')

DISPATCH_T = {'bullets', 'timeline', 'ndfl', 'formula', 'family', 'map', 'expenses', 'summary'}
FUNCS = {k[3:]: v for k, v in globals().items() if k.startswith('el_')}

SH = shots()
def shot_at(t):
    for s in SH:
        if s['start'] <= t < s['end']: return s
    return SH[-1]

def draw(t):
    img = layer()
    s = shot_at(t)
    full = any(o[0] <= t < o[1] and o[2] in ('timeline', 'split', 'bars', 'formula', 'family', 'map', 'expenses', 'section', 'ndfl', 'endcard', 'quote') for o in O)
    for (t0, t1, kind, p) in O:
        if t0 <= t < t1:
            lt = t - t0; dur = t1 - t0
            fn = FUNCS[kind]
            if kind in DISPATCH_T: fn(img, p, lt, dur, t)
            else: fn(img, p, lt, dur)
    if not s.get('blur') and s['clip'] in CREDIT and not full:
        el_credit(img, CREDIT[s['clip']], t - s['start'], s['end'] - s['start'])
    el_ticker(img, t); el_bug(img, t)
    for ft in FLASHES:
        if 0 <= t - ft < 0.2:
            a = 1 - (t - ft) / 0.2
            img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * a))))
    return img

if __name__ == '__main__':
    import sys
    for tt in sys.argv[1:]:
        t = float(tt)
        import subprocess, io
        fr = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'base.mp4', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        bg = Image.open(io.BytesIO(fr)).convert('RGBA')
        bg.alpha_composite(draw(t))
        bg.convert('RGB').save(f'preview/p_{t:07.2f}.jpg', quality=85)
