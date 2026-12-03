# Animated scenes. Each scene: fn(t, dur) -> RGB PIL image (W x H).
import math, json, os, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gfx import *


def finish(im, t, dur, fade_in=0.0, fade_out=0.0):
    a = 1.0
    if fade_in and t < fade_in: a = t / fade_in
    if fade_out and t > dur - fade_out: a = min(a, (dur - t) / fade_out)
    im = im.convert('RGB')
    if a < 1: im = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), im, clamp(a))
    return im


def outro_alpha(t, dur, d=0.35):
    return clamp((dur - t) / d)


# ---------------- photo Ken Burns (stills) ----------------
def still(name, z0=1.0, z1=1.12, fx=0.5, fy=0.45, credit=None, lt=None, headline=None, folder=IMG, dx=0.0, gray=False):
    im0 = photo(name, folder)
    if gray: im0 = ImageOps.grayscale(im0).convert('RGB')

    def fn(t, dur):
        p = eio(t / dur)
        im = cover(im0, W, H, z0 + (z1 - z0) * p, fx + dx * p, fy).convert('RGBA')
        L = new_layer(); d = ImageDraw.Draw(L)
        # bottom gradient for legibility
        g = Image.linear_gradient('L').resize((W, 420)).point(lambda v: int(v * 0.75))
        shade = Image.new('RGBA', (W, 420), (0, 0, 0, 255)); shade.putalpha(g)
        L.alpha_composite(shade, (0, H - 420))
        if credit: source_tag(d, credit, prog(t, 0.2, 0.4))
        if headline: _headline(L, headline, t)
        if lt: _lower_third(L, lt[0], lt[1], t - (lt[2] if len(lt) > 2 else 0.4))
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


def _lower_third(L, name, role, t, accent=RED):
    if t < 0: return
    d = ImageDraw.Draw(L)
    fn, fr = F('black', 50), F('med', 30)
    w = max(fn.getlength(name), fr.getlength(role)) + 80
    x, y = 90, H - 250
    p = prog(t, 0, 0.45)
    ww = w * p
    d.rectangle((x, y, x + 12, y + 132), fill=accent + (255,))
    d.rectangle((x + 12, y, x + 12 + ww, y + 78), fill=(255, 255, 255, 245))
    d.rectangle((x + 12, y + 78, x + 12 + ww * prog(t, 0.1, 0.45), y + 132), fill=NAVY + (235,))
    text(d, (x + 40, y + 40), name, fn, NAVY, 'lm', prog(t, 0.25, 0.3))
    text(d, (x + 40, y + 105), role, fr, WHITE, 'lm', prog(t, 0.35, 0.3))


def _headline(L, s, t, col=RED):
    d = ImageDraw.Draw(L)
    f = F('black', 58)
    lines = wrap(s, f, 1500)
    y = H - 140 - 76 * len(lines)
    for i, ln in enumerate(lines):
        p = prog(t, 0.15 + i * 0.12, 0.45)
        w = f.getlength(ln)
        d.rectangle((90, y + i * 76, 90 + (w + 50) * p, y + i * 76 + 72), fill=(col if i == 0 else NAVY) + (240,))
        text(d, (115, y + i * 76 + 36), ln, f, WHITE, 'lm', prog(t, 0.3 + i * 0.12, 0.3))


# ---------------- title / kinetic ----------------
def title_card(lines, kick=None, sub=None, big=150, col=WHITE, flash=False):
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        f = F('black', big)
        total = len(lines) * big * 1.05
        y0 = H / 2 - total / 2 + (30 if sub else 0) - (40 if kick else 0)
        if kick: kicker(d, W / 2 - F('xb', 30).getlength(kick) / 2 - 18, y0 - 90, kick, prog(t, 0, 0.3) * oa)
        for i, ln in enumerate(lines):
            p = prog(t, 0.1 + i * 0.15, 0.5)
            yy = y0 + i * big * 1.05 + big / 2 + (1 - p) * 40
            text(d, (W / 2, yy), ln, f, col if i == 0 else GOLD, 'mm', p * oa)
        if sub:
            text(d, (W / 2, y0 + total + 60), sub, F('semi', 40), GREY, 'mm', prog(t, 0.5, 0.5) * oa)
        im.alpha_composite(L)
        if flash and t < 0.15:
            im = Image.blend(im.convert('RGB'), Image.new('RGB', (W, H), WHITE), 1 - t / 0.15).convert('RGBA')
        return finish(im, t, dur)
    return fn


def hook_title():
    """0-? : opening kinetic hook over dark bg w/ bennett photo."""
    bp = photo('bennett.jpg')

    def fn(t, dur):
        z = 1.08 + 0.06 * t / dur
        ph = cover(ImageOps.grayscale(bp).convert('RGB'), W, H, z, 0.5, 0.3)
        ph = Image.blend(Image.new('RGB', (W, H), NAVY), ph, 0.55).convert('RGBA')
        L = new_layer(); d = ImageDraw.Draw(L)
        # red accent bar sweeping
        p = prog(t, 0, 0.6)
        d.rectangle((0, H / 2 + 120, W * p, H / 2 + 132), fill=RED + (255,))
        f = F('black', 120)
        s1, s2 = 'BIR KECHADA', 'YOLG‘IZ QOLDI'
        text(d, (W / 2, H / 2 - 80), s1, f, WHITE, 'mm', prog(t, 0.15, 0.35))
        text(d, (W / 2, H / 2 + 50), s2, f, GOLD, 'mm', prog(t, 0.55, 0.35))
        ph.alpha_composite(L)
        im = ph
        if t < 0.12: im = Image.blend(im.convert('RGB'), Image.new('RGB', (W, H), WHITE), 1 - t / 0.12)
        return finish(im, t, dur)
    return fn


# ---------------- seats: Bennett faction 7 -> 1 ----------------
def faction_split(start_left=1.6, label_t=0.3, final_t=None, gray=False):
    bp = photo('bennett.jpg')

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        cp = circle_photo(bp, 380, 0.5, 0.3, 1.25, ring=RED if gray else GOLD)
        if gray: cp = Image.merge('RGBA', (*ImageOps.grayscale(cp.convert('RGB')).convert('RGB').split(), cp.split()[-1]))
        L.alpha_composite(cp, (190, 300))
        text(d, (190 + 196, 740), 'NAFTALI BENNET', F('black', 44), WHITE, 'mm', oa)
        text(d, (190 + 196, 790), 'Beyahad ro‘yxati, fraksiya rahbari', F('med', 26), GREY, 'mm', oa)
        text(d, (820, 230), 'FRAKSIYA DEPUTATLARI', F('xb', 34), GOLD, 'lm', prog(t, label_t) * oa)
        # 7 seat dots
        for i in range(7):
            cx, cy = 880 + i * 135, 470
            leave = (i > 0)
            p = prog(t, start_left + (i - 1) * 0.12, 0.7) if leave else 0
            col = WHITE if i == 0 else tuple(int(a + (b - a) * p) for a, b in zip((235, 240, 250), RED))
            yy = cy + p * 110; aa = (1 - 0.55 * p) * prog(t, 0.2 + i * 0.06, 0.3) * oa
            d.ellipse((cx - 46, yy - 46, cx + 46, yy + 46), fill=col + (int(255 * aa),))
            if i == 0:
                d.ellipse((cx - 56, cy - 56, cx + 56, cy + 56), outline=GOLD + (int(255 * aa),), width=5)
        n = 7 - int(round(6 * prog(t, start_left, 1.4)))
        text(d, (1290, 850), f'{n}', F('black', 150), WHITE if n > 1 else GOLD, 'mm', prog(t, 0.4) * oa)
        text(d, (1290, 950), 'deputat qoldi' if n == 1 else 'deputat', F('semi', 36), GREY, 'mm', prog(t, 0.4) * oa)
        if n == 1:
            text(d, (880 + 3.5 * 135, 330), '6 deputat ajralib chiqdi', F('xb', 40), RED, 'mm', prog(t, start_left + 1.3) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- rewind to election day ----------------
def rewind():
    days = ['3-DEKABR', '25-NOYABR', '16-NOYABR', '9-NOYABR', '2-NOYABR', '27-OKTABR']

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        k = min(len(days) - 1, int(t / 0.22))
        s = days[k]
        final = k == len(days) - 1
        text(d, (W / 2, 330), '◀◀  ORTGA', F('xb', 40), RED, 'mm', oa * (0.6 + 0.4 * math.sin(t * 12) ** 2 if not final else 1))
        text(d, (W / 2, H / 2), s, F('black', 190), GOLD if final else WHITE, 'mm', oa)
        if final:
            text(d, (W / 2, H / 2 + 150), '2026-yil  ·  ISROIL PARLAMENT SAYLOVI', F('semi', 42), WHITE, 'mm', prog(t, 0.22 * 5 + 0.1) * oa)
        # scanline jitter while rewinding
        im.alpha_composite(L)
        im = im.convert('RGB')
        if not final:
            a = np.array(im); off = int(10 * math.sin(t * 40)); a = np.roll(a, off, axis=1)
            a[::4] = (a[::4] * 0.8).astype(np.uint8); im = Image.fromarray(a)
        return finish(im, t, dur)
    return fn


# ---------------- hemicycle (Knesset 120) ----------------
@functools.lru_cache(None)
def _seat_layout():
    rows = 7; seats = []
    radii = np.linspace(260, 520, rows)
    tot = sum(radii); counts = [int(round(120 * r / tot)) for r in radii]
    counts[-1] += 120 - sum(counts)
    for r, n in zip(radii, counts):
        for j in range(n):
            a = math.pi * (1 - (j + 0.5) / n)
            seats.append((a, r))
    seats.sort(key=lambda s: (-s[0], s[1]))  # left -> right
    return seats


def hemicycle(tl):
    """tl: dict of event times (scene-relative): seats, line, nobody, likud, bloc, opp, arab(optional)"""
    seats = _seat_layout()
    cx, cy = 760, 860
    # left->right order: arab 19, opposition (other 27 + yashar 21), allies 26, likud 27
    groups = [('arab', 19), ('opp', 27), ('yashar', 21), ('ally', 26), ('likud', 27)]
    owner = []
    for g, n in groups: owner += [g] * n

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        text(d, (90, 110), 'KNESSET', F('black', 72), WHITE, 'lm', prog(t, 0) * oa)
        text(d, (90, 170), 'Isroil parlamenti  ·  120 o‘rin', F('semi', 34), GREY, 'lm', prog(t, 0.2) * oa)
        pl = prog(t, tl['likud'], 1.0); pb = prog(t, tl['bloc'], 1.0); po = prog(t, tl['opp'], 1.0)
        pa = prog(t, tl.get('arab', 1e9), 0.8)
        for i, (a, r) in enumerate(seats):
            x, y = cx + r * math.cos(a), cy - r * math.sin(a)
            appear = prog(t, tl['seats'] + i * 0.008, 0.3)
            col = DIM
            g = owner[i]
            if g == 'likud' and pl > 0: col = tuple(int(c0 + (c1 - c0) * pl) for c0, c1 in zip(DIM, LIKUD))
            if g == 'ally' and pb > 0: col = tuple(int(c0 + (c1 - c0) * pb) for c0, c1 in zip(DIM, ALLY))
            if g in ('opp', 'yashar') and po > 0: col = tuple(int(c0 + (c1 - c0) * po) for c0, c1 in zip(DIM, YASHAR if g == 'yashar' else OPP))
            if g == 'arab' and pa > 0: col = tuple(int(c0 + (c1 - c0) * pa) for c0, c1 in zip(DIM, ARAB))
            rr = 17 * appear
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(255 * oa),))
        # majority line at 61 -> vertical center line
        pln = prog(t, tl['line'], 0.6)
        if pln > 0:
            d.line((cx, cy + 10, cx, cy - 560 * pln), fill=GOLD + (int(255 * oa),), width=5)
            text(d, (cx, cy - 600), '61', F('black', 64), GOLD, 'mm', pln * oa)
            text(d, (cx, cy + 50), 'Hukumat uchun ko‘pchilik', F('semi', 30), GOLD, 'mm', pln * oa)
        # side panel
        px, py = 1390, 300
        rows = [('likud', 'Likud (Netanyahu)', 27, LIKUD, tl['likud']),
                ('bloc', 'Netanyahu bloki', 53, ALLY, tl['bloc']),
                ('opp', 'Muxolifat bloki', 48, YASHAR, tl['opp'])]
        if 'arab' in tl: rows.append(('arab', 'Arab partiyalari', 19, ARAB, tl['arab']))
        for k, (key, lab, n, col, t0) in enumerate(rows):
            p = prog(t, t0, 0.5)
            if p <= 0: continue
            y = py + k * 150
            d.rectangle((px, y, px + 14, y + 110), fill=col + (int(255 * p * oa),))
            num = int(round(n * prog(t, t0, 1.0)))
            text(d, (px + 40, y + 42), str(num), F('black', 84), WHITE, 'lm', p * oa)
            text(d, (px + 40, y + 98), lab, F('semi', 30), GREY, 'lm', p * oa)
        if 'nobody' in tl:
            p = prog(t, tl['nobody'], 0.4) * (1 - prog(t, tl['likud'] - 0.3, 0.3))
            if p > 0:
                kicker(d, 1390, 420, 'HECH KIM 61 GA YETMADI', p * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- deadline calendar ----------------
def deadline(extra_t=None, title='HUKUMAT TUZISH MUDDATI', sub='Mandat: Gadi Ayzenkot'):
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 120, title, prog(t, 0) * oa)
        text(d, (90, 215), sub, F('semi', 36), GREY, 'lm', prog(t, 0.2) * oa)
        # calendar tile
        p = prog(t, 0.2, 0.6)
        x, y, w, h = 640, 330 + (1 - p) * 40, 640, 520
        d.rounded_rectangle((x, y, x + w, y + h), 24, fill=(245, 245, 248, int(255 * p * oa)))
        d.rounded_rectangle((x, y, x + w, y + 130), 24, fill=RED + (int(255 * p * oa),))
        d.rectangle((x, y + 100, x + w, y + 130), fill=RED + (int(255 * p * oa),))
        text(d, (x + w / 2, y + 66), 'DEKABR 2026', F('black', 54), WHITE, 'mm', p * oa)
        text(d, (x + w / 2, y + 300), '6', F('black', 260), NAVY, 'mm', p * oa)
        text(d, (x + w / 2, y + 455), 'YAKSHANBA', F('xb', 50), RED, 'mm', p * oa)
        if extra_t is not None:
            pe = prog(t, extra_t, 0.5)
            if pe > 0:
                d.rounded_rectangle((1340, 470, 1340 + 440 * pe, 610), 20, fill=GOLD + (int(255 * oa),))
                text(d, (1560, 518), '+ 2 HAFTA', F('black', 56), NAVY, 'mm', prog(t, extra_t + 0.2, 0.3) * oa)
                text(d, (1560, 578), 'qo‘shimcha vaqt so‘rashi mumkin', F('semi', 22), NAVY, 'mm', prog(t, extra_t + 0.3, 0.3) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- Beyahad 12 = 7 + 5 ----------------
def beyahad(t12=5.9, t7=7.8, t5=10.1):
    bp, lp = photo('bennett.jpg'), photo('lapid.jpg')

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, '«BEYAHAD» — «BIRGA» RO‘YXATI', prog(t, 0) * oa)
        for k, (ph, nm, sub, x, fx) in enumerate([(bp, 'NAFTALI BENNET', 'sobiq bosh vazir', 420, 0.5), (lp, 'YAIR LAPID', '«Yesh Atid» yetakchisi', 1220, 0.5)]):
            p = prog(t, 0.2 + k * 0.3, 0.6)
            cp = circle_photo(ph, 300, fx, 0.3 if k == 0 else 0.35, 1.2 if k == 0 else 1.6)
            cp.putalpha(cp.split()[-1].point(lambda v: int(v * p * oa)))
            L.alpha_composite(cp, (x, int(230 + (1 - p) * 30)))
            text(d, (x + 156, 580), nm, F('black', 40), WHITE, 'mm', p * oa)
            text(d, (x + 156, 625), sub, F('med', 26), GREY, 'mm', p * oa)
        # seat bar
        pt = prog(t, t12, 0.5)   # "Ro'yxat 12 o'rin oldi"
        text(d, (W / 2, 720), '12 O‘RIN', F('black', 70), GOLD, 'mm', pt * oa)
        for i in range(12):
            g = 0 if i < 7 else 1
            tt = t7 if g == 0 else t5
            pp = prog(t, t12 + 0.3 + i * 0.05, 0.3)
            col = WHITE if pt else DIM
            ps = prog(t, tt, 0.4)
            col = tuple(int(a + (b - a) * ps) for a, b in zip((200, 205, 215), (GOLD if g == 0 else (90, 170, 255))))
            x = 470 + i * 84 + (40 if g else 0)
            d.rounded_rectangle((x, 800, x + 66, 866), 10, fill=col + (int(255 * pp * oa),))
        text(d, (470 + 3.5 * 84 + 33, 920), '7 — Bennet fraksiyasi', F('xb', 34), GOLD, 'mm', prog(t, t7) * oa)
        text(d, (470 + 9.5 * 84 + 73, 920), '5 — Lapid partiyasi', F('xb', 34), (120, 185, 255), 'mm', prog(t, t5) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- 48 vs 61 ----------------
def gap61():
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, 'AYZENKOT BLOKI', prog(t, 0) * oa)
        x0, x1, y = 200, 1720, 520
        sc = (x1 - x0) / 70
        d.rounded_rectangle((x0, y, x1, y + 110), 14, fill=(30, 48, 80, int(255 * oa)))
        p = prog(t, 0.3, 1.2)
        d.rounded_rectangle((x0, y, x0 + 48 * sc * p, y + 110), 14, fill=YASHAR + (int(255 * oa),))
        text(d, (x0 + 48 * sc * p - 20, y + 55), str(int(48 * p)), F('black', 70), WHITE, 'rm', p * oa)
        xl = x0 + 61 * sc
        pl = prog(t, 1.0, 0.5)
        d.line((xl, y - 70, xl, y + 180), fill=GOLD + (int(255 * pl * oa),), width=6)
        text(d, (xl, y - 110), '61 — ko‘pchilik', F('black', 48), GOLD, 'mm', pl * oa)
        pg = prog(t, 3.4, 0.5)
        if pg > 0:
            d.rectangle((x0 + 48 * sc, y + 10, xl, y + 100), outline=RED + (int(255 * pg * oa),), width=5)
            text(d, ((x0 + 48 * sc + xl) / 2, y + 230), '13 o‘rin yetishmaydi', F('black', 54), RED, 'mm', pg * oa)
        text(d, (W / 2, 900), 'Bennet–Lapid o‘rinlarisiz hukumat tuzish imkonsiz', F('semi', 38), GREY, 'mm', prog(t, 0.6) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- three paths ----------------
def three_paths(times):
    cards = [('1', 'ARAB PARTIYALARI', 'qo‘llab-quvvatlashiga tayanish', ('abbas.jpg', FR), 0.5, 0.35),
             ('2', 'ULTRAORTODOKSLAR', '«Birlashgan Tavrot yahudiyligi» bilan kelishuv', ('haredi_aerial.jpg', FR), 0.5, 0.5),
             ('3', 'NETANYAHU BILAN', 'milliy birlik hukumati', ('netanyahu.jpg', IMG), 0.5, 0.3)]

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        text(d, (W / 2, 120), 'AYZENKOT OLDIDA UCH YO‘L', F('black', 70), WHITE, 'mm', prog(t, 0) * oa)
        for k, (n, h1, h2, (img, fol), fx, fy) in enumerate(cards):
            p = prog(t, times[k], 0.6)
            if p <= 0: continue
            x = 110 + k * 580; y = 230 + (1 - p) * 60
            hl = (k == 2 and t > times[3])
            ph = cover(photo(img, fol), 520, 380, 1.05, fx, fy).convert('RGBA')
            if k < 2 and t > times[3]:
                ph = Image.blend(ph, Image.new('RGBA', ph.size, (0, 0, 0, 255)), 0.55 * prog(t, times[3]))
            ph.putalpha(int(255 * p * oa))
            L.alpha_composite(ph, (x, int(y)))
            d.rectangle((x, y + 380, x + 520, y + 640), fill=(NAVY2 if not hl else (60, 20, 26)) + (int(240 * p * oa),))
            d.rectangle((x, y + 380, x + 520, y + 390), fill=(GOLD if hl else RED) + (int(255 * p * oa),))
            text(d, (x + 30, y + 455), n, F('black', 80), GOLD, 'lm', p * oa)
            text(d, (x + 110, y + 445), h1, F('black', 38), WHITE, 'lm', p * oa)
            for j, ln in enumerate(wrap(h2, F('med', 30), 440)):
                text(d, (x + 30, y + 530 + j * 40), ln, F('med', 30), GREY, 'lm', p * oa)
        if t > times[3]:
            text(d, (W / 2, 990), 'Netanyahu aynan uchinchi yo‘lni taklif qildi', F('xb', 40), GOLD, 'mm', prog(t, times[3]) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- rotation ----------------
def rotation(act_t=7.2, txt_t=4.1):
    ep, np_ = photo('eisenkot.jpg'), photo('netanyahu.jpg')

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, 'ROTATSIYA TAKLIFI', prog(t, 0) * oa)
        text(d, (90, 205), 'Isroil 12-telekanali xabariga ko‘ra', F('med', 32), GREY, 'lm', prog(t, 0.2) * oa)
        for k, (ph, nm, lab, x, z, fy) in enumerate([(ep, 'GADI AYZENKOT', '1-NAVBAT', 380, 1.25, 0.3), (np_, 'BINYAMIN NETANYAHU', '2-NAVBAT', 1180, 1.2, 0.3)]):
            p = prog(t, 0.4 + k * 0.4, 0.6)
            act = prog(t, act_t, 0.5) if k == 0 else 0
            cp = circle_photo(ph, 340, 0.5, fy, z, ring=GOLD if k == 0 and act else (200, 205, 215))
            cp.putalpha(cp.split()[-1].point(lambda v: int(v * p * oa)))
            L.alpha_composite(cp, (x, 300))
            text(d, (x + 176, 720), nm, F('black', 40), WHITE, 'mm', p * oa)
            text(d, (x + 176, 775), lab, F('xb', 34), GOLD if k == 0 else GREY, 'mm', p * oa)
        # rotating arrows between
        pa = prog(t, 1.4, 0.6)
        cx, cy, r = W / 2, 470, 110
        a0 = t * 90
        for s in (0, 180):
            d.arc((cx - r, cy - r, cx + r, cy + r), a0 + s, a0 + s + 140, fill=GOLD + (int(255 * pa * oa),), width=12)
        text(d, (W / 2, 900), 'Bosh vazirlik navbat bilan almashib boradi', F('semi', 38), WHITE, 'mm', prog(t, txt_t) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- quote card ----------------
def quote(name, role, q, img, folder=IMG, fy=0.3, z=1.2, date=None, accent=GOLD, tag=None, gray=False):
    ph = photo(img, folder)

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        # portrait strip left
        pw = 700
        port = cover(ph, pw, H, z + 0.05 * t / dur, 0.5, fy)
        if gray: port = ImageOps.grayscale(port).convert('RGB')
        port = port.convert('RGBA')
        g = Image.linear_gradient('L').rotate(90, expand=True).resize((pw, H))
        mask = g.point(lambda v: int(min(255, v * 1.6) * oa))
        port.putalpha(mask)
        L.alpha_composite(port, (0, 0))
        x0 = 760
        if tag: kicker(d, x0, 130, tag, prog(t, 0) * oa, RED)
        text(d, (x0 - 10, 330), '“', F('black', 260), accent, 'lm', prog(t, 0.1) * oa)
        f = F('bold', 62 if len(q) < 90 else 54)
        lines = wrap(q, f, W - x0 - 120)
        words_total = len(q.split()); shown = 0
        nwords = int(words_total * clamp((t - 0.3) / max(0.6, min(dur * 0.55, 0.11 * words_total))) + 0.999)
        y = 400
        for ln in lines:
            ws = ln.split(); vis = ws[:max(0, nwords - shown)]; shown += len(ws)
            text(d, (x0 + 40, y), ' '.join(vis), f, WHITE, 'la', oa)
            y += f.size * 1.22
        d.rectangle((x0 + 40, y + 40, x0 + 140, y + 48), fill=accent + (int(255 * prog(t, 0.6) * oa),))
        text(d, (x0 + 40, y + 100), name, F('black', 44), WHITE, 'lm', prog(t, 0.6) * oa)
        text(d, (x0 + 40, y + 150), role + (f'  ·  {date}' if date else ''), F('med', 30), GREY, 'lm', prog(t, 0.7) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- breaking twist ----------------
def breaking(main, sub, date):
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        p = prog(t, 0, 0.35)
        d.rectangle((0, 380, W * p, 640), fill=RED + (int(240 * oa),))
        text(d, (W / 2, 470), main, F('black', 110), WHITE, 'mm', prog(t, 0.2, 0.3) * oa)
        text(d, (W / 2, 580), sub, F('xb', 40), (255, 225, 225), 'mm', prog(t, 0.45, 0.3) * oa)
        text(d, (W / 2, 750), date, F('black', 64), GOLD, 'mm', prog(t, 0.9, 0.4) * oa)
        im.alpha_composite(L)
        im = im.convert('RGB')
        if t < 0.5 and int(t * 25) % 3 == 0:  # glitch frames
            a = np.array(im); a[:, :, 0] = np.roll(a[:, :, 0], 14, axis=1); a[:, :, 2] = np.roll(a[:, :, 2], -14, axis=1)
            im = Image.fromarray(a)
        if t < 0.1: im = Image.blend(im, Image.new('RGB', (W, H), WHITE), 1 - t / 0.1)
        return finish(im, t, dur)
    return fn


# ---------------- six names ----------------
def six_names(names, step=0.95):
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, 'QO‘SHMA BAYONOT IMZOLAGAN 6 DEPUTAT', prog(t, 0) * oa)
        for i, n in enumerate(names):
            p = prog(t, 0.3 + i * step, 0.45)
            col, row = i % 2, i // 2
            x = 140 + col * 840; y = 290 + row * 200 + (1 - p) * 30
            d.rectangle((x, y, x + 760, y + 150), fill=NAVY2 + (int(230 * p * oa),))
            d.rectangle((x, y, x + 10, y + 150), fill=RED + (int(255 * p * oa),))
            text(d, (x + 50, y + 75), str(i + 1), F('black', 70), GOLD, 'lm', p * oa)
            text(d, (x + 140, y + 75), n, F('black', 46), WHITE, 'lm', p * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- social post ----------------
def social_post(name, msg, note, msg_t=0.35):
    bp = photo('bennett.jpg')

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        p = prog(t, 0, 0.4)
        s = 0.92 + 0.08 * p
        cw, ch = int(1100 * s), int(520 * s); x, y = (W - cw) // 2, (H - ch) // 2 - 20
        d.rounded_rectangle((x, y, x + cw, y + ch), 36, fill=(250, 250, 252, int(255 * p * oa)))
        cp = circle_photo(bp, 120, 0.5, 0.3, 1.3, ring=None)
        cp.putalpha(cp.split()[-1].point(lambda v: int(v * p * oa)))
        L.alpha_composite(cp, (x + 60, y + 60))
        text(d, (x + 210, y + 100), name, F('black', 44), NAVY, 'lm', p * oa)
        text(d, (x + 210, y + 148), 'ijtimoiy tarmoqdagi post', F('med', 28), (110, 118, 130), 'lm', p * oa)
        text(d, (x + 60, y + 330), msg, F('black', 130), NAVY, 'lm', prog(t, msg_t, 0.3) * oa)
        text(d, (W / 2, y + ch + 70), note, F('semi', 32), GREY, 'mm', prog(t, 0.6) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- what it means ----------------
def meaning(points):
    """points: list of (t0, num, title, sub)"""
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        text(d, (90, 140), 'BU NIMANI ANGLATADI?', F('black', 76), WHITE, 'lm', prog(t, 0) * oa)
        d.rectangle((90, 200, 90 + 300 * prog(t, 0.2), 210), fill=RED + (int(255 * oa),))
        for k, (t0, n, h1, h2) in enumerate(points):
            p = prog(t, t0, 0.5)
            y = 330 + k * 270
            text(d, (110, y + 60), n, F('black', 150), GOLD, 'lm', p * oa)
            text(d, (300, y + 30), h1, F('black', 54), WHITE, 'lm', p * oa)
            for j, ln in enumerate(wrap(h2, F('med', 34), 1450)):
                text(d, (300, y + 95 + j * 44), ln, F('med', 34), GREY, 'lm', prog(t, t0 + 0.3) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- confidence vote ----------------
def vote_bars(t_start=0.5, t_note=None):
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, 'ISHONCH OVOZI: TAXMINIY HISOB', prog(t, 0) * oa)
        text(d, (90, 205), 'Arab partiyalari betaraf qolsa', F('semi', 36), GREY, 'lm', prog(t, 0.2) * oa)
        rows = [('YOQLAYDI', 48, YASHAR), ('QARSHI', 46, LIKUD), ('BETARAF', 19, ARAB)]
        for k, (lab, n, col) in enumerate(rows):
            p = prog(t, t_start + k * 0.5, 1.0)
            y = 340 + k * 170
            text(d, (90, y + 55), lab, F('black', 44), WHITE, 'lm', prog(t, t_start + k * 0.5) * oa)
            d.rounded_rectangle((420, y, 420 + n * 24 * p, y + 110), 12, fill=col + (int(255 * oa),))
            text(d, (440 + n * 24 * p, y + 55), str(int(round(n * p))), F('black', 80), WHITE, 'lm', p * oa)
        if t_note is not None:
            text(d, (W / 2, 900), '48 – 46: hukumat tasdiqlanishi mumkin', F('black', 50), GOLD, 'mm', prog(t, t_note) * oa)
        source_tag(d, 'Hisob-kitob: Al Jazeera', prog(t, 0.3) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


def rule_card(o=0.0):
    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, 'ISROIL QOIDASI', prog(t, 0) * oa)
        text(d, (W / 2, 430), 'Ovoz berganlarning ko‘pchiligi', F('black', 84), WHITE, 'mm', prog(t, 0.2) * oa)
        text(d, (W / 2, 530), 'yetarli', F('black', 84), GOLD, 'mm', prog(t, 0.4) * oa)
        p = prog(t, 2.0 + o, 0.4)
        text(d, (W / 2, 720), '61 ta ovoz', F('black', 96), (200, 205, 215), 'mm', p * oa)
        if p > 0:
            d.line((W / 2 - 290, 720, W / 2 - 290 + 580 * prog(t, 2.4 + o, 0.4), 720), fill=RED + (int(255 * oa),), width=12)
            text(d, (W / 2, 820), 'shart emas', F('xb', 50), RED, 'mm', prog(t, 2.6 + o) * oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


# ---------------- map ----------------
@functools.lru_cache(None)
def _geo():
    return json.load(open(os.path.join(ROOT, 'geo', 'mideast.json')))


def _proj(lon, lat, view):
    lon0, lat0, scale = view
    x = W / 2 + (lon - lon0) * scale
    y = H / 2 - (math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) - math.log(math.tan(math.pi / 4 + math.radians(lat0) / 2))) * scale * 180 / math.pi
    return x, y


def _draw_map(view, hi=(), ss=2):
    geo = _geo()
    big = Image.new('RGB', (W * ss, H * ss), (14, 40, 70))  # sea
    d = ImageDraw.Draw(big)
    for name, polys in geo.items():
        col = (52, 60, 72)
        if name in hi: col = hi[name]
        for ring in polys:
            pts = [tuple(c * ss for c in _proj(x, y, view)) for x, y in ring]
            if len(pts) > 2: d.polygon(pts, fill=col, outline=(110, 120, 135))
    return big.resize((W, H), Image.LANCZOS)


def hormuz_map(t_zoom=0.0, zoom_dur=2.6):
    v0 = (47.0, 28.5, 38.0); v1 = (56.3, 26.4, 170.0)
    hi = {'Iran': (120, 62, 58), 'Israel': (60, 110, 190)}
    cache = {}

    def view_at(p):
        return tuple(a + (b - a) * p for a, b in zip(v0, v1))

    def fn(t, dur):
        p = eio((t - t_zoom) / zoom_dur)
        key = round(p, 3)
        if key not in cache:
            cache.clear(); cache[key] = _draw_map(view_at(p), hi)
        im = cache[key].copy().convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        v = view_at(p)
        def lab(lon, lat, s, f, col=WHITE, a=1):
            x, y = _proj(lon, lat, v); text(d, (x, y), s, f, col, 'mm', a * oa)
        a0 = 1 - p
        lab(35.0, 31.4, 'ISROIL', F('black', 34), WHITE, a0)
        lab(53.5, 32.5, 'ERON', F('black', 60), WHITE, 1)
        lab(45.0, 23.5, 'SAUDIYA ARABISTONI', F('semi', 28), GREY, a0)
        # strait marker
        hx, hy = _proj(56.45, 26.55, v)
        pm = prog(t, t_zoom + zoom_dur * 0.6, 0.5)
        if pm > 0:
            r = 40 + 18 * math.sin(t * 6)
            d.ellipse((hx - r, hy - r, hx + r, hy + r), outline=RED + (int(255 * pm * oa),), width=6)
            d.line((hx - 60, hy - 60, hx + 60, hy + 60), fill=RED + (int(255 * pm * oa),), width=14)
            d.line((hx - 60, hy + 60, hx + 60, hy - 60), fill=RED + (int(255 * pm * oa),), width=14)
            text(d, (hx + 130, hy - 170), 'XORMUZ BO‘G‘OZI', F('black', 56), WHITE, 'lm', pm * oa)
            text(d, (hx + 130, hy - 105), 'YOPILDI', F('black', 56), RED, 'lm', pm * oa)
        pf = prog(t, t_zoom + zoom_dur + 0.6, 0.5)
        if pf > 0:
            d.rounded_rectangle((90, H - 260, 900, H - 110), 16, fill=NAVY + (int(225 * pf * oa),))
            text(d, (130, H - 215), 'Dunyo nefti tashiladigan', F('semi', 34), GREY, 'lm', pf * oa)
            text(d, (130, H - 160), 'eng muhim dengiz yo‘li', F('black', 48), WHITE, 'lm', pf * oa)
        source_tag(d, 'Xarita: Natural Earth (public domain)', oa)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


def strike_push(rad_t=4.6):
    np_, ep = photo('netanyahu.jpg'), photo('eisenkot.jpg')

    def fn(t, dur):
        im = bg(t).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        oa = outro_alpha(t, dur)
        kicker(d, 90, 110, 'TIMES OF ISRAEL XABARI', prog(t, 0) * oa)
        for k, (ph, nm, x) in enumerate([(np_, 'NETANYAHU', 300), (ep, 'AYZENKOT', 1280)]):
            p = prog(t, 0.2 + k * 0.3, 0.5)
            cp = circle_photo(ph, 340, 0.5, 0.3, 1.2 if k == 0 else 1.25)
            cp.putalpha(cp.split()[-1].point(lambda v: int(v * p * oa)))
            L.alpha_composite(cp, (x, 300))
            text(d, (x + 176, 720), nm, F('black', 44), WHITE, 'mm', p * oa)
        pa = prog(t, 1.0, 0.8)
        d.line((700, 470, 700 + 520 * pa, 470), fill=GOLD + (int(255 * oa),), width=10)
        if pa > 0.95: d.polygon([(1225, 445), (1265, 470), (1225, 495)], fill=GOLD + (int(255 * oa),))
        text(d, (960, 410), 'Eronga zudlik bilan zarba?', F('xb', 38), GOLD, 'mm', prog(t, 1.2) * oa)
        ps = prog(t, rad_t, 0.25)
        if ps > 0:
            s = 1.6 - 0.6 * ps
            st = new_layer(); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((1250, 780, 1720, 900), 12, outline=RED + (255,), width=10)
            text(sd, (1485, 840), 'RAD ETDI', F('black', 80), RED, 'mm')
            st = st.rotate(-8, center=(1485, 840), resample=Image.BICUBIC)
            st.putalpha(st.split()[-1].point(lambda v: int(v * ps * oa)))
            L.alpha_composite(st)
        im.alpha_composite(L)
        return finish(im, t, dur)
    return fn


def outro_question(btn=6.2):
    kn = photo('knesset.jpg')

    def fn(t, dur):
        ph = cover(kn, W, H, 1.05 + 0.08 * t / dur, 0.5, 0.5)
        ph = Image.blend(Image.new('RGB', (W, H), NAVY), ph, 0.35).convert('RGBA')
        L = new_layer(); d = ImageDraw.Draw(L)
        oa = clamp((dur - t) / 1.2)
        kicker(d, 140, 230, 'SIZNINGCHA?', prog(t, 0) * oa)
        lines = ['Isroildagi hokimiyat almashinuvi', 'Yaqin Sharqqa tinchlik olib keladimi', 'yoki hech narsa o‘zgarmaydimi?']
        for i, ln in enumerate(lines):
            text(d, (140, 380 + i * 100), ln, F('black', 74), WHITE if i < 2 else GOLD, 'lm', prog(t, 0.3 + i * 0.4) * oa)
        p = prog(t, btn, 0.5)
        d.rounded_rectangle((140, 760, 140 + 760 * p, 860), 50, fill=RED + (int(255 * oa),))
        text(d, (190, 810), 'Fikringizni izohlarda yozing', F('xb', 42), WHITE, 'lm', prog(t, btn + 0.2) * oa)
        ph.alpha_composite(L)
        return finish(ph, t, dur)
    return fn


def label_over(fn_base, kick, t0=0.3):
    def fn(t, dur):
        im = fn_base(t, dur).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        kicker(d, 90, 110, kick, prog(t, t0) * outro_alpha(t, dur))
        im.alpha_composite(L); return im.convert('RGB')
    return fn


def with_credit(fn0, s):
    def fn(t, dur):
        im = fn0(t, dur).convert('RGBA'); L = new_layer(); d = ImageDraw.Draw(L)
        source_tag(d, s, prog(t, 0.3) * outro_alpha(t, dur)); im.alpha_composite(L); return im.convert('RGB')
    return fn
