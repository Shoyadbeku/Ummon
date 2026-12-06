"""STORYBOARD = KOD. Har bir sahna: vaqt (audio timecode), kadr, manba, effekt.
Vaqtlar transkript.tsv dagi ovoz bilan sinxron."""
from engine import Video, Still, Gfx, Stack, Shot, Over, W, H, RED, YEL, WHITE, GREY, clamp, ease, ease_out, lerp, text_img, paste
import gfx
from gfx import (lower_third, big_text, kicker_title, quote_card, checklist, counter, phone_frame, poll, stamp,
                 red_circle, arrow, cctv_hud, label_box, tag_img, credit_img, bug)

TOTAL = 305.0
VOICE_END = 298.3

# ---------------- source credits (ekranda) ----------------
C_YHXB = 'VIDEO KADRI: Farg‘ona viloyati IIB YHXB · Telegram t.me/fvyhxb/7509'
C_MIX = 'FOOTAGE: Mixkit (bepul litsenziya)'
C_MAP = 'XARITA: Sentinel-2 cloudless 2016 © EOX (CC BY 4.0) · Chegaralar: geoBoundaries/OCHA (CC BY 3.0 IGO)'
ILL = 'ILLYUSTRATIV KADR'

# ---------------- official CCTV frame helpers ----------------
OF = 'official/yhxb_7509_frame.jpg'; OW, OH = 621, 351; OVER = 1.25
_SW, _SH = int(W*OVER), int(H*OVER)
_S = max(_SW/OW, _SH/OH); _OX = (OW*_S + 1 - _SW)//2; _OY = (OH*_S + 1 - _SH)//2
def of_pan(xo, yo, z):
    X, Y = xo*_S - _OX, yo*_S - _OY
    cw, ch = _SW/(OVER*z), _SH/(OVER*z)
    px = (X - _SW/2)/((_SW - cw)/2) if _SW > cw else 0
    py = (Y - _SH/2)/((_SH - ch)/2) if _SH > ch else 0
    return (clamp(px, -1, 1), clamp(py, -1, 1))
def of_screen(xo, yo, z, pan):
    X, Y = xo*_S - _OX, yo*_S - _OY
    cw, ch = _SW/(OVER*z), _SH/(OVER*z)
    cx = _SW/2 + pan[0]*(_SW - cw)/2; cy = _SH/2 + pan[1]*(_SH - ch)/2
    return (X - (cx - cw/2))*W/cw, (Y - (cy - ch/2))*H/ch
# kadrdagi nuqtalar (asl 621x351 kadr koordinatalari). Kamera vaqt yozuvi (yuqori chap) kadrdan tashqarida qolishi uchun markaz y>=130
WHEEL = (345, 130); WHEEL_PT = (345, 95); WOMAN = (520, 130); WOMAN_PT = (530, 90); TRACTOR = (230, 150)

def official(z0, z1, at0=(310, 180), at1=None, dark=0.0, blur=0):
    at1 = at1 or at0
    return Still(OF, z=(z0, z1), pan=(of_pan(*at0, z0), of_pan(*at1, z1)), cctv=True, dark=dark, blur=blur, over=OVER)

def mk(id_, ss=0.5, z=(1.0, 1.07), pan=((0, 0), (0, 0)), speed=1.0, **kw):
    return Video(f'mixkit/{id_}.mp4', ss=ss, z=z, pan=pan, speed=speed, **kw)

COMMONS = {
    'mtz80x': ('commons/0_DreiradTraktor_MTZ-80_X.jpg', 'FOTO: Leuband / Wikimedia Commons (CC BY-SA 3.0)'),
    'mtz80_g1': ('commons/1_MTZ-80_tractor_2011_G1.jpg', 'FOTO: George Chernilevsky / Wikimedia Commons (Public domain)'),
    'wheel': ('commons/2_Tractor_Belarus_wheel.jpg', 'FOTO: Роман Дергунов / Wikimedia Commons (CC BY-SA 4.0)'),
    'trailer': ('commons/3_Belarus_tractor_and_trailer_-_geograph.org.uk_-_3099905.jpg', 'FOTO: Richard Hoare / Wikimedia Commons (CC BY-SA 2.0)'),
    'back': ('commons/4_MTZ-80_back.JPG', 'FOTO: LutzBruno / Wikimedia Commons (CC BY 3.0)'),
    'mtz80_g3': ('commons/5_MTZ-80_tractor_2011_G3.jpg', 'FOTO: George Chernilevsky / Wikimedia Commons (Public domain)'),
}
def photo(key, z=(1.0, 1.12), pan=((0, 0), (0, 0))):
    import os as _o
    path, cred = COMMONS[key]
    if key == 'mtz80x' and not _o.path.exists(_o.path.join(gfx.ASSETS, path)):
        path, cred = COMMONS['mtz80_g1']
    return Still(path, z=z, pan=pan, over=1.15), cred

# ---------------- REAL incident video ----------------
REAL_SRC = 'real/daryo_1103.mp4'
C_REAL = 'VIDEO: kuzatuv kamerasi (ekrandan yozib olingan) · Daryo, t.me/Daryo_videos/1103'
REALTAG = 'VOQEA KADRI · KUZATUV KAMERASI'
WIDE = (0.4, -0.75)    # kamera vaqt yozuvi (yuqori chap) kadrdan chiqadi, ko‘cha va traktor ko‘rinadi
WOM = (0.7, -0.9)      # ayol / urilish nuqtasi (kadrning o'ng-yuqori qismi)
def real(ss, z=(1.3, 1.3), pan=(WIDE, WIDE), speed=1.0, **kw):
    # kamera soati (07:24) yashiriladi: rasmiy xabarda 08:20, farq manbalar.md da yozilgan
    return Video(REAL_SRC, ss=ss, z=z, pan=pan, speed=speed, pre='delogo=x=1:y=1:w=520:h=118', **kw)

# ---------------- map camera ----------------
def map_layer(keys, show, T0):
    """keys: list of (t_abs, lon, lat, zoom)."""
    def fn(lt, dur):
        t = T0 + lt
        ts = [k[0] for k in keys]
        if t <= ts[0]: k = keys[0][1:]
        elif t >= ts[-1]: k = keys[-1][1:]
        else:
            i = max(j for j in range(len(ts)) if ts[j] <= t); a = ease((t - ts[i])/(ts[i+1] - ts[i]))
            k = tuple(lerp(keys[i][m], keys[i+1][m], a) for m in (1, 2, 3))
        im = gfx.map_frame(k[0], k[1], k[2], t, show=show(t) if callable(show) else show)
        return im.convert('RGB')
    return Gfx(fn)

def build():
    S, O = [], []
    def shot(t0, t1, layer, **kw): S.append(Shot(t0, t1, layer, **kw))
    def over(t0, t1, fn, **kw): O.append(Over(t0, t1, fn, **kw))

    # ======================= 1. HOOK 0.00 – 13.88 =======================
    shot(0.00, 2.00, official(1.2, 1.35, (300, 165), WHEEL), credit=C_YHXB, name='hook-cctv')
    over(0.00, 2.00, lambda c, lt, d: cctv_hud(c, lt, d))
    over(0.15, 2.00, lambda c, lt, d: big_text(c, lt, d, ['ERTALAB', '08:20'], size=150, hl=[None, YEL], shade=False))
    # --- REAL VIDEO: kuzatuv kamerasi yozuvi (Daryo orqali). v(t) = 0.7*(t-2.0): g'ildirak ~7.0 s da ajraladi, ~10.9 s da ayolga yetadi
    shot(2.00, 4.38, real(0.0, z=(1.3, 1.6), pan=(WIDE, WOM), speed=0.7), trans='flash', tdur=0.16, credit=C_REAL, name='real-woman')
    over(2.6, 4.38, lambda c, lt, d: paste(c, label_box('AYOL — YO‘L CHETIDA', 34, bg=(0, 0, 0, 190), accent=YEL), 96, 880, alpha=clamp(lt/0.25)))
    shot(4.38, 8.90, real(0.0 + 0.7*2.38, z=(1.3, 1.4), pan=(WIDE, (0.5, -0.8)), speed=0.7), trans='cut', credit=C_REAL, name='real-detach')
    over(6.9, 8.90, lambda c, lt, d: paste(c, label_box('ORQA G‘ILDIRAK AJRALIB CHIQDI', 34, bg=(225, 16, 32, 235)), 96, 880, alpha=clamp(lt/0.25)))
    shot(8.90, 12.20, real(0.7*6.90, z=(1.3, 1.8), pan=((0.3, -0.4), WOM), speed=0.7), trans='cut', credit=C_REAL, name='real-impact')
    over(2.00, 12.20, lambda c, lt, d: cctv_hud(c, lt, d))
    shot(12.20, 13.95, real(8.6, z=(1.25, 1.3), pan=(WIDE, WIDE), speed=1.0, dark=0.55, blur=8), trans='cut', credit=C_REAL)
    over(12.26, 13.95, lambda c, lt, d: big_text(c, lt, d, ['BU KINODAGI', 'SAHNA EMAS'], size=130, hl=[None, RED], stagger=0.25))

    # ======================= 2. MAP 13.95 – 17.80 =======================
    keys = [(13.95, 64.5, 41.0, 5.8), (15.3, 71.0, 40.6, 8.2), (16.8, 71.43, 40.45, 10.6), (17.8, 71.43, 40.45, 10.8)]
    shot(13.95, 17.80, map_layer(keys, lambda t: ('uzb', 'fergana') + (('olti',) if t > 15.6 else ()), 13.95), trans='dip', tdur=0.2, credit=C_MAP, name='map-zoom')
    over(15.0, 17.80, lambda c, lt, d: paste(c, text_img('FARG‘ONA VILOYATI', 44, 'Black', YEL, tracking=3), 1300, 300, alpha=clamp(lt/0.3)*(1-clamp((lt-1.2)/0.3))))
    over(16.2, 17.80, lambda c, lt, d: paste(c, label_box('OLTIARIQ TUMANI', 44, bg=(225, 16, 32, 235)), W//2 + 140, H//2 - 150, alpha=clamp(lt/0.3)))
    over(14.3, 17.80, lambda c, lt, d: lower_third(c, lt, d, 'Oltiariq: harakatdagi traktordan g‘ildirak ajralib chiqdi', 'Farg‘ona viloyati · 2-dekabr, 2026', kicker='REPORTAJ'))

    # ======================= 3. SOCIAL 17.80 – 26.45 =======================
    shot(17.80, 21.70, mk(4915, ss=2.0, z=(1.0, 1.1)), trans='whip', tdur=0.25, credit=C_MIX, tag=ILL, name='phone-scroll')
    over(18.2, 21.70, lambda c, lt, d: lower_third(c, lt, d, 'Kuzatuv kamerasi kadrlari ijtimoiy tarmoqlarda tarqaldi', y=900))
    shot(21.70, 26.45, Stack(official(1.0, 1.1, dark=0.6, blur=14), lambda c, lt, d: phone_frame(c, lt, d, gfx.Image.open(gfx.os.path.join(gfx.ASSETS, OF)).convert('RGB'))),
         trans='fade', tdur=0.3, credit=C_YHXB, name='views-counter')
    over(21.70, 26.45, lambda c, lt, d: counter(c, lt, d, 21.70, 23.0, 25.2, 60000, 'KO‘RISH', 'Birgina Kun.uz Instagram sahifasida'))

    # ======================= 4. QUESTIONS 26.45 – 37.90 =======================
    shot(26.45, 30.22, mk(16983, ss=4.0, z=(1.0, 1.1), dark=0.25), trans='whip', tdur=0.22, credit=C_MIX, tag=ILL, name='q1-tires')
    over(26.6, 30.22, lambda c, lt, d: big_text(c, lt, d, ['G‘ILDIRAK QANDAY', 'QILIB CHIQIB KETADI?'], size=100, hl=[None, YEL]))
    shot(30.22, 31.90, Gfx(gfx.dark_bg), trans='cut', name='q2')
    over(30.22, 31.90, lambda c, lt, d: big_text(c, lt, d, ['KIM JAVOB', 'BERADI?'], size=150, hl=[None, RED], shade=False))
    shot(31.90, 37.90, mk(26563, ss=1.0, z=(1.0, 1.2)), trans='flash', tdur=0.14, credit=C_MIX, tag=ILL, name='q3-village')
    over(33.2, 37.90, lambda c, lt, d: big_text(c, lt, d, ['ERTAGA SIZNING KO‘CHANGIZDA-CHI?', 'KIM KAFOLAT BERADI?'], size=80, hl=[None, YEL], stagger=0.9))

    # ======================= 5. FACTS 37.90 – 76.40 =======================
    shot(37.90, 40.92, Gfx(gfx.dark_bg), trans='dip', tdur=0.25, name='bumper-facts')
    over(38.0, 40.92, lambda c, lt, d: kicker_title(c, lt, d, 'AVVAL', 'FAKTLAR', '2-dekabr, 2026-yil · chorshanba'))
    keys2 = [(40.92, 71.43, 40.46, 10.2), (45.7, 71.44, 40.42, 11.4)]
    shot(40.92, 45.70, map_layer(keys2, ('uzb', 'fergana', 'olti'), 40.92), trans='whip', tdur=0.25, credit=C_MAP, name='map-facts')
    def facts_panel(c, lt, d):
        rows = [('VAQT', '2-dekabr, soat 08:20 atrofida'), ('JOY', 'Oltiariq t., Navoiy MFY'), ('YO‘L', 'D-094 B «Oltiariq temir yo‘l bekati», 3-km')]
        for i, (k, v) in enumerate(rows):
            a = clamp((lt - 0.2 - i*0.45)/0.3)
            paste(c, tag_img(k, (225, 16, 32)), 96, 640 + i*84, alpha=a)
            paste(c, label_box(v, 36, bg=(8, 14, 28, 225)), 220, 632 + i*84, alpha=a)
    over(40.98, 45.70, facts_panel)
    ly, cr = photo('mtz80x', z=(1.0, 1.12), pan=((-0.3, 0), (0.2, 0)))
    shot(45.70, 49.70, ly, trans='cut', credit=cr, tag='ARXIV FOTO · VOQEA JOYIDA EMAS', name='tractor-belarus')
    over(46.0, 49.70, lambda c, lt, d, cr=cr: lower_third(c, lt, d, 'Belarus-80X (MTZ-80X) rusumli traktor', ('Suratda shu rusumdagi boshqa traktor (O‘zbekiston)' if 'Leuband' in cr else 'Suratda o‘xshash MTZ-80 traktori'), kicker='TEXNIKA'))
    shot(49.70, 58.62, mk(17376, ss=1.0, z=(1.0, 1.05), blur=6, dark=0.3), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='yhxb-statement')
    body = ('«2026-yil 2-dekabr kuni soat 08:20 lar chamasida, Oltiariq tumani «Navoiy» MFY hududida… Belarus-80X rusumli traktorda '
            'yuzaga kelgan texnik nosozlik sababli uning orqa g‘ildiragi traktordan ajralib chiqib ketishi natijasida yo‘lning chap chetida '
            'tozalov ishlarini amalga oshirayotgan ayolga borib urilgan.»')
    over(49.78, 58.62, lambda c, lt, d: quote_card(c, lt, d, 'FARG‘ONA VILOYATI IIB YHXB · RASMIY MA’LUMOT', body,
                                                   'Manba: Telegram, @fvyhxb, 04.12.2026 (kirill yozuvidan lotinga o‘girildi, qisqartirildi)',
                                                   hl_times=((53.0, 2), (56.0, 3)), T0=49.78))
    shot(58.62, 63.70, real(3.0, z=(1.3, 1.6), pan=(WIDE, WOM), speed=0.75), trans='flash', tdur=0.14, credit=C_REAL, name='real-path')
    over(58.62, 63.70, lambda c, lt, d: cctv_hud(c, lt, d))
    shot(63.70, 70.70, mk(4779, ss=0.2, z=(1.0, 1.1), speed=0.8), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='hospital')
    over(63.9, 70.70, lambda c, lt, d: lower_third(c, lt, d, 'Ayol tan jarohati olib, shifoxonaga murojaat qilgan', 'Ahvoli haqida batafsil rasmiy ma’lumot hozircha yo‘q' if lt > 2.9 else None, kicker='JABRLANUVCHI'))
    shot(70.70, 76.40, mk(4290, ss=1.0, z=(1.0, 1.08)), trans='cut', credit=C_MIX, tag=ILL, name='police')
    over(70.9, 76.40, lambda c, lt, d: lower_third(c, lt, d, 'Tergovga qadar tekshiruv olib borilmoqda', 'Oltiariq tumani IIB Yo‘l harakati xavfsizligi guruhi', kicker='TEKSHIRUV'))

    # ======================= 6. ANALYSIS 76.40 – 112.80 =======================
    def zpulse(lt):  # "speed ramp" punch-ins
        return 1.1 + 0.25*ease(clamp((lt - 0.4)/0.5)) + 0.25*ease(clamp((lt - 2.6)/0.4))
    shot(76.40, 81.40, real(2.0, z=(1.3, 1.45), pan=(WIDE, (0.5, -0.85)), speed=1.0), trans='whip', tdur=0.25, credit=C_REAL, name='real-fast')
    over(76.40, 81.40, lambda c, lt, d: cctv_hud(c, lt, d))
    over(79.5, 81.40, lambda c, lt, d: big_text(c, lt, d, ['HAMMASI BIR NECHA', 'SONIYADA'], size=96, hl=[None, YEL]))
    shot(81.40, 89.80, Gfx(gfx.recon, t_detach=3.0, t_hit=7.2, notes=((2.4, 'Na tormoz ovozi'), (3.9, 'Na ogohlantirish'), (5.4, 'G‘ildirak o‘z yo‘lini o‘zi «tanlaydi»'))),
         trans='fade', tdur=0.3, name='recon-slow')
    ly, cr = photo('mtz80_g3', z=(1.05, 1.15), pan=((-0.5, 0), (0.5, 0)))
    shot(89.80, 92.10, ly, trans='cut', credit=cr, tag='ARXIV FOTO', name='tractors-common')
    ly, cr = photo('trailer', z=(1.0, 1.12))
    shot(92.10, 94.30, ly, trans='fade', tdur=0.25, credit=cr, tag='ARXIV FOTO')
    over(90.1, 94.30, lambda c, lt, d: lower_third(c, lt, d, 'Belarus traktorlari — qishloqlarda eng ko‘p uchraydigan texnikadan biri'))
    shot(94.30, 96.32, mk(10054, ss=6.0, z=(1.05, 1.15)), trans='cut', credit=C_MIX, tag=ILL)
    over(94.4, 96.32, lambda c, lt, d: paste(c, label_box('DALADA ISHLAYDI', 40, bg=(8, 14, 28, 225), accent=RED), 96, 880, alpha=clamp(lt/0.25)))
    shot(96.32, 98.42, mk(7719, ss=8.0, z=(1.0, 1.1)), trans='cut', credit=C_MIX, tag=ILL)
    over(96.4, 98.42, lambda c, lt, d: paste(c, label_box('YUK TASHIYDI', 40, bg=(8, 14, 28, 225), accent=RED), 96, 880, alpha=clamp(lt/0.25)))
    shot(98.42, 100.40, mk(29917, ss=4.0, z=(1.0, 1.12)), trans='cut', credit=C_MIX, tag=ILL)
    over(98.5, 100.40, lambda c, lt, d: paste(c, label_box('UYLAR YONIDAN O‘TADI', 40, bg=(8, 14, 28, 225), accent=RED), 96, 880, alpha=clamp(lt/0.25)))
    ly, cr = photo('wheel', z=(1.1, 1.35), pan=((-0.2, 0), (-0.5, 0.1)))
    shot(100.40, 102.30, ly, trans='cut', credit=cr, tag='ARXIV FOTO', name='big-tire')
    shot(102.30, 108.95, Gfx(gfx.wheel_compare, T0=102.30, t_big=103.85), trans='whip', tdur=0.22, name='wheel-compare')
    over(106.9, 108.95, lambda c, lt, d: paste(c, label_box('DUMALAB KETSA — TO‘XTATIB BO‘LMAYDI', 40, bg=(225, 16, 32, 235)), W//2, 150, anchor='mm', alpha=clamp(lt/0.25)))
    shot(108.95, 112.80, real(4.4, z=(1.3, 1.75), pan=(WOM, WOM), speed=0.5), trans='flash', tdur=0.14, credit=C_REAL, name='real-person')
    over(109.6, 112.80, lambda c, lt, d: paste(c, label_box('XAVF OSTIDA', 40, bg=(225, 16, 32, 235)), 96, 880, alpha=clamp(lt/0.25)))
    over(108.95, 112.80, lambda c, lt, d: cctv_hud(c, lt, d))

    # ======================= 7. OFFICIALS & TECH 112.80 – 158.30 =======================
    shot(112.80, 121.52, mk(49328, ss=2.0, z=(1.0, 1.06), dark=0.2), trans='dip', tdur=0.3, credit=C_MIX, tag=ILL, name='yhxb-appeal')
    over(113.3, 121.52, lambda c, lt, d: quote_card(c, lt, d, 'FARG‘ONA VILOYATI IIB YHXB · MUROJAAT',
                                                    '«Hurmatli haydovchilar, transport vositangizning texnik sozligiga doimo e’tiborli bo‘ling!»',
                                                    'Manba: Telegram, @fvyhxb, 04.12.2026', hl_times=((118.9, 0),), T0=113.3, maxw=1200))
    shot(121.52, 126.70, Gfx(gfx.dark_bg), trans='cut', name='cause')
    over(121.6, 126.70, lambda c, lt, d: big_text(c, lt, d, ['RASMIY POZITSIYA:'], size=60, color=GREY, y=330, shade=False))
    over(123.0, 126.70, lambda c, lt, d: big_text(c, lt, d, ['SABAB —', 'TEXNIK NOSOZLIK'], size=130, hl=[None, RED], y=440, shade=False))
    shot(126.70, 134.10, mk(6393, ss=2.0, z=(1.0, 1.12)), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='tools-question')
    over(128.8, 134.10, lambda c, lt, d: big_text(c, lt, d, ['O‘Z-O‘ZIDAN PAYDO BO‘LADIMI?', 'YOKI OLDINDAN SEZISH MUMKINMIDI?'], size=76, hl=[None, YEL], stagger=1.5))
    shot(134.10, 139.58, mk(23970, ss=6.0, z=(1.0, 1.1)), trans='cut', credit=C_MIX, tag=ILL, name='inspection')
    over(135.2, 139.58, lambda c, lt, d: stamp(c, lt, d, 'RASMIY XULOSA: HALI E’LON QILINMAGAN', size=54))
    ly, cr = photo('back', z=(1.0, 1.7), pan=((0, 0), (0.15, 0.55)))
    shot(139.58, 142.20, ly, trans='whip', tdur=0.22, credit=cr, tag='ARXIV FOTO', name='rear-wheel-photo')
    over(139.9, 142.20, lambda c, lt, d: lower_third(c, lt, d, 'Umumiy texnik qoida', 'G‘ildirak o‘qqa bolt va gaykalar bilan mahkamlanadi', kicker='TEXNIKA'))
    shot(142.20, 153.90, Gfx(gfx.hub, T0=142.20, cues=dict(gildirak=142.3, oq=142.9, bolt=143.5, gayka=144.2, gayka_q=145.62,
                                                       checks=[(145.62, 'Gaykalar bo‘shab qolganmi?'), (147.70, 'Mahkamlash qismlari yeyilganmi?'), (149.76, 'O‘q yoki podshipnikda muammo bormi?')])),
         trans='fade', tdur=0.3, name='hub-diagram')
    shot(153.90, 158.30, mk(13260, ss=3.0, z=(1.0, 1.1)), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='inspection-regular')
    over(154.1, 158.30, lambda c, lt, d: lower_third(c, lt, d, 'Ko‘p nosozlikni muntazam ko‘rikda aniqlash mumkin', kicker='TEXNIK KO‘RIK'))

    # ======================= 8. WHY IT MATTERS 158.30 – 208.40 =======================
    shot(158.30, 161.30, mk(2120, ss=8.0, z=(1.0, 1.08), dark=0.35), trans='dip', tdur=0.3, credit=C_MIX, tag=ILL, name='bumper-why')
    over(158.5, 161.30, lambda c, lt, d: kicker_title(c, lt, d, 'SAVOL', 'NEGA BU VOQEA', 'shuncha odamni bezovta qildi?'))
    shot(161.30, 167.35, mk(48661, ss=7.0, z=(1.1, 1.2), speed=0.8), trans='whip', tdur=0.22, credit=C_MIX, tag=ILL, name='sweeping-2')
    over(163.6, 167.35, lambda c, lt, d: lower_third(c, lt, d, 'Yo‘lning o‘rtasida emas — o‘z uyining oldida'))
    shot(167.35, 176.30, official(1.05, 1.15, (450, 150), dark=0.35, blur=10), trans='fade', tdur=0.3, credit=C_YHXB, name='checklist-rules')
    over(167.35, 176.30, lambda c, lt, d: checklist(c, lt, d, 167.35, [(167.40, 'Hech qanday qoidani buzmagan'), (169.40, 'Qizil chiroqdan o‘tmagan'), (170.92, 'Yo‘lni noto‘g‘ri joydan kesib o‘tmagan'), (173.26, 'Shunchaki ertalabki ishini qilayotgan edi', '•', (90, 100, 120))], title='U NIMA QILGAN EDI?', y=320))
    shot(176.30, 182.85, mk(28221, ss=2.0, z=(1.0, 1.06)), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='road-pov')
    over(178.9, 182.85, lambda c, lt, d: big_text(c, lt, d, ['YO‘L XAVFSIZLIGI —', 'FAQAT HAYDOVCHI VA PIYODA', 'O‘RTASIDAGI MASALA EMAS'], size=72, hl=[None, None, YEL], stagger=0.35))
    shot(182.85, 187.20, mk(40065, ss=0.5, z=(1.0, 1.1), speed=0.7), trans='cut', credit=C_MIX, tag=ILL, name='tire-closeup')
    over(183.1, 187.20, lambda c, lt, d: lower_third(c, lt, d, 'Ba’zan xavf transportning texnik holatidan keladi'))
    shot(187.20, 191.85, mk(35460, ss=3.0, z=(1.0, 1.15)), trans='cut', credit=C_MIX, tag=ILL, name='village-houses')
    over(189.1, 191.85, lambda c, lt, d: big_text(c, lt, d, ['HATTO ESHIGINGIZ OLDIDA'], size=88, hl=[YEL]))
    shot(191.85, 196.95, mk(7726, ss=5.0, z=(1.0, 1.1), pan=((-0.2, 0), (0.2, 0))), trans='dip', tdur=0.25, credit=C_MIX, tag=ILL, name='tractor-tool')
    over(192.0, 196.95, lambda c, lt, d: lower_third(c, lt, d, 'Qishloqda traktor — oddiy ish quroli'))
    shot(196.95, 198.65, mk(14063, ss=2.0, z=(1.0, 1.1)), trans='cut', credit=C_MIX, tag=ILL)
    over(197.0, 198.65, lambda c, lt, d: paste(c, label_box('KO‘PCHILIK O‘ZI TA’MIRLAYDI', 40, bg=(8, 14, 28, 225), accent=RED), 96, 880, alpha=clamp(lt/0.25)))
    shot(198.65, 202.00, mk(25062, ss=3.0, z=(1.0, 1.1)), trans='cut', credit=C_MIX, tag=ILL)
    over(198.7, 202.00, lambda c, lt, d: lower_third(c, lt, d, 'Og‘ir texnika odamlar yashaydigan ko‘chaga chiqqanda…'))
    shot(202.00, 208.40, Gfx(gfx.nut_macro, T0=202.0, t_text=203.6), trans='whip', tdur=0.22, name='nut-macro')

    # ======================= 9. WHAT NEXT 208.40 – 259.80 =======================
    shot(208.40, 211.85, Gfx(gfx.dark_bg), trans='dip', tdur=0.25, name='bumper-next')
    over(208.6, 211.85, lambda c, lt, d: kicker_title(c, lt, d, 'KEYINGI QADAM', 'ENDI NIMA BO‘LADI?'))
    shot(211.85, 213.90, mk(24165, ss=4.0, z=(1.0, 1.08)), trans='whip', tdur=0.22, credit=C_MIX, tag=ILL)
    over(211.9, 213.90, lambda c, lt, d: lower_third(c, lt, d, 'Tergovga qadar tekshiruv davom etmoqda', kicker='HOZIRCHA ANIQ'))
    shot(213.90, 220.90, mk(23268, ss=2.0, z=(1.0, 1.06), blur=5, dark=0.3), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='steps')
    over(213.95, 220.90, lambda c, lt, d: checklist(c, lt, d, 213.95, [(215.30, 'Traktorning texnik holati o‘rganiladi', '1', (225, 16, 32)), (217.16, 'Haydovchi va guvohlar tinglanadi', '2', (225, 16, 32)), (218.82, 'Kamera yozuvlari tahlil qilinadi', '3', (225, 16, 32))], title='ODATDA BUNDAY HOLATLARDA:', y=360))
    def resp(c, lt, d):
        t = 220.90 + lt
        for i, (tt, txt) in enumerate([(224.18, 'HAYDOVCHI?'), (225.0, 'TEXNIKA EGASI?')]):
            if t < tt: continue
            a = clamp((t - tt)/0.3)
            paste(c, label_box(txt, 70, bg=(8, 14, 28, 230), accent=RED), W//2 - 520 + i*560, 420, alpha=a)
        paste(c, text_img('JAVOBGARLIK', 54, 'Black', GREY, tracking=6), W//2, 300, anchor='mm', alpha=clamp(lt/0.3))
        if t >= 227.36: stamp(c, t - 227.36, 1, 'XULOSA — TEKSHIRUV YAKUNIDA', col=(255, 204, 0), y=720, size=56, rot=-3)
    shot(220.90, 232.40, Gfx(gfx.dark_bg), trans='whip', tdur=0.22, name='responsibility')
    over(220.90, 232.40, resp)
    shot(232.40, 240.30, mk(21668, ss=1.0, z=(1.0, 1.1)), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='compensation')
    over(232.6, 240.30, lambda c, lt, d: lower_third(c, lt, d, 'Zararni kim va qanday qoplashi — hali noma’lum', 'Rasmiylar qo‘shimcha ma’lumot bermagan', kicker='KOMPENSATSIYA'))
    shot(240.30, 249.40, mk(25061, ss=1.0, z=(1.0, 1.15)), trans='cut', credit=C_MIX, tag=ILL, name='bigger-question')
    over(242.4, 249.40, lambda c, lt, d: big_text(c, lt, d, ['QISHLOQ XO‘JALIGI TEXNIKASI USTIDAN', 'NAZORAT KUCHAYADIMI?'], size=72, hl=[None, YEL], stagger=0.5))
    shot(249.40, 259.80, mk(17396, ss=1.0, z=(1.0, 1.06), dark=0.2), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='status')
    over(249.5, 259.80, lambda c, lt, d: checklist(c, lt, d, 249.5, [(249.52, 'YHXB ogohlantirishi — birinchi signal'), (254.16, 'Yangi tekshiruv/reydlar haqida rasmiy e’lon — yo‘q', '×', (225, 16, 32))], title='HOLAT', y=420, size=50))

    # ======================= 10. CONCLUSION 259.80 – 305 =======================
    shot(259.80, 265.24, mk(34184, ss=2.0, z=(1.0, 1.1), dark=0.35), trans='dip', tdur=0.3, credit=C_MIX, tag=ILL, name='bumper-conclusion')
    over(260.0, 265.24, lambda c, lt, d: kicker_title(c, lt, d, 'XULOSA', 'ODDIY, LEKIN OG‘IR'))
    shot(265.24, 273.60, official(1.25, 1.45, (330, 170), WHEEL), trans='fade', tdur=0.4, credit=C_YHXB, name='cctv-final')
    over(265.24, 273.60, lambda c, lt, d: cctv_hud(c, lt, d))
    over(267.3, 273.60, lambda c, lt, d: big_text(c, lt, d, ['BITTA BO‘SHAGAN DETAL.', 'BITTA E’TIBORSIZLIK.'], size=88, hl=[None, RED], stagger=1.7))
    shot(273.60, 277.00, mk(15088, ss=3.0, z=(1.0, 1.1)), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL)
    shot(277.00, 279.60, mk(28787, ss=2.0, z=(1.0, 1.08)), trans='cut', credit=C_MIX, tag=ILL)
    over(274.0, 279.60, lambda c, lt, d: lower_third(c, lt, d, 'Har bir traktor, har bir yuk mashinasi ortida kimdir bor'))
    shot(279.60, 283.50, mk(17903, ss=4.0, z=(1.0, 1.1)), trans='cut', credit=C_MIX, tag=ILL)
    over(280.8, 283.50, lambda c, lt, d: big_text(c, lt, d, ['U TEXNIKASINI KECHA TEKSHIRGANMI?'], size=78, hl=[YEL]))
    shot(283.50, 289.10, mk(1711, ss=2.0, z=(1.0, 1.08)), trans='whip', tdur=0.22, credit=C_MIX, tag=ILL, name='cta-phone')
    over(285.7, 289.10, lambda c, lt, d: big_text(c, lt, d, ['SIZNINGCHA-CHI?'], size=120, hl=[YEL]))
    shot(289.10, 298.60, Stack(mk(13906, ss=1.0, z=(1.0, 1.05), blur=6, dark=0.4), lambda c, lt, d: None), trans='fade', tdur=0.3, credit=C_MIX, tag=ILL, name='poll')
    over(289.10, 296.10, lambda c, lt, d: poll(c, lt, d, 289.10, [(289.20, 'A', 'Texnikani ko‘chaga olib chiqqan haydovchi'), (291.42, 'B', 'Uni vaqtida tekshirmagan egasi'), (293.60, 'C', 'Nazoratni kuchaytirmagan tizim')]))
    over(296.10, 298.60, lambda c, lt, d: big_text(c, lt, d, ['FIKRINGIZNI IZOHLARDA', 'YOZIB QOLDIRING'], size=96, hl=[None, YEL]))
    END = ['Rasmiy ma’lumot va video kadri: Farg‘ona viloyati IIB YHXB, Telegram t.me/fvyhxb/7509 (04.12.2026)',
           'Voqea videosi (kuzatuv kamerasi, ekrandan yozib olingan): Daryo, t.me/Daryo_videos/1103 · daryo.uz/p/727674',
           'Yangiliklar: Kun.uz (04.12.2026), Zamon.uz (05.12.2026), Podrobno.uz (04.12.2026)',
           'Illyustrativ videolar: Mixkit.co (Mixkit Free License) — voqea joyida olinmagan',
           'Arxiv fotolar (Wikimedia Commons): G. Chernilevsky, R. Dergunov, R. Hoare, LutzBruno',
           'Sun’iy yo‘ldosh tasviri: Sentinel-2 cloudless 2016 © EOX IT Services GmbH, CC BY 4.0',
           '(Contains modified Copernicus Sentinel data 2016)',
           'Ma’muriy chegaralar: geoBoundaries / OCHA ROCCA, CC BY 3.0 IGO',
           'Grafika, rekonstruksiya sxemasi, musiqa va ovoz effektlari: original',
           'To‘liq havolalar va litsenziyalar — video tavsifida']
    shot(298.60, TOTAL, Gfx(gfx.end_card, lines=END), trans='dip', tdur=0.4, name='end-card')
    return S, O

def chrome(canvas, t, cur):
    if t < 298.6: bug(canvas, t)
    y = H - 40
    if cur.credit:
        im = credit_img(cur.credit); paste(canvas, im, W - 40, y, anchor='rb', alpha=0.95)
    if cur.tag:
        im = tag_img(cur.tag, (60, 70, 90)); paste(canvas, im, W - 40, 40, anchor='rt', alpha=0.9)

SFX_CUES = [
    dict(t=0.0, type='impact', g=0.9), dict(t=0.05, type='glitch', g=0.6), dict(t=2.0, type='whoosh', g=0.5),
    dict(t=6.15, type='whoosh', g=0.7), dict(t=7.55, type='glitch', g=0.4), dict(t=9.6, type='impact', g=0.7),
    dict(t=10.12, type='shutter', g=0.8), dict(t=10.55, type='blip_lo'), dict(t=12.26, type='riser', g=0.6), dict(t=12.26, type='impact', g=1.0),
    dict(t=13.95, type='whoosh', g=0.7), dict(t=16.2, type='blip'), dict(t=17.8, type='whoosh', g=0.6),
    dict(t=23.0, type='blip'), dict(t=25.2, type='blip_lo'), dict(t=26.45, type='whoosh', g=0.6), dict(t=30.22, type='impact', g=0.8),
    dict(t=31.9, type='whoosh', g=0.5), dict(t=37.9, type='riser', g=0.6), dict(t=37.95, type='impact', g=0.8), dict(t=40.92, type='whoosh', g=0.6),
    dict(t=41.2, type='blip'), dict(t=41.65, type='blip'), dict(t=42.1, type='blip'), dict(t=49.7, type='whoosh_down', g=0.5),
    dict(t=53.0, type='blip_lo'), dict(t=56.0, type='blip_lo'), dict(t=58.62, type='shutter', g=0.8), dict(t=76.4, type='whoosh', g=0.6),
    dict(t=76.8, type='glitch', g=0.5), dict(t=79.0, type='glitch', g=0.5), dict(t=84.4, type='impact', g=0.5), dict(t=88.6, type='impact', g=0.6),
    dict(t=100.4, type='whoosh', g=0.4), dict(t=102.3, type='whoosh', g=0.6), dict(t=103.85, type='impact', g=0.7),
    dict(t=108.95, type='shutter', g=0.8), dict(t=109.5, type='blip_lo'), dict(t=112.8, type='whoosh_down', g=0.5),
    dict(t=121.52, type='riser', g=0.5), dict(t=123.0, type='impact', g=0.9), dict(t=135.2, type='impact', g=0.6),
    dict(t=139.58, type='whoosh', g=0.6), dict(t=142.3, type='blip'), dict(t=142.9, type='blip'), dict(t=143.5, type='blip'), dict(t=144.2, type='blip'),
    dict(t=145.62, type='blip_lo'), dict(t=147.70, type='blip_lo'), dict(t=149.76, type='blip_lo'), dict(t=158.3, type='riser', g=0.5), dict(t=158.35, type='impact', g=0.6),
    dict(t=161.3, type='whoosh', g=0.5), dict(t=167.4, type='blip'), dict(t=169.4, type='blip'), dict(t=170.92, type='blip'),
    dict(t=191.85, type='whoosh_down', g=0.4), dict(t=202.0, type='whoosh', g=0.6), dict(t=203.6, type='impact', g=0.6),
    dict(t=208.4, type='riser', g=0.5), dict(t=208.45, type='impact', g=0.8), dict(t=211.85, type='whoosh', g=0.5),
    dict(t=215.3, type='blip'), dict(t=217.16, type='blip'), dict(t=218.82, type='blip'), dict(t=220.9, type='whoosh', g=0.5),
    dict(t=224.18, type='blip'), dict(t=225.0, type='blip'), dict(t=227.36, type='impact', g=0.6),
    dict(t=249.52, type='blip'), dict(t=254.16, type='blip_lo'), dict(t=259.8, type='riser', g=0.5), dict(t=259.85, type='impact', g=0.7),
    dict(t=265.24, type='shutter', g=0.6), dict(t=267.3, type='impact', g=0.5), dict(t=269.0, type='impact', g=0.5),
    dict(t=283.5, type='whoosh', g=0.6), dict(t=289.2, type='blip'), dict(t=291.42, type='blip'), dict(t=293.6, type='blip'),
    dict(t=298.6, type='whoosh_down', g=0.5),
]
