# -*- coding: utf-8 -*-
"""Footage-first edit: real video clips + real match photos, minimal overlays.
Usage: python3 edit.py <start_frame> <end_frame> <out.mp4|png>
"""
import sys, os, subprocess, functools, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R
from render import W, H, FPS, F, txt, rect, paste, prog, clamp, lerp, ease, easeio, RED, GOLD, WHITE, NAVY, GREY
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import chess

SP = os.path.abspath(os.path.join(HERE, '..'))
VID = os.path.join(SP, 'vid'); TG = os.path.join(SP, 'tg'); IMGD = os.path.join(SP, 'img')
CACHE = os.path.join(SP, 'cache'); os.makedirs(CACHE, exist_ok=True)

# ---------------- sources & credits ----------------
def P(name):
    for d in (os.path.join(TG, 'big'), os.path.join(TG, 'ph'), IMGD):
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(name)

OUTLET = {'Daryo': 'Daryo.uz', 'UzReport': 'UzReport', 'stadionuz': 'Stadion.uz', 'gazetauz': 'Gazeta.uz', 'kunuz': 'Kun.uz',
          'qalampir': 'Qalampir.uz', 'uznews': 'Uznews.uz'}
def pcredit(name):
    k = name.split('_')[0]
    if k in OUTLET: return f'FOTO: {OUTLET[k]} (Telegram)'
    return {'sindarov.jpg': 'FOTO: ChessKelly / Wikimedia Commons, CC BY 4.0',
            'kasimdzhanov.jpg': 'FOTO: TheBoburshokh / Wikimedia Commons, CC BY 4.0',
            'geneva.jpg': 'FOTO: Stéphane Pecorini / Wikimedia Commons, CC BY-SA 2.0 FR',
            'cologny.jpg': 'FOTO: Archibald Tuttle / Wikimedia Commons, CC BY-SA 3.0'}[name]

VFILES = {'DW': ('dm_xbz681a.mp4', 'VIDEO: DW News (kadrlar: FIDE) / Dailymotion', True),
          'AFP': ('dm_x9aqkjg.mp4', 'VIDEO: AFP / Dailymotion · 2024-yil arxivi', False),
          'EUO': ('dm_xbejyy2.mp4', 'VIDEO: Euronews / Dailymotion · Samarqand Olimpiadasi', False),
          'EUA': ('dm_x9hzikg.mp4', 'VIDEO: Euronews / Dailymotion · arxiv', False)}

@functools.lru_cache(None)
def prepped(name):
    """upscale small photos once (Lanczos + unsharp) so Ken Burns stays crisp"""
    out = os.path.join(CACHE, 'up_' + name)
    if not os.path.exists(out):
        im = Image.open(P(name)).convert('RGB')
        s = max(1.0, 2400 / im.width)
        if s > 1:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
        im = ImageEnhance.Contrast(im).enhance(1.05)
        im.save(out, quality=95)
    return out

# ---------------- video decoding ----------------
class Dec:
    def __init__(self, key, src, t0, vertical):
        fn = os.path.join(VID, VFILES[key][0])
        if vertical:
            vf = 'crop=iw:ih*0.60:0:0,scale=-2:960,setsar=1'
        else:
            c = {'AFP': 0.78, 'EUO': 0.66, 'EUA': 0.82}.get(key, 1.0)
            vf = f'crop=iw*{c}:ih*{c}:(iw-iw*{c})/2:0,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'
        vf += ',fps=30,eq=contrast=1.05:saturation=1.06'
        self.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f'{src:.3f}', '-i', fn, '-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  stdout=subprocess.PIPE)
        probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', fn],
                               capture_output=True, text=True).stdout.strip().split(',')
        iw, ih = int(probe[0]), int(probe[1])
        if vertical:
            ch = int(ih * 0.60) // 1
            self.size = (int(round(iw * 960 / ch / 2) * 2), 960)
        else:
            self.size = (W, H)
        self.last = None
    def read(self):
        n = self.size[0] * self.size[1] * 3
        b = self.p.stdout.read(n)
        if len(b) == n:
            self.last = Image.frombytes('RGB', self.size, b)
        return self.last

DECS = {}
QSIDE = [False]
def vframe(shot_id, key, src, t, t0):
    vertical = VFILES[key][2]
    d = DECS.get(shot_id)
    if d is None:
        for k in list(DECS): DECS.pop(k).p.kill()
        d = DECS[shot_id] = Dec(key, src + (t - t0), t, vertical)
    return d.read(), vertical

def compose_video(img, fr, vertical, t, t0, dur):
    if fr is None: return
    if vertical:
        bg = fr.resize((96, 54), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.45)
        img.paste(bg.convert('RGBA'), (0, 0))
        x = (W - fr.width) // 2 if not QSIDE[0] else 1080 + (720 - fr.width) // 2; y = 40
        rect(img, (x - 4, y - 4, x + fr.width + 4, y + fr.height + 4), (255, 255, 255), 0.9)
        img.paste(fr.convert('RGBA'), (x, y))
    else:
        z = 1.0 + 0.04 * easeio((t - t0) / max(dur, 0.1))
        if z > 1.001:
            cw, ch = W / z, H / z
            fr = fr.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        img.paste(fr.convert('RGBA'), (0, 0))

# ---------------- shots ----------------
# (t0, t1, kind, source, params, caption-title, caption-sub)
SH = []
def ph(t0, t1, name, z0=1.03, z1=1.13, fx=0.5, fy=0.45, dx=0.0, dy=0.0, cap=None, sub=None, capt=None, extra=None):
    SH.append(dict(t0=t0, t1=t1, kind='photo', name=name, kb=(z0, z1, fx, fy, dx, dy), cap=cap, sub=sub, capt=capt, extra=extra))
def vd(t0, t1, key, src, cap=None, sub=None, capt=None, extra=None):
    SH.append(dict(t0=t0, t1=t1, kind='video', key=key, src=src, cap=cap, sub=sub, capt=capt, extra=extra))

# HOOK
ph(0.00, 1.30, 'Daryo_139680_0.jpg', 1.15, 1.30, 0.5, 0.55, cap=None)
ph(1.30, 2.60, 'gazetauz_66028_0.jpg', 1.08, 1.20, 0.45, 0.4)
ph(2.60, 4.98, 'Daryo_139687_0.jpg', 1.06, 1.18, 0.3, 0.45, extra='taslim')
ph(4.98, 7.36, 'stadionuz_160495_0.jpg', 1.02, 1.12, 0.5, 0.5, cap='JENEVA, SHVEYTSARIYA', sub='Jahon chempionligi matchi')
vd(7.36, 9.10, 'DW', 12.5)
ph(9.10, 11.40, 'UzReport_69804_0.jpg', 1.04, 1.14, 0.55, 0.4, cap='JAVOHIR SINDAROV', sub='20 yosh · Toshkent')
# INTRO
ph(11.40, 14.70, 'Daryo_139482_0.jpg', 1.02, 1.10, 0.5, 0.45, cap='SINDAROV – GUKESH', sub='Jahon chempionligi uchun match')
ph(14.70, 18.60, 'uznews_50320_1.jpg', 1.04, 1.14, 0.5, 0.5, cap='5 PARTIYADAN SOʻNG: 3 – 2', sub='Hisob Javohir foydasiga')
ph(18.60, 20.00, 'qalampir_169018_0.jpg', 1.05, 1.15, 0.5, 0.5)
vd(20.00, 22.10, 'DW', 19.5, capt='Gʻalaba qanday keldi?')
ph(22.10, 24.00, 'Daryo_139652_0.jpg', 1.04, 1.12, 0.65, 0.45, capt='Hal qiluvchi xato')
vd(24.00, 26.20, 'DW', 22.0, capt='Oldinda nima kutmoqda?')
# TEASE
vd(26.20, 29.10, 'EUO', 30.0, cap='TARIXIY FAKT', sub='videoning oxirida')
vd(29.10, 32.60, 'EUA', 0.0, capt='Oʻzbekiston shaxmati tarixida birinchi marta…')
# CONDITIONS
ph(32.60, 36.50, 'geneva.jpg', 1.12, 1.02, 0.5, 0.5, cap='MATCH SHARTLARI', sub='Kolonyi (Cologny), Jeneva yaqinida')
ph(36.50, 38.50, 'cologny.jpg', 1.02, 1.12, 0.5, 0.5)
vd(38.50, 40.90, 'DW', 0.0, cap='24-NOYABR — 12-DEKABR')
ph(40.90, 42.80, 'Daryo_139520_0.jpg', 1.04, 1.12, 0.5, 0.5, cap='24-NOYABR — 12-DEKABR')
ph(42.80, 45.30, 'stadionuz_160699_0.jpg', 1.03, 1.13, 0.5, 0.55, cap='14 KLASSIK PARTIYA')
ph(45.30, 49.50, 'gazetauz_65969_0.jpg', 1.03, 1.12, 0.45, 0.45, cap='7,5 OCHKO = JAHON CHEMPIONI')
ph(49.50, 54.90, 'Daryo_139575_0.jpg', 1.02, 1.12, 0.5, 0.45, cap='HISOB TENG BOʻLSA', sub='12-dekabr: tez shaxmat boʻyicha qoʻshimcha oʻyinlar')
# PRIZE
ph(54.90, 61.85, 'stadionuz_160650_0.jpg', 1.02, 1.14, 0.5, 0.5, cap='SOVRIN JAMGʻARMASI: $2 500 000', sub='Har bir yutilgan partiya uchun $200 000', extra='prize')
# GUKESH
vd(61.85, 64.10, 'DW', 80.0, cap='RAQIB: GUKESH DOMMARAJU', sub='Hindiston · amaldagi jahon chempioni')
vd(64.10, 67.20, 'AFP', 8.0, cap='2024: 18 YOSHIDA JAHON CHEMPIONI')
vd(67.20, 70.30, 'DW', 7.0, cap='TARIXDAGI ENG YOSH MUTLAQ CHEMPION')
# PATH
vd(70.30, 73.30, 'DW', 25.5, cap='JAVOHIR SINDAROV', sub='Matchga kuchli yoʻl bilan keldi')
ph(73.30, 76.20, 'gazetauz_65826_0.jpg', 1.03, 1.12, 0.5, 0.4, cap='2025: JAHON KUBOGI GʻOLIBI')
vd(76.20, 80.40, 'DW', 58.0, cap='2025: JAHON KUBOGI GʻOLIBI', sub='Eng yosh gʻolib · birinchi oʻzbek')
ph(80.40, 84.70, 'kunuz_101554_0.jpg', 1.03, 1.13, 0.5, 0.45, cap='2026: NOMZODLAR TURNIRI, KIPR')
vd(84.70, 88.50, 'DW', 44.0, cap='NOMZODLAR TURNIRI', sub='Birorta ham magʻlubiyatsiz · 14 partiyada 10 ochko')
vd(88.50, 92.80, 'DW', 34.0, cap='NOMZODLAR TURNIRI GʻOLIBI', sub='Karuana va boshqa kuchli grossmeysterlardan oldinda')
# RATING
vd(92.80, 97.90, 'EUO', 36.0, cap='FIDE REYTINGI: SINDAROV 2782', sub='Jahonda 4-oʻrin')
vd(97.90, 102.20, 'DW', 64.8, cap='GUKESH: 2710')
ph(102.20, 106.00, 'qalampir_168979_0.jpg', 1.03, 1.12, 0.5, 0.4, cap='REYTING HECH NARSANI KAFOLATLAMAYDI')
ph(106.00, 108.20, 'stadionuz_160655_0.jpg', 1.05, 1.15, 0.45, 0.4, cap='ASAB HAL QILADI')
# GAMES 1-4
ph(108.20, 110.50, 'Daryo_139520_0.jpg', 1.12, 1.02, 0.5, 0.5, cap='MATCH QANDAY KECHMOQDA')
ph(110.50, 112.70, 'uznews_50293_1.jpg', 1.02, 1.10, 0.5, 0.5, cap='1–4-PARTIYALAR: DURANG', sub='½ – ½  ·  ½ – ½  ·  ½ – ½  ·  ½ – ½')
ph(112.70, 116.50, 'stadionuz_160735_0.jpg', 1.03, 1.13, 0.5, 0.5, cap='2-PARTIYA: 20 YURISHDA DURANG')
ph(116.50, 120.90, 'Daryo_139652_1.jpg', 1.03, 1.12, 0.4, 0.5, cap='4-PARTIYA: UCH MARTA TAKRORLANISH', sub='Gukesh pozitsiya takrorlanganini qayd etdi')
vd(120.90, 124.70, 'DW', 67.0, cap='«MATCH ZERIKARLI BOʻLYAPTI»', sub='koʻpchilik muxlislar fikri')
ph(124.70, 128.50, 'Daryo_139524_0.jpg', 1.02, 1.10, 0.45, 0.4, extra='q1')
ph(128.50, 132.30, 'gazetauz_65938_0.jpg', 1.02, 1.10, 0.45, 0.4, extra='q1')
# GAME 5
ph(132.30, 136.70, 'Daryo_139680_0.jpg', 1.02, 1.10, 0.5, 0.5, cap='5-PARTIYA · 29-NOYABR', sub='Jeneva')
ph(136.70, 140.30, 'qalampir_169018_0.jpg', 1.03, 1.12, 0.5, 0.45, cap='JAVOHIR OQ DONALAR BILAN')
ph(140.30, 145.00, 'Daryo_139575_0.jpg', 1.10, 1.16, 0.3, 0.45, cap='1. Nf3 — QIROLLIK HIND HUJUMI', sub="King's Indian Attack", extra='pip_open')
vd(145.00, 149.66, 'EUA', 56.0, cap='Katta nazariy tayyorgarlik talab qilmaydi', sub='Bevosita kurashga chorlaydigan tizim')
ph(149.66, 154.30, 'gazetauz_66021_0.jpg', 1.03, 1.12, 0.5, 0.45, cap='«MEN SHUNCHAKI KURASH BOʻLISHINI XOHLAYMAN»', sub='Javohir Sindarov, oʻyindan oldin')
# BLUNDER
ph(154.30, 159.50, 'stadionuz_160787_0.jpg', 1.02, 1.12, 0.7, 0.45, cap='BURILISH NUQTASI: 31-YURISH', sub='Gukesh soatida 10 daqiqadan kam vaqt')
ph(159.50, 164.90, 'gazetauz_66028_0.jpg', 1.00, 1.04, 0.5, 0.45, cap='31... Qd2 — QOʻPOL XATO', sub='Farzin d2 katagiga', extra='pip_blunder')
ph(164.90, 168.30, 'gazetauz_66028_0.jpg', 1.06, 1.16, 0.4, 0.4, cap='OʻYIN JAVOHIR UCHUN YUTUQLI BOʻLDI')
ph(168.30, 172.90, 'stadionuz_160787_0.jpg', 1.04, 1.14, 0.72, 0.45, cap='47-YURISH: GUKESH TASLIM BOʻLDI', sub='1 – 0')
# QUOTES
ph(172.90, 178.90, 'gazetauz_65938_0.jpg', 1.08, 1.16, 0.5, 0.4, extra='q2')
vd(178.90, 182.90, 'DW', 73.0, extra='q3')
vd(182.90, 186.00, 'DW', 80.0, extra='q3')
ph(186.00, 190.80, 'Daryo_139672_0.jpg', 1.03, 1.12, 0.3, 0.45, cap='Tayyorgarligini yaxshi eslay olmaganini tan oldi', sub='Gukesh, oʻyindan soʻng')
# HISTORY
ph(190.80, 196.90, 'kasimdzhanov.jpg', 1.00, 1.08, 0.5, 0.3, cap='TARIXIY FAKT: 2004', sub='Rustam Qosimjonov — FIDE versiyasi boʻyicha jahon chempioni', extra='portrait')
vd(196.90, 202.90, 'EUA', 104.0, cap='NOKAUT TIZIMIDAGI TURNIR', sub='Amaldagi chempion bilan match emas')
vd(202.90, 209.40, 'AFP', 28.0, cap='AMALDAGI CHEMPION BILAN KLASSIK MATCH', sub='Oʻzbekiston vakili bunday matchda hali gʻolib boʻlmagan')
ph(209.40, 212.10, 'UzReport_69804_0.jpg', 1.10, 1.20, 0.55, 0.35, cap='JAVOHIR BUNGA JUDA YAQIN')
# AUDIENCE
ph(212.10, 216.40, 'Daryo_139556_2.jpg', 1.02, 1.12, 0.5, 0.5, cap='TOSHKENT: FAN-ZONA', sub='Webster universiteti')
ph(216.40, 222.56, 'Daryo_139556_0.jpg', 1.02, 1.12, 0.5, 0.45, cap='UZCHESS: BIR KECHADA 2 000 000+ TOMOSHA', sub='5-partiya, oʻzbek tilidagi translyatsiya')
ph(222.56, 225.64, 'Daryo_139556_3.jpg', 1.03, 1.12, 0.5, 0.5, cap='Koʻplab futbol oʻyinlari ham yigʻa olmaydigan natija')
ph(225.64, 228.60, 'Daryo_139556_1.jpg', 1.02, 1.10, 0.5, 0.5, cap='DAVLAT RAHBARI HAM MATCHNI KUZATMOQDA')
vd(228.60, 231.58, 'EUO', 30.0, cap='DAVLAT RAHBARI HAM MATCHNI KUZATMOQDA', sub='Javohirning oʻyinini yuqori baholagan')
ph(231.58, 233.80, 'gazetauz_65920_0.jpg', 1.03, 1.10, 0.5, 0.4, cap='LEKIN HALI HECH NARSA HAL BOʻLMAGAN')
# AHEAD
ph(233.80, 237.80, 'stadionuz_160699_0.jpg', 1.12, 1.02, 0.5, 0.5, cap='OLDINDA 9 TA PARTIYA')
ph(237.80, 240.40, 'Daryo_139652_0.jpg', 1.15, 1.25, 0.22, 0.45, cap='6-PARTIYA: GUKESH OQ DONALARDA', sub='Javob qaytarishga harakat qiladi')
ph(240.40, 244.00, 'geneva.jpg', 1.02, 1.12, 0.6, 0.5, cap='DAM OLISH KUNLARI: 1, 5, 9-DEKABR')
ph(244.00, 248.28, 'stadionuz_160559_0.jpg', 1.03, 1.12, 0.5, 0.45, cap='Qayta tayyorlanish va xatolarni tahlil qilish uchun vaqt')
vd(248.28, 250.60, 'EUO', 47.0, cap='1 OCHKO FARQ — KATTA USTUNLIK')
vd(250.60, 253.10, 'DW', 67.5, cap='…lekin u bir kunda yoʻqolishi ham mumkin')
# SUMMARY
ph(253.10, 256.16, 'qalampir_168705_0.jpg', 1.02, 1.10, 0.5, 0.45, cap='XULLAS: SINDAROV 3 – 2 GUKESH')
vd(256.16, 261.26, 'EUO', 39.0, cap='7,5 OCHKO → SHAXMATDAGI ENG OLIY UNVON')
ph(261.26, 268.00, 'kunuz_101594_0.jpg', 1.03, 1.13, 0.5, 0.4, cap='8-DEKABR — JAVOHIRNING TUGʻILGAN KUNI', sub='Matchning eng muhim kunlariga toʻgʻri keladi')
# CTA
vd(268.00, 270.60, 'DW', 12.5, capt='Javohir ustunlikni oxirigacha saqlab qola oladimi?')
vd(270.60, 274.00, 'DW', 16.5, capt='Match qanday hisobda tugaydi?')
ph(274.00, 279.18, 'Daryo_139556_2.jpg', 1.12, 1.02, 0.5, 0.5, cap='FIKRINGIZNI IZOHLARDA YOZING', sub='Har bir partiya tahlili uchun kanalga obuna boʻling')
ph(279.18, 281.20, 'sindarov.jpg', 1.00, 1.06, 0.5, 0.3, cap='JAVOHIRGA OMAD!', extra='portrait')

for i, s in enumerate(SH): s['id'] = i
for a, b in zip(SH, SH[1:]): assert abs(a['t1'] - b['t0']) < 1e-6, (a, b)

# ---------------- overlays ----------------
def caption(img, t, s):
    if s.get('cap'):
        R.lower_third(img, t, s['t0'] + 0.15, s['cap'], s.get('sub'), y=H - 250)
    if s.get('capt'):
        k = prog(t, s['t0'] + 0.1, 0.4)
        f = F(54, 'XB'); w_ = f.getlength(s['capt']) + 60
        rect(img, (W / 2 - w_ / 2, H - 200, W / 2 + w_ / 2, H - 110), (0, 0, 0), 0.6 * k, 8)
        txt(img, (W / 2, H - 155), s['capt'], f, WHITE, k, anchor='mm')

def quote(img, t, t0, q, who, x=90, maxw=880):
    R.quote_card(img, t, t0 + 0.1, q, who, x=x, y=300, maxw=maxw, size=50)

def pip_board(img, t, sched, start, arrow=None, hl=None, t_on=0):
    k = prog(t, t_on, 0.4)
    sq = 72; x = W - sq * 8 - 90; y = 120
    b, m, kk = R.game_state(sched, t, start)
    bim = R.render_board(b, sq, m, kk, arrow=arrow, arrow_col=(230, 40, 50, 220) if hl else (240, 180, 40, 220), hl=hl, hl_col=(230, 40, 50, 120))
    rect(img, (x - 8, y - 8, x + sq * 8 + 8, y + sq * 8 + 8), (255, 255, 255), 0.9 * k, 4)
    paste(img, bim, (x, y), k)
    txt(img, (x, y + sq * 8 + 20), 'Haqiqiy partiya yozuvi: FIDE (Lichess Broadcast)', F(18, 'Semi'), WHITE, k)

def extras(img, t, s):
    e = s.get('extra')
    if e == 'taslim':
        R.stamp(img, t, 3.75, 'TASLIM', 1450, 300, RED, 120)
        txt(img, (90, 110), '47-YURISH', F(44, 'Black'), GOLD, prog(t, 2.6))
    elif e == 'q1':
        quote(img, t, 124.9, 'Shaxmat aslida teng oʻyin. Ikki tomon ham yaxshi oʻynasa, natija doim durang boʻladi.', 'JAVOHIR SINDAROV, 4-partiyadan soʻng')
    elif e == 'q2':
        quote(img, t, 173.0, 'Farzin d2 ga yurgandan keyin yutganimga 100 foiz ishonchim komil edi.', 'JAVOHIR SINDAROV, 5-partiyadan soʻng')
    elif e == 'q3':
        quote(img, t, 179.0, 'Partiyani yutqazish yoqimsiz, lekin bu oʻyinning bir qismi. Endi keyingi partiyaga eʼtibor qarataman.', 'GUKESH DOMMARAJU', maxw=1000)
    elif e == 'pip_open':
        sched = [(140.6, 1)] + [(142.6 + i * 0.6, p) for i, p in enumerate(range(2, 8))]
        pip_board(img, t, sched, 0, arrow=(chess.G1, chess.F3) if 140.6 <= t < 142.6 else None, t_on=140.3)
    elif e == 'pip_blunder':
        arrow = (chess.D5, chess.D2) if t >= 160.5 else None
        pip_board(img, t, [(160.5, 62)], 61, arrow=arrow, hl=[chess.D2] if t >= 160.5 else None, t_on=159.5)
        if t > 162.2: R.stamp(img, t, 162.2, 'QOʻPOL XATO ??', 1540, 790, RED, 64)

def shot_at(t):
    for s in SH:
        if s['t0'] <= t < s['t1']: return s
    return SH[-1]

def frame(t):
    s = shot_at(t)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dur = s['t1'] - s['t0']
    if s['kind'] == 'photo':
        z0, z1, fx, fy, dx, dy = s['kb']
        name = prepped(s['name'])
        if (s.get('extra') or '').startswith('q'):
            img.alpha_composite(R.blurred_bg(name))
            R.portrait_panel(img, name, t, s['t0'], (1080, 130, 1800, 850), fy=0.35, border=WHITE)
        elif s.get('extra') == 'portrait':
            img.alpha_composite(R.blurred_bg(name))
            R.portrait_panel(img, name, t, s['t0'], (W // 2 - 300, 90, W // 2 + 300, 890), fy=0.3, border=WHITE)
        else:
            img.alpha_composite(R.kenburns(name, t, s['t0'], dur, z0, z1, fx, fy, dx, dy, darken=0.0))
        cred = pcredit(s['name'])
    else:
        fr, vert = vframe(s['id'], s['key'], s['src'], t, s['t0'])
        QSIDE[0] = (s.get('extra') or '').startswith('q')
        compose_video(img, fr, vert, t, s['t0'], dur)
        cred = VFILES[s['key']][1]
    # bottom gradient for legibility
    img.alpha_composite(GRAD)
    extras(img, t, s)
    caption(img, t, s)
    if 11.4 <= t < 268.0: R.scorebug(img, t, 12.0, 268.0)
    R.credit(img, cred, clamp((t - s['t0']) * 5), ticker_on=False)
    # quick flash/whip between shots
    if t - s['t0'] < 0.12 and s['t0'] > 0:
        a = 1 - (t - s['t0']) / 0.12
        img = Image.blend(img, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.35 * a)
    if t < 0.25 or t > R.DUR - 0.6:
        a = clamp(t / 0.25) if t < 0.25 else clamp((R.DUR - t) / 0.6)
        img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, a)
    return img.convert('RGB')

def make_grad():
    g = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(g)
    for y in range(H - 420, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * ((y - (H - 420)) / 420) ** 1.5)))
    return g
GRAD = None

def main():
    global GRAD
    R.BG = R.make_bg(); GRAD = make_grad()
    s, e, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if out.endswith('.png'):
        frame(s / FPS).save(out); return
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(s, e):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main()
