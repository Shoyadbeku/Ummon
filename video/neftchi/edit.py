"""Montaj timeline'i: storyboard bo'yicha har bir kadr, manba, grafika va overlay.
Ishga tushirish:  python3 edit.py OUT.mp4 [t_from t_to]
MEDIA_DIR muhit o'zgaruvchisi: media/tg (videolar) va media/ph (suratlar) joylashgan papka."""
import os
import sys

from engine import (GOLD, RED, Overlay, PhotoSource, Shot, VideoSource, GraphicSource, big_text,
                    channel_bug, lower_third, render, score_bug, tag, win, font, text_w, W, H, WHITE,
                    ease_out)
import graphics as G

MEDIA = os.environ.get("MEDIA_DIR", "media")
TOTAL = 283.5


def V(name, *a, **k):
    return VideoSource(os.path.join(MEDIA, "tg", name + ".mp4"), *a, **k)


def P(name, *a, **k):
    return PhotoSource(os.path.join(MEDIA, "ph", name + ".jpg"), *a, **k)


# manba yozuvlari
C_UZPFL_OF = "VIDEO: UZPFL / Telegram @OZBEK_FUTBOLI"
C_UZPFL_DS = "VIDEO: UZPFL / Telegram @DinamoSamarqand"
C_UZPFL_CA = "VIDEO: UZPFL / Telegram @championatasia"
C_UZPFL_NF = "VIDEO: UZPFL / Telegram @Neftchi_PFK"
C_CA = "VIDEO: Championat.asia"
C_TQ = "FOTO: Tolibjon Qosimov / Championat.asia"
C_JF = "FOTO: Jahongir Fayzullayev / Championat.asia"
C_CAF = "FOTO: Championat.asia"
C_NF = "FOTO: «Neftchi» PFK matbuot xizmati"
C_NFV = "VIDEO: Telegram @Neftchi_PFK"
C_VAR57 = "VIDEO: UZPFL / @championatasia · 57-daqiqadagi VAR ko'rigi"

S = []


def add(start, end, src, credit=None, xfade=0.0, flash=False, **kw):
    is_g = isinstance(src, GraphicSource)
    S.append(Shot(start, end, src, credit, xfade, flash, kw.get("grade"), is_graphic=is_g))


# ---------------- HOOK 0.0 – 15.3 ----------------
add(0.0, 2.0, V("championatasia_236588_v1", 32.0, speed=0.6, pre="crop=iw*0.72:ih*0.72:iw*0.14:ih*0.28"), C_UZPFL_CA)
add(2.0, 4.8, P("championatasia_236589_p2", 1.05, 1.2, (0.5, 0.45), (0.55, 0.4)), C_TQ, xfade=0.2)
add(4.8, 8.9, V("championatasia_236563_v1", 25.0, mode="blur"), C_CA, xfade=0.3)
add(8.9, 10.9, V("championatasia_236588_v1", 2.0, push=0.08, fx=0.7, fy=0.3), C_VAR57)
add(10.9, 12.4, P("championatasia_236621_p1", 1.0, 1.15), C_CAF, flash=True)
add(12.4, 15.3, V("championatasia_236613_v1", 1.0, mode="blur"), C_CA)

# ---------------- INTRO 15.3 – 37.1 ----------------
add(15.3, 22.9, V("neftchi_pfk_11873_v1", 1.0, speed=0.55, mode="blur"), C_UZPFL_NF, xfade=0.4,
    grade={"dark": 0.25})
add(22.9, 26.6, V("neftchi_pfk_11871_v1", 0.2, mode="blur"), C_UZPFL_NF, xfade=0.3)
add(26.6, 30.0, V("championatasia_236588_v1", 37.0, speed=0.8, push=0.05), C_UZPFL_CA, xfade=0.2)
add(30.0, 33.1, P("neftchi_pfk_10821_p3", 1.0, 1.15, (0.5, 0.4), (0.5, 0.35)), C_NF, xfade=0.3)
add(33.1, 37.1, V("neftchi_pfk_11872_v1", 3.0, mode="blur"), C_UZPFL_NF, xfade=0.3)

# ---------------- KONTEKST 37.1 – 65.8 ----------------
add(37.1, 41.0, P("championatasia_236546_p3", 1.05, 1.2, (0.5, 0.4), (0.45, 0.35)), C_TQ, xfade=0.4,
    grade={"dark": 0.2})
add(41.0, 44.7, P("championatasia_236546_p6", 1.05, 1.2, (0.5, 0.35), (0.55, 0.35)), C_TQ, xfade=0.3,
    grade={"dark": 0.2})
add(44.7, 48.6, GraphicSource(lambda lt, d: G.standings(lt, d)), xfade=0.3)
add(48.6, 57.9, GraphicSource(G.uz_map), xfade=0.3)
add(57.9, 61.3, P("championatasia_236536_p1", 1.05, 1.18, (0.5, 0.35), (0.5, 0.3)), C_TQ, xfade=0.3)
add(61.3, 65.8, P("championatasia_236570_p9", 1.0, 1.12, (0.5, 0.5), (0.5, 0.45)), C_TQ, xfade=0.3)

# ---------------- BIRINCHI BO'LIM 65.8 – 83.7 ----------------
add(65.8, 68.2, V("championatasia_236563_v1", 0.5, mode="blur"), C_CA, xfade=0.3)
add(68.2, 70.2, P("championatasia_236570_p1", 1.05, 1.2, (0.4, 0.5), (0.55, 0.45)), C_TQ, xfade=0.2)
add(70.2, 72.9, V("DinamoSamarqand_19230_1", 3.4), C_UZPFL_DS)
add(72.9, 75.2, V("DinamoSamarqand_19235_1", 7.0), C_UZPFL_DS)
add(75.2, 77.7, V("DinamoSamarqand_19235_1", 21.2, push=0.08), C_UZPFL_DS)
add(77.7, 80.5, P("championatasia_236580_p2", 1.05, 1.2), C_TQ, xfade=0.3)
add(80.5, 83.7, P("championatasia_236580_p5", 1.0, 1.15), C_TQ, xfade=0.3, grade={"dark": 0.3, "sat": 0.7})

# ---------------- IKKINCHI BO'LIM: 1-PENALTI 83.7 – 101.6 ----------------
add(83.7, 89.2, V("championatasia_236588_v1", 17.5), C_UZPFL_CA, xfade=0.3)
add(89.2, 91.0, V("championatasia_236588_v1", 3.0, push=0.1, fx=0.7, fy=0.3), C_UZPFL_CA)
add(91.0, 93.9, V("championatasia_236588_v1", 10.0), C_UZPFL_CA)
add(93.9, 96.0, V("championatasia_236588_v1", 39.0), C_UZPFL_CA)
add(96.0, 99.7, V("championatasia_236588_v1", 47.6), C_UZPFL_CA)
add(99.7, 101.6, P("championatasia_236589_p1", 1.0, 1.15), C_TQ, xfade=0.2)

# ---------------- QO'SHIMCHA VAQT 101.6 – 131.4 ----------------
add(101.6, 105.4, GraphicSource(G.clock), xfade=0.3)
add(105.4, 109.8, P("championatasia_236589_p2", 1.1, 1.3, (0.5, 0.5), (0.45, 0.45)), C_TQ, xfade=0.3,
    grade={"dark": 0.15})
add(109.8, 113.1, V("championatasia_236588_v1", 4.5, push=0.12, fx=0.7, fy=0.3), C_VAR57,
    grade={"sat": 0.6})
add(113.1, 117.2, P("championatasia_236598_p5", 1.0, 1.2, (0.5, 0.4), (0.5, 0.3)), C_JF, xfade=0.3)
add(117.2, 120.0, V("championatasia_236588_v1", 32.0, speed=0.5, push=0.06, pre="crop=iw*0.72:ih*0.72:iw*0.14:ih*0.28"), C_UZPFL_CA, xfade=0.3)
add(120.0, 122.8, P("championatasia_236570_p8", 1.05, 1.25), C_TQ, xfade=0.2, grade={"dark": 0.45})
add(122.8, 125.9, V("championatasia_236563_v1", 28.0, mode="blur"), C_CA, xfade=0.2,
    grade={"dark": 0.35})
add(125.9, 127.9, P("championatasia_236589_p3", 1.0, 1.3, (0.6, 0.5), (0.62, 0.5)), C_TQ)
add(127.9, 131.4, GraphicSource(G.equalizer), flash=True)

# ---------------- PAXTAKOR VA OCHKOLAR 131.4 – 150.0 ----------------
add(131.4, 134.3, V("OZBEK_FUTBOLI_99328_v1", 1.5), C_UZPFL_OF, xfade=0.3)
add(134.3, 137.1, V("OZBEK_FUTBOLI_99324_v1", 21.0), C_UZPFL_OF)
add(137.1, 141.6, P("championatasia_236598_p3", 1.0, 1.15), C_JF, xfade=0.3)
add(141.6, 146.6, GraphicSource(G.points), xfade=0.3)
add(146.6, 150.0, V("neftchi_pfk_11871_v1", 5.5, mode="blur"), C_UZPFL_NF, xfade=0.2)

# ---------------- TARIX 150.0 – 181.6 ----------------
add(150.0, 169.0, GraphicSource(G.history), xfade=0.4)
add(169.0, 170.8, V("neftchi_pfk_11872_v1", 8.0, mode="blur"), C_UZPFL_NF, xfade=0.3)
add(170.8, 173.3, P("neftchi_pfk_10654_p2", 1.05, 1.2), C_NF, xfade=0.3)
add(173.3, 175.9, P("championatasia_236621_p6", 1.0, 1.15), C_CAF, xfade=0.3)
add(175.9, 181.6, GraphicSource(G.compare), xfade=0.3)

# ---------------- MURABBIY 181.6 – 210.4 ----------------
add(181.6, 185.3, P("neftchi_pfk_10821_p3", 1.15, 1.3, (0.5, 0.35), (0.5, 0.3)), C_NF, xfade=0.3)
add(185.3, 190.3, P("neftchi_pfk_10797_p1", 1.0, 1.15), C_NF, xfade=0.3)
add(190.3, 195.5, P("neftchi_pfk_10863_p3", 1.0, 1.08, mode="blur"), "FOTO: «Neftchi» PFK / UZPFL", xfade=0.3)
add(195.5, 200.2, P("neftchi_pfk_10797_p3", 1.05, 1.2, (0.5, 0.45), (0.5, 0.4)), C_NF, xfade=0.3,
    grade={"dark": 0.25})
add(200.2, 204.9, P("championatasia_236598_p1", 1.0, 1.15), C_JF, xfade=0.3)
add(204.9, 210.4, P("championatasia_236621_p3", 1.0, 1.15), C_CAF, xfade=0.3, grade={"dark": 0.2})

# ---------------- MUXLISLAR 210.4 – 224.9 ----------------
add(210.4, 214.5, V("championatasia_236616_v1", 0.0, mode="blur"), C_CA, xfade=0.3)
add(214.5, 216.9, V("championatasia_236613_v2", 0.5, mode="blur"), C_CA)
add(216.9, 221.7, GraphicSource(G.counter), xfade=0.3)
add(221.7, 224.9, V("neftchi_pfk_11872_v1", 4.0, mode="blur"), C_UZPFL_NF, xfade=0.3)

# ---------------- MUNOZARA 224.9 – 239.9 ----------------
add(224.9, 229.6, V("championatasia_236588_v1", 5.5, push=0.1, fx=0.7, fy=0.3), C_VAR57, xfade=0.3)
add(229.6, 233.7, GraphicSource(G.quote_card(
    ["Bosh hakamning belgilagan ikki penaltisi", "«Neftchi»ga durang va chempionlik keltirdi."],
    "«DINAMO» (SAMARQAND) RASMIY KANALI", "Telegram @DinamoSamarqand, 28.11.2026")), xfade=0.3)
add(233.7, 239.9, P("championatasia_236570_p8", 1.0, 1.15), C_TQ, xfade=0.3, grade={"dark": 0.4})

# ---------------- OCHL 239.9 – 246.7 ----------------
add(239.9, 243.5, V("neftchi_pfk_11845_v1", 1.0), C_NFV, xfade=0.3)
add(243.5, 246.7, V("neftchi_pfk_11847_v1", 3.0), C_NFV)

# ---------------- XULOSA 246.7 – 258.4 ----------------
add(246.7, 250.8, V("neftchi_pfk_11873_v1", 2.0, speed=0.6, mode="blur"), C_UZPFL_NF, xfade=0.4,
    grade={"dark": 0.3})
add(250.8, 254.0, V("DinamoSamarqand_19235_1", 21.5, push=0.06), C_UZPFL_DS, xfade=0.3)
add(254.0, 258.4, V("neftchi_pfk_11871_v1", 6.5, mode="blur"), C_UZPFL_NF, xfade=0.3)

# ---------------- CTA 258.4 – 283.5 ----------------
add(258.4, 269.9, P("championatasia_236621_p4", 1.0, 1.12), C_CAF, xfade=0.4, grade={"dark": 0.55})
add(269.9, TOTAL, V("neftchi_pfk_11872_v1", 0.0, speed=0.5, mode="blur"), C_UZPFL_NF, xfade=0.5,
    grade={"dark": 0.55})


# ================= OVERLAYLAR =================
O = []


def ov(start, end, fn):
    O.append(Overlay(start, end, fn))


BROADCAST = ("236588", "19230", "19235", "99324", "99328")
BROADCAST_IV = [(s.start, s.end) for s in S if isinstance(s.src, VideoSource)
                and s.src.pre is None and any(b in s.src.path for b in BROADCAST)]


def in_broadcast(t):
    """Efir kadrlarida asl UZPFL hisob tablosi bor — o'zimiznikini ko'rsatmaymiz."""
    return any(a - 0.05 <= t < b for a, b in BROADCAST_IV)


def score_track(home, away, plan, x=60, y=50):
    """plan: [(t_start, t_end, hs, as, minute)]"""
    for (a, b, hs, as_, m) in plan:
        ov(a, b, lambda L, d, t, a=a, b=b, hs=hs, as_=as_, m=m:
           None if in_broadcast(t) else score_bug(d, t, a, b, home, hs, as_, away, m, x, y))


score_track("NEF", "DIN", [(0.3, 14.6, 1, 2, "90+7'")])
score_track("NEF", "DIN", [(66.0, 72.3, 0, 0, "1-BO'LIM"), (72.3, 74.0, 0, 1, "43'"), (74.0, 83.4, 0, 2, "44'"),
                           (83.9, 98.0, 0, 2, "55'"), (98.0, 101.4, 1, 2, "57'"),
                           (105.6, 113.0, 1, 2, "90+"), (113.2, 127.8, 1, 2, "90+7'")])
score_track("QIZ", "PAX", [(131.6, 136.9, 1, 2, "YAKUN")])
score_track("NEF", "DIN", [(137.3, 141.4, 2, 2, "YAKUN")])

# kanal belgisi
ov(15.6, 269.6, lambda L, d, t: channel_bug(d, t))

# --- HOOK ---
ov(0.1, 2.0, lambda L, d, t: big_text(d, t, 0.1, 1.95, ["90+7'"], size=210))
ov(1.9, 4.7, lambda L, d, t: big_text(d, t, 1.9, 4.6, ["HISOB 2:1"], size=120, y=760, sub="mehmonlar — «Dinamo» foydasiga"))
ov(5.0, 8.8, lambda L, d, t: tag(d, t, 5.0, 8.8, "FARG'ONA · «ISTIQLOL» STADIONI", y=140))
ov(9.0, 10.85, lambda L, d, t: tag(d, t, 9.0, 10.85, "VAR", y=140))
ov(12.6, 15.25, lambda L, d, t: big_text(d, t, 12.6, 15.2, ["NEFTCHI —", "CHEMPION!"], size=150,
                                         color=[WHITE, GOLD]))

# --- INTRO ---
ov(16.0, 22.6, lambda L, d, t: big_text(d, t, 16.0, 22.6, ["FARG'ONADAGI", "7 DAQIQA"], size=150,
                                        color=[WHITE, GOLD], sub="Neftchi yutqazayotgan o'yinda qanday chempion bo'ldi?"))
ov(26.8, 29.8, lambda L, d, t: tag(d, t, 26.8, 29.8, "IKKI PENALTI", y=140))
ov(30.2, 33.0, lambda L, d, t: big_text(d, t, 30.2, 33.0, ["YOSH MURABBIY", "KIM?"], size=110,
                                        color=[WHITE, GOLD], y=640))

# --- KONTEKST ---
ov(38.6, 44.5, lambda L, d, t: big_text(d, t, 38.6, 44.5, ["28-NOYABR"], size=170,
                                        sub="SUPERLIGA · 29-TUR · mavsum tugashiga 2 tur"))
ov(58.0, 65.6, lambda L, d, t: lower_third(d, t, 58.0, 65.6, "RAQIB", "«DINAMO» (SAMARQAND)",
                                           "29-turgacha: 9-o'rin · 37 ochko"))
ov(62.6, 65.6, lambda L, d, t: tag(d, t, 62.6, 65.6, "YO'QOTADIGAN NARSASI YO'Q", y=140))

# --- BIRINCHI BO'LIM ---
ov(70.6, 75.1, lambda L, d, t: lower_third(d, t, 70.6, 75.1, "GOL", "AMADU DUMBUYA",
                                           "«Dinamo» hujumchisi · 43' va 44'"))
ov(75.3, 77.6, lambda L, d, t: tag(d, t, 75.3, 77.6, "TANAFFUS · 0:2", y=140))
ov(81.2, 83.6, lambda L, d, t: big_text(d, t, 81.2, 83.6, ["CHEMPIONLIK BAYRAMI", "QOLDIRILADIMI?"], size=96,
                                        color=[WHITE, GOLD]))

# --- 1-PENALTI ---
ov(86.0, 89.1, lambda L, d, t: tag(d, t, 86.0, 89.1, "TO'P DUMBUYANING QO'LIGA TEGADI", y=140))
ov(89.3, 93.8, lambda L, d, t: lower_third(d, t, 91.1, 93.8, "BOSH HAKAM", "SHAVKAT NASIBULLAYEV",
                                           "VAR orqali ko'rib chiqdi"))
ov(89.3, 93.8, lambda L, d, t: tag(d, t, 89.3, 93.8, "VAR · PENALTI", y=140))
ov(96.4, 99.6, lambda L, d, t: lower_third(d, t, 96.4, 99.6, "GOL · 57'", "JAMSHID ISKANDEROV",
                                           "penalti · 1:2"))
ov(99.8, 101.5, lambda L, d, t: big_text(d, t, 99.8, 101.5, ["UMID QAYTADI"], size=120, y=760))

# --- QO'SHIMCHA VAQT ---
ov(105.6, 109.7, lambda L, d, t: tag(d, t, 105.6, 109.7, "«DINAMO» JARIMA MAYDONI · ASILBEK JUMAYEV YIQILADI", y=140))
ov(109.9, 111.6, lambda L, d, t: big_text(d, t, 109.9, 111.6, ["YANA VAR"], size=150))
ov(111.7, 113.0, lambda L, d, t: big_text(d, t, 111.7, 113.0, ["YANA PENALTI!"], size=150, color=GOLD))
ov(114.6, 117.1, lambda L, d, t: big_text(d, t, 114.6, 117.1, ["TO'P OLDIDA —", "YANA ISKANDEROV"], size=96,
                                          y=700))
ov(120.0, 121.4, lambda L, d, t: big_text(d, t, 120.0, 121.4, ["BUTUN MAVSUM"], size=150))
ov(121.4, 122.75, lambda L, d, t: big_text(d, t, 121.4, 122.75, ["DOIMIY BOSIM"], size=150))
ov(122.9, 124.2, lambda L, d, t: big_text(d, t, 122.9, 124.2, ["MINGLAB KO'ZLAR"], size=130))
ov(124.2, 125.85, lambda L, d, t: big_text(d, t, 124.2, 125.85, ["OXIRGI DAQIQALAR"], size=130, color=GOLD))

# --- PAXTAKOR ---
ov(131.6, 137.0, lambda L, d, t: tag(d, t, 131.6, 137.0, "AYNI PAYTDA ZARAFSHONDA", y=140))
ov(137.2, 141.5, lambda L, d, t: big_text(d, t, 137.2, 141.5, ["BU ENDI HECH NARSANI", "O'ZGARTIRMAYDI"], size=90,
                                          y=720))
ov(146.8, 149.9, lambda L, d, t: big_text(d, t, 146.8, 149.9, ["MUDDATIDAN OLDIN", "CHEMPION"], size=130,
                                          color=[WHITE, GOLD]))

# --- TARIX ---
ov(169.1, 170.7, lambda L, d, t: tag(d, t, 169.1, 170.7, "2026 · UNVON HIMOYA QILINDI", y=140, color=RED))
ov(170.9, 173.2, lambda L, d, t: tag(d, t, 170.9, 173.2, "2025", y=140, color=RED))
ov(173.4, 175.8, lambda L, d, t: tag(d, t, 173.4, 175.8, "2026", y=140, color=RED))
ov(171.2, 175.8, lambda L, d, t: big_text(d, t, 171.2, 175.8, ["KETMA-KET 2 YIL"], size=120,
                                          sub="90-yillardan beri birinchi marta", y=700))

# --- MURABBIY ---
ov(183.6, 190.1, lambda L, d, t: lower_third(d, t, 183.6, 190.1, "BOSH MURABBIY", "ISLOMBEK ISMOILOV",
                                             "«Neftchi» PFK"))
ov(185.5, 190.1, lambda L, d, t: tag(d, t, 185.5, 190.1, "TAYINLOV · DEKABR 2025", y=140))
ov(190.5, 195.3, lambda L, d, t: tag(d, t, 190.5, 195.3, "OLDIN: O'ZBEKISTON U-17 — OSIYO CHEMPIONI", y=140))
ov(195.7, 200.0, lambda L, d, t: big_text(d, t, 195.7, 200.0, ["UNVONNI HIMOYA QILISH", "BOSIMINI KO'TARA OLADIMI?"],
                                          size=84, y=700))
ov(203.3, 210.2, lambda L, d, t: big_text(d, t, 203.3, 210.2, ["34 YOSH"], size=200, color=GOLD,
                                          sub="chempionlikni qo'lga kiritgan eng yosh bosh murabbiy · Manba: Tribuna.uz"))

# --- MUXLISLAR ---
ov(210.6, 216.8, lambda L, d, t: tag(d, t, 210.6, 216.8, "FARG'ONA · 28-NOYABR KECHASI", y=140))
ov(221.9, 224.8, lambda L, d, t: tag(d, t, 221.9, 224.8, "SUPERLIGA UCHUN KATTA RAQAM", y=140))

# --- MUNOZARA ---
ov(225.1, 229.5, lambda L, d, t: big_text(d, t, 225.1, 229.5, ["IKKALA PENALTI", "VAR ORQALI"], size=120,
                                          color=[WHITE, GOLD]))
ov(234.0, 239.8, lambda L, d, t: big_text(d, t, 236.4, 239.8, ["CHEMPIONLIK BIR O'YINDA EMAS —",
                                                               "BUTUN MAVSUMDA YUTILADI"], size=78,
                                          color=[WHITE, GOLD]))

# --- OCHL ---
ov(240.1, 246.6, lambda L, d, t: lower_third(d, t, 240.1, 246.6, "OCHL ELIT · 23-NOYABR",
                                             "NEFTCHI 2:2 AL-HILOL", "Osiyo Chempionlar Ligasi, Farg'ona"))

# --- XULOSA ---
ov(247.4, 250.7, lambda L, d, t: big_text(d, t, 247.4, 250.7, ["CHEMPIONLIK EMAS —", "XARAKTER"], size=120,
                                          color=[WHITE, GOLD]))
ov(251.0, 253.9, lambda L, d, t: big_text(d, t, 251.0, 253.9, ["0:2 DAN"], size=170, y=700))
ov(254.2, 258.3, lambda L, d, t: big_text(d, t, 254.2, 258.3, ["TARIXDA", "YANGI SAHIFA"], size=140,
                                          color=[WHITE, GOLD]))


# --- CTA ---
def question(L, d, t):
    big_text(d, t, 258.6, 269.7, ["SIZNINGCHA-CHI?"], size=110, y=150, color=GOLD)
    qs = [(259.8, "1. Neftchi bu chempionlikka munosib bo'ldimi?"),
          (262.7, "2. VAR qarorlari juda katta rol o'ynadimi?"),
          (265.6, "3. Paxtakor keyingi mavsumda unvonni qaytara oladimi?")]
    f = font("Bold", 54)
    for i, (ts, q) in enumerate(qs):
        a = win(t, ts, 269.7, 0.4, 0.3)
        if a <= 0:
            continue
        p = ease_out((t - ts) / 0.45)
        y = 420 + i * 150
        x = 230 + (1 - p) * 60
        d.rounded_rectangle((x - 30, y - 22, x + text_w(d, q, f) + 30, y + 86), 12,
                            fill=(255, 255, 255, int(230 * a)))
        d.rectangle((x - 30, y - 22, x - 18, y + 86), fill=RED + (int(255 * a),))
        d.text((x, y), q, font=f, fill=(11, 18, 32, int(255 * a)))


ov(258.6, 269.7, question)
ov(270.1, 273.8, lambda L, d, t: big_text(d, t, 270.1, 273.8, ["FIKRINGIZNI", "IZOHLARDA YOZING"], size=120,
                                          color=[WHITE, GOLD]))


def subscribe(L, d, t):
    a = win(t, 274.0, 281.0, 0.4, 0.3)
    if a <= 0:
        return
    p = ease_out((t - 274.0) / 0.5)
    f = font("Black", 76, True)
    txt = "OBUNA BO'LING"
    tw = text_w(d, txt, f)
    bw, bh = tw + 120, 140
    x, y = (W - bw) / 2, 430 + (1 - p) * 40
    pressed = t > 276.2
    col = (90, 90, 90) if pressed else RED
    d.rounded_rectangle((x, y, x + bw, y + bh), 20, fill=col + (int(255 * a),))
    d.text((x + 60, y + 26), "OBUNA BO'LDINGIZ" if pressed and False else txt, font=f, fill=WHITE + (int(255 * a),))
    fs = font("SemiBold", 40)
    sub = "O'zbek futboli va eng dolzarb voqealarni birga kuzatamiz"
    d.text(((W - text_w(d, sub, fs)) / 2, y + bh + 40), sub, font=fs, fill=(235, 235, 235, int(255 * a * p)))


ov(274.0, 281.0, subscribe)
ov(281.0, TOTAL, lambda L, d, t: big_text(d, t, 281.1, TOTAL, ["KO'RISHGUNCHA!"], size=150, color=GOLD))

if __name__ == "__main__":
    out = sys.argv[1]
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    t1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    render(S, O, TOTAL, out, t0, t1)
